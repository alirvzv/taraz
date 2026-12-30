"""Step 1172 (speed lane): struct build loop, vectorized rhs.

Step 1167 cut the struct build loop whole (0.0232-0.0246 s
-> 0.0031-0.0034 s CPU at n=2000) and named the honest
remainder: ~1.6 us per element of dict construction, (1,1)
view objects, and per-iteration rhs evaluation. Profiling
this step (cProfile, 300 runs of the bench load on the
production chain) puts the build body itself at the top;
component timing of the bench form splits it into view
lists (~0.37 ms per field at n=2000), the dict builder
(~0.36 ms), and the rhs list comprehension plus
np.array(vals) (~0.26 ms for y=2*i, more for a general rhs).
Views and dicts are the floor of the current representation
-- every element is a dict of distinct (1,1) ndarrays --
but the rhs evaluation is not: a pure scalar tree over the
loop variable vectorizes over the arange buffer in one
numpy pass (~8 us for 2*arange at n=2000).

This module wraps _exec_for above ext_speed1167 (load order
is by basename, ext_compat last; no ext_compat module wraps
_exec_for -- checked step 1167, unchanged) and takes only
the bench form of step 1167's fast path: a 1:n range loop
(n >= 64) whose body is 1..16 name(i).field = rhs;
statements on one target with distinct fields, subscript
exactly the loop variable, base absent or an empty exact
StructArray whose fields are a subset of the body fields
and whose column count does not exceed n. Everything else
delegates whole to the captured predecessor (step 1167)
before the environment is touched.

The rhs must vectorize bit-identically to step 1167's
per-element Python evaluation, so the taken subset is
narrower than 1167's, by static type (float or bool):

- + - * .* on float operands: IEEE float64, identical in
  Python floats and numpy, NaN payloads included (checked
  this step: nan+1, inf-inf, 0*inf, -nan all bit-equal).
- / ./ \\ .\\ only with a nonzero numeric-constant
  denominator: division by zero is where the bits part
  (numpy 0/0 is a negative NaN, Python math.nan positive;
  checked this step), so a possibly-zero denominator
  delegates to step 1167, whose _jit_div decides.
- ^ .^ delegate: Python ** and np.power are not the same
  implementation and bit equality is not guaranteed.
- Comparisons and ~= yield bool; ~x is x == 0; & | && ||
  are (a != 0) & (b != 0) / | -- pure trees, so the lost
  short-circuit is unobservable, and numpy warnings are
  silenced with errstate exactly where Python would have
  produced inf/NaN quietly.
- Arithmetic operands must be statically float: bool under
  arithmetic delegates (Python True+True is 2, numpy bool
  addition is not). Invariant variables must be float64
  scalars (logical/complex invariants delegate); numeric
  constants must be real (complex delegates). Transpose is
  identity on a real scalar; ctranspose likewise here,
  since complex never enters the taken form.
- A constant rhs (no loop variable) materializes with
  np.full; every statement's buffer is its own copy, so
  in-place writes through one field's views can never
  reach another field or another element -- the same
  invisibility argument as steps 1160/1167.

The handle-struct hook is consulted exactly as step 1167
consults it (inert restriction -- here the base is empty,
so no ID field in the final list -- plus one representative
consultation per statement, verdicts cached per
(hook, fields, field)); a handled verdict or hook exception
delegates whole on pristine state. Maintenance constraint,
same class as steps 1141/1148/1167: a future _exec_for,
_exec or exec_lassign wrapper that would act on this form
must be re-audited here, because this layer seats above
the whole statement chain.

TARAZ_NO_SPEED1172=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1172_originals / mr._speed1172_patched so
fuzz/bench1172.py can interleave pre/post arms in one
process; the pre arm is exactly the behaviour before this
step (step 1167's layer). When mr.py grows a vectorized
struct-build specialization, this module becomes a no-op
and can be deleted.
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
    if os.environ.get("TARAZ_NO_SPEED1172") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec_for, "_speed1172", False):
        return {}
    prev_for = interp._exec_for
    ORIGINALS.update({"_exec_for": prev_for})

    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _StructArray = _mr.StructArray
    _scalar_array = _mr._scalar_value_array
    _colon_params = _mr._colon_params
    _validate = _mr._validate_field_name
    _inf = float("inf")

    # -- pure scalar trees (step 1167's subset, verbatim) --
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

    def _const_denominator(node):
        """Nonzero real constant value of a num node, else
        None. Division is taken only over such a denominator
        (see module docstring: 0/0 NaN bits differ)."""
        if node[0] != "num" or type(node[1]) not in (float, int):
            return None
        v = float(node[1])
        if v == 0.0 or v != v:
            return None
        return v

    def _codegen(node, placeholders):
        """(source, static type 'float'|'bool') for the
        vectorized form, or None to delegate. placeholders
        maps variable names to parameter names; the loop
        variable's parameter carries the float64 arange
        vector, invariant parameters carry Python floats."""
        kind = node[0]
        if kind == "num":
            if type(node[1]) not in (float, int):
                return None
            return repr(float(node[1])), "float"
        if kind == "var":
            src = placeholders.get(node[1])
            return None if src is None else (src, "float")
        if kind == "un":
            got = _codegen(node[2], placeholders)
            if got is None:
                return None
            x, tx = got
            if node[1] == "~":
                return f"(({x}) == 0)", "bool"
            if tx != "float":
                return None
            return f"({node[1]}({x}))", "float"
        if kind in ("transpose", "ctranspose"):
            # Identity on a real scalar; complex never enters.
            return _codegen(node[1], placeholders)
        if kind == "bin":
            op = node[1]
            if op in ("^", ".^"):
                return None
            if op in ("/", "./", "\\", ".\\"):
                num_node, den_node = (node[2], node[3]) \
                    if op in ("/", "./") else (node[3], node[2])
                den = _const_denominator(den_node)
                if den is None:
                    return None
                got = _codegen(num_node, placeholders)
                if got is None or got[1] != "float":
                    return None
                return f"(({got[0]}) / {den!r})", "float"
            left = _codegen(node[2], placeholders)
            right = _codegen(node[3], placeholders)
            if left is None or right is None:
                return None
            (lx, lt), (rx, rt) = left, right
            if op in ("+", "-", "*"):
                if lt != "float" or rt != "float":
                    return None
                return f"(({lx}) {op} ({rx}))", "float"
            if op == ".*":
                if lt != "float" or rt != "float":
                    return None
                return f"(({lx}) * ({rx}))", "float"
            if op in ("==", "<", ">", "<=", ">="):
                return f"(({lx}) {op} ({rx}))", "bool"
            if op == "~=":
                return f"(({lx}) != ({rx}))", "bool"
            if op in ("&", "&&"):
                return (f"((({lx}) != 0) & (({rx}) != 0))",
                        "bool")
            if op in ("|", "||"):
                return (f"((({lx}) != 0) | (({rx}) != 0))",
                        "bool")
            return None
        return None

    def _compile_rhs(node, env, var):
        """Compiled vector lambda cached per rhs node
        (holding the node, so its id cannot be recycled
        while the entry lives; AST nodes are immutable, as
        the core JIT treats them). Invariant values are
        re-read per execution and must be float64 scalars."""
        entry = _RHS_CACHE.get(id(node))
        if entry is not None and entry[0] is node \
                and entry[1] == var:
            fn, const_names, rtype = entry[2], entry[3], entry[4]
            if fn is None:
                return None
        else:
            placeholders = {var: "_iv"}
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
            got = _codegen(node, placeholders)
            if got is None:
                fn, rtype = None, None
            else:
                src, rtype = got
                params = ["_iv"] + [f"_k{i}" for i in
                                    range(len(const_names))]
                fn = eval(f"lambda {','.join(params)}: {src}",
                          {}, {})
            if len(_RHS_CACHE) > 8192:
                _RHS_CACHE.clear()
            _RHS_CACHE[id(node)] = (
                node, var, fn, const_names, rtype)
            if fn is None:
                return None
        consts = []
        for name in const_names:
            v = env.get(name)
            if type(v) is not _nd or v.size != 1 \
                    or v.dtype != _f64:
                return None
            consts.append(v.item())
        return fn, consts, rtype

    def _dict_builder(fields):
        """Cached [{field: view, ...}, ...] builder over one
        view list per field (step 1167's, verbatim); field
        names are validated identifiers, quoted with repr
        regardless."""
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

    def _range_n(self, expr):
        """n for a 1:n / 1:1:n range, else None."""
        if expr[0] != "range":
            return None
        nodes = [expr[1], expr[3]]
        if expr[2] is not None:
            nodes.append(expr[2])
        if not all(_pure_tree(nd) for nd in nodes):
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
        if a != 1.0 or step != 1.0 or b != b \
                or b in (_inf, -_inf):
            return None
        n, _colon_c = _colon_params(a, step, b)
        if n < _MIN_ITERS or n > 100000000:
            return None
        return n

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
        body_fields = [f for f, _r in stmts]
        if len(set(body_fields)) != len(body_fields):
            return False
        env = self.env
        base = env.get(name)
        if base is None:
            base_fields = []
        elif type(base) is _StructArray:
            base_fields = list(base.fields)
            rows0 = len(base.data)
            cols0 = len(base.data[0]) if rows0 else (
                getattr(base, "_ncols", None) or 0)
            if rows0 * cols0 != 0 or rows0 > 1:
                return False
            if not set(base_fields) <= set(body_fields):
                return False
        else:
            return False
        n = _range_n(self, expr)
        if n is None:
            return False
        if base is not None and cols0 > n:
            return False
        fields = list(base_fields)
        for fname in body_fields:
            if fname not in fields:
                fields.append(fname)

        # -- evaluate every statement's buffer first; the
        # environment is untouched until the loop is known
        # to complete, so any failure delegates pristine --
        iv = np.arange(1, n + 1, dtype=np.float64)
        try:
            views_per_stmt = []
            with np.errstate(all="ignore"):
                for _fname, rhs in stmts:
                    compiled = _compile_rhs(rhs, env, var)
                    if compiled is None:
                        return False
                    fn, consts, rtype = compiled
                    res = fn(iv, *consts)
                    if type(res) is _nd:
                        if res.shape != (n,):
                            return False
                        # own copy: views must not alias the
                        # shared arange or another statement
                        buf = np.array(
                            res,
                            dtype=bool if rtype == "bool"
                            else np.float64)
                    else:
                        buf = np.full(
                            n, res,
                            dtype=bool if rtype == "bool"
                            else np.float64)
                    views_per_stmt.append(
                        list(buf.reshape(-1, 1, 1)))
        except Exception:
            return False

        # -- handle-struct hook: inert restriction plus one
        # representative consultation per statement, exactly
        # as step 1167 (base is empty here) --
        hook = getattr(_mr, "_HANDLE_STRUCT_ASSIGN_HOOK", None)
        if hook is not None:
            for f in fields:
                if f in _ID_FIELDS:
                    return False
            rep = {}
            fields_cur = list(base_fields)
            # element dicts carry base fields first; the
            # representative starts from the growth filler
            for f in base_fields:
                rep[f] = _mr._empty_array()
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

        # -- build the final grid (bench form) --
        by_field = dict(zip(body_fields, views_per_stmt))
        cols_views = [by_field[f] for f in fields]
        grid = [_dict_builder(fields)(*cols_views)]
        if self._frames:
            line = self._stmt_line(body[-1])
            if line is not None:
                self._frames[-1]["line"] = line
        env[var] = _scalar_array(float(n))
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

    exec_for._speed1172 = True
    PATCHED.update({"_exec_for": exec_for})
    interp._exec_for = exec_for
    _mr._speed1172_originals = ORIGINALS
    _mr._speed1172_patched = PATCHED
    return {}
