#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1160 bench: buffer-backed scalar cell contents.

Cell build loads verbatim from fuzz/bench1150.py
(c=cell(1,2000); for i=1:2000; c{i}=i; end;, parse outside
the timed region), the same build at n=20000, and a
general-rhs build (c{i}=i*1.5+2). Arms interleaved in one
process with rotated order: pre seats
mr._speed1160_originals (the captured _exec_for
predecessor -- exactly the behaviour before this step,
step 1131's per-slot wrap included), post seats
mr._speed1160_patched, production reseats _exec_for as
loaded. CPU time (process_time), median of 11 rounds,
gc.collect() before each arm outside the timed region;
the full content checksum (every slot's raw bytes) is
asserted bit-identical across arms every round. Control:
cell read s=s+c{i} n=2000 (this layer delegates it whole;
setup build untimed per arm), which should not change.
"""
import gc
import statistics
import time

import mr

ORIGINALS = mr._speed1160_originals
PATCHED = mr._speed1160_patched
PRODUCTION = mr.Interpreter._exec_for
ROUNDS = 11

it = mr.Interpreter()
it.run(mr.parse_source(
    "c=cell(1,10); for i=1:10; c{i}=i; end; s=0;"
    "for i=1:10; s=s+c{i}; end;"))

# load -> (setup source or None, timed source)
LOADS = {
    "cell build n=2000": (
        None, "c=cell(1,2000); for i=1:2000; c{i}=i; end;"),
    "cell build rhs n=2000": (
        None,
        "c=cell(1,2000); for i=1:2000; c{i}=i*1.5+2; end;"),
    "cell build n=20000": (
        None,
        "c=cell(1,20000); for i=1:20000; c{i}=i; end;"),
    "control cell read n=2000": (
        "c=cell(1,2000); for i=1:2000; c{i}=i; end;",
        "s=0; for i=1:2000; s=s+c{i}; end;"),
}
ASTS = {load: (mr.parse_source(setup) if setup else None,
               mr.parse_source(src))
        for load, (setup, src) in LOADS.items()}
ARMS = {"pre": ORIGINALS["_exec_for"],
        "post": PATCHED["_exec_for"],
        "production": PRODUCTION}


def snapshot(load):
    if load.startswith("control"):
        return (it.env["s"].tobytes(), it.env["i"].tobytes())
    c = it.env["c"]
    return (c.shape, it.env["i"].tobytes(),
            tuple(x.tobytes() for row in c.data for x in row))


results = {load: {arm: [] for arm in ARMS} for load in LOADS}
for rnd in range(ROUNDS):
    arms = list(ARMS)
    arms = arms[rnd % 3:] + arms[:rnd % 3]
    for load, (setup, ast) in ASTS.items():
        snaps = {}
        for arm in arms:
            mr.Interpreter._exec_for = ARMS[arm]
            if setup is not None:
                it.run(setup)
            gc.collect()
            t0 = time.process_time()
            it.run(ast)
            results[load][arm].append(time.process_time() - t0)
            snaps[arm] = snapshot(load)
        assert snaps["pre"] == snaps["post"] == snaps["production"], \
            (load, rnd)
mr.Interpreter._exec_for = PRODUCTION

for load in LOADS:
    med = {arm: statistics.median(v)
           for arm, v in results[load].items()}
    print(f"{load}: pre {med['pre']:.6f}s post {med['post']:.6f}s "
          f"ratio {med['pre'] / med['post']:.2f}x "
          f"production {med['production']:.6f}s")
    print("  pre rounds ", " ".join(f"{v:.4f}" for v in results[load]["pre"]))
    print("  post rounds", " ".join(f"{v:.4f}" for v in results[load]["post"]))
it.run(ASTS["cell build n=2000"][1])
c = it.env["c"]
print("checksum build =",
      f"{c.shape[1]},{int(c.data[0][0][0, 0])},"
      f"{int(c.data[0][-1][0, 0])}")
