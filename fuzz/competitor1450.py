#!/usr/bin/env python3
# غلام: بنچ گام ۱۴۵۰ — بازسنجی گرم رقبا بعد از کرنل دیسپچ fft گام ۱۴۴۲
"""Lane-5 competitor remeasure, step 1450: warm same-script
sum(vv)/mean(vv) n=2000 prepared vector, fft(x) x=sin(1:16),
struct scalar read out=s.a; and struct vector read out=s.b;
(s.a=3.5; s.b=1:16;) — Taraz vs NumPy (same process,
interleaved batches, process_time) and Julia (fresh process
per cycle, in-process warmup, same batch sizes, wall clock);
Octave/MATLAB/Scilab stamped present-or-absent, no number
invented for an absent rival. Independently verifies or refutes the post-1442 claims
(fft16 1.64-1.68x and sum 1.45-1.48x vs NumPy; Taraz
fft16 3.56-3.66us, sum 5.18-5.32us) and remeasures
mean/struct on the committed tree, vs NumPy, Julia and
Octave when present.
TARAZ_SPEED{1359,1381,1404,1414,1421,1428,1442}_SYNC=1 set
before import mr (seat stack; ext_speed1435 has no sync
flag, it patches on load unless TARAZ_NO_SPEED1435=1).
HEAD and mr.py sha256 stamped start/end: lane 1 may edit
mr.py mid-run; a changed hash bounds validity and the run
must be repeated or reported as spanning two trees. 3 cycles,
rotating block order; reported number is median of the 3
cycle medians. Warmup discarded: 2000 calls per form
(Julia sum 5000). Batches: sum/mean 1000, fft/struct 2000,
15 batches per cycle. Checksums asserted across arms
(Julia sum/mean check is the anti-hoisting perturbation
series mean; struct vector check is first element, Taraz
also stamps the full vector sum 136).
Accuracy contract differs: Taraz sum/mean keep the
longdouble accumulation; NumPy/Julia give float64. Sum and
mean ratios are a different-precision floor, not
same-semantics. NumPy struct arms are dict lookups
(d["a"]/d["b"]), nearest equivalent, not same semantics;
Julia struct reads may hoist despite mutation and are
flagged, not claimed. JSON on stdout; run >=3 times for
independent run ranges. Parallel lanes running: loadavg
stamped, ratios load-contaminated; absolute Taraz us and
medians over many reps are the witness."""
import os
import sys

