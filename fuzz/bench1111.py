#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1111 bench: cell assignment/read in hot loops.

Primary workloads are the largest measured competitor gap
(notes/COMPETITOR-REMEASURE-2026-12-30b-fa.md, bench1108 cell
arms verbatim): cell construction ``c=cell(1,2000); for
i=1:2000; c{i}=i; end`` at 0.012173 s CPU (248.0x Julia,
69.8x NumPy object) and cell read ``s=0; for i=1:2000;
s=s+c{i}; end`` at 0.006704 s (96.8x Julia). Both loops sit
below the JIT threshold (2048) and the JIT subset excluded
cells entirely, so both ran interpreted at ~6.1 and ~3.4
us/iteration.

Same script, same inputs, interleaved in one process: the
pre arm seats mr._JIT_CELL=False (cells rejected by the JIT
subset, threshold unchanged -- the pre-1111 behaviour), the
post arm seats True; only the flag toggles, checked at
compile/marshal/threshold time, never per iteration.
Secondary workloads: the same build/read at n=20000 (above
the old threshold, so the subset extension alone is what
fires there). Control workload the flag cannot touch: the
indexed numeric loop ``s=s+a(i)`` 200k under both seats,
must stay ~1.0. Parse/setup outside the timed run (the
cell(1,n) allocation is inside the build arm, exactly as
bench1108 timed it; the read arm's cell is built outside),
CPU time (process_time), median of 9 rounds, arm order
rotated each round, outputs asserted bit-identical between
arms every round (build: every element value; read: exact
sum; control: exact sum). gc.collect() runs before each
timed arm (outside it, both arms) so one arm's tracked-object
debt is not charged to the next.
"""
import gc
import statistics
import time

import numpy as np

import mr

ROUNDS = 9
it = mr.Interpreter()
# warm every path once (ext registration, allocator, BLAS-free)
it.run(mr.parse_source(
    "c=cell(1,10); for i=1:10; c{i}=i; end; s=0;"
    "for i=1:10; s=s+c{i}; end; a=ones(1,100); s2=0;"
    "for i=1:100; s2=s2+a(i); end;"))

A200K = np.floor(np.random.default_rng(20261230).random(200_000)
                 * 1000).reshape(1, -1)


def timed(fn):
    c0 = time.process_time()
    out = fn()
    return time.process_time() - c0, out


def cell_build(n):
    ast = mr.parse_source(
        f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;")

    def run():
        it.run(ast)
        return it.env["c"]
    return run


def verify_build(c, n):
    # outside the timed arm, as bench1108 read its checksum back
    assert c.shape == (1, n)
    vals = [float(v[0, 0]) for v in c.data[0]]
    assert vals == [float(i) for i in range(1, n + 1)]
    return f"{n},{vals[0]:.0f},{vals[-1]:.0f}"


def cell_read(n):
    it.run(mr.parse_source(
        f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;"))
    ast = mr.parse_source(f"s=0; for i=1:{n}; s=s+c{{i}}; end;")

    def run():
        it.run(ast)
        return f"{int(float(np.asarray(it.env['s']).ravel()[0]))}"
    return run


def control_loop():
    it.env["a"] = A200K.copy()
    ast = mr.parse_source("s=0; for i=1:200000; s=s+a(i); end;")

    def run():
        it.run(ast)
        return f"{int(float(np.asarray(it.env['s']).ravel()[0]))}"
    return run


WORKLOADS = {
    "cell_build2000": cell_build(2000),
    "cell_read2000": cell_read(2000),
    "cell_build20000": cell_build(20000),
    "cell_read20000": cell_read(20000),
    "control_loop200k": control_loop(),
}

cpu = {w: {"pre": [], "post": []} for w in WORKLOADS}
chks = {w: {} for w in WORKLOADS}
for r in range(ROUNDS):
    arms = ["pre", "post"] if r % 2 == 0 else ["post", "pre"]
    for arm in arms:
        mr._JIT_CELL = arm == "post"
        for w, fn in WORKLOADS.items():
            gc.collect()
            t, out = timed(fn)
            chk = verify_build(out, 2000 if w.endswith("2000")
                               else 20000) \
                if w.startswith("cell_build") else out
            cpu[w][arm].append(t)
            if arm in chks[w]:
                assert chks[w][arm] == chk, (w, arm, chk)
            chks[w][arm] = chk
    print(f"round {r + 1}/{ROUNDS} loadavg={_os.getloadavg()[0]:.2f}",
          flush=True)
mr._JIT_CELL = True

for w in WORKLOADS:
    assert chks[w]["pre"] == chks[w]["post"], (w, chks[w])
    pre = statistics.median(cpu[w]["pre"])
    post = statistics.median(cpu[w]["post"])
    print(f"{w} chk={chks[w]['pre']} pre={pre:.6f}s "
          f"post={post:.6f}s speedup={pre / post:.2f}x "
          f"pre_all={[round(x, 6) for x in cpu[w]['pre']]} "
          f"post_all={[round(x, 6) for x in cpu[w]['post']]}")
print("loadavg", _os.getloadavg())
