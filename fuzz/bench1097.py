#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Lane-5 competitor point re-measure 2026-12-30a (step 1097).

Copy of fuzz/bench1086.py (step 1086, document i): the same five
workloads verbatim (string10k, sort1000000, sortrows100000x3,
cell_build2000, cell_read2000; same seed 20261229, same draw order for
VEC/ROWS, same in-process reps in the .m/.jl arms, 7 interleaved rounds,
CPU medians, checksums asserted equal across arms), plus three
candidate-gap workloads measured the same way: indexed interpreter loop
1M (s=s+a(i), integer-valued a so the sum checksum is exact), matmul
1000x1000, FFT 2^20 -- to verify/refute the llms.txt 2026-12-29 claims
(matmul 1.9x and FFT ~1.7x slower than Octave, loop 2.7x). Diff vs
bench1086.py: header/names/paths, the three added workloads and their
shared binary inputs, Octave-arm absence detection (recorded, never
invented), HEAD hash in the JSON. Arms: Taraz (TARAZ_ROOT = git-archive
snapshot of HEAD), Python/NumPy, GNU Octave if present (sibling .m),
Julia (sibling .jl). No product code touched.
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
# step-1097 candidate-gap inputs, drawn after VEC/ROWS so the five
# document-i datasets are bit-identical to bench1086
LOOP_A = np.floor(rng.random(1_000_000) * 1000)  # integer-valued: exact sum
MAT_A = rng.random((1000, 1000))
MAT_B = rng.random((1000, 1000))
FFT_X = rng.random(2 ** 20)
LOOP_BIN = os.path.join(TMP, "loop.bin")
MATA_BIN = os.path.join(TMP, "mata.bin")
MATB_BIN = os.path.join(TMP, "matb.bin")
FFTX_BIN = os.path.join(TMP, "fftx.bin")
LOOP_A.tofile(LOOP_BIN)
for _path, _mat in ((MATA_BIN, MAT_A), (MATB_BIN, MAT_B)):
    with open(_path, "wb") as f:
        f.write(_mat.astype("<f8").tobytes(order="F"))
FFT_X.tofile(FFTX_BIN)

it = mr.Interpreter()
it.run(mr.parse_source(
    "s=''; for i=1:10; s=[s 'x']; end; u=upper(s); p=strfind(u,'XXXX');"
    "w=sort([3 1 2]); B=sortrows([2 1;1 2]);"
    "c=cell(1,10); for i=1:10; c{i}=i; end; s2=0;"
    "for i=1:10; s2=s2+c{i}; end;"
    "a=ones(1,100); s3=0; for i=1:100; s3=s3+a(i); end;"
    "C=ones(10)*ones(10); y=fft(ones(1,1024));"))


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


def taraz_loop():
    it.env["a"] = LOOP_A.reshape(1, -1).copy()
    ast = mr.parse_source("s=0; for i=1:1000000; s=s+a(i); end;")
    t, _ = timed(lambda: it.run(ast))
    return t, f"{int(float(np.asarray(it.env['s']).ravel()[0]))}"


def python_loop():
    lst = LOOP_A.tolist()

    def run():
        s = 0.0
        for i in range(1000000):
            s = s + lst[i]
        return s
    t, s = timed(run)
    return t, f"{int(s)}"


def numpy_loop():
    t, s = timed(lambda: float(np.sum(LOOP_A)))
    return t, f"{int(s)}"


def taraz_matmul():
    it.env["A"] = MAT_A.copy()
    it.env["B"] = MAT_B.copy()
    ast = mr.parse_source("C=A*B;")
    t, _ = timed(lambda: it.run(ast))
    C = np.asarray(it.env["C"], dtype=float)
    return t, f"{C[0, 0]:.7g},{np.trace(C):.7g}"


def numpy_matmul():
    t, C = timed(lambda: MAT_A @ MAT_B)
    return t, f"{C[0, 0]:.7g},{np.trace(C):.7g}"


def taraz_fft():
    it.env["x"] = FFT_X.reshape(1, -1).copy()
    ast = mr.parse_source("y=fft(x);")
    t, _ = timed(lambda: it.run(ast))
    y = np.asarray(it.env["y"]).ravel()
    return t, f"{abs(y[1]):.7g},{abs(y[1000]):.7g}"


def numpy_fft():
    t, y = timed(lambda: np.fft.fft(FFT_X))
    return t, f"{abs(y[1]):.7g},{abs(y[1000]):.7g}"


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
    "loop_indexed1000000": {"taraz": taraz_loop, "python": python_loop,
                            "numpy_sum": numpy_loop},
    "matmul1000": {"taraz": taraz_matmul, "numpy": numpy_matmul},
    "fft1048576": {"taraz": taraz_fft, "numpy": numpy_fft},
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


import shutil  # noqa: E402
OCTAVE_BIN = shutil.which("octave")
JULIA_BIN = os.path.expanduser("~/.juliaup/bin/julia")
EXTRA_BINS = [LOOP_BIN, MATA_BIN, MATB_BIN, FFTX_BIN]
OCTAVE = [OCTAVE_BIN or "octave", "--no-gui", "--quiet",
          os.path.join(HERE, "bench1097.m"), VEC_BIN, ROWS_BIN] + EXTRA_BINS
JULIA = [JULIA_BIN, os.path.join(HERE, "bench1097.jl"),
         VEC_BIN, ROWS_BIN] + EXTRA_BINS
print("octave_bin", OCTAVE_BIN, "julia_bin", JULIA_BIN,
      os.path.exists(JULIA_BIN), flush=True)

load_start = os.getloadavg()
for r in range(ROUNDS):
    blocks = [("local", lambda r=r: run_local(r))]
    if OCTAVE_BIN:
        blocks.append(("octave", lambda: run_subprocess("octave", OCTAVE)))
    if os.path.exists(JULIA_BIN):
        blocks.append(("julia", lambda: run_subprocess("julia", JULIA)))
    order = blocks[r % len(blocks):] + blocks[:r % len(blocks)]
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

out = {"date": "2026-12-30a", "step": 1097, "rounds": ROUNDS,
       "loadavg_start": load_start, "loadavg_end": os.getloadavg(),
       "python": sys.version, "numpy": np.__version__,
       "taraz_root": ROOT, "taraz_head": os.environ.get("TARAZ_HEAD"),
       "octave_bin": OCTAVE_BIN, "julia_bin": JULIA_BIN,
       "results": results}
dst = os.path.join(HERE, "..", "notes", "bench",
                   "competitor2026-12-30a-results.json")
with open(dst, "w") as f:
    json.dump(out, f, indent=1)
print("loadavg", load_start, "->", out["loadavg_end"], "wrote", dst)
