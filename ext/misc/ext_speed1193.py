"""Step 1193 (speed lane): [S.field] comma-list assembly
without MultiOut + np.hstack over thousands of (1,1)s.

The struct-build gap (~84x Julia, step 1188 heavy-load
re-measure) sits at the representation floor steps
1172/1179 named -- 2000 dicts and 4000 view objects --
and step 1186 cut the clear around it. The read side of
the same representation was never cut: [st.x] over a
1x2000 struct array measured ~2.6 ms same-session this
step, of which the actual scalar assembly is ~0.25 ms
(np.fromiter over the element dicts). The rest is core
eval's matrix path: _field_value builds a MultiOut list
of 2000 (1,1) arrays, the matrix branch extends a cells
list with them, runs six isinstance any() scans over all
2000, then np.hstack over 2000 tiny arrays (~0.76 ms
alone). [st.x st.y] and [st.x; st.y] measured ~5.2 ms.

This module wraps Interpreter.eval (load order by
basename, ext_compat last; the compat eval wrappers
1104/1114/1124 delegate every node they do not take, so
matrix nodes reach this layer on the production chain)
and takes exactly one form: a matrix literal whose every
cell is a plain field read name.field (not dynamic) on a
variable holding an exact StructArray, the field present,
every element value an exact ndarray of shape (1,1), one
shared dtype of kind f/i/u/b/c across all segments, row
widths equal, total elements >= 64. Assembly is
np.fromiter over the element dicts in column-major order
(the order _field_value's flat_column_major yields),
per segment, then hstack/vstack over the few segment
arrays -- bit-identical to core's hstack of the (1,1)s,
since every value round-trips through .item() at its own
dtype (guard tests NaN payload, -0.0, int64 extremes,
complex, bool, single). Anything else -- any other cell
node, missing var/field, non-StructArray base, mixed
dtypes, non-(1,1) values, unequal row widths, empty
struct -- delegates whole to the captured predecessor
before anything is mutated; the gate only peeks at env,
so delegation is pristine and core raises its own errors
verbatim. A matrix literal whose first cell is not a
field node delegates after one tuple check, so ordinary
[1 2; 3 4] pays ~nothing.

Maintenance constraint, same class as steps
1141/1148/1167/1172/1179/1186: if core eval's matrix or
field branch grows a new effect on this form (a hook, a
promotion rule), this layer must be re-audited, because
it replicates that branch's result.

TARAZ_NO_SPEED1193=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1193_originals / mr._speed1193_patched so
fuzz/bench1193.py can interleave pre/post arms in one
process; the pre arm is exactly the behaviour before this
step. When mr.py grows a fused comma-list assembly, this
module becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

_MIN_TOTAL = 64
_KINDS = "fiubc"


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1193") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.eval, "_speed1193", False):
        return {}
    prev_eval = interp.eval
    ORIGINALS.update({"eval": prev_eval})

    _StructArray = _mr.StructArray
    _nd = np.ndarray
    _fromiter = np.fromiter

    class _Delegate(Exception):
        pass

    def _segment(base, field, dtype):
        # column-major element order, as flat_column_major;
        # every value validated in the same pass that reads
        # it -- a mismatch raises _Delegate and the caller
        # delegates whole on pristine state
        data = base.data
        nrows = len(data)
        ncols = len(data[0]) if nrows else 0

        def gen():
            if nrows == 1:
                elems = data[0]
            elif ncols == 1:
                elems = (row[0] for row in data)
            else:
                elems = (data[i][j] for j in range(ncols)
                         for i in range(nrows))
            for d in elems:
                v = d[field]
                if type(v) is not _nd or v.shape != (1, 1) \
                        or v.dtype != dtype:
                    raise _Delegate
                yield v.item()

        return _fromiter(gen(), dtype,
                         nrows * ncols).reshape(1, -1)

    def eval_node(self, node):
        if node[0] != "matrix":
            return prev_eval(self, node)
        rows = node[1]
        # -- form gate: every cell a plain name.field read
        # on an exact StructArray, field present, row
        # widths equal, total >= threshold; value shapes
        # and the shared dtype are validated during
        # assembly. Anything else delegates pristine. --
        plan = []          # rows of (base, field)
        total = 0
        width = None
        env = self.env
        for row in rows:
            if not row:
                return prev_eval(self, node)
            segs = []
            row_width = 0
            for cell in row:
                if cell[0] != "field" or cell[3] \
                        or cell[1][0] != "var":
                    return prev_eval(self, node)
                base = env.get(cell[1][1])
                if type(base) is not _StructArray \
                        or cell[2] not in base.fields:
                    return prev_eval(self, node)
                size = base.size
                if size == 0:
                    return prev_eval(self, node)
                segs.append((base, cell[2]))
                row_width += size
                total += size
            if width is None:
                width = row_width
            elif row_width != width:
                return prev_eval(self, node)
            plan.append(segs)
        if total < _MIN_TOTAL:
            return prev_eval(self, node)
        first_base, first_field = plan[0][0]
        first = first_base.data[0][0][first_field]
        if type(first) is not _nd or first.shape != (1, 1) \
                or first.dtype.kind not in _KINDS:
            return prev_eval(self, node)
        dtype = first.dtype
        try:
            out_rows = []
            for segs in plan:
                parts = [_segment(base, field, dtype)
                         for base, field in segs]
                out_rows.append(parts[0]
                                if len(parts) == 1
                                else np.hstack(parts))
        except _Delegate:
            return prev_eval(self, node)
        if len(out_rows) == 1:
            return out_rows[0]
        return np.vstack(out_rows)

    eval_node._speed1193 = True
    PATCHED.update({"eval": eval_node})
    interp.eval = eval_node
    _mr._speed1193_originals = ORIGINALS
    _mr._speed1193_patched = PATCHED
    return {}
