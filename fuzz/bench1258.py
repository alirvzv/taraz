#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1258 (speed lane) bench: fast dispatch for
length/numel/fieldnames/isfield/sum in the struct
shape/read arms, above the eval_call wrapper chain.

Fixed scripts, identical pre/post, interleaved arms in
one process, process_time, medians, gc.collect() outside
the timing before each arm so neither arm pays the
other's garbage. The pre arm clears
mr._speed1258_enabled (the wrapper delegates whole: the
full pre-step eval_call/call_named stack per call, plus
one flag check); the post arm sets it. Toggling the flag
rather than Interpreter.eval_call keeps the wrapper
layers seated above step 1258 in both arms. Arms
(n=2000):

- struct()+readall: build, then s=sum([st.x])+
  sum([st.y]) -- the competitor readall arm.
- struct()+readall+length: build, then
  out=[length(st) sum([st.x]) sum([st.y])].
- struct()+shape: build, then numel/fieldnames/isfield.
- loop dispatch: build, then 200 iterations of
  length+fieldnames+sum([st.x]) -- dispatch amplified.
- struct() / sin / bench-pure builds -- unchanged
  controls; construction is untouched by this step and
  must not regress.

Checksums must agree across arms.
"""
import gc
import statistics
import time

import numpy as np

import mr

FORMS = {
    "struct()+readall":
        "for i=1:2000, st(i)=struct('x',i,'y',2*i); end; "
        "s=sum([st.x])+sum([st.y]);",
    "struct()+readall+length":
        "for i=1:2000, st(i)=struct('x',i,'y',2*i); end; "
        "out=[length(st) sum([st.x]) sum([st.y])];",
    "struct()+shape":
        "for i=1:2000, st(i)=struct('x',i,'y',2*i); end; "
        "n=numel(st); f=fieldnames(st); b=isfield(st,'x');",
    "loop dispatch":
        "for i=1:2000, st(i)=struct('x',i,'y',2*i); end; "
        "for k=1:200, n=length(st); f=fieldnames(st); "
        "s=sum([st.x]); end",
    "struct()":
        "for i=1:2000, st(i)=struct('x',i,'y',2*i); end",
    "sin":
        "for i=1:2000, st(i).x=sin(i); st(i).y=2*i; end",
    "bench-pure":
        "for i=1:2000, st(i).x=i; st(i).y=2*i; end",
}


def checksum(src):
    env = mr.run_source(
        src + "; out=[length(st) st(1).x st(2000).y "
              "sum([st.x])+sum([st.y])];").env
    return [float(v) for v in np.asarray(env["out"]).ravel()]


def main():
    mr.run_source("x=1;")  # ext load, outside timing
    for src in FORMS.values():  # warm every form once
        mr.run_source(src)
    enabled = mr._speed1258_enabled
    for name, src in FORMS.items():
        sums = []
        for flag in (False, True):
            enabled[0] = flag
            sums.append(checksum(src))
        assert sums[0] == sums[1], (name, sums)
        reps = 60 if "loop" not in name else 21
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
        print(f"{name:24s} checksum {sums[0]}\n"
              f"  pre  median {pre_med * 1e6:10.0f} us "
              f"min {min(pre) * 1e6:10.0f} us\n"
              f"  post median {post_med * 1e6:10.0f} us "
              f"min {min(post) * 1e6:10.0f} us\n"
              f"  speedup {pre_med / post_med:.2f}x")
    enabled[0] = True


if __name__ == "__main__":
    main()
