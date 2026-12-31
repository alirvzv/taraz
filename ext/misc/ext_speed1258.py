"""Step 1258 (speed lane): fast dispatch for the struct
shape/read builtins length, numel, fieldnames, isfield
and sum, above the eval_call wrapper chain.

Profiling this step (process_time medians, warm, n=2000,
after steps 1245 and 1251): build+readall
``s=sum([st.x])+sum([st.y])`` ~756 us, build+readall+
length ~940 us, build+shape ~685 us, build alone
~278 us. The remaining floor of the read arms is call
dispatch, not the builtin bodies and not the lazy
columns: in-script per-call cost over a plain assignment
is length ~53 us, numel ~43 us, fieldnames ~70 us,
isfield ~34 us, sum([st.x]) ~83 us, while the same
builtins called directly through mr.BUILTINS cost
14.4 / 5.7 / 26.4 / 1.2 / ~34 us (sum over a ready
2000-vector). Each in-script call traverses the stacked
eval_call wrappers, the stacked call_named wrappers
(each re-checking _find_plain_cached, ~1.6 us of
os.access, ~15 checks per readall+length run), core
_call_named resolution, and then the builtin's own
captured-predecessor chain. Step 1251 already removed
the install/evict dance inside the lazy hops; what is
left is the sheer number of layers every call pays.

This module seats on Interpreter.eval_call (side-effect
modules preload in load order; compat wrappers loaded
later seat above it and still run first, and everything
below it is what a fast-path call skips) and takes
exactly five names in narrow, pure argument shapes:

- length/numel/fieldnames of a plain variable holding a
  lazy struct array (step 1232), a plain StructArray,
  or (length/numel only) a numeric/bool ndarray;
- isfield of such a struct variable and a string
  literal;
- sum of a numeric/bool ndarray variable, or of a
  matrix literal whose every cell is a plain field read
  on a lazy base with a float64/bool column (the step
  1245 assembly shape).

For a lazy base, length/numel/isfield/fieldnames are
answered directly from the column buffers and field
list -- the same values the builtin chain computes,
without materializing (``.data`` is never touched, so
the base stays lazy exactly as before). For an ndarray,
length/numel are answered from the shape. Everything
else in the gate -- plain StructArray shape queries and
both sum shapes -- is dispatched straight to
mr.BUILTINS[name], the identical function core
_call_named ends at, skipping only the wrapper layers
between eval_call and it. Sum keeps the core accurate
accumulation untouched.

The gate mirrors core resolution order before it fires:
single requested output; the name is not a variable in
env (a variable shadows a builtin, handles and struct
callables included); no nested function, frame-local
subfunction or current-class static method of the name;
the name is not a loaded user function or class; no
imports are in scope; and _find_plain_cached(name) is
None, so a shadowing .m file still wins exactly as in
MATLAB. The argument shapes taken are pure (a variable
read, a string literal, field reads on a lazy base), so
checking shadowing before evaluating the arguments is
unobservable: no argument side effect can create the
shadowing file or binding between the check and the
call, which is the one ordering difference from core
eval_call. Any other shape -- a shadowed name, a
multi-output request, a class object, a cell, a string,
a computed argument, a missing field, a ragged matrix
-- delegates whole to the predecessor eval_call, so
semantics and errors stay exactly the pre-step ones.

Honesty constraint: this deletes dispatch layers, it
does not defer work -- no materialization is postponed
that was not already deferred by step 1232, and the
direct answers are the values the chain computes from
the same buffers. The durable fix belongs in core: a
single resolution pass in eval_call/_call_named instead
of per-layer re-checks, or chain collapsing for
overridden builtins; this module then becomes a no-op
and can be deleted. mr.py is untouched this step (the
compat lane owns it this run); the core patch that
would subsume this is recorded in
notes/aot/aot1258-fa.md.

Maintenance constraint, same class as steps 1141-1251:
a future eval_call/call_named wrapper that would act on
these five names with these argument shapes must be
re-audited here, because a fast-path call skips every
layer below this one.

TARAZ_NO_SPEED1258=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1258_originals / mr._speed1258_patched, and
mr._speed1258_enabled is a one-element flag list:
clearing it makes the wrapper delegate whole, which is
how fuzz/bench1258.py interleaves pre/post arms in one
process without stripping the wrapper layers seated
above this one (toggling Interpreter.eval_call itself
would remove those layers from both arms). The pre arm
is then the full pre-step stack plus one flag check.
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

_NAMES = frozenset(
    ("length", "numel", "fieldnames", "isfield", "sum"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1258") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.eval_call, "_speed1258", False):
        return {}
    prev_eval_call = interp.eval_call
    ORIGINALS.update({"eval_call": prev_eval_call})

    lazy_cls = getattr(_mr, "_LazyStructArray1232", None)
    struct_cls = _mr.StructArray
    cell_cls = _mr.CellArray
    ndarray = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)

    def _matrix_lazy_ok(env, node):
        """True for a matrix literal whose every cell is a
        plain field read on a lazy base with a float64 or
        bool column (the step 1245 shape); the assembled
        value is then a float64/bool ndarray and sum over
        it is the core builtin's own case."""
        if lazy_cls is None:
            return False
        rows = node[1]
        if not rows:
            return False
        width = None
        for row in rows:
            if not row:
                return False
            row_width = 0
            for cell in row:
                if type(cell) is not tuple \
                        or len(cell) < 3 \
                        or cell[0] != "field" \
                        or type(cell[1]) is not tuple \
                        or len(cell[1]) != 2 \
                        or cell[1][0] != "var" \
                        or type(cell[2]) is not str \
                        or (len(cell) > 3
                            and cell[3] is not False):
                    return False
                base = env.get(cell[1][1])
                if type(base) is not lazy_cls:
                    return False
                fields = base.fields
                if cell[2] not in fields:
                    return False
                col = base._cols1232[fields.index(cell[2])]
                if col.dtype != _f64 and col.dtype != _bool:
                    return False
                row_width += col.shape[0]
            if width is None:
                width = row_width
            elif row_width != width:
                return False
        return True

    def eval_call(self, name, argnodes):
        if not ENABLED[0] or name not in _NAMES \
                or self._nout_stack[-1] != 1 \
                or name in self.env:
            return prev_eval_call(self, name, argnodes)
        env = self.env
        # Argument gate first (pure reads only); the
        # shadowing checks below then run once, not once
        # per wrapper layer.
        direct = None  # (kind, value, extra) answered here
        dispatch = False  # straight to mr.BUILTINS[name]
        if name == "isfield":
            if len(argnodes) != 2 \
                    or argnodes[0][0] != "var" \
                    or argnodes[1][0] != "str" \
                    or type(argnodes[1][1]) is not str:
                return prev_eval_call(self, name, argnodes)
            value = env.get(argnodes[0][1])
            if type(value) is lazy_cls and value._cols1232:
                direct = ("isfield", value, argnodes[1][1])
            elif type(value) is struct_cls:
                dispatch = True
            else:
                return prev_eval_call(self, name, argnodes)
        elif len(argnodes) != 1:
            return prev_eval_call(self, name, argnodes)
        elif argnodes[0][0] == "var":
            value = env.get(argnodes[0][1])
            if type(value) is lazy_cls and value._cols1232:
                if name == "sum":
                    return prev_eval_call(
                        self, name, argnodes)
                direct = (name, value, None)
            elif type(value) is struct_cls:
                if name == "sum":
                    return prev_eval_call(
                        self, name, argnodes)
                dispatch = True
            elif type(value) is ndarray \
                    and value.dtype.kind in "biufc":
                if name == "fieldnames":
                    return prev_eval_call(
                        self, name, argnodes)
                if name == "sum":
                    dispatch = True
                else:
                    direct = (name, value, None)
            else:
                return prev_eval_call(self, name, argnodes)
        elif name == "sum" and argnodes[0][0] == "matrix" \
                and _matrix_lazy_ok(env, argnodes[0]):
            dispatch = True
        else:
            return prev_eval_call(self, name, argnodes)
        # Core resolution order, checked once: nested and
        # frame-local functions, current-class static
        # methods, loaded user functions and classes,
        # imports, and a shadowing .m file all win over
        # the builtin, so any of them delegates whole.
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
        if direct is not None:
            kind, value, extra = direct
            if kind == "fieldnames":
                return cell_cls(
                    [[field] for field in value.fields])
            if kind == "isfield":
                return np.array([[extra in value.fields]])
            if type(value) is ndarray:
                if kind == "numel":
                    return np.array([[float(value.size)]])
                shape = value.shape
                # the chain answers 0 for any empty array,
                # even zeros(0,3); max(shape) only when
                # nonempty (1 for a 0-d scalar)
                if not shape:
                    return np.array([[1.0]])
                return np.array(
                    [[float(max(shape))
                      if value.size else 0.0]])
            n = len(value._cols1232[0])
            # Lazy arrays are 1xn: length and numel are n
            # (0 for 1x0), as the builtin chain answers.
            return np.array([[float(n)]])
        args = self._eval_args(argnodes)
        return _mr.BUILTINS[name](self, args)

    eval_call._speed1258 = True
    PATCHED.update({"eval_call": eval_call})
    interp.eval_call = eval_call
    _mr._speed1258_originals = ORIGINALS
    _mr._speed1258_patched = PATCHED
    _mr._speed1258_enabled = ENABLED
    return {}
