#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1292 (speed lane) bench: single-argument reduction
dispatch y=name(x), name in sum/mean/prod/min/max, exact
2-D float64 variable, taken at the _exec seat above step
1289.

Fixed scripts, identical pre/post, interleaved arms in
one process (pre / post / post-A/A), process_time,
medians, gc.collect() outside the timing before each
arm. The pre arm clears mr._speed1292_enabled (the
wrapper delegates whole: the full current stack plus
one flag check); the A/A arm repeats the post arm.
Controls (abs loop, fft loop, scalar struct-field
accumulation, s=s+i loop) must not regress. Checksums
(the reduced value, and the loop-end state for controls)
must agree across arms. A size sweep checks the taken
caps (min/max axis 1024) and the delegate
side just past them for regressions.
"""
import gc
import os
import statistics
import time

import numpy as np

import mr

mr.run_source("x=1;")  # ext load, outside timing
ENABLED = mr._speed1292_enabled

NAMES = ("prod", "min", "max", "mean", "sum")
FORMS = {}
for _n in NAMES:
    FORMS[f"{_n} row16"] = (
        "x=[3 -1 4 1 5 -9 2 6 5 3 5 8 -9 7 9 3]; "
        f"for k=1:2000, y={_n}(x); end")
    FORMS[f"{_n} mat4x4"] = (
        "x=[3 -1 4 1; 5 -9 2 6; 5 3 5 8; -9 7 9 3]; "
        f"for k=1:2000, y={_n}(x); end")
CONTROLS = {
    "abs loop": "x=sin(1:16); for k=1:2000, y=abs(x); end",
    "fft loop": "x=sin(1:16); for k=1:2000, y=fft(x); end",
    "struct accum": (
        "for i=1:2000, st(i).x=i; end; "
        "s=0; for i=1:2000, s=s+st(i).x; end"),
    "s=s+i loop": "s=0; for i=1:2000, s=s+i; end",
}
SWEEP = {
    "max row256":
        "x=sin(1:256); for k=1:2000, y=max(x); end",
    "max row1024 (cap)":
        "x=sin(1:1024); for k=1:2000, y=max(x); end",
    "max row2048 (delegate)":
        "x=sin(1:2048); for k=1:2000, y=max(x); end",
    "max mat64x64 (cap)":
        "x=reshape(sin(1:4096),64,64); "
        "for k=1:200, y=max(x); end",
    "prod row512 (cap)":
        "x=1+sin(1:512)/10; for k=1:2000, y=prod(x); end",
    "prod row1024 (blocks)":
        "x=1+sin(1:1024)/10; for k=1:2000, y=prod(x); end",
    "sum row4096":
        "x=sin(1:4096); for k=1:200, y=sum(x); end",
}


def checksum(src):
    env = mr.run_source(src).env
    key = "y" if "y" in env else "s"
    return np.asarray(env[key], dtype=float).tobytes()


def interleaved(arms, rounds=15):
    """arms: name -> (src, flag). Returns medians."""
    for src, flag in arms.values():
        ENABLED[0] = flag
        mr.run_source(src)  # warm
    res = {k: [] for k in arms}
    for _ in range(rounds):
        for k, (src, flag) in arms.items():
            ENABLED[0] = flag
            gc.collect()
            t0 = time.process_time()
            mr.run_source(src)
            res[k].append(time.process_time() - t0)
    ENABLED[0] = True
    return {k: statistics.median(v) for k, v in res.items()}


def report(label, src, per):
    sums = []
    for flag in (False, True):
        ENABLED[0] = flag
        sums.append(checksum(src))
    assert sums[0] == sums[1], (label, sums)
    r = interleaved({
        "pre": (src, False),
        "post": (src, True),
        "post_A2": (src, True),
    })
    print(f"{label:24s} pre {r['pre']/per*1e6:8.2f} us/call  "
          f"post {r['post']/per*1e6:8.2f}  "
          f"A/A {r['post_A2']/per*1e6:8.2f}  "
          f"speedup {r['pre']/r['post']:.2f}x  "
          f"A/A ratio {r['post_A2']/r['post']:.3f}  "
          f"checksum {sums[0].hex()[:24]}")


def main():
    print("load", os.getloadavg())
    for label, src in FORMS.items():
        report(label, src, 2000)
    for label, src in SWEEP.items():
        report(label, src, 200 if "k=1:200," in src else 2000)
    for label, src in CONTROLS.items():
        report("control " + label, src, 2000)
    print("load", os.getloadavg())


if __name__ == "__main__":
    main()
