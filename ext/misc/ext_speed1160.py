"""Step 1160 (speed lane): cell build, buffer-backed contents.

The step-1150 competitor re-measure (notes/COMPETITOR-
REMEASURE-2026-12-30e-fa.md) left cell build n=2000,
c=cell(1,2000); for i=1:2000; c{i}=i; end;, at 0.001766 s
CPU -- 48.8x Julia 1.13.6, the largest remaining ratio
after the struct/loop cuts (0.27x Octave 8.4.0; cell read
0.000402 s, 6.94x Julia). Step 1131 already took this
loop out of the interpreter; what remains is its floor,
named there: every slot a fresh 1x1 ndarray. Profiled
this step before any change (this machine, loadavg ~2):
the write loop is ~1.3-1.4 ms of the ~1.5 ms build, and
micro-benchmarks put np.empty((1,1)) + setitem + list
store at ~430-450 ns per slot (~0.89 ms per 2000), while
list(buf.reshape(-1,1,1)) -- 2000 distinct (1,1) views
into one float64 buffer -- costs ~0.28 ms per 2000
including the arange that fills the buffer. Allocation
of 2000 array objects is the cost either way; a view
object is simply cheaper to make than an owning array,
and the values land in one C-filled buffer instead of
2000 Python setitems.

This module wraps _exec_for above ext_speed1154 (load
order is by basename, ext_compat last) and takes exactly
the write form step 1131 takes -- a range for loop whose
whole body is one c{i}=rhs; / c{1,i}=rhs; / c{i,1}=rhs;
on an existing exact 2-D CellArray, at least 64
iterations, integer bounds/step, every index in bounds
(growth delegates), rhs a pure scalar tree over the loop
variable and invariant float64/logical/complex128 scalar
variables -- with one change of representation: when
every produced value is the same wrap class (all
float/int, all bool, or all complex), the contents are
(1,1) views into one freshly allocated buffer instead of
2000 owning 1x1 arrays. The bare form c{i}=i fills the
buffer with arange; the general form evaluates the
code-generated rhs per iteration into a Python list (the
JIT operator mapping, as in step 1131) and converts the
list in C. Mixed wrap classes delegate whole to the
captured predecessor, so step 1131's per-slot wrap --
and every other behaviour -- stands exactly. Nothing in
the environment is touched until the whole loop has
succeeded, so an exception delegates whole on pristine
state; untouched slots keep their objects, the new grid
copies every row shallow, and a pre-loop alias keeps its
value, all as in step 1131.

Why views are semantically invisible here:

* Each view is a distinct ndarray object of shape (1,1)
  and the wrap dtype (float64 / bool / complex128),
  writeable, C-contiguous, nbytes 8/1/16 -- every
  value-level reader (size, class, isequal, cellfun,
  cell2mat, save, arithmetic) sees the same content step
  1131 produced. Distinct slots hold distinct objects;
  repeated extraction of one slot returns the one object,
  as before.
* Slots never share an element: view k addresses buffer
  element k only, so no write through one slot's content
  can change another slot's value. The one aliasing
  question is the pre-existing one -- an extracted
  x=c{1} is the slot's object -- and the core already
  answers it for views: _is_unshared (mr.py) treats
  disjoint views of one owner as shared memory
  (conservative: it only costs a copy), so x(1)=99 with
  c (or any sibling extraction) still in scope copies
  before writing; with no other name sharing the buffer
  root, an in-place write lands in a buffer element no
  one else can observe. Bool/complex contents never
  write in place at all (_is_unshared requires float64).
  Step 1131's shared-empty construction is the precedent
  for sharing under a proof; this shares storage, never
  an element.
* The honest cost: extracting one content retains the
  whole buffer (16 KB at n=2000) for as long as the
  extraction lives, where an owning 1x1 retains 8 bytes.
  MATLAB copies on extraction; Taraz already shares
  content objects between aliases, so retention -- not
  value -- is the only new observable, and it is bounded
  by the cell the value came from.

Cell read (s=s+c{i}) is deliberately not taken here:
profiled, its cost is per-element item() extraction
(~0.14 ms per 2000) plus validation set constructions
and the sequential sum; a buffer-aware read would need
a versioned link from CellArray to buffer, and the
core's unique-ownership in-place slot write mutates the
CellArray object itself, so any stashed link can go
stale -- that fix belongs in mr.py with a version
counter, not in this layer. TARAZ_NO_SPEED1160=1
disables the patch entirely. The captured predecessor
and seated wrapper are exposed as
mr._speed1160_originals / mr._speed1160_patched so
fuzz/bench1160.py can interleave pre/post arms in one
process. When mr.py grows buffer-backed scalar cell
contents (or a cheaper scalar wrap), this module
becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

_PURE_KINDS = frozenset(
    ("num", "var", "un", "bin", "transpose", "ctranspose"))
_MIN_ITERS = 64


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1160") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec_for, "_speed1160", False):
        return {}
    prev_for = interp._exec_for
    ORIGINALS.update({"_exec_for": prev_for})

    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)
    _c128 = np.dtype(np.complex128)
    _CellArray = _mr.CellArray
    _scalar_array = _mr._scalar_value_array
    _colon_params = _mr._colon_params
    _inf = float("inf")
    _CODEGEN_GLOBALS = {"_div": _mr._jit_div,
                        "_pow": _mr._jit_pow,
                        "_conj": _mr._jit_conj}

    # -- pure scalar trees (step 1131's subset, verbatim) --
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

    # -- range / index forms (step 1131, verbatim) --
    def _range_values(self, expr, limit):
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

    def _views(vals):
        """(1,1) views into one buffer for a homogeneous
        value list, or None when the wrap classes mix
        (step 1131's per-slot wrap then stands)."""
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
        first, step, n, last = got
        if not _pure_tree(rhs):
            return False
        # the cell itself may not be read by the rhs
        stack = [rhs]
        while stack:
            nd = stack.pop()
            if nd[0] == "var" and nd[1] == name:
                return False
            for part in nd[1:]:
                if type(part) is tuple:
                    stack.append(part)
        bare = rhs[0] == "var" and rhs[1] == var
        try:
            if bare:
                # integer colon values, exact in float64 at
                # any in-bounds index; arange fills in C
                buf = np.arange(first, last + step, step,
                                dtype=np.float64)
                if buf.size != n:
                    return False
                views = list(buf.reshape(-1, 1, 1))
            else:
                compiled = _compile_rhs(
                    rhs, self.env, {var: "_i"})
                if compiled is None:
                    return False
                fn, consts = compiled
                ks = range(first,
                           last + (1 if step > 0 else -1),
                           step)
                vals = [fn(float(k), *consts) for k in ks]
                views = _views(vals)
                if views is None:
                    return False
            # write into a shallow row copy; nothing in the
            # environment is touched until the loop
            # completes, so an exception delegates whole
            data = [list(row) for row in base.data]
            if form == "row" or (form == "linear"
                                 and rows == 1):
                start = first - 1
                stop = last if step > 0 else (
                    last - 2 if last > 1 else None)
                data[0][start:stop:step] = views
            elif form == "col" or (form == "linear"
                                   and cols == 1):
                ks = range(first,
                           last + (1 if step > 0 else -1),
                           step)
                for k, view in zip(ks, views):
                    data[k - 1][0] = view
            else:
                ks = range(first,
                           last + (1 if step > 0 else -1),
                           step)
                for k, view in zip(ks, views):
                    data[(k - 1) % rows][(k - 1) // rows] = view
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

    def exec_for(self, st):
        var, expr, body = st[1], st[2], st[3]
        if len(body) != 1 or self._breakpoints \
                or self._debug_step \
                or self._debug_step_out is not None \
                or self._echo_on or self._profile_on \
                or self._parfor_depth:
            return prev_for(self, st)
        stmt = body[0]
        if self._echo_results and stmt[-1] is not True:
            return prev_for(self, st)
        if stmt[0] == "cassign" \
                and _exec_for_write(self, st, stmt):
            return
        return prev_for(self, st)

    exec_for._speed1160 = True
    PATCHED.update({"_exec_for": exec_for})
    interp._exec_for = exec_for
    _mr._speed1160_originals = ORIGINALS
    _mr._speed1160_patched = PATCHED
    return {}
