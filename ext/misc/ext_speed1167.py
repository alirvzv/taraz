"""Step 1167 (speed lane): struct build loop, whole-loop cut.

The step-1162 competitor re-measure (notes/COMPETITOR-
REMEASURE-2026-12-30f-fa.md) left struct build n=2000,
clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; end;, at
0.027988 s CPU -- 836x a Julia Vector{NamedTuple} and 38.9x
a Python list-of-dicts (native equivalents, not same-meaning;
same-syntax Octave was not measured that run). Steps 1125/
1141/1148 cut the per-statement assignment; step 1148 named
the remainder honestly: the interpreter loop itself, a filler
dict plus two empty arrays per growth, a scalar array per
assignment, and the ownership/inert checks -- closing it
needed loop specialization or another struct representation.
Steps 1154/1160 since specialized _exec_for loops in a layer
above the statement chain, so this module does the same for
the struct build: it wraps _exec_for above ext_speed1160
(load order is by basename, ext_compat last; no ext_compat
module wraps _exec_for -- checked this step) and takes a
range loop whose whole body is one or more
name(i).field = rhs; statements on one target, subscript
exactly the loop variable, rhs a pure scalar tree over the
loop variable and invariant float64/logical/complex128
scalar variables (step 1160's subset and JIT operator
mapping), at least 64 iterations, integer bounds/step, every
index >= 1. The base is absent or an exact StructArray; the
final grid is built directly -- existing element dicts copied
(value semantics: a pre-loop alias keeps its object), gap
elements filled with distinct empty arrays per field exactly
as sequential growth leaves them, written values as (1,1)
views into one buffer per statement when every produced
value is one wrap class (step 1160's representation change,
same invisibility argument: distinct slots, disjoint buffer
elements, _is_unshared conservative on views). Mixed wrap
classes, a non-struct base, an oversized final grid (cells
> 8*n + 1024, so a huge existing array with a short loop
keeps the in-place path), or anything else delegates whole
to the captured predecessor before the environment is
touched, so an exception in value evaluation also delegates
on pristine state.

Field order is sequential: base fields, then body fields in
first-appearance order; element dict key order follows the
same accretion. Linear-index mapping is the core's: a base
with at most one row grows as a row, a one-column base grows
as a column, a wider base maps column-major and grows
columns. The loop variable ends at the last range value.

The handle-struct hook is neither skipped nor assumed plain:
when _HANDLE_STRUCT_ASSIGN_HOOK is present, the taken form
must satisfy step 1125's inert restriction (no ID field in
the final field list, every existing element dict carrying
exactly the base fields with numeric/logical/complex ndarray
values), and the hook is consulted once per body statement
with a representative element exactly as the first sequential
iteration would present it (fields before that statement's
field is added, element copy or growth filler, first value),
verdicts cached per (hook, fields, field) as step 1148 caches
per statement. A handled verdict or a hook exception
delegates whole; the environment is still pristine, so the
production chain then decides -- and calls the hook -- itself.
Maintenance constraint, same class as steps 1141/1148: a
future _exec_for, _exec or exec_lassign wrapper that would
act on this form must be re-audited here, because this layer
seats above the whole statement chain.

TARAZ_NO_SPEED1167=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1167_originals / mr._speed1167_patched so
fuzz/bench1167.py can interleave pre/post arms in one
process; the pre arm is exactly the behaviour before this
step. When mr.py grows a struct-build loop specialization
(or buffer-backed scalar field values), this module becomes
a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

_PURE_KINDS = frozenset(
    ("num", "var", "un", "bin", "transpose", "ctranspose"))
_ID_FIELDS = frozenset(
    ("ID", "Id", "InstrId", "DaqId", "ImaqId", "RosId"))
_MIN_ITERS = 64
_MAX_BODY = 16
_PLAIN_CACHE = {}
_RHS_CACHE = {}
_BUILDER_CACHE = {}


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1167") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec_for, "_speed1167", False):
        return {}
    prev_for = interp._exec_for
    ORIGINALS.update({"_exec_for": prev_for})

    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)
    _c128 = np.dtype(np.complex128)
    _StructArray = _mr.StructArray
    _scalar_array = _mr._scalar_value_array
    _colon_params = _mr._colon_params
    _validate = _mr._validate_field_name
    _empty = _mr._empty_array
    _inf = float("inf")
    _CODEGEN_GLOBALS = {"_div": _mr._jit_div,
                        "_pow": _mr._jit_pow,
                        "_conj": _mr._jit_conj}

    # -- pure scalar trees (step 1160's subset, verbatim) --
    def _pure_tree(node):
        stack = [node]
        while stack:
            nd = stack.pop()
            if type(nd) is not tuple or not nd:
                return False
            kind = nd[0]
            if kind not in _PURE_KINDS:
                return False
            if kind == "var":
                if nd[1] == "end":
                    return False
            elif kind == "num":
                if type(nd[1]) not in (float, int, complex):
                    return False
            elif kind == "un":
                if nd[1] not in ("~", "-", "+"):
                    return False
                stack.append(nd[2])
            elif kind == "bin":
                stack.append(nd[2])
                stack.append(nd[3])
            else:  # transpose / ctranspose
                stack.append(nd[1])
        return True

    def _scalar_const(env, name):
        v = env.get(name)
        if type(v) is _nd and v.size == 1 and v.dtype in (
                _f64, _bool, _c128):
            return True, v.item()
        return False, None

    def _codegen(node, placeholders):
        kind = node[0]
        if kind == "num":
            if isinstance(node[1], complex):
                return repr(complex(node[1]))
            return repr(float(node[1]))
        if kind == "var":
            return placeholders.get(node[1])
        if kind == "un":
            x = _codegen(node[2], placeholders)
            if x is None:
                return None
            if node[1] == "~":
                return f"(({x}) == 0)"
            return f"({node[1]}({x}))"
        if kind == "ctranspose":
            x = _codegen(node[1], placeholders)
            return None if x is None else f"_conj({x})"
        if kind == "transpose":
            x = _codegen(node[1], placeholders)
            return None if x is None else f"({x})"
        if kind == "bin":
            op = node[1]
            left = _codegen(node[2], placeholders)
            right = _codegen(node[3], placeholders)
            if left is None or right is None:
                return None
            if op in ("+", "-", "*"):
                return f"(({left}) {op} ({right}))"
            if op == ".*":
                return f"(({left}) * ({right}))"
            if op in ("/", "./"):
                return f"_div({left}, {right})"
            if op in ("\\", ".\\"):
                return f"_div({right}, {left})"
            if op in ("^", ".^"):
                return f"_pow({left}, {right})"
            if op in ("==", "<", ">", "<=", ">="):
                return f"(({left}) {op} ({right}))"
            if op == "~=":
                return f"(({left}) != ({right}))"
            if op in ("&", "&&"):
                return f"(({left}) != 0 and ({right}) != 0)"
            if op in ("|", "||"):
                return f"(({left}) != 0 or ({right}) != 0)"
            return None
        return None

    def _compile_rhs(node, env, special):
        # Compiled form cached per rhs node (holding the node,
        # so its id cannot be recycled while the entry lives;
        # AST nodes are immutable, as the core JIT treats
        # them). Invariant values are re-read per execution.
        entry = _RHS_CACHE.get(id(node))
        if entry is not None and entry[0] is node \
                and entry[1] == special:
            fn, const_names = entry[2], entry[3]
            if fn is None:
                return None
        else:
            placeholders = dict(special)
            const_names = []
            stack = [node]
            while stack:
                nd = stack.pop()
                kind = nd[0]
                if kind == "var":
                    name = nd[1]
                    if name not in placeholders:
                        placeholders[name] = \
                            f"_k{len(const_names)}"
                        const_names.append(name)
                elif kind == "un":
                    stack.append(nd[2])
                elif kind == "bin":
                    stack.append(nd[2])
                    stack.append(nd[3])
                elif kind in ("transpose", "ctranspose"):
                    stack.append(nd[1])
            src = _codegen(node, placeholders)
            if src is None:
                fn = None
            else:
                params = [special[name] for name in special] + \
                    [f"_k{i}" for i in range(len(const_names))]
                fn = eval(f"lambda {','.join(params)}: {src}",
                          _CODEGEN_GLOBALS, {})
            if len(_RHS_CACHE) > 8192:
                _RHS_CACHE.clear()
            _RHS_CACHE[id(node)] = (
                node, dict(special), fn, const_names)
            if fn is None:
                return None
        consts = []
        for name in const_names:
            ok, value = _scalar_const(env, name)
            if not ok:
                return None
            consts.append(value)
        return fn, consts

    def _dict_builder(fields):
        """Cached [{field: view, ...}, ...] builder over one
        view list per field; field names are validated
        identifiers, quoted with repr regardless."""
        key = tuple(fields)
        fn = _BUILDER_CACHE.get(key)
        if fn is None:
            params = [f"_c{i}" for i in range(len(fields))]
            items = ",".join(
                f"{f!r}:{p}" for f, p in zip(fields, params))
            fn = eval(
                f"lambda {','.join(params)}: "
                f"[{{{items}}} for {','.join(params)}, "
                f"in zip({','.join(params)})]",
                {}, {})
            if len(_BUILDER_CACHE) > 1024:
                _BUILDER_CACHE.clear()
            _BUILDER_CACHE[key] = fn
        return fn

    def _range_values(self, expr):
        if expr[0] != "range":
            return None
        nodes = [expr[1], expr[3]]
        if expr[2] is not None:
            nodes.append(expr[2])
        if not all(_pure_tree(n) for n in nodes):
            return None
        try:
            a = self._simple_scalar_value(expr[1])
            step = self._simple_scalar_value(expr[2]) \
                if expr[2] is not None else 1.0
            b = self._simple_scalar_value(expr[3])
        except Exception:
            return None
        if a is None or step is None or b is None \
                or type(a) is bool or type(step) is bool \
                or type(b) is bool \
                or type(a) is complex \
                or type(step) is complex \
                or type(b) is complex:
            return None
        if a != a or step != step or b != b \
                or a in (_inf, -_inf) \
                or step in (_inf, -_inf, 0.0) \
                or b in (_inf, -_inf) \
                or a != int(a) or step != int(step):
            return None
        n, _colon_c = _colon_params(a, step, b)
        if n < _MIN_ITERS:
            return None
        first, last = int(a), int(a) + (n - 1) * int(step)
        if min(first, last) < 1 \
                or max(first, last) > 100000000:
            return None
        return first, int(step), n, last

    def _views(vals):
        """(1,1) views into one buffer for a homogeneous
        value list, or None when the wrap classes mix."""
        kinds = set(map(type, vals))
        if kinds <= {float, int}:
            buf = np.array(vals, dtype=np.float64)
        elif kinds == {bool}:
            buf = np.array(vals, dtype=bool)
        elif kinds == {complex}:
            buf = np.array(vals, dtype=np.complex128)
        else:
            return None
        return list(buf.reshape(-1, 1, 1))

    def _exec_for_build(self, st, body):
        var, expr = st[1], st[2]
        # -- body form: name(i).field = rhs; ... --
        name = None
        stmts = []          # (field, rhs node)
        for stmt in body:
            if stmt[0] != "lassign" or len(stmt) < 4:
                return False
            if name is None:
                name = stmt[1]
                if name == var:
                    return False
            elif stmt[1] != name:
                return False
            steps = stmt[2]
            if type(steps) is not list or len(steps) != 2:
                return False
            s0, s1 = steps
            if s0[0] != "index" or s1[0] != "field" \
                    or len(s0[1]) != 1 \
                    or s0[1][0] != ("var", var) \
                    or type(s1[1]) is not str:
                return False
            try:
                _validate(s1[1], "فیلد")
            except Exception:
                return False
            rhs = stmt[3]
            if not _pure_tree(rhs):
                return False
            # the target itself may not be read by the rhs
            stack = [rhs]
            while stack:
                nd = stack.pop()
                if nd[0] == "var" and nd[1] == name:
                    return False
                for part in nd[1:]:
                    if type(part) is tuple:
                        stack.append(part)
            stmts.append((s1[1], rhs))
        env = self.env
        base = env.get(name)
        if base is not None and type(base) is not _StructArray:
            return False
        got = _range_values(self, expr)
        if got is None:
            return False
        first, step, n, last = got
        kmax = max(first, last)
        if base is None:
            base_fields, rows0, cols0, data0 = [], 0, 0, []
        else:
            base_fields = list(base.fields)
            data0 = base.data
            rows0 = len(data0)
            cols0 = len(data0[0]) if rows0 else (
                getattr(base, "_ncols", None) or 0)
        fields = list(base_fields)
        for fname, _rhs in stmts:
            if fname not in fields:
                fields.append(fname)
        # -- final shape (core linear-index mapping) --
        if rows0 <= 1:
            mode = "row"
            need_rows, need_cols = 1, max(cols0, kmax)
        elif cols0 == 1:
            mode = "col"
            need_rows, need_cols = max(rows0, kmax), 1
        else:
            mode = "grid"
            need_rows = rows0
            need_cols = max(cols0, (kmax - 1) // rows0 + 1)
        if need_rows * need_cols > 8 * n + 1024:
            return False

        def pos(k):
            if mode == "row":
                return 0, k - 1
            if mode == "col":
                return k - 1, 0
            return (k - 1) % rows0, (k - 1) // rows0

        # -- evaluate every statement's values first; the
        # environment is untouched until the loop is known
        # to complete, so any failure delegates pristine --
        ks = range(first, last + (1 if step > 0 else -1), step)
        try:
            views_per_stmt = []
            for fname, rhs in stmts:
                if rhs[0] == "var" and rhs[1] == var:
                    buf = np.arange(first, last + step, step,
                                    dtype=np.float64)
                    if buf.size != n:
                        return False
                    views_per_stmt.append(
                        list(buf.reshape(-1, 1, 1)))
                    continue
                compiled = _compile_rhs(rhs, env, {var: "_i"})
                if compiled is None:
                    return False
                fn, consts = compiled
                vals = [fn(float(k), *consts) for k in ks]
                views = _views(vals)
                if views is None:
                    return False
                views_per_stmt.append(views)
        except Exception:
            return False

        # -- handle-struct hook: inert restriction plus one
        # representative consultation per statement --
        hook = getattr(_mr, "_HANDLE_STRUCT_ASSIGN_HOOK", None)
        if hook is not None:
            for f in fields:
                if f in _ID_FIELDS:
                    return False
            for row in data0:
                for elem in row:
                    if len(elem) != len(base_fields):
                        return False
                    for f in base_fields:
                        if f not in elem:
                            return False
                        ev = elem[f]
                        if type(ev) is not _nd \
                                or ev.dtype.kind not in "fiubc":
                            return False
            i0, j0 = pos(first)
            if i0 < rows0 and j0 < cols0:
                rep = dict(data0[i0][j0])
            else:
                rep = {f: _empty() for f in base_fields}
            fields_cur = list(base_fields)
            try:
                for (fname, _rhs), views in zip(
                        stmts, views_per_stmt):
                    key = (hook, tuple(fields_cur), fname)
                    if key not in _PLAIN_CACHE:
                        handled = hook(
                            _StructArray._from_grid(
                                list(fields_cur), [[dict(rep)]]),
                            fname, views[0])
                        if handled is not None:
                            return False
                        if len(_PLAIN_CACHE) > 4096:
                            _PLAIN_CACHE.clear()
                        _PLAIN_CACHE[key] = True
                    if fname not in fields_cur:
                        fields_cur.append(fname)
                    rep[fname] = views[0]
            except Exception:
                return False

        # -- build the final grid --
        body_fields = [f for f, _r in stmts]
        if mode == "row" and first == 1 and step == 1 \
                and rows0 * cols0 == 0 \
                and len(set(body_fields)) == len(body_fields) \
                and set(body_fields) == set(fields) \
                and need_cols == n:
            by_field = dict(zip(body_fields, views_per_stmt))
            cols_views = [by_field[f] for f in fields]
            grid = [_dict_builder(fields)(*cols_views)]
        else:
            grid = []
            for r in range(need_rows):
                row = []
                for c in range(need_cols):
                    if r < rows0 and c < cols0:
                        elem = dict(data0[r][c])
                        for f in fields:
                            if f not in elem:
                                elem[f] = _empty()
                    else:
                        elem = {f: _empty() for f in fields}
                    row.append(elem)
                grid.append(row)
            positions = [pos(k) for k in ks]
            for (fname, _rhs), views in zip(
                    stmts, views_per_stmt):
                for (i, j), view in zip(positions, views):
                    grid[i][j][fname] = view
        if self._frames:
            line = self._stmt_line(body[-1])
            if line is not None:
                self._frames[-1]["line"] = line
        env[var] = _scalar_array(float(last))
        out = _StructArray._from_grid(fields, grid)
        if type(base) is _StructArray:
            env[name] = out
        else:
            self._set_var(name, out)
        return True

    def exec_for(self, st):
        var, expr, body = st[1], st[2], st[3]
        if not 1 <= len(body) <= _MAX_BODY \
                or self._breakpoints \
                or self._debug_step \
                or self._debug_step_out is not None \
                or self._echo_on or self._profile_on \
                or self._parfor_depth:
            return prev_for(self, st)
        if self._echo_results and any(
                stmt[-1] is not True for stmt in body):
            return prev_for(self, st)
        if _exec_for_build(self, st, body):
            return
        return prev_for(self, st)

    exec_for._speed1167 = True
    PATCHED.update({"_exec_for": exec_for})
    interp._exec_for = exec_for
    _mr._speed1167_originals = ORIGINALS
    _mr._speed1167_patched = PATCHED
    return {}
