"""Step 1148 (speed lane): struct-array field assignment,
third cut.

Step 1141 (unique-ownership in-place write above
ext_speed1125) left the bench load clear st; for i=1:2000;
st(i).x=i; st(i).y=2*i; end; at 0.0256 s CPU seated,
0.0268 s through the production chain -- still the largest
measured gap against the step-1138 rivals (1974x a Julia
Vector{NamedTuple}, 90.4x a Python list-of-dicts, native
equivalents; 0.44x same-syntax Octave 8.4.0 before step
1141). Profiled again this step (cProfile, 20 runs of the
bench load, production chain): of the per-statement cost,
the dispatch layers above ext_speed1141 are a large share
-- three _exec wrappers (ext_speed1136, ext_speed1131,
ext_speed1121), the core _exec dispatch, and the two
ext_compat exec_lassign guards (ext_compat1129,
ext_compat1098) -- and inside ext_speed1141 the layered
helper calls (_index -> _pure_value -> _operand for the
subscript, _rhs -> _pure_value -> _operand for the right
side, _inert, _filler, _scalar_value_array -> _scalar_array)
plus the per-statement tree walk.

This module wraps _exec itself, above ext_speed1136 (load
order: non-compat modules by basename, so it seats after
ext_speed1141 and before every ext_compat module; no
ext_compat module wraps _exec -- checked this step, the
only compat _exec* patch is _exec_grid_iassign in
ext_compat1114). It takes exactly the step-1141 subset --
name(index).field = expr; / name(i, j).field = expr; with
the field already present and valid, an exact StructArray
base, pure scalar subscript and right side (bare variable,
numeric literal, one unary/binary + - * / over those;
division by zero delegates; a bare logical variable stays
logical; a zero from a logical operand is +0.0), a plain
handle-struct hook verdict under step 1125's inert
restriction, and unique ownership by refcount -- and
delegates everything else whole to the captured _exec
predecessor, so the full chain below (dispatch wrappers,
core, compat guards, ext_speed1141, ext_speed1125) decides
it exactly as before this step.

Bypassing the two compat exec_lassign guards for the taken
form is audited, not assumed: ext_compat1098's wrapper
triggers only on a TableArray base with steps exactly
[("field", "Variables")] and ext_compat1129's only on an
empty TableArray base with one field/fielddyn step; an
exact StructArray base with two steps delegates in both,
after an env.get and an isinstance check and nothing else.
The three _exec wrappers below take only "assign"
statements (fft/ifft and cell forms) and delegate every
"lassign" untouched. The core _exec lassign arm is
exec_lassign plus _echo_assign; this layer therefore takes
only a statement carrying its semicolon, or any statement
while echo is off, and delegates the echo case whole.
Maintenance constraint, same class as step 1141's: a
future _exec or exec_lassign wrapper that would act on
this form must be re-audited here, because this layer
seats above the dispatch wrappers and beside the compat
guards.

Two mechanisms cut the remaining cost. First, a per-
statement plan cache keyed by id(statement node), holding
the node itself (so the id cannot be recycled while the
entry lives) and the prevalidated structure: target name,
field, subscript and right-side specs with variable names
and numeric constants already extracted, and the semicolon
flag. The tree walk and field-name validation happen once
per statement node, not once per execution; a structurally
untaken lassign caches a negative plan and delegates at
once. AST nodes are treated as immutable, as the core JIT
already treats them; the steps list identity is still
checked per execution. Second, evaluation and the write
are inlined in the wrapper: no helper call layers, the
scalar array and filler empties built directly with
np.empty, the inert scan inlined, and the hook plain
verdict cached in the plan cell against (hook identity,
fields list copy) -- fields lists are appended in place by
some compat modules, so the copy is compared by equality,
never by identity alone. A handled hook result is finished
with step 1141's own field-merge and dict rebuild, so the
hook is never called twice; ownership is checked before
the hook is consulted, as in step 1141, so a delegation
never calls it either.

Unique ownership is step 1141's argument unchanged, with
one accounting difference: no compat guard binds the base
in a local on this path, so a uniquely owned base reads
refcount 3 (holding environment or store, this frame's
local, the getrefcount argument) and no expected-count
computation is needed. Any extra reference -- an alias, a
caller holding the argument, a global store plus a second
workspace -- raises the count and delegates whole to the
predecessor chain, where step 1141's own accounting then
decides. A shared row list or element dict is copied and
seated instead of mutated, as in step 1141. The
environment is not rebound on the in-place path.

TARAZ_NO_SPEED1148=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed as
mr._speed1148_originals / mr._speed1148_patched so
fuzz/bench1148.py can interleave pre/post arms in one
process; the pre arm is exactly the behaviour before this
step (the whole chain below, compat guards included).
"""