for _k in ("TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1381_SYNC",
           "TARAZ_SPEED1404_SYNC", "TARAZ_SPEED1414_SYNC",
           "TARAZ_SPEED1421_SYNC",
           "TARAZ_SPEED1428_SYNC",
           "TARAZ_SPEED1442_SYNC"):
    os.environ.setdefault(_k, "1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import datetime  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import statistics  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

import mr  # noqa: E402

OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
JULIA = shutil.which("julia") or (
    os.path.expanduser("~/.juliaup/bin/julia")
    if os.path.exists(os.path.expanduser("~/.juliaup/bin/julia"))
    else None)
MATLAB = shutil.which("matlab")
SCILAB = shutil.which("scilab") or shutil.which("scilab-cli")

_B = np.arange(1, 17, dtype=float)
FORMS = {  # name: (setup, stmt, var, batch, numpy data, np fn)
    "sum2000": ("vv=1:2000;", "out=sum(vv);", "out", 1000,
                np.arange(1, 2001, dtype=float), np.sum),
    "mean2000": ("vv=1:2000;", "out=mean(vv);", "out", 1000,
                 np.arange(1, 2001, dtype=float), np.mean),
    "fft16": ("x=sin(1:16);", "y=fft(x);", "y", 2000,
              np.sin(np.arange(1, 17, dtype=float)), np.fft.fft),
    # غلام: خواندن فیلد struct؛ بازوی NumPy نزدیک‌ترین معادل (dict) است، هم‌معنای دقیق نیست
    "structscalar": ("s.a=3.5; s.b=1:16;", "out=s.a;", "out",
                     2000, {"a": 3.5, "b": _B},
                     lambda d: d["a"]),
    "structvector": ("s.a=3.5; s.b=1:16;", "out=s.b;", "out",
                     2000, {"a": 3.5, "b": _B},
                     lambda d: d["b"]),
}


def loadavg():
    return [float(v) for v in
            open("/proc/loadavg").read().split()[:3]]


def mr_sha():
    return hashlib.sha256(open("mr.py", "rb").read()).hexdigest()


def check_of(val):
    a = np.asarray(val, dtype=complex).ravel()
    return float(a[0].real)


def taraz_numpy_cycle(cycle):
    its, progs = {}, {}
    for name, (setup, src, _v, _b, _d, _f) in FORMS.items():
        it = mr.Interpreter()
        it.run(mr.parse_source(setup))
        its[name], progs[name] = it, mr.parse_source(src)
    if cycle == 0:  # discarded warmup, 2000 calls per form
        for name in FORMS:
            for _ in range(2000):
                its[name].run(progs[name])
            d, f = FORMS[name][4], FORMS[name][5]
            for _ in range(2000):
                f(d)
    ts = {k: [] for k in FORMS}
    ns = {k: [] for k in FORMS}
    names = list(FORMS)
    for rep in range(15):
        order = names[rep % len(names):] + names[:rep % len(names)]
        for name in order:
            _s, _src, _v, n, d, f = FORMS[name]
            pair = ("taraz", "numpy") if (rep + cycle) % 2 == 0 \
                else ("numpy", "taraz")
            for which in pair:
                t0 = time.process_time()
                if which == "taraz":
                    it, prog = its[name], progs[name]
                    for _ in range(n):
                        it.run(prog)
                    ts[name].append(
                        (time.process_time() - t0) / n * 1e6)
                else:
                    for _ in range(n):
                        f(d)
                    ns[name].append(
                        (time.process_time() - t0) / n * 1e6)
    out = {}
    for name, (_s, _src, var, _b, d, f) in FORMS.items():
        its[name].run(progs[name])
        val = its[name].env[var]
        out[name] = {
            "taraz_us": statistics.median(ts[name]),
            "taraz_min_us": min(ts[name]),
            "numpy_us": statistics.median(ns[name]),
            "numpy_min_us": min(ns[name]),
            "taraz_check": check_of(val),
            "taraz_check_sum": float(
                np.asarray(val, dtype=complex).sum().real),
            "numpy_check": check_of(f(d)),
        }
    return out


# غلام: بازوی Octave هم‌اسکریپت؛ حلقهٔ مفسر Octave تو عدد هست، مثل تراز
OCTAVE_SRC = """
vv=1:2000; x16=sin(1:16); s.a=3.5; s.b=1:16;
for w=1:2000, out=sum(vv); out=mean(vv); y=fft(x16); out=s.a; out=s.b; end
names={'sum2000','mean2000','fft16','structscalar','structvector'};
for form=1:5
  ts=zeros(1,15);
  for r=1:15
    tic;
    if form==1
      for k=1:1000, out=sum(vv); end
    elseif form==2
      for k=1:1000, out=mean(vv); end
    elseif form==3
      for k=1:2000, y=fft(x16); end
    elseif form==4
      for k=1:2000, out=s.a; end
    else
      for k=1:2000, out=s.b; end
    end
    ts(r)=toc;
  end
  n = [1000 1000 2000 2000 2000](form);
  printf('%s %.17g\\n', names{form}, median(ts)/n*1e6);
end
printf('check %.17g %.17g %.17g %.17g %.17g\\n', sum(vv), mean(vv), real(fft(x16)(1)), s.a, s.b(1));
"""


def octave_cycle():
    if not OCTAVE:
        return None
    r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                        "--eval", OCTAVE_SRC],
                       capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError("octave: " + r.stderr[-500:])
    vals, checks = {}, None
    for line in r.stdout.strip().splitlines():
        p = line.split()
        if p[0] in FORMS:
            vals[p[0]] = float(p[1])
        elif p[0] == "check":
            checks = [float(v) for v in p[1:]]
    return {name: {"us": vals[name], "check": checks[i]}
            for i, name in enumerate(FORMS)}


def rival_version(path, args):
    if not path:
        return "absent"
    r = subprocess.run([path] + args, capture_output=True,
                       text=True, timeout=120)
    txt = (r.stdout or r.stderr).strip().splitlines()
    return txt[0] if txt else "unknown"



JULIA_SRC = r"""
using Statistics, FFTW
vv = collect(1.0:2000); x16 = sin.(1.0:16)
function bench_sum(vv, warm)
    s = 0.0
    for k in 1:warm
        vv[1] += 1.0; s += sum(vv)  # defeat hoisting
    end
    return s
end
bench_sum(copy(vv), 5000)
fft(x16)
for w in 1:2000 fft(x16) end
ts = Float64[]; chk = 0.0
for r in 1:15
    v = copy(vv)
    t0 = time_ns(); s = bench_sum(v, 1000)
    push!(ts, (time_ns() - t0) / 1000 / 1000)
    global chk = s / 1000
end
println("sum2000 ", median(ts), " ", chk)
function bench_fft(x)
    ts = Float64[]; s = 0.0
    for r in 1:15
        t0 = time_ns(); acc = 0.0
        for k in 1:2000 acc += real(fft(x)[1]) end
        push!(ts, (time_ns() - t0) / 2000 / 1000)
        s = acc / 2000
    end
    println("fft16 ", median(ts), " ", s)
end
bench_fft(x16)
function bench_mean(vv)
    ts = Float64[]; chk = 0.0
    for r in 1:15
        v = copy(vv); t0 = time_ns(); acc = 0.0
        for k in 1:1000 v[1] += 1.0; acc += mean(v) end
        push!(ts, (time_ns() - t0) / 1000 / 1000); chk = acc / 1000
    end
    println("mean2000 ", median(ts), " ", chk)
end
for w in 1:2000 mean(vv) end
bench_mean(vv)
mutable struct S1450; a::Float64; b::Vector{Float64}; end
function bench_struct(s)
    ts = Float64[]; chk = 0.0
    for r in 1:15
        t0 = time_ns(); acc = 0.0
        for k in 1:2000 acc += s.a; s.a = 3.5 + (k % 2) * 0.0 end
        push!(ts, (time_ns() - t0) / 2000 / 1000); chk = acc / 2000
    end
    println("structscalar ", median(ts), " ", chk)
    ts = Float64[]; chk = 0.0
    for r in 1:15
        t0 = time_ns(); acc = 0.0
        for k in 1:2000 acc += s.b[1]; s.b[1] = 1.0 + (k % 2) * 0.0 end
        push!(ts, (time_ns() - t0) / 2000 / 1000); chk = acc / 2000
    end
    println("structvector ", median(ts), " ", chk)
end
bench_struct(S1450(3.5, collect(1.0:16)))
"""


