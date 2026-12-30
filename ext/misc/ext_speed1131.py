"""Step 1131 (speed lane): cell build/read.

The competitor re-measure 2026-12-30c (step 1123) left the
cell path the largest measured gap after step 1125 cut the
struct build: c=cell(1,2000); for i=1:2000; c{i}=i; end;
at 0.002949 s CPU (86.8x Julia, 0.45x Octave) and the read
s=0; for i=1:2000; s=s+c{i}; end; at 0.001157 s (20.0x
Julia). Step 1111 already put scalar cell content in the
JIT subset; the floor it named, the 1x1 representation of
every cell, is what remains. Profiled this step before any
change (interleaved medians, process_time, this machine):
the build statement cell(1,2000) alone ~1010 us of the
~2560 us build, of which ~735 us is cell_ctor creating
2000 distinct empty 0x0 arrays that the loop then
overwrites; the write loop ~1450 us, of which wrapping
2000 Python floats as fresh 1x1 arrays ~960 us and the
rest JIT codegen/compile (re-done on every execution),
marshal and commit; the read loop ~1340 us, of which the
JIT marshal's content type check (a set comprehension of
(type, shape, dtype) triples) ~430 us, content extraction
[v.item() for v in flat] ~185 us, codegen/compile and
dispatch most of the rest, and the sequential sum itself
only ~50 us.

This module wraps _exec, eval_call and _exec_for (load
order puts it after ext_speed1125 and before the
ext_compat guards, so the captured predecessors are
exactly the current behaviour) and answers three forms in
one layer each. Anything else delegates whole to the
captured predecessor before any evaluation with side
effects, so the exact result or error stands:

1. name = cell(dims); and cell(dims) as an expression,
   with one to three pure scalar dimension expressions
   (the cell_ctor contract replicated: integer, >= 0,
   one dimension means square, trailing ones past two
   dimensions dropped, a remaining ND shape delegates;
   bool/complex/non-integer/negative dimensions delegate
   so the constructor's exact error stands). The taken
   construction shares ONE fresh empty 0x0 array object
   across every slot of the new cell instead of a distinct
   empty per slot. That is safe under the value semantics
   the house already has: contents are already shared
   between aliases (b=c shares every content object), an
   empty array has no element any path can mutate in
   place, growth of an extracted [] copies (measured:
   x=c{1}; x(1)=5 and x(end+1)=7 leave c{1} and c{2}
   0x0), and a slot write replaces the reference, never
   the object. The empty is fresh per construction, not a
   module singleton, so its refcount is exactly the slot
   count. Shadow resolution replicates the core order
   (env, nested/local function, class, static method,
   function, imports, plain .m file with the core lookup
   cache), as ext_speed1121 does for fft; the cell
   builtin chain is core -> ext_compat397 only (lazy
   index), and this form replicates that constructor.

2. A range for loop whose whole body is one cell-content
   assignment c{i}=rhs; (also c{1,i}=rhs; / c{i,1}=rhs;)
   on an existing exact 2-D CellArray, at least 64
   iterations, integer bounds/step with every index in
   bounds (growth delegates), rhs a pure scalar tree over
   the loop variable and invariant float64/logical/
   complex128 scalar variables (integer/single-class
   variables delegate: their arithmetic class is the
   core's). The rhs is code-generated once per loop
   execution with the JIT's own operator mapping
   (_jit_div/_jit_pow/_jit_conj, so division/power/
   conjugate edge semantics are the compiled subset's),
   evaluated per iteration in Python, and each result
   wrapped exactly as the JIT commit wraps it (float/int
   -> fresh 1x1 double, bool -> logical scalar, complex
   -> 1x1 complex128). The new grid copies every row
   shallow and replaces only written slots, so untouched
   contents keep their objects and a pre-loop alias keeps
   its value; nothing in the environment is touched until
   the whole loop has succeeded, so an exception delegates
   whole to the predecessor on pristine state. The loop
   variable is seated once to the last colon value.

3. A range for loop whose whole body is one assignment
   s=rhs; where rhs is a pure scalar tree over s, the
   loop variable, invariant scalars as above, and cell
   reads c{i} (same index forms) on an existing exact
   2-D CellArray, at least 64 iterations, indices in
   bounds. Contents are validated and extracted once:
   every content an exact ndarray (set(map(type, flat)),
   a C loop) whose item() is a float, bool or complex
   (set(map(type, vals))); a matrix/string/nested/
   integer-class content delegates whole, exactly the
   JIT marshal's boundary but without its per-element
   Python triple construction (single contents extract
   as the exact double the core's arithmetic widens to,
   measured step 1131). The reduction then runs
   sequentially in Python -- never sum(), whose
   compensated summation would change rounding -- with
   the plain s=s+c{i} / s=c{i}-s shapes inlined and the
   general tree code-generated as in (2). s is seated
   once at the end; an exception before that delegates
   whole on pristine state.

Debug/breakpoint/echo/profile states delegate, as the
JIT tier's own checks do. TARAZ_NO_SPEED1131=1 disables
the patch entirely. The captured predecessors and seated
wrappers are exposed as mr._speed1131_originals /
mr._speed1131_patched so fuzz/bench1131.py can interleave
pre/post arms in one process. The durable fix belongs in
mr.py and the cell constructor (shared empty in
cell_ctor, a cheaper JIT marshal content check, a JIT
compile cache); this module then becomes a no-op and can
be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

_DIRS_CACHE = {}
_PURE_KINDS = frozenset(
    ("num", "var", "un", "bin", "transpose", "ctranspose"))
_MIN_ITERS = 64
_MAX_CELLS = 100_000_000


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1131") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1131", False):
        return {}
    prev_exec = interp._exec
    prev_eval_call = interp.eval_call
    prev_for = interp._exec_for
    ORIGINALS.update({"_exec": prev_exec,
                      "eval_call": prev_eval_call,
                      "_exec_for": prev_for})

    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)
    _c128 = np.dtype(np.complex128)
    _CellArray = _mr.CellArray
    _scalar_array = _mr._scalar_value_array
    _logical_scalar = _mr._logical_scalar
    _colon_params = _mr._colon_params
    _inf = float("inf")
    _getcwd = os.getcwd
    _stat = os.stat
    _join = os.path.join
    _normpath = os.path.normpath
    _isabs = os.path.isabs
    _CODEGEN_GLOBALS = {"_div": _mr._jit_div,
                        "_pow": _mr._jit_pow,
                        "_conj": _mr._jit_conj}

    # -- shadow resolution, as ext_speed1121 (core order) --
    def _find_plain(self, name):
        cwd = _getcwd()
        path = self._path
        key = (cwd, tuple(path)) if path else (cwd, ())
        dirs = _DIRS_CACHE.get(key)
        if dirs is None:
            first = _normpath(cwd)
            built = [first]
            seen = {first}
            for p in path:
                ap = _normpath(p) if _isabs(p) \
                    else _normpath(_join(cwd, p))
                if ap not in seen:
                    seen.add(ap)
                    built.append(ap)
            dirs = tuple(built)
            if len(_DIRS_CACHE) > 128:
                _DIRS_CACHE.clear()
            _DIRS_CACHE[key] = dirs
        try:
            if len(dirs) == 1:
                stamps = (_stat(".").st_mtime_ns,)
            else:
                stamps = (_stat(".").st_mtime_ns,) + tuple(
                    _stat(d).st_mtime_ns for d in dirs[1:])
        except OSError:
            return self._find_file(name)
        cache_key = (name, dirs)
        hit = self._lookup_cache.get(cache_key)
        if hit is not None and hit[0] == stamps:
            return hit[1]
        found = self._find_file(name)
        self._lookup_cache[cache_key] = (stamps, found)
        return found

    def _shadowed(self, name):
        frames = self._frames
        if frames:
            if self._find_nested(name) is not None:
                return True
            frame = frames[-1]
            if frame.get("locals", {}).get(name) is not None:
                return True
        if name in self.classes:
            return True
        if frames:
            cur = self._current_class()
            if cur is not None and name in cur.methods \
                    and cur.methods[name].static:
                return True
        if name in self.functions:
            return True
        if frames:
            frame = frames[-1]
            imports = frame.get("imports") or {}
            wildcards = frame.get("import_wildcards") or ()
            package = frame.get("package")
            if package is None:
                cls = frame.get("class_ctx")
                package = cls.package if cls is not None \
                    else None
        else:
            imports = self._imports
            wildcards = self._import_wildcards
            package = None
        if name in imports or wildcards or package:
            return True
        return _find_plain(self, name) is not None

    # -- pure scalar trees --
    def _pure_tree(node):
        # True when the tree is literals, variables and
        # arithmetic only (no call/index/field/cell node can
        # hide a side effect), with no 'end' variable.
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
        # (True, python value) for an invariant float64/
        # logical/complex128 1x1 scalar variable, else
        # (False, None): integer/single-class arithmetic
        # class is the core's, as in the JIT subset.
        v = env.get(name)
        if type(v) is _nd and v.size == 1 and v.dtype in (
                _f64, _bool, _c128):
            return True, v.item()
        return False, None

    def _codegen(node, placeholders):
        # Python source for a pure scalar tree, operator
        # mapping verbatim from the JIT codegen; placeholders
        # maps variable names to parameter names. None when
        # a variable or operator is outside the subset.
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
        """Compile a pure rhs tree to (fn, consts) where fn
        takes the special placeholders' values first (in
        `special` name order) then the invariant constants.
        special maps a variable name to its parameter name.
        None when outside the subset."""
        placeholders = dict(special)
        consts = []
        stack = [node]
        while stack:
            nd = stack.pop()
            kind = nd[0]
            if kind == "var":
                name = nd[1]
                if name not in placeholders:
                    ok, value = _scalar_const(env, name)
                    if not ok:
                        return None
                    placeholders[name] = f"_k{len(consts)}"
                    consts.append(value)
            elif kind == "un":
                stack.append(nd[2])
            elif kind == "bin":
                stack.append(nd[2])
                stack.append(nd[3])
            elif kind in ("transpose", "ctranspose"):
                stack.append(nd[1])
        src = _codegen(node, placeholders)
        if src is None:
            return None
        params = [special[name] for name in special] + \
            [f"_k{i}" for i in range(len(consts))]
        fn = eval(f"lambda {','.join(params)}: {src}",
                  _CODEGEN_GLOBALS, {})
        return fn, consts

    # -- form 1: cell(dims) construction --
    def _cell_construct(self, argnodes):
        """The taken cell(dims) value, or None to delegate.
        argnodes are pure scalar trees; nothing is evaluated
        with side effects before a delegation."""
        if not 1 <= len(argnodes) <= 3:
            return None
        dims = []
        for node in argnodes:
            if not _pure_tree(node):
                return None
            try:
                v = self._simple_scalar_value(node)
            except Exception:
                return None
            if v is None or type(v) is bool \
                    or type(v) is complex:
                return None
            if v != v or v in (_inf, -_inf) or v < 0 \
                    or v != int(v):
                return None
            dims.append(int(v))
        if len(dims) == 1:
            dims = [dims[0], dims[0]]
        while len(dims) > 2 and dims[-1] == 1:
            dims.pop()
        if len(dims) > 2:
            return None
        rows, cols = dims
        if rows * cols > _MAX_CELLS:
            return None
        if "cell" in self.env or _shadowed(self, "cell"):
            return None
        if rows == 0:
            return _CellArray._from_grid([], ncols=cols)
        empty = np.empty((0, 0))
        return _CellArray._from_grid(
            [[empty] * cols for _ in range(rows)])

    def exec_stmt(self, st):
        if st[0] != "assign":
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call" or rhs[1] != "cell":
            return prev_exec(self, st)
        if self._profile_on or (self._echo_results
                                and st[-1] is not True):
            return prev_exec(self, st)
        out = _cell_construct(self, rhs[2])
        if out is None:
            return prev_exec(self, st)
        target = st[1]
        old = self.env.get(target)
        if old is None or type(old) is _nd:
            self.env[target] = out
        else:
            self._set_var(target, out)

    def eval_call(self, name, argnodes):
        if name != "cell":
            return prev_eval_call(self, name, argnodes)
        if self._profile_on or self._nout_stack[-1] != 1:
            return prev_eval_call(self, name, argnodes)
        out = _cell_construct(self, argnodes)
        if out is None:
            return prev_eval_call(self, name, argnodes)
        return out

    # -- forms 2 and 3: cell loops --
    def _range_values(self, expr, limit):
        """(values, last) for an integer range loop whose
        every value lies in 1..limit and whose count clears
        the threshold, else None. Bounds are pure scalar
        trees, evaluated without side effects."""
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
        if min(first, last) < 1 or max(first, last) > limit:
            return None
        return first, int(step), n, last

    def _cell_index_form(argnodes, var):
        """'linear' / 'row' / 'col' for c{i} / c{1,i} /
        c{i,1} with the loop variable as the varying
        subscript, else None."""
        if len(argnodes) == 1:
            node = argnodes[0]
            if node[0] == "var" and node[1] == var:
                return "linear"
            return None
        if len(argnodes) == 2:
            a, b = argnodes
            if a[0] == "num" and a[1] == 1 \
                    and b[0] == "var" and b[1] == var:
                return "row"
            if b[0] == "num" and b[1] == 1 \
                    and a[0] == "var" and a[1] == var:
                return "col"
        return None

    def _limit(form, rows, cols):
        if form == "row":
            return cols if rows >= 1 else 0
        if form == "col":
            return rows if cols >= 1 else 0
        return rows * cols

    def _wrap(value):
        tv = type(value)
        if tv is float or tv is int:
            cell_v = np.empty((1, 1))
            cell_v[0, 0] = value
            return cell_v
        if tv is bool:
            return _logical_scalar(value)
        cell_v = np.empty((1, 1), dtype=complex)
        cell_v[0, 0] = value
        return cell_v

    def _exec_for_write(self, st, stmt):
        var, expr = st[1], st[2]
        name, argnodes, rhs = stmt[1], stmt[2], stmt[3]
        if name == var:
            return False
        form = _cell_index_form(argnodes, var)
        if form is None:
            return False
        base = self.env.get(name)
        if type(base) is not _CellArray \
                or base._nd_flat is not None:
            return False
        rows, cols = base.shape
        got = _range_values(self, expr,
                            _limit(form, rows, cols))
        if got is None:
            return False
        first, step, _n, last = got
        if not _pure_tree(rhs):
            return False
        # the cell itself may not be read by the rhs: it is
        # being written, and the snapshot semantics of a
        # per-iteration read are the general path's
        stack = [rhs]
        while stack:
            nd = stack.pop()
            if nd[0] == "var" and nd[1] == name:
                return False
            for part in nd[1:]:
                if type(part) is tuple:
                    stack.append(part)
        bare = rhs[0] == "var" and rhs[1] == var
        compiled = None
        if not bare:
            compiled = _compile_rhs(
                rhs, self.env, {var: "_i"})
            if compiled is None:
                return False
        # write into a shallow row copy; nothing in the
        # environment is touched until the loop completes,
        # so an exception delegates on pristine state
        data = [list(row) for row in base.data]
        empty = np.empty
        ks = range(first, last + (1 if step > 0 else -1), step)
        try:
            if form == "row" or (form == "linear"
                                 and rows == 1):
                row = data[0]
                if bare:
                    for k in ks:
                        cell_v = empty((1, 1))
                        cell_v[0, 0] = k
                        row[k - 1] = cell_v
                else:
                    fn, consts = compiled
                    for k in ks:
                        row[k - 1] = _wrap(fn(float(k), *consts))
            elif form == "col" or (form == "linear"
                                   and cols == 1):
                if bare:
                    for k in ks:
                        cell_v = empty((1, 1))
                        cell_v[0, 0] = k
                        data[k - 1][0] = cell_v
                else:
                    fn, consts = compiled
                    for k in ks:
                        data[k - 1][0] = _wrap(
                            fn(float(k), *consts))
            else:
                fn, consts = compiled if not bare else (None, ())
                for k in ks:
                    v = float(k) if bare else fn(float(k),
                                                  *consts)
                    data[(k - 1) % rows][(k - 1) // rows] = \
                        _wrap(v)
        except Exception:
            return False
        if self._frames:
            line = self._stmt_line(stmt)
            if line is not None:
                self._frames[-1]["line"] = line
        self.env[var] = _scalar_array(float(last))
        old = self.env.get(name)
        out = _CellArray._from_grid(
            data, ncols=cols if rows == 0 else None)
        if type(old) is _CellArray:
            self.env[name] = out
        else:
            self._set_var(name, out)
        return True

    def _exec_for_read(self, st, stmt):
        var, expr = st[1], st[2]
        target, rhs = stmt[1], stmt[2]
        if target == var:
            return False
        # locate the cell reads; every one must be the same
        # c{...} form, and the rest a pure scalar tree
        cell_name = None
        form = None
        stack = [rhs]
        while stack:
            nd = stack.pop()
            if type(nd) is not tuple or not nd:
                return False
            kind = nd[0]
            if kind == "cellindex":
                base_node, argnodes = nd[1], nd[2]
                if base_node[0] != "var":
                    return False
                if cell_name is None:
                    cell_name = base_node[1]
                    form = _cell_index_form(argnodes, var)
                    if form is None:
                        return False
                elif base_node[1] != cell_name \
                        or _cell_index_form(argnodes, var) \
                        != form:
                    return False
            elif kind in _PURE_KINDS:
                if kind == "var" and nd[1] == "end":
                    return False
                for part in nd[1:]:
                    if type(part) is tuple:
                        stack.append(part)
            else:
                return False
        if cell_name is None or cell_name == target \
                or cell_name == var:
            return False
        base = self.env.get(cell_name)
        if type(base) is not _CellArray \
                or base._nd_flat is not None:
            return False
        ok, s0 = _scalar_const(self.env, target)
        if not ok:
            return False
        rows, cols = base.shape
        got = _range_values(self, expr,
                            _limit(form, rows, cols))
        if got is None:
            return False
        first, step, _n, last = got
        # contents in iteration order, by slice where the
        # form allows it (no per-element position tuples)
        start = first - 1
        stop = last if step > 0 else (
            last - 2 if last > 1 else None)
        if form == "row" or (form == "linear" and rows == 1):
            flat = base.data[0][start:stop:step]
        elif form == "col" or (form == "linear"
                               and cols == 1):
            flat = [row[0]
                    for row in base.data[start:stop:step]]
        else:
            ks = range(first, last + (1 if step > 0 else -1),
                       step)
            flat = [base.data[(k - 1) % rows][(k - 1) // rows]
                    for k in ks]
        if set(map(type, flat)) != {_nd}:
            return False
        try:
            vals = [v.item() for v in flat]
        except Exception:
            return False
        if not set(map(type, vals)) <= {float, bool, complex}:
            return False
        # plain reduction shapes inline, general tree
        # code-generated with the content as _x
        simple = None
        if rhs[0] == "bin" and rhs[1] in ("+", "-", "*"):
            left, right = rhs[2], rhs[3]
            if left[0] == "var" and left[1] == target \
                    and right[0] == "cellindex":
                simple = (rhs[1], True)
            elif right[0] == "var" and right[1] == target \
                    and left[0] == "cellindex":
                simple = (rhs[1], False)
        try:
            if simple is not None:
                op, s_first = simple
                s = s0
                if op == "+":
                    for v in vals:
                        s = s + v
                elif op == "*":
                    for v in vals:
                        s = s * v
                elif s_first:
                    for v in vals:
                        s = s - v
                else:
                    for v in vals:
                        s = v - s
            else:
                def substitute(node):
                    if node[0] == "cellindex":
                        return ("var", "\x00x")
                    return tuple(
                        substitute(p) if type(p) is tuple
                        else p for p in node)
                compiled = _compile_rhs(
                    substitute(rhs), self.env,
                    {"\x00x": "_x", target: "_s", var: "_i"})
                if compiled is None:
                    return False
                fn, consts = compiled
                s = s0
                ks = range(first,
                           last + (1 if step > 0 else -1), step)
                for k, v in zip(ks, vals):
                    s = fn(v, s, float(k), *consts)
        except Exception:
            return False
        if type(s) not in (float, int, bool, complex):
            return False
        if self._frames:
            line = self._stmt_line(stmt)
            if line is not None:
                self._frames[-1]["line"] = line
        self.env[var] = _scalar_array(float(last))
        old = self.env.get(target)
        out = _wrap(s)
        if type(old) is _nd:
            self.env[target] = out
        else:
            self._set_var(target, out)
        return True

    def exec_for(self, st):
        var, expr, body = st[1], st[2], st[3]
        if len(body) != 1 or self._breakpoints \
                or self._debug_step \
                or self._debug_step_out is not None \
                or self._echo_on or self._profile_on:
            return prev_for(self, st)
        stmt = body[0]
        if self._echo_results and stmt[-1] is not True:
            return prev_for(self, st)
        if stmt[0] == "cassign":
            if _exec_for_write(self, st, stmt):
                return
        elif stmt[0] == "assign":
            if _exec_for_read(self, st, stmt):
                return
        return prev_for(self, st)

    exec_stmt._speed1131 = True
    eval_call._speed1131 = True
    exec_for._speed1131 = True
    PATCHED.update({"_exec": exec_stmt,
                    "eval_call": eval_call,
                    "_exec_for": exec_for})
    interp._exec = exec_stmt
    interp.eval_call = eval_call
    interp._exec_for = exec_for
    _mr._speed1131_originals = ORIGINALS
    _mr._speed1131_patched = PATCHED
    return {}