import os
import sys

ORIGINALS = {}
PATCHED = {}

_PLANS = {}
_ID_FIELDS = frozenset(
    ("ID", "Id", "InstrId", "DaqId", "ImaqId", "RosId"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1148") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1148", False):
        return {}
    prev = interp._exec
    ORIGINALS.update({"_exec": prev})

    _StructArray = _mr.StructArray
    _empty = _mr._empty_array
    _validate = _mr._validate_field_name
    _nd = np.ndarray
    _np_empty = np.empty
    _f64t = np.dtype(np.float64).type
    _boolt = np.dtype(bool).type
    _getrefcount = sys.getrefcount

    # Spec kinds: 0 var (float only), 5 var (logical counts
    # as 1.0/0.0), 1 numeric constant, 2 binary over two
    # operand specs, 3 unary over one operand spec, 4 bare
    # right-side variable (keeps its class).
    def _operand_spec(node, allow_bool):
        kind = node[0]
        if kind == "var":
            if node[1] == "end":
                return None
            return (5 if allow_bool else 0, node[1], None)
        if kind == "num":
            c = node[1]
            if type(c) is float:
                return (1, c, None)
            if type(c) is int:
                return (1, float(c), None)
        return None

    def _pure_spec(node, allow_bool):
        kind = node[0]
        if kind == "bin":
            op = node[1]
            if op not in "+-*/":
                return None
            a = _operand_spec(node[2], allow_bool)
            if a is None:
                return None
            b = _operand_spec(node[3], allow_bool)
            if b is None:
                return None
            return (2, op, (a, b))
        if kind == "un":
            op = node[1]
            if op != "-" and op != "+":
                return None
            a = _operand_spec(node[2], allow_bool)
            if a is None:
                return None
            return (3, op, a)
        return _operand_spec(node, allow_bool)

    def _build_plan(st):
        # The plan list, or False for a structurally untaken
        # lassign. Base-dependent conditions (field present,
        # ownership, hook verdict, values) are per execution.
        if len(st) < 4:
            return False
        name, steps, expr = st[1], st[2], st[3]
        if type(steps) is not list or len(steps) != 2:
            return False
        s0, s1 = steps
        if s0[0] != "index" or s1[0] != "field":
            return False
        argnodes, fname = s0[1], s1[1]
        if not 1 <= len(argnodes) <= 2 \
                or type(fname) is not str:
            return False
        try:
            _validate(fname, "فیلد")
        except Exception:
            return False
        idx_specs = []
        for node in argnodes:
            spec = _pure_spec(node, False)
            if spec is None:
                return False
            idx_specs.append(spec)
        if expr[0] == "var":
            if expr[1] == "end":
                return False
            rhs_spec = (4, expr[1], None)
        else:
            rhs_spec = _pure_spec(expr, True)
            if rhs_spec is None:
                return False
        # [name, steps, fname, idx_specs, rhs_spec, semi,
        #  plain_cell] -- plain_cell is [hook, fields copy]
        # once the hook verdict for this statement is plain.
        return [name, steps, fname, tuple(idx_specs),
                rhs_spec, st[-1] is True, None]

    def _operand_val(spec, env):
        kind = spec[0]
        if kind == 1:
            return spec[1]
        v = env.get(spec[1])
        if type(v) is not _nd or v.size != 1:
            return None
        dt = v.dtype.type
        if dt is _f64t:
            return v.item()
        if kind == 5 and dt is _boolt:
            return 1.0 if v.item() else 0.0
        return None

    def _pure_val(spec, env):
        kind = spec[0]
        if kind == 2:
            a = _operand_val(spec[2][0], env)
            if a is None:
                return None
            b = _operand_val(spec[2][1], env)
            if b is None:
                return None
            op = spec[1]
            if op == "+":
                r = a + b
            elif op == "-":
                r = a - b
            elif op == "*":
                r = a * b
            elif b == 0.0:
                return None
            else:
                r = a / b
            if r == 0.0:
                # A zero from a logical operand is +0.0,
                # never -0.0 (step 1141's rule); recheck the
                # operand variables only on this rare path.
                for s in spec[2]:
                    if s[0] == 5:
                        v = env.get(s[1])
                        if type(v) is _nd and v.size == 1 \
                                and v.dtype.type is _boolt:
                            return 0.0
            return r
        if kind == 3:
            a = _operand_val(spec[2], env)
            if a is None:
                return None
            r = -a if spec[1] == "-" else a
            if r == 0.0 and spec[2][0] == 5:
                v = env.get(spec[2][1])
                if type(v) is _nd and v.size == 1 \
                        and v.dtype.type is _boolt:
                    return 0.0
            return r
        return _operand_val(spec, env)

    def _grid(data, rows, cols, need_rows, need_cols, fields):
        grid = []
        for r in range(need_rows):
            if r < rows:
                row = list(data[r])
                while len(row) < need_cols:
                    row.append({f: _empty() for f in fields})
            else:
                row = [{f: _empty() for f in fields}
                       for _ in range(need_cols)]
            grid.append(row)
        return grid

    def exec_stmt(self, st):
        if st[0] != "lassign":
            return prev(self, st)
        entry = _PLANS.get(id(st))
        if entry is None or entry[0] is not st:
            plan = _build_plan(st)
            if len(_PLANS) > 8192:
                _PLANS.clear()
            _PLANS[id(st)] = (st, plan)
        else:
            plan = entry[1]
        if plan is False:
            return prev(self, st)
        name, psteps, fname, idx_specs, rhs, semi, cell = plan
        if st[2] is not psteps:
            return prev(self, st)
        if not semi and self._echo_results:
            return prev(self, st)
        env = self.env
        base = env.get(name)
        if type(base) is not _StructArray:
            return prev(self, st)
        fields = base.fields
        hook = getattr(_mr, "_HANDLE_STRUCT_ASSIGN_HOOK", None)
        plain = cell is not None and cell[0] is hook \
            and cell[1] == fields
        if not plain and fname not in fields:
            return prev(self, st)
        if len(idx_specs) == 1:
            spec = idx_specs[0]
            if spec[0] == 0:
                v = env.get(spec[1])
                if type(v) is not _nd or v.size != 1 \
                        or v.dtype.type is not _f64t:
                    return prev(self, st)
                fv = v.item()
            elif spec[0] == 1:
                fv = spec[1]
            else:
                fv = _pure_val(spec, env)
                if fv is None:
                    return prev(self, st)
            if fv != fv or fv < 1 or fv > 100000000 \
                    or fv != int(fv):
                return prev(self, st)
            idx = (int(fv),)
        else:
            idx = []
            for spec in idx_specs:
                fv = _pure_val(spec, env)
                if fv is None or fv != fv or fv < 1 \
                        or fv > 100000000 or fv != int(fv):
                    return prev(self, st)
                idx.append(int(fv))
        if rhs[0] == 4:
            v = env.get(rhs[1])
            if type(v) is not _nd or v.size != 1:
                return prev(self, st)
            dt = v.dtype.type
            if dt is _f64t:
                raw = v.item()
            elif dt is _boolt:
                raw = bool(v.item())
            else:
                return prev(self, st)
        elif rhs[0] == 2:
            # Binary over two operands, inlined; the generic
            # _pure_val decides every other shape.
            sa, sb = rhs[2]
            a = _operand_val(sa, env)
            if a is None:
                return prev(self, st)
            b = _operand_val(sb, env)
            if b is None:
                return prev(self, st)
            op = rhs[1]
            if op == "+":
                raw = a + b
            elif op == "-":
                raw = a - b
            elif op == "*":
                raw = a * b
            elif b == 0.0:
                return prev(self, st)
            else:
                raw = a / b
            if raw == 0.0 and (sa[0] == 5 or sb[0] == 5):
                for s_ in (sa, sb):
                    if s_[0] == 5:
                        v = env.get(s_[1])
                        if type(v) is _nd and v.size == 1 \
                                and v.dtype.type is _boolt:
                            raw = 0.0
                            break
        else:
            raw = _pure_val(rhs, env)
            if raw is None:
                return prev(self, st)
        data = base.data
        rows = len(data)
        cols = len(data[0]) if rows else (
            getattr(base, "_ncols", None) or 0)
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
        # Unique ownership of base and data, before the hook
        # is consulted so a delegation never calls it twice.
        # No guard above this layer binds the base, so the
        # expectation is exactly 3.
        if _getrefcount(base) != 3 \
                or _getrefcount(data) != 3:
            return prev(self, st)
        if type(raw) is bool:
            val = _np_empty((1, 1), dtype=bool)
        else:
            val = _np_empty((1, 1))
        val[0, 0] = raw
        if hook is not None:
            if not plain:
                # Step 1125's inert restriction, inlined.
                inert = True
                for f in fields:
                    if f in _ID_FIELDS:
                        inert = False
                        break
                if inert and elem is not None:
                    if len(elem) != len(fields):
                        inert = False
                    else:
                        for f in fields:
                            if f not in elem:
                                inert = False
                                break
                            ev = elem[f]
                            if type(ev) is not _nd \
                                    or ev.dtype.kind \
                                    not in "fiubc":
                                inert = False
                                break
                if not inert:
                    return prev(self, st)
                copied = dict(elem) if elem is not None \
                    else {f: _empty() for f in fields}
                handled = hook(
                    _StructArray._from_grid(fields, [[copied]]),
                    fname, val)
                if handled is not None:
                    # Step 1141's finish for a handled
                    # element; the hook is not called again.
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
                plan[6] = [hook, list(fields)]
            elif elem is not None:
                # Plain verdict cached; the element itself
                # must still be inert (its values can change
                # between executions). The fields are the
                # cached copy's equal, so no ID field.
                if len(elem) != len(fields):
                    return prev(self, st)
                for f in fields:
                    if f not in elem:
                        return prev(self, st)
                    ev = elem[f]
                    if type(ev) is not _nd \
                            or ev.dtype.kind not in "fiubc":
                        return prev(self, st)
        # In-place write on the uniquely owned base. A row
        # list or element dict with an extra reference is
        # copied and seated instead of mutated.
        if need_cols > cols:
            for r in range(rows):
                row = data[r]
                if _getrefcount(row) != 3:
                    row = list(row)
                    data[r] = row
                while len(row) < need_cols:
                    row.append({f: _np_empty((0, 0))
                                for f in fields})
        while len(data) < need_rows:
            data.append([{f: _np_empty((0, 0))
                          for f in fields}
                         for _ in range(need_cols)])
        if getattr(base, "_ncols", None) is not None:
            base._ncols = None
        row = data[i]
        elem = row[j]
        if _getrefcount(elem) != 3:
            elem = dict(elem)
            row[j] = elem
        elem[fname] = val

    exec_stmt._speed1148 = True
    PATCHED.update({"_exec": exec_stmt})
    interp._exec = exec_stmt
    _mr._speed1148_originals = ORIGINALS
    _mr._speed1148_patched = PATCHED
    return {}
