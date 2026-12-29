#!/usr/bin/env python3
"""Lane-5 competitor re-measure 2026-12-29e: cell-array gap.

Cell arrays were never measured in today's competitor notes (struct was,
and was fixed at step 995). Same workload, native equivalent per side:
Taraz cell(1,n) + c{i}=i loop / s=s+c{i} loop / sum([c{:}]);
Python list; NumPy object array. Julia Vector{Any} is in the sibling
.jl file. Interleaved rounds, arm order rotates, CPU (process_time)
primary, wall recorded, median of 5, checksum n(n+1)/2 verified per arm.
No product code touched.
"""
import json
import os
import statistics
import sys
import time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402
import mr  # noqa: E402

SIZES = [1000, 2000]
ROUNDS = 5
it = mr.Interpreter()
# warmup: lazy ext loading must not land inside a timed arm
it.run(mr.parse_source(
    "c=cell(1,10); for i=1:10; c{i}=i; end; s=0; "
    "for i=1:10; s=s+c{i}; end; s2=sum([c{:}]);"))


def taraz(n):
    ast_b = mr.parse_source(f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;")
    ast_r = mr.parse_source(f"s=0; for i=1:{n}; s=s+c{{i}}; end;")
    ast_c = mr.parse_source("s2=sum([c{:}]);")
    t = {}
    for name, ast in (("build", ast_b), ("read", ast_r), ("concat_sum", ast_c)):
        c0, w0 = time.process_time(), time.perf_counter()
        it.run(ast)
        t[name] = (time.process_time() - c0, time.perf_counter() - w0)
    chk = (float(np.asarray(it.env["s"]).ravel()[0]),
           float(np.asarray(it.env["s2"]).ravel()[0]))
    return t, chk


def python_list(n):
    t = {}
    c0, w0 = time.process_time(), time.perf_counter()
    c = [None] * n
    for i in range(1, n + 1):
        c[i - 1] = i
    t["build"] = (time.process_time() - c0, time.perf_counter() - w0)
    c0, w0 = time.process_time(), time.perf_counter()
    s = 0
    for i in range(n):
        s = s + c[i]
    t["read"] = (time.process_time() - c0, time.perf_counter() - w0)
    c0, w0 = time.process_time(), time.perf_counter()
    s2 = sum(c)
    t["concat_sum"] = (time.process_time() - c0, time.perf_counter() - w0)
    return t, (float(s), float(s2))


def numpy_object(n):
    t = {}
    c0, w0 = time.process_time(), time.perf_counter()
    c = np.empty(n, dtype=object)
    for i in range(1, n + 1):
        c[i - 1] = i
    t["build"] = (time.process_time() - c0, time.perf_counter() - w0)
    c0, w0 = time.process_time(), time.perf_counter()
    s = 0
    for i in range(n):
        s = s + c[i]
    t["read"] = (time.process_time() - c0, time.perf_counter() - w0)
    c0, w0 = time.process_time(), time.perf_counter()
    s2 = np.sum(c)
    t["concat_sum"] = (time.process_time() - c0, time.perf_counter() - w0)
    return t, (float(s), float(s2))


ARMS = {"taraz": taraz, "python_list": python_list, "numpy_object": numpy_object}
out = {"date": "2026-12-29", "loadavg_start": [round(v, 2) for v in os.getloadavg()],
       "python": sys.version.split()[0], "numpy": np.__version__,
       "rounds": ROUNDS, "sizes": {}}

for n in SIZES:
    expect = n * (n + 1) / 2
    raw = {a: {"build": [], "read": [], "concat_sum": []} for a in ARMS}
    raw_wall = {a: {"build": [], "read": [], "concat_sum": []} for a in ARMS}
    names = list(ARMS)
    for r in range(ROUNDS):
        order = names[r % len(names):] + names[:r % len(names)]
        for arm in order:
            t, chk = ARMS[arm](n)
            assert chk == (expect, expect), (arm, n, chk, expect)
            for phase in raw[arm]:
                raw[arm][phase].append(t[phase][0])
                raw_wall[arm][phase].append(t[phase][1])
    med = {a: {p: statistics.median(raw[a][p]) for p in raw[a]} for a in ARMS}
    med_wall = {a: {p: statistics.median(raw_wall[a][p]) for p in raw_wall[a]}
                for a in ARMS}
    out["sizes"][str(n)] = {
        "checksum": expect,
        "cpu_median_s": med, "wall_median_s": med_wall,
        "cpu_raw_s": raw,
        "ratio_taraz_over_python_cpu": {
            p: med["taraz"][p] / med["python_list"][p] for p in med["taraz"]},
        "ratio_taraz_over_numpy_cpu": {
            p: med["taraz"][p] / med["numpy_object"][p] for p in med["taraz"]},
    }
    print(f"n={n} checksum={expect:.0f} OK")
    for a in ARMS:
        print(" ", a, {p: round(med[a][p], 6) for p in med[a]})
    print("  ratio vs python",
          {p: round(v, 1) for p, v in
           out["sizes"][str(n)]["ratio_taraz_over_python_cpu"].items()})
    print("  ratio vs numpy",
          {p: round(v, 1) for p, v in
           out["sizes"][str(n)]["ratio_taraz_over_numpy_cpu"].items()})

out["loadavg_end"] = [round(v, 2) for v in os.getloadavg()]
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "competitor2026-12-29e-results.json")
with open(dst, "w") as f:
    json.dump(out, f, indent=1)
print("wrote", dst, "loadavg", out["loadavg_start"], "->", out["loadavg_end"])