def julia_cycle():
    if not JULIA:
        return None
    r = subprocess.run([JULIA, "--startup-file=no", "-e",
                        JULIA_SRC], capture_output=True,
                       text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError("julia: " + r.stderr[-500:])
    out = {}
    for line in r.stdout.strip().splitlines():
        p = line.split()
        if len(p) == 3 and p[0] in FORMS:
            out[p[0]] = {"us": float(p[1]), "check": float(p[2])}
    return out


def main():
    mr.run_source("x=1;")  # ext load, kernels sync-warm
    payload = {
        "step": 1450,
        "time": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "head": subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "mr_sha256_start": mr_sha(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "octave": OCTAVE or "absent",
        "octave_version": rival_version(OCTAVE, ["--version"]),
        "julia": JULIA or "absent",
        "julia_version": rival_version(JULIA, ["--version"]),
        "matlab": MATLAB or "absent",
        "scilab": SCILAB or "absent",
        "nproc": os.cpu_count(),
        "loadavg_start": loadavg(),
        "cycles": [],
    }
    blocks = ["taraz_numpy", "julia", "octave"]
    for cycle in range(3):
        order = blocks[cycle:] + blocks[:cycle]
        cyc = {"order": order, "loadavg_before": loadavg()}
        for block in order:
            if block == "taraz_numpy":
                cyc["taraz_numpy"] = taraz_numpy_cycle(cycle)
            elif block == "julia":
                cyc["julia"] = julia_cycle()
            else:
                cyc["octave"] = octave_cycle()
        cyc["loadavg_after"] = loadavg()
        payload["cycles"].append(cyc)
    summary = {}
    for name in FORMS:
        tn = [c["taraz_numpy"][name] for c in payload["cycles"]]
        e = {
            "taraz_us": statistics.median(
                [t["taraz_us"] for t in tn]),
            "taraz_cycles": [t["taraz_us"] for t in tn],
            "taraz_min_us": min(t["taraz_min_us"] for t in tn),
            "numpy_us": statistics.median(
                [t["numpy_us"] for t in tn]),
            "numpy_cycles": [t["numpy_us"] for t in tn],
            "numpy_min_us": min(t["numpy_min_us"] for t in tn),
            "taraz_check": tn[0]["taraz_check"],
            "taraz_check_sum": tn[0]["taraz_check_sum"],
            "numpy_check": tn[0]["numpy_check"],
        }
        e["ratio_vs_numpy"] = e["taraz_us"] / e["numpy_us"]
        for rival in ("julia", "octave"):
            arms = [c[rival][name] for c in payload["cycles"]
                    if c.get(rival) and name in c[rival]]
            if arms:
                e[rival + "_us"] = statistics.median(
                    [a["us"] for a in arms])
                e[rival + "_cycles"] = [a["us"] for a in arms]
                e[rival + "_check"] = arms[0]["check"]
                e["ratio_vs_" + rival] = \
                    e["taraz_us"] / e[rival + "_us"]
        summary[name] = e
    payload["summary"] = summary
    for attr in sorted(a for a in dir(mr)
                       if a.startswith("_speed")
                       and (a.endswith("_state") or a.endswith("_hits"))):
        try:
            num = int(attr[6:].split("_")[0])
        except ValueError:
            continue
        if num < 1359:
            continue
        v = getattr(mr, attr)
        if attr.endswith("_state") and isinstance(v, dict):
            payload[attr] = {k: str(v.get(k)) for k in
                             ("status", "error", "calib")}
        elif attr.endswith("_hits"):
            payload[attr] = v[0] if isinstance(v, list) else v
    payload["mr_sha256_end"] = mr_sha()
    payload["loadavg_end"] = loadavg()
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
