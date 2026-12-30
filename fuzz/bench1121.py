#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1121 bench: small-fft dispatch (ext_speed1121).

Primary workloads are the step-1108 small-FFT arms verbatim
(notes/COMPETITOR-REMEASURE-2026-12-30b-fa.md): y=fft(x) with
x=sin(1:n) as a row, one interpreter statement per call, parse
outside the timed run, block of 2000 calls reported per call,
at n=64/256/1024 -- 27/27/35 us per call there, 9.9x/5.5x/2.5x
bare NumPy. The NumPy arm is the bare library call on the same
values, same session, so the ratio to NumPy is same-session.

Same script, same inputs, interleaved in one process: the pre
arm seats mr._speed1121_originals (the three Interpreter
methods as captured before ext_speed1121 registered, compat
guards above them untouched -- exactly the pre-1121 behaviour)
and the post arm seats mr._speed1121_patched; only those three
method seats toggle, never per call. Arm order rotates each
round; CPU time (process_time), median of 9 rounds. Outputs
asserted bit-identical between arms every round (shape, dtype
and raw bytes of y). Control workload the patch cannot touch:
the statement y=x; on the n=64 row under both seats, must stay
~1.0. gc.collect() runs before each timed arm (outside it,
both arms) so one arm's tracked-object debt is not charged to
the next.
"""
import gc
import statistics
import time

import numpy as np

import mr

ROUNDS = 9
REPS = 2000
it = mr.Interpreter()
ORIGINALS = mr._speed1121_originals
PATCHED = mr._speed1121_patched


def seat(methods):
    for name, fn in methods.items():
        setattr(mr.Interpreter, name, fn)


AST_FFT = mr.parse_source("y=fft(x);")
AST_COPY = mr.parse_source("y=x;")
XS = {n: np.sin(np.arange(1, n + 1, dtype=float)).reshape(1, -1)
      for n in (64, 256, 1024)}

# warm every path once (ext registration, c2c probe, allocator)
it.env["x"] = XS[64].copy()
for _ in range(50):
    it.run(AST_FFT)
    it.run(AST_COPY)


def timed_block(ast):
    gc.collect()
    c0 = time.process_time()
    for _ in range(REPS):
        it.run(ast)
    return (time.process_time() - c0) / REPS


def timed_numpy(x):
    gc.collect()
    c0 = time.process_time()
    for _ in range(REPS):
        y = np.fft.fft(x)
    return (time.process_time() - c0) / REPS, y


def main():
    results = {}
    for n in (64, 256, 1024):
        x = XS[n]
        it.env["x"] = x.copy()
        pre_t, post_t, np_t = [], [], []
        for rnd in range(ROUNDS):
            arms = ["pre", "post", "numpy"]
            arms = arms[rnd % 3:] + arms[:rnd % 3]
            seen = {}
            for arm in arms:
                if arm == "numpy":
                    t, y = timed_numpy(x.ravel())
                    np_t.append(t)
                    seen[arm] = y
                else:
                    seat(ORIGINALS if arm == "pre" else PATCHED)
                    t = timed_block(AST_FFT)
                    (pre_t if arm == "pre" else post_t).append(t)
                    seen[arm] = np.asarray(it.env["y"]).copy()
            assert seen["pre"].shape == seen["post"].shape
            assert seen["pre"].dtype == seen["post"].dtype
            assert seen["pre"].tobytes() == seen["post"].tobytes(), \
                f"n={n} round {rnd}: pre/post bits differ"
        seat(PATCHED)
        results[n] = (statistics.median(pre_t),
                      statistics.median(post_t),
                      statistics.median(np_t))
        pre, post, num = results[n]
        print(f"fft n={n}: pre {pre * 1e6:.2f} us/call, "
              f"post {post * 1e6:.2f} us/call, "
              f"ratio {pre / post:.2f}x, "
              f"numpy {num * 1e6:.2f} us/call, "
              f"pre/numpy {pre / num:.2f}x, "
              f"post/numpy {post / num:.2f}x")
    # control: y=x; statement, untouched by the patch
    it.env["x"] = XS[64].copy()
    pre_t, post_t = [], []
    for rnd in range(ROUNDS):
        arms = ["pre", "post"] if rnd % 2 == 0 else ["post", "pre"]
        for arm in arms:
            seat(ORIGINALS if arm == "pre" else PATCHED)
            t = timed_block(AST_COPY)
            (pre_t if arm == "pre" else post_t).append(t)
        assert np.array_equal(np.asarray(it.env["y"]), XS[64])
    seat(PATCHED)
    pre, post = statistics.median(pre_t), statistics.median(post_t)
    print(f"control y=x;: pre {pre * 1e6:.2f} us/call, "
          f"post {post * 1e6:.2f} us/call, ratio {pre / post:.2f}x")


if __name__ == "__main__":
    main()
