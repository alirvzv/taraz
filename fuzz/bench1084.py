#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1084 bench: dense-hit strfind, vectorised.

Exact step-1065/1074 competitor workload: Taraz arm
``s=''; for i=1:10000; s=[s 'x']; end; u=upper(s);
p=strfind(u,'XXXX');`` (parse outside the timed run, as in
the g script), Python arm the g script's own native
equivalent (``s += 'x'`` loop, upper, first find; its
checksum derives the match count as len-3). Same script,
same inputs, interleaved in one process: the pre arm seats
the captured predecessor _call_named
(mr._speed1084_originals), the post arm seats the
ext_speed1084 wrapper (mr._speed1084_patched), swapping
the one method on the class between arms; only the patch
toggles. A control workload (``w=sort(v);`` on a 200k
uniform vector, reset outside the timed run) runs under
both seats and must stay unchanged (after/before ~1.0).
CPU time (process_time), median of 9 rounds, arm order
rotated per round. The g checksum (len(u), first match,
match count) is asserted per arm, s/u/p are asserted
bit-identical between the Taraz arms every round, and the
control output is asserted identical between seats. Run
from the repo root.
"""
import statistics
import time

import numpy as np

import mr

PREV = mr._speed1084_originals
POST = mr._speed1084_patched
ROUNDS = 9

it = mr.Interpreter()
# warmup: lazy ext loading must not land inside a timed arm
it.run(mr.parse_source(
    "s=''; for i=1:10000; s=[s 'x']; end;"
    "u=upper(s); p=strfind(u,'XXXX');"))
AST = mr.parse_source(
    "s=''; for i=1:10000; s=[s 'x']; end;"
    "u=upper(s); p=strfind(u,'XXXX');")
rng = np.random.default_rng(20261229)
VEC = rng.random(200_000)
CTRL_AST = mr.parse_source("w=sort(v);")
it.env["v"] = VEC.reshape(1, -1).copy()
it.run(CTRL_AST)


def taraz(seat):
    mr.Interpreter._call_named = seat["_call_named"]
    t0 = time.process_time()
    it.run(AST)
    dt = time.process_time() - t0
    p = np.asarray(it.env["p"], dtype=float).ravel()
    chk = (len(it.env["u"]), float(p[0]), len(p))
    return dt, chk, (it.env["s"], it.env["u"],
                     np.asarray(it.env["p"]).copy())


def python_arm():
    t0 = time.process_time()
    s = ""
    for _ in range(10000):
        s += "x"
    u = s.upper()
    pos = u.find("XXXX")
    dt = time.process_time() - t0
    return dt, (len(u), float(pos + 1), len(u) - 3), None


def control(seat):
    mr.Interpreter._call_named = seat["_call_named"]
    it.env["v"] = VEC.reshape(1, -1).copy()
    t0 = time.process_time()
    it.run(CTRL_AST)
    dt = time.process_time() - t0
    return dt, None, np.asarray(it.env["w"]).copy()


ARMS = {
    "pre": lambda: taraz(PREV),
    "post": lambda: taraz(POST),
    "python": python_arm,
    "ctrl_pre": lambda: control(PREV),
    "ctrl_post": lambda: control(POST),
}

load_start = _os.getloadavg()
names = list(ARMS)
cpu = {a: [] for a in names}
ref = None
ctrl_ref = None
for r in range(ROUNDS):
    order = names[r % len(names):] + names[:r % len(names)]
    for a in order:
        dt, chk, vals = ARMS[a]()
        cpu[a].append(dt)
        if chk is not None:
            assert chk == (10000, 1.0, 9997), (a, chk)
        if a in ("pre", "post"):
            if ref is None:
                ref = vals
            assert vals[0] == ref[0] and vals[1] == ref[1] \
                and vals[2].dtype == ref[2].dtype \
                and vals[2].tobytes() == ref[2].tobytes(), a
        if a.startswith("ctrl"):
            if ctrl_ref is None:
                ctrl_ref = vals
            assert vals.tobytes() == ctrl_ref.tobytes(), a
mr.Interpreter._call_named = POST["_call_named"]

med = {a: statistics.median(cpu[a]) for a in names}
print("loadavg", load_start, "->", _os.getloadavg())
for a in names:
    print(a, "cpu_median", round(med[a], 6),
          "all", [round(x, 4) for x in cpu[a]])
print("post/pre", round(med["post"] / med["pre"], 4),
      "pre/python", round(med["pre"] / med["python"], 2),
      "post/python", round(med["post"] / med["python"], 3),
      "ctrl_post/ctrl_pre",
      round(med["ctrl_post"] / med["ctrl_pre"], 4))
print("checksum (10000, 1.0, 9997); s/u/p bit-identical "
      "between Taraz arms; control identical between seats")
