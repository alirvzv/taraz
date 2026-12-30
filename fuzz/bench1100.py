#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1100 bench: hot-loop codegen (indexed loop + complex).

Primary workload is the largest measured competitor gap
(notes/COMPETITOR-REMEASURE-2026-12-30a-fa.md): the indexed
accumulation ``s=0; for i=1:1000000; s=s+a(i); end`` over
integer-valued a (exact checksum), 0.12843 s CPU, 119.0x
Julia 1.13.6 and 3.15x the native Python loop same-session.
Profile this step: the generated Python spent most of its
128 ns/iteration outside the read -- assigning the loop
variable scalar ``v_i = _a0 + _s0*_k0`` and the unsimplified
offset ``(0 + 1*_k0)`` every iteration, plus memoryview
indexing. Same script, same inputs, interleaved in one
process: the pre arm seats mr._JIT_FAST_CODEGEN=False (the
pre-1100 codegen: per-iteration v_i, unsimplified offsets,
memoryview marshal, complex rejected to the interpreter),
the post arm seats True; only the flag toggles, and it is
checked at compile/marshal time, never per iteration.
Secondary workloads: counter loop ``s=s+i`` 1M (increment
form), complex-array accumulation ``s=s+ac(i)`` 100k and
complex-scalar accumulation ``s=0i; s=s+a100(i)`` 100k (both
interpreter-bound pre, ~19 s/1M in the step-1095 map).
Control workload the flag cannot touch: ``C=A*B`` 500x500
(BLAS, no loop) under both seats, must stay ~1.0. A native
Python list loop over the same a is timed for context.
Parse/setup outside the timed run, CPU time
(process_time), median of 7 rounds (5 for the complex
arms, whose pre arm is the interpreter), arm order rotated
per round, outputs asserted bit-identical between seats
every round. Octave/Julia are not on this machine and are
not measured here.
"""
import statistics
import time

import numpy as np

import mr

rng = np.random.default_rng(20261230)
A = np.floor(rng.random(1_000_000) * 1000).reshape(1, -1)
AC = (A[:, :100_000] + 0.5j)
A100 = A[:, :100_000].copy()
M1 = rng.random((500, 500))
M2 = rng.random((500, 500))

it = mr.Interpreter()
it.env["a"] = A.copy()
it.env["ac"] = AC.copy()
it.env["a100"] = A100.copy()
it.env["M1"] = M1.copy()
it.env["M2"] = M2.copy()
# warmup both seats: lazy ext loading and first compiles must
# not land inside a timed arm
for fast in (False, True):
    mr._JIT_FAST_CODEGEN = fast
    it.run(mr.parse_source(
        "s=0; for i=1:3000; s=s+a(i); end;"
        "s=0; for i=1:3000; s=s+i; end;"
        "s=0; for i=1:100; s=s+ac(i); end;"
        "s=0i; for i=1:100; s=s+a100(i); end; C=M1*M2;"))
mr._JIT_FAST_CODEGEN = True

WORKLOADS = [
    ("primary indexed accum 1M",
     "s=0; for i=1:1000000; s=s+a(i); end", "s", 7),
    ("counter accum 1M",
     "s=0; for i=1:1000000; s=s+i; end", "s", 7),
    ("complex array accum 100k",
     "s=0; for i=1:100000; s=s+ac(i); end", "s", 5),
    ("complex scalar accum 100k",
     "s=0i; for i=1:100000; s=s+a100(i); end", "s", 5),
    ("control matmul 500x500",
     "C=M1*M2;", "C", 7),
]


def run_arm(ast, fast, key):
    mr._JIT_FAST_CODEGEN = fast
    t0 = time.process_time()
    it.run(ast)
    dt = time.process_time() - t0
    out = it.env[key]
    return dt, out.copy() if type(out) is np.ndarray else out


def bench(label, src, key, rounds):
    ast = mr.parse_source(src)
    times = {False: [], True: []}
    for r in range(rounds):
        outs = {}
        for fast in (r % 2 == 0, r % 2 != 0):
            dt, out = run_arm(ast, fast, key)
            times[fast].append(dt)
            outs[fast] = out
        pre, post = outs[False], outs[True]
        assert pre.shape == post.shape \
            and pre.dtype == post.dtype \
            and pre.tobytes() == post.tobytes(), label
    mr._JIT_FAST_CODEGEN = True
    pre = statistics.median(times[False])
    post = statistics.median(times[True])
    print(f"{label}: pre {pre:.4f}s "
          f"[{min(times[False]):.4f}..{max(times[False]):.4f}]"
          f" post {post:.4f}s "
          f"[{min(times[True]):.4f}..{max(times[True]):.4f}]"
          f" ratio {pre / post:.2f}x")
    return pre, post


if __name__ == "__main__":
    for label, src, key, rounds in WORKLOADS:
        bench(label, src, key, rounds)
    # Context, interleaved with the primary post arm so load
    # drift hits both: native Python list-index loop, same a.
    lst = A.ravel().tolist()
    ast = mr.parse_source(WORKLOADS[0][1])
    taraz_ts, python_ts = [], []
    for r in range(7):
        arms = ("taraz", "python") if r % 2 == 0 \
            else ("python", "taraz")
        for arm in arms:
            if arm == "taraz":
                dt, _out = run_arm(ast, True, "s")
                taraz_ts.append(dt)
            else:
                s = 0.0
                t0 = time.process_time()
                for i in range(1_000_000):
                    s = s + lst[i]
                python_ts.append(time.process_time() - t0)
    mr._JIT_FAST_CODEGEN = True
    print(f"context interleaved: taraz post "
          f"{statistics.median(taraz_ts):.4f}s, python list "
          f"loop {statistics.median(python_ts):.4f}s, ratio "
          f"{statistics.median(taraz_ts) / statistics.median(python_ts):.2f}x")
