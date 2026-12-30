"""Step 1141 (speed lane): struct-array field assignment,
second cut.

The step-1138 competitor re-measure (2026-12-30d) left struct
construction the largest measured gap: clear st; for i=1:2000;
st(i).x=i; st(i).y=2*i; end; at 0.054200 s CPU (0.44x the
same-syntax Octave 8.4.0, 90.4x a Python list-of-dicts and
1974x a Julia Vector{NamedTuple}, the last two native
equivalents, not same-meaning). Step 1125's layer already
answers this form in one exec_lassign wrap; profiled again
this step (cProfile, 10 runs of the bench load, this machine)
its remaining cost per statement is the pure-tree walk and
the layered _simple_scalar_value calls for the right side
and the subscript, the _grid row-list copy on every
assignment (quadratic in the row length: 22.4 us/element at
n=250 rising to 30.6 at n=4000), the filler dicts and their
empty arrays, and the inert-element scan. The statement
layers above exec_lassign are not this module's to cut.

This module wraps exec_lassign above ext_speed1125 (load
order: non-compat modules by basename, so it seats after
ext_speed1136 and before every ext_compat guard; the
captured predecessor is ext_speed1125's wrapper, and the
compat table checks above still run first). It takes only a
narrow, fully checked subset of the step-1125 form and
delegates everything else whole to that predecessor BEFORE
the right side is evaluated, so the predecessor's and the
core's evaluation order, result and errors stand verbatim:

    name(index).field = expr;   name(i, j).field = expr;

Taken only when all of these hold:

- field is a valid name already present in the base's
  fields (a new field, an absent base and an empty-array
  base delegate; each happens once per field at most in a
  build loop);
- the base re-read from the environment is an exact
  StructArray;
- each subscript is a bare variable, a numeric literal, or
  one unary/binary + - * / over those, evaluating to a
  positive integer (no 'end', no logical subscript);
- the right side is the same pure scalar shape (a bare
  float64/logical scalar variable keeps its class, as in
  step 1125; division by zero delegates, so MATLAB's
  Inf/NaN sign rules stay with the general evaluator);
- the handle-struct hook verdict for this element is plain,
  under exactly step 1125's inert restriction and audit
  (exact numeric/logical/complex ndarray values, dict keys
  exactly the fields, no registry-id field), cached per
  (hook, fields tuple, field) and populated by actually
  calling the hook on a copied element; a handled result is
  finished with step 1125's own field-merge and dict
  rebuild, so the hook is never called twice;
- the base is uniquely owned (below).

Unique ownership is the one new mechanism. Step 1125 copies
the touched row list on every assignment to keep value
semantics; that copy is O(row length) and is the quadratic
term above. When the base object, its data list, each row
list this assignment must extend, and the touched element
dict are each referenced only from the environment/store
that holds the variable, from this frame, and from the
getrefcount argument itself, no other workspace, variable,
cell, struct element or closure can observe the object, so
writing the field, appending filler elements and appending
rows in place is indistinguishable from rebinding a copied
grid -- the same copy-on-write argument MATLAB and Octave
use, with CPython's refcount as the witness. Any extra
reference anywhere (an alias b = st, a caller holding the
argument, a global store plus a second workspace, a shared
element dict from slicing) raises a count and the write
falls back: a shared element dict is copied and seated in
the row, a shared row list is copied and seated in data,
and a shared base or data list delegates whole to
ext_speed1125 before the right side runs. No module in
mr.py or ext/ holds a weakref to a struct array (checked
this step), so a unique refcount really is unobservable.
The environment is not rebound on the in-place path: the
object the environment already holds is the result, which
is also what scope write-through (global/persistent/shared)
requires, since the store holds that same object.

One accounting subtlety, measured this step: the two
ext_compat exec_lassign guards seated above this layer
(ext_compat1098 and ext_compat1129, the only compat
wrappers of this method) each bind the base in a local
before delegating, so in the production chain a uniquely
owned base reads refcount 5, not 3, and a naive ==3 check
delegates every statement (production ran slower than
without this module until this was accounted). Neither
guard reads its base local after delegating. The expected
count is therefore computed once, on the first taken-form
call, by walking the contiguous exec_lassign caller frames
and counting locals identical to the base, on top of the
base 3; an alias lives in an environment dict, not a frame
local, so it still raises the count past the expectation
and delegates. (Per-call frame inspection was measured and
rejected: materialising the caller's frame object costs
microseconds per statement, more when the caller is the
core _exec.) Interpreter-patching modules preload in lazy
mode and _exec is the only caller of exec_lassign in mr.py
and ext/, so the chain above is complete and the first
computation sees the production chain; a wrapper seated
later only raises the count and delegates (safe, slower).
The bench and guard, which re-seat this method directly,
reset the cached expectation on every seat toggle through
mr._speed1141_reset_expected. The computing call itself
delegates once: the frame locals dicts materialised by the
walk still hold the base during that call's refcount check
(measured 7 against the expected 5), and are freed when
those guard frames return. The maintenance constraint
is the audit above: a future exec_lassign wrapper that
holds the base in a conditional extra local, or reads it
after delegating, breaks this accounting and must be
re-audited here, exactly as a future handle hook must be
re-audited in ext_speed1125.

Growth mirrors step 1125's grid exactly: filler elements
hold a fresh [] per field, row growth on a fresh/row array,
column growth on a column array, column-major linear index
otherwise, and _ncols cleared once data exists. A touched
growth filler is the dict just created, so its field is set
in place; a touched existing dict keeps its key order
because the field already exists.

TARAZ_NO_SPEED1141=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed as
mr._speed1141_originals / mr._speed1141_patched so
fuzz/bench1141.py can interleave pre/post arms in one
process; the pre arm is exactly the behaviour before this
step (ext_speed1125 seated, compat guards above untouched).
"""

