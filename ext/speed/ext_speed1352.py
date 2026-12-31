"""Step 1352 (speed lane): tiled Rust kernel for plain
float64 matrix multiply ``A*B`` -- the largest measured
competitor gap left (step 1345: matmul100 12.2-12.6x Julia;
step 1343: Taraz 1164-1231 us, Julia 95.8-97.4 us, NumPy
1118-1134 us on the same script). Root cause measured this
step: this machine's NumPy links the system reference BLAS
(libblas.so.3, no OpenBLAS), so core's ``l @ r`` runs an
unblocked dgemm. The kernel below is a register-tiled
(3x16, or 5x8 for n>=160) ikj multiply compiled
target-cpu=native; it accumulates each output element over
k in sequential order with separate multiply and add (no
FMA contraction), which is exactly reference dgemm's
rounding order, so results are bit-identical to the
delegated path on every shape probed this step (square
8..500, rectangular, skinny; fuzz/bench1352.py re-checks).

Scope, deliberately narrow: Interpreter.eval_bin is wrapped.
Load order puts ext_compat* after ext_speed*, so the compat
eval_bin layers (1114 graph, 1124 optim) sit above this one:
they evaluate both operands once, run their own checks, and
delegate down as ("value", lv) / ("value", rv) -- exactly
the form taken here, plus a bare ``var * var`` peek through
self.env.get (core's own var lookup, Scope links/shared
included) for any path that reaches this layer unevaluated.
Nothing is evaluated twice; every other node delegates
untouched with its original operands, and delegation goes
to the captured predecessor (core eval_bin), which is safe
because the compat checks above have already run. Taken only when both
values are exact ndarrays of dtype float64, 2-D, inner
dims agree, m>=16, n>=16, k>=8 and m*k*n>=32768 (gate
measured this step: below it the kernel loses to reference
BLAS -- 16^3 0.78x, n<=2 strips, m=1 -- above it wins
1.45x-10x). Non-C-contiguous operands (A' views, slices)
are copied with np.ascontiguousarray first; values, hence
bits, are unchanged. Complex, integer, logical, scalar
scale, class/sparse/gpu/typed operands and shape mismatch
all delegate, so core raises its own errors verbatim.

Kernel lifecycle mirrors step 1325: nothing compiles at
register; first eligible multiply starts a daemon build
(rustc from PATH or ~/.cargo/bin, cache under
$XDG_CACHE_HOME/taraz or ~/.cache/taraz, keyed by source +
Python + NumPy + machine + cpu flags, since the build is
native) and delegates until ready; any failure marks the
kernel failed for the process and the module becomes a
pass-through. One addition, the honesty gate: the build
thread calibrates kernel vs NumPy on a 100x100 multiply,
interleaved, and if the kernel does not beat NumPy by at
least 20% the kernel stays disabled for the process --
on a machine with an optimised BLAS (OpenBLAS/MKL) this
module must not regress matmul. TARAZ_NO_SPEED1352=1
disables the patch, TARAZ_SPEED1352_SYNC=1 builds and
calibrates synchronously on first eligible use (bench/test
determinism), TARAZ_SPEED1352_FORCE=1 skips calibration.
mr._speed1352_enabled is a one-element flag list (clearing
delegates whole; fuzz/bench1352.py interleaves A/B/A arms
in one process), mr._speed1352_hits counts takes,
mr._speed1352_state exposes {status, error, calib}.

Maintenance constraint: if core eval_bin's ``*`` branch
grows a new effect for plain float64 operands, or var
resolution stops being env.get, this layer must be
re-audited. When mr.py grows its own fast matmul (or the
distribution ships an optimised BLAS and calibration keeps
this disabled everywhere), delete this module.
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

_MIN_MN = 16
_MIN_K = 8
_MIN_FLOPS = 32768

_RUST_SRC = r"""
// Register-tiled ikj matmul, f64. Each output element
// accumulates over k sequentially with separate mul/add
// (no FMA), matching reference dgemm rounding bit for bit.
macro_rules! tiled { ($name:ident, $mr:expr, $nr:expr) => {
fn $name(a: &[f64], b: &[f64], c: &mut [f64],
         m: usize, k: usize, n: usize) {
    let mfull = m - m % $mr;
    let nfull = n - n % $nr;
    let mut i = 0;
    while i < mfull {
        let mut j = 0;
        while j < nfull {
            let mut acc = [[0.0f64; $nr]; $mr];
            for kk in 0..k {
                let brow = &b[kk * n + j..kk * n + j + $nr];
                for r in 0..$mr {
                    let aik = a[(i + r) * k + kk];
                    for cc in 0..$nr {
                        acc[r][cc] += aik * brow[cc];
                    }
                }
            }
            for r in 0..$mr {
                c[(i + r) * n + j..(i + r) * n + j + $nr]
                    .copy_from_slice(&acc[r]);
            }
            j += $nr;
        }
        i += $mr;
    }
    // Right strip (all rows), then bottom strip (full
    // columns): plain ikj over a zeroed strip.
    if nfull < n {
        for i in 0..m {
            for j in nfull..n { c[i * n + j] = 0.0; }
        }
        for i in 0..m {
            for kk in 0..k {
                let aik = a[i * k + kk];
                for j in nfull..n {
                    c[i * n + j] += aik * b[kk * n + j];
                }
            }
        }
    }
    if mfull < m && nfull > 0 {
        for i in mfull..m {
            for j in 0..nfull { c[i * n + j] = 0.0; }
        }
        for i in mfull..m {
            for kk in 0..k {
                let aik = a[i * k + kk];
                for j in 0..nfull {
                    c[i * n + j] += aik * b[kk * n + j];
                }
            }
        }
    }
}
}}
tiled!(tile_3x16, 3, 16);
tiled!(tile_5x8, 5, 8);
tiled!(tile_2x16, 2, 16);

