#!/usr/bin/env python3
"""Lane-5 competitor point re-measure 2026-12-29g (step 1065): ranks 2+3.

Rank 2 string (build 10k by concat + upper + search) and rank 3 sort 1M
rested on stale morning numbers (bench_matlab.m / bench_numpy.py, same
workload text reused here verbatim). Plus sort 1e5/1e4 and sortrows
100000x3 vs NumPy lexsort equivalent. Cell skipped this run: Lane 3 is
changing cell construction concurrently, a cell number now is unclean.
Interleaved rounds, arm order rotates, CPU (process_time) primary, wall
recorded, median reported, checksums verified per arm. Taraz imported
from TARAZ_ROOT (git-archive snapshot of HEAD) so concurrent lane edits
cannot pollute the number. No product code touched.
"""
import json
import os
import statistics
import sys
import time

ROOT = os.environ.get("TARAZ_ROOT") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402
import mr  # noqa: E402

ROUNDS = 9
rng = np.random.default_rng(20261229)
DATA = {n: rng.random(n) for n in (10_000, 100_000, 1_000_000)}
ROWS = rng.random((100_000, 3))

it = mr.Interpreter()
# warmup: lazy ext loading must not land inside a timed arm
it.run(mr.parse_source(
    "s=''; for i=1:10; s=[s 'x']; end; u=upper(s); p=strfind(u,'XXXX');"
    "w=sort([3 1 2]); B=sortrows([2 1;1 2]);"))


def timed(fn):
    c0, w0 = time.process_time(), time.perf_counter()
    out = fn()
    return (time.process_time() - c0, time.perf_counter() - w0), out


# --- arms: each returns (times dict, checksum) ---
def taraz_string():
    ast = mr.parse_source(
        "s=''; for i=1:10000; s=[s 'x']; end;"
        "u=upper(s); p=strfind(u,'XXXX');")
    t, _ = timed(lambda: it.run(ast))
    chk = (len(str(it.env["u"])), float(np.asarray(it.env["p"]).ravel()[0]),
           len(np.asarray(it.env["p"]).ravel()))
    return t, chk


def python_string():
    def run():
        s = ""
        for _ in range(10000):
            s += "x"
        u = s.upper()
        return u.find("XXXX"), len(u)
    t, (pos, ln) = timed(run)
    return t, (ln, pos + 1, ln - 3)  # MATLAB strfind: 1-based, all matches


def taraz_sort(n):
    it.env["v"] = DATA[n].reshape(1, -1).copy()
    ast = mr.parse_source("w=sort(v);")
    t, _ = timed(lambda: it.run(ast))
    w = np.asarray(it.env["w"]).ravel()
    return t, (float(w[0]), float(w[-1]), bool(np.all(np.diff(w) >= 0)))


def numpy_sort(n):
    t, w = timed(lambda: np.sort(DATA[n]))
    return t, (float(w[0]), float(w[-1]), bool(np.all(np.diff(w) >= 0)))


def python_sort(n):
    lst = DATA[n].tolist()
    t, w = timed(lambda: sorted(lst))
    return t, (w[0], w[-1], all(w[i] <= w[i + 1] for i in range(n - 1)))


def taraz_sortrows():
    it.env["A"] = ROWS.copy()
    ast = mr.parse_source("B=sortrows(A);")
    t, _ = timed(lambda: it.run(ast))
    B = np.asarray(it.env["B"], dtype=float)
    return t, (float(B[0, 0]), float(B[-1, 0]),
               bool(np.all(np.diff(B[:, 0]) >= 0)))


def numpy_sortrows():
    def run():
        idx = np.lexsort((ROWS[:, 2], ROWS[:, 1], ROWS[:, 0]))
        return ROWS[idx]
    t, B = timed(run)
    return t, (float(B[0, 0]), float(B[-1, 0]),
               bool(np.all(np.diff(B[:, 0]) >= 0)))


WORKLOADS = {
    "string10k": {"taraz": taraz_string, "python": python_string},
    "sort10000": {"taraz": lambda: taraz_sort(10_000),
                  "numpy": lambda: numpy_sort(10_000),
                  "python": lambda: python_sort(10_000)},
    "sort100000": {"taraz": lambda: taraz_sort(100_000),
                   "numpy": lambda: numpy_sort(100_000),
                   "python": lambda: python_sort(100_000)},
    "sort1000000": {"taraz": lambda: taraz_sort(1_000_000),
                    "numpy": lambda: numpy_sort(1_000_000),
                    "python": lambda: python_sort(1_000_000)},
    "sortrows100000x3": {"taraz": taraz_sortrows,
                         "numpy_lexsort": numpy_sortrows},
}

load_start = os.getloadavg()
results = {}
for name, arms in WORKLOADS.items():
    names = list(arms)
    cpu = {a: [] for a in names}
    wall = {a: [] for a in names}
    chks = {}
    for r in range(ROUNDS):
        order = names[r % len(names):] + names[:r % len(names)]
        for a in order:
            (c, w), chk = arms[a]()
            cpu[a].append(c)
            wall[a].append(w)
            chks.setdefault(a, chk)
            assert chk == chks[a], (name, a, chk, chks[a])
    ref = chks[names[0]]
    for a in names[1:]:
        assert chks[a] == ref, (name, a, chks[a], ref)
    results[name] = {
        a: {"cpu_median": statistics.median(cpu[a]),
            "wall_median": statistics.median(wall[a]),
            "cpu_all": cpu[a]} for a in names}
    results[name]["checksum"] = [str(x) for x in ref]
    print(name, {a: round(results[name][a]["cpu_median"], 6)
                 for a in names}, "chk", ref)

out = {"date": "2026-12-29g", "rounds": ROUNDS,
       "loadavg_start": load_start, "loadavg_end": os.getloadavg(),
       "python": sys.version, "numpy": np.__version__,
       "taraz_root": ROOT, "results": results}
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "competitor2026-12-29g-results.json")
with open(dst, "w") as f:
    json.dump(out, f, indent=1)
print("loadavg", load_start, "->", out["loadavg_end"], "wrote", dst)
