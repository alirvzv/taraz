#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Lane-5 competitor point re-measure 2026-12-30g (step 1174).

Point re-measure after step 1167 (struct build whole-loop cut above ext_speed1160), after step 1154 (exact-integer reduction loops
vectorised) and step 1148 (struct build third cut); the step-1154
cross-session loop estimate (~2.5-2.7x Julia) is tested same-session
here for the first time. Octave was absent on this boot (no
/usr/bin/octave, not in PATH) so its arms are recorded not measured.
startup disp(1+1) fresh process, small FFT n=64 per call
(block of 2000, x=sin(1:n), Taraz = one interpreter statement per call,
NumPy/SciPy = bare library call, Octave/Julia = language loop),
cell build/read n=2000 and indexed loop 1M (workloads verbatim from
bench1108.py), struct build n=2000 (a(i).x=i; a(i).y=2*i in Taraz and
Octave identical syntax; Python list-of-dicts and Julia
Vector{NamedTuple} are nearest-native equivalents, labelled as such).
7 interleaved rounds, block order rotated, CPU medians primary
(process_time / cputime / CLOCK_PROCESS_CPUTIME_ID / RUSAGE_CHILDREN
for startup), checksums asserted equal across arms. Octave/Julia arms
are generated into the bench tmp dir; an absent rival is recorded as
not measured, never invented. Taraz runs from TARAZ_ROOT (git-archive
snapshot of HEAD) so parallel lanes cannot contaminate it.
"""
import json
import os
import resource
import shutil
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
from scipy import fft as _spfft  # noqa: E402

ROUNDS = 7
rng = np.random.default_rng(20261229)
LOOP_A = np.floor(rng.random(1_000_000) * 1000)
TMP = tempfile.mkdtemp(prefix="taraz1174-")
LOOP_BIN = os.path.join(TMP, "loop.bin")
LOOP_A.tofile(LOOP_BIN)

it = mr.Interpreter()
it.run(mr.parse_source(
    "c=cell(1,10); for i=1:10; c{i}=i; end; s2=0;"
    "for i=1:10; s2=s2+c{i}; end;"
    "a=ones(1,100); s3=0; for i=1:100; s3=s3+a(i); end;"
    "y=fft(ones(1,1024));"
    "clear st; for i=1:10; st(i).x=i; st(i).y=2*i; end;"))


def timed(fn):
    c0, w0 = time.process_time(), time.perf_counter()
    out = fn()
    return (time.process_time() - c0, time.perf_counter() - w0), out


def taraz_cell_build():
    ast = mr.parse_source("c=cell(1,2000); for i=1:2000; c{i}=i; end;")
    t, _ = timed(lambda: it.run(ast))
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


def taraz_struct_build():
    ast = mr.parse_source(
        "clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; end;")
    t, _ = timed(lambda: it.run(ast))
    it.run(mr.parse_source("chkn=numel(st); chk1=st(1).x; chk2=st(2000).y;"))
    return t, (f"{int(float(np.asarray(it.env['chkn']).ravel()[0]))},"
               f"{int(float(np.asarray(it.env['chk1']).ravel()[0]))},"
               f"{int(float(np.asarray(it.env['chk2']).ravel()[0]))}")


def python_struct_build():
    def run():
        a = []
        for i in range(1, 2001):
            a.append({"x": i, "y": 2 * i})
        return a
    t, a = timed(run)
    return t, f"{len(a)},{a[0]['x']},{a[-1]['y']}"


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


def _startup_arm(cmd, cwd=None):
    def run():
        r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        w0 = time.perf_counter()
        p = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=120, cwd=cwd)
        wall = time.perf_counter() - w0
        r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        assert p.returncode == 0 and p.stdout.strip().splitlines()[-1].strip() == "2", \
            (cmd, p.stdout, p.stderr[-500:])
        cpu = (r1.ru_utime + r1.ru_stime) - (r0.ru_utime + r0.ru_stime)
        return (cpu, wall), "2"
    return run


OCTAVE_BIN = shutil.which("octave")
JULIA_BIN = os.path.expanduser("~/.juliaup/bin/julia")
SCILAB_BIN = shutil.which("scilab")
STARTUP = {
    "taraz": _startup_arm(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         "-e", "disp(1+1)"], cwd=ROOT),
    "python": _startup_arm([sys.executable, "-c", "print(1+1)"]),
    "python_numpy": _startup_arm(
        [sys.executable, "-c", "import numpy; print(1+1)"]),
}
if OCTAVE_BIN:
    STARTUP["octave"] = _startup_arm(
        [OCTAVE_BIN, "--no-gui", "--quiet", "--eval", "disp(1+1)"])
if os.path.exists(JULIA_BIN):
    STARTUP["julia"] = _startup_arm([JULIA_BIN, "-e", "println(1+1)"])

LOCAL = {
    "cell_build2000": {"taraz": taraz_cell_build,
                       "python_list": python_cell_build,
                       "numpy_object": numpy_cell_build},
    "cell_read2000": {"taraz": taraz_cell_read,
                      "python_list": python_cell_read,
                      "numpy_object": numpy_cell_read},
    "loop_indexed1000000": {"taraz": taraz_loop, "python": python_loop,
                            "numpy_sum": numpy_loop},
    "struct_build2000": {"taraz": taraz_struct_build,
                         "python_listdict": python_struct_build},
    "fft_small64": _small_fft_arms(64),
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


def run_subprocess(arm, cmd, expect):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        raise RuntimeError(f"{arm} failed: {p.stderr[-2000:]}")
    seen = 0
    for line in p.stdout.splitlines():
        if line.startswith("RESULT "):
            _, w, c, wl, chk = line.split(" ", 4)
            record(w, arm, (float(c), float(wl)), chk.strip())
            seen += 1
    assert seen == expect, (arm, seen, p.stdout[-2000:])


OCTAVE_M = os.path.join(TMP, "bench1174.m")
with open(OCTAVE_M, "w") as _f:
    _f.write(r"""
