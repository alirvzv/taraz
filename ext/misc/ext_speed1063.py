"""Step 1063 (speed lane): scalar cell construction/write.

Step 1058 fast-pathed scalar cell reads ``c{i}`` (~9x) and
explicitly left cell construction ``c{i}=i`` as the larger
phase: 0.0465 s CPU at n=2000, 23.3 us/element, ~500x a
Python list (notes/aot/aot1058-fa.md). Reproduced this step
before any change at 0.0479 s median (n=2000). Profile
(cProfile, 20 runs of ``c=cell(1,2000); for i=1:2000;
c{i}=i; end``, 2.193 s total): exec_cassign cumulative
1.892, inside it _cell_positions 1.333, _index_lists 1.284,
_index_arrays tottime 0.605 plus NumPy ``all``/``reduce``
validation (0.406 cumulative) over a one-element index
array on every single write, and eval_child 0.181 for the
right side and the subscript. The write itself was already
O(1) (step 1045 uniquely-owned in-place growth); the cost
is proving, through the general index machinery, where one
already-known element goes.

This module patches one Interpreter method (the ext_compat
precedent and step 1058: patch from register(); mr.py
itself is not touched, Lane 1 owns it):

- exec_cassign fast-paths ``c{i} = <scalar expr>`` and
  ``c{i,j} = <scalar expr>`` when every part is provably
  the general path's own result:
  * Right side first, as the general path evaluates it
    first: a pure simple-scalar expression (the same
    _simple_scalar_value step 1058 extended, so c{i} reads
    and a(i) reads work) whose leaves cannot change class
    under it -- numeric literals, 1x1 float64/logical
    variables, 1x1 float64/logical struct fields, matrix
    reads a(i) of a non-complex numeric/logical matrix
    (the general evaluator already returns a float64 or
    logical scalar there), and cell reads (step 1058 only
    returns float64/logical content). Integer-class and
    single variables/fields delegate: ``x+100`` on a uint8
    x saturates as uint8 in the general path but would be
    a Python float here, so class-changing leaves are
    never taken. A complex or integer result also
    delegates. The stored value is a fresh 1x1 float64
    (or logical) array holding the scalar, the value and
    dtype the general path stores; a plain-variable right
    side therefore no longer aliases that variable's array
    object, which no interpreter path can observe (every
    in-place write copy-on-writes on a shared reference,
    and the one-statement loop fast path stores a fresh
    array before reusing it -- both pinned in the guard).
  * The existing value is absent (a fresh variable becomes
    a cell, as in the general path) or an exact 2-D
    CellArray. Tables, class objects with subsasgn, ND
    cells and non-cell values delegate untouched, after
    the right side, matching the general error order.
  * One or two subscripts, each a pure simple-scalar
    expression with an integer value >= 1, no ``end``
    anywhere in a subscript (``end`` inside {} is the cell
    extent, which only the general path knows, as in step
    1058) and no logical subscript (a mask, not the number
    1). The position mapping is _cell_positions' own:
    single index on a one-row (or zero-row) cell is
    (0, k), on a one-column cell (k, 0), otherwise
    column-major (k % rows, k // rows). Growth past the
    current shape is taken only up to a bounded need;
    beyond it the general path allocates (or fails)
    exactly as before.
  * The write itself reuses the general path's own
    ownership machinery, so value semantics are identical
    by construction: a uniquely owned cell (refcount 3:
    the env entry, the local, getrefcount's argument --
    the same proof exec_cassign uses) grows through
    _grow_cell_in_place, an aliased cell copies through
    _grown_cell, and only an in-bounds write to a uniquely
    owned cell whose grid list and touched row are both
    unshared (the baselines _grow_cell_in_place checks)
    writes the slot directly. env[name] is assigned
    afterwards exactly as the general path assigns it, so
    global/persistent links and nested shared workspaces
    write through identically.
  Anything else delegates whole to the captured
  predecessor. Delegation after a pure simple-scalar
  evaluation is unobservable: that evaluator has no side
  effects, and any error it raises (an out-of-bounds a(i)
  read, an unknown operator) is caught and delegated so
  the general path re-evaluates and raises its exact
  error in its exact order.

TARAZ_NO_SPEED1063=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed as
mr._speed1063_originals / mr._speed1063_patched so
fuzz/bench1063.py can interleave pre/post arms in one
process by swapping the one method on the class. The
durable fix belongs in mr.py (exec_cassign there); this
module then becomes a no-op and can be deleted.
"""

