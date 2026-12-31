#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1272 (speed lane) bench: scalar struct element
and field reads (st(i), st(i).x, st(i,j).x) answered
directly from the lazy column or plain grid, above the
eval wrapper chain.

Fixed scripts, identical pre/post, interleaved arms in
one process, process_time, medians, gc.collect() outside
the timing before each arm so neither arm pays the
other's garbage. The pre arm clears
mr._speed1272_enabled (the wrapper delegates whole: the
full current-HEAD stack plus one flag check); the post
arm sets it. Arms (n=2000):

- scalar loop: build, then s=s+st(i).x over all i --
  the headline read path.
- scalar loop pure / sin: same loop over the pure and
  impure build forms.
- element loop: build, then a=st(i); s=s+a.x.
- two-index loop: build, then s=s+st(1,i).x.
- fixed index: build, then 2000 reads of st(1).x.
- build+readall / build struct() / sin build /
  sum(v) / length loop / vec index loop / sin loop --
  unchanged controls; construction, the readall arm,
  variable indexing and plain call dispatch are
  untouched by this step and must not regress.

Checksums must agree across arms.
"""
import gc
import statistics
import time

import numpy as np

import mr

BUILD = "for i=1:2000, st(i)=struct('x',i,'y',2*i); end; "
FORMS = {
    "scalar loop":
        BUILD + "s=0; for i=1:2000, s=s+st(i).x; end",
    "scalar loop pure":
        "for i=1:2000, st(i).x=i; st(i).y=2*i; end; "
        "s=0; for i=1:2000, s=s+st(i).x; end",
    "scalar loop sin":
        "for i=1:2000, st(i).x=sin(i); st(i).y=2*i; "
        "end; s=0; for i=1:2000, s=s+st(i).x; end",
    "element loop":
        BUILD + "s=0; for i=1:2000, a=st(i); "
                "s=s+a.x; end",
    "two-index loop":
        BUILD + "s=0; for i=1:2000, s=s+st(1,i).x; end",
    "fixed index":
        BUILD + "s=0; for k=1:2000, s=s+st(1).x; end",
    "build+readall":
        BUILD + "out=[length(st) sum([st.x]) "
                "sum([st.y])];",
    "struct()":
        "for i=1:2000, st(i)=struct('x',i,'y',2*i); end",
    "sin build":
        "for i=1:2000, st(i).x=sin(i); st(i).y=2*i; end",
    "sum(v)":
        "v=1:2000; for k=1:200, s=sum(v); end",
    "length loop":
        BUILD + "for k=1:200, n=length(st); end",
    "vec index loop":
        "v=1:2000; s=0; for i=1:2000, s=s+v(i); end",
    "sin loop":
        "s=0; for k=1:2000, s=s+sin(k); end",
}


def checksum(src):
    env = mr.run_source(src).env
    if "out" in env:
        return [float(v) for v in
                np.asarray(env["out"]).ravel()]
    if "s" in env:
        return [float(np.asarray(env["s"]).ravel()[0])]
    if "n" in env:
        return [float(np.asarray(env["n"]).ravel()[0])]
    env = mr.run_source(
        src + "; out=[length(st) st(1).x st(2000).y "
              "sum([st.x])+sum([st.y])];").env
    return [float(v) for v in np.asarray(env["out"]).ravel()]


def main():
    mr.run_source("x=1;")  # ext load, outside timing
    for src in FORMS.values():  # warm every form once
        mr.run_source(src)
    enabled = mr._speed1272_enabled
    for name, src in FORMS.items():
        sums = []
        for flag in (False, True):
            enabled[0] = flag
            sums.append(checksum(src))
        assert sums[0] == sums[1], (name, sums)
        reps = 21 if "loop" in name or "index" in name \
            or "sum(v)" in name else 60
        pre, post = [], []
        for _ in range(reps):  # interleaved, same session
            enabled[0] = False
            gc.collect()
            t0 = time.process_time(); mr.run_source(src)
            pre.append(time.process_time() - t0)
            enabled[0] = True
            gc.collect()
            t0 = time.process_time(); mr.run_source(src)
            post.append(time.process_time() - t0)
        pre_med = statistics.median(pre)
        post_med = statistics.median(post)
        print(f"{name:18s} checksum {sums[0]}\n"
              f"  pre  median {pre_med * 1e6:10.0f} us "
              f"min {min(pre) * 1e6:10.0f} us\n"
              f"  post median {post_med * 1e6:10.0f} us "
              f"min {min(post) * 1e6:10.0f} us\n"
              f"  speedup {pre_med / post_med:.2f}x")
    enabled[0] = True


if __name__ == "__main__":
    main()
