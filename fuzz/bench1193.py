#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1193 bench: [S.field] comma-list assembly without
MultiOut + np.hstack over thousands of (1,1)s
(ext_speed1193).

Primary workload is the struct read [st.x] over the
1x2000 struct array the build bench form produces, plus
[st.x st.y], [st.x; st.y] and sum([st.x]); the struct
build itself and a plain matrix literal are controls
(build delegates in the for layer, the literal delegates
in this layer after one tuple check).

Same script, same inputs, interleaved in one process
with rotated arm order: pre seats
mr._speed1193_originals (the captured eval predecessor --
exactly the behaviour before this step), post seats
mr._speed1193_patched, production reseats eval as loaded
(compat wrappers above delegate matrix nodes here).
CPU time (process_time), median of 31 rounds,
gc.collect() before each arm outside the timed region;
the whole environment is asserted bit-identical across
arms every round.
"""
import gc
import os
import statistics
import time

import mr

ORIGINALS = mr._speed1193_originals
PATCHED = mr._speed1193_patched
PRODUCTION = mr.Interpreter.eval
ROUNDS = 31

it = mr.Interpreter()
BUILD = mr.parse_source(
    "for i=1:2000; st(i).x=i; st(i).y=2*i; end;")
it.run(BUILD)

LOADS = {
    "read [st.x] n=2000": "x=[st.x];",
    "read [st.x st.y] n=2000": "x=[st.x st.y];",
    "read [st.x; st.y] n=2000": "x=[st.x; st.y];",
    "read sum([st.x]) n=2000": "s=sum([st.x]);",
    "control struct build n=2000":
        "clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; end;",
    "control matrix literal": "x=[1 2; 3 4];",
}
ASTS = {load: mr.parse_source(src)
        for load, src in LOADS.items()}
ARMS = {"pre": ORIGINALS["eval"],
        "post": PATCHED["eval"],
        "production": PRODUCTION}


def snapshot():
    out = []
    for key in sorted(it.env):
        v = it.env[key]
        if isinstance(v, mr.StructArray):
            out.append((key, "struct", v.shape,
                        list(v.fields), [
                            [(d[f].shape, str(d[f].dtype),
                              d[f].tobytes())
                             for f in v.fields]
                            for row in v.data for d in row]))
        elif hasattr(v, "tobytes"):
            out.append((key, v.shape, str(v.dtype),
                        v.tobytes()))
        else:
            out.append((key, repr(v)))
    return out


def setup(load):
    # identical starting state for every arm, outside the
    # timed region
    if load.startswith("control struct"):
        it.env.pop("st", None)
    elif "st" not in it.env:
        it.run(BUILD)
    it.env.pop("x", None)
    it.env.pop("s", None)


for load in LOADS:
    for arm in ARMS.values():
        mr.Interpreter.eval = arm
        setup(load)
        it.run(ASTS[load])

results = {load: {arm: [] for arm in ARMS} for load in LOADS}
arm_names = list(ARMS)
for rnd in range(ROUNDS):
    order = arm_names[rnd % len(arm_names):] + \
        arm_names[:rnd % len(arm_names)]
    for load in LOADS:
        snaps = {}
        for arm in order:
            mr.Interpreter.eval = ARMS[arm]
            setup(load)
            gc.collect()
            t0 = time.process_time()
            it.run(ASTS[load])
            results[load][arm].append(
                time.process_time() - t0)
            snaps[arm] = snapshot()
        assert snaps["pre"] == snaps["post"] == \
            snaps["production"], f"env mismatch: {load}"
mr.Interpreter.eval = PRODUCTION

print(f"loadavg {os.getloadavg()}")
for load in LOADS:
    med = {arm: statistics.median(ts)
           for arm, ts in results[load].items()}
    print(f"{load}: pre {med['pre']:.6f}s "
          f"post {med['post']:.6f}s "
          f"ratio {med['pre'] / med['post']:.3f}x "
          f"production {med['production']:.6f}s")
print("env bit-identical across arms every round: OK")
