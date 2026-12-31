#!/usr/bin/env python3
# غلام: بنچ گام ۱۴۲۱ — کرنل fastcall fft با پروب و تخصیص فیوز
"""Lane-3 speed bench, step 1421: METH_FASTCALL fft
kernel seat above step 1414, sum/mean form verbatim
(flat control). Taraz A/B/A in one process toggling
mr._speed1421_enabled (pre = full predecessor stack
plus flag checks); NumPy arms interleave inside every
arm block. Batch medians (2000 calls/batch, 15
batches/arm, process_time). Sum check is the scalar
(bit-identical across arms), fft check real(y(1)).
NumPy sum is float64 pairwise, NOT Taraz's long-double
contract, a floor reference. Controls: fft n=128 and
sum n=8 (delegate), scalar loop. Octave: in-process
batches of 2000, 15 batches, tic/toc (wall). Julia:
batches of 2000 with loop-invariant defeat. Loadavg
stamped; absolute numbers under parallel-lane load are
not definitive, in-run ratios are the witness. JSON
on stdout."""
import os
import sys

for _k in ("TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1381_SYNC",
           "TARAZ_SPEED1404_SYNC", "TARAZ_SPEED1414_SYNC",
           "TARAZ_SPEED1421_SYNC"):
    os.environ.setdefault(_k, "1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import datetime  # noqa: E402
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


def _x(n):
    return np.sin(np.arange(1, n + 1, dtype=float)).reshape(1, -1)


VV = np.arange(1, 2001, dtype=float)
X16, X32, X64 = _x(16), _x(32), _x(64)
FORMS = {
    "sum2000": ("vv=1:2000;", "out=sum(vv);", "out",
                lambda: np.sum(VV)),
    "mean2000": ("vv=1:2000;", "out=mean(vv);", "out",
                 lambda: np.mean(VV)),
    "fft16": ("x=sin(1:16);", "y=fft(x);", "y",
              lambda: np.fft.fft(X16)),
    "fft32": ("x=sin(1:32);", "y=fft(x);", "y",
              lambda: np.fft.fft(X32)),
    "fft64": ("x=sin(1:64);", "y=fft(x);", "y",
              lambda: np.fft.fft(X64)),
    "fft128_control": ("x=sin(1:128);", "y=fft(x);", "y", None),
    "sum8_control": ("vv=1:8;", "out=sum(vv);", "out", None),
    "scalar_loop_control": (None, "s=0; for i=1:2000, s=s+i; end",
                            "s", None),
}
BATCH = {"scalar_loop_control": 200}


def loadavg():
    return [float(v) for v in
            open("/proc/loadavg").read().split()[:3]]


def taraz_numpy(reps=15):
    mr.run_source("vv=1:2000; out=sum(vv);"
                  " x=sin(1:16); y=fft(x);")  # ext + kernels
    flag = mr._speed1421_enabled
    its, progs = {}, {}
    for name, (setup, src, _v, _f) in FORMS.items():
        it = mr.Interpreter()
        if setup:
            it.run(mr.parse_source(setup))
        its[name] = it
        progs[name] = mr.parse_source(src)
    for name in FORMS:  # warm kernels + caches
        for _ in range(30):
            its[name].run(progs[name])
    arms = ("pre", "post", "pre2")
    ts = {a: {k: [] for k in FORMS} for a in arms}
    ns = {a: {k: [] for k in FORMS if FORMS[k][3]}
          for a in arms}
    names = list(FORMS)
    for rep in range(reps):
        order = arms[rep % 3:] + arms[:rep % 3]
        for arm in order:
            flag[0] = arm == "post"
            for name in names:
                n = BATCH.get(name, 2000)
                it, prog = its[name], progs[name]
                f = FORMS[name][3]
                pair = ("taraz", "numpy") if rep % 2 == 0 \
                    else ("numpy", "taraz")
                for which in pair:
                    if which == "taraz":
                        t0 = time.process_time()
                        for _ in range(n):
                            it.run(prog)
                        ts[arm][name].append(
                            (time.process_time() - t0)
                            / n * 1e6)
                    elif f is not None:
                        t0 = time.process_time()
                        for _ in range(n):
                            f()
                        ns[arm][name].append(
                            (time.process_time() - t0)
                            / n * 1e6)
    out = {}
    for name, (_s, _src, var, f) in FORMS.items():
        checks = {}
        for arm in arms:
            flag[0] = arm == "post"
            its[name].run(progs[name])
            v = np.asarray(its[name].env[var])
            checks[arm] = float(np.real(v.ravel()[0])) \
                if name.startswith("fft") \
                else float(v.sum())
        flag[0] = True
        e = {"check": checks}
        for arm in arms:
            e[f"taraz_{arm}_us_median"] = \
                statistics.median(ts[arm][name])
            e[f"taraz_{arm}_us_min"] = min(ts[arm][name])
            if f is not None:
                e[f"numpy_{arm}_us_median"] = \
                    statistics.median(ns[arm][name])
                e[f"ratio_vs_numpy_{arm}"] = (
                    e[f"taraz_{arm}_us_median"]
                    / e[f"numpy_{arm}_us_median"])
        e["post_vs_pre"] = (e["taraz_pre_us_median"]
                            / e["taraz_post_us_median"])
        e["post_vs_pre2"] = (e["taraz_pre2_us_median"]
                             / e["taraz_post_us_median"])
        out[name] = e
    for attr in ("_speed1359_state", "_speed1404_state",
                 "_speed1414_state",
                 "_speed1421_state"):
        st = getattr(mr, attr, None)
        if st is not None:
            out[attr] = {k: str(st.get(k)) for k in
                         ("status", "error", "calib")}
    for attr in ("_speed1359_hits", "_speed1388_hits",
                 "_speed1396_hits", "_speed1404_hits", "_speed1414_hits",
                 "_speed1421_hits"):
        h = getattr(mr, attr, None)
        if h is not None:
            out[attr] = h[0]
    return out


def octave_arms():
    if not OCTAVE:
        return "not measured: absent"
    cases = {
        "sum2000": ("vv=1:2000;", "out=sum(vv);", "out"),
        "fft16": ("x=sin(1:16);", "y=fft(x);", "real(y(1))"),
    }
    out = {}
    for name, (setup, call, chk) in cases.items():
        # غلام: دسته‌ای درون‌فرایندی، گرم‌کردن دورریختنی
        src = (f"{setup} for w=1:2000, {call} end; "
               f"ts=zeros(1,15); for r=1:15, tic; "
               f"for k=1:2000, {call} end; "
               f"ts(r)=toc/2000; end; "
               f"printf('%.17g %.17g\\n', median(ts), {chk});")
        ts, c = [], None
        for _ in range(3):
            r = subprocess.run(
                [OCTAVE, "--no-gui", "--quiet", "--eval", src],
                capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                raise RuntimeError(f"octave {name}: "
                                   + r.stderr[-500:])
            a, b = r.stdout.strip().split()
            ts.append(float(a))
            c = float(b)
        out[name] = {"octave_us_median":
                     statistics.median(ts) * 1e6, "check": c}
    return out


def julia_arms():
    if not JULIA:
        return "not measured: absent"
    src = r"""
using Statistics
function bench_sum()
    vv = collect(1.0:2000)
    sum(vv)
    ts = Float64[]
    s = 0.0
    for r in 1:15
        vv[1] = 1.0
        t0 = time_ns()
        s = 0.0
        for k in 1:2000
            vv[1] += 1.0
            s += sum(vv)
        end
        push!(ts, (time_ns() - t0) / 2000 / 1000)
    end
    println("sum2000 check ", s / 2000)
    println("sum2000 ", median(ts))
end
bench_sum()
try
    using FFTW
    function bench_fft()
        x = sin.(1.0:16)
        fft(x)
        ts = Float64[]
        s = 0.0
        for r in 1:15
            t0 = time_ns()
            s = 0.0
            for k in 1:2000
                x[1] += 1e-9
                s += real(fft(x)[1])
            end
            push!(ts, (time_ns() - t0) / 2000 / 1000)
        end
        println("fft16 check ", s / 2000)
        println("fft16 ", median(ts))
    end
    bench_fft()
catch e
    println("fft16 absent FFTW")
end
"""
    runs = {}
    for _ in range(3):
        r = subprocess.run([JULIA, "--startup-file=no", "-e",
                            src], capture_output=True,
                           text=True, timeout=600)
        if r.returncode != 0:
            raise RuntimeError("julia: " + r.stderr[-500:])
        for line in r.stdout.strip().splitlines():
            p = line.split()
            if len(p) == 3 and p[1] == "check":
                runs.setdefault(p[0], {})["check"] = float(p[2])
            elif len(p) == 3 and p[1] == "absent":
                runs.setdefault(p[0], {})["absent"] = p[2]
            elif len(p) == 2:
                runs.setdefault(p[0], {}).setdefault(
                    "us", []).append(float(p[1]))
    out = {}
    for k, v in runs.items():
        if "us" in v:
            out[k] = {"julia_us_median":
                      statistics.median(v["us"]),
                      "check": v.get("check")}
        else:
            out[k] = f"not measured: {v.get('absent')}"
    return out


if __name__ == "__main__":
    result = {
        "step": 1421,
        "when": datetime.datetime.now(
            datetime.timezone.utc).isoformat(),
        "loadavg_start": loadavg(),
        "taraz_numpy": taraz_numpy(),
        "octave": octave_arms(),
        "julia": julia_arms(),
        "loadavg_end": loadavg(),
    }
    print(json.dumps(result, indent=1))
