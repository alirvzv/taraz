"""Step 1058 (speed lane): scalar cell-content reads in loops.

The largest remaining measured competitor gap (step 1054
re-measure, notes/COMPETITOR-REMEASURE-2026-12-29f-fa.md) is
the cell read loop ``s=0; for i=1:n; s=s+c{i}; end`` at
n=2000: 0.0681 s CPU, 34.1 us/element, 673x a Python list.
Reproduced this step at 0.0701 s median (35.0 us/element)
before any change; profile (cProfile, 5 runs of the read
loop): eval_bin cumulative 0.967 of 1.211 s, inside it
eval_cell_contents 0.502, _cell_positions 0.473,
_index_lists 0.454, _index_arrays tottime 0.201 plus NumPy
``all``/``reduce`` validation over the index array on every
single read. The loop never takes the one-statement fast
path in _exec_for because _simple_scalar_value -- the pure
scalar evaluator that path (and _eval_arg) uses -- does not
know the ``cellindex`` node kind and returns None, so every
iteration falls back to _exec_body -> eval -> eval_bin ->
eval_cell_contents -> _cell_positions -> _index_lists ->
_index_arrays, building index lists and validating them
with NumPy reductions to fetch one already-known element.

This module patches two Interpreter methods (the ext_compat
precedent: ext_compat361/665 patch Interpreter methods from
register(); mr.py itself is not touched, Lane 1 owns it):

- _simple_scalar_value learns ``c{i}`` / ``c{i,j}`` when the
  base is a plain variable holding an exact CellArray (2-D,
  no ND flat store), each subscript is a pure simple-scalar
  expression (the same evaluator, recursively, so c{i+1} and
  c{a(i)} work) with an integer value inside the bounds, no
  ``end`` anywhere in a subscript (``end`` inside {} means
  the cell extent, which only the general path knows), and
  the content is a 1x1 float64 or logical array. It returns
  the Python float/bool, exactly as the existing a(i) matrix
  read in the same function does. Anything else -- string,
  matrix, nested-cell, complex or integer-class content,
  colon/mask/vector subscripts, out-of-bounds or
  non-integer subscripts, an undefined base, a base that is
  not a plain variable -- returns whatever the captured
  predecessor returns (None today), so the general evaluator
  produces the real value or the real error and semantics
  never change. With this, ``s = s + c{i}`` takes the
  _exec_for one-statement fast path like ``s = s + a(i)``
  already does.
- eval_cell_contents fast-paths the same provably-single
  element selection (one or two simple-scalar integer
  subscripts in bounds, no ``end``) by returning
  ``cell.data[r][c]`` directly -- the identical object the
  general path returns for a single selected position --
  for content of any type. This covers multi-statement
  loop bodies and other general-evaluator contexts that do
  not pass through _simple_scalar_value. Colon, mask,
  vector, ND-cell and error cases delegate untouched.

Subscript purity: _simple_scalar_value only evaluates
literals, scalar variables, arithmetic over them, scalar
matrix reads a(i) and (now) scalar cell reads, so evaluating
a subscript through it has no side effect the general path
would not also have, and a subscript it cannot take is
never partially evaluated here -- it delegates whole.

TARAZ_NO_SPEED1058=1 disables the patch entirely. The
captured predecessors and the seated wrappers are exposed
as mr._speed1058_originals / mr._speed1058_patched so
fuzz/bench1058.py can interleave pre/post arms in one
process by swapping the two methods on the class. The
durable fix belongs in mr.py (_simple_scalar_value and
eval_cell_contents there); this module then becomes a
no-op and can be deleted. Cell construction (c{i}=i,
507x at n=2000 in step 1054) is the assignment path and
is not touched here.
"""

import os

ORIGINALS = {}
PATCHED = {}


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1058") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._simple_scalar_value,
               "_speed1058", False):
        return {}
    prev_simple = interp._simple_scalar_value
    prev_contents = interp.eval_cell_contents
    ORIGINALS.update({
        "_simple_scalar_value": prev_simple,
        "eval_cell_contents": prev_contents,
    })
    _CellArray = _mr.CellArray
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)

    def _has_end(node):
        # ``end`` as a subscript (or inside a subscript
        # expression) denotes the cell extent; the simple
        # evaluator would read a variable named end or an
        # outer index context instead, so any occurrence
        # delegates to the general path.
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

    def _position(self, cell, argnodes):
        """(row, col) of a provably single-element selection,
        or None to delegate. Bounds are checked before int()
        so huge or non-finite subscripts delegate (the
        general path then raises its exact error)."""
        if cell._nd_flat is not None:
            return None
        data = cell.data
        if not data:
            return None
        rows = len(data)
        cols = len(data[0])
        if cols == 0 or len(argnodes) > 2 or not argnodes:
            return None
        simple = self._simple_scalar_value
        if len(argnodes) == 1:
            node = argnodes[0]
            # a leaf subscript (the loop variable) cannot
            # contain ``end``; only compound ones are walked
            if node[0] == "var":
                if node[1] == "end":
                    return None
            elif node[0] != "num" and _has_end(node):
                return None
            v = simple(node)
            if v is None or type(v) is bool:
                return None
            if not 1 <= v <= rows * cols or v != int(v):
                return None
            k = int(v) - 1
            return (k % rows, k // rows)
        node_r, node_c = argnodes
        if _has_end(node_r) or _has_end(node_c):
            return None
        vr = simple(node_r)
        if vr is None or type(vr) is bool:
            return None
        if not 1 <= vr <= rows or vr != int(vr):
            return None
        vc = simple(node_c)
        if vc is None or type(vc) is bool:
            return None
        if not 1 <= vc <= cols or vc != int(vc):
            return None
        return (int(vr) - 1, int(vc) - 1)

    def simple_scalar_value(self, node):
        if node[0] == "cellindex":
            base_node = node[1]
            if base_node[0] == "var":
                base = self.env.get(base_node[1])
                if type(base) is _CellArray:
                    pos = _position(self, base, node[2])
                    if pos is not None:
                        content = base.data[pos[0]][pos[1]]
                        if type(content) is _nd \
                                and content.shape == (1, 1):
                            if content.dtype is _f64:
                                return content.item()
                            if content.dtype is _bool:
                                return bool(content.item())
            return prev_simple(self, node)
        return prev_simple(self, node)

    def eval_cell_contents(self, cell, argnodes):
        if type(cell) is _CellArray:
            pos = _position(self, cell, argnodes)
            if pos is not None:
                return cell.data[pos[0]][pos[1]]
        return prev_contents(self, cell, argnodes)

    simple_scalar_value._speed1058 = True
    eval_cell_contents._speed1058 = True
    PATCHED.update({
        "_simple_scalar_value": simple_scalar_value,
        "eval_cell_contents": eval_cell_contents,
    })
    interp._simple_scalar_value = simple_scalar_value
    interp.eval_cell_contents = eval_cell_contents
    _mr._speed1058_originals = ORIGINALS
    _mr._speed1058_patched = PATCHED
    return {}
