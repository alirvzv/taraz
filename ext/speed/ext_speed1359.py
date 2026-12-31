"""Step 1359 (speed lane): ready-vector sum/mean through an
x87 long-double pairwise kernel -- the largest measured
competitor gap left (step 1354: sum(vv), vv=1:2000, Taraz
38.5-39.4 us single-shot under parallel load vs Julia
1.44-1.78 us, 22.1-26.7x; 5.9x NumPy float64, 3.5-3.6x
Octave). Root cause measured this step (batch medians,
process_time): the statement costs ~25 us, of which
np.sum(dtype=longdouble) + astype is ~16.5 us and the
errstate wrapper brings that arm to ~20 us; dispatch and
the shadow .m probe are the rest. Step 1343's compensated
float64 Rust spike was faster still but changes the step-27
accuracy contract (1003/1004 bit-identical, worst 1 ulp),
so it stays unlanded; this module keeps long-double
accumulation exactly and only makes it cheaper.

How: NumPy's long-double reduction is pairwise_add with
128-element leaves and 8 accumulators (verified this step:
a Python simulation of that order matched np.sum
dtype=longdouble on 300/300 adversarial arrays where plain
sequential order mismatched 288/300). The Rust kernel below
replays that exact order with every addition rounded to
80-bit extended precision in x87 registers (fld/faddp/
fstp tbyte), mean dividing in extended precision before
the single rounding to float64 -- i.e. _accurate_sum's own
arithmetic, bit for bit, without NumPy's ufunc machinery
or the errstate context. Prototype check before landing:
0 mismatches in 4000 sum/mean comparisons against
np.sum(dtype=longdouble) over random magnitudes 1e-40..
1e290, 1e16 cancellation and subnormals. A non-finite
kernel result delegates whole to the predecessor before
any mutation: finite inputs cannot overflow extended
precision (n * 1.8e308 << 1e4932), so a non-finite result
means a non-finite input or a finite sum past float64
range, and both keep the predecessor's exact inf/NaN
payload and rounding. Signed zero, subnormals and the
1e16/ones/-1e16 witness ride the same fld/fstp path.

Scope, deliberately narrow: one _exec seat above step
1299's (load order by basename) taking exactly a top-level
assign y = sum(var) / y = mean(var), var an exact 2-D
float64 ndarray, one dimension 1, the other >= 16,
C-contiguous and writeable (the pointer is taken with
ctypes.c_double.from_buffer, ~0.55 us against 1.48 us for
arr.ctypes.data; read-only and strided views delegate).
The frame/profile/echo and shadow guards are step 1299's
verbatim (env, functions, classes, imports, then <name>.m
in the current folder and each _path entry, re-tested on
every call), as is the target assignment. Everything else
-- matrix sum, extra arguments, complex/int/logical/char,
inside a function frame, a shadowed name -- delegates
whole, so the exact result, partial effects and error
stand. mr.py is untouched.

Kernel lifecycle mirrors step 1352: nothing compiles at
register; first eligible call starts a daemon build (rustc
from PATH or ~/.cargo/bin, cache under $XDG_CACHE_HOME/
taraz or ~/.cache/taraz, keyed by source + Python + NumPy
+ machine + cpu flags) and delegates until ready; any
failure (including a non-x86_64 machine, where the x87 asm
does not assemble) marks the kernel failed for the process
and the module becomes a pass-through. The build thread
calibrates before enabling: bit-identical sum and mean
against np.sum(dtype=longdouble) on probe data, and the
kernel call at n=2000 at least 20% under the NumPy
long-double call, interleaved -- on a machine where that
does not hold the kernel stays disabled for the process.
TARAZ_NO_SPEED1359=1 disables the patch,
TARAZ_SPEED1359_SYNC=1 builds and calibrates synchronously
on first eligible use (bench/test determinism),
TARAZ_SPEED1359_FORCE=1 skips calibration.
mr._speed1359_enabled is a one-element flag list (clearing
delegates whole; fuzz/bench1359.py interleaves A/B/A arms
in one process), mr._speed1359_hits counts takes,
mr._speed1359_state exposes {status, error, calib}.

Maintenance constraint, same class as steps 1292/1299: if
core _exec's assign branch or the sum/mean builtins grow a
new effect on this form, or NumPy changes its long-double
pairwise order, this layer must be re-audited (calibration
would catch an order change only on its probe data; the
guard test is the wider net). When mr.py grows its own
fast long-double sum, delete this module.
"""

import hashlib
import os
import threading

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]
HITS = [0]
STATE = {"status": "idle", "error": None, "dll": None,
         "calib": None}