args = argv();
fid = fopen(args{1}, 'r'); la = fread(fid, [1, 1000000], 'double'); fclose(fid);
c = cell(1, 10); for i = 1:10; c{i} = i; end;
s2 = 0; for i = 1:10; s2 = s2 + c{i}; end;
s3 = 0; for i = 1:100; s3 = s3 + la(i); end; y0 = fft(sin(1:1024));
clear st; for i = 1:10; st(i).x = i; st(i).y = 2*i; end;

tc = zeros(1, 9); tw = zeros(1, 9);
for r = 1:9
  c0 = cputime(); t0 = tic();
  c = cell(1, 2000); for i = 1:2000; c{i} = i; end;
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT cell_build2000 %.9f %.9f %d,%d,%d\n', median(tc), median(tw), numel(c), c{1}, c{2000});

tc = zeros(1, 9); tw = zeros(1, 9);
for r = 1:9
  c0 = cputime(); t0 = tic();
  s = 0; for i = 1:2000; s = s + c{i}; end;
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT cell_read2000 %.9f %.9f %d\n', median(tc), median(tw), s);

tc = zeros(1, 3); tw = zeros(1, 3);
for r = 1:3
  c0 = cputime(); t0 = tic();
  s = 0; for i = 1:1000000; s = s + la(i); end;
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT loop_indexed1000000 %.9f %.9f %d\n', median(tc), median(tw), s);

tc = zeros(1, 9); tw = zeros(1, 9);
for r = 1:9
  c0 = cputime(); t0 = tic();
  clear st; for i = 1:2000; st(i).x = i; st(i).y = 2*i; end;
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT struct_build2000 %.9f %.9f %d,%d,%d\n', median(tc), median(tw), numel(st), st(1).x, st(2000).y);

for n = [64]
  x = sin(1:n); y = fft(x);
  tc = zeros(1, 3); tw = zeros(1, 3);
  for r = 1:3
    c0 = cputime(); t0 = tic();
    for k = 1:2000; y = fft(x); end
    tc(r) = (cputime() - c0) / 2000; tw(r) = toc(t0) / 2000;
  end
  printf('RESULT fft_small%d %.9f %.9f %.6g\n', n, median(tc), median(tw), abs(y(2)));
