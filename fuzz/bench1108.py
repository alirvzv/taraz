#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Lane-5 competitor point re-measure 2026-12-30b (step 1108).

Copy of fuzz/bench1097.py (step 1097, document 2026-12-30a) plus
small-FFT dispatch (n=64/256/1024, per-call) and real-startup arms;
Julia small-FFT snippet is generated into the bench tmp dir. The same five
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
# step-1097 candidate-gap inputs (kept), drawn after VEC/ROWS so the five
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


# --- step 1108 additions: small-FFT dispatch + real startup -------------
# Small FFT: per-call cost of fft(x) at n=64/256/1024, block of REPS
# calls timed as one arm, reported per call. Taraz arm is the real user
# path (one interpreter statement per call, parse outside); NumPy/SciPy
# arms are the bare library call. x = sin(1:n), same values every arm.
import resource  # noqa: E402
from scipy import fft as _spfft  # noqa: E402

FFT_SMALL_REPS = 2000


def _small_fft_arms(n):
    x = np.sin(np.arange(1, n + 1, dtype=float))

    def taraz_arm():
        it.env["x"] = x.reshape(1, -1).copy()
        ast = mr.parse_source("y=fft(x);")

        def run():
            for _ in range(FFT_SMALL_REPS):
                it.run(ast)
        t, _ = timed(run)
        y = np.asarray(it.env["y"]).ravel()
        return (t[0] / FFT_SMALL_REPS, t[1] / FFT_SMALL_REPS), \
            f"{abs(y[1]):.6g}"

    def numpy_arm():
        def run():
            for _ in range(FFT_SMALL_REPS):
                y = np.fft.fft(x)
            return y
        t, y = timed(run)
        return (t[0] / FFT_SMALL_REPS, t[1] / FFT_SMALL_REPS), \
            f"{abs(y[1]):.6g}"

    def scipy_arm():
        def run():
            for _ in range(FFT_SMALL_REPS):
                y = _spfft.fft(x)
            return y
        t, y = timed(run)
        return (t[0] / FFT_SMALL_REPS, t[1] / FFT_SMALL_REPS), \
            f"{abs(y[1]):.6g}"

    return {"taraz": taraz_arm, "numpy": numpy_arm, "scipy": scipy_arm}


# Real startup: fresh process, trivial real statement, warm page cache.
# Wall via perf_counter, child CPU via RUSAGE_CHILDREN delta.
def _startup_arm(cmd, cwd=None):
    def run():
        r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        w0 = time.perf_counter()
        p = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=120, cwd=cwd)
        wall = time.perf_counter() - w0
        r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        assert p.returncode == 0 and "42" in p.stdout, (cmd, p.stdout,
                                                        p.stderr[-500:])
        cpu = (r1.ru_utime + r1.ru_stime) - (r0.ru_utime + r0.ru_stime)
        return (cpu, wall), "42"
    return run


JULIA_BIN_EARLY = os.path.expanduser("~/.juliaup/bin/julia")
STARTUP = {
    "taraz": _startup_arm(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         "-e", "disp(42)"], cwd=ROOT),
    "python": _startup_arm([sys.executable, "-c", "print(42)"]),
    "python_numpy": _startup_arm(
        [sys.executable, "-c", "import numpy; print(42)"]),
}
if os.path.exists(JULIA_BIN_EARLY):
    STARTUP["julia"] = _startup_arm(
        [JULIA_BIN_EARLY, "-e", "println(42)"])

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
    "fft_small64": _small_fft_arms(64),
    "fft_small256": _small_fft_arms(256),
    "fft_small1024": _small_fft_arms(1024),
    "startup_real": STARTUP,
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


def run_subprocess(arm, cmd, expect=None):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        raise RuntimeError(f"{arm} failed: {p.stderr[-2000:]}")
    seen = 0
    for line in p.stdout.splitlines():
        if line.startswith("RESULT "):
            _, w, c, wl, chk = line.split(" ", 4)
            record(w, arm, (float(c), float(wl)), chk.strip())
            seen += 1
    assert seen == (expect if expect is not None else len(WORKLOADS)), \
        (arm, seen, p.stdout[-2000:])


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

# Julia small-FFT arm: snippet written to the bench tmp dir (this lane
# owns no .jl file); same x=sin(1:n), same block-of-2000 per-call cost,
# in-process median of 3 blocks per round, CPU via CLOCK_PROCESS_CPUTIME_ID.
JULIA_SMALL_JL = os.path.join(TMP, "bench1108_smallfft.jl")
with open(JULIA_SMALL_JL, "w") as _f:
    _f.write(r"""
using Printf, Statistics, FFTW
function cpu_ns()
    ts = Ref{NTuple{2,Int64}}((0, 0))
    ccall(:clock_gettime, Cint, (Cint, Ptr{NTuple{2,Int64}}), 2, ts)
    sec, nsec = ts[]
    return sec * 1_000_000_000 + nsec
end
function main()
    for n in (64, 256, 1024)
        x = sin.(collect(1.0:n))
        fft(x)
        tcs = Float64[]; tws = Float64[]; y = fft(x)
        for _ in 1:3
            GC.gc()
            c0 = cpu_ns(); t0 = time_ns()
            for _ in 1:2000
                y = fft(x)
            end
            push!(tws, (time_ns() - t0) / 1e9 / 2000)
            push!(tcs, (cpu_ns() - c0) / 1e9 / 2000)
        end
        println("RESULT fft_small$n $(median(tcs)) $(median(tws)) ",
                @sprintf("%.6g", abs(y[2])))
    end
end
main()
""")
JULIA_SMALL = [JULIA_BIN, JULIA_SMALL_JL]

load_start = os.getloadavg()
for r in range(ROUNDS):
    blocks = [("local", lambda r=r: run_local(r))]
    if OCTAVE_BIN:
        blocks.append(("octave", lambda: run_subprocess(
            "octave", OCTAVE, expect=8)))
    if os.path.exists(JULIA_BIN):
        blocks.append(("julia", lambda: (
            run_subprocess("julia", JULIA, expect=8),
            run_subprocess("julia", JULIA_SMALL, expect=3))))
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

out = {"date": "2026-12-30b", "step": 1108, "rounds": ROUNDS,
       "loadavg_start": load_start, "loadavg_end": os.getloadavg(),
       "python": sys.version, "numpy": np.__version__,
       "taraz_root": ROOT, "taraz_head": os.environ.get("TARAZ_HEAD"),
       "octave_bin": OCTAVE_BIN, "julia_bin": JULIA_BIN,
       "results": results}
dst = os.environ.get("BENCH1108_JSON", "/tmp/competitor2026-12-30b-results.json")
with open(dst, "w") as f:
    json.dump(out, f, indent=1)
print("loadavg", load_start, "->", out["loadavg_end"], "wrote", dst)
