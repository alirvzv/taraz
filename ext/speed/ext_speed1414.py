"""Step 1414 (speed lane): fxch-rotation x87 leaf for the
ready sum/mean form, one lean top _exec seat above step
1404 taking that form with a new kernel plus step 1404's
fft form verbatim in effect (flat control, so fft pays
no extra seat traversal).

Why, measured before any change at HEAD step1411 (batch
medians, process_time, loadavg ~0.7-1.0 on 4 cores,
1.5 GHz AMD EPYC): out=sum(vv); n=2000 costs 9.64-9.73
us against NumPy float64 3.59-3.63 us (2.66-2.71x,
different accuracy contract: Taraz keeps long-double
accumulation) and Octave 7.65-7.75 us (1.26x). Parts:
step 1359 kernel direct 4.19-4.23 us, shadow probe
os.access 1.19-1.20 us, from_buffer+addressof 0.47 us,
np.empty((1,1))+store 0.34-0.40 us, rest dispatch and
run loop. The kernel is the closable piece. Step 1359's
leaf keeps 7 accumulators in x87 registers with
fld/faddp per element and a second stride-8 pass for
r7, then stores 8 tbyte accumulators and combines them
through 7 memory round-trips. Prototype measured this
step: a flat 8-accumulator fxch-rotation leaf (fadd
qword ptr into st(0), fxch to the next accumulator,
columns visited 0,7,6,5,4,3,2,1 so the stack
permutation restores every group) runs the whole
n=2000 in 1.79 us, but the pairwise tree of step 1359
with that leaf and the old memory combine only reaches
3.85 us -- the per-leaf restart (8 fstp tbyte + 7
ld_add round-trips, ~16 leaves at n=2000) eats the
win. Combining the 8 accumulators inside the leaf asm
with an fxch/faddp tree (same pairs
((r0+r1)+(r2+r3))+((r4+r5)+(r6+r7)), one fstp) brings
the pairwise kernel to 1.89 us against 4.14 us for the
step 1359 kernel in the same prototype process.

Accuracy contract: bit-identical to step 1359, hence
to np.sum(dtype=longdouble) rounded once to float64
(mean dividing in extended precision first). Each
accumulator r_k still adds a[k], a[k+8], ... in order,
every add rounded to 80-bit; only the order in which
independent accumulators are visited within a group
changes, and the combine pairs are step 1359's pairs.
Prototype check before landing: 0 mismatches in 760
sum comparisons against the step 1359 kernel order
(n=8..100003, scales 1e-150..1e150, 1e16 cancellation,
all -0). The guard test re-checks bit-for-bit through
the seat. Non-finite results delegate whole to the
predecessor before any mutation, as step 1359.

Shadow probe: the cwd <name>.m access(2) is fused into
the kernel (a syscall costs ~1.1 us in this VM whoever
issues it -- getpid measured 1.23 us via ctypes -- so
fusing saves only the Python os.access wrapper,
~0.1 us, measured os.access 1.20 us against Rust
access via ctypes 1.27 us including the ctypes floor).
Shadow present returns NaN, which delegates whole to
the predecessor exactly like a non-finite sum, so the
shadowed result and its partial effects stand. When
self._path is non-empty the seat delegates sum/mean
whole to step 1404 (which probes each entry); path
users keep the old kernel, correctness unchanged.

Scope: top-level assign out = sum(var) / mean(var),
plain string target, one plain variable, exact 2-D
float64 vector n>=16, step 1404's frame/profile/echo
and env/functions/classes/imports guards verbatim,
cwd shadow re-tested every call inside the kernel.
Predecessor flags keep their meaning: step 1404 flag
off delegates everything (so A/B toggling of 1404
still measures the whole stack), 1396/1388/1359 off or
1359 not ready delegates sum/mean, 1396/1381 off
delegates fft; if step 1404 is absent (killswitch) no
seat is registered. Hit counters of every predecessor
are incremented too. mr.py is untouched.

Kernel lifecycle mirrors step 1404: nothing compiles
at register; first eligible sum/mean call starts a
daemon build (rustc from PATH or ~/.cargo/bin, cache
under $XDG_CACHE_HOME/taraz or ~/.cache/taraz, keyed
by source + Python + NumPy + machine + cpu flags) and
delegates until ready; failure marks the kernel failed
for the process. Calibration before enabling:
bit-identical sum/mean against np.sum longdouble on
probes (probe bypassed there), then interleaved timing
of kernel+access against os.access + step 1359 kernel
when ready (else NumPy longdouble); enable only on a
clear win. TARAZ_NO_SPEED1414=1 disables the patch,
TARAZ_SPEED1414_SYNC=1 builds synchronously on first
eligible use, TARAZ_SPEED1414_FORCE=1 skips
calibration. mr._speed1414_enabled / _hits / _state.

Maintenance constraint, same class as steps 1359/1404:
if core _exec's assign branch, the long-double sum
contract or NumPy's pairwise order changes, or a seat
between 1404 and this one grows a new effect on these
forms, this layer must be re-audited. When mr.py grows
its own fast long-double sum, delete this module
together with 1359/1388/1396/1404.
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

_MIN_N = 16  # sum/mean window, as step 1388/1396/1404

_RUST_SRC = r"""
// غلام: برگ x87 با چرخش fxch — هر ۸ انباشتگر تو رجیستر،
// fadd از حافظه به st(0) و fxch به انباشتگر بعدی؛ ستون‌ها
// ۰٬۷٬۶٬۵٬۴٬۳٬۲٬۱ تا جایگشت پشته هر گروه برگرده.
// ترکیب درختی همون جفت‌های گام ۱۳۵۹ تو خود asm، یک fstp.
// پروب سایهٔ cwd هم فیوزه: sum.m/mean.m باشه NaN برمی‌گرده
// و کل جمله واگذار می‌شه.
use std::arch::asm;
#[repr(C, align(16))]
#[derive(Clone, Copy)]
struct Ld([u64; 2]);

