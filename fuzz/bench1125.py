#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1125 bench: struct-array field assignment
(ext_speed1125).

Primary workload is the step-1123 struct arm verbatim
(notes/COMPETITOR-REMEASURE-2026-12-30c-fa.md): clear st;
for i=1:2000; st(i).x=i; st(i).y=2*i; end; -- 0.291630 s
CPU there, 2.41x same-syntax Octave 8.4.0 (0.120770 s).
Parse sits outside the timed run; the whole loop is one
timed block, as in bench1123.

Same script, same inputs, interleaved in one process: the
pre arm seats mr._speed1125_originals (the exec_lassign
captured before ext_speed1125 registered -- the core
method, which also drops ext_compat1098's one-isinstance
table check seated above this layer, ~0.15 us against a
~70 us statement) and the post arm seats
mr._speed1125_patched; only that one method seat toggles,
never per statement. Arm order rotates each round; CPU
time (process_time), median of 9 rounds. The final struct
is asserted identical between arms every round: shape,
fields, and every element's x/y shape, dtype and raw
bytes. Control workload the patch cannot touch: the
indexed scalar loop s=0; for i=1:20000; s=s+i; end; under
both seats, must stay ~1.0. gc.collect() runs before each
timed arm (outside it, both arms) so one arm's
tracked-object debt is not charged to the next.
"""
import gc
import statistics
import time

import mr

ROUNDS = 9
it = mr.Interpreter()
ORIGINALS = mr._speed1125_originals
PATCHED = mr._speed1125_patched

AST_STRUCT = mr.parse_source(
    "clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; end;")
AST_CONTROL = mr.parse_source(
    "s=0; for i=1:20000; s=s+i; end;")


def seat(methods):
    for name, fn in methods.items():
        setattr(mr.Interpreter, name, fn)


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


def main():
    # warm every path once (ext registration, hook-verdict
    # cache, allocator)
    for methods in (ORIGINALS, PATCHED):
        seat(methods)
        it.run(AST_STRUCT)
        it.run(AST_CONTROL)

    pre_t, post_t = [], []
    for rnd in range(ROUNDS):
        arms = ["pre", "post"] if rnd % 2 == 0 \
            else ["post", "pre"]
        seen = {}
        for arm in arms:
            seat(ORIGINALS if arm == "pre" else PATCHED)
            t = timed(AST_STRUCT)
            (pre_t if arm == "pre" else post_t).append(t)
            seen[arm] = snapshot()
        assert seen["pre"] == seen["post"], \
            f"round {rnd}: pre/post struct differs"
    seat(PATCHED)
    pre, post = statistics.median(pre_t), \
        statistics.median(post_t)
    print(f"struct n=2000: pre {pre:.6f} s, post {post:.6f} s, "
          f"ratio {pre / post:.2f}x, "
          f"pre {pre / 2000 * 1e6:.1f} us/elem, "
          f"post {post / 2000 * 1e6:.1f} us/elem")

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
