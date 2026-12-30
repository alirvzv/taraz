#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1154 bench: exact-integer reduction loops.

Same indexed-loop load as fuzz/bench1150.py verbatim (seed
20261229, a = floor(rand(1,1e6)*1000), parse outside the
timed region). Arms interleaved in one process with rotated
order: pre seats mr._speed1154_originals (the captured
_exec_for predecessor, core JIT loop included -- exactly the
behaviour before this step), post seats
mr._speed1154_patched, production reseats _exec_for as
loaded. CPU time (process_time), median of 9 rounds; the
final s and i are asserted bit-identical across arms every
round. The counter loop s=s+i (n=1e6) is the second taken
form; struct build n=2000 is the unrelated control (this
layer never touches it)."""
import statistics
import time

import numpy as np

import mr

ORIGINALS = mr._speed1154_originals
PATCHED = mr._speed1154_patched
PRODUCTION = mr.Interpreter._exec_for
ROUNDS = 9

rng = np.random.default_rng(20261229)
LOOP_A = np.floor(rng.random(1_000_000) * 1000).reshape(1, -1)

it = mr.Interpreter()
it.env["a"] = LOOP_A.copy()
# Warm the JIT/code paths and the ext chain once.
it.run(mr.parse_source(
    "s=0; for i=1:1000; s=s+a(i); end;"
    "clear st; for i=1:10; st(i).x=i; st(i).y=2*i; end;"))

LOADS = {
    "indexed s=s+a(i) n=1e6":
        mr.parse_source("s=0; for i=1:1000000; s=s+a(i); end;"),
    "counter s=s+i n=1e6":
        mr.parse_source("s=0; for i=1:1000000; s=s+i; end;"),
    "control struct n=2000":
        mr.parse_source(
            "clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; end;"),
}
ARMS = {"pre": ORIGINALS["_exec_for"],
        "post": PATCHED["_exec_for"],
        "production": PRODUCTION}


def snapshot(load):
    if load.startswith("control"):
        st = it.env["st"]
        return (st.shape, tuple(st.fields),
                tuple((d["x"].tobytes(), d["y"].tobytes())
                      for row in st.data for d in row))
    return (it.env["s"].tobytes(), it.env["i"].tobytes())


results = {load: {arm: [] for arm in ARMS} for load in LOADS}
for rnd in range(ROUNDS):
    arms = list(ARMS)
    arms = arms[rnd % 3:] + arms[:rnd % 3]
    for load, ast in LOADS.items():
        snaps = {}
        for arm in arms:
            mr.Interpreter._exec_for = ARMS[arm]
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
it.run(LOADS["indexed s=s+a(i) n=1e6"])
print("checksum indexed s =",
      int(float(np.asarray(it.env["s"]).ravel()[0])))
