#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1179 bench: struct build loop, fused view/dict
pass (ext_speed1179).

Primary workload is the step-1162 struct arm verbatim
(notes/COMPETITOR-REMEASURE-2026-12-30f-fa.md), as in
bench1167/bench1172: clear st; for i=1:2000; st(i).x=i;
st(i).y=2*i; end; -- cut by step 1167, rhs vectorized by
step 1172. This step fuses the per-field view lists and
the dict-builder zip into one pass over the reshaped
buffers and drops the redundant buffer copies; everything
else delegates to step 1172. Parse sits outside the timed
run. A general-rhs build, a pow build (delegates whole),
and the step-1148 control (indexed scalar loop s=s+i
n=20000, delegated whole) run beside it.

Same script, same inputs, interleaved in one process with
rotated arm order: pre seats mr._speed1179_originals (the
captured _exec_for predecessor -- exactly the behaviour
before this step, step 1172's layer included), post seats
mr._speed1179_patched, production reseats _exec_for as
loaded. CPU time (process_time), median of 31 rounds,
gc.collect() before each arm outside the timed region; the
final struct (shape, fields, every element's field shapes,
dtypes and raw bytes) is asserted bit-identical across arms
every round. A same-session Python list-of-dicts arm (the
native equivalent) runs interleaved for ratio context.
"""
import gc
import statistics
import time

import mr

ORIGINALS = mr._speed1179_originals
PATCHED = mr._speed1179_patched
PRODUCTION = mr.Interpreter._exec_for
ROUNDS = 31

it = mr.Interpreter()
it.run(mr.parse_source(
    "clear st; for i=1:10; st(i).x=i; st(i).y=2*i; end;"))

LOADS = {
    "struct build n=2000": (
        "clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; end;"),
    "struct build n=20000": (
        "clear st; for i=1:20000; st(i).x=i; st(i).y=2*i; end;"),
    "struct build rhs n=2000": (
        "clear st; for i=1:2000; st(i).x=i*1.5+2;"
        " st(i).y=i/3; end;"),
    "struct build pow n=2000 (delegates)": (
        "clear st; for i=1:2000; st(i).x=i^2;"
        " st(i).y=2*i; end;"),
    "control indexed loop n=20000": (
        "s=0; for i=1:20000; s=s+i; end;"),
}
ASTS = {load: mr.parse_source(src) for load, src in LOADS.items()}
ARMS = {"pre": ORIGINALS["_exec_for"],
        "post": PATCHED["_exec_for"],
        "production": PRODUCTION}


def snapshot(load):
    if load.startswith("control"):
        v = it.env["s"]
        return (v.shape, str(v.dtype), v.tobytes())
    st = it.env["st"]
    return (st.shape, list(st.fields), [
        [(d[f].shape, str(d[f].dtype), d[f].tobytes())
         for f in st.fields]
        for row in st.data for d in row])


results = {load: {arm: [] for arm in ARMS} for load in LOADS}
pydict_times = []
arm_names = list(ARMS)
for rnd in range(ROUNDS):
    order = arm_names[rnd % len(arm_names):] + \
        arm_names[:rnd % len(arm_names)]
    for load in LOADS:
        snaps = {}
        for arm in order:
            mr.Interpreter._exec_for = ARMS[arm]
            gc.collect()
            t0 = time.process_time()
            it.run(ASTS[load])
            results[load][arm].append(time.process_time() - t0)
            snaps[arm] = snapshot(load)
        assert snaps["pre"] == snaps["post"] == \
            snaps["production"], (load, rnd)
    gc.collect()
    t0 = time.process_time()
    a = []
    for i in range(1, 2001):
        a.append({"x": i, "y": 2 * i})
    pydict_times.append(time.process_time() - t0)
    assert len(a) == 2000 and a[0]["x"] == 1 and a[-1]["y"] == 4000
mr.Interpreter._exec_for = PRODUCTION

for load in LOADS:
    med = {arm: statistics.median(v)
           for arm, v in results[load].items()}
    print(f"{load}: pre {med['pre']:.6f}s post {med['post']:.6f}s "
          f"ratio {med['pre'] / med['post']:.2f}x "
          f"production {med['production']:.6f}s")
    print("  pre rounds ",
          " ".join(f"{v:.4f}" for v in results[load]["pre"]))
    print("  post rounds",
          " ".join(f"{v:.4f}" for v in results[load]["post"]))
print(f"python list-of-dicts n=2000: "
      f"{statistics.median(pydict_times):.6f}s")
it.run(ASTS["struct build n=2000"])
st = it.env["st"]
print("checksum build =",
      f"{st.shape[1]},{int(st.data[0][0]['x'][0, 0])},"
      f"{int(st.data[0][-1]['y'][0, 0])}")
