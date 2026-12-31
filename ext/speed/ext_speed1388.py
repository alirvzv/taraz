"""Step 1388 (speed lane): top seat for the ready-vector
sum/mean form, reusing step 1359's calibrated x87 kernel.

Why: step 1383 read sum(vv) n=2000 at 30.9-32.8 us,
6.36-6.51x NumPy, but that bench never warmed the 1359
kernel (no TARAZ_SPEED1359_SYNC, kernel not ready during
the short run). Re-measured this step with the kernel
ready (fuzz/speed1388.py, loadavg ~2.5/4): Taraz 13.81 us
single-shot median, NumPy float64 5.75 us interleaved in
the same rounds (2.40x; float64 pairwise is not Taraz's
long-double rounding contract, a floor reference),
Octave 10.97 us (1.26x). Batch profile of the statement
(~10.2-10.3 us): kernel call 4.16-4.30 us (of which the
ctypes call itself ~0.85 us at n=16), shadow .m probe
os.access 1.20-1.22 us, pointer via c_double.from_buffer
~0.52 us, output array ~0.33-0.59 us; the rest is
interpreter dispatch and guard traversal through the
1381 (fft) and 1366 (struct-loop) _exec seats above 1359
(disabling both flags measured ~0.25 us). libc access()
(1.50 us) and os.stat on the directory (2.19-2.29 us)
were measured and rejected; the shadow probe stays
os.access on every call, so a sum.m appearing mid-session
takes effect on the next call exactly as in step 1359.

How: one _exec seat above step 1381 (load order by
basename) taking exactly step 1359's form -- top-level
y = sum(var) / y = mean(var), var an exact 2-D float64
ndarray, one dimension 1, the other >= 16 -- with step
1359's frame/profile/echo and shadow guards verbatim,
then calling the same calibrated kernel function object
from mr._speed1359_state (cached in the closure once
ready). Contiguity and writability are enforced by
ctypes.c_double.from_buffer itself (TypeError on strided
or read-only views, verified this step), so the flags
object is never built. The intervening seats have no
effect on this form (1366 takes only `for` statements,
1381 only fft calls; guard heads re-read this step).
Everything else delegates whole to the predecessor stack,
including: kernel not ready yet (the predecessor's 1359
seat starts the build), step 1359 disabled by its flag
or killswitch (this module does not even register when
mr._speed1359_state is absent), and a non-finite kernel
result (predecessor's exact inf/NaN stands, no hit).
Bit-identical by construction: same kernel, same
arguments, same target assignment as step 1359; the
guard test differentials pre/post bit-for-bit.
TARAZ_NO_SPEED1388=1 disables the patch;
mr._speed1388_enabled is the A/B/A flag,
mr._speed1388_hits counts takes (step 1359's hit counter
is incremented too, since its kernel did the work),
mr._speed1388_state mirrors the 1359 state dict.
mr.py is untouched.

Maintenance constraint, same class as step 1359: if core
_exec's assign branch or the sum/mean builtins grow a
new effect on this form, or a seat between 1359 and this
one starts affecting it, this layer must be re-audited.
When mr.py grows its own fast long-double sum, delete
this module together with ext_speed1359.py.
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]
HITS = [0]
STATE = {"status": "idle", "error": None, "calib": None}

_MIN_N = 16


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1388") == "1":
        return {}
    np = H["np"]
    import ctypes
    import math

    import mr as _mr

    state1359 = getattr(_mr, "_speed1359_state", None)
    if state1359 is None:
        # Step 1359 disabled/absent: no kernel to reuse,
        # install no seat at all.
        return {}
    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1388", False):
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
    _enabled1359 = _mr._speed1359_enabled
    _hits1359 = _mr._speed1359_hits
    _kernel = [None]

    def exec_sumvec_top(self, st):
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
        if len(argnodes) != 1:
            return prev_exec(self, st)
        a0 = argnodes[0]
        if a0[0] != "var" or a0[1] == "end":
            return prev_exec(self, st)
        env = self.env
        arr = env.get(a0[1])
        if type(arr) is not _nd or arr.dtype is not _f64:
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
        if n < _MIN_N:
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
        if not _enabled1359[0]:
            return prev_exec(self, st)
        fn = _kernel[0]
        if fn is None:
            if state1359["status"] != "ready":
                # Predecessor's 1359 seat starts the build.
                return prev_exec(self, st)
            fn = state1359["dll"].sum1359
            _kernel[0] = fn
            STATE.update(status="ready",
                         calib=state1359.get("calib"))
        try:
            ptr = _addressof(_from_buffer(arr))
        except TypeError:
            # Strided or read-only view: delegate whole.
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
        HITS[0] += 1
        return None

    exec_sumvec_top._speed1388 = True
    PATCHED.update({"_exec": exec_sumvec_top})
    interp._exec = exec_sumvec_top
    _mr._speed1388_originals = ORIGINALS
    _mr._speed1388_patched = PATCHED
    _mr._speed1388_enabled = ENABLED
    _mr._speed1388_hits = HITS
    _mr._speed1388_state = STATE
    return {}
