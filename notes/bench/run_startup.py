#!/usr/bin/env python3
"""Cold startup to first answer: wall time of a fresh process computing
1+1 (or importing numpy for the raw-Python side), 5 reps, median.
Usage: run_startup.py <label> <cmd...>  (repeat per tool)"""
import statistics
import subprocess
import sys
import time

label, cmd = sys.argv[1], sys.argv[2:]
ts = []
for _ in range(5):
    t0 = time.perf_counter()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    ts.append(time.perf_counter() - t0)
    out = (r.stdout or "").strip().splitlines()
print(f"STARTUP {label} median={statistics.median(ts):.3f} "
      f"reps={[round(t,3) for t in ts]} last_out={out[-1] if out else ''!r} rc={r.returncode}")
