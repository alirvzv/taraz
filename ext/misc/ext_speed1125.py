"""Step 1125 (speed lane): struct-array field assignment.

The competitor re-measure 2026-12-30c (step 1123) made struct
construction the largest measured gap: clear st; for i=1:2000;
st(i).x=i; st(i).y=2*i; end; at 0.291630 s CPU, 2.41x the
same-syntax Octave 8.4.0, ~146 us per element, linear in n.
Profiled this step before any change (interleaved medians,
process_time, this machine): the whole loop 0.281 s; of that,
the _HANDLE_STRUCT_ASSIGN_HOOK chain alone 0.0765 s per 4000
calls on a plain scalar struct (26 compat modules wrap the
slot, each checking whether the element is its handle object
before delegating to the previous), _cell_positions 0.0354 s
per 2000 calls (so ~0.071 per 4000), eval_child of the right
side 2*i 0.0341 s per 4000 (exec_lassign, unlike
exec_iassign, never tries _simple_scalar_value), the
_grown_struct row-list copy ~0.0097 s per 1000 growths
1000->2000, and the bare loop with two scalar assignments
0.0123 s. The rest is _assign_path dispatch layers,
_subs_overloaded, _validate_field_name, dict copies and the
recursive scalar-struct assignment. Nothing is quadratic at
this size; it is a large fixed cost per st(i).x= statement,
exactly as step 1123 read it.

This module wraps exec_lassign (load order puts it after
ext_speed1121 and before the ext_compat guards, so the
captured predecessor is the current behaviour and
ext_compat1098's table check above still runs first) and
answers the taken form in one layer:

    name(index).field = expr;   name(i, j).field = expr;

Taken only when every check below passes; anything else
delegates whole -- to the captured predecessor before the
right side is evaluated, or to self._assign_path with the
already-evaluated value after it, so the right side runs
exactly once and the core's evaluation order (right side,
then base type, then index, then field validation) and its
exact result or error stand:

- steps are exactly [index, field] with one or two
  subscripts and a static field name (valid, cached);
- the name is not a class name with no variable (the core
  raises that before evaluating the right side);
- after the right side, the base re-read from the
  environment is absent, an empty array, or an exact
  StructArray (a right side with side effects may have
  replaced it; the re-read is the core's own order);
- each subscript is a pure scalar expression (literals,
  variables, arithmetic -- no 'end', no call, no field read)
  whose _simple_scalar_value is a positive integer, so the
  position arithmetic replicates _cell_positions for one
  subscript (row growth on a fresh/row array, column growth
  on a column array, column-major linear index otherwise)
  and for two;
- the handle-struct hook verdict for this element is plain
  (below).

The right side itself uses _simple_scalar_value only when
the expression tree is literals, float64/logical scalar
variables and arithmetic over them, where the general
evaluator's result is the same double/logical scalar
(single/int operands, which the evaluator preserves in a
field, go through eval_child exactly as before; a bare
variable then stores a fresh scalar array instead of the
variable's own object, which value semantics cannot
observe). Everything else is eval_child with the core's
MultiOut check, verbatim.

Hook verdict: the core consults _HANDLE_STRUCT_ASSIGN_HOOK
on the touched element (a 1x1 struct with a copied dict)
before writing a field. Calling that 26-deep chain per
assignment is the single largest cost, so its plain verdict
is cached per (hook identity, fields tuple, field name) --
populated by actually calling the hook on the copied
element, exactly as the core does, and a handled result is
finished with the core's own field-merge and dict rebuild.
The cache is used and populated only for an inert element:
every value an exact numeric/logical/complex ndarray, the
dict keys exactly the fields, and no registry-id field
(ID, Id, InstrId, DaqId, ImaqId, RosId) among the fields.
That restriction is the audit of all 26 hook modules
(ext_compat453..769) made mechanical: every hook identifies
its object by the field set/list, by a string marker value
(KinematicsClass, FixedKind, ADTClass562, RLClass, Type594,
DistributionName, Type, ImaqClass, MessageType presence), by
a numeric registry id in one of the id fields above, by dict
identity (ext_compat561, which the core's copied dict never
matches on this path), or by subclass (excluded by the exact
type check). An inert element with no id field therefore
presents the same identification inputs as the element the
verdict was populated on, and a plain verdict repeats. A
non-inert element, an id field, or a new hook identity
(a deferred module loading, a future compat hook) delegates
or re-populates through the real chain. A future hook that
identified its object by an arbitrary numeric field value
would break this cache; the durable fix belongs in mr.py
(a plain-struct flag, or one hook registry with declared
signatures), after which this module can be deleted.

The write itself keeps value semantics exactly: row lists
are copied shallow (untouched element dicts shared, as
_grown_struct does), the touched dict is rebuilt in field
order, growth fillers hold a fresh [] per field, a new
field rebuilds every dict once (the core's only O(n) step,
once per added field), and the result is seated through
StructArray._from_grid with env[name] = ... so scope
write-through (global/persistent/shared) is unchanged.

TARAZ_NO_SPEED1125=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed as
mr._speed1125_originals / mr._speed1125_patched so
fuzz/bench1125.py can interleave pre/post arms in one
process; the pre arm seats the captured predecessor (the
core exec_lassign), which also drops ext_compat1098's
one-isinstance table check above this layer -- disclosed in
the bench, ~0.15 us against a ~70 us statement.
"""

