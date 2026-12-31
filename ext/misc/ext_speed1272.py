"""Step 1272 (speed lane): scalar struct element and
field reads -- st(i), st(i).x, st(i,j).x -- answered
directly from the lazy column or the plain grid, above
the eval wrapper chain.

Profiling this step (process_time medians, warm,
n=2000, after step 1264): the build+readall arm's
remaining floor is construction plus the long-double
accumulation, but the scalar read path beside it is
two orders of magnitude off: ``s=0; for i=1:2000,
s=s+st(i).x; end`` after a struct() build costs
~159 ms (~77 us per access) against ~0.32 ms for the
same loop over a numeric vector and ~5 ms over a
scalar struct's s.x. One st(1).x is ~44 us in a parsed
interpreter, st(1) alone ~37 us, length(st) ~27 us,
sin(1) ~30 us, a=1+1 ~2.5 us: the cost is general
call dispatch, not the read. cProfile puts the time in
core eval_call/eval_index/_index_arrays and the
struct-call hook chain (cls_of alone ~14 us of the
profiled access), and the first scalar read also
materializes the lazy base (~0.9 ms once), after which
every later [st.x] assembly pays the grid path
(sum([st.x]) ~631 us materialized against ~34 us
lazy). The access count does not shrink with n: the
200-access loop costs the same at n=2 and n=2000.

This module seats on Interpreter.eval and on
Interpreter._simple_scalar_value (side-effect modules
preload in load order; this file sorts after
ext_speed1264 among ext/misc, and the compat eval
wrappers loaded later still run first, so any shape a
compat layer claims is still claimed there). The
_simple_scalar_value seat is the step-1058 pattern: a
scalar field read whose stored value is a (1,1)
float64/bool answers as a Python float/bool, so
eval_bin and the assign fast paths never mint the
intermediate array at all; anything else returns the
predecessor's None and the general evaluator produces
the real value or error. The eval seat takes exactly
two pure shapes, single requested output:

- ('field', ('call', name, argnodes), field, False):
  name holds a lazy struct array (step 1232) or a
  plain StructArray, field is one of its fields, and
  argnodes are one or two pure scalar subscripts
  (``_simple_scalar_value`` trees, ``end`` arithmetic
  included via the same _end_stack dim core pushes)
  selecting exactly one element in bounds;
- ('call', name, argnodes): the same base and
  subscripts, answering the 1x1 element itself.

The answers are the values the chain computes: for a
lazy base a fresh (1,1) array of the column's dtype
holding the column value (the materialized grid holds
a (1,1) view of the same buffer; every write path
copies before writing, so a fresh copy is
unobservable), for a plain base the stored field
value itself, and for the element a _from_grid 1x1
sharing the element dict exactly as core eval_index's
grid path shares it (lazy: fresh (1,1) values per
field). The base stays lazy: no materialization is
forced, and none is deferred that step 1232 did not
already defer -- the read is computed in full.

Resolution mirrors core eval_call: a variable holding
a StructArray indexes (it shadows a same-named
builtin, user function or .m file, exactly as core),
except the struct-call hook, which core consults
before indexing. The hook is consulted here whenever
it could claim the base -- a 1x1 base, or a base whose
fields cover the fit-object field set, the one
predicate without a shape check -- and a claimed base
delegates whole. Every other shape delegates whole to
the predecessor eval: missing or dynamic field,
vector/mask/colon/computed-call subscripts, bool or
non-integer or out-of-bounds subscripts (so the core
index error is byte-identical), ND struct arrays,
multi-output requests, and any base that is not a
struct variable. Checking the subscript before
evaluating it is unobservable: the subscript shapes
taken are pure, with no side effect to order against.

Honesty constraint: this deletes dispatch layers, it
does not defer or approximate the read. The durable
fix belongs in core (eval_call answering a struct
variable's scalar subscript without the hook chain and
_index_arrays, or a columnar StructArray); this module
then becomes a no-op and can be deleted. mr.py is
untouched this step (the compat lane owns it).

Maintenance constraint, same class as steps
1141-1264: a future eval wrapper that would act on
these shapes, or a struct-call hook that claims a
multi-element base whose fields do not cover the
fit-object set, must be re-audited here, because a
fast-path read skips every layer below this one.

TARAZ_NO_SPEED1272=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1272_originals / mr._speed1272_patched, and
mr._speed1272_enabled is a one-element flag list:
clearing it makes the wrapper delegate whole, which is
how fuzz/bench1272.py interleaves pre/post arms in one
process (the pre arm is the full current-HEAD stack,
plus one flag check).
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

# The one struct-call hook predicate without a 1x1
# shape check (ext_compat449 is_fitlike): a base whose
# fields cover this set is hook-checked at any shape.
_FIT_FIELDS = frozenset((
    "type", "category", "formula", "coeffnames",
    "independent", "dependent", "problem"))
_PURE_KINDS = frozenset(
    ("num", "var", "un", "bin", "transpose",
     "ctranspose"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1272") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.eval, "_speed1272", False):
        return {}
    prev_eval = interp.eval
    prev_simple = interp._simple_scalar_value
    ORIGINALS.update({"eval": prev_eval,
                      "_simple_scalar_value": prev_simple})

    _StructArray = _mr.StructArray
    lazy_cls = getattr(_mr, "_LazyStructArray1232", None)
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)

    def _has_end(node):
        if type(node) is tuple:
            if node and node[0] == "var" \
                    and node[1] == "end":
                return True
            for part in node[1:]:
                if type(part) is tuple \
                        and _has_end(part):
                    return True
                if type(part) is list:
                    for sub in part:
                        if type(sub) is tuple \
                                and _has_end(sub):
                            return True
        return False

    def _pure(node):
        # Pure scalar tree, so pushing the outer dim for
        # ``end`` cannot leak into a nested subscript.
        stack = [node]
        while stack:
            nd = stack.pop()
            if type(nd) is not tuple or not nd \
                    or nd[0] not in _PURE_KINDS:
                return False
            for part in nd[1:]:
                if type(part) is tuple:
                    stack.append(part)
        return True

    def _subscript(self, node, dim):
        """0-based index for a pure scalar subscript in
        a dimension of size dim, or None to delegate
        (the general path then raises the exact core
        error for bool/non-integer/out-of-bounds)."""
        kind = node[0]
        if kind == "var":
            if node[1] == "end":
                return dim - 1 if dim >= 1 else None
            # leaf subscript (the loop variable): read
            # the env directly, as core simple does
            held = self.env.get(node[1])
            if type(held) in (int, float):
                v = held
            elif type(held) is _nd and held.size == 1 \
                    and held.dtype.kind in "fiu":
                v = held.item()
            else:
                return None
        elif kind == "num":
            v = node[1]
            if type(v) is complex:
                return None
        elif _has_end(node):
            if not _pure(node):
                return None
            self._end_stack.append(dim)
            try:
                v = self._simple_scalar_value(node)
            finally:
                self._end_stack.pop()
        else:
            v = self._simple_scalar_value(node)
        if v is None or type(v) is bool \
                or not 1 <= v <= dim or v != int(v):
            return None
        return int(v) - 1

    def _position(self, base, argnodes):
        """(row, col) of the single selected element,
        or None to delegate. Caller has checked base is
        a StructArray and argnodes has 1 or 2 entries."""
        if getattr(base, "_nd_shape", None) is not None:
            return None
        if lazy_cls is not None \
                and type(base) is lazy_cls:
            rows, cols = 1, len(base._cols1232[0]) \
                if base._cols1232 else 0
        else:
            data = base.data
            rows = len(data)
            cols = len(data[0]) if rows else 0
        if rows == 0 or cols == 0:
            return None
        if len(argnodes) == 1:
            k = _subscript(self, argnodes[0], rows * cols)
            if k is None:
                return None
            return (k % rows, k // rows)
        r = _subscript(self, argnodes[0], rows)
        if r is None:
            return None
        c = _subscript(self, argnodes[1], cols)
        if c is None:
            return None
        return (r, c)

    def _hook_claims(self, base):
        # Core consults _STRUCT_CALL_HOOK before indexing
        # a struct variable. Consult it whenever it could
        # claim this base: every current predicate needs
        # a 1x1 base except the fit-object field set.
        hook = getattr(_mr, "_STRUCT_CALL_HOOK", None)
        if hook is None:
            return False
        if base.shape != (1, 1) and not (
                len(base.fields) >= len(_FIT_FIELDS)
                and _FIT_FIELDS <= set(base.fields)):
            return False
        return hook(self, base) is not None

    def _element(self, base, pos):
        row, col = pos
        if lazy_cls is not None \
                and type(base) is lazy_cls:
            k = col  # lazy arrays are 1xn
            element = {
                f: np.array([[base._cols1232[i][k]]])
                for i, f in enumerate(base.fields)}
            return _StructArray._from_grid(
                base.fields, [[element]])
        return _StructArray._from_grid(
            base.fields, [[base.data[row][col]]])

    def eval_node(self, node):
        if not ENABLED[0] or self._nout_stack[-1] != 1:
            return prev_eval(self, node)
        kind = node[0]
        if kind == "field":
            if len(node) > 3 and node[3] is not False:
                return prev_eval(self, node)
            base_node = node[1]
            field = node[2]
            if type(base_node) is not tuple \
                    or base_node[0] != "call" \
                    or type(field) is not str:
                return prev_eval(self, node)
        elif kind == "call":
            base_node = node
            field = None
        else:
            return prev_eval(self, node)
        name, argnodes = base_node[1], base_node[2]
        if type(name) is not str \
                or type(argnodes) is not list \
                or not 1 <= len(argnodes) <= 2:
            return prev_eval(self, node)
        base = self.env.get(name)
        if type(base) is not _StructArray and not (
                lazy_cls is not None
                and type(base) is lazy_cls):
            return prev_eval(self, node)
        if field is not None and field not in base.fields:
            return prev_eval(self, node)
        pos = _position(self, base, argnodes)
        if pos is None or _hook_claims(self, base):
            return prev_eval(self, node)
        if field is None:
            return _element(self, base, pos)
        if lazy_cls is not None \
                and type(base) is lazy_cls:
            col = base._cols1232[
                base.fields.index(field)]
            return np.array([[col[pos[1]]]])
        return base.data[pos[0]][pos[1]][field]

    def simple_scalar_value(self, node):
        # st(i).x as a Python scalar (step-1058 pattern):
        # only a (1,1) float64/bool stored value answers;
        # None from the predecessor means the general
        # evaluator produces the real value or error.
        if not ENABLED[0] or node[0] != "field" \
                or (len(node) > 3 and node[3] is not False):
            return prev_simple(self, node)
        base_node, field = node[1], node[2]
        if type(base_node) is not tuple \
                or base_node[0] != "call" \
                or type(field) is not str:
            return prev_simple(self, node)
        name, argnodes = base_node[1], base_node[2]
        if type(name) is not str \
                or type(argnodes) is not list \
                or not 1 <= len(argnodes) <= 2:
            return prev_simple(self, node)
        base = self.env.get(name)
        if type(base) is not _StructArray and not (
                lazy_cls is not None
                and type(base) is lazy_cls):
            return prev_simple(self, node)
        if field not in base.fields:
            return prev_simple(self, node)
        pos = _position(self, base, argnodes)
        if pos is None or _hook_claims(self, base):
            return prev_simple(self, node)
        if lazy_cls is not None \
                and type(base) is lazy_cls:
            col = base._cols1232[
                base.fields.index(field)]
            if col.dtype == _f64:
                return float(col[pos[1]])
            if col.dtype == _bool:
                return bool(col[pos[1]])
            return prev_simple(self, node)
        value = base.data[pos[0]][pos[1]][field]
        if type(value) is _nd and value.shape == (1, 1):
            if value.dtype == _f64:
                return float(value.item())
            if value.dtype == _bool:
                return bool(value.item())
        return prev_simple(self, node)

    eval_node._speed1272 = True
    simple_scalar_value._speed1272 = True
    PATCHED.update({"eval": eval_node,
                    "_simple_scalar_value":
                        simple_scalar_value})
    interp.eval = eval_node
    interp._simple_scalar_value = simple_scalar_value
    _mr._speed1272_originals = ORIGINALS
    _mr._speed1272_patched = PATCHED
    _mr._speed1272_enabled = ENABLED
    return {}
