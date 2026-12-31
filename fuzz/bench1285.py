#!/usr/bin/env python3
"""Step 1285 bench: FFT n=16 floor decomposition plus
abs/real/imag/conj dispatch pre/post, interleaved in one
process via mr._speed1285_enabled. Medians of 15 rounds,
process_time; Julia/Octave absent this boot, not measured.
The pre arm is the full pre-step stack plus one flag
check; the A/A arm repeats the post arm."""
import gc
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import mr

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1285_enabled
rng = np.random.default_rng(1)
x16 = rng.standard_normal(16)


def arm(src, flag):
    def run():
        ENABLED[0] = flag
        mr.run_source(src)
    return run


def interleaved(arms, rounds=15):
    for fn in arms.values():
        fn()
    res = {k: [] for k in arms}
    for _ in range(rounds):
        for k, fn in arms.items():
            gc.collect()
            t0 = time.process_time()
            fn()
            res[k].append(time.process_time() - t0)
    ENABLED[0] = True
    return {k: statistics.median(v) for k, v in res.items()}


fft_src = "x=randn(1,16); for k=1:2000, y=fft(x); end"
r = interleaved({
    "numpy_fft": lambda: [np.fft.fft(x16)
                          for _ in range(2000)],
    "taraz_fft_pre": arm(fft_src, False),
    "taraz_fft_post": arm(fft_src, True),
    "taraz_fft_post_A2": arm(fft_src, True),
})
for k, v in r.items():
    print(f"{k} {v / 2000 * 1e6:.2f}us/call")
print(f"fft ratio post/numpy "
      f"{r['taraz_fft_post'] / r['numpy_fft']:.2f}x")

for name in ("abs", "real", "imag", "conj"):
    src = (f"x=randn(1,16); for k=1:2000, "
           f"y={name}(x); end")
    r = interleaved({
        "pre": arm(src, False),
        "post": arm(src, True),
        "post_A2": arm(src, True),
    })
    print(f"{name} pre {r['pre'] / 2000 * 1e6:.2f}us "
          f"post {r['post'] / 2000 * 1e6:.2f}us "
          f"A/A {r['post_A2'] / 2000 * 1e6:.2f}us "
          f"speedup {r['pre'] / r['post']:.2f}x")

print("load", os.getloadavg())
