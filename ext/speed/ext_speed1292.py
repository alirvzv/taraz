"""Step 1292 (speed lane): single-argument reduction
dispatch -- y = name(x) for sum/mean/prod/min/max on an
exact 2-D float64 variable.

Profiling this step (same-script loops, n=16, medians;
notes/speed/speed1292-fa.md): the scalar struct-field
gap closed at step 1289 (0.07 us/read) is no longer the
hot dispatch. The next measured one is the general
builtin reduction call in a loop: prod 127.9, min 116.2,
max 110.2, mean 78.3, sum 32.6 us/call at n=16, against
abs 5.66 (step 1285's seat) and fft 12.7. cProfile puts
the cost in the builtin bodies themselves, not only in
dispatch: _minmax_builtin's pick_slice runs many NumPy
passes per slice (missing mask, key pair, where, min,
flatnonzero, candidate gather) and _scaled_prod runs a
generic moveaxis/reshape/frexp/block pipeline; mean also
pays the weights extraction scan before _accurate_sum.

This module seats one _exec replacement above step
1289's (load order by basename; compat _exec wrappers
still run first) taking exactly step 1285's narrow form
for these five names: a top-level assign whose right
side is name(var), one plain variable argument holding
an exact non-empty 2-D float64 ndarray. The shadow
order is 1285's: env, functions, classes, imports, then
<name>.m existence in the current folder and each _path
entry, re-tested on every call so a shadowing .m file
appearing mid-loop takes effect on the next call exactly
as before. Anything wider -- inside a function frame,
profile on, echo pending, imports present, extra
arguments (dim/vecdim/'all'/nanflag/weights forms),
multi-output, complex/single/integer/logical/char/
sparse/struct/table input, empty input, a shadowed
name -- delegates whole to the captured predecessor
before any mutation, so the exact result, partial
effects and error stand.

The answers are core's verbatim for this input class,
along the first non-singleton dimension (axis 1 only
for a row vector with more than one column, else axis
0, exactly _first_nonsingleton on a 2-D shape):
- sum/mean: _accurate_sum's own call, np.sum with
  dtype=longdouble and keepdims, mean dividing by the
  axis count in long double before the single rounding
  to float, under errstate ignore.
- prod: _scaled_prod's arithmetic: frexp split,
  mantissas multiplied in long double in core's
  512-blocks with frexp renormalisation between blocks
  (the single-block case folds core's unit carry in,
  exact), exponents summed, one ldexp, rounded once to
  float. The mat core builds by moveaxis/reshape is arr
  itself for a row vector and arr.T for axis 0, the same
  logical matrix, so the frexp output and the reduction
  order are identical at any axis length. A non-finite
  mantissa product means an Inf/NaN factor was present
  (finite mantissas in [0.5, 1) cannot overflow), and
  that case delegates whole, keeping core's plain-
  product result for 0*Inf and NaN payloads.
- min/max: core's omitnan default and first-occurrence
  extremum, computed by a strict-comparison scan that
  skips NaN and keeps the first extremal value (so the
  sign of a zero extremum is the first one's, as
  pick_slice's first candidate gives); an all-NaN slice
  yields its first element, as core. Taken only while
  the axis length is at most 1024 and numel at most
  16384, the measured region where the scan beats
  pick_slice's NumPy passes; wider delegates.

Output is bit-identical to the pre-step statement on
every taken form (guard in tests/speed/test_speed1292.py,
bench fuzz/bench1292.py). No new dependency.

Honesty constraint: this deletes dispatch and generic-
pipeline layers, it does not defer or approximate the
reduction; every element is read. The durable fix
belongs in core dispatch and in leaner _minmax_builtin/
_scaled_prod small-input paths; this module then
becomes a no-op and can be deleted. mr.py is untouched
this step.

Maintenance constraint, same class as steps 1136-1289:
if core _exec's assign branch or the sum/mean/prod/
min/max builtins grow a new effect on this form, this
layer must be re-audited, because it replicates that
result. TARAZ_NO_SPEED1292=1 disables the patch
entirely. The captured predecessor and seated wrapper
are exposed as mr._speed1292_originals /
mr._speed1292_patched, and mr._speed1292_enabled is a
one-element flag list: clearing it makes the wrapper
delegate whole, which is how fuzz/bench1292.py
interleaves pre/post arms in one process (the pre arm
is the full current stack, plus one flag check).
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

_NAMES = frozenset(("sum", "mean", "prod", "min", "max"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1292") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1292", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _ld = np.longdouble
    _sum = np.sum
    _prod = np.prod
    _frexp = np.frexp
    _ldexp = np.ldexp
    _isfinite = np.isfinite
    _errstate = np.errstate
    _array = np.array

    def exec_reduce(self, st):
        if not ENABLED[0] or st[0] != "assign":
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call" or rhs[1] not in _NAMES \
                or type(st[1]) is not str:
            return prev_exec(self, st)
        name = rhs[1]
        argnodes = rhs[2]
        if len(argnodes) != 1 or argnodes[0][0] != "var" \
                or argnodes[0][1] == "end":
            return prev_exec(self, st)
        env = self.env
        var = argnodes[0][1]
        if var not in env:
            return prev_exec(self, st)
        arr = env[var]
        if type(arr) is not _nd or arr.ndim != 2 \
                or arr.dtype is not _f64 or arr.size == 0:
            return prev_exec(self, st)
        rows, cols = arr.shape
        axis = 1 if rows == 1 and cols > 1 else 0
        # Size caps delegate before the frame/echo and
        # shadow checks, so a delegated wide call pays
        # no .m probes; the taken form still passes
        # every check below.
        if (name == "min" or name == "max") \
                and (arr.shape[axis] > 1024
                     or arr.size > 16384):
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
                    _access(_join(entry, name + ".m"), _F_OK)
                    for entry in self._path)):
            return prev_exec(self, st)
        if name == "sum" or name == "mean":
            with _errstate(all="ignore"):
                total = _sum(arr, axis=axis, keepdims=True,
                             dtype=_ld)
                if name == "mean":
                    total = total / arr.shape[axis]
                out = total.astype(float)
        elif name == "prod":
            mat = arr if axis == 1 else arr.T
            mant, expo = _frexp(mat)
            with _errstate(all="ignore"):
                if mat.shape[1] <= 512:
                    # Core's single block with its unit
                    # carry folded in (1*prod, 0+sum are
                    # exact), same reduction order.
                    carry_m = _prod(mant.astype(_ld),
                                    axis=1)
                    if not _isfinite(carry_m).all():
                        return prev_exec(self, st)
                    carry_e = _sum(expo, axis=1)
                    carry_m, extra = _frexp(carry_m)
                    carry_e = carry_e + extra
                else:
                    # Core's block loop verbatim, so the
                    # renormalised rounding sequence is
                    # identical at any axis length.
                    carry_m = np.ones(mat.shape[0],
                                      dtype=_ld)
                    carry_e = np.zeros(mat.shape[0],
                                       dtype=np.int64)
                    for start in range(0, mat.shape[1],
                                       512):
                        block = slice(start, start + 512)
                        carry_m = carry_m * _prod(
                            mant[:, block].astype(_ld),
                            axis=1)
                        if not _isfinite(carry_m).all():
                            return prev_exec(self, st)
                        carry_e = carry_e + _sum(
                            expo[:, block], axis=1)
                        carry_m, extra = _frexp(carry_m)
                        carry_e = carry_e + extra
                out = _ldexp(carry_m,
                             carry_e).astype(float)
            out = out.reshape((1, 1) if axis == 1
                              else (1, cols))
        else:
            slices = (arr[0].tolist(),) if axis == 1 \
                else arr.T.tolist()
            vals = []
            if name == "max":
                for col in slices:
                    best = None
                    for v in col:
                        if v == v and (best is None
                                       or v > best):
                            best = v
                    vals.append(col[0] if best is None
                                else best)
            else:
                for col in slices:
                    best = None
                    for v in col:
                        if v == v and (best is None
                                       or v < best):
                            best = v
                    vals.append(col[0] if best is None
                                else best)
            out = _array([vals])
        target = st[1]
        old = env.get(target)
        if old is None or type(old) is _nd:
            env[target] = out
        else:
            self._set_var(target, out)
        return None

    exec_reduce._speed1292 = True
    PATCHED.update({"_exec": exec_reduce})
    interp._exec = exec_reduce
    _mr._speed1292_originals = ORIGINALS
    _mr._speed1292_patched = PATCHED
    _mr._speed1292_enabled = ENABLED
    return {}