extern "C" {
    fn access(path: *const i8, mode: i32) -> i32;
}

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
    // غلام: عین ۱۳۵۹؛ هویت +0 تا بردار تمام ‎-0‎ جمعش +0 شه.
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

// Leaf 8<=n<=128: r0..r7 all in the x87 stack (top r0),
// groups added by fxch rotation, combine tree in-asm.
unsafe fn leaf(a: *const f64, n: usize) -> Ld {
    let groups = (n / 8) - 1;
    let mut out = Ld([0; 2]);
    asm!(
        "fld qword ptr [{p} + 56]",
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
        "fadd qword ptr [{q}]",      "fxch st(7)",
        "fadd qword ptr [{q} + 56]", "fxch st(6)",
        "fadd qword ptr [{q} + 48]", "fxch st(5)",
        "fadd qword ptr [{q} + 40]", "fxch st(4)",
        "fadd qword ptr [{q} + 32]", "fxch st(3)",
        "fadd qword ptr [{q} + 24]", "fxch st(2)",
        "fadd qword ptr [{q} + 16]", "fxch st(1)",
        "fadd qword ptr [{q} + 8]",  "fxch st(7)",
        "add {q}, 64",
        "dec {g}",
        "jnz 2b",
        "3:",
        // ((r0+r1)+(r2+r3))+((r4+r5)+(r6+r7)), stack r0..r7
        "faddp st(1)",
        "fxch st(1)", "faddp st(2)",
        "faddp st(1)",
        "fxch st(1)", "faddp st(2)",
        "fxch st(2)", "faddp st(3)",
        "fxch st(2)", "faddp st(2)",
        "faddp st(1)",
        "fstp tbyte ptr [{s}]",
        p = in(reg) a,
        s = in(reg) &mut out,
        g = inout(reg) groups => _,
        q = out(reg) _,
        options(nostack),
    );
    out
}

