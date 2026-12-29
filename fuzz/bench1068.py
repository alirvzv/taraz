#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1068 bench: sortrows 100000x3 via np.lexsort delegation.

Exact step-1065 competitor workload (notes/bench/
competitor2026-12-29g.py): ROWS drawn from
default_rng(20261229) after the three sort DATA draws, Taraz
arm ``B=sortrows(A);`` with A a fresh copy of ROWS (copy and
parse outside the timed run, as in the g script), NumPy arm
``ROWS[np.lexsort((ROWS[:,2], ROWS[:,1], ROWS[:,0]))]``.
Same script, same inputs, interleaved in one process: the
pre arm seats the captured predecessor
(mr._speed1068_originals), the post arm seats the
ext_speed1068 wrapper (mr._speed1068_patched), swapping the
one BUILTINS entry between arms; the NumPy lexsort arm is
the competitor reference. CPU time (process_time), median
of 9 rounds, arm order rotated per round. The g checksum
(first/last of column 1, ascending) is asserted per arm,
and the full B is asserted bit-identical across all three
arms every round. Run from the repo root.
"""
import statistics
import time

import numpy as np

import mr

PREV = mr._speed1068_originals
POST = mr._speed1068_patched
ROUNDS = 9

rng = np.random.default_rng(20261229)
for n in (10_000, 100_000, 1_000_000):  # g script's DATA draws
    rng.random(n)
ROWS = rng.random((100_000, 3))

it = mr.Interpreter()
# warmup: lazy ext loading must not land inside a timed arm
it.run(mr.parse_source("B=sortrows([2 1;1 2]);"))
AST = mr.parse_source("B=sortrows(A);")


def taraz(seat):
    mr.BUILTINS["sortrows"] = seat["sortrows"]
    it.env["A"] = ROWS.copy()
    t0 = time.process_time()
    it.run(AST)
    dt = time.process_time() - t0
    return dt, np.asarray(it.env["B"], dtype=float)


def numpy_arm():
    t0 = time.process_time()
    idx = np.lexsort((ROWS[:, 2], ROWS[:, 1], ROWS[:, 0]))
    B = ROWS[idx]
    return time.process_time() - t0, B


ARMS = {
    "pre": lambda: taraz(PREV),
    "post": lambda: taraz(POST),
    "numpy_lexsort": numpy_arm,
}

load_start = _os.getloadavg()
names = list(ARMS)
cpu = {a: [] for a in names}
ref_B = None
for r in range(ROUNDS):
    order = names[r % len(names):] + names[:r % len(names)]
    for a in order:
        dt, B = ARMS[a]()
        cpu[a].append(dt)
        chk = (float(B[0, 0]), float(B[-1, 0]),
               bool(np.all(np.diff(B[:, 0]) >= 0)))
        assert chk[2], (a, chk)
        if ref_B is None:
            ref_B = B.copy()
            ref_chk = chk
        assert chk == ref_chk, (a, chk, ref_chk)
        assert np.array_equal(B, ref_B), a
mr.BUILTINS["sortrows"] = POST["sortrows"]

med = {a: statistics.median(cpu[a]) for a in names}
print("loadavg", load_start, "->", _os.getloadavg())
for a in names:
    print(a, "cpu_median", round(med[a], 6),
          "all", [round(x, 4) for x in cpu[a]])
print("post/pre", round(med["post"] / med["pre"], 4),
      "pre/numpy", round(med["pre"] / med["numpy_lexsort"], 2),
      "post/numpy", round(med["post"] / med["numpy_lexsort"], 3))
print("checksum", ref_chk, "B bit-identical across arms")
