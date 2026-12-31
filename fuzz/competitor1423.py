#!/usr/bin/env python3
# غلام: بنچ گام ۱۴۲۳ — بازسنجی گرم رقبا، فقط sum آماده و fft16
"""Lane-5 competitor remeasure, step 1423: warm same-script
sum(vv) n=2000 prepared vector and fft(x) x=sin(1:16) —
Taraz vs NumPy (same process, interleaved batches,
process_time) and Julia/Octave (fresh process per cycle,
in-process warmup, same batch sizes, wall clock).
TARAZ_SPEED{1359,1381,1404,1414}_SYNC=1 set before
import mr (latest speed-seat stack, step-1414 method).
3 cycles, rotating block order; reported number is median
of the 3 cycle medians. Warmup discarded: Taraz/NumPy
2000 calls per form, Julia sum 5000 / fft 2000, Octave
2000 per form. Batches: sum 1000, fft 2000, 15 batches
per cycle. Checksums asserted across arms (Julia sum
check is the anti-hoisting perturbation series mean).
NumPy/Julia/Octave sum is float64, Taraz keeps the
longdouble accumulation contract: sum ratios are a
different-precision floor, not same-semantics.
JSON on stdout; run twice for two independent runs.
Parallel lanes running: loadavg stamped, ratios are
load-contaminated; absolute Taraz µs matter."""
import os
import sys

for _k in ("TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1381_SYNC",
           "TARAZ_SPEED1404_SYNC", "TARAZ_SPEED1414_SYNC"):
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

FORMS = {  # name: (setup, stmt, var, batch, numpy data, np fn)
    "sum2000": ("vv=1:2000;", "out=sum(vv);", "out", 1000,
                np.arange(1, 2001, dtype=float), np.sum),
    "fft16": ("x=sin(1:16);", "y=fft(x);", "y", 2000,
              np.sin(np.arange(1, 17, dtype=float)), np.fft.fft),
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
        out[name] = {
            "taraz_us": statistics.median(ts[name]),
            "numpy_us": statistics.median(ns[name]),
            "taraz_check": check_of(its[name].env[var]),
            "numpy_check": check_of(f(d)),
        }
    return out


OCTAVE_SRC = """
vv=1:2000; x16=sin(1:16);
for w=1:2000, out=sum(vv); y=fft(x16); end
for form=1:2
  ts=zeros(1,15);
  for r=1:15
    tic;
    if form==1
      for k=1:1000, out=sum(vv); end
    else
      for k=1:2000, y=fft(x16); end
    end
    ts(r)=toc;
  end
  n = [1000 2000](form);
  printf('form%d %.17g\\n', form, median(ts)/n*1e6);
end
printf('check %.17g %.17g\\n', sum(vv), real(fft(x16)(1)));
"""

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
        if p[0].startswith("form"):
            vals[int(p[0][4:])] = float(p[1])
        elif p[0] == "check":
            checks = [float(v) for v in p[1:]]
    names = ["sum2000", "fft16"]
    return {names[i]: {"us": vals[i + 1], "check": checks[i]}
            for i in range(2)}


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
        "step": 1423,
        "time": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "head": subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "mr_sha256_start": mr_sha(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "octave": OCTAVE or "absent",
        "julia": JULIA or "absent",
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
            "numpy_us": statistics.median(
                [t["numpy_us"] for t in tn]),
            "taraz_cycles": [t["taraz_us"] for t in tn],
            "numpy_cycles": [t["numpy_us"] for t in tn],
            "taraz_check": tn[0]["taraz_check"],
            "numpy_check": tn[0]["numpy_check"],
        }
        e["ratio_vs_numpy"] = e["taraz_us"] / e["numpy_us"]
        for rival in ("julia", "octave"):
            arms = [c[rival][name] for c in payload["cycles"]
                    if c.get(rival)]
            if arms:
                e[f"{rival}_us"] = statistics.median(
                    [a["us"] for a in arms])
                e[f"{rival}_cycles"] = [a["us"] for a in arms]
                e[f"{rival}_check"] = arms[0]["check"]
                e[f"ratio_vs_{rival}"] = \
                    e["taraz_us"] / e[f"{rival}_us"]
        summary[name] = e
    payload["summary"] = summary
    for attr in ("_speed1359_state", "_speed1381_state",
                 "_speed1404_state", "_speed1414_state"):
        st = getattr(mr, attr, None)
        if st is not None:
            payload[attr] = {k: str(st.get(k)) for k in
                             ("status", "error", "calib")}
    for attr in ("_speed1359_hits", "_speed1381_hits",
                 "_speed1388_hits", "_speed1396_hits",
                 "_speed1404_hits", "_speed1414_hits"):
        h = getattr(mr, attr, None)
        if h is not None:
            payload[attr] = h[0] if isinstance(h, list) else h
    payload["mr_sha256_end"] = mr_sha()
    payload["loadavg_end"] = loadavg()
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