_MIN_N = 16

_RUST_SRC = r"""
// NumPy pairwise_add order (128-leaves, 8 accumulators),
// every add rounded to 80-bit extended in x87 registers:
// _accurate_sum's long-double arithmetic, bit for bit.
use std::arch::asm;
#[repr(C, align(16))]
#[derive(Clone, Copy)]
struct Ld([u64; 2]);

#[inline(always)]
fn ld_from_f64(x: f64) -> Ld {
    let mut o = Ld([0; 2]);
    unsafe { asm!("fld qword ptr [{x}]", "fstp tbyte ptr [{o}]",
        x = in(reg) &x, o = in(reg) &mut o, options(nostack)); }
    o
}
#[inline(always)]
fn ld_add_f64(a: Ld, x: f64) -> Ld {
    let mut o = Ld([0; 2]);
    unsafe { asm!("fld tbyte ptr [{a}]", "fadd qword ptr [{x}]",
        "fstp tbyte ptr [{o}]",
        a = in(reg) &a, x = in(reg) &x, o = in(reg) &mut o,
        options(nostack)); }
    o
}
#[inline(always)]
fn ld_add(a: Ld, b: Ld) -> Ld {
    let mut o = Ld([0; 2]);
    unsafe { asm!("fld tbyte ptr [{a}]", "fld tbyte ptr [{b}]",
        "faddp st(1)", "fstp tbyte ptr [{o}]",
        a = in(reg) &a, b = in(reg) &b, o = in(reg) &mut o,
        options(nostack)); }
    o
}
#[inline(always)]
fn ld_to_f64(a: Ld, divisor: i64) -> f64 {
    // fldz + faddp first: NumPy's reduce identity is +0,
    // so an all-(-0) vector sums to +0, not -0. The add
    // is exact for every other finite value.
    let mut o = 0.0f64;
    if divisor > 1 {
        unsafe { asm!("fldz", "fld tbyte ptr [{a}]",
            "faddp st(1)", "fild qword ptr [{d}]",
            "fdivp st(1)", "fstp qword ptr [{o}]",
            a = in(reg) &a, d = in(reg) &divisor,
            o = in(reg) &mut o, options(nostack)); }
    } else {
        unsafe { asm!("fldz", "fld tbyte ptr [{a}]",
            "faddp st(1)", "fstp qword ptr [{o}]",
            a = in(reg) &a, o = in(reg) &mut o,
            options(nostack)); }
    }
    o
}

// Leaf 8<=n<=128 contiguous: writes r0..r7 (16-byte Ld
// slots) to scratch. r0..r6 live in x87 registers during
// the group loop; r7 (a[7], a[15], ...) is accumulated in
// a second stride-8 pass, because the x87 stack holds
// only 8 values: 7 accumulators + 1 load temporary.
unsafe fn leaf(a: *const f64, n: usize, scratch: *mut Ld) {
    let groups = (n / 8) - 1;
    asm!(
        "fld qword ptr [{p} + 56]",
        "fstp tbyte ptr [{s} + 112]",
        "fld qword ptr [{p} + 48]",
        "fld qword ptr [{p} + 40]",
        "fld qword ptr [{p} + 32]",
        "fld qword ptr [{p} + 24]",
        "fld qword ptr [{p} + 16]",
        "fld qword ptr [{p} + 8]",
        "fld qword ptr [{p}]",
        "lea {q}, [{p} + 64]",
        "test {g}, {g}",
        "jz 3f",
        "2:",
        "fld qword ptr [{q}]",      "faddp st(1)",
        "fld qword ptr [{q} + 8]",  "faddp st(2)",
        "fld qword ptr [{q} + 16]", "faddp st(3)",
        "fld qword ptr [{q} + 24]", "faddp st(4)",
        "fld qword ptr [{q} + 32]", "faddp st(5)",
        "fld qword ptr [{q} + 40]", "faddp st(6)",
        "fld qword ptr [{q} + 48]", "faddp st(7)",
        "add {q}, 64",
        "dec {g}",
        "jnz 2b",
        "3:",
        "fstp tbyte ptr [{s}]",
        "fstp tbyte ptr [{s} + 16]",
        "fstp tbyte ptr [{s} + 32]",
        "fstp tbyte ptr [{s} + 48]",
        "fstp tbyte ptr [{s} + 64]",
        "fstp tbyte ptr [{s} + 80]",
        "fstp tbyte ptr [{s} + 96]",
        "lea {q}, [{p} + 120]",
        "mov {g}, {g0}",
        "test {g}, {g}",
        "jz 5f",
        "fld tbyte ptr [{s} + 112]",
        "4:",
        "fadd qword ptr [{q}]",
        "add {q}, 64",
        "dec {g}",
        "jnz 4b",
        "fstp tbyte ptr [{s} + 112]",
        "5:",
        p = in(reg) a,
        s = in(reg) scratch,
        g0 = in(reg) groups,
        g = inout(reg) groups => _,
        q = out(reg) _,
        options(nostack),
    );
}

fn pairwise(a: *const f64, n: usize) -> Ld {
    unsafe {
        if n < 8 {
            let mut s = ld_from_f64(0.0);
            for i in 0..n { s = ld_add_f64(s, *a.add(i)); }
            return s;
        }
        if n <= 128 {
            let mut scratch = [Ld([0; 2]); 8];
            leaf(a, n, scratch.as_mut_ptr());
            let r = scratch;
            let mut s = ld_add(
                ld_add(ld_add(r[0], r[1]),
                       ld_add(r[2], r[3])),
                ld_add(ld_add(r[4], r[5]),
                       ld_add(r[6], r[7])));
            let mut i = n - (n % 8);
            while i < n {
                s = ld_add_f64(s, *a.add(i));
                i += 1;
            }
            return s;
        }
        let mut h = n / 2;
        h -= h % 8;
        let l = pairwise(a, h);
        let r = pairwise(a.add(h), n - h);
        ld_add(l, r)
    }
}

// divisor 1 = sum, divisor n = mean (divided in extended
// precision before the single rounding to float64).
#[no_mangle]
pub extern "C" fn sum1359(a: *const f64, n: usize,
                          divisor: i64) -> f64 {
    ld_to_f64(pairwise(a, n), divisor)
}
"""


