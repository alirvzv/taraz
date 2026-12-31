"""Step 1313 (speed lane): [C{:}] cell comma-list assembly
without MultiOut + six isinstance scans + np.hstack over
thousands of (1,1)s.

The largest measured gap at step 1308 is cell concat:
sum([c{:}]) at n=2000 took 4528.6 us under parallel load,
84.5x Julia Vector{Any} sum(c) and 175.3x a Python list,
unchanged since the 2026-12-29f measure while cell build
and read got 71x/133x faster around it. Profiling this
step (medians, process_time, loadavg ~1.0-3.1): the full
statement s2=sum([c{:}]); runs ~2.5-2.8 ms, of which
np.hstack over 2000 (1,1) arrays alone is ~0.76 ms and
the sum tail only ~27 us. The rest is core eval's matrix
path, the same shape step 1193 cut for [st.x]:
eval_cell_contents builds a MultiOut of 2000 values via
_cell_positions tuples, the matrix branch extends a cells
list with them, runs six isinstance any() scans over all
2000 (ClassObject / CellArray / StructArray / _TYPED /
SparseArray / GpuArray, plus str), then list-comprehends
and hstacks. The actual scalar assembly floor is
~0.14 ms (np.fromiter over map(ndarray.item)).

This module wraps Interpreter.eval (load order by
basename, ext_compat last; the compat eval wrappers above
delegate every node they do not take, and the speed eval
wrappers below -- 1193/1232/1245 field forms, 1272
field/call -- take no cellindex form, so no effect below
is bypassed) and takes exactly one form: a matrix literal
whose every cell is a whole-cell expansion name{:} on a
variable holding an exact 2-D CellArray (no ND flat), every
content an exact ndarray of shape (1,1), one shared dtype
of kind f/i/u/b/c across all segments, row widths equal,
total elements >= 64. Assembly is np.fromiter over the
contents in column-major order (the order
eval_cell_contents yields), per segment, then
hstack/vstack over the few segment arrays -- bit-identical
to core's hstack of the (1,1)s, since every value
round-trips through .item() at its own dtype (verified
this step for float64/float32/float16 NaN payloads, -0.0
and complex; guard tests pin them). Validation rides in
the same generator pass that reads: type, dtype identity
(numpy caches dtype objects, so `is` is the fast path and
a non-identical equal dtype simply delegates) and ndim
are checked per content, and .item() itself enforces
size 1 -- a (1,2) or (0,0) content raises ValueError and
the caller delegates whole. Anything else -- any other
cell node (c{1:3}, c{:,:}, [c{:} 5]), missing var,
non-CellArray or ND base, empty segment, mixed dtypes,
non-(1,1) contents, unequal row widths, small total --
delegates whole to the captured predecessor before
anything is mutated; the gate only peeks at env, so
delegation is pristine and core raises its own errors
verbatim (including [] contents core drops, string
contents core concatenates as char, and cell/struct/
sparse/gpu contents core routes elsewhere). A matrix
literal whose first cell is not a cellindex delegates
after one tuple check, so ordinary [1 2; 3 4] pays
~nothing.

Maintenance constraint, same class as step 1193: if core
eval's matrix or cellindex branch grows a new effect on
this form (a hook, a promotion rule), this layer must be
re-audited, because it replicates that branch's result.

TARAZ_NO_SPEED1313=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1313_originals / mr._speed1313_patched, and
mr._speed1313_enabled is a one-element flag list:
clearing it makes the wrapper delegate whole, which is
how fuzz/bench1313.py interleaves pre/post arms in one
process (the pre arm is the full current stack, plus one
flag check). Guard: tests/speed/test_speed1313.py. When
mr.py grows a fused comma-list assembly, this module
becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

_MIN_TOTAL = 64
_KINDS = "fiubc"


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1313") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.eval, "_speed1313", False):
        return {}
    prev_eval = interp.eval
    ORIGINALS.update({"eval": prev_eval})

    _CellArray = _mr.CellArray
    _nd = np.ndarray
    _fromiter = np.fromiter

    class _Delegate(Exception):
        pass

    def _segment(base, dtype):
        # column-major content order, as eval_cell_contents
        # yields for C{:}; every content validated in the
        # same pass that reads it -- a mismatch raises
        # _Delegate and the caller delegates whole on
        # pristine state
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
            for v in elems:
                if type(v) is _nd and v.dtype is dtype \
                        and v.ndim == 2:
                    yield v.item()
                else:
                    raise _Delegate

        return _fromiter(gen(), dtype,
                         nrows * ncols).reshape(1, -1)

    def eval_node(self, node):
        if not ENABLED[0] or node[0] != "matrix":
            return prev_eval(self, node)
        rows = node[1]
        # -- form gate: every cell a whole-cell expansion
        # name{:} on an exact 2-D CellArray, row widths
        # equal, total >= threshold; content shapes and
        # the shared dtype are validated during assembly.
        # Anything else delegates pristine. --
        plan = []          # rows of bases
        total = 0
        width = None
        env = self.env
        for row in rows:
            if not row:
                return prev_eval(self, node)
            segs = []
            row_width = 0
            for cell in row:
                if cell[0] != "cellindex" \
                        or cell[1][0] != "var" \
                        or len(cell[2]) != 1 \
                        or cell[2][0] != ("colon",):
                    return prev_eval(self, node)
                base = env.get(cell[1][1])
                if type(base) is not _CellArray \
                        or base._nd_flat is not None:
                    return prev_eval(self, node)
                size = base.size
                if size == 0:
                    return prev_eval(self, node)
                segs.append(base)
                row_width += size
                total += size
            if width is None:
                width = row_width
            elif row_width != width:
                return prev_eval(self, node)
            plan.append(segs)
        if total < _MIN_TOTAL:
            return prev_eval(self, node)
        first = plan[0][0].data[0][0]
        if type(first) is not _nd or first.shape != (1, 1) \
                or first.dtype.kind not in _KINDS:
            return prev_eval(self, node)
        dtype = first.dtype
        try:
            out_rows = []
            for segs in plan:
                parts = [_segment(base, dtype)
                         for base in segs]
                out_rows.append(parts[0]
                                if len(parts) == 1
                                else np.hstack(parts))
        except (_Delegate, ValueError):
            return prev_eval(self, node)
        if len(out_rows) == 1:
            return out_rows[0]
        return np.vstack(out_rows)

    eval_node._speed1313 = True
    PATCHED.update({"eval": eval_node})
    interp.eval = eval_node
    _mr._speed1313_originals = ORIGINALS
    _mr._speed1313_patched = PATCHED
    _mr._speed1313_enabled = ENABLED
    return {}
