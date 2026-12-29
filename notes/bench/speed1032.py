#!/usr/bin/env python3
"""Step 1032 bench: ifft finish/snap imag-first, pre/post/NumPy.

One script, identical inputs, interleaved rounds with rotating
contender order, process_time (CPU cost; the machine runs
parallel lanes, so wall clock mostly measures contention),
median of 41 rounds. "Pre" is the predecessor captured by
ext_speed1032 (step 1027's wrapper), "post" the seated builtin,
so all three contenders run in one process under one load. Bit
equality post == pre is asserted per case before timing. The
fft row1024 control is untouched by this step. Run from the
repo root: python3 notes/bench/speed1032.py
"""
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

import numpy as np

import mr

PREV = mr._speed1032_originals
rng = np.random.default_rng(1032)
spec1024 = np.fft.fft(np.sin(np.arange(1, 1025))).reshape(1, -1)
mat64 = rng.standard_normal((64, 64))
cmat64 = mat64 + 1j * rng.standard_normal((64, 64))
spec64 = np.fft.fft2(mat64)

CASES = [
    ("ifft hermitian 1x1024", "ifft", spec1024,
     lambda x: np.fft.ifft(x, axis=1), 200),
    ("ifft hermitian x1e6 1x1024", "ifft", spec1024 * 1e6,
     lambda x: np.fft.ifft(x, axis=1), 200),
    ("ifft complex 64x64", "ifft", cmat64,
     lambda x: np.fft.ifft(x, axis=0), 200),
    ("ifft real 64x64", "ifft", mat64,
     lambda x: np.fft.ifft(x, axis=0), 200),
    ("ifft2 hermitian 64x64", "ifft2", spec64,
     lambda x: np.fft.ifft2(x), 200),
    ("fft row1024 control", "fft",
     np.sin(np.arange(1, 1025)).reshape(1, -1),
     lambda x: np.fft.fft(x, axis=1), 200),
]

print("loadavg start", [round(v, 2) for v in os.getloadavg()])
for label, name, x, npfn, reps in CASES:
    post_fn = mr.BUILTINS[name]
    pre_fn = PREV.get(name, post_fn)
    got, ref = post_fn(None, [x]), pre_fn(None, [x])
    assert got.dtype == ref.dtype and np.array_equal(
        got.view(np.float64), ref.view(np.float64)), label
    contenders = [("pre", lambda: pre_fn(None, [x])),
                  ("post", lambda: post_fn(None, [x])),
                  ("numpy", lambda: npfn(x))]
    times = {k: [] for k, _ in contenders}
    for f in (c[1] for c in contenders):
        for _ in range(50):
            f()
    for rnd in range(41):
        order = contenders[rnd % 3:] + contenders[:rnd % 3]
        for key, f in order:
            t0 = time.process_time()
            for _ in range(reps):
                f()
            times[key].append((time.process_time() - t0)
                              / reps * 1e3)
    med = {k: statistics.median(v) for k, v in times.items()}
    print(f"{label:28s} pre {med['pre']:.4f}  post "
          f"{med['post']:.4f}  numpy {med['numpy']:.4f} ms  "
          f"pre/post {med['pre'] / med['post']:.2f}x  "
          f"post/numpy {med['post'] / med['numpy']:.2f}x  "
          f"pre/numpy {med['pre'] / med['numpy']:.2f}x")
print("loadavg end", [round(v, 2) for v in os.getloadavg()])
