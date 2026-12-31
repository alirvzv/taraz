"""Step 1264 (speed lane): sum/mean of a single lazy
struct field read, answered directly from the column
buffer, above the eval_call wrapper chain.

Profiling this step (process_time medians, warm,
n=2000, after step 1258): build+readall
``s=sum([st.x])+sum([st.y])`` ~626 us against build
alone ~277 us; amplified in a loop, each sum([st.x])
costs ~55 us, of which the assembled matrix literal
[st.x] is ~9.4 us in-script (the copy itself is
1.2 us), mr.BUILTINS['sum'] on the ready 1x2000 vector
is 29.7 us, and the core accurate accumulation inside
it (_accurate_sum: long-double np.sum, rounded once)
is 24.8 us against 16.7 us for the bare np.sum call
it wraps -- the rest is errstate, type checks, the
divide and the astype, plus ~5 us of builtin-override
chain above _reduce_builtin and the step-1258 gate
(including its ~1.5 us _find_plain_cached os.access).
The long-double accumulation itself is the accuracy
contract of step 27 and is not touched: a float64
np.sum would be 3.9 us and would silently give back
the small terms beside a large one that step 27
protected.

This module seats on Interpreter.eval_call (side-effect
modules preload in load order; this file sorts after
ext_speed1258, so it seats above it, and compat
wrappers loaded later still run first) and takes
exactly two names in one narrow, pure argument shape:
sum or mean of a matrix literal with a single row and
a single cell, that cell a plain field read on a lazy
struct base (step 1232) whose column is float64 or
bool with at least two elements. The answer is the
identical computation the chain performs on the
assembled 1xn row -- np.sum over axis 1 of the column
reshaped to (1, n), dtype longdouble, divided by n
for mean, astype(float), under errstate ignore -- so
the result is bit-identical to _accurate_sum on the
assembled array (same values, shape, strides and
dtype into the same numpy call; verified bit-for-bit
on adversarial cancellation data in the guard). What
is skipped is only work that produces nothing: the
matrix-literal evaluation and its copy of the column,
the step-1258 gate, the builtin-override chain, and
_reduce_builtin's argument parsing for a shape already
known. No materialization is deferred that step 1232
did not already defer: the base stays lazy, .data is
never touched, and the sum is computed in full.

The gate mirrors core resolution order before it
fires, exactly as step 1258: single requested output;
the name is not a variable in env; no nested function,
frame-local subfunction or current-class static method
of the name; the name is not a loaded user function or
class; no imports are in scope; and
_find_plain_cached(name) is None, so a shadowing .m
file still wins. The argument shape taken is pure (a
field read on a lazy base), so checking shadowing
before evaluating it is unobservable. Every other
shape -- a dim or omitnan argument, multi-cell or
multi-row matrix, computed argument, missing field,
non-lazy base, other column dtype, fewer than two
elements (where core returns a copy, bool dtype
included), shadowed name, multi-output request --
delegates whole to the predecessor eval_call, so
semantics and errors stay exactly the pre-step ones.

Honesty constraint: this deletes dispatch and copy
layers, it does not defer or approximate the sum; the
accumulation is the core long-double one, bit for
bit. The durable fix belongs in core (a single
resolution pass in eval_call/_call_named, and
_reduce_builtin answering a known vector shape without
re-parsing); this module then becomes a no-op and can
be deleted. mr.py is untouched this step (the compat
lane owns it this run).

Maintenance constraint, same class as steps
1141-1258: a future eval_call/call_named wrapper or
sum/mean builtin override that would act on this
shape must be re-audited here, because a fast-path
call skips every layer below this one.

TARAZ_NO_SPEED1264=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1264_originals / mr._speed1264_patched, and
mr._speed1264_enabled is a one-element flag list:
clearing it makes the wrapper delegate whole, which is
how fuzz/bench1264.py interleaves pre/post arms in one
process (the pre arm is the full current-HEAD stack,
step 1258 included, plus one flag check).
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

_NAMES = frozenset(("sum", "mean"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1264") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.eval_call, "_speed1264", False):
        return {}
    prev_eval_call = interp.eval_call
    ORIGINALS.update({"eval_call": prev_eval_call})

    lazy_cls = getattr(_mr, "_LazyStructArray1232", None)
    if lazy_cls is None:
        return {}
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)
    _ld = np.longdouble

    def eval_call(self, name, argnodes):
        if not ENABLED[0] or name not in _NAMES \
                or len(argnodes) != 1 \
                or self._nout_stack[-1] != 1 \
                or name in self.env:
            return prev_eval_call(self, name, argnodes)
        node = argnodes[0]
        if node[0] != "matrix":
            return prev_eval_call(self, name, argnodes)
        rows = node[1]
        if len(rows) != 1 or len(rows[0]) != 1:
            return prev_eval_call(self, name, argnodes)
        cell = rows[0][0]
        if type(cell) is not tuple or len(cell) < 3 \
                or cell[0] != "field" \
                or type(cell[1]) is not tuple \
                or len(cell[1]) != 2 \
                or cell[1][0] != "var" \
                or type(cell[2]) is not str \
                or (len(cell) > 3 and cell[3] is not False):
            return prev_eval_call(self, name, argnodes)
        base = self.env.get(cell[1][1])
        if type(base) is not lazy_cls or not base._cols1232:
            return prev_eval_call(self, name, argnodes)
        fields = base.fields
        if cell[2] not in fields:
            return prev_eval_call(self, name, argnodes)
        col = base._cols1232[fields.index(cell[2])]
        if (col.dtype != _f64 and col.dtype != _bool) \
                or col.shape[0] < 2:
            return prev_eval_call(self, name, argnodes)
        # Core resolution order, checked once (as step
        # 1258): nested and frame-local functions,
        # current-class static methods, loaded user
        # functions and classes, imports, and a
        # shadowing .m file all win over the builtin.
        if name in self.functions or name in self.classes \
                or self._imports or self._import_wildcards:
            return prev_eval_call(self, name, argnodes)
        if self._frames:
            if self._find_nested(name) is not None \
                    or self._frames[-1].get(
                        "locals", {}).get(name) is not None:
                return prev_eval_call(self, name, argnodes)
            cur = self._current_class()
            if cur is not None and name in cur.methods \
                    and cur.methods[name].static:
                return prev_eval_call(self, name, argnodes)
        if self._find_plain_cached(name) is not None:
            return prev_eval_call(self, name, argnodes)
        # The identical computation _accurate_sum runs
        # on the assembled 1xn row: long-double sum over
        # axis 1, mean dividing in long double, rounded
        # once to float.
        with np.errstate(all="ignore"):
            total = np.sum(col.reshape(1, -1), axis=(1,),
                           keepdims=True, dtype=_ld)
            if name == "mean":
                total = total / col.shape[0]
            return total.astype(float)

    eval_call._speed1264 = True
    PATCHED.update({"eval_call": eval_call})
    interp.eval_call = eval_call
    _mr._speed1264_originals = ORIGINALS
    _mr._speed1264_patched = PATCHED
    _mr._speed1264_enabled = ENABLED
    return {}