import os
import sys

ORIGINALS = {}
PATCHED = {}

# Growth beyond this many rows/columns in one write is left
# to the general path: it allocates the same grid, but its
# exact failure (MemoryError on an absurd index) stays the
# general path's own. In-bounds writes are never capped --
# the grid already exists.
_GROW_CAP = 4_000_000


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1063") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.exec_cassign, "_speed1063", False):
        return {}
    prev_cassign = interp.exec_cassign
    ORIGINALS.update({"exec_cassign": prev_cassign})
    _EvalError = H["EvalError"]
    _CellArray = _mr.CellArray
    _StructArray = _mr.StructArray
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)
    _getrefcount = sys.getrefcount

    def _has_end(node):
        # ``end`` in a subscript (or inside a subscript
        # expression) denotes the cell extent; the simple
        # evaluator would read a variable named end or an
        # outer index context instead, so any occurrence
        # delegates to the general path (step 1058 rule).
        if type(node) is tuple:
            if node and node[0] == "var" and node[1] == "end":
                return True
            for part in node[1:]:
                if type(part) is tuple and _has_end(part):
                    return True
                if type(part) is list:
                    for sub in part:
                        if type(sub) is tuple and _has_end(sub):
                            return True
        return False

    def _scalar_array(v):
        # _scalar_value_array's result, built here so the
        # module needs no private mr.py helper: Python bool
        # stays logical, everything else is a double scalar.
        if type(v) is bool:
            a = np.empty((1, 1), dtype=bool)
        else:
            a = np.empty((1, 1))
        a[0, 0] = v
        return a

    def _rhs_leaves_ok(self, node):
        """True when every leaf of a simple-scalar right side
        keeps its class under _simple_scalar_value, so the
        float/bool it returns is the value and dtype the
        general evaluator would store. Pure inspection: no
        evaluation, no error, delegation on any doubt."""
        kind = node[0]
        if kind == "num":
            return type(node[1]) is not complex
        if kind == "var":
            if node[1] == "end":
                return False
            v = self.env.get(node[1])
            return type(v) is _nd and v.shape == (1, 1) \
                and (v.dtype is _f64 or v.dtype is _bool)
        if kind == "un":
            return _rhs_leaves_ok(self, node[2])
        if kind in ("transpose", "ctranspose"):
            return _rhs_leaves_ok(self, node[1])
        if kind == "bin":
            return _rhs_leaves_ok(self, node[2]) \
                and _rhs_leaves_ok(self, node[3])
        if kind == "field" and not node[3] \
                and node[1][0] == "var":
            base = self.env.get(node[1][1])
            if type(base) is _StructArray and base.size == 1 \
                    and node[2] in base.fields:
                v = base.data[0][0][node[2]]
                return type(v) is _nd and v.shape == (1, 1) \
                    and (v.dtype is _f64 or v.dtype is _bool)
            return False
        if kind == "call":
            # a(i) scalar read: the general evaluator already
            # returns a float64/logical scalar for a numeric
            # or logical matrix (uint8/single included), and
            # _simple_scalar_value returns None for complex
            # content, handles, functions and builtins. The
            # index expressions are not leaves of the value,
            # so an integer-class index is fine here.
            arr = self.env.get(node[1])
            return type(arr) is _nd \
                and arr.dtype.kind in "fiub"
        if kind == "cellindex":
            # step 1058's read only returns 1x1 float64 or
            # logical content, else None; without it this
            # also returns None and delegates.
            return True
        return False

    def exec_cassign(self, name, argnodes, expr):
        # Right side first, matching the general path's
        # evaluation and error order. Only a provably
        # class-preserving simple scalar is taken; a pure
        # evaluation that raises delegates so the general
        # path raises its exact error.
        try:
            if not _rhs_leaves_ok(self, expr):
                return prev_cassign(self, name, argnodes, expr)
            v = self._simple_scalar_value(expr)
        except (_EvalError, IndexError, ValueError,
                OverflowError, RecursionError):
            return prev_cassign(self, name, argnodes, expr)
        if v is None or type(v) not in (float, bool):
            return prev_cassign(self, name, argnodes, expr)
        existing = self.env.get(name)
        if existing is not None and (
                type(existing) is not _CellArray
                or existing._nd_flat is not None):
            return prev_cassign(self, name, argnodes, expr)
        if not argnodes or len(argnodes) > 2:
            return prev_cassign(self, name, argnodes, expr)
        subs = []
        try:
            for node in argnodes:
                if node[0] == "var":
                    if node[1] == "end":
                        return prev_cassign(
                            self, name, argnodes, expr)
                elif node[0] != "num" and _has_end(node):
                    return prev_cassign(
                        self, name, argnodes, expr)
                x = self._simple_scalar_value(node)
                if x is None or type(x) is bool \
                        or type(x) not in (float, int) \
                        or not 1 <= x <= 9e15 or x != int(x):
                    return prev_cassign(
                        self, name, argnodes, expr)
                subs.append(int(x) - 1)
        except (_EvalError, IndexError, ValueError,
                OverflowError, RecursionError):
            return prev_cassign(self, name, argnodes, expr)
        if existing is None:
            rows = cols = 0
        elif existing.data:
            rows = len(existing.data)
            cols = len(existing.data[0])
        else:
            rows, cols = 0, existing._ncols or 0
        if len(subs) == 1:
            k = subs[0]
            if rows == 0 or rows == 1:
                r, c = 0, k
            elif cols == 1:
                r, c = k, 0
            else:
                r, c = k % rows, k // rows
        else:
            r, c = subs
        if (r >= rows and r + 1 > _GROW_CAP) \
                or (c >= cols and c + 1 > _GROW_CAP):
            return prev_cassign(self, name, argnodes, expr)
        val = _scalar_array(v)
        if existing is None:
            cell = self._grown_cell(
                _CellArray([]), r + 1, c + 1, touch=(r,))
            cell.data[r][c] = val
            self.env[name] = cell
            return
        if _getrefcount(existing) == 3:
            # uniquely owned (env entry, this local,
            # getrefcount's argument): the general path's
            # own proof. An in-bounds write whose grid list
            # and touched row are both unshared -- the
            # baselines _grow_cell_in_place checks (grid 2:
            # the attribute and getrefcount's argument; row
            # 3: the grid, this local, the argument) --
            # writes the slot directly; growth and shared
            # rows take the general helper unchanged.
            if r < rows and c < cols \
                    and _getrefcount(existing.data) <= 2:
                row = existing.data[r]
                if _getrefcount(row) <= 3:
                    row[c] = val
                    self.env[name] = existing
                    return
            cell = self._grow_cell_in_place(
                existing, r + 1, c + 1, touch=(r,))
        else:
            cell = self._grown_cell(
                existing, r + 1, c + 1, touch=(r,))
        cell.data[r][c] = val
        self.env[name] = cell

    exec_cassign._speed1063 = True
    PATCHED.update({"exec_cassign": exec_cassign})
    interp.exec_cassign = exec_cassign
    _mr._speed1063_originals = ORIGINALS
    _mr._speed1063_patched = PATCHED
    return {}
