"""Step 1074 (speed lane): string accumulation in a for loop.

The largest remaining measured competitor gap (step 1065
re-measure, notes/COMPETITOR-REMEASURE-2026-12-29g-fa.md) is
``s=''; for i=1:10000; s=[s 'x']; end; u=upper(s);
p=strfind(u,'XXXX');`` at 0.0962 s CPU against 0.000595 s for
the native Python equivalent (162x). Reproduced this step at
0.103 s median before any change; the loop alone is 0.100 s
and upper+strfind on the finished string 0.0027 s, so the
cost is ~10 us of interpreter dispatch per one-character
append (profile: _exec_for -> _exec_body -> _exec -> eval ->
eval_child per element, plus the matrix path's any() scans
over the row), not the concatenation itself, which is a C
join of two strings.

Step 1070's spark (notes/SPARK-1070-fa.md) measured a lazy
leaf rope at 71-78x a copy-per-step proxy and named two
candidate forms: a lazy string type flattened at the first
real read, or recognising the accumulation pattern in the
loop and rewriting it as a leaf collection, whichever proves
more compatible with MATLAB semantics. This module takes the
second form, in its closed-form special case: it patches one
Interpreter method (the ext_speed1058/1063 precedent;
mr.py itself is not touched, Lane 1 owns it):

- _exec_for fast-paths a range loop whose whole body is one
  assignment ``s = [pre... s post...]`` (single matrix row,
  the target exactly once) where the target currently holds
  an exact ``str`` and every other element is a string
  literal or a plain variable, distinct from target and loop
  variable, currently holding an exact ``str``. Those chunk
  values are loop-invariant by construction: the single
  assignment is the only statement that runs, it writes only
  the target, and no call, index or field read occurs, so
  nothing can observe or change the accumulating string
  mid-loop. The n iterations are then exactly
  ``pre*n + initial + post*n`` (pre/post are the joined
  literal/variable chunks on each side of the target), built
  with one C string multiplication per side -- the leaf
  collection flattened once, at the end, with no lazy type
  ever reaching user code, comparisons or output. Aliasing
  is the general path's own: strings are immutable, a
  pre-loop alias keeps the old object, and env[target] is
  assigned the fresh result exactly as the general assignment
  assigns it, so global/persistent links and nested shared
  workspaces write through identically. The loop variable is
  set once to the last colon element, computed with mr.py's
  own _colon_params/_colon_value/_scalar_array, the same
  helpers the general loop uses per iteration; with zero
  iterations neither target nor loop variable is touched,
  exactly as the general loop leaves them.
- Bounds are taken only when each bound expression is a
  pure simple-scalar expression (num/var/bin/un/transpose
  nodes whose _simple_scalar_value is not None -- the same
  evaluator and contract _node_scalar uses), so evaluating
  them here has no side effect and cannot double-fire a
  call. Anything else delegates whole to the captured
  predecessor before any evaluation: non-range loops,
  multi-statement bodies (a read of s every round keeps the
  general path, so the read-every-round pattern cannot
  regress), breakpoints/debug/echo armed, an unsuppressed
  assignment under echo-results, target equal to the loop
  variable, target undefined or not an exact str (numeric,
  CharArray, cell, class object: the general error or
  char-matrix semantics stay the general path's), a chunk
  that is a call/index/field/expression or a variable
  holding a non-str, the target appearing twice (s=[s s]
  doubling), a multi-row matrix, and a result past a bounded
  length (the general path then grows -- or fails -- exactly
  as before). A pure bound evaluation that raises also
  delegates, so the general path raises its exact error.

TARAZ_NO_SPEED1074=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed as
mr._speed1074_originals / mr._speed1074_patched so
fuzz/bench1074.py can interleave pre/post arms in one
process by swapping the one method on the class. The
durable fix belongs in mr.py (_exec_for there); this module
then becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

# A result longer than this is left to the general path: it
# allocates the same string eventually, but its exact growth
# and failure behaviour on an absurd count stays its own.
_LEN_CAP = 100_000_000

_BOUND_KINDS = ("num", "var", "bin", "un",
                "transpose", "ctranspose")


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1074") == "1":
        return {}
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec_for, "_speed1074", False):
        return {}
    prev_for = interp._exec_for
    ORIGINALS.update({"_exec_for": prev_for})
    _EvalError = H["EvalError"]
    _colon_params = _mr._colon_params
    _colon_value = _mr._colon_value
    _scalar_array = _mr._scalar_array

    def _bound_ok(node):
        # Pure simple-scalar bound shape only: no call, index,
        # field or cell node can hide a side effect or a user
        # operator overload inside it.
        if type(node) is not tuple or not node:
            return False
        if node[0] not in _BOUND_KINDS:
            return False
        if node[0] == "var" and node[1] == "end":
            return False
        for part in node[1:]:
            if type(part) is tuple and not _bound_ok(part):
                return False
        return True

    def exec_for(self, st):
        var, expr, body = st[1], st[2], st[3]
        if expr[0] != "range" or len(body) != 1 \
                or self._breakpoints or self._debug_step \
                or self._debug_step_out is not None \
                or self._echo_on:
            return prev_for(self, st)
        stmt = body[0]
        if stmt[0] != "assign" \
                or (self._echo_results
                    and stmt[-1] is not True):
            return prev_for(self, st)
        target, rhs = stmt[1], stmt[2]
        if target == var or rhs[0] != "matrix" \
                or len(rhs[1]) != 1:
            return prev_for(self, st)
        row = rhs[1][0]
        if len(row) < 2:
            return prev_for(self, st)
        initial = self.env.get(target)
        if type(initial) is not str:
            return prev_for(self, st)
        # Split the row at the single target occurrence;
        # every other element must be a loop-invariant exact
        # str (literal, or a variable the body cannot write).
        pre = []
        post = []
        side = pre
        seen_target = False
        for node in row:
            if node[0] == "str":
                side.append(node[1])
            elif node[0] == "var" and node[1] == target:
                if seen_target:
                    return prev_for(self, st)
                seen_target = True
                side = post
            elif node[0] == "var" and node[1] != var:
                v = self.env.get(node[1])
                if type(v) is not str:
                    return prev_for(self, st)
                side.append(v)
            else:
                return prev_for(self, st)
        if not seen_target:
            return prev_for(self, st)
        bound_nodes = [expr[1], expr[3]]
        if expr[2] is not None:
            bound_nodes.append(expr[2])
        if not all(_bound_ok(n) for n in bound_nodes):
            return prev_for(self, st)
        try:
            a = self._simple_scalar_value(expr[1])
            step = self._simple_scalar_value(expr[2]) \
                if expr[2] is not None else 1.0
            b = self._simple_scalar_value(expr[3])
        except (_EvalError, IndexError, ValueError,
                OverflowError, RecursionError):
            return prev_for(self, st)
        if a is None or step is None or b is None \
                or type(a) is complex \
                or type(step) is complex \
                or type(b) is complex:
            return prev_for(self, st)
        n, colon_c = _colon_params(a, step, b)
        if n <= 0:
            return
        pre_s = "".join(pre)
        post_s = "".join(post)
        if len(initial) + n * (len(pre_s) + len(post_s)) \
                > _LEN_CAP:
            return prev_for(self, st)
        result = pre_s * n + initial + post_s * n
        if self._frames:
            line = self._stmt_line(stmt)
            if line is not None:
                self._frames[-1]["line"] = line
        self.env[var] = _scalar_array(
            _colon_value(a, step, colon_c, n, n - 1))
        self.env[target] = result

    exec_for._speed1074 = True
    PATCHED.update({"_exec_for": exec_for})
    interp._exec_for = exec_for
    _mr._speed1074_originals = ORIGINALS
    _mr._speed1074_patched = PATCHED
    return {}
