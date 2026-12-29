#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1074 bench: string accumulation loop, closed form.

Exact step-1065 competitor workload
(notes/bench/competitor2026-12-29g.py): Taraz arm
``s=''; for i=1:10000; s=[s 'x']; end; u=upper(s);
p=strfind(u,'XXXX');`` (parse outside the timed run, as in
the g script), Python arm the g script's own native
equivalent (``s += 'x'`` loop, upper, first find; its
checksum derives the match count as len-3). Same script,
same inputs, interleaved in one process: the pre arm seats
the captured predecessor _exec_for
(mr._speed1074_originals), the post arm seats the
ext_speed1074 wrapper (mr._speed1074_patched), swapping the
one method on the class between arms. CPU time
(process_time), median of 9 rounds, arm order rotated per
round. The g checksum (len(u), first match, match count) is
asserted per arm, and s/u/p are asserted identical between
the Taraz arms every round. Run from the repo root.
"""
import statistics
import time

import numpy as np

import mr

PREV = mr._speed1074_originals
POST = mr._speed1074_patched
ROUNDS = 9

it = mr.Interpreter()
# warmup: lazy ext loading must not land inside a timed arm
it.run(mr.parse_source("s=''; for i=1:3; s=[s 'x']; end;"))
AST = mr.parse_source(
    "s=''; for i=1:10000; s=[s 'x']; end;"
    "u=upper(s); p=strfind(u,'XXXX');")


def taraz(seat):
    mr.Interpreter._exec_for = seat["_exec_for"]
    t0 = time.process_time()
    it.run(AST)
    dt = time.process_time() - t0
    p = np.asarray(it.env["p"], dtype=float).ravel()
    chk = (len(it.env["u"]), float(p[0]), len(p))
    return dt, chk, (it.env["s"], it.env["u"], p.copy())


def python_arm():
    t0 = time.process_time()
    s = ""
    for _ in range(10000):
        s += "x"
    u = s.upper()
    pos = u.find("XXXX")
    dt = time.process_time() - t0
    return dt, (len(u), float(pos + 1), len(u) - 3), None


ARMS = {
    "pre": lambda: taraz(PREV),
    "post": lambda: taraz(POST),
    "python": python_arm,
}

load_start = _os.getloadavg()
names = list(ARMS)
cpu = {a: [] for a in names}
ref = None
for r in range(ROUNDS):
    order = names[r % len(names):] + names[:r % len(names)]
    for a in order:
        dt, chk, vals = ARMS[a]()
        cpu[a].append(dt)
        assert chk == (10000, 1.0, 9997), (a, chk)
        if vals is not None:
            if ref is None:
                ref = vals
            assert vals[0] == ref[0] and vals[1] == ref[1] \
                and np.array_equal(vals[2], ref[2]), a
mr.Interpreter._exec_for = POST["_exec_for"]

med = {a: statistics.median(cpu[a]) for a in names}
print("loadavg", load_start, "->", _os.getloadavg())
for a in names:
    print(a, "cpu_median", round(med[a], 6),
          "all", [round(x, 4) for x in cpu[a]])
print("post/pre", round(med["post"] / med["pre"], 4),
      "pre/python", round(med["pre"] / med["python"], 2),
      "post/python", round(med["post"] / med["python"], 3))
print("checksum (10000, 1.0, 9997); s/u/p identical "
      "between Taraz arms")