def _cpu_flags():
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith("flags"):
                    return line.strip()
    except OSError:
        pass
    return ""


def _build_kernel(np):
    """Compile (or reuse cached) cdylib, then calibrate
    against NumPy long-double; raise on any failure. Runs
    on a daemon thread unless TARAZ_SPEED1359_SYNC=1.
    Returns the dll, or None when calibration says the
    NumPy path already wins."""
    import ctypes
    import platform
    import shutil
    import statistics
    import subprocess
    import sys
    import tempfile
    import time

    key = hashlib.sha256(
        (_RUST_SRC + sys.version + np.__version__
         + platform.machine() + _cpu_flags()).encode()
    ).hexdigest()[:16]
    cache = os.environ.get("TARAZ_SPEED1359_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1359-{key}.so")
    if not os.path.exists(lib):
        rustc = shutil.which("rustc") or os.path.expanduser(
            "~/.cargo/bin/rustc")
        if not os.path.exists(rustc):
            raise RuntimeError("rustc absent")
        fd, src = tempfile.mkstemp(prefix="speed1359-",
                                   suffix=".rs", dir=cache)
        tmp_lib = f"{lib}.{os.getpid()}.tmp"
        try:
            with os.fdopen(fd, "w") as f:
                f.write(_RUST_SRC)
            subprocess.run(
                [rustc, "-O", "-C", "target-cpu=native",
                 "--crate-type", "cdylib", src, "-o", tmp_lib],
                check=True, capture_output=True, text=True,
                timeout=300)
            os.replace(tmp_lib, lib)
        finally:
            for p in (src, tmp_lib):
                try:
                    os.unlink(p)
                except OSError:
                    pass
    dll = ctypes.CDLL(lib)
    dll.sum1359.restype = ctypes.c_double
    dll.sum1359.argtypes = [ctypes.c_void_p, ctypes.c_size_t,
                            ctypes.c_int64]
    if os.environ.get("TARAZ_SPEED1359_FORCE") == "1":
        STATE["calib"] = "forced"
        return dll
    # Calibration: bit-identical sum/mean against NumPy
    # long-double on probe data (incl. the step-27
    # cancellation witness), then interleaved timing at
    # n=2000. Enable only on a clear win.
    idx = np.arange(1, 2001, dtype=float)
    probes = [np.sin(idx) * np.exp(np.sin(idx * 0.7) * 20),
              np.concatenate(([1e16], np.ones(99998),
                              [-1e16])),
              -np.zeros(100)]
    for a in probes:
        ptr = ctypes.addressof(ctypes.c_double.from_buffer(a))
        for divisor in (1, len(a)):
            ref = (np.sum(a, dtype=np.longdouble)
                   / divisor).astype(float)
            got = dll.sum1359(ptr, len(a), divisor)
            if np.float64(got).tobytes() != ref.tobytes():
                raise RuntimeError(
                    "kernel not bit-identical to NumPy "
                    "long-double on probe; refusing")
    a = idx
    ptr = ctypes.addressof(ctypes.c_double.from_buffer(a))
    a2 = a.reshape(1, -1)
    times = {"numpy": [], "kernel": []}
    for rep in range(19):
        arms = ("numpy", "kernel") if rep % 2 == 0 \
            else ("kernel", "numpy")
        for arm in arms:
            t0 = time.process_time()
            if arm == "numpy":
                np.sum(a2, axis=1, keepdims=True,
                       dtype=np.longdouble).astype(float)
            else:
                dll.sum1359(ptr, len(a), 1)
            dt = time.process_time() - t0
            if rep >= 4:
                times[arm].append(dt)
    t_np = statistics.median(times["numpy"])
    t_ke = statistics.median(times["kernel"])
    STATE["calib"] = {"numpy_us": t_np * 1e6,
                      "kernel_us": t_ke * 1e6}
    if t_ke >= 0.8 * t_np:
        return None
    return dll


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1359") == "1":
        return {}
    np = H["np"]
    import ctypes
    import math

    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1359", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _empty = np.empty
    _from_buffer = ctypes.c_double.from_buffer
    _addressof = ctypes.addressof
    _isfinite = math.isfinite
    _lock = threading.Lock()

    def _ensure_kernel():
        if STATE["status"] == "ready":
            return STATE["dll"]
        with _lock:
            if STATE["status"] == "ready":
                return STATE["dll"]
            if STATE["status"] in ("building", "failed",
                                   "disabled"):
                return None
            STATE["status"] = "building"

        def build():
            try:
                dll = _build_kernel(np)
            except Exception as e:  # noqa: BLE001
                STATE.update(
                    status="failed",
                    error=f"{type(e).__name__}: {e}")
            else:
                if dll is None:
                    STATE.update(status="disabled", dll=None)
                else:
                    STATE.update(status="ready", dll=dll)

        if os.environ.get("TARAZ_SPEED1359_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1359-build").start()
        return None

    def exec_sumvec(self, st):
        if not ENABLED[0] or st[0] != "assign" \
                or type(st[1]) is not str:
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call" \
                or rhs[1] not in ("sum", "mean"):
            return prev_exec(self, st)
        name = rhs[1]
        argnodes = rhs[2]
        if len(argnodes) != 1 or argnodes[0][0] != "var" \
                or argnodes[0][1] == "end":
            return prev_exec(self, st)
        env = self.env
        arr = env.get(argnodes[0][1])
        if type(arr) is not _nd or arr.ndim != 2:
            return prev_exec(self, st)
        rows, cols = arr.shape
        if rows == 1:
            n = cols
        elif cols == 1:
            n = rows
        else:
            return prev_exec(self, st)
        if n < _MIN_N or arr.dtype is not _f64 \
                or not arr.flags.c_contiguous \
                or not arr.flags.writeable:
            return prev_exec(self, st)
        if self._frames or self._profile_on \
                or (self._echo_results
                    and st[-1] is not True):
            return prev_exec(self, st)
        if name in env \
                or name in self.functions \
                or name in self.classes \
                or self._imports or self._import_wildcards \
                or _access(name + ".m", _F_OK) \
                or (self._path and any(
                    _access(_join(entry, name + ".m"),
                            _F_OK)
                    for entry in self._path)):
            return prev_exec(self, st)
        dll = _ensure_kernel()
        if dll is None:
            return prev_exec(self, st)
        val = dll.sum1359(_addressof(_from_buffer(arr)), n,
                          n if name == "mean" else 1)
        if not _isfinite(val):
            # Non-finite input, or finite sum past float64
            # range: predecessor's exact result stands.
            return prev_exec(self, st)
        out = _empty((1, 1))
        out[0, 0] = val
        target = st[1]
        old = env.get(target)
        if old is None or type(old) is _nd:
            env[target] = out
        else:
            self._set_var(target, out)
        HITS[0] += 1
        return None

    exec_sumvec._speed1359 = True
    PATCHED.update({"_exec": exec_sumvec})
    interp._exec = exec_sumvec
    _mr._speed1359_originals = ORIGINALS
    _mr._speed1359_patched = PATCHED
    _mr._speed1359_enabled = ENABLED
    _mr._speed1359_hits = HITS
    _mr._speed1359_state = STATE
    return {}
