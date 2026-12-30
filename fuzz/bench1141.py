#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1141 bench: struct-array field assignment, second cut
(ext_speed1141).

Primary workload is the step-1138 struct arm verbatim
(notes/COMPETITOR-REMEASURE-2026-12-30d-fa.md): clear st;
for i=1:2000; st(i).x=i; st(i).y=2*i; end; -- 0.054200 s CPU
there, 0.44x same-syntax Octave 8.4.0, 90.4x a Python
list-of-dicts, 1974x a Julia Vector{NamedTuple} (native
equivalents, not same-meaning). Parse sits outside the timed
run; the whole loop is one timed block, as in bench1138.

Same script, same inputs, interleaved in one process: the
pre arm seats mr._speed1141_originals (the exec_lassign
captured before ext_speed1141 registered -- ext_speed1125's
wrapper, i.e. exactly the behaviour before this step, compat
guards above untouched in both arms) and the post arm seats
mr._speed1141_patched; only that one method seat toggles,
never per statement. Arm order rotates each round; CPU time
(process_time), median of 9 rounds. The final struct is
asserted identical between arms every round: shape, fields,
and every element's x/y shape, dtype and raw bytes. A
production-chain arm re-seats the exec_lassign chain exactly
as loaded (compat guards above this layer included), so the
number a real run sees is measured, not just the seated
pair; the pre arm drops those guards' per-statement check,
disclosed here, which makes the seated ratio slightly
conservative against production. A same-session Python
list-of-dicts arm (the step-1138 native equivalent) runs
interleaved for ratio context. Control
workload the patch cannot touch: the indexed scalar loop
s=0; for i=1:20000; s=s+i; end; under both seats, must stay
~1.0. gc.collect() runs before each timed arm (outside it,
both arms) so one arm's tracked-object debt is not charged
to the next.
"""
import gc
import statistics
import time

import mr

ROUNDS = 9
it = mr.Interpreter()
ORIGINALS = mr._speed1141_originals
PATCHED = mr._speed1141_patched
CHAIN = {"exec_lassign": mr.Interpreter.exec_lassign}

AST_STRUCT = mr.parse_source(
    "clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; end;")
AST_CONTROL = mr.parse_source(
    "s=0; for i=1:20000; s=s+i; end;")


def seat(methods):
    for name, fn in methods.items():
        setattr(mr.Interpreter, name, fn)
    mr._speed1141_reset_expected()


def snapshot():
    st = it.env["st"]
    return (st.shape, list(st.fields), [
        [(d[f].shape, d[f].dtype, d[f].tobytes())
         for f in st.fields]
        for row in st.data for d in row])


def timed(ast):
    gc.collect()
    c0 = time.process_time()
    it.run(ast)
    return time.process_time() - c0


def python_listdict():
    gc.collect()
    c0 = time.process_time()
    a = []
    for i in range(1, 2001):
        a.append({"x": i, "y": 2 * i})
    t = time.process_time() - c0
    assert len(a) == 2000 and a[0]["x"] == 1 and a[-1]["y"] == 4000
    return t


def main():
    # warm every path once (ext registration, hook-verdict
    # cache, allocator)
    for methods in (ORIGINALS, PATCHED, CHAIN):
        seat(methods)
        it.run(AST_STRUCT)
        it.run(AST_CONTROL)
    python_listdict()

    pre_t, post_t, prod_t, py_t = [], [], [], []
    for rnd in range(ROUNDS):
        arms = ["pre", "post", "prod", "py"] if rnd % 2 == 0 \
            else ["py", "prod", "post", "pre"]
        seen = {}
        for arm in arms:
            if arm == "py":
                py_t.append(python_listdict())
                continue
            seat({"pre": ORIGINALS, "post": PATCHED,
                  "prod": CHAIN}[arm])
            t = timed(AST_STRUCT)
            {"pre": pre_t, "post": post_t,
             "prod": prod_t}[arm].append(t)
            seen[arm] = snapshot()
        assert seen["pre"] == seen["post"] == seen["prod"], \
            f"round {rnd}: pre/post/prod struct differs"
    seat(PATCHED)
    pre, post, prod, py = (statistics.median(pre_t),
                           statistics.median(post_t),
                           statistics.median(prod_t),
                           statistics.median(py_t))
    print(f"struct n=2000: pre {pre:.6f} s, post {post:.6f} s, "
          f"ratio {pre / post:.2f}x, "
          f"pre {pre / 2000 * 1e6:.1f} us/elem, "
          f"post {post / 2000 * 1e6:.1f} us/elem, "
          f"production chain {prod:.6f} s, "
          f"python listdict {py:.6f} s, post/python {post / py:.1f}x")

    pre_t, post_t = [], []
    for rnd in range(ROUNDS):
        arms = ["pre", "post"] if rnd % 2 == 0 \
            else ["post", "pre"]
        for arm in arms:
            seat(ORIGINALS if arm == "pre" else PATCHED)
            t = timed(AST_CONTROL)
            (pre_t if arm == "pre" else post_t).append(t)
        assert float(it.env["s"].ravel()[0]) == 200010000.0
    seat(PATCHED)
    pre, post = statistics.median(pre_t), \
        statistics.median(post_t)
    print(f"control indexed loop: pre {pre:.6f} s, "
          f"post {post:.6f} s, ratio {pre / post:.2f}x")


if __name__ == "__main__":
    main()
