#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1079 bench: single-output sort of 1M uniform doubles.

Exact step-1076 competitor workload
(notes/bench/competitor2026-12-29h.py): Taraz arm
``w=sort(v);`` with v a 1x1,000,000 uniform row (parse
outside the timed run, as in the h script), NumPy arm
``np.sort(VEC)`` on the same data. Same script, same
input, interleaved in one process: the pre arm seats the
captured predecessor _call_named
(mr._speed1079_originals), the post arm seats the
ext_speed1079 wrapper (mr._speed1079_patched), swapping
the one method on the class between arms. CPU time
(process_time), median of 9 rounds, arm order rotated per
round. The full sorted array is asserted identical
between the Taraz arms and the NumPy arm every round, and
the input is asserted unmutated. Run from the repo root.
"""
import statistics
import time

import numpy as np

import mr

PREV = mr._speed1079_originals
POST = mr._speed1079_patched
ROUNDS = 9

rng = np.random.default_rng(20261229)
VEC = rng.random(1_000_000)

it = mr.Interpreter()
# warmup: lazy ext loading (the compat sort chain) and both
# arms' code paths must not land inside a timed arm
it.env["v"] = rng.random((1, 5000))
for seat in (PREV, POST):
    mr.Interpreter._call_named = seat["_call_named"]
    it.run(mr.parse_source("w=sort(v);"))
AST = mr.parse_source("w=sort(v);")


def taraz(seat):
    mr.Interpreter._call_named = seat["_call_named"]
    it.env["v"] = VEC.reshape(1, -1).copy()
    t0 = time.process_time()
    it.run(AST)
    dt = time.process_time() - t0
    return dt, np.asarray(it.env["w"]).ravel().copy()


def numpy_arm():
    t0 = time.process_time()
    w = np.sort(VEC)
    return time.process_time() - t0, w


ARMS = {
    "pre": lambda: taraz(PREV),
    "post": lambda: taraz(POST),
    "numpy": numpy_arm,
}

load_start = _os.getloadavg()
names = list(ARMS)
cpu = {a: [] for a in names}
ref = None
for r in range(ROUNDS):
    order = names[r % len(names):] + names[:r % len(names)]
    for a in order:
        dt, w = ARMS[a]()
        cpu[a].append(dt)
        if ref is None:
            ref = w
        assert np.array_equal(w, ref), a
        assert w[0] == ref[0] and w[-1] == ref[-1], a
mr.Interpreter._call_named = POST["_call_named"]
chk = VEC.copy()
it.env["v"] = chk.reshape(1, -1)
it.run(AST)
assert np.array_equal(chk, VEC), "input mutated"

med = {a: statistics.median(cpu[a]) for a in names}
print("loadavg", load_start, "->", _os.getloadavg())
for a in names:
    print(a, "cpu_median", round(med[a], 6),
          "all", [round(x, 4) for x in cpu[a]])
print("post/pre", round(med["post"] / med["pre"], 4),
      "pre/numpy", round(med["pre"] / med["numpy"], 2),
      "post/numpy", round(med["post"] / med["numpy"], 3))
print("checksum: full 1M sorted array identical between "
      "pre, post and numpy arms; input unmutated")
