#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Lane-5 competitor point re-measure 2026-12-29i (step 1086).

Point re-measure of the exact 2026-12-29h workloads (step 1076) on
HEAD 1a2c975 (step 1081), after step 1074 cut the string-concat loop
(162x -> 5.3-5.8x vs Python) and step 1079 closed sort (14.8x ->
1.06-1.10x NumPy): (a) string 10k build+upper+search, (b) sort 1M,
(c) sortrows 100000x3, (d) cell build/read n=2000. Workload code,
seed, in-process reps and rotation are verbatim from
notes/bench/competitor2026-12-29h.py; only names/paths changed.
Arms: Taraz (TARAZ_ROOT = git-archive snapshot of HEAD), Python/NumPy,
GNU Octave (sibling .m, identical MATLAB syntax), Julia (sibling .jl,
native equivalents). 7 interleaved rounds; block order (local / Octave /
Julia subprocess) rotates each round and local arm order rotates too.
CPU primary: process_time (Python), cputime (Octave); Julia wall
in-process single-threaded, labelled. Median reported. Sort/sortrows
input is one seeded dataset written to binary and read by every arm, so
checksums must match exactly across arms. No product code touched.
"""
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("TARAZ_ROOT") or os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402
import mr  # noqa: E402

ROUNDS = 7
rng = np.random.default_rng(20261229)
# same draw order as g for the 1M vector and rows is not required; one
# shared dataset per workload across arms is what the checksum needs
VEC = rng.random(1_000_000)
ROWS = rng.random((100_000, 3))
TMP = tempfile.mkdtemp(prefix="taraz-i-")
VEC_BIN = os.path.join(TMP, "vec.bin")
ROWS_BIN = os.path.join(TMP, "rows.bin")
VEC.tofile(VEC_BIN)
with open(ROWS_BIN, "wb") as f:
    f.write(ROWS.astype("<f8").tobytes(order="F"))

it = mr.Interpreter()
it.run(mr.parse_source(
    "s=''; for i=1:10; s=[s 'x']; end; u=upper(s); p=strfind(u,'XXXX');"
    "w=sort([3 1 2]); B=sortrows([2 1;1 2]);"
    "c=cell(1,10); for i=1:10; c{i}=i; end; s2=0;"
    "for i=1:10; s2=s2+c{i}; end;"))


def timed(fn):
    c0, w0 = time.process_time(), time.perf_counter()
    out = fn()
    return (time.process_time() - c0, time.perf_counter() - w0), out


def taraz_string():
    ast = mr.parse_source(
        "s=''; for i=1:10000; s=[s 'x']; end;"
        "u=upper(s); p=strfind(u,'XXXX');")
    t, _ = timed(lambda: it.run(ast))
    p = np.asarray(it.env["p"]).ravel()
    return t, f"{len(str(it.env['u']))},{int(p[0])},{len(p)}"


def python_string():
    def run():
        s = ""
        for _ in range(10000):
            s += "x"
        u = s.upper()
        return u.find("XXXX"), len(u)
    t, (pos, ln) = timed(run)
    return t, f"{ln},{pos + 1},{ln - 3}"


def taraz_sort():
    it.env["v"] = VEC.reshape(1, -1).copy()
    ast = mr.parse_source("w=sort(v);")
    t, _ = timed(lambda: it.run(ast))
    w = np.asarray(it.env["w"]).ravel()
    return t, f"{w[0]:.17g},{w[-1]:.17g},{int(bool(np.all(np.diff(w) >= 0)))}"


def numpy_sort():
    t, w = timed(lambda: np.sort(VEC))
    return t, f"{w[0]:.17g},{w[-1]:.17g},{int(bool(np.all(np.diff(w) >= 0)))}"


def python_sort():
    lst = VEC.tolist()
    t, w = timed(lambda: sorted(lst))
    return t, f"{w[0]:.17g},{w[-1]:.17g},1"


def taraz_sortrows():
    it.env["A"] = ROWS.copy()
    ast = mr.parse_source("B=sortrows(A);")
    t, _ = timed(lambda: it.run(ast))
    B = np.asarray(it.env["B"], dtype=float)
    return t, (f"{B[0, 0]:.17g},{B[-1, 0]:.17g},"
               f"{int(bool(np.all(np.diff(B[:, 0]) >= 0)))}")


def numpy_sortrows():
    def run():
        idx = np.lexsort((ROWS[:, 2], ROWS[:, 1], ROWS[:, 0]))
        return ROWS[idx]
    t, B = timed(run)
    return t, (f"{B[0, 0]:.17g},{B[-1, 0]:.17g},"
               f"{int(bool(np.all(np.diff(B[:, 0]) >= 0)))}")


def taraz_cell_build():
    ast = mr.parse_source("c=cell(1,2000); for i=1:2000; c{i}=i; end;")
    t, _ = timed(lambda: it.run(ast))
    # checksum via a read-back outside the timed arm
    it.run(mr.parse_source("chk1=c{1}; chk2=c{2000}; chkn=numel(c);"))
    return t, (f"{int(float(np.asarray(it.env['chkn']).ravel()[0]))},"
               f"{int(float(np.asarray(it.env['chk1']).ravel()[0]))},"
               f"{int(float(np.asarray(it.env['chk2']).ravel()[0]))}")


def taraz_cell_read():
    it.run(mr.parse_source("c=cell(1,2000); for i=1:2000; c{i}=i; end;"))
    ast = mr.parse_source("s=0; for i=1:2000; s=s+c{i}; end;")
    t, _ = timed(lambda: it.run(ast))
    return t, f"{int(float(np.asarray(it.env['s']).ravel()[0]))}"


def python_cell_build():
    def run():
        c = [None] * 2000
        for i in range(1, 2001):
            c[i - 1] = i
        return c
    t, c = timed(run)
    return t, f"{len(c)},{c[0]},{c[-1]}"


def python_cell_read():
    c = list(range(1, 2001))

    def run():
        s = 0
        for i in range(2000):
            s = s + c[i]
        return s
    t, s = timed(run)
    return t, f"{s}"


def numpy_cell_build():
    def run():
        c = np.empty(2000, dtype=object)
        for i in range(1, 2001):
            c[i - 1] = i
        return c
    t, c = timed(run)
    return t, f"{len(c)},{c[0]},{c[-1]}"


def numpy_cell_read():
    c = np.empty(2000, dtype=object)
    for i in range(1, 2001):
        c[i - 1] = i

    def run():
        s = 0
        for i in range(2000):
            s = s + c[i]
        return s
    t, s = timed(run)
    return t, f"{s}"


LOCAL = {
    "string10k": {"taraz": taraz_string, "python": python_string},
    "sort1000000": {"taraz": taraz_sort, "numpy": numpy_sort,
                    "python": python_sort},
    "sortrows100000x3": {"taraz": taraz_sortrows,
                         "numpy_lexsort": numpy_sortrows},
    "cell_build2000": {"taraz": taraz_cell_build,
                       "python_list": python_cell_build,
                       "numpy_object": numpy_cell_build},
    "cell_read2000": {"taraz": taraz_cell_read,
                      "python_list": python_cell_read,
                      "numpy_object": numpy_cell_read},
}
WORKLOADS = list(LOCAL)
cpu = {w: {} for w in WORKLOADS}
wall = {w: {} for w in WORKLOADS}
chks = {w: {} for w in WORKLOADS}


def record(w, arm, t, chk):
    cpu[w].setdefault(arm, []).append(t[0])
    wall[w].setdefault(arm, []).append(t[1])
    if arm in chks[w]:
        assert chks[w][arm] == chk, (w, arm, chk, chks[w][arm])
    chks[w][arm] = chk


def run_local(r):
    for w, arms in LOCAL.items():
        names = list(arms)
        order = names[r % len(names):] + names[:r % len(names)]
        for a in order:
            t, chk = arms[a]()
            record(w, a, t, chk)


def run_subprocess(arm, cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        raise RuntimeError(f"{arm} failed: {p.stderr[-2000:]}")
    seen = 0
    for line in p.stdout.splitlines():
        if line.startswith("RESULT "):
            _, w, c, wl, chk = line.split(" ", 4)
            record(w, arm, (float(c), float(wl)), chk.strip())
            seen += 1
    assert seen == len(WORKLOADS), (arm, seen, p.stdout[-2000:])


OCTAVE = ["octave", "--no-gui", "--quiet",
          os.path.join(HERE, "bench1086.m"), VEC_BIN, ROWS_BIN]
JULIA = [os.path.expanduser("~/.juliaup/bin/julia"),
         os.path.join(HERE, "bench1086.jl"), VEC_BIN, ROWS_BIN]

load_start = os.getloadavg()
for r in range(ROUNDS):
    blocks = [("local", lambda r=r: run_local(r)),
              ("octave", lambda: run_subprocess("octave", OCTAVE)),
              ("julia", lambda: run_subprocess("julia", JULIA))]
    order = blocks[r % 3:] + blocks[:r % 3]
    for _, fn in order:
        fn()
    print(f"round {r + 1}/{ROUNDS} done loadavg={os.getloadavg()[0]:.2f}",
          flush=True)

results = {}
for w in WORKLOADS:
    ref = chks[w]["taraz"]
    for a, chk in chks[w].items():
        assert chk == ref, (w, a, chk, ref)
    results[w] = {"checksum": ref, "arms": {}}
    for a in cpu[w]:
        assert len(cpu[w][a]) == ROUNDS, (w, a, len(cpu[w][a]))
        results[w]["arms"][a] = {
            "cpu_median": statistics.median(cpu[w][a]),
            "wall_median": statistics.median(wall[w][a]),
            "cpu_all": cpu[w][a]}
    tmed = results[w]["arms"]["taraz"]["cpu_median"]
    for a in results[w]["arms"]:
        results[w]["arms"][a]["ratio_taraz_over_arm"] = (
            tmed / results[w]["arms"][a]["cpu_median"])
    print(w, "chk", ref, {a: round(results[w]["arms"][a]["cpu_median"], 6)
                           for a in results[w]["arms"]})
    print("  ratios taraz/arm",
          {a: round(results[w]["arms"][a]["ratio_taraz_over_arm"], 2)
           for a in results[w]["arms"]})

out = {"date": "2026-12-29i", "step": 1086, "rounds": ROUNDS,
       "loadavg_start": load_start, "loadavg_end": os.getloadavg(),
       "python": sys.version, "numpy": np.__version__,
       "taraz_root": ROOT, "results": results}
dst = os.path.join(HERE, "..", "notes", "bench",
                   "competitor2026-12-29i-results.json")
with open(dst, "w") as f:
    json.dump(out, f, indent=1)
print("loadavg", load_start, "->", out["loadavg_end"], "wrote", dst)
