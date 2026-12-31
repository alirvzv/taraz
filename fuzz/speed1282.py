#!/usr/bin/env python3
"""Step 1282 speed budget: same-script Taraz vs NumPy (Julia/Octave absent this boot).
Medians of 9; parallel lanes running, load noted in report."""
import os, statistics, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import mr

def med(fn, n=9):
    ts = []
    for _ in range(n):
        t0 = time.perf_counter(); fn(); ts.append(time.perf_counter() - t0)
    return statistics.median(ts)

rng = np.random.default_rng(1)
x16 = rng.standard_normal(16)
np_fft = med(lambda: [np.fft.fft(x16) for _ in range(2000)]) / 2000
src_fft = "x=randn(1,16); for k=1:2000, y=fft(x); end"
tz_fft = med(lambda: mr.run_source(src_fft)) / 2000
print(f"fft16 numpy {np_fft*1e6:.2f}us taraz-loop {tz_fft*1e6:.2f}us ratio {tz_fft/np_fft:.2f}x")

src_struct = ("s=struct('a',1,'b',2); t=0; for k=1:20000, t=t+s.a; end")
tz_struct = med(lambda: mr.run_source(src_struct)) / 20000
print(f"struct scalar read taraz {tz_struct*1e6:.2f}us/read")

A = rng.standard_normal((200, 200)); B = rng.standard_normal((200, 200))
np_mm = med(lambda: A @ B)
src_mm = "A=randn(200); B=randn(200); C=A*B;"
tz_mm = med(lambda: mr.run_source(src_mm))
print(f"matmul200 numpy {np_mm*1e3:.2f}ms taraz-script(incl randn) {tz_mm*1e3:.2f}ms")

src_sum = "x=randn(1,1000000); s=sum(x);"
tz_sum = med(lambda: mr.run_source(src_sum), 5)
x1m = rng.standard_normal(1000000)
np_sum = med(lambda: x1m.sum(), 5)
print(f"sum1e6 numpy {np_sum*1e3:.2f}ms taraz-script(incl randn) {tz_sum*1e3:.2f}ms")

ts = []
for _ in range(7):
    t0 = time.perf_counter()
    subprocess.run([sys.executable, "mr.py", "--help"], capture_output=True)
    ts.append(time.perf_counter() - t0)
print(f"cold startup --help median {statistics.median(ts)*1e3:.1f}ms")
print("load", os.getloadavg())
