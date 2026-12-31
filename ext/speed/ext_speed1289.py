"""Step 1289 (speed lane): scalar accumulation loop over
an indexed struct field -- for i=a:b, s=s+st(i).x; end --
taken whole at the _exec seat.

The assigned gap (notes/competitor/competitor1288-fa.md)
is the largest measured one: build+scalar-read n=2000
costs 8.53-8.64 ms, an increment of ~4.3 us per
st(i).x read, 250x native Julia on the impure form.
Profiling this step (cProfile, 10 runs of the struct()
form): the loop body never passes through _exec -- core
_exec_for runs the one-statement body itself and calls
_simple_scalar_value three times per iteration (the bin
node, the accumulator var, the field node), through the
step-1272/1058 seats into core, with _position and
_subscript re-derived every iteration. An _exec seat on
the assign statement therefore cannot see the hot form
at all; the 'for' statement itself does pass through
_exec (step 1285's seat is the current top), and whole-
loop takeover there is the established exec_for pattern
(steps 1074-1239). This module seats one _exec
replacement above step 1285's (load order by basename)
taking exactly:

  for i = A[:S]:B, s = s + st(i).x; end

one body statement, semicolon echo, s/i/st pairwise
distinct, bounds numeric literals (unary +/- allowed)
or plain variables holding a (1,1) float64 / Python
number, integer-valued with a nonzero integer step,
count and sequence from core _colon_params/_colon_value
(the helpers steps 1074-1225 already borrow), every
visited index in bounds, s an exact (1,1) float64
ndarray, st an exact StructArray or step-1232 lazy
array with field x present, not 1x1, not ND, fields not
covering the fit-object set (the one struct-call hook
predicate without a shape check, as in step 1272), and
for the plain grid every visited element's x an exact
(1,1) float64, pre-scanned before anything mutates.
The lazy column must be float64. Accumulation is the
same sequential IEEE double addition core performs
through _simple_scalar_value floats, in the same order;
final s and i are fresh (1,1) float64 arrays exactly as
core's last iteration stores them (a pre-loop alias of
either keeps its value; the base is not mutated and a
lazy base stays lazy).

No name resolution happens in the taken form: s, i, st
and any bound variable are read from env, the field is
a literal, and st holding a struct variable indexes
exactly as core eval_call does -- a same-named .m file,
builtin, user function or import is never consulted for
a struct variable (step 1272's resolution argument), so
there is no .m shadow to re-test here; the guard pins
that with an st.m present. Anything wider delegates
whole to the captured predecessor before any mutation,
so the exact result, partial effects and error stand:
inside a function frame, profile/echo/debug/
breakpoints armed, echo pending on the body, wider or
multi-statement bodies, s=s+st(i).x with a computed or
two-index subscript, non-integer or empty or zero-step
ranges, out-of-bounds indices, missing/dynamic field,
1x1/ND/fit-field base, non-float64 field values (holes,
logical, complex, char), non-(1,1)-float64 accumulator,
and name collisions between s, i and st.

Honesty constraint: this deletes dispatch layers, it
does not defer or approximate the loop; every visited
value is read and added in order. The durable fix
belongs in core (a columnar StructArray or a compiled
scalar loop in _exec_for); this module then becomes a
no-op and can be deleted. mr.py is untouched this step.

Maintenance constraint, same class as steps 1136-1285:
if core _exec_for's one-statement fast path or the
struct read grows a new effect on this form, this layer
must be re-audited, because it replicates that result.
TARAZ_NO_SPEED1289=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1289_originals / mr._speed1289_patched, and
mr._speed1289_enabled is a one-element flag list:
clearing it makes the wrapper delegate whole, which is
how fuzz/bench1289.py interleaves pre/post arms in one
process (the pre arm is the full current stack, plus
one flag check). Guard: tests/speed/test_speed1289.py.
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

_FIT_FIELDS = frozenset((
    "type", "category", "formula", "coeffnames",
    "independent", "dependent", "problem"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1289") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1289", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    _StructArray = _mr.StructArray
    lazy_cls = getattr(_mr, "_LazyStructArray1232", None)
    _colon_params = _mr._colon_params
    _colon_value = _mr._colon_value
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _array = np.array

    def _bound(self, node):
        """Float bound from a literal or plain variable,
        or None to delegate."""
        kind = node[0]
        if kind == "num":
            v = node[1]
            return float(v) if type(v) in (int, float) \
                else None
        if kind == "un" and node[1] in ("-", "+"):
            v = _bound(self, node[2])
            if v is None:
                return None
            return -v if node[1] == "-" else v
        if kind == "var" and node[1] != "end":
            held = self.env.get(node[1])
            if type(held) in (int, float):
                return float(held)
            if type(held) is _nd and held.shape == (1, 1) \
                    and held.dtype is _f64:
                return float(held.item())
        return None

    def exec_accum(self, st):
        if not ENABLED[0] or st[0] != "for":
            return prev_exec(self, st)
        body = st[3]
        if len(body) != 1:
            return prev_exec(self, st)
        stmt = body[0]
        if stmt[0] != "assign" or stmt[-1] is not True:
            return prev_exec(self, st)
        target, rhs = stmt[1], stmt[2]
        if type(rhs) is not tuple or len(rhs) != 4 \
                or rhs[0] != "bin" or rhs[1] != "+" \
                or rhs[2][0] != "var" or rhs[2][1] != target:
            return prev_exec(self, st)
        field_node = rhs[3]
        if field_node[0] != "field" \
                or (len(field_node) > 3
                    and field_node[3] is not False):
            return prev_exec(self, st)
        call = field_node[1]
        field = field_node[2]
        loopvar = st[1]
        if type(call) is not tuple or call[0] != "call" \
                or type(field) is not str \
                or len(call[2]) != 1 \
                or call[2][0][0] != "var" \
                or call[2][0][1] != loopvar:
            return prev_exec(self, st)
        base_name = call[1]
        if target == loopvar or target == base_name \
                or loopvar == base_name \
                or self._frames or self._profile_on \
                or getattr(self, "_echo_on", False) \
                or getattr(self, "_breakpoints", None) \
                or getattr(self, "_debug_step", False) \
                or getattr(self, "_debug_step_out",
                           None) is not None:
            return prev_exec(self, st)
        expr = st[2]
        if type(expr) is not tuple or expr[0] != "range" \
                or len(expr) != 4:
            return prev_exec(self, st)
        env = self.env
        acc = env.get(target)
        if type(acc) is not _nd or acc.shape != (1, 1) \
                or acc.dtype is not _f64:
            return prev_exec(self, st)
        base = env.get(base_name)
        is_lazy = lazy_cls is not None \
            and type(base) is lazy_cls
        if not is_lazy and type(base) is not _StructArray:
            return prev_exec(self, st)
        fields = base.fields
        if field not in fields \
                or base.shape == (1, 1) \
                or getattr(base, "_nd_shape", None) \
                is not None \
                or (len(fields) >= len(_FIT_FIELDS)
                    and _FIT_FIELDS <= set(fields)):
            return prev_exec(self, st)
        a = _bound(self, expr[1])
        step = _bound(self, expr[2]) \
            if expr[2] is not None else 1.0
        b = _bound(self, expr[3])
        if a is None or step is None or b is None \
                or step == 0.0 \
                or a != int(a) or step != int(step) \
                or b != int(b) \
                or abs(a) > 2 ** 53 or abs(b) > 2 ** 53:
            return prev_exec(self, st)
        count, colon_c = _colon_params(a, step, b)
        if count < 1:
            return prev_exec(self, st)
        ai, stepi = int(a), int(step)
        last = ai + (count - 1) * stepi
        rows, cols = base.shape
        nelem = rows * cols
        if not (1 <= ai <= nelem and 1 <= last <= nelem) \
                or float(ai) != _colon_value(
                    a, step, colon_c, count, 0) \
                or float(last) != _colon_value(
                    a, step, colon_c, count, count - 1):
            return prev_exec(self, st)
        total = float(acc.item())
        if is_lazy:
            col = base._cols1232[fields.index(field)]
            if col.dtype is not _f64:
                return prev_exec(self, st)
            values = col.tolist()
            if stepi == 1:
                for val in values[ai - 1:ai - 1 + count]:
                    total += val
            else:
                for k in range(count):
                    total += values[ai - 1 + k * stepi]
        else:
            data = base.data
            values = []
            append = values.append
            for k in range(count):
                idx = ai - 1 + k * stepi
                element = data[idx % rows][idx // rows]
                if type(element) is not dict:
                    return prev_exec(self, st)
                held = element.get(field)
                if type(held) is not _nd \
                        or held.shape != (1, 1) \
                        or held.dtype is not _f64:
                    return prev_exec(self, st)
                append(float(held.item()))
            for val in values:
                total += val
        env[target] = _array([[total]])
        env[loopvar] = _array([[float(last)]])
        return None

    exec_accum._speed1289 = True
    PATCHED.update({"_exec": exec_accum})
    interp._exec = exec_accum
    _mr._speed1289_originals = ORIGINALS
    _mr._speed1289_patched = PATCHED
    _mr._speed1289_enabled = ENABLED
    return {}
