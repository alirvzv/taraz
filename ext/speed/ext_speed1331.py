"""Step 1331 (speed lane): lazy numeric cell column for the
cell-build loop, the largest measured competitor gap after
step 1325 (build c=cell(1,2000); for i=1:2000; c{i}=i; end;
~373 us interleaved this step, ~12.3x Julia Vector{Any}
30.2 us; read ~2.6x, concat_sum ~2.2x). Profiling: step
1131 already fuses the loop, so what remains is wrapping
2000 Python floats as 2000 fresh 1x1 ndarrays -- the 1x1
representation floor step 1131 named. A views prototype
(list(buf.reshape(n,1,1))) only reached ~244 us and an
affine rhs (c{i}=2*i+1) costs ~946 us through 1131's
per-iteration codegen, so the representation itself has to
defer: the same move step 1232 made for struct arrays.

This module seats above ext_speed1325/1313/1131 (load order
by basename; no ext_compat module wraps _exec_for or takes
these eval forms, re-checked this step) and wraps
Interpreter._exec_for, Interpreter.eval and
Interpreter.eval_call (the sum/length/numel arm of form 3,
whose literal step 1325 would otherwise evaluate below
this layer). It takes:

1. Build: a range loop for i=1[:1]:n (n >= 64, integer
   bounds, pure scalar bound trees) whose whole body is one
   cell assignment c{i}=rhs / c{1,i}=rhs / c{i,1}=rhs where
   rhs is affine in i (a*i+b over finite float64 constants,
   invariant scalar variables allowed as constants; bare i
   included) and the loop covers every cell of an existing
   exact 1xn / nx1 CellArray, or c is undefined (MATLAB
   growth creates the row/column). The result is a
   _LazyCell1331: a CellArray subclass holding one float64
   buffer (arange, or a*idx+b vectorised -- IEEE float64
   +,* identical to the scalar ops, overflow to Inf as in
   Python floats) and no per-cell objects. The loop
   variable is seated to n; a pre-loop alias keeps the old
   cell object untouched. Anything else -- partial cover,
   step ~= 1, non-affine rhs, existing non-cell, debug /
   echo / profile / breakpoint states -- delegates whole to
   the captured predecessor before anything is mutated.

2. Read: for i=a[:step]:b with one assignment s=s+c{i}
   (also -, *, either side, c{1,i} / c{i,1} forms) over a
   still-lazy cell, folded sequentially in Python over the
   buffer slice -- never sum(), whose compensated summation
   would change rounding -- exactly step 1131's read
   semantics without materialising.

3. Concat: the matrix literal [c{:}] on a still-lazy cell
   returns a fresh (1,n) copy of the buffer (column-major
   order is buffer order for both orientations), so
   sum([c{:}]) rides step 1325's dispatch over it. A
   scalar content read c{k} / c{1,k} / c{k,1} with a
   literal or scalar-variable index in bounds returns a
   fresh 1x1 copy.

Everything else materialises: .data is a property that
builds the ordinary grid once (1x1 views into the buffer)
and invalidates the buffer, so every core/ext path that
touches contents sees a plain grid with correct values and
no fast path can read a stale buffer after a slot write.
shape/size answer from the stored shape without
materialising. Contents are views sharing one buffer;
that is safe under the house value semantics: slot writes
replace references, extracted-content writes copy first
(core _is_unshared scans env incl. cell contents by array
root, and disjoint views of one root read as shared), and
the buffer is never exposed while valid (concat and
content reads copy out; copy()/transpose() copy the
buffer). Exact-type gates below (1131 read, 1313/1325
concat, core JIT cells) simply delegate on the subclass
and the core path materialises -- correct, paid once.

TARAZ_NO_SPEED1331=1 disables the patch entirely.
mr._speed1331_enabled is a one-element flag list (clearing
delegates whole; fuzz/speed1331.py interleaves pre/post
arms in one process). mr._speed1331_lazy exposes the class
for benches/tests. Guard: tests/speed/test_speed1331.py.
When mr.py grows a lazy cell representation, this module
becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

_MIN_BUILD = 64
_MIN_READ = 8
_MAX_CELLS = 100_000_000
_PURE_KINDS = frozenset(
    ("num", "var", "un", "bin", "transpose", "ctranspose"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1331") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec_for, "_speed1331", False):
        return {}
    prev_for = interp._exec_for
    prev_eval = interp.eval
    prev_eval_call = interp.eval_call
    ORIGINALS.update({"_exec_for": prev_for, "eval": prev_eval,
                      "eval_call": prev_eval_call})

    _CellArray = _mr.CellArray
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)
    _c128 = np.dtype(np.complex128)
    _scalar_array = _mr._scalar_value_array
    _logical_scalar = _mr._logical_scalar
    _inf = float("inf")

    class _LazyCell1331(_CellArray):
        """CellArray holding one float64 buffer instead of
        per-cell 1x1 objects until .data is touched."""

        def __init__(self, buf, rows, cols):
            self._buf1331 = buf
            self._rows1331 = rows
            self._cols1331 = cols
            self._data1331 = None
            self._ncols = None
            self._nd_shape = None
            self._nd_flat = None

        @property
        def data(self):
            grid = self._data1331
            if grid is None:
                buf = self._buf1331
                views = list(buf.reshape(-1, 1, 1))
                if self._rows1331 == 1:
                    grid = [views]
                else:
                    grid = [[v] for v in views]
                self._data1331 = grid
                # buffer no longer authoritative: slot writes
                # replace views in the grid, so fast paths
                # must not read the buffer again
                self._buf1331 = None
            return grid

        @data.setter
        def data(self, value):
            self._data1331 = value
            self._buf1331 = None
            self._rows1331 = len(value)
            self._cols1331 = len(value[0]) if value else 0

        @property
        def shape(self):
            if self._nd_shape is not None:
                return self._nd_shape
            if self._data1331 is not None:
                grid = self._data1331
                if grid:
                    return (len(grid), len(grid[0]))
                return (0, self._ncols
                        if self._ncols is not None else 0)
            return (self._rows1331, self._cols1331)

        def copy(self):
            if self._buf1331 is not None:
                return _LazyCell1331(self._buf1331.copy(),
                                     self._rows1331,
                                     self._cols1331)
            return _CellArray(self.data, ncols=self._ncols,
                              nd_shape=self._nd_shape,
                              nd_flat=self._nd_flat)

        def transpose(self):
            if self._buf1331 is not None:
                return _LazyCell1331(self._buf1331.copy(),
                                     self._cols1331,
                                     self._rows1331)
            return super().transpose()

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
                if type(nd[1]) not in (float, int):
                    return False
            elif kind == "un":
                if nd[1] not in ("-", "+"):
                    return False
                stack.append(nd[2])
            elif kind == "bin":
                stack.append(nd[2])
                stack.append(nd[3])
            else:
                stack.append(nd[1])
        return True

    def _bound(self, node):
        """Integer value of a pure bound tree, else None."""
        if not _pure_tree(node):
            return None
        try:
            v = self._simple_scalar_value(node)
        except Exception:
            return None
        if v is None or type(v) is bool \
                or type(v) is complex:
            return None
        if v != v or v in (_inf, -_inf) or v != int(v):
            return None
        return int(v)

    def _affine(node, var, env):
        """(a, b) for rhs == a*var + b over finite float64
        constants, else None."""
        kind = node[0]
        if kind == "num":
            v = node[1]
            if type(v) not in (float, int):
                return None
            v = float(v)
            return (0.0, v) if v == v and v not in (
                _inf, -_inf) else None
        if kind == "var":
            name = node[1]
            if name == var:
                return (1.0, 0.0)
            v = env.get(name)
            if type(v) is _nd and v.shape == (1, 1) \
                    and v.dtype is _f64:
                f = float(v[0, 0])
                if f == f and f not in (_inf, -_inf):
                    return (0.0, f)
            return None
        if kind == "un":
            got = _affine(node[2], var, env)
            if got is None:
                return None
            if node[1] == "-":
                return (-got[0], -got[1])
            if node[1] == "+":
                return got
            return None
        if kind in ("transpose", "ctranspose"):
            return _affine(node[1], var, env)
        if kind == "bin":
            op = node[1]
            if op not in ("+", "-", "*", ".*"):
                return None
            left = _affine(node[2], var, env)
            if left is None:
                return None
            right = _affine(node[3], var, env)
            if right is None:
                return None
            if op == "+":
                out = (left[0] + right[0], left[1] + right[1])
            elif op == "-":
                out = (left[0] - right[0], left[1] - right[1])
            elif left[0] == 0.0:
                out = (left[1] * right[0], left[1] * right[1])
            elif right[0] == 0.0:
                out = (right[1] * left[0], right[1] * left[1])
            else:
                return None
            if out[0] != out[0] or out[1] != out[1] \
                    or out[0] in (_inf, -_inf) \
                    or out[1] in (_inf, -_inf):
                return None
            return out
        return None

    def _cell_form(argnodes, var):
        """'linear' / 'row' / 'col' for c{i} / c{1,i} /
        c{i,1}, else None (step 1131's form)."""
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

    def _range(self, expr):
        """(first, step, count, last) for an integer range,
        else None."""
        if expr[0] != "range":
            return None
        first = _bound(self, expr[1])
        step = _bound(self, expr[2]) \
            if expr[2] is not None else 1
        last_bound = _bound(self, expr[3])
        if first is None or step is None \
                or last_bound is None or step == 0:
            return None
        if step > 0:
            count = (last_bound - first) // step + 1 \
                if last_bound >= first else 0
        else:
            count = (first - last_bound) // (-step) + 1 \
                if first >= last_bound else 0
        if count <= 0 or count > _MAX_CELLS:
            return None
        return first, step, count, first + (count - 1) * step

    def _seat(self, stmt, var, last, name, value, old):
        if self._frames:
            line = self._stmt_line(stmt)
            if line is not None:
                self._frames[-1]["line"] = line
        self.env[var] = _scalar_array(float(last))
        if old is None or type(old) in (_CellArray,
                                        _LazyCell1331):
            self.env[name] = value
        else:
            self._set_var(name, value)

    def _exec_build(self, st, stmt):
        var, expr = st[1], st[2]
        name, argnodes, rhs = stmt[1], stmt[2], stmt[3]
        if name == var:
            return False
        form = _cell_form(argnodes, var)
        if form is None:
            return False
        got = _range(self, expr)
        if got is None:
            return False
        first, step, count, last = got
        if first != 1 or step != 1 or count < _MIN_BUILD:
            return False
        env = self.env
        old = env.get(name)
        if old is None and name not in env:
            rows, cols = (count, 1) if form == "col" \
                else (1, count)
        elif type(old) in (_CellArray, _LazyCell1331) \
                and old._nd_flat is None:
            rows, cols = old.shape
            if form == "row" and (rows, cols) != (1, count):
                return False
            if form == "col" and (rows, cols) != (count, 1):
                return False
            if form == "linear" and not (
                    (rows, cols) == (1, count)
                    or (rows, cols) == (count, 1)):
                return False
        else:
            return False
        affine = _affine(rhs, var, env)
        if affine is None:
            return False
        a, b = affine
        idx = np.arange(1.0, count + 1.0)
        if a == 1.0 and b == 0.0:
            buf = idx
        elif a == 0.0:
            buf = np.full(count, b)
        else:
            with np.errstate(over="ignore", invalid="ignore"):
                buf = a * idx + b
        _seat(self, stmt, var, last, name,
              _LazyCell1331(buf, rows, cols), old)
        return True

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

    def _exec_read(self, st, stmt):
        var, expr = st[1], st[2]
        target, rhs = stmt[1], stmt[2]
        if target == var or rhs[0] != "bin" \
                or rhs[1] not in ("+", "-", "*"):
            return False
        left, right = rhs[2], rhs[3]
        if left[0] == "var" and left[1] == target \
                and right[0] == "cellindex":
            cell_node, s_first = right, True
        elif right[0] == "var" and right[1] == target \
                and left[0] == "cellindex":
            cell_node, s_first = left, False
        else:
            return False
        if cell_node[1][0] != "var":
            return False
        name = cell_node[1][1]
        if name == target or name == var:
            return False
        form = _cell_form(cell_node[2], var)
        if form is None:
            return False
        base = self.env.get(name)
        if type(base) is not _LazyCell1331 \
                or base._buf1331 is None:
            return False
        rows, cols = base.shape
        if form == "row" and rows != 1:
            return False
        if form == "col" and cols != 1:
            return False
        limit = cols if form == "row" else \
            rows if form == "col" else rows * cols
        got = _range(self, expr)
        if got is None:
            return False
        first, step, count, last = got
        if count < _MIN_READ or min(first, last) < 1 \
                or max(first, last) > limit:
            return False
        s0 = self.env.get(target)
        if type(s0) is not _nd or s0.size != 1 \
                or s0.dtype not in (_f64, _bool, _c128):
            return False
        buf = base._buf1331
        stop = last if step > 0 else (
            last - 2 if last > 1 else None)
        vals = buf[first - 1:stop:step].tolist()
        s = s0.item()
        op = rhs[1]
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
        if type(s) not in (float, int, bool, complex):
            return False
        _seat(self, stmt, var, last, target, _wrap(s), s0)
        return True

    def exec_for(self, st):
        if not ENABLED[0]:
            return prev_for(self, st)
        body = st[3]
        if len(body) != 1 or self._breakpoints \
                or self._debug_step \
                or self._debug_step_out is not None \
                or self._echo_on or self._profile_on:
            return prev_for(self, st)
        stmt = body[0]
        if self._echo_results and stmt[-1] is not True:
            return prev_for(self, st)
        if stmt[0] == "cassign":
            if _exec_build(self, st, stmt):
                return
        elif stmt[0] == "assign":
            if _exec_read(self, st, stmt):
                return
        return prev_for(self, st)

    def _index_value(self, node):
        """Positive integer index from a literal or scalar
        variable node, else None."""
        if node[0] == "num":
            v = node[1]
            if type(v) in (float, int) and v == int(v) \
                    and v >= 1:
                return int(v)
            return None
        if node[0] == "var":
            v = self.env.get(node[1])
            if type(v) is _nd and v.shape == (1, 1) \
                    and v.dtype is _f64:
                f = float(v[0, 0])
                if f == f and f not in (_inf, -_inf) \
                        and f == int(f) and f >= 1:
                    return int(f)
        return None

    def eval_node(self, node):
        if not ENABLED[0]:
            return prev_eval(self, node)
        kind = node[0]
        if kind == "matrix":
            rows = node[1]
            if len(rows) != 1 or len(rows[0]) != 1:
                return prev_eval(self, node)
            cell = rows[0][0]
            if cell[0] != "cellindex" \
                    or cell[1][0] != "var" \
                    or len(cell[2]) != 1 \
                    or cell[2][0] != ("colon",):
                return prev_eval(self, node)
            base = self.env.get(cell[1][1])
            if type(base) is not _LazyCell1331 \
                    or base._buf1331 is None:
                return prev_eval(self, node)
            return base._buf1331.reshape(1, -1).copy()
        if kind == "cellindex":
            if node[1][0] != "var":
                return prev_eval(self, node)
            base = self.env.get(node[1][1])
            if type(base) is not _LazyCell1331 \
                    or base._buf1331 is None:
                return prev_eval(self, node)
            argnodes = node[2]
            if len(argnodes) == 1:
                k = _index_value(self, argnodes[0])
                limit = base._rows1331 * base._cols1331
            elif len(argnodes) == 2:
                a, b = argnodes
                if a[0] == "num" and a[1] == 1 \
                        and base._rows1331 == 1:
                    k = _index_value(self, b)
                    limit = base._cols1331
                elif b[0] == "num" and b[1] == 1 \
                        and base._cols1331 == 1:
                    k = _index_value(self, a)
                    limit = base._rows1331
                else:
                    return prev_eval(self, node)
            else:
                return prev_eval(self, node)
            if k is None or k > limit:
                return prev_eval(self, node)
            out = np.empty((1, 1))
            out[0, 0] = base._buf1331[k - 1]
            return out
        return prev_eval(self, node)

    def eval_call(self, name, argnodes):
        # sum/length/numel([c{:}]) on a lazy cell: step
        # 1325's eval_call evaluates the literal through its
        # own captured eval, below this layer, so without
        # this arm the form materialises in core eval.
        # Shadowing gate verbatim from step 1325.
        if not ENABLED[0] or name not in ("sum", "length",
                                           "numel") \
                or len(argnodes) != 1 \
                or argnodes[0][0] != "matrix" \
                or self._nout_stack[-1] != 1 \
                or name in self.env \
                or name in self.functions \
                or name in self.classes \
                or self._imports or self._import_wildcards:
            return prev_eval_call(self, name, argnodes)
        rows = argnodes[0][1]
        if len(rows) != 1 or len(rows[0]) != 1:
            return prev_eval_call(self, name, argnodes)
        cell = rows[0][0]
        if cell[0] != "cellindex" or cell[1][0] != "var" \
                or len(cell[2]) != 1 \
                or cell[2][0] != ("colon",):
            return prev_eval_call(self, name, argnodes)
        base = self.env.get(cell[1][1])
        if type(base) is not _LazyCell1331 \
                or base._buf1331 is None:
            return prev_eval_call(self, name, argnodes)
        if self._frames:
            if self._find_nested(name) is not None \
                    or self._frames[-1].get(
                        "locals", {}).get(name) is not None:
                return prev_eval_call(self, name, argnodes)
            cur = self._current_class()
            if cur is not None and name in cur.methods \
                    and cur.methods[name].static:
                return prev_eval_call(self, name, argnodes)
        if self._find_plain_cached(name) is not None:
            return prev_eval_call(self, name, argnodes)
        arg = base._buf1331.reshape(1, -1).copy()
        return _mr.BUILTINS[name](self, [arg])

    exec_for._speed1331 = True
    eval_node._speed1331 = True
    eval_call._speed1331 = True
    PATCHED.update({"_exec_for": exec_for, "eval": eval_node,
                    "eval_call": eval_call})
    interp._exec_for = exec_for
    interp.eval = eval_node
    interp.eval_call = eval_call
    _mr._speed1331_originals = ORIGINALS
    _mr._speed1331_patched = PATCHED
    _mr._speed1331_enabled = ENABLED
    _mr._speed1331_lazy = _LazyCell1331
    return {}
