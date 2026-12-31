"""Step 1396 (speed lane): one lean top _exec seat for the
two ready forms steps 1381 (small fft) and 1388 (ready
vector sum/mean) already take, reusing their kernels.

Why: re-measured at HEAD step1393 before any change
(batch medians, process_time, loadavg ~0.8-2.2 on 4
cores): y=fft(x); n=16 costs 7.66-7.80 us against NumPy
fft 2.29-2.36 us (~3.3x) and out=sum(vv); n=2000 costs
9.60 us against NumPy float64 sum 3.94 us (2.44x; float64
pairwise is not Taraz's long-double rounding contract, a
floor reference). The fft statement's measured parts:
pocketfft c2c 1.69 us, c2c + Rust snap 3.05 us, shadow
fft.m probe os.access 1.18-1.28 us (syscall floor in this
VM: libc access with a cached buffer 2.00 us, dir_fd
1.26 us, os.stat 2.26 us, getcwd 1.06 us -- all measured
and rejected, the per-call probe stays), and the rest is
dispatch: the statement traverses step 1388's seat
(name mismatch), then step 1381's guards, its
_ensure_kernel state check, dll attribute lookup and
z.flags construction (0.20 us) on every call. A lean-seat
prototype above the stack (same guards, cached c2c and
snap function, contiguity enforced by c_double.from_buffer
instead of the flags object) measured 7.73 -> 6.81 us
interleaved A/B/A (1.13x), but taxed the sum form
~0.25 us (9.42 -> 9.70 us) by sitting above step 1388.
So this seat takes BOTH forms in one inlined dispatch:
fft exactly as step 1381 and sum/mean exactly as step
1388, so neither form pays an extra seat traversal and
each gets the lean guard path.

How: one _exec seat above step 1388 (load order by
basename) dispatching on the call name, both branches
inlined so no extra call sits on the hot path. Guards
are steps 1381/1388 verbatim in effect (top-level
assign, plain string target, one plain variable
argument, frame/profile/echo, shadow env/functions/
classes/imports and <name>.m in the current folder and
each _path entry re-tested on every call, exact ndarray
dtype/shape windows); only the order of side-effect-free
checks and the caching differ: the snap and sum kernel
function objects and the probed pocketfft c2c are cached
in the closure once ready, and a non-contiguous or
read-only fft result takes step 1206's NumPy snap on
the same z (step 1381's fallback verbatim). Everything
else delegates whole to the predecessor stack,
including: kernel not ready yet (the predecessor seat
starts the build), predecessor disabled by flag or
killswitch (this module registers no seat when both
predecessor states are absent, and a form whose
predecessor is absent or flag-disabled is never taken
here, so steps 1381/1388 A/B toggles and killswitches
keep their meaning), and a non-finite sum result
(predecessor's exact inf/NaN stands, no hit).
Bit-identical by construction: same c2c, same snap
kernel, same sum kernel, same arguments, same target
assignment as steps 1381/1388; the guard test
differentials pre/post bit-for-bit on both forms.
TARAZ_NO_SPEED1396=1 disables the patch;
mr._speed1396_enabled is the A/B/A flag,
mr._speed1396_hits counts takes (the predecessor hit
counters are incremented too, since their kernels did
the work), mr._speed1396_state mirrors readiness.
mr.py is untouched.

Maintenance constraint, same class as steps 1381/1388:
if core _exec's assign branch, step 1206/1359 taken
logic or the snap/sum contracts grow a new effect on
these forms, or a seat between 1381/1388 and this one
starts affecting them, this layer must be re-audited.
When mr.py grows its own fast small-fft and long-double
sum paths, delete this module together with
ext_speed1381.py and ext_speed1388.py.
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]
HITS = [0]
STATE = {"status": "idle", "error": None, "calib": None}

_MIN_N = 16


def _snap_numpy(np, z):
    # غلام: اسنپ نامپای گام ۱۲۰۶ عیناً، فقط برای نتیجهٔ
    # غیرپیوسته/فقط‌خواندنی c2c (شاخهٔ fallback گام ۱۳۸۱).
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


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1396") == "1":
        return {}
    np = H["np"]
    import ctypes
    import math

    import mr as _mr

    state1381 = getattr(_mr, "_speed1381_state", None)
    state1388 = getattr(_mr, "_speed1388_state", None)
    state1359 = getattr(_mr, "_speed1359_state", None)
    if state1381 is None and state1388 is None:
        # Both predecessors disabled/absent: no kernel to
        # reuse, install no seat at all.
        return {}
    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1396", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    # غلام: همهٔ ارجاع‌های داغ در closure کش می‌شن تا هر
    # فراخوان lookup اضافه نده؛ گاردها عین ۱۳۸۱/۱۳۸۸ن.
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
    _enabled1381 = getattr(_mr, "_speed1381_enabled", None)
    _hits1381 = getattr(_mr, "_speed1381_hits", None)
    _enabled1388 = getattr(_mr, "_speed1388_enabled", None)
    _hits1388 = getattr(_mr, "_speed1388_hits", None)
    _enabled1359 = getattr(_mr, "_speed1359_enabled", None)
    _hits1359 = getattr(_mr, "_speed1359_hits", None)
    _snap = [None]    # cached step-1381 snap kernel fn
    _c2c = [None]     # None = unprobed, False = unavailable
    _sumk = [None]    # cached step-1359 sum kernel fn
    _dims = ((0,), (1,))  # غلام: تاپل بُعد c2c کش‌شده

    def _probe_c2c():
        # غلام: همان پروب نخستین‌استفادهٔ گام ۱۳۸۱.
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

    def exec_top1396(self, st):
        # غلام: هر دو شاخه اینلاینن تا فراخوان اضافه روی
        # مسیر داغ نیفته؛ گاردها عین ۱۳۸۱/۱۳۸۸.
        if not ENABLED[0] or st[0] != "assign" \
                or type(st[1]) is not str:
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call":
            return prev_exec(self, st)
        name = rhs[1]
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
            if not 0 < rows * cols < 2048 \
                    or (arr.dtype is not _f64
                        and arr.dtype is not _c128) \
                    or state1381 is None \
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
            snap = _snap[0]
            if snap is None:
                if state1381["status"] != "ready":
                    # Predecessor's 1381 seat starts build.
                    return prev_exec(self, st)
                snap = state1381["dll"].snap1381
                _snap[0] = snap
                STATE.update(status="ready",
                             calib=state1381.get("calib"))
            c2c = _c2c[0]
            if c2c is None:
                c2c = _c2c[0] = _probe_c2c()
            if not c2c:
                return prev_exec(self, st)
            dim = 1 if rows == 1 and cols != 1 else 0
            z = c2c(arr, _dims[dim], True, 0)
            try:
                snap(_addressof(_from_buffer(z)),
                     rows * cols * 2)
            except TypeError:
                # Non-contiguous/read-only result: step
                # 1206's NumPy snap on same z, as in 1381.
                _snap_numpy(np, z)
            target = st[1]
            old = env.get(target)
            if old is None or type(old) is _nd:
                env[target] = z
            else:
                self._set_var(target, z)
            _hits1381[0] += 1
            HITS[0] += 1
            return None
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
            if n < _MIN_N or arr.dtype is not _f64:
                return prev_exec(self, st)
            if state1388 is None or state1359 is None \
                    or not _enabled1388[0] \
                    or not _enabled1359[0] \
                    or self._frames or self._profile_on \
                    or (self._echo_results
                        and st[-1] is not True):
                return prev_exec(self, st)
            if name in env \
                    or name in self.functions \
                    or name in self.classes \
                    or self._imports \
                    or self._import_wildcards \
                    or _access(name + ".m", _F_OK) \
                    or (self._path and any(
                        _access(_join(entry, name + ".m"),
                                _F_OK)
                        for entry in self._path)):
                return prev_exec(self, st)
            fn = _sumk[0]
            if fn is None:
                if state1359["status"] != "ready":
                    # Predecessor seats start the build.
                    return prev_exec(self, st)
                fn = state1359["dll"].sum1359
                _sumk[0] = fn
                STATE.update(status="ready",
                             calib=state1359.get("calib"))
            try:
                ptr = _addressof(_from_buffer(arr))
            except TypeError:
                # Strided or read-only view: delegate.
                return prev_exec(self, st)
            val = fn(ptr, n, n if name == "mean" else 1)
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
            HITS[0] += 1
            return None
        return prev_exec(self, st)

    exec_top1396._speed1396 = True
    PATCHED.update({"_exec": exec_top1396})
    interp._exec = exec_top1396
    _mr._speed1396_originals = ORIGINALS
    _mr._speed1396_patched = PATCHED
    _mr._speed1396_enabled = ENABLED
    _mr._speed1396_hits = HITS
    _mr._speed1396_state = STATE
    return {}