fn pairwise(a: *const f64, n: usize) -> Ld {
    unsafe {
        if n < 8 {
            let mut s = ld_from_f64(0.0);
            for i in 0..n { s = ld_add_f64(s, *a.add(i)); }
            return s;
        }
        if n <= 128 {
            let mut s = leaf(a, n);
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

// divisor 1 = sum, divisor n = mean. probe: 0 = sum.m,
// 1 = mean.m in the current folder, -1 = no probe
// (calibration). Shadow present returns NaN: the seat
// delegates the whole statement, same as non-finite.
#[no_mangle]
pub extern "C" fn sum1414(a: *const f64, n: usize,
                          divisor: i64, probe: i32) -> f64 {
    unsafe {
        if probe >= 0 {
            let name: &[u8] = if probe == 0 {
                b"sum.m\0"
            } else {
                b"mean.m\0"
            };
            if access(name.as_ptr() as *const i8, 0) == 0 {
                return f64::NAN;
            }
        }
    }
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


def _build_kernel(np, state1359):
    """Compile (or reuse cached) cdylib, calibrate
    bit-identity and speed; raise on failure. Returns
    the dll, or None when calibration says the
    predecessor already wins."""
    import ctypes
    import platform
    import shutil
    import statistics
    import struct
    import subprocess
    import sys
    import tempfile
    import time

    key = hashlib.sha256(
        (_RUST_SRC + sys.version + np.__version__
         + platform.machine() + _cpu_flags()).encode()
    ).hexdigest()[:16]
    cache = os.environ.get("TARAZ_SPEED1414_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1414-{key}.so")
    if not os.path.exists(lib):
        rustc = shutil.which("rustc") or os.path.expanduser(
            "~/.cargo/bin/rustc")
        if not os.path.exists(rustc):
            raise RuntimeError("rustc absent")
        fd, src = tempfile.mkstemp(prefix="speed1414-",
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
    dll.sum1414.restype = ctypes.c_double
    dll.sum1414.argtypes = [ctypes.c_void_p, ctypes.c_size_t,
                            ctypes.c_int64, ctypes.c_int]
    if os.environ.get("TARAZ_SPEED1414_FORCE") == "1":
        STATE["calib"] = "forced"
        return dll
    fn = dll.sum1414
    from_buffer = ctypes.c_double.from_buffer
    addressof = ctypes.addressof
    rng = np.random.default_rng(1414)
    for n in (16, 17, 100, 128, 129, 2000):
        for t in range(30):
            scale = 10.0 ** int(rng.integers(-150, 150))
            x = rng.standard_normal(n) * scale
            if t % 7 == 0:
                x[::max(1, n // 3)] *= 1e16
            ptr = addressof(from_buffer(x))
            ref = np.sum(x, dtype=np.longdouble)
            for divisor, want in (
                    (1, float(ref)),
                    (n, float(ref / np.longdouble(n)))):
                got = fn(ptr, n, divisor, -1)
                if struct.pack("<d", got) \
                        != struct.pack("<d", want):
                    raise RuntimeError(
                        f"kernel not bit-identical n={n}")
    # Timing gate at n=2000: kernel+access against
    # os.access + step 1359 kernel when ready, else
    # NumPy longdouble. If sum.m sits in the cwd the
    # new arm returns NaN at once; the seat delegates
    # then anyway, so the gate passing is harmless.
    x = np.arange(1, 2001, dtype=float)
    ptr = addressof(from_buffer(x))
    old = None
    if state1359 is not None \
            and state1359.get("status") == "ready":
        old = state1359["dll"].sum1359
    _access = os.access
    _F_OK = os.F_OK

    def kernel_arm():
        return fn(ptr, 2000, 1, 0)

    def pred_arm():
        _access("sum.m", _F_OK)
        if old is not None:
            return old(ptr, 2000, 1)
        return float(np.sum(x, dtype=np.longdouble))

    times = {"pred": [], "kernel": []}
    for rep in range(19):
        arms = (("pred", pred_arm), ("kernel", kernel_arm)) \
            if rep % 2 == 0 else (("kernel", kernel_arm),
                                  ("pred", pred_arm))
        for arm, f in arms:
            t0 = time.process_time()
            for _ in range(2000):
                f()
            dt = (time.process_time() - t0) / 2000
            if rep >= 4:
                times[arm].append(dt)
    t_pred = statistics.median(times["pred"])
    t_ke = statistics.median(times["kernel"])
    STATE["calib"] = {"pred_us": t_pred * 1e6,
                      "kernel_us": t_ke * 1e6}
    if t_ke >= 0.92 * t_pred:
        return None
    return dll


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1414") == "1":
        return {}
    np = H["np"]
    import ctypes
    import math

    import mr as _mr

    state1404 = getattr(_mr, "_speed1404_state", None)
    if state1404 is None:
        # غلام: پیشینی ۱۴۰۴ غایبه؛ صندلی ثبت نمی‌شه تا
        # killswitch اون معنا نگه داره.
        return {}
    state1396 = getattr(_mr, "_speed1396_state", None)
    state1381 = getattr(_mr, "_speed1381_state", None)
    state1388 = getattr(_mr, "_speed1388_state", None)
    state1359 = getattr(_mr, "_speed1359_state", None)
    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1414", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    # غلام: ارجاع‌های داغ در closure کشن؛ گاردها عین
    # ۱۴۰۴ن، فقط sum/mean کرنل تازه و پروب فیوز داره.
    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _c128 = np.dtype(np.complex128)
    _empty = np.empty
    _from_buffer = ctypes.c_double.from_buffer
    _addressof = ctypes.addressof
    _isfinite = math.isfinite
    _enabled1404 = _mr._speed1404_enabled
    _hits1404 = _mr._speed1404_hits
    _enabled1396 = getattr(_mr, "_speed1396_enabled", None)
    _hits1396 = getattr(_mr, "_speed1396_hits", None)
    _enabled1381 = getattr(_mr, "_speed1381_enabled", None)
    _hits1381 = getattr(_mr, "_speed1381_hits", None)
    _enabled1388 = getattr(_mr, "_speed1388_enabled", None)
    _hits1388 = getattr(_mr, "_speed1388_hits", None)
    _enabled1359 = getattr(_mr, "_speed1359_enabled", None)
    _hits1359 = getattr(_mr, "_speed1359_hits", None)
    _sumk = [None]   # cached kernel fn once ready
    _fftk = [None]   # cached step-1404 fft kernel fn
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
                dll = _build_kernel(np, state1359)
            except Exception as e:  # noqa: BLE001
                STATE.update(
                    status="failed",
                    error=f"{type(e).__name__}: {e}")
            else:
                if dll is None:
                    STATE.update(status="disabled", dll=None)
                else:
                    STATE.update(status="ready", dll=dll)

        if os.environ.get("TARAZ_SPEED1414_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1414-build").start()
        return None

    def exec_top1414(self, st):
        # غلام: sum/mean کرنل تازه، fft عین ۱۴۰۴ تا
        # مالیات صندلی اضافه نده.
        if not ENABLED[0] or not _enabled1404[0] \
                or st[0] != "assign" \
                or type(st[1]) is not str:
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call":
            return prev_exec(self, st)
        name = rhs[1]
        if name == "sum" or name == "mean":
            argnodes = rhs[2]
            if len(argnodes) != 1:
                return prev_exec(self, st)
            a0 = argnodes[0]
            if a0[0] != "var" or a0[1] == "end":
                return prev_exec(self, st)
            env = self.env
            arr = env.get(a0[1])
            if type(arr) is not _nd:
                return prev_exec(self, st)
            shape = arr.shape
            if len(shape) != 2:
                return prev_exec(self, st)
            rows, cols = shape
            if rows == 1:
                n = cols
            elif cols == 1:
                n = rows
            else:
                return prev_exec(self, st)
            if n < _MIN_N or arr.dtype is not _f64 \
                    or state1396 is None \
                    or state1388 is None or state1359 is None \
                    or not _enabled1396[0] \
                    or not _enabled1388[0] \
                    or not _enabled1359[0] \
                    or self._frames or self._profile_on \
                    or (self._echo_results
                        and st[-1] is not True) \
                    or self._path:
                # غلام: _path خالی نیست یعنی واگذار به
                # ۱۴۰۴ تا هر ورودی مسیر پروب شه.
                return prev_exec(self, st)
            if name in env \
                    or name in self.functions \
                    or name in self.classes \
                    or self._imports \
                    or self._import_wildcards:
                return prev_exec(self, st)
            fn = _sumk[0]
            if fn is None:
                if state1359["status"] != "ready":
                    return prev_exec(self, st)
                dll = _ensure_kernel()
                if dll is None:
                    return prev_exec(self, st)
                fn = dll.sum1414
                _sumk[0] = fn
            try:
                ptr = _addressof(_from_buffer(arr))
            except TypeError:
                return prev_exec(self, st)
            # غلام: پروب سایهٔ cwd تو کرنله؛ NaN یعنی
            # سایه هست یا نتیجه غیرمتناهیه، هر دو واگذار.
            val = fn(ptr, n, n if name == "mean" else 1,
                     1 if name == "mean" else 0)
            if not _isfinite(val):
                return prev_exec(self, st)
            out = _empty((1, 1))
            out[0, 0] = val
            target = st[1]
            old = env.get(target)
            if old is None or type(old) is _nd:
                env[target] = out
            else:
                self._set_var(target, out)
            _hits1359[0] += 1
            _hits1388[0] += 1
            _hits1396[0] += 1
            _hits1404[0] += 1
            HITS[0] += 1
            return None
        if name == "fft":
            argnodes = rhs[2]
            if len(argnodes) != 1:
                return prev_exec(self, st)
            a0 = argnodes[0]
            if a0[0] != "var" or a0[1] == "end":
                return prev_exec(self, st)
            env = self.env
            arr = env.get(a0[1])
            if type(arr) is not _nd:
                return prev_exec(self, st)
            shape = arr.shape
            if len(shape) != 2:
                return prev_exec(self, st)
            rows, cols = shape
            if rows == 1:
                n = cols
            elif cols == 1:
                n = rows
            else:
                return prev_exec(self, st)
            if n < 2 or n > 64 or n & (n - 1) \
                    or (arr.dtype is not _f64
                        and arr.dtype is not _c128) \
                    or state1396 is None \
                    or state1381 is None \
                    or not _enabled1396[0] \
                    or not _enabled1381[0] \
                    or self._frames or self._profile_on \
                    or (self._echo_results
                        and st[-1] is not True):
                return prev_exec(self, st)
            if "fft" in env or "fft" in self.functions \
                    or "fft" in self.classes \
                    or self._imports \
                    or self._import_wildcards \
                    or _access("fft.m", _F_OK) \
                    or (self._path and any(
                        _access(_join(entry, "fft.m"), _F_OK)
                        for entry in self._path)):
                return prev_exec(self, st)
            fn = _fftk[0]
            if fn is None:
                if state1404["status"] != "ready":
                    return prev_exec(self, st)
                fn = state1404["dll"].fft1404
                _fftk[0] = fn
            z = _empty(shape, _c128)
            rc = fn(id(arr), id(z), n,
                    1 if arr.dtype is _c128 else 0)
            if rc != 0:
                return prev_exec(self, st)
            target = st[1]
            old = env.get(target)
            if old is None or type(old) is _nd:
                env[target] = z
            else:
                self._set_var(target, z)
            _hits1381[0] += 1
            _hits1396[0] += 1
            _hits1404[0] += 1
            HITS[0] += 1
            return None
        return prev_exec(self, st)

    exec_top1414._speed1414 = True
    PATCHED.update({"_exec": exec_top1414})
    interp._exec = exec_top1414
    _mr._speed1414_originals = ORIGINALS
    _mr._speed1414_patched = PATCHED
    _mr._speed1414_enabled = ENABLED
    _mr._speed1414_hits = HITS
    _mr._speed1414_state = STATE
    return {}