#[no_mangle]
pub extern "C" fn mm1352(a: *const f64, b: *const f64,
                         c: *mut f64, m: usize, k: usize,
                         n: usize) {
    let a = unsafe { std::slice::from_raw_parts(a, m * k) };
    let b = unsafe { std::slice::from_raw_parts(b, k * n) };
    let c = unsafe {
        std::slice::from_raw_parts_mut(c, m * n)
    };
    if n >= 160 && m >= 5 {
        tile_5x8(a, b, c, m, k, n);
    } else if m >= 3 {
        tile_3x16(a, b, c, m, k, n);
    } else {
        tile_2x16(a, b, c, m, k, n);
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


def _build_kernel(np):
    """Compile (or reuse cached) cdylib, then calibrate
    against NumPy; raise on any failure. Runs on a daemon
    thread unless TARAZ_SPEED1352_SYNC=1. Returns the dll,
    or None when calibration says NumPy already wins."""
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
    cache = os.environ.get("TARAZ_SPEED1352_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1352-{key}.so")
    if not os.path.exists(lib):
        rustc = shutil.which("rustc") or os.path.expanduser(
            "~/.cargo/bin/rustc")
        if not os.path.exists(rustc):
            raise RuntimeError("rustc absent")
        fd, src = tempfile.mkstemp(prefix="speed1352-",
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
    dll.mm1352.restype = None
    dll.mm1352.argtypes = [ctypes.c_void_p] * 3 \
        + [ctypes.c_size_t] * 3
    if os.environ.get("TARAZ_SPEED1352_FORCE") == "1":
        STATE["calib"] = "forced"
        return dll
    # Calibration: interleaved 100x100, median of 15 after
    # warm-up. Enable only on a clear win, so an optimised
    # BLAS machine never regresses through this module.
    idx = np.arange(1, 101, dtype=float)
    a = np.sin(np.outer(idx, idx))
    out = np.empty((100, 100))
    times = {"numpy": [], "kernel": []}
    for rep in range(19):
        arms = ("numpy", "kernel") if rep % 2 == 0 \
            else ("kernel", "numpy")
        for arm in arms:
            t0 = time.process_time()
            if arm == "numpy":
                ref = a @ a
            else:
                dll.mm1352(a.ctypes.data, a.ctypes.data,
                           out.ctypes.data, 100, 100, 100)
            dt = time.process_time() - t0
            if rep >= 4:
                times[arm].append(dt)
    if not np.array_equal(out, ref):
        raise RuntimeError("kernel not bit-identical to "
                           "NumPy at 100x100; refusing")
    t_np = statistics.median(times["numpy"])
    t_ke = statistics.median(times["kernel"])
    STATE["calib"] = {"numpy_us": t_np * 1e6,
                      "kernel_us": t_ke * 1e6}
    if t_ke >= 0.8 * t_np:
        return None
    return dll


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1352") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.eval_bin, "_speed1352", False):
        return {}
    prev_eval_bin = interp.eval_bin
    ORIGINALS.update({"eval_bin": prev_eval_bin})

    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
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

        if os.environ.get("TARAZ_SPEED1352_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1352-build").start()
        return None

    def eval_bin(self, op, ln, rn):
        if not ENABLED[0] or op != "*":
            return prev_eval_bin(self, op, ln, rn)
        if ln[0] == "value":
            lv = ln[1]
        elif ln[0] == "var" and ln[1] != "end":
            lv = self.env.get(ln[1])
        else:
            return prev_eval_bin(self, op, ln, rn)
        if rn[0] == "value":
            rv = rn[1]
        elif rn[0] == "var" and rn[1] != "end":
            rv = self.env.get(rn[1])
        else:
            return prev_eval_bin(self, op, ln, rn)
        if type(lv) is not _nd or type(rv) is not _nd \
                or lv.dtype is not _f64 \
                or rv.dtype is not _f64 \
                or lv.ndim != 2 or rv.ndim != 2:
            return prev_eval_bin(self, op, ln, rn)
        m, k = lv.shape
        k2, n = rv.shape
        if k != k2 or m < _MIN_MN or n < _MIN_MN \
                or k < _MIN_K or m * k * n < _MIN_FLOPS:
            return prev_eval_bin(self, op, ln, rn)
        dll = _ensure_kernel()
        if dll is None:
            return prev_eval_bin(self, op, ln, rn)
        a = lv if lv.flags.c_contiguous \
            else np.ascontiguousarray(lv)
        b = rv if rv.flags.c_contiguous \
            else np.ascontiguousarray(rv)
        out = np.empty((m, n), dtype=_f64)
        dll.mm1352(a.ctypes.data, b.ctypes.data,
                   out.ctypes.data, m, k, n)
        HITS[0] += 1
        return out

    eval_bin._speed1352 = True
    PATCHED.update({"eval_bin": eval_bin})
    interp.eval_bin = eval_bin
    _mr._speed1352_originals = ORIGINALS
    _mr._speed1352_patched = PATCHED
    _mr._speed1352_enabled = ENABLED
    _mr._speed1352_hits = HITS
    _mr._speed1352_state = STATE
    return {}