end
""")

JULIA_JL = os.path.join(TMP, "bench1174.jl")
with open(JULIA_JL, "w") as _f:
    _f.write(r"""
using Printf, Statistics, FFTW
function cpu_ns()
    ts = Ref{NTuple{2,Int64}}((0, 0))
    ccall(:clock_gettime, Cint, (Cint, Ptr{NTuple{2,Int64}}), 2, ts)
    sec, nsec = ts[]
    return sec * 1_000_000_000 + nsec
end
cellbuild(n) = (c = Vector{Any}(undef, n); for i in 1:n; c[i] = i; end; c)
function cellread(c)
    s = 0
    for i in 1:length(c); s = s + c[i]; end
    return s
end
function indexedloop(a)
    s = 0.0
    for i in 1:length(a); s = s + a[i]; end
    return s
end
const NT = NamedTuple{(:x, :y), Tuple{Int, Int}}
function structbuild(n)
    a = NT[]
    for i in 1:n; push!(a, (x = i, y = 2i)); end
    return a
end
function bench(f, reps)
    tc = Float64[]; tw = Float64[]; out = nothing
    for _ in 1:reps
        GC.gc()
        c0 = cpu_ns(); t0 = time_ns()
        out = f()
        push!(tw, (time_ns() - t0) / 1e9)
        push!(tc, (cpu_ns() - c0) / 1e9)
    end
    return median(tc), median(tw), out
end
function main()
    loopa = Vector{Float64}(undef, 1_000_000)
    read!(ARGS[1], loopa)
    for _ in 1:3; cellread(cellbuild(2000)); structbuild(2000); end
    indexedloop(loopa[1:1000]); fft(sin.(collect(1.0:1024)))
    dc, dt, c = bench(() -> cellbuild(2000), 9)
    println("RESULT cell_build2000 $dc $dt $(length(c)),$(c[1]),$(c[end])")
    dc, dt, s = bench(() -> cellread(c), 9)
    println("RESULT cell_read2000 $dc $dt $s")
    dc, dt, s = bench(() -> indexedloop(loopa), 3)
    println("RESULT loop_indexed1000000 $dc $dt $(Int(s))")
    dc, dt, a = bench(() -> structbuild(2000), 9)
    println("RESULT struct_build2000 $dc $dt $(length(a)),$(a[1].x),$(a[end].y)")
    for n in (64,)
        x = sin.(collect(1.0:n)); fft(x)
        dc, dt, y = bench(() -> (yy = fft(x); for _ in 1:1999; yy = fft(x); end; yy), 3)
        println("RESULT fft_small$n $(dc / 2000) $(dt / 2000) ", @sprintf("%.6g", abs(y[2])))
    end
end
main()
""")

print("octave_bin", OCTAVE_BIN, "julia_bin", JULIA_BIN,
      os.path.exists(JULIA_BIN), "scilab_bin", SCILAB_BIN, flush=True)
load_start = os.getloadavg()
for r in range(ROUNDS):
    blocks = [("local", lambda r=r: run_local(r))]
    if OCTAVE_BIN:
        blocks.append(("octave", lambda: run_subprocess(
            "octave", [OCTAVE_BIN, "--no-gui", "--quiet", OCTAVE_M, LOOP_BIN],
            expect=5)))
    if os.path.exists(JULIA_BIN):
        blocks.append(("julia", lambda: run_subprocess(
            "julia", [JULIA_BIN, JULIA_JL, LOOP_BIN], expect=5)))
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

out = {"date": "2026-12-30g", "step": 1174, "rounds": ROUNDS,
       "loadavg_start": load_start, "loadavg_end": os.getloadavg(),
       "python": sys.version, "numpy": np.__version__,
       "taraz_root": ROOT, "taraz_head": os.environ.get("TARAZ_HEAD"),
       "octave_bin": OCTAVE_BIN, "julia_bin": JULIA_BIN,
       "scilab_bin": SCILAB_BIN, "results": results}
dst = os.environ.get("BENCH1174_JSON", "/tmp/competitor2026-12-30g-results.json")
with open(dst, "w") as f:
    json.dump(out, f, indent=1)
print("loadavg", load_start, "->", out["loadavg_end"], "wrote", dst)
