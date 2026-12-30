"""Step 1154 (speed lane): exact-integer reduction loops,
vectorised under a proof.

The step-1150 competitor re-measure (notes/COMPETITOR-
REMEASURE-2026-12-30e-fa.md) left the indexed loop
s=0; for i=1:1000000; s=s+a(i); end; as the largest absolute
interpreter time: 0.051738 s CPU, 48.0x Julia 1.13.6, after
step 1148 took the third cut of struct build. That loop runs
on the core JIT tier (generated Python, one bytecode loop
iteration per element, ~52 ns/element); no Python-level loop
closes a 48x gap to a SIMD reduction. The only cut available
without touching mr.py is to recognise the reduction shape
and run it as a NumPy sum -- but a pairwise sum rounds
differently from the sequential s=s+a(i) in general, so the
vector form is taken only where the two are provably the
same bits:

  * every summed value is an integer-valued float64 (or a
    logical 0/1), checked elementwise against np.floor;
  * the accumulator starts integer-valued;
  * |s0| + n * max|value| <= 2^53, so every sequential
    partial sum is an integer of magnitude at most 2^53 and
    therefore exact in float64, and the pairwise NumPy sum
    (whose every partial sum is likewise an integer bounded
    by the same total) is exact too. Both orders give the
    one exact integer; the result is bit-identical, signed
    zero included (the one case the pairwise total cannot
    carry -- s0 = -0.0 with a zero total, where the
    sequential sign depends on every element's sign -- is
    restored explicitly at commit).

Taken forms (single-statement body, semicolon or echo off,
no debug/breakpoint/echo armed, not inside parfor):

    for i = a:step:b; s = s + x(i); end   (also x(i) + s,
                                           s - x(i))
    for i = a:step:b; s = s + i; end      (also i + s, s - i;
                                           closed-form series)

with pure bounds (numeric literal, unary sign over one, or a
variable already holding a 1x1 float64 -- read once, never
evaluated, so a delegation cannot double a side effect),
integer start and step, at least 256 iterations, distinct
names for accumulator, array and loop variable, an exact
ndarray float64/logical base whose linear (column-major)
indices all lie inside it, and the proof above. The i form
needs no array: the series sum is exact Python integer
arithmetic under the same 2^53 bound. Everything else --
non-integer data, NaN/Inf, an accumulator that is not a
1x1 float64, out-of-range indices, an undefined name, a
bound with a call in it -- delegates whole to the captured
_exec_for predecessor (the ext_speed1131 wrapper over the
core, JIT included) before anything is written, so the
exact value or the exact error is the pre-step behaviour.

Commit writes fresh 1x1 arrays for s and for the loop
variable (its last colon value, from the core's own
_colon_value); the old accumulator array is never mutated,
so an alias of s keeps its value, and the base array is
only read. Maintenance constraint, same class as steps
1141/1148: a future _exec_for wrapper that would act on
these forms must be re-audited here, because this layer
seats above ext_speed1131/ext_speed1074 by basename order.

TARAZ_NO_SPEED1154=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed as
mr._speed1154_originals / mr._speed1154_patched so
fuzz/bench1154.py can interleave pre/post arms in one
process; the pre arm is exactly the behaviour before this
step (core JIT loop included).
"""

import os

ORIGINALS = {}
PATCHED = {}

