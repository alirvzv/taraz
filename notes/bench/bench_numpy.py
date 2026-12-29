#!/usr/bin/env python3
"""NumPy/SciPy raw side of the head-to-head. Same workloads/sizes as
bench_matlab.m: 1 warmup + 5 timed reps, median. Setup outside timing.
Loop/string/struct use plain Python (that is the honest raw equivalent)."""
import statistics
import time

import numpy as np
from scipy import fft as spfft


def bench(name, fn, chk):
    fn()  # warmup
    ts = []
    for _ in range(5):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    print(f"RESULT {name} {statistics.median(ts):.6f} {chk}")


rng = np.random.default_rng(42)
A = rng.random((1000, 1000)); B = rng.random((1000, 1000))
bench("matmul1000", lambda: A @ B, float((A @ B).sum()))

A = rng.random((1000, 1000)); b = rng.random(1000)
bench("solve1000", lambda: np.linalg.solve(A, b),
      float(np.linalg.norm(A @ np.linalg.solve(A, b) - b)))

v = rng.random(1_000_000)
bench("sort1e6", lambda: np.sort(v), float(np.sort(v)[0] + np.sort(v)[-1]))

for n, inner in [(1024, 200), (65536, 20), (1048576, 1), (1000000, 1)]:
    v = rng.random(n)
    def run(v=v, inner=inner):
        for _ in range(inner):
            spfft.fft(v)
    # time inner repeats, divide out
    run()
    ts = []
    for _ in range(5):
        t0 = time.perf_counter(); run(); ts.append((time.perf_counter() - t0) / inner)
    print(f"RESULT fft{n} {statistics.median(ts):.6f} {abs(spfft.fft(v)[0]):.6f}")

_a = [float(i) for i in range(1, 1000001)]
def loop():
    s = 0.0
    for i in range(1000000):
        s += _a[i]
    return s
bench("loop1e6", loop, loop())

def stringops():
    s = ""
    for _ in range(10000):
        s += "x"
    u = s.upper()
    return u.find("XXXX")
bench("string10k", stringops, 10000)

_v = rng.random(10000).tolist()
def structops():
    t = [{"a": _v[i], "b": _v[i] * 2} for i in range(10000)]
    return sum(d["a"] for d in t)
bench("struct10k", structops, structops())