import os
import sys

ORIGINALS = {}
PATCHED = {}

_PLAIN_CACHE = set()
_VALID_FIELDS = set()
_EXPECTED_RC = [None]
_ID_FIELDS = frozenset(
    ("ID", "Id", "InstrId", "DaqId", "ImaqId", "RosId"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1141") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.exec_lassign, "_speed1141", False):
        return {}
    prev = interp.exec_lassign
    ORIGINALS.update({"exec_lassign": prev})

    _StructArray = _mr.StructArray
    _empty = _mr._empty_array
    _scalar_value_array = _mr._scalar_value_array
    _validate = _mr._validate_field_name
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)
    _getrefcount = sys.getrefcount

    def _operand(node, env, allow_bool):
        # Float value of a bare variable or numeric literal,
        # or None to delegate. A logical variable counts only
        # where the general evaluator would produce a double
        # from it (inside arithmetic), never as a subscript.
        kind = node[0]
        if kind == "var":
            name = node[1]
            if name == "end":
                return None
            v = env.get(name)
            if type(v) is not _nd or v.size != 1:
                return None
            if v.dtype == _f64:
                return v.item()
            if allow_bool and v.dtype == _bool:
                return 1.0 if v.item() else 0.0
            return None
        if kind == "num":
            c = node[1]
            if type(c) is float:
                return c
            if type(c) is int:
                return float(c)
        return None

    def _bool_var(node, env):
        if node[0] != "var":
            return False
        v = env.get(node[1])
        return type(v) is _nd and v.size == 1 and v.dtype == _bool

    def _pure_value(node, env, allow_bool):
        # Float value of the taken pure shapes, or None. A
        # logical operand goes through integer arithmetic in
        # the general evaluator, so a zero result from one is
        # +0.0, never -0.0 (-false is 0, -0.0 stays -0.0).
        kind = node[0]
        if kind == "bin":
            op = node[1]
            if op not in "+-*/":
                return None
            a = _operand(node[2], env, allow_bool)
            if a is None:
                return None
            b = _operand(node[3], env, allow_bool)
            if b is None:
                return None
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
            if r == 0.0 and (_bool_var(node[2], env)
                             or _bool_var(node[3], env)):
                return 0.0
            return r
        if kind == "un":
            op = node[1]
            if op == "-" or op == "+":
                a = _operand(node[2], env, allow_bool)
                if a is None:
                    return None
                r = -a if op == "-" else a
                if r == 0.0 and _bool_var(node[2], env):
                    return 0.0
                return r
            return None
        return _operand(node, env, allow_bool)

    def _rhs(expr, env):
        # The value to store, as a Python float/bool for
        # _scalar_value_array, or None to delegate. A bare
        # logical variable stays logical, as in step 1125.
        if expr[0] == "var":
            name = expr[1]
            if name == "end":
                return None
            v = env.get(name)
            if type(v) is _nd and v.size == 1:
                if v.dtype == _f64:
                    return v.item()
                if v.dtype == _bool:
                    return bool(v.item())
            return None
        return _pure_value(expr, env, True)

    def _index(node, env):
        v = _pure_value(node, env, False)
        if v is None or v != v or v < 1 or v > 100000000 \
                or v != int(v):
            return None
        return int(v)

    def _inert(elem, fields):
        # Step 1125's restriction, verbatim in effect.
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
        base = env.get(name)
        if type(base) is not _StructArray:
            return prev(self, name, steps, expr)
        fields = base.fields
        if fname not in fields:
            return prev(self, name, steps, expr)
        if fname not in _VALID_FIELDS:
            try:
                _validate(fname, "فیلد")
            except Exception:
                return prev(self, name, steps, expr)
            if len(_VALID_FIELDS) > 4096:
                _VALID_FIELDS.clear()
            _VALID_FIELDS.add(fname)
        idx = []
        for node in argnodes:
            k = _index(node, env)
            if k is None:
                return prev(self, name, steps, expr)
            idx.append(k)
        raw = _rhs(expr, env)
        if raw is None:
            return prev(self, name, steps, expr)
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
        # Unique ownership of base and data, checked before
        # the hook is consulted so a delegation never calls
        # the hook twice. The base expectation is 3 (holding
        # environment or store, this frame's local, the
        # getrefcount argument) plus the base locals of the
        # exec_lassign guards seated above, computed once;
        # see the docstring.
        expected = _EXPECTED_RC[0]
        if expected is None:
            expected = 3
            f = sys._getframe(1)
            while f is not None \
                    and f.f_code.co_name == "exec_lassign":
                for v in f.f_locals.values():
                    if v is base:
                        expected += 1
                f = f.f_back
            del f
            _EXPECTED_RC[0] = expected
        if _getrefcount(base) != expected \
                or _getrefcount(data) != 3:
            return prev(self, name, steps, expr)
        val = _scalar_value_array(raw)
        hook = getattr(_mr, "_HANDLE_STRUCT_ASSIGN_HOOK", None)
        if hook is not None:
            key = (hook, tuple(fields), fname)
            if key not in _PLAIN_CACHE:
                if not _inert(elem, fields):
                    return prev(self, name, steps, expr)
                copied = dict(elem) if elem is not None \
                    else _filler(fields)
                handled = hook(
                    _StructArray._from_grid(fields, [[copied]]),
                    fname, val)
                if handled is not None:
                    # Step 1125's finish for a handled element.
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
                return prev(self, name, steps, expr)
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
                    row.append(_filler(fields))
        while len(data) < need_rows:
            data.append([_filler(fields)
                         for _ in range(need_cols)])
        if getattr(base, "_ncols", None) is not None:
            base._ncols = None
        row = data[i]
        elem = row[j]
        if _getrefcount(elem) != 3:
            elem = dict(elem)
            row[j] = elem
        elem[fname] = val

    exec_lassign._speed1141 = True
    PATCHED.update({"exec_lassign": exec_lassign})
    interp.exec_lassign = exec_lassign
    _mr._speed1141_originals = ORIGINALS
    _mr._speed1141_patched = PATCHED
    _mr._speed1141_reset_expected = \
        lambda: _EXPECTED_RC.__setitem__(0, None)
    return {}
