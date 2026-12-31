#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1289 (speed lane) bench: scalar accumulation
loop s=s+st(i).x over an indexed struct field, taken
whole at the _exec seat.

Fixed scripts, identical pre/post, interleaved arms in
one process (pre / post / post-A/A), process_time,
medians, gc.collect() outside the timing before each
arm. The pre arm clears mr._speed1289_enabled (the
wrapper delegates whole: the full current stack plus
one flag check); the A/A arm repeats the post arm. A
build-only arm in the same session gives the per-read
increment (build+read minus build-only, over 2000
reads) the way competitor1288 measured ~4.3 us/read.
Controls (s=s+i loop, vector index loop, abs loop)
must not regress. Checksums must agree across arms.
"""
import gc
import os
import statistics
import time

import numpy as np

import mr

mr.run_source("x=1;")  # ext load, outside timing
ENABLED = mr._speed1289_enabled

FORMS = {
    "struct()": (
        "for i=1:2000, st(i)=struct('x',i,'y',2*i); end; ",
        "s=0; for i=1:2000, s=s+st(i).x; end"),
    "pure": (
        "for i=1:2000, st(i).x=i; st(i).y=2*i; end; ",
        "s=0; for i=1:2000, s=s+st(i).x; end"),
    "sin": (
        "for i=1:2000, st(i).x=sin(i); st(i).y=2*i; end; ",
        "s=0; for i=1:2000, s=s+st(i).x; end"),
}
CONTROLS = {
    "s=s+i loop": "s=0; for i=1:2000, s=s+i; end",
    "vec index loop":
        "v=1:2000; s=0; for i=1:2000, s=s+v(i); end",
    "abs loop": "x=randn(1,16); for k=1:2000, y=abs(x); end",
}


def checksum(src):
    env = mr.run_source(src).env
    return float(np.asarray(env["s"]).ravel()[0])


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


def main():
    print("load", os.getloadavg())
    for name, (build, loop) in FORMS.items():
        src = build + loop
        sums = []
        for flag in (False, True):
            ENABLED[0] = flag
            sums.append(checksum(src))
        assert sums[0] == sums[1], (name, sums)
        r = interleaved({
            "pre": (src, False),
            "post": (src, True),
            "post_A2": (src, True),
            "build_only": (build, True),
        })
        pre_read = (r["pre"] - r["build_only"]) / 2000
        post_read = (r["post"] - r["build_only"]) / 2000
        print(f"{name:10s} checksum {sums[0]}\n"
              f"  pre      {r['pre']*1e6:9.0f} us  "
              f"increment {pre_read*1e6:.2f} us/read\n"
              f"  post     {r['post']*1e6:9.0f} us  "
              f"increment {post_read*1e6:.2f} us/read\n"
              f"  post A/A {r['post_A2']*1e6:9.0f} us  "
              f"A/A ratio {r['post_A2']/r['post']:.3f}\n"
              f"  build-only {r['build_only']*1e6:7.0f} us  "
              f"speedup {r['pre']/r['post']:.1f}x total, "
              f"{pre_read/post_read:.1f}x per-read "
              f"increment")
    for name, src in CONTROLS.items():
        r = interleaved({
            "pre": (src, False),
            "post": (src, True),
            "post_A2": (src, True),
        })
        print(f"control {name:16s} pre {r['pre']*1e6:8.0f} us "
              f"post {r['post']*1e6:8.0f} us "
              f"A/A {r['post_A2']*1e6:8.0f} us "
              f"post/pre {r['post']/r['pre']:.3f}")
    print("load", os.getloadavg())


if __name__ == "__main__":
    main()
