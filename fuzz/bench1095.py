#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1095 bench: shape/type query builtins in a loop.

Primary workload, the slowest common loop form without a
fast path in this step's loop-form map: ``a=ones(1,10);
s=0; for i=1:50000; s=s+length(a); end`` (setup and parse
outside the timed run). Secondary workload, same family:
``c=''; for i=1:5000; c=class(a); end``. Same script,
same inputs, interleaved in one process: the pre arm
seats the captured predecessor _call_named
(mr._speed1095_originals), the post arm seats the
ext_speed1095 wrapper (mr._speed1095_patched), swapping
the one method on the class between arms; only the patch
toggles. A control workload the patch cannot touch (the
JIT-covered indexed accumulation ``s=0; for i=1:200000;
s=s+v(i); end``) runs under both seats and must stay
unchanged (after/before ~1.0). CPU time (process_time),
median of 7 rounds primary/control and 5 rounds
secondary, arm order rotated per round. Checksums are
asserted per arm and outputs asserted bit-identical
between seats every round. Run from the repo root; the
lazy registry must be the live mode (a stale index makes
the first import eager, where the wrapper chains are
cheaper and the pre arm understates the shipped cost --
the bench refuses to run eager).
"""
import statistics
import time

import numpy as np

import mr

assert mr._EXT_LAZY is not None, \
    "eager ext load: rerun so the lazy registry is live"
PREV = mr._speed1095_originals
POST = mr._speed1095_patched

it = mr.Interpreter()
it.run(mr.parse_source("a=ones(1,10); v=ones(1,200000);"))
# warmup: lazy ext loading must not land inside a timed arm
it.run(mr.parse_source(
    "s=0; for i=1:100; s=s+length(a); end; c=class(a);"
    "s=0; for i=1:3000; s=s+v(i); end"))
PRIMARY = mr.parse_source(
    "s=0; for i=1:50000; s=s+length(a); end")
SECONDARY = mr.parse_source(
    "c=''; for i=1:5000; c=class(a); end")
CONTROL = mr.parse_source(
    "s=0; for i=1:200000; s=s+v(i); end")


def run_arm(ast, seat, key):
    mr.Interpreter._call_named = seat["_call_named"]
    t0 = time.process_time()
    it.run(ast)
    dt = time.process_time() - t0
    out = it.env[key]
    return dt, out.copy() if type(out) is np.ndarray else out


def bench(label, ast, key, rounds):
    times = {False: [], True: []}
    for r in range(rounds):
        outs = {}
        for fast in (r % 2 == 0, r % 2 != 0):
            dt, out = run_arm(
                ast, POST if fast else PREV, key)
            times[fast].append(dt)
            outs[fast] = out
        pre, post = outs[False], outs[True]
        if type(pre) is np.ndarray:
            assert pre.shape == post.shape \
                and pre.dtype == post.dtype \
                and pre.tobytes() == post.tobytes(), label
        else:
            assert pre == post, label
    seat_post()
    pre = statistics.median(times[False])
    post = statistics.median(times[True])
    print(f"{label}: pre {pre:.4f}s "
          f"[{min(times[False]):.4f}..{max(times[False]):.4f}]"
          f" post {post:.4f}s "
          f"[{min(times[True]):.4f}..{max(times[True]):.4f}]"
          f" ratio {pre / post:.2f}x")
    return pre, post


def seat_post():
    mr.Interpreter._call_named = POST["_call_named"]


if __name__ == "__main__":
    bench("primary length loop 50k", PRIMARY, "s", 7)
    bench("secondary class loop 5k", SECONDARY, "c", 5)
    bench("control indexed accum 200k", CONTROL, "s", 7)
