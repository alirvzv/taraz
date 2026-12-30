#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1186 bench: plain-names clear without a fresh
Interpreter construction (ext_speed1186).

Primary workload is the struct-build bench form verbatim
(clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; end;),
as in bench1167/bench1172/bench1179. Profiling after
step 1179 found `clear st` itself ~0.30 ms of the
~1.77 ms whole, ~0.18 ms of it the Interpreter()
construction core _clear_names performs on every clear
only to read back the nine constant arrays. This step
caches that template (copied per restore) and skips the
root scan when no candidate can be destroyed; the
struct build itself is untouched, which the struct-alone
control (st popped outside the timed region) proves.
Clear-alone, n=20000, a general-rhs build, a pow build
(delegates in the for layer), and the indexed-loop
control run beside it.

Same script, same inputs, interleaved in one process
with rotated arm order: pre seats
mr._speed1186_originals (the captured _clear_names
predecessor -- exactly the behaviour before this step),
post seats mr._speed1186_patched, production reseats
_clear_names as loaded. CPU time (process_time), median
of 31 rounds, gc.collect() before each arm outside the
timed region; the whole environment (keys, shapes,
dtypes, raw bytes, struct fields and element bytes) is
asserted bit-identical across arms every round.
"""
import gc
import os
import statistics
import time

import mr

ORIGINALS = mr._speed1186_originals
PATCHED = mr._speed1186_patched
PRODUCTION = mr.Interpreter._clear_names
ROUNDS = 31

it = mr.Interpreter()

LOADS = {
    "struct build n=2000": (
        "clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; end;"),
    "struct build n=20000": (
        "clear st; for i=1:20000; st(i).x=i; st(i).y=2*i; end;"),
    "clear st alone": "clear st;",
    "struct alone n=2000 (control)": (
        "for i=1:2000; st(i).x=i; st(i).y=2*i; end;"),
    "struct build rhs n=2000": (
        "clear st; for i=1:2000; st(i).x=i*1.5+2;"
        " st(i).y=i/3; end;"),
    "control indexed loop n=20000": (
        "s=0; for i=1:20000; s=s+i; end;"),
}
ASTS = {load: mr.parse_source(src) for load, src in LOADS.items()}
ARMS = {"pre": ORIGINALS["_clear_names"],
        "post": PATCHED["_clear_names"],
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
    if load.startswith("struct alone"):
        it.env.pop("st", None)
    elif load.startswith("clear"):
        it.run(ASTS["struct alone n=2000 (control)"])


# warmup: every load under every arm (builds the cached
# constants template, JIT caches, hook verdicts)
for load in LOADS:
    for arm in ARMS.values():
        mr.Interpreter._clear_names = arm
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
            mr.Interpreter._clear_names = ARMS[arm]
            setup(load)
            gc.collect()
            t0 = time.process_time()
            it.run(ASTS[load])
            results[load][arm].append(time.process_time() - t0)
            snaps[arm] = snapshot()
        assert snaps["pre"] == snaps["post"] == \
            snaps["production"], f"env mismatch: {load}"
mr.Interpreter._clear_names = PRODUCTION

print(f"loadavg {os.getloadavg()}")
for load in LOADS:
    med = {arm: statistics.median(ts)
           for arm, ts in results[load].items()}
    print(f"{load}: pre {med['pre']:.6f}s "
          f"post {med['post']:.6f}s "
          f"ratio {med['pre'] / med['post']:.3f}x "
          f"production {med['production']:.6f}s")
print("env bit-identical across arms every round: OK")