import os

ORIGINALS = {}
PATCHED = {}

_PLAIN_CACHE = set()
_VALID_FIELDS = set()
_ID_FIELDS = frozenset(
    ("ID", "Id", "InstrId", "DaqId", "ImaqId", "RosId"))
_PURE_KINDS = frozenset(
    ("num", "var", "un", "bin", "transpose", "ctranspose"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1125") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.exec_lassign, "_speed1125", False):
        return {}
    prev = interp.exec_lassign
    ORIGINALS.update({"exec_lassign": prev})

    _StructArray = _mr.StructArray
    _empty = _mr._empty_array
    _scalar_array = _mr._scalar_value_array
    _validate = _mr._validate_field_name
    _MultiOut = _mr.MultiOut
    _EvalError = _mr.EvalError
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)
    _inf = float("inf")

    def _pure_scalar_tree(node, env, rhs):
        # True when _simple_scalar_value(node) is a pure read
        # whose value the general evaluator would produce as
        # the same double/logical scalar (rhs) or the same
        # index number. Anything else delegates.
        stack = [node]
        while stack:
            nd = stack.pop()
            if type(nd) is not tuple or not nd:
                return False
            kind = nd[0]
            if kind not in _PURE_KINDS:
                return False
            if kind == "var":
                name = nd[1]
                if name == "end":
                    return False
                if rhs:
                    v = env.get(name)
                    if type(v) is not _nd or v.size != 1 \
                            or v.dtype not in (_f64, _bool):
                        return False
            elif kind == "num":
                if type(nd[1]) not in (float, int):
                    return False
            elif kind == "un":
                stack.append(nd[2])
            elif kind == "bin":
                stack.append(nd[2])
                stack.append(nd[3])
            else:  # transpose / ctranspose
                stack.append(nd[1])
        return True

    def _rhs(self, expr):
        if _pure_scalar_tree(expr, self.env, True):
            try:
                v = self._simple_scalar_value(expr)
            except Exception:
                v = None
            if v is not None:
                return _scalar_array(v)
        val = self.eval_child(expr)
        if isinstance(val, _MultiOut):
            if len(val) != 1:
                raise _EvalError(
                    "در یک فیلد چند مقدار نمی‌نشیند")
            val = val[0]
        return val

    def _index_value(self, node):
        # Positive integer subscript, or None to delegate (the
        # core then evaluates it and its error stands).
        if not _pure_scalar_tree(node, self.env, False):
            return None
        try:
            v = self._simple_scalar_value(node)
        except Exception:
            return None
        if v is None or type(v) is bool:
            return None
        if v != v or v == _inf or v == -_inf or v < 1 \
                or v > 100000000 or v != int(v):
            return None
        return int(v)

    def _inert(elem, fields):
        # The hook-cache restriction from the module docstring:
        # dict keys exactly the fields, every value an exact
        # numeric/logical/complex ndarray, no registry-id
        # field. A growth filler (elem None) is inert by
        # construction; its keys are the fields.
        for f in fields:
            if f in _ID_FIELDS:
                return False
        if elem is None:
            return True
        if len(elem) != len(fields):
            return False
        for f in fields:
            if f not in elem:
                return False
            v = elem[f]
            if type(v) is not _nd or v.dtype.kind not in "fiubc":
                return False
        return True

    def _filler(fields):
        return {f: _empty() for f in fields}

    def _grid(data, rows, cols, need_rows, need_cols, fields):
        grid = []
        for r in range(need_rows):
            if r < rows:
                row = list(data[r])
                while len(row) < need_cols:
                    row.append(_filler(fields))
            else:
                row = [_filler(fields)
                       for _ in range(need_cols)]
            grid.append(row)
        return grid

    def exec_lassign(self, name, steps, expr):
        if len(steps) != 2:
            return prev(self, name, steps, expr)
        s0, s1 = steps
        if s0[0] != "index" or s1[0] != "field":
            return prev(self, name, steps, expr)
        argnodes = s0[1]
        fname = s1[1]
        if not 1 <= len(argnodes) <= 2 \
                or type(fname) is not str:
            return prev(self, name, steps, expr)
        env = self.env
        if name not in env and name in self.classes:
            return prev(self, name, steps, expr)
        val = _rhs(self, expr)
        base = env.get(name)
        if base is None or (type(base) is _nd
                            and base.size == 0):
            fields, data, rows, cols = [], [], 0, 0
        elif type(base) is _StructArray:
            fields, data = base.fields, base.data
            rows = len(data)
            cols = len(data[0]) if rows else (
                getattr(base, "_ncols", None) or 0)
        else:
            env[name] = self._assign_path(base, steps, val)
            return
        if fname not in _VALID_FIELDS:
            try:
                _validate(fname, "فیلد")
            except Exception:
                env[name] = self._assign_path(base, steps, val)
                return
            if len(_VALID_FIELDS) > 4096:
                _VALID_FIELDS.clear()
            _VALID_FIELDS.add(fname)
        idx = []
        for node in argnodes:
            k = _index_value(self, node)
            if k is None:
                env[name] = self._assign_path(base, steps, val)
                return
            idx.append(k)
        if len(idx) == 1:
            k = idx[0]
            if rows <= 1:
                i, j = 0, k - 1
            elif cols == 1:
                i, j = k - 1, 0
            else:
                i, j = (k - 1) % rows, (k - 1) // rows
        else:
            i, j = idx[0] - 1, idx[1] - 1
        need_rows = rows if rows > i + 1 else i + 1
        need_cols = cols if cols > j + 1 else j + 1
        elem = data[i][j] if i < rows and j < cols else None
        hook = getattr(_mr, "_HANDLE_STRUCT_ASSIGN_HOOK", None)
        if hook is not None:
            key = (id(hook), tuple(fields), fname)
            if key not in _PLAIN_CACHE:
                if not _inert(elem, fields):
                    env[name] = self._assign_path(base, steps, val)
                    return
                copied = dict(elem) if elem is not None \
                    else _filler(fields)
                handled = hook(
                    _StructArray._from_grid(fields, [[copied]]),
                    fname, val)
                if handled is not None:
                    # The core's finish for a handled element:
                    # merge its fields, rebuild on a changed
                    # field set, seat its dict stripped to the
                    # merged fields.
                    out_fields = list(fields)
                    for f in handled.fields:
                        if f not in out_fields:
                            out_fields.append(f)
                    grid = _grid(data, rows, cols, need_rows,
                                 need_cols, fields)
                    if out_fields != list(fields):
                        grid = [[{f: d.get(f, _empty())
                                  for f in out_fields}
                                 for d in row] for row in grid]
                    grid[i][j] = {
                        f: handled.data[0][0].get(f, _empty())
                        for f in out_fields}
                    env[name] = _StructArray._from_grid(
                        out_fields, grid)
                    return
                if len(_PLAIN_CACHE) > 4096:
                    _PLAIN_CACHE.clear()
                _PLAIN_CACHE.add(key)
            elif not _inert(elem, fields):
                env[name] = self._assign_path(base, steps, val)
                return
        if fname in fields:
            grid = _grid(data, rows, cols, need_rows,
                         need_cols, fields)
            touched = {f: elem.get(f, _empty())
                       for f in fields} if elem is not None \
                else _filler(fields)
            touched[fname] = val
            grid[i][j] = touched
            env[name] = _StructArray._from_grid(fields, grid)
        else:
            out_fields = list(fields) + [fname]
            grid = _grid(data, rows, cols, need_rows,
                         need_cols, fields)
            grid = [[{f: d.get(f, _empty())
                      for f in out_fields}
                     for d in row] for row in grid]
            grid[i][j][fname] = val
            env[name] = _StructArray._from_grid(
                out_fields, grid)

    exec_lassign._speed1125 = True
    PATCHED.update({"exec_lassign": exec_lassign})
    interp.exec_lassign = exec_lassign
    _mr._speed1125_originals = ORIGINALS
    _mr._speed1125_patched = PATCHED
    return {}
