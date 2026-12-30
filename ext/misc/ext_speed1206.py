"""Step 1206 (speed lane): small-fft dispatch, seventh cut.

Step 1136 left the statement y=fft(x); at 12.4/12.9/15.8/
24.3 us per call for n=16/64/256/1024 in this step's
re-measure (interleaved medians, process_time, seeded row
vectors, parallel lanes running; NumPy same run 2.2/2.8/
5.1/14.3 us, so the recorded 0.036 ms against 0.015 ms
has narrowed to 0.024 against 0.014 at n=1024 and the
small end is 5.5x NumPy at n=16). The remainder at n=16
decomposes as: snap ~5.8 (four NumPy calls over 32
components), pocketfft c2c ~1.7, the fft.m shadow access
~1.2, and statement/argument/shadow layers the rest.
Two attacks were measured and rejected this step: an
eval-level wrapper taking the call node (1.00x -- step
1136's _exec layer already takes the statement before
eval sees it, so the wrapper only added its gate), and
a pure-Python snap loop (wins only at n=8, loses from
n=16; preallocated snap buffers also lost, slice and
thread-local overhead above the allocation saved).

This module seats one _exec replacement above step
1136's (load order by basename; ext_speed_fft1024 still
seats the builtin below, untouched) taking exactly the
narrowest common form with a leaner gate than 1136's
general taken logic: a top-level assign whose right side
is fft(var), one plain variable argument, exact 2-D
float64/complex128, non-empty, under 2048 elements.
The shadow order is 1136's at top level -- env,
functions, classes, imports, then fft.m existence in
the current folder and each _path entry, re-tested on
every call so an fft.m appearing mid-loop takes effect
on the next call exactly as before. Anything wider --
inside a function frame, profile on, echo pending,
imports present, ifft, extra arguments, single/logical/
empty/large input, a shadowed fft -- delegates whole to
the captured predecessor, which is step 1136's layer,
so the exact result or error stands. The transform is
1136's verbatim (direct pocketfft c2c probed on first
use, component-max snap) except the snap maximum is
np.maximum.reduce, measured 0.3-0.4 us under
ndarray.max() at these sizes, same value including
NaN/Inf propagation; output is bit-identical to the
pre-step statement on every taken form (guard in
tests/aot/test_aot1206.py, bench fuzz/bench1206.py).

Measured after (fuzz/bench1206.py, same script,
interleaved pre/post/production/NumPy, medians of 25
rounds): n=16 12.6 -> 10.6 us real and 11.8 -> 9.9
complex (1.19x), n=64 1.15-1.18x, n=256 1.14x, n=1024
24.7 -> 22.0 us (1.10-1.12x); post against NumPy 4.8x
at n=16 narrowing to 1.5x at n=1024; controls flat.
The snap scan remains the floor and a product decision
since step 1012; removing it is not done here. Startup
re-measured this step: import+trivial run 0.36-0.40 s
median of fresh processes; the CLI script path read
~1.9 s median under parallel-lane tree churn (the lazy
index rebuilds as sibling lanes add files), not
comparable to the recorded 0.82-1.17 s band until the
tree settles. See notes/aot/speed1206-fa.md.

Maintenance constraint, same class as step 1136: if
core _exec's assign branch or 1136's taken logic grows
a new effect on this form, this layer must be
re-audited, because it replicates that result.
TARAZ_NO_SPEED1206=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1206_originals / mr._speed1206_patched so
fuzz/bench1206.py can interleave pre/post arms in one
process; the pre arm is exactly the behaviour before
this step. When mr.py's own dispatch grows this fast
path, this module becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1206") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1206", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _c128 = np.dtype(np.complex128)
    _abs = np.abs
    _maxred = np.maximum.reduce
    _inf = float("inf")
    _vf = np.float64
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

    def exec_lean(self, st):
        if st[0] != "assign":
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call" or rhs[1] != "fft":
            return prev_exec(self, st)
        argnodes = rhs[2]
        if len(argnodes) != 1 or argnodes[0][0] != "var" \
                or argnodes[0][1] == "end" \
                or self._frames or self._profile_on \
                or (self._echo_results and st[-1] is not True):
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
        c2c = _c2c[0]
        if c2c is None:
            c2c = _c2c[0] = _probe_c2c()
        if not c2c:
            return prev_exec(self, st)
        rows, cols = arr.shape
        dim = 1 if rows == 1 and cols != 1 else 0
        z = c2c(arr, (dim,), True, 0)
        v = z.view(_vf)
        if v.flags.c_contiguous:
            v = v.ravel()
        av = _abs(v)
        m = _maxred(av)
        if 0.0 < m < _inf:
            v[av <= 1e-12 * m] = 0.0
        else:
            v[v == 0.0] = 0.0
        target = st[1]
        old = env.get(target)
        if old is None or type(old) is _nd:
            env[target] = z
        else:
            self._set_var(target, z)
        return None

    exec_lean._speed1206 = True
    PATCHED.update({"_exec": exec_lean})
    interp._exec = exec_lean
    _mr._speed1206_originals = ORIGINALS
    _mr._speed1206_patched = PATCHED
    return {}
