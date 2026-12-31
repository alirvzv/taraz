"""Step 1306 (speed lane): struct build plan cache --
repeat executions of the same build loop skip the
re-validation the layers below redo every run.

The assigned gap is build+readall n=2000 against native
Julia (step 1299 closed part of the read tail; latest
4.22-6.77x). Profiling this step (medians, process_time,
loadavg ~1.4): fused build 44.5 us, structcall 50.8,
impure (sin) 89.2, of which the actual NumPy work is
arange 1.85 + 2*iv 1.81 (sin(iv) 37.4 impure). The rest
is per-run re-derivation in steps 1239/1232: body-shape
validation, _pure_tree walks, _validate_field_name regex
per field, rhs walks for the target-read check,
_compile_rhs cache lookups, _range_n pure checks plus
_simple_scalar_value and _colon_params, the handle-struct
hook representative walk, and an errstate context
(3.88 us fresh; a seterr save/restore round trip is
2.11). None of that depends on the environment except
the pieces listed below, and the AST is immutable --
mr.parse_source even returns the identical AST object
for a repeated source (verified this step), and a loop
inside a function re-executes one AST by construction.

This module seats one _exec_for replacement above step
1239's (load order by basename; no ext_compat module
wraps _exec_for, re-checked this step) and caches a
structural plan per for-statement AST (id-keyed, holding
the AST so the id cannot be recycled; capped, cleared
whole). The plan covers exactly the union of the forms
steps 1239/1232 already take:

  for i = 1[:1]:n, st(i).f = rhs; ... end   (1239 if any
      rhs has a whitelisted unary call, else 1232)
  for i = 1[:1]:n, st(i) = struct('f', rhs, ...); end

with their rhs subset (pure trees over num/var/un/bin/
transpose plus sin/cos/tan/sinh/cosh/tanh/exp/abs/floor/
ceil/fix/sign calls), distinct validated fields, rhs not
reading the target, 1..16 statements, n in [64, 1e8].

A plan is only a candidate until one delegated run
proves the layers below take it: the first execution of
a candidate delegates whole to the captured predecessor
(1239/1232 validate, consult the handle-struct hook and
build exactly as before), and the plan is confirmed only
if that run installed a fresh _LazyStructArray1232 with
the expected fields, shape (1, n) and column dtypes,
recording the hook object and the base fields it was
confirmed under. A structurally non-matching loop is
negative-cached (the AST cannot change); an
environment-blocked candidate is never negative-cached
and retries confirmation on the next run.

Confirmed repeat runs re-check everything that can
change between runs before touching the environment:
the interpreter gates (breakpoints, debug, echo,
profile, parfor, echo-results semicolons), hook identity
(a different hook object delegates and re-confirms; the
same hook is not re-consulted, which is exactly the
answer steps 1239/1232's own _PLAIN_CACHE would give for
the recorded base fields), the base (absent, or an empty
exact StructArray whose fields equal the recorded ones
and whose column count does not exceed n), the range
bound values when they are not numeric literals (literal
bounds are folded into the plan once, through the same
_colon_params), shadowing of every called name and of
struct (env, functions, classes, imports, then <name>.m
in the current folder and each _path entry, re-tested on
every call; os.access instead of step 1239's
os.path.isfile, a superset that only delegates more),
and every invariant rhs variable (still a size-1 float64
ndarray, re-read). Anything failing delegates whole
before any mutation, so the exact result, partial
effects and error stand.

Buffers are computed by lambdas code-generated from the
same expression trees with the same parenthesization
steps 1239/1232 generate, so every NumPy operation runs
in the same order on the same buffers and the columns
are bit-identical; the identity rhs still takes the
arange buffer itself, scalar results still np.full, and
the install (loop variable scalar, lazy columns,
_set_var vs direct env write, frame line) replicates
the layers below. The one mechanical substitution is
np.seterr(all="ignore") with restore in a finally
instead of an errstate context: the same warning state
is in force during buffer evaluation and restored
after, measured 2.11 vs 3.88 us.

Honesty constraint: this deletes repeated validation
and dispatch, it does not defer or approximate any
element work; every column buffer is fully computed on
every run, and the first run of any loop pays the full
predecessor cost. The durable fix belongs in core (a
columnar StructArray and a compiled loop plan); this
module then becomes a no-op and can be deleted. mr.py is
untouched this step.

Maintenance constraint, same class as steps 1141-1299:
if steps 1239/1232 or core _exec_for change the
semantics of these forms (base conditions, hook
consultation, rhs subset, install), this layer must be
re-audited, because it replicates that result on repeat
runs. TARAZ_NO_SPEED1306=1 disables the patch entirely.
The captured predecessor and seated wrapper are exposed
as mr._speed1306_originals / mr._speed1306_patched, and
mr._speed1306_enabled is a one-element flag list:
clearing it makes the wrapper delegate whole, which is
how fuzz/bench1306.py interleaves pre/post arms in one
process (the pre arm is the full current stack, plus one
flag check and one plan lookup). Guard:
tests/speed/test_speed1306.py.
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

_PURE_KINDS = frozenset(
    ("num", "var", "un", "bin", "transpose", "ctranspose"))
_UNARY = ("sin", "cos", "tan", "sinh", "cosh", "tanh",
          "exp", "abs", "floor", "ceil", "fix", "sign")
_MIN_ITERS = 64
_MAX_BODY = 16
_PLANS = {}


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1306") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec_for, "_speed1306", False):
        return {}
    lazy_cls = getattr(_mr, "_LazyStructArray1232", None)
    if lazy_cls is None:
        # Step 1232's layer is disabled or absent; without
        # its class there is no lazy build to confirm, so
        # stay out entirely (step 1239's own rule).
        return {}
    prev_for = interp._exec_for
    ORIGINALS.update({"_exec_for": prev_for})

    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)
    _StructArray = _mr.StructArray
    _scalar_array = _mr._scalar_value_array
    _colon_params = _mr._colon_params
    _validate = _mr._validate_field_name
    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join
    _arange = np.arange
    _full = np.full
    _array = np.array
    _seterr = np.seterr
    _inf = float("inf")
    _ufuncs = {"_f_" + name: getattr(np, name)
               for name in _UNARY if name != "fix"}
    _ufuncs["_f_fix"] = np.trunc

    # -- structural plan building (static AST only) --
    def _walk(node):
        stack = [node]
        while stack:
            nd = stack.pop()
            if type(nd) is tuple:
                yield nd
                stack.extend(nd[1:])
            elif type(nd) is list:
                stack.extend(nd)

    def _pure_tree(node):
        # Step 1239's subset verbatim (the union form).
        for nd in _walk(node):
            if not nd:
                return False
            kind = nd[0]
            if kind == "call":
                if nd[1] not in _UNARY or len(nd[2]) != 1:
                    return False
            elif kind in _PURE_KINDS:
                if kind == "var" and nd[1] == "end":
                    return False
                if kind == "num" and type(nd[1]) not in (
                        float, int, complex):
                    return False
                if kind == "un" and nd[1] not in (
                        "~", "-", "+"):
                    return False
            else:
                return False
        return True

    def _const_denominator(node):
        if node[0] != "num" or type(node[1]) not in (
                float, int):
            return None
        v = float(node[1])
        if v == 0.0 or v != v:
            return None
        return v

    def _codegen(node, placeholders):
        # Step 1239's codegen verbatim: same source, same
        # operation order, bit-identical buffers.
        kind = node[0]
        if kind == "num":
            if type(node[1]) not in (float, int):
                return None
            return repr(float(node[1])), "float"
        if kind == "var":
            src = placeholders.get(node[1])
            return None if src is None else (src, "float")
        if kind == "call":
            got = _codegen(node[2][0], placeholders)
            if got is None or got[1] != "float":
                return None
            return f"_f_{node[1]}({got[0]})", "float"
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
            if op in ("+", "-", "*", ".*"):
                if lt != "float" or rt != "float":
                    return None
                sym = "*" if op == ".*" else op
                return f"(({lx}) {sym} ({rx}))", "float"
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

    def _compile_rhs(node, var):
        """(fn, const_names, want_dtype, call_names) or
        None. Static: invariant values are re-read per
        run, call shadowing is re-tested per run."""
        placeholders = {var: "_iv"}
        const_names = []
        calls = []
        for nd in _walk(node):
            if nd[0] == "var":
                name = nd[1]
                if name not in placeholders:
                    placeholders[name] = \
                        f"_k{len(const_names)}"
                    const_names.append(name)
            elif nd[0] == "call":
                if nd[1] not in calls:
                    calls.append(nd[1])
        got = _codegen(node, placeholders)
        if got is None:
            return None
        src, rtype = got
        params = ["_iv"] + [f"_k{i}" for i in
                            range(len(const_names))]
        fn = eval(f"lambda {','.join(params)}: {src}",
                  dict(_ufuncs), {})
        want = _bool if rtype == "bool" else _f64
        return fn, tuple(const_names), want, tuple(calls)

    def _bound_plan(expr):
        """(n_or_None, bound_nodes_or_None) or None to
        reject structurally. Literal bounds fold through
        the same checks _range_n applies; other bounds
        keep their nodes for per-run evaluation."""
        if type(expr) is not tuple or not expr \
                or expr[0] != "range" or len(expr) != 4:
            return None
        nodes = (expr[1], expr[2], expr[3])
        for nd in (expr[1], expr[3]):
            if not _pure_tree(nd):
                return None
        if expr[2] is not None and not _pure_tree(expr[2]):
            return None
        vals = []
        for nd in nodes:
            if nd is None:
                vals.append(1.0)
            elif nd[0] == "num" \
                    and type(nd[1]) in (float, int):
                vals.append(float(nd[1]))
            else:
                return None, nodes
        a, step, b = vals
        if a != 1.0 or step != 1.0 or b != b \
                or b in (_inf, -_inf):
            return None
        n, _colon_c = _colon_params(a, step, b)
        if n < _MIN_ITERS or n > 100000000:
            return None
        return n, None

    def _build_plan(st):
        """Structural plan dict, or None (negative-cache
        it: the AST cannot change). Environment-dependent
        acceptance is not decided here."""
        if len(st) != 5:
            return None
        var, expr, body = st[1], st[2], st[3]
        if type(var) is not str or type(body) is not list \
                or not 1 <= len(body) <= _MAX_BODY:
            return None
        bound = _bound_plan(expr)
        if bound is None:
            return None
        n_fixed, bound_nodes = bound
        first = body[0]
        if type(first) is not tuple or len(first) < 4:
            return None
        form = None
        name = None
        stmts = []          # (field, rhs node)
        if first[0] == "iassign":
            if len(body) != 1:
                return None
            form = "structcall"
            name = first[1]
            if type(name) is not str or name == var \
                    or first[2] != [("var", var)]:
                return None
            rhs = first[3]
            if type(rhs) is not tuple or len(rhs) < 3 \
                    or rhs[0] != "call" or rhs[1] != "struct":
                return None
            args = rhs[2]
            if type(args) is not list or not args \
                    or len(args) % 2 \
                    or len(args) // 2 > _MAX_BODY:
                return None
            for k in range(0, len(args), 2):
                fnode, vnode = args[k], args[k + 1]
                if type(fnode) is not tuple \
                        or fnode[0] != "str" \
                        or type(fnode[1]) is not str:
                    return None
                stmts.append((fnode[1], vnode))
        elif first[0] == "lassign":
            form = "indexed"
            for stmt in body:
                if type(stmt) is not tuple \
                        or stmt[0] != "lassign" \
                        or len(stmt) < 4:
                    return None
                if name is None:
                    name = stmt[1]
                    if type(name) is not str or name == var:
                        return None
                elif stmt[1] != name:
                    return None
                steps = stmt[2]
                if type(steps) is not list or len(steps) != 2:
                    return None
                s0, s1 = steps
                if type(s0) is not tuple \
                        or type(s1) is not tuple \
                        or s0[0] != "index" or s1[0] != "field" \
                        or len(s0[1]) != 1 \
                        or s0[1][0] != ("var", var) \
                        or type(s1[1]) is not str:
                    return None
                stmts.append((s1[1], stmt[3]))
        else:
            return None
        fields = [f for f, _r in stmts]
        if len(set(fields)) != len(fields):
            return None
        compiled = []
        calls = []
        for fname, rhs in stmts:
            try:
                _validate(fname, "فیلد")
            except Exception:
                return None
            if type(rhs) is not tuple or not _pure_tree(rhs):
                return None
            if any(nd[0] == "var" and nd[1] == name
                   for nd in _walk(rhs)):
                return None
            got = _compile_rhs(rhs, var)
            if got is None:
                return None
            compiled.append(got)
            for c in got[3]:
                if c not in calls:
                    calls.append(c)
        if form == "structcall":
            calls.append("struct")
        return {
            "var": var, "name": name, "form": form,
            "fields": tuple(fields),
            "compiled": tuple(compiled),
            "calls": tuple(calls),
            "n_fixed": n_fixed, "bound_nodes": bound_nodes,
            "all_semi": all(
                type(stmt) is tuple and stmt[-1] is True
                for stmt in body),
            "body_last": body[-1],
            "confirmed": None,   # (hook, base_fields tuple)
        }

    # -- per-run environment checks --
    def _shadowed(self, name):
        if name in self.env or name in self.functions \
                or name in self.classes \
                or name in self._imports \
                or self._import_wildcards:
            return True
        fname = name + ".m"
        if _access(fname, _F_OK):
            return True
        path = self._path
        return bool(path) and any(
            _access(_join(d, fname), _F_OK) for d in path)

    def _base_state(self, name):
        """(base, base_fields tuple, cols0) for an absent
        or empty exact StructArray target, else None.
        Step 1239's _empty_base, tuple fields."""
        base = self.env.get(name)
        if base is None:
            return None, (), 0
        if type(base) is not _StructArray:
            return None
        rows0 = len(base.data)
        cols0 = len(base.data[0]) if rows0 else (
            getattr(base, "_ncols", None) or 0)
        if rows0 * cols0 != 0 or rows0 > 1:
            return None
        return base, tuple(base.fields), cols0

    def _range_n(self, bound_nodes):
        """Per-run bound evaluation, steps 1239/1232's
        _range_n value checks (pure-tree already static)."""
        try:
            a = self._simple_scalar_value(bound_nodes[0])
            step = self._simple_scalar_value(bound_nodes[1]) \
                if bound_nodes[1] is not None else 1.0
            b = self._simple_scalar_value(bound_nodes[2])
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

    def _expected_fields(plan, base_fields):
        fields = list(base_fields)
        for f in plan["fields"]:
            if f not in fields:
                fields.append(f)
        return fields

    def _try_fast(self, plan):
        """True if the confirmed plan ran; False delegates
        whole with the environment untouched."""
        hook, base_fields = plan["confirmed"]
        if getattr(_mr, "_HANDLE_STRUCT_ASSIGN_HOOK",
                   None) is not hook:
            return False
        got = _base_state(self, plan["name"])
        if got is None:
            return False
        base, got_fields, cols0 = got
        if got_fields != base_fields:
            return False
        n = plan["n_fixed"]
        if n is None:
            n = _range_n(self, plan["bound_nodes"])
            if n is None:
                return False
        if cols0 > n:
            return False
        for cname in plan["calls"]:
            if _shadowed(self, cname):
                return False
        env = self.env
        consts_per = []
        for _fn, const_names, _want, _calls in \
                plan["compiled"]:
            consts = []
            for cname in const_names:
                v = env.get(cname)
                if type(v) is not _nd or v.size != 1 \
                        or v.dtype is not _f64:
                    return False
                consts.append(v.item())
            consts_per.append(consts)
        iv = _arange(1, n + 1, dtype=np.float64)
        bufs = []
        iv_taken = False
        old_err = _seterr(all="ignore")
        try:
            for (fn, _cn, want, _calls), consts in zip(
                    plan["compiled"], consts_per):
                res = fn(iv, *consts)
                if type(res) is _nd:
                    if res.shape != (n,):
                        return False
                    if res is iv and not iv_taken:
                        buf = iv
                        iv_taken = True
                    elif res is iv or res.dtype is not want:
                        buf = _array(res, dtype=want)
                    else:
                        buf = res
                else:
                    buf = _full(n, res, dtype=want)
                bufs.append(buf)
        except Exception:
            return False
        finally:
            _seterr(**old_err)
        fields = _expected_fields(plan, base_fields)
        by_field = dict(zip(plan["fields"], bufs))
        if len(by_field) != len(fields):
            return False
        columns = [by_field[f] for f in fields]
        if self._frames:
            line = self._stmt_line(plan["body_last"])
            if line is not None:
                self._frames[-1]["line"] = line
        env[plan["var"]] = _scalar_array(float(n))
        out = lazy_cls(fields, columns)
        if type(base) is _StructArray:
            env[plan["name"]] = out
        else:
            self._set_var(plan["name"], out)
        return True

    def _confirm(self, plan, hook, base_fields, n,
                 before_id):
        """Record confirmation if the delegated run just
        installed the lazy build this plan describes."""
        if n is None:
            return
        out = self.env.get(plan["name"])
        if type(out) is not lazy_cls or id(out) == before_id:
            return
        fields = _expected_fields(plan, base_fields)
        if out.fields != fields or out.shape != (1, n):
            return
        want_by_field = {
            f: plan["compiled"][j][2]
            for j, f in enumerate(plan["fields"])}
        cols = out._cols1232
        if len(cols) != len(fields):
            return
        for f, col in zip(fields, cols):
            if type(col) is not _nd or col.shape != (n,) \
                    or col.dtype is not want_by_field.get(f):
                return
        plan["confirmed"] = (hook, base_fields)

    def exec_for(self, st):
        if not ENABLED[0] or type(st) is not tuple \
                or len(st) != 5:
            return prev_for(self, st)
        if self._breakpoints or self._debug_step \
                or self._debug_step_out is not None \
                or self._echo_on or self._profile_on \
                or self._parfor_depth:
            return prev_for(self, st)
        entry = _PLANS.get(id(st))
        if entry is None:
            plan = _build_plan(st)
            if len(_PLANS) > 4096:
                _PLANS.clear()
            _PLANS[id(st)] = (st, plan)
        elif entry[0] is st:
            plan = entry[1]
        else:
            return prev_for(self, st)
        if plan is None:
            return prev_for(self, st)
        if self._echo_results and not plan["all_semi"]:
            return prev_for(self, st)
        if plan["confirmed"] is not None \
                and _try_fast(self, plan):
            return
        # Candidate (or fast-path environment mismatch):
        # delegate whole, then confirm from what the
        # layers below actually installed.
        hook = getattr(_mr, "_HANDLE_STRUCT_ASSIGN_HOOK",
                       None)
        got = _base_state(self, plan["name"])
        base_fields = got[1] if got is not None else None
        n = plan["n_fixed"]
        if n is None and plan["bound_nodes"] is not None:
            n = _range_n(self, plan["bound_nodes"])
        before = self.env.get(plan["name"])
        prev_for(self, st)
        if base_fields is not None:
            _confirm(self, plan, hook, base_fields, n,
                     id(before) if before is not None
                     else None)

    exec_for._speed1306 = True
    PATCHED.update({"_exec_for": exec_for})
    interp._exec_for = exec_for
    _mr._speed1306_originals = ORIGINALS
    _mr._speed1306_patched = PATCHED
    _mr._speed1306_enabled = ENABLED
    return {}
