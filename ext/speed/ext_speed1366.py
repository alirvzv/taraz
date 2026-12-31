"""Step 1366 (speed lane): sequential Rust kernel for the
scalar struct-field accumulation loop -- for i=a:b,
s=s+st(i).x; end -- over a lazy struct column, seating one
_exec replacement above step 1359 (load order by basename).

The assigned gap (notes/competitor/competitor1361-fa.md) is
the second-largest measured one: fused build + scalar read
n=2000 costs 146.5-147.1 us, 7.6-10.9x native Julia, while
the build alone is 33.3-33.9 us (1.9-2.1x). Root cause
measured this step (medians, process_time, loadavg ~1.9):
the read loop alone on a prebuilt lazy struct costs
~100.9 us, of which the step-1289 layer's col.tolist() is
~38.2 us and its sequential Python addition loop ~47.0 us;
dispatch and guards are the rest. The lazy representation
(step 1232) already holds the field as one contiguous
float64 buffer, so both Python passes are pure overhead --
but the accumulation order is semantics: core adds
sequentially in IEEE double, and np.sum (pairwise), the
built-in sum (compensated since Python 3.12) and math.fsum
(exact) all change the last bits on adversarial data
(verified this step: np.sum disagrees with sequential on
random-magnitude data). So the loop is not reassociated,
only moved: a Rust kernel adds the column buffer in the
same index order with the same IEEE double additions
(Rust f64 addition is strict IEEE, no fast-math
reassociation), starting from the accumulator snapshot.
Prototype before landing: 0 mismatches in 907 comparisons
against Python sequential addition (random magnitudes
1e-300..1e300 scale, cancellation, -0, subnormals,
descending and strided index order); kernel call at
n=2000 ~5.4-6.6 us against ~79.9 us for tolist+loop.

Scope, deliberately narrower than step 1289: exactly its
form and guards verbatim (one body statement s=s+st(i).x,
semicolon echo, s/i/st pairwise distinct, literal or plain
variable integer bounds, count and sequence from core
_colon_params/_colon_value, every visited index in bounds,
s an exact (1,1) float64, field present, not 1x1, not ND,
no fit-object field set, no frame/profile/echo/debug/
breakpoints), plus: st is a step-1232 lazy array whose
field column is exact float64, 1-D, C-contiguous,
writeable and size == numel(st), count >= 64 (below that
the ctypes call does not beat tolist+loop, measured:
n=32 kernel 3.3 us vs Python 3.2 us, n=64 3.6 vs 5.0).
The static structural verdict per for-statement AST is
plan-cached (step 1306's pattern, id-keyed holding the
AST), so a delegated for loop does not pay the guards on
every execution; every environment-dependent check still
runs on every call,
and the kernel is built and calibrated. Everything else --
plain StructArray, small counts, non-float64 or strided
columns, every wider shape -- delegates whole to the
captured predecessor (steps 1359/1299/1292 delegate this
'for' form on statement type alone, then step 1289 takes
or delegates it exactly as before), before any mutation,
so the exact result, partial effects and error stand. A
non-finite kernel result also delegates whole before any
mutation: it means a non-finite accumulator/input or an
intermediate overflow, and the predecessor keeps the
exact inf/NaN payload and rounding. The base is not
mutated and stays lazy; final s and i are fresh (1,1)
float64 arrays exactly as step 1289 stores them, so
pre-loop aliases keep their values. No name resolution
happens in the taken form (step 1289's argument verbatim:
a struct variable indexes, a same-named .m file, builtin,
user function or import is never consulted), so there is
no .m shadow to re-test; the guard pins that with an
st.m present.

Kernel lifecycle mirrors step 1359: nothing compiles at
register; first eligible call starts a daemon build (rustc
from PATH or ~/.cargo/bin, cache under $XDG_CACHE_HOME/
taraz or ~/.cache/taraz, keyed by source + Python + NumPy
+ machine + cpu flags) and delegates until ready; any
failure marks the kernel failed for the process and the
module becomes a pass-through. The build thread calibrates
before enabling: bit-identical against Python sequential
addition on probe data (forward, descending, strided,
cancellation, -0, subnormal), and the kernel call at
n=2000 at most half the tolist+loop arm, interleaved --
on a machine where that does not hold the kernel stays
disabled for the process. TARAZ_NO_SPEED1366=1 disables
the patch, TARAZ_SPEED1366_SYNC=1 builds and calibrates
synchronously on first eligible use (bench/test
determinism), TARAZ_SPEED1366_FORCE=1 skips calibration.
mr._speed1366_enabled is a one-element flag list (clearing
delegates whole; fuzz/bench1366.py interleaves A/B/A arms
in one process, the pre arm being the full current stack
through step 1289), mr._speed1366_hits counts takes,
mr._speed1366_state exposes {status, error, calib}.

Maintenance constraint, same class as steps 1289-1359: if
core _exec_for's one-statement fast path, the struct read
or the lazy column layout grows a new effect on this
form, this layer must be re-audited, because it replicates
that result. When mr.py grows a columnar StructArray or a
compiled scalar loop in _exec_for, delete this module
(and step 1289's layer with it). mr.py is untouched.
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

_MIN_COUNT = 64
_FIT_FIELDS = frozenset((
    "type", "category", "formula", "coeffnames",
    "independent", "dependent", "problem"))

_RUST_SRC = r"""
// Sequential IEEE double accumulation over a float64
// column in index order: total = acc; for each visited
// index total += a[idx]. Rust f64 addition is strict
// IEEE with no reassociation, so this is bit-identical
// to the interpreter's sequential Python loop.
#[no_mangle]
pub extern "C" fn seq1366(a: *const f64, start: i64,
                          step: i64, count: usize,
                          acc: f64) -> f64 {
    let mut total = acc;
    let mut idx = start;
    for _ in 0..count {
        total += unsafe { *a.offset(idx as isize) };
        idx += step;
    }
    total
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
    against Python sequential addition; raise on any
    failure. Runs on a daemon thread unless
    TARAZ_SPEED1366_SYNC=1. Returns the dll, or None when
    calibration says the Python arm already wins."""
    import ctypes
    import platform
    import shutil
    import statistics
    import struct as _struct
    import subprocess
    import sys
    import tempfile
    import time

    key = hashlib.sha256(
        (_RUST_SRC + sys.version + np.__version__
         + platform.machine() + _cpu_flags()).encode()
    ).hexdigest()[:16]
    cache = os.environ.get("TARAZ_SPEED1366_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1366-{key}.so")
    if not os.path.exists(lib):
        rustc = shutil.which("rustc") or os.path.expanduser(
            "~/.cargo/bin/rustc")
        if not os.path.exists(rustc):
            raise RuntimeError("rustc absent")
        fd, src = tempfile.mkstemp(prefix="speed1366-",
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
    dll.seq1366.restype = ctypes.c_double
    dll.seq1366.argtypes = [ctypes.c_void_p, ctypes.c_int64,
                            ctypes.c_int64, ctypes.c_size_t,
                            ctypes.c_double]
    if os.environ.get("TARAZ_SPEED1366_FORCE") == "1":
        STATE["calib"] = "forced"
        return dll
    # Calibration: bit-identical against Python sequential
    # addition on probe data (forward, descending, strided;
    # cancellation, -0, subnormal witnesses), then
    # interleaved timing at n=2000 against the step-1289
    # tolist+loop arm. Enable only on a clear win.
    idx = np.arange(1, 2001, dtype=float)
    probes = [
        np.sin(idx) * np.exp(np.sin(idx * 0.7) * 100),
        np.concatenate(([1e16], np.ones(99998), [-1e16])),
        -np.zeros(100),
        np.full(1000, 5e-324),
    ]

    def seq(vals, acc):
        total = acc
        for v in vals:
            total += v
        return total

    for a in probes:
        ptr = ctypes.addressof(
            ctypes.c_double.from_buffer(a))
        n = len(a)
        for start, step, count, acc in (
                (0, 1, n, 0.0), (0, 1, n, -0.0),
                (n - 1, -1, n, 1.5),
                (2, 3, (n - 3) // 3 + 1, -2.5)):
            ref = seq(a[[start + step * k
                         for k in range(count)]].tolist(),
                      acc)
            got = dll.seq1366(ptr, start, step, count, acc)
            if _struct.pack("<d", ref) != \
                    _struct.pack("<d", got):
                raise RuntimeError(
                    "kernel not bit-identical to sequential "
                    "addition on probe; refusing")
    a = idx
    ptr = ctypes.addressof(ctypes.c_double.from_buffer(a))
    times = {"python": [], "kernel": []}
    for rep in range(19):
        arms = ("python", "kernel") if rep % 2 == 0 \
            else ("kernel", "python")
        for arm in arms:
            t0 = time.process_time()
            if arm == "python":
                seq(a.tolist(), 0.0)
            else:
                dll.seq1366(ptr, 0, 1, len(a), 0.0)
            dt = time.process_time() - t0
            if rep >= 4:
                times[arm].append(dt)
    t_py = statistics.median(times["python"])
    t_ke = statistics.median(times["kernel"])
    STATE["calib"] = {"python_us": t_py * 1e6,
                      "kernel_us": t_ke * 1e6}
    if t_ke >= 0.5 * t_py:
        return None
    return dll


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1366") == "1":
        return {}
    np = H["np"]
    import ctypes
    import math

    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1366", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    lazy_cls = getattr(_mr, "_LazyStructArray1232", None)
    _colon_params = _mr._colon_params
    _colon_value = _mr._colon_value
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _array = np.array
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

        if os.environ.get("TARAZ_SPEED1366_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1366-build").start()
        return None

    def _bound(self, node):
        """Float bound from a literal or plain variable,
        or None to delegate (step 1289 verbatim)."""
        kind = node[0]
        if kind == "num":
            v = node[1]
            return float(v) if type(v) in (int, float) \
                else None
        if kind == "un" and node[1] in ("-", "+"):
            v = _bound(self, node[2])
            if v is None:
                return None
            return -v if node[1] == "-" else v
        if kind == "var" and node[1] != "end":
            held = self.env.get(node[1])
            if type(held) in (int, float):
                return float(held)
            if type(held) is _nd and held.shape == (1, 1) \
                    and held.dtype is _f64:
                return float(held.item())
        return None

    def _literal_bound(node):
        """Float from a numeric literal node only (no env),
        else None."""
        kind = node[0]
        if kind == "num":
            v = node[1]
            return float(v) if type(v) in (int, float) \
                else None
        if kind == "un" and node[1] in ("-", "+"):
            v = _literal_bound(node[2])
            if v is None:
                return None
            return -v if node[1] == "-" else v
        return None

    # Structural plan cache (step 1306's pattern): the
    # static verdict per for-statement AST -- False to
    # delegate, or the extracted (target, loopvar,
    # base_name, field, expr) -- is cached id-keyed,
    # holding the AST itself so its id cannot be reused
    # while cached. Without it every for loop pays this
    # layer's structural guards before delegating
    # (measured ~4 us on a 51 us small-count read, ~1-2 us
    # on build/scalar-loop controls). Everything
    # environment- or state-dependent (frames, profile,
    # echo, accumulator, base, column, variable bounds,
    # count) is still checked on every call below.
    _plans = {}

    def _plan(st):
        expr = st[2]
        if type(expr) is not tuple or expr[0] != "range" \
                or len(expr) != 4:
            return False
        body = st[3]
        if len(body) != 1:
            return False
        stmt = body[0]
        if stmt[0] != "assign" or stmt[-1] is not True:
            return False
        target, rhs = stmt[1], stmt[2]
        if type(rhs) is not tuple or len(rhs) != 4 \
                or rhs[0] != "bin" or rhs[1] != "+" \
                or rhs[2][0] != "var" or rhs[2][1] != target:
            return False
        field_node = rhs[3]
        if field_node[0] != "field" \
                or (len(field_node) > 3
                    and field_node[3] is not False):
            return False
        call = field_node[1]
        field = field_node[2]
        loopvar = st[1]
        if type(call) is not tuple or call[0] != "call" \
                or type(field) is not str \
                or len(call[2]) != 1 \
                or call[2][0][0] != "var" \
                or call[2][0][1] != loopvar:
            return False
        base_name = call[1]
        if target == loopvar or target == base_name \
                or loopvar == base_name:
            return False
        # Small literal count delegates statically (margin
        # 60 < 64 absorbs float division rounding in the
        # estimate; the exact count for a taken loop
        # still comes from _colon_params on every call).
        lit = (_literal_bound(expr[1]),
               _literal_bound(expr[2])
               if expr[2] is not None else 1.0,
               _literal_bound(expr[3]))
        if None not in lit:
            la, lstep, lb = lit
            if lstep != 0.0 \
                    and abs(la) <= 2 ** 53 \
                    and abs(lstep) <= 2 ** 53 \
                    and abs(lb) <= 2 ** 53 \
                    and la == int(la) \
                    and lstep == int(lstep) \
                    and lb == int(lb) \
                    and (lb - la) * lstep \
                    < 59 * lstep * lstep:
                return False
        return (target, loopvar, base_name, field, expr)

    def exec_accum_kernel(self, st):
        if not ENABLED[0] or st[0] != "for" \
                or lazy_cls is None:
            return prev_exec(self, st)
        cached = _plans.get(id(st))
        if cached is not None and cached[0] is st:
            plan = cached[1]
        else:
            plan = _plan(st)
            if len(_plans) > 8192:
                _plans.clear()
            _plans[id(st)] = (st, plan)
        if plan is False:
            return prev_exec(self, st)
        target, loopvar, base_name, field, expr = plan
        if self._frames or self._profile_on \
                or getattr(self, "_echo_on", False) \
                or getattr(self, "_breakpoints", None) \
                or getattr(self, "_debug_step", False) \
                or getattr(self, "_debug_step_out",
                           None) is not None:
            return prev_exec(self, st)
        env = self.env
        acc = env.get(target)
        if type(acc) is not _nd or acc.shape != (1, 1) \
                or acc.dtype is not _f64:
            return prev_exec(self, st)
        base = env.get(base_name)
        if type(base) is not lazy_cls:
            return prev_exec(self, st)
        fields = base.fields
        if field not in fields \
                or base.shape == (1, 1) \
                or getattr(base, "_nd_shape", None) \
                is not None \
                or (len(fields) >= len(_FIT_FIELDS)
                    and _FIT_FIELDS <= set(fields)):
            return prev_exec(self, st)
        rows, cols = base.shape
        nelem = rows * cols
        col = base._cols1232[fields.index(field)]
        if type(col) is not _nd or col.dtype is not _f64 \
                or col.ndim != 1 or col.size != nelem \
                or not col.flags.c_contiguous \
                or not col.flags.writeable:
            return prev_exec(self, st)
        a = _bound(self, expr[1])
        step = _bound(self, expr[2]) \
            if expr[2] is not None else 1.0
        b = _bound(self, expr[3])
        if a is None or step is None or b is None \
                or step == 0.0 \
                or a != int(a) or step != int(step) \
                or b != int(b) \
                or abs(a) > 2 ** 53 or abs(b) > 2 ** 53:
            return prev_exec(self, st)
        count, colon_c = _colon_params(a, step, b)
        if count < _MIN_COUNT:
            return prev_exec(self, st)
        ai, stepi = int(a), int(step)
        last = ai + (count - 1) * stepi
        if not (1 <= ai <= nelem and 1 <= last <= nelem) \
                or float(ai) != _colon_value(
                    a, step, colon_c, count, 0) \
                or float(last) != _colon_value(
                    a, step, colon_c, count, count - 1):
            return prev_exec(self, st)
        dll = _ensure_kernel()
        if dll is None:
            return prev_exec(self, st)
        total = dll.seq1366(
            _addressof(_from_buffer(col)), ai - 1, stepi,
            count, float(acc.item()))
        if not _isfinite(total):
            # Non-finite accumulator/input or intermediate
            # overflow: predecessor's exact result stands.
            return prev_exec(self, st)
        env[target] = _array([[total]])
        env[loopvar] = _array([[float(last)]])
        HITS[0] += 1
        return None

    exec_accum_kernel._speed1366 = True
    PATCHED.update({"_exec": exec_accum_kernel})
    interp._exec = exec_accum_kernel
    _mr._speed1366_originals = ORIGINALS
    _mr._speed1366_patched = PATCHED
    _mr._speed1366_enabled = ENABLED
    _mr._speed1366_hits = HITS
    _mr._speed1366_state = STATE
    return {}
