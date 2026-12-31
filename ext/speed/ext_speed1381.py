"""Step 1381 (speed lane): small-fft tiny-component snap
through a Rust kernel -- the largest same-semantics gap
re-measured this step at HEAD step1378 (fuzz/speed1381.py,
interleaved medians, process_time, loadavg 0.73-1.28 on 4
cores; Julia not on PATH, not measured): y=fft(x); costs
12.62 us/call at n=16 and 13.27 at n=64, against NumPy
2.17/2.69 (5.80x/4.93x) and Octave 3.58/3.70 (3.52x/3.58x).
Ready-vector sum n=2000 was 11.99 us (2.62x NumPy float64,
whose pairwise rounding is not Taraz's long-double
contract, and 1.09x Octave); struct scalar read is already
~590x under Octave. So fft is the closable gap.

Root cause measured this step (batch medians): pocketfft
c2c alone is 1.69 us at n=16, c2c + step 1206's NumPy snap
is 6.80 us -- the snap (abs copy, maximum.reduce, mask
copy, boolean-index write: four NumPy passes over 32
components) costs ~5.1 us, more than the transform. Step
1285 recorded the same floor and left it, pure-Python and
preallocated variants having lost. This module keeps the
snap semantics exactly and only moves the scan: one Rust
pass over the interleaved float64 view computes the
component maximum (NaN flagged, matching
np.maximum.reduce propagation) and zeroes components with
abs <= 1e-12 * max, or normalises +-0 to +0 when the max
is 0, inf or NaN -- step 1206's two branches verbatim,
including tol underflow on subnormal maxima. Prototype
before landing: 3008/3008 bit-identical against the NumPy
snap over random magnitudes 1e-300..1e300 with tiny/-0/
subnormal components plus inf/NaN/all-zero specials, and
c2c + Rust snap 3.20 us at n=16 against 6.80 NumPy-snap
(3.78 vs 7.32 at n=64). Removing or loosening the snap
would change stored values; that product decision is not
taken here.

Scope, deliberately narrow: one _exec seat above step
1366's (load order by basename; compat wrappers still run
first) taking exactly step 1206's form -- a top-level
assign y = fft(var), plain string target, one plain
variable argument, exact 2-D float64/complex128 ndarray,
0 < size < 2048 -- with 1206's frame/profile/echo and
shadow guards verbatim (env, functions, classes, imports,
then fft.m in the current folder and each _path entry,
re-tested on every call). The transform is 1206's direct
pocketfft c2c with the same first-use probe; only the snap
is the kernel's, and only on a C-contiguous writeable
result (anything else takes 1206's NumPy snap on the same
z). Everything wider -- ifft, extra arguments, inside a
function frame, single/logical/empty/large input, a
shadowed fft -- delegates whole to the captured
predecessor, so the exact result or error stands. Output
is bit-identical to the pre-step statement on every taken
form (guard in tests/speed/test_speed1381.py, bench
fuzz/speed1381.py). mr.py is untouched.

Kernel lifecycle mirrors step 1359: nothing compiles at
register; first eligible call starts a daemon build (rustc
from PATH or ~/.cargo/bin, cache under $XDG_CACHE_HOME/
taraz or ~/.cache/taraz, keyed by source + Python + NumPy
+ machine + cpu flags) and delegates until ready; any
failure marks the kernel failed for the process and the
module becomes a pass-through. The build thread calibrates
before enabling: bit-identical snap against the NumPy
snap on probe data (incl. NaN/inf/-0/subnormal), and the
kernel snap at 32 components at least 20% under the NumPy
snap, interleaved -- on a machine where that does not hold
the kernel stays disabled for the process.
TARAZ_NO_SPEED1381=1 disables the patch,
TARAZ_SPEED1381_SYNC=1 builds and calibrates synchronously
on first eligible use (bench/test determinism),
TARAZ_SPEED1381_FORCE=1 skips calibration.
mr._speed1381_enabled is a one-element flag list (clearing
delegates whole; fuzz/speed1381.py interleaves A/B/A arms
in one process), mr._speed1381_hits counts takes,
mr._speed1381_state exposes {status, error, calib}.

Maintenance constraint, same class as steps 1206/1359: if
core _exec's assign branch, step 1206's taken logic or the
snap contract grows a new effect on this form, this layer
must be re-audited, because it replicates that result.
When mr.py grows its own fast small-fft path, delete this
module (and 1206's with it).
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

_RUST_SRC = r"""
// Step 1206's tiny-component snap, one pass over the
// interleaved float64 view of a complex128 result:
// m = max |component| (NaN propagates); if 0 < m < inf,
// zero components with |v| <= 1e-12 * m; else normalise
// +-0 to +0. Bit-identical to the NumPy version.
#[no_mangle]
pub extern "C" fn snap1381(v: *mut f64, n: usize) {
    unsafe {
        let s = std::slice::from_raw_parts_mut(v, n);
        let mut m = 0.0f64;
        let mut nan = false;
        for &x in s.iter() {
            let a = x.abs();
            if a.is_nan() {
                nan = true;
            } else if a > m {
                m = a;
            }
        }
        if !nan && m > 0.0 && m.is_finite() {
            let tol = 1e-12 * m;
            for x in s.iter_mut() {
                if x.abs() <= tol {
                    *x = 0.0;
                }
            }
        } else {
            for x in s.iter_mut() {
                if *x == 0.0 {
                    *x = 0.0;
                }
            }
        }
    }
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


def _snap_numpy(np, z):
    """Step 1206's snap verbatim; calibration reference and
    the fallback for a non-contiguous result."""
    v = z.view(np.float64)
    if v.flags.c_contiguous:
        v = v.ravel()
    av = np.abs(v)
    m = np.maximum.reduce(av)
    if 0.0 < m < float("inf"):
        v[av <= 1e-12 * m] = 0.0
    else:
        v[v == 0.0] = 0.0
    return z


def _build_kernel(np):
    """Compile (or reuse cached) cdylib, then calibrate
    against the NumPy snap; raise on any failure. Runs on a
    daemon thread unless TARAZ_SPEED1381_SYNC=1. Returns
    the dll, or None when calibration says the NumPy snap
    already wins."""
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
    cache = os.environ.get("TARAZ_SPEED1381_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1381-{key}.so")
    if not os.path.exists(lib):
        rustc = shutil.which("rustc") or os.path.expanduser(
            "~/.cargo/bin/rustc")
        if not os.path.exists(rustc):
            raise RuntimeError("rustc absent")
        fd, src = tempfile.mkstemp(prefix="speed1381-",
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
    dll.snap1381.restype = None
    dll.snap1381.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    if os.environ.get("TARAZ_SPEED1381_FORCE") == "1":
        STATE["calib"] = "forced"
        return dll
    # Calibration: bit-identical snap against NumPy on probe
    # data, then interleaved timing at 32 components.
    # Enable only on a clear win.
    rng = np.random.default_rng(1381)
    probes = []
    for _ in range(60):
        n = int(rng.integers(1, 200))
        scale = 10.0 ** int(rng.integers(-200, 200))
        a = (rng.standard_normal(n)
             + 1j * rng.standard_normal(n)) * scale
        if n > 4:
            a[0] = complex(-0.0, -0.0)
            a[1] = complex(scale * 1e-13, -scale * 1e-12)
            a[2] = complex(5e-324, -5e-324)
        probes.append(a.reshape(1, -1))
    for special in ([0j, -0j, complex(-0.0, 0.0)],
                    [np.inf + 1j, 1 + 1j],
                    [np.nan + 1j, -0j],
                    [1e308 + 1e308j, 1j],
                    [5e-324 + 0j, -0j],
                    [complex(1e-320, 0.0), -0j]):
        probes.append(np.array(special, dtype=complex)
                      .reshape(1, -1))
    for a in probes:
        z1, z2 = a.copy(), a.copy()
        _snap_numpy(np, z1)
        dll.snap1381(
            ctypes.addressof(ctypes.c_double.from_buffer(z2)),
            z2.size * 2)
        if z1.tobytes() != z2.tobytes():
            raise RuntimeError(
                "kernel snap not bit-identical to NumPy "
                "snap on probe; refusing")
    z = (np.sin(np.arange(1, 17, dtype=float))
         + 0j).reshape(1, -1)
    ptr = ctypes.addressof(ctypes.c_double.from_buffer(z))
    times = {"numpy": [], "kernel": []}
    for rep in range(19):
        arms = ("numpy", "kernel") if rep % 2 == 0 \
            else ("kernel", "numpy")
        for arm in arms:
            t0 = time.process_time()
            if arm == "numpy":
                _snap_numpy(np, z)
            else:
                dll.snap1381(ptr, z.size * 2)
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
    if os.environ.get("TARAZ_NO_SPEED1381") == "1":
        return {}
    np = H["np"]
    import ctypes

    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1381", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _c128 = np.dtype(np.complex128)
    _from_buffer = ctypes.c_double.from_buffer
    _addressof = ctypes.addressof
    _lock = threading.Lock()
    _c2c = [None]  # None = unprobed, False = unavailable

    def _probe_c2c():
        try:
            from scipy.fft._pocketfft import pypocketfft
            c2c = pypocketfft.c2c
            ones = c2c(np.array([[1.0, 0.0, 0.0, 0.0]]), (1,),
                       True, 0)
            pair = c2c(np.array([[1j, 0j]]), (1,), True, 0)
            if not (np.array_equal(ones, np.ones((1, 4),
                                                 dtype=complex))
                    and np.array_equal(pair,
                                       np.array([[1j, 1j]]))):
                return False
            return c2c
        except Exception:
            return False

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

        if os.environ.get("TARAZ_SPEED1381_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1381-build").start()
        return None

    def exec_fft_snap(self, st):
        if not ENABLED[0] or st[0] != "assign" \
                or type(st[1]) is not str:
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call" or rhs[1] != "fft":
            return prev_exec(self, st)
        argnodes = rhs[2]
        if len(argnodes) != 1 or argnodes[0][0] != "var" \
                or argnodes[0][1] == "end" \
                or self._frames or self._profile_on \
                or (self._echo_results
                    and st[-1] is not True):
            return prev_exec(self, st)
        env = self.env
        var = argnodes[0][1]
        if "fft" in env or var not in env \
                or "fft" in self.functions \
                or "fft" in self.classes \
                or self._imports or self._import_wildcards \
                or _access("fft.m", _F_OK) \
                or (self._path and any(
                    _access(_join(entry, "fft.m"), _F_OK)
                    for entry in self._path)):
            return prev_exec(self, st)
        arr = env[var]
        if type(arr) is not _nd or arr.ndim != 2 \
                or not 0 < arr.size < 2048 \
                or (arr.dtype is not _f64
                    and arr.dtype is not _c128):
            return prev_exec(self, st)
        dll = _ensure_kernel()
        if dll is None:
            return prev_exec(self, st)
        c2c = _c2c[0]
        if c2c is None:
            c2c = _c2c[0] = _probe_c2c()
        if not c2c:
            return prev_exec(self, st)
        rows, cols = arr.shape
        dim = 1 if rows == 1 and cols != 1 else 0
        z = c2c(arr, (dim,), True, 0)
        if z.flags.c_contiguous and z.flags.writeable:
            dll.snap1381(_addressof(_from_buffer(z)),
                         z.size * 2)
        else:
            _snap_numpy(np, z)
        target = st[1]
        old = env.get(target)
        if old is None or type(old) is _nd:
            env[target] = z
        else:
            self._set_var(target, z)
        HITS[0] += 1
        return None

    exec_fft_snap._speed1381 = True
    PATCHED.update({"_exec": exec_fft_snap})
    interp._exec = exec_fft_snap
    _mr._speed1381_originals = ORIGINALS
    _mr._speed1381_patched = PATCHED
    _mr._speed1381_enabled = ENABLED
    _mr._speed1381_hits = HITS
    _mr._speed1381_state = STATE
    return {}
