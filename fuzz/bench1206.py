#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1206 bench: small-fft dispatch, seventh cut
(ext_speed1206).

Primary workload is the statement y=fft(x); over seeded
row vectors n=16/64/256/1024, real and complex, plus a
column vector and a 32x32 matrix; a scalar for-loop and
a plain matrix literal are controls (both delegate in
this layer after the form gate).

Same script, same inputs, interleaved in one process
with rotated arm order: pre seats mr._speed1206_originals
(the captured _exec predecessor -- exactly the behaviour
before this step, step 1136's layer), post seats
mr._speed1206_patched, production reseats _exec as
loaded, and a NumPy arm times np.fft.fft on the same
array. CPU time (process_time), median of 25 rounds,
gc.collect() before each arm outside the timed region;
the result is asserted bit-identical across the Taraz
arms every round and its max abs diff against NumPy is
reported once per size.
"""
import gc
import statistics
import time

import numpy as np

import mr

ORIGINALS = mr._speed1206_originals
PATCHED = mr._speed1206_patched
PRODUCTION = mr.Interpreter._exec
ROUNDS = 25

rng = np.random.default_rng(1206)
it = mr.Interpreter()
PROG = mr.parse_source("y = fft(x);")


def run_arm(seat, reps):
    mr.Interpreter._exec = seat
    for _ in range(reps):
        it.run(PROG)


def bench_size(label, x, axis):
    it.env["x"] = x
    reps = max(200, 200000 // x.size)
    # warm every arm, then the correctness witness
    for seat in (ORIGINALS["_exec"], PATCHED["_exec"], PRODUCTION):
        run_arm(seat, 3)
    run_arm(ORIGINALS["_exec"], 1)
    y_pre = it.env["y"].copy()
    run_arm(PATCHED["_exec"], 1)
    y_post = it.env["y"].copy()
    assert y_pre.tobytes() == y_post.tobytes(), label
    ref = np.fft.fft(x, axis=axis)
    maxdiff = float(np.max(np.abs(y_post - ref))) if x.size else 0.0

    def pre():
        run_arm(ORIGINALS["_exec"], reps)

    def post():
        run_arm(PATCHED["_exec"], reps)

    def prod():
        run_arm(PRODUCTION, reps)

    def numpy_arm():
        for _ in range(reps):
            np.fft.fft(x, axis=axis)

    arms = {"pre": pre, "post": post, "prod": prod,
            "numpy": numpy_arm}
    samples = {k: [] for k in arms}
    keys = list(arms)
    for r in range(ROUNDS):
        for k in keys[r % len(keys):] + keys[:r % len(keys)]:
            gc.collect()
            t0 = time.process_time()
            arms[k]()
            samples[k].append(
                (time.process_time() - t0) / reps * 1000)
        # bit-identical across Taraz arms, every round
        run_arm(ORIGINALS["_exec"], 1)
        a = it.env["y"].tobytes()
        run_arm(PATCHED["_exec"], 1)
        assert it.env["y"].tobytes() == a, label
    mr.Interpreter._exec = PRODUCTION
    med = {k: statistics.median(v) for k, v in samples.items()}
    print(f"{label:22s} pre={med['pre']:.4f} post={med['post']:.4f} "
          f"prod={med['prod']:.4f} numpy={med['numpy']:.4f} ms  "
          f"speedup={med['pre'] / med['post']:.3f}x  "
          f"post/numpy={med['post'] / med['numpy']:.2f}x  "
          f"maxdiff_vs_numpy={maxdiff:.3e}")
    return med


for n in (16, 64, 256, 1024):
    bench_size(f"row n={n} real",
               rng.standard_normal((1, n)), 1)
    bench_size(f"row n={n} complex",
               rng.standard_normal((1, n))
               + 1j * rng.standard_normal((1, n)), 1)
bench_size("col n=256 real", rng.standard_normal((256, 1)), 0)
bench_size("matrix 32x32 real", rng.standard_normal((32, 32)), 0)

# controls: delegate in this layer after the form gate
for label, src, setup in (
        ("control scalar loop",
         "for k = 1:2000; s = s + k; end",
         lambda: it.env.__setitem__("s", np.array([[0.0]]))),
        ("control matrix literal", "x = [1 2; 3 4];", lambda: None)):
    prog = mr.parse_source(src)
    samples = {"pre": [], "post": []}
    for r in range(ROUNDS):
        for k, seat in (("pre", ORIGINALS["_exec"]),
                        ("post", PATCHED["_exec"]))[r % 2:] + \
                       (("pre", ORIGINALS["_exec"]),
                        ("post", PATCHED["_exec"]))[:r % 2]:
            mr.Interpreter._exec = seat
            setup()
            gc.collect()
            t0 = time.process_time()
            for _ in range(50):
                setup()
                it.run(prog)
            samples[k].append((time.process_time() - t0) / 50 * 1000)
    mr.Interpreter._exec = PRODUCTION
    med = {k: statistics.median(v) for k, v in samples.items()}
    print(f"{label:22s} pre={med['pre']:.4f} post={med['post']:.4f} ms")
