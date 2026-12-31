"""Step 1299 (speed lane): vectorised struct read --
the summary row y=[length(st) sum([st.x]) sum([st.y])]
and its single-term and [st.x] forms, taken at the
_exec seat above step 1292.

The assigned gap (notes/competitor/competitor1294-fa.md)
is build+readall n=2000 at 153.0-205.6 us, 5.53-10.30x
native Julia. Profiling this step (fresh lazy build
each round, median process_time; notes/speed/
speed1299-fa.md): the build is 44.9-100.3 us and the
readall tail alone is ~92 us, although the lazy
columnar representation (step 1232) already holds
each field as one float64 buffer and stays lazy
through the tail. The tail decomposes as dispatch,
not data: a 3-scalar matrix literal alone costs
30.0 us (plain assign 4.3), length(st) 15.0,
[st.x] 11.5, sum([st.x]) 38.3 -- of which the
longdouble reduction core's _accurate_sum performs
is 16.0 us (np.sum dtype=longdouble, n=2000; the
float64 reduction is 4.0 but differs from core's
result in the last ulp on 158/200 random trials, so
the longdouble sum is a semantic floor this layer
keeps bit for bit). Step 1292's seat cannot help:
it takes only a top-level y=sum(var), and the sums
here sit inside a matrix literal over [st.field].

This module seats one _exec replacement above step
1292's (load order by basename; compat _exec wrappers
still run first) taking exactly, at top level:

  y = [t1 t2 ... tk]     k >= 1, one row, every ti a
                         scalar term below; or
  y = t                  one scalar term that is a
                         length/numel/sum/mean call; or
  y = [a.f b.g ...]      every item a field read of
                         a lazy struct variable

Scalar terms: a numeric literal (unary +/- allowed),
a plain variable holding an exact (1,1) float64,
length(var)/numel(var) for var an exact non-empty
2-D ndarray, a non-empty plain StructArray or a lazy
struct array, and sum/mean over [var.field] for a
lazy struct variable whose field column is float64,
or over a plain row/column float64 variable. The
field-row form concatenates the lazy columns into a
fresh 1xN row (a copy, as core's [st.x] is fresh;
the lazy base is not materialised and not mutated).

Answers are core's verbatim for these input classes:
length is max(shape) and numel the product on the
non-empty shapes taken; sum/mean run _accurate_sum's
own call -- np.sum with dtype=longdouble, keepdims,
mean dividing by the count in long double before the
single rounding to float, under one errstate ignore
for the whole statement -- on the very column buffer
core would materialise as [st.field] (same values,
same contiguous layout, same axis), so the reduction
order and rounding are identical. The shadow order
is step 1292's, per builtin name used: env,
functions, classes, imports, then <name>.m in the
current folder and each _path entry, re-tested on
every call. Every term is validated before anything
mutates or computes; anything wider -- inside a
function frame, profile on, echo pending, a shadowed
name, a missing field, a plain (materialised) struct
field read, a non-float64 column, an empty or ND or
multi-row form, a mixed field/scalar row, extra
arguments -- delegates whole to the captured
predecessor, so the exact result, partial effects
and error stand.

Honesty constraint: this deletes dispatch layers
(matrix-literal assembly, length and sum call chains,
the [st.field] materialisation round trip), it does
not defer or approximate any read; every element of
every summed column is read by the same longdouble
reduction core runs. The remaining tail floor is
that reduction itself (~16 us per 2000-element field
on this machine); closing it needs a core decision
on sum's accuracy contract, not a seat. The durable
fix belongs in core dispatch and a columnar
StructArray; this module then becomes a no-op and
can be deleted. mr.py is untouched this step.

Maintenance constraint, same class as steps
1136-1292: if core _exec's assign branch, the matrix
literal, or the length/numel/sum/mean builtins grow
a new effect on these forms, this layer must be
re-audited, because it replicates that result.
TARAZ_NO_SPEED1299=1 disables the patch entirely.
The captured predecessor and seated wrapper are
exposed as mr._speed1299_originals /
mr._speed1299_patched, and mr._speed1299_enabled is
a one-element flag list: clearing it makes the
wrapper delegate whole, which is how
fuzz/bench1299.py interleaves pre/post arms in one
process (the pre arm is the full current stack, plus
one flag check). Guard: tests/speed/test_speed1299.py.
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

_CALLS = frozenset(("length", "numel", "sum", "mean"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1299") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1299", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _ld = np.longdouble
    _sum = np.sum
    _errstate = np.errstate
    _empty = np.empty
    _concat = np.concatenate
    _StructArray = _mr.StructArray
    lazy_cls = getattr(_mr, "_LazyStructArray1232", None)

    def _lazy_col(env, var, field):
        """The float64 column of lazy var.field, or None."""
        if lazy_cls is None:
            return None
        base = env.get(var)
        if type(base) is not lazy_cls:
            return None
        fields = base.fields
        if field not in fields:
            return None
        col = base._cols1232[fields.index(field)]
        if type(col) is not _nd or col.ndim != 1 \
                or col.dtype is not _f64 or col.size == 0:
            return None
        return col

    def _term(self, node, env, used):
        """Validate one scalar term. Returns a thunk-free
        plan tuple, or None to delegate:
        ("lit", float) | ("len", value) |
        ("sum"/"mean", 2-D float64 view, axis, count).
        Builtin names used are added to `used`."""
        kind = node[0]
        if kind == "num":
            v = node[1]
            if type(v) in (int, float):
                return ("lit", float(v))
            return None
        if kind == "un" and node[1] in ("-", "+"):
            inner = node[2]
            if inner[0] == "num" \
                    and type(inner[1]) in (int, float):
                v = float(inner[1])
                return ("lit", -v if node[1] == "-" else v)
            return None
        if kind == "var":
            held = env.get(node[1])
            if type(held) is _nd and held.shape == (1, 1) \
                    and held.dtype is _f64:
                return ("lit", float(held.item()))
            return None
        if kind != "call" or node[1] not in _CALLS \
                or len(node[2]) != 1:
            return None
        name, arg = node[1], node[2][0]
        if name == "length" or name == "numel":
            if arg[0] != "var" or arg[1] == "end":
                return None
            held = env.get(arg[1])
            if type(held) is _nd:
                if held.ndim != 2 or held.size == 0:
                    return None
                rows, cols = held.shape
            elif lazy_cls is not None \
                    and type(held) is lazy_cls:
                rows, cols = held.shape
                if cols == 0:
                    return None
            elif type(held) is _StructArray:
                # A plain StructArray may be a semantic object
                # (dlarray, gf, distributed, ...) whose
                # length/numel the builtin chain answers from
                # its payload, not from the 1x1 struct shape:
                # delegate instead of computing rows*cols here
                # (numel(dlarray(2x2)) read 1 through this arm).
                return None
            else:
                return None
            used.add(name)
            return ("lit", float(max(rows, cols)
                                  if name == "length"
                                  else rows * cols))
        # sum / mean
        if arg[0] == "matrix":
            rows = arg[1]
            if len(rows) != 1 or len(rows[0]) != 1:
                return None
            item = rows[0][0]
            if item[0] != "field" \
                    or (len(item) > 3
                        and item[3] is not False) \
                    or type(item[2]) is not str \
                    or item[1][0] != "var":
                return None
            col = _lazy_col(env, item[1][1], item[2])
            if col is None:
                return None
            used.add(name)
            return (name, col.reshape(1, -1), 1, col.size)
        if arg[0] == "var" and arg[1] != "end":
            held = env.get(arg[1])
            if type(held) is not _nd or held.ndim != 2 \
                    or held.dtype is not _f64 \
                    or held.size == 0:
                return None
            rows, cols = held.shape
            if rows != 1 and cols != 1:
                return None
            used.add(name)
            axis = 1 if rows == 1 and cols > 1 else 0
            return (name, held, axis, held.size)
        return None

    def exec_readall(self, st):
        if not ENABLED[0] or st[0] != "assign" \
                or type(st[1]) is not str:
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or not rhs \
                or rhs[0] not in ("matrix", "call"):
            return prev_exec(self, st)
        if self._frames or self._profile_on \
                or (self._echo_results
                    and st[-1] is not True):
            return prev_exec(self, st)
        env = self.env
        used = set()
        if rhs[0] == "call":
            # Single term: only the call forms.
            if rhs[1] not in _CALLS:
                return prev_exec(self, st)
            plan = _term(self, rhs, env, used)
            if plan is None:
                return prev_exec(self, st)
            plans = [plan]
            single = True
        else:
            rows = rhs[1]
            if len(rows) != 1 or not rows[0]:
                return prev_exec(self, st)
            items = rows[0]
            if items[0][0] == "field":
                # [a.f b.g ...] over lazy columns.
                cols = []
                for item in items:
                    if item[0] != "field" \
                            or (len(item) > 3
                                and item[3] is not False) \
                            or type(item[2]) is not str \
                            or item[1][0] != "var":
                        return prev_exec(self, st)
                    col = _lazy_col(env, item[1][1],
                                    item[2])
                    if col is None:
                        return prev_exec(self, st)
                    cols.append(col)
                if len(cols) == 1:
                    out = cols[0].copy().reshape(1, -1)
                else:
                    out = _concat(cols).reshape(1, -1)
                target = st[1]
                old = env.get(target)
                if old is None or type(old) is _nd:
                    env[target] = out
                else:
                    self._set_var(target, out)
                return None
            plans = []
            for item in items:
                plan = _term(self, item, env, used)
                if plan is None:
                    return prev_exec(self, st)
                plans.append(plan)
            single = False
        for name in used:
            if name in env \
                    or name in self.functions \
                    or name in self.classes \
                    or self._imports \
                    or self._import_wildcards \
                    or _access(name + ".m", _F_OK) \
                    or (self._path and any(
                        _access(_join(entry, name + ".m"),
                                _F_OK)
                        for entry in self._path)):
                return prev_exec(self, st)
        out = _empty((1, len(plans)))
        if any(plan[0] != "lit" for plan in plans):
            with _errstate(all="ignore"):
                for j, plan in enumerate(plans):
                    if plan[0] == "lit":
                        out[0, j] = plan[1]
                    else:
                        total = _sum(plan[1], axis=plan[2],
                                     keepdims=True,
                                     dtype=_ld)
                        if plan[0] == "mean":
                            total = total / plan[3]
                        out[0, j] = float(total.item())
        else:
            for j, plan in enumerate(plans):
                out[0, j] = plan[1]
        target = st[1]
        old = env.get(target)
        if old is None or type(old) is _nd:
            env[target] = out
        else:
            self._set_var(target, out)
        return None

    exec_readall._speed1299 = True
    PATCHED.update({"_exec": exec_readall})
    interp._exec = exec_readall
    _mr._speed1299_originals = ORIGINALS
    _mr._speed1299_patched = PATCHED
    _mr._speed1299_enabled = ENABLED
    return {}