_LIMIT = float(1 << 53)
_MIN_N = 256


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1154") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec_for, "_speed1154", False):
        return {}
    prev = interp._exec_for
    ORIGINALS.update({"_exec_for": prev})

    _colon_params = _mr._colon_params
    _colon_value = _mr._colon_value
    _scalar_array = _mr._scalar_array
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _bool = np.dtype(bool)

    def _pure_bound(node, env):
        # Float value of a side-effect-free bound, or None.
        # A variable is only read when it already holds a 1x1
        # float64; anything else (undefined, a function name,
        # a call) delegates so the core evaluates it once.
        kind = node[0]
        if kind == "num":
            v = node[1]
            return float(v) if type(v) in (int, float) else None
        if kind == "un" and node[1] in "+-":
            v = _pure_bound(node[2], env)
            if v is None:
                return None
            return -v if node[1] == "-" else v
        if kind == "var":
            v = env.get(node[1])
            if type(v) is _nd and v.shape == (1, 1) \
                    and v.dtype == _f64:
                return float(v[0, 0])
        return None

    def exec_for(self, st):
        # Structural match first; every miss delegates whole.
        body = st[3]
        if len(body) != 1 or body[0][0] != "assign" \
                or st[2][0] != "range":
            return prev(self, st)
        if self._breakpoints or self._debug_step \
                or self._debug_step_out is not None \
                or self._echo_on or self._parfor_depth \
                or (self._echo_results and body[0][-1] is not True):
            return prev(self, st)
        var = st[1]
        target, rhs = body[0][1], body[0][2]
        if target == var or rhs[0] != "bin" or rhs[1] not in "+-":
            return prev(self, st)
        left, right = rhs[2], rhs[3]
        # Normalise to (sign, summand node): s = s +/- summand.
        if left == ("var", target):
            sign, summand = (1 if rhs[1] == "+" else -1), right
        elif rhs[1] == "+" and right == ("var", target):
            sign, summand = 1, left
        else:
            return prev(self, st)
        env = self.env
        s_arr = env.get(target)
        if type(s_arr) is not _nd or s_arr.shape != (1, 1) \
                or s_arr.dtype != _f64:
            return prev(self, st)
        s0 = float(s_arr[0, 0])
        if not abs(s0) < _LIMIT or s0 != float(int(s0)):
            # NaN and Inf fail the first test; a non-integer
            # accumulator fails the second.
            return prev(self, st)
        rng = st[2]
        start = _pure_bound(rng[1], env)
        step = _pure_bound(rng[2], env) if rng[2] is not None \
            else 1.0
        end = _pure_bound(rng[3], env)
        if start is None or step is None or end is None \
                or not abs(start) <= 2 ** 31 \
                or not abs(step) <= 2 ** 31 or step == 0.0 \
                or start != float(int(start)) \
                or step != float(int(step)) \
                or end != end or abs(end) == float("inf"):
            return prev(self, st)
        n, colon_c = _colon_params(start, step, end)
        if n < _MIN_N:
            return prev(self, st)
        first = int(start)
        istep = int(step)
        last = first + (n - 1) * istep

        if summand == ("var", var):
            # s = s +/- i: exact integer series under the bound.
            if abs(s0) + n * max(abs(first), abs(last)) > _LIMIT:
                return prev(self, st)
            total = n * (first + last) // 2
            result = float(int(s0) + sign * total)
        elif summand[0] == "call" and len(summand[2]) == 1 \
                and summand[2][0] == ("var", var) \
                and summand[1] not in (target, var):
            base = env.get(summand[1])
            if type(base) is not _nd or base.ndim != 2 \
                    or base.dtype not in (_f64, _bool):
                return prev(self, st)
            numel = base.size
            lo_i, hi_i = (first, last) if istep > 0 \
                else (last, first)
            if lo_i < 1 or hi_i > numel or numel > 4 * n + 1024:
                return prev(self, st)
            flat = np.ravel(base, order="F")
            stop = last - 1 + istep
            if istep < 0 and stop < 0:
                stop = None
            seg = flat[first - 1:stop:istep]
            if seg.size != n:
                return prev(self, st)
            if base.dtype == _bool:
                if abs(s0) + n > _LIMIT:
                    return prev(self, st)
                total = float(np.sum(seg, dtype=np.int64))
            else:
                seg_lo = float(np.min(seg))
                seg_hi = float(np.max(seg))
                # NaN fails both comparisons and delegates;
                # Inf fails the bound. The bound is checked
                # before integrality so an Inf segment never
                # reaches the floor comparison as a pass.
                if not (seg_lo == seg_lo and seg_hi == seg_hi) \
                        or abs(s0) + n * max(-seg_lo, seg_hi) \
                        > _LIMIT:
                    return prev(self, st)
                if not np.array_equal(seg, np.floor(seg)):
                    return prev(self, st)
                total = float(np.sum(seg))
            result = s0 + sign * total
            if result == 0.0 and total == 0.0 \
                    and np.signbit(s0):
                # Sequential -0.0 stays -0.0 only when every
                # step adds -0.0 (s + x) or subtracts +0.0
                # (s - x); the pairwise total is +0.0 either
                # way, so restore the sign explicitly. A
                # logical element is +0.0.
                if base.dtype == _bool:
                    all_neg = False
                else:
                    all_neg = bool(np.signbit(seg).all())
                result = -0.0 if all_neg == (sign > 0) else 0.0
        else:
            return prev(self, st)

        env[target] = _scalar_array(result)
        env[var] = _scalar_array(
            _colon_value(start, step, colon_c, n, n - 1))

    exec_for._speed1154 = True
    PATCHED.update({"_exec_for": exec_for})
    interp._exec_for = exec_for
    _mr._speed1154_originals = ORIGINALS
    _mr._speed1154_patched = PATCHED
    return {}
