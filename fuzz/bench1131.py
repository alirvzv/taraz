#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1131 bench: cell build/read (ext_speed1131).

Primary workloads are the step-1123 cell arms verbatim
(notes/COMPETITOR-REMEASURE-2026-12-30c-fa.md): build
c=cell(1,2000); for i=1:2000; c{i}=i; end; (0.002949 s CPU
there, 86.8x Julia, 0.45x Octave) and read s=0; for
i=1:2000; s=s+c{i}; end; (0.001157 s, 20.0x Julia). Parse
sits outside the timed run; each workload is one timed
block, as in bench1123. The read setup rebuilds c under
the same seat before the timed read, untimed.

Same script, same inputs, interleaved in one process: the
pre arm seats mr._speed1131_originals (the _exec/_exec_for
captured before ext_speed1131 registered -- exactly the
post-1125 behaviour, compat guards included) and the post
arm seats mr._speed1131_patched; only those two method
seats toggle, never per statement. Arm order rotates each
round; CPU time (process_time), median of 11 rounds. The
final cell (build) and s plus cell (read) are asserted
identical between arms every round: shape and every
content's shape, dtype and raw bytes. Control workload
the patch cannot touch: the indexed scalar loop s=0; for
i=1:20000; s=s+i; end; under both seats, must stay ~1.0.
gc.collect() runs before each timed arm (outside it, both
arms) so one arm's tracked-object debt is not charged to
the next.

Run before ext_speed1131 exists, the script times the
current behaviour only and prints it as the pre reading.
"""
import gc
import statistics
import time

import mr

ROUNDS = 11
it = mr.Interpreter()
ORIGINALS = getattr(mr, "_speed1131_originals", None)
PATCHED = getattr(mr, "_speed1131_patched", None)

AST_BUILD = mr.parse_source(
    "c=cell(1,2000); for i=1:2000; c{i}=i; end;")
AST_READ = mr.parse_source(
    "s=0; for i=1:2000; s=s+c{i}; end;")
AST_CONTROL = mr.parse_source(
    "s=0; for i=1:20000; s=s+i; end;")


def seat(methods):
    if methods:
        for name, fn in methods.items():
            setattr(mr.Interpreter, name, fn)


def cell_snapshot():
    c = it.env["c"]
    return (c.shape, [
        (v.shape, v.dtype, v.tobytes())
        for row in c.data for v in row])


def timed(ast):
    gc.collect()
    c0 = time.process_time()
    it.run(ast)
    return time.process_time() - c0


def run_workload(label, ast, setup, snapshot):
    if PATCHED is None:
        if setup:
            setup()
        times = [timed(ast) for _ in range(ROUNDS)]
        snapshot()
        print(f"{label}: pre-only (no ext_speed1131) "
              f"{statistics.median(times):.6f} s")
        return
    for methods in (ORIGINALS, PATCHED):
        seat(methods)
        if setup:
            setup()
        it.run(ast)
    pre_t, post_t = [], []
    for rnd in range(ROUNDS):
        arms = ["pre", "post"] if rnd % 2 == 0 \
            else ["post", "pre"]
        seen = {}
        for arm in arms:
            seat(ORIGINALS if arm == "pre" else PATCHED)
            if setup:
                setup()
            t = timed(ast)
            (pre_t if arm == "pre" else post_t).append(t)
            seen[arm] = snapshot()
        assert seen["pre"] == seen["post"], \
            f"{label} round {rnd}: pre/post differs"
    seat(PATCHED)
    pre, post = statistics.median(pre_t), \
        statistics.median(post_t)
    print(f"{label}: pre {pre:.6f} s, post {post:.6f} s, "
          f"ratio {pre / post:.2f}x")


def main():
    run_workload("cell build n=2000", AST_BUILD, None,
                 cell_snapshot)
    run_workload(
        "cell read n=2000", AST_READ,
        lambda: it.run(AST_BUILD),
        lambda: (it.env["s"].shape, it.env["s"].dtype,
                 it.env["s"].tobytes(), cell_snapshot()))
    run_workload(
        "control indexed loop", AST_CONTROL, None,
        lambda: float(it.env["s"].ravel()[0]))


if __name__ == "__main__":
    main()
