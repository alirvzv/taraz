#!/usr/bin/env python3
# غلام: بنچ گام ۱۳۹۶ — صندلی بالای لاغر fft+sum/mean
"""Lane-3 speed bench, step 1396: lean top _exec seat for
small fft (step 1381 form) and ready-vector sum/mean
(step 1388 form). Taraz runs A/B/A in one process by
toggling mr._speed1396_enabled (pre = full predecessor
stack plus one flag check); NumPy arms interleave inside
every arm block. Batch medians (2000 calls/batch, 15
batches/arm, process_time), checksums asserted. Controls:
scalar loop, sum n=8 (delegate), matrix sum, fft n=4096
(delegate). NumPy sum is float64 pairwise, NOT Taraz's
long-double rounding contract: a floor reference, not
same-semantics; NumPy fft is the same transform without
Taraz's tiny-component snap. Octave: single-shot tic/toc
median of 7 in 3 fresh processes. Julia sum: batches of
2000 with loop-invariant defeat (step 1388 method);
Julia fft needs FFTW and is reported absent if the
package is not installed, never invented. Loadavg
stamped; absolute numbers under parallel-lane load are
not definitive, in-run ratios are the witness. JSON on
stdout."""
import os
import sys

for _k in ("TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1381_SYNC"):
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

X16 = np.sin(np.arange(1, 17, dtype=float)).reshape(1, -1)
X64 = np.sin(np.arange(1, 65, dtype=float)).reshape(1, -1)
VV = np.arange(1, 2001, dtype=float)

FORMS = {
    # name: (setup, stmt, var, checksum_fn, numpy_fn)
    "fft16": ("x=sin(1:16);", "y=fft(x);", "y",
              lambda v: float(np.real(np.asarray(v).ravel()[0])),
              lambda: np.fft.fft(X16)),
    "fft64": ("x=sin(1:64);", "y=fft(x);", "y",
              lambda v: float(np.real(np.asarray(v).ravel()[0])),
              lambda: np.fft.fft(X64)),
    "sum2000": ("vv=1:2000;", "out=sum(vv);", "out",
                lambda v: float(np.asarray(v).sum()),
                lambda: np.sum(VV)),
    "mean2000": ("vv=1:2000;", "out=mean(vv);", "out",
                 lambda v: float(np.asarray(v).sum()),
                 lambda: np.mean(VV)),
    "sum20000": ("vv=1:20000;", "out=sum(vv);", "out",
                 lambda v: float(np.asarray(v).sum()),
                 lambda: np.sum(np.arange(1, 20001,
                                          dtype=float))),
    "sum8_control": ("vv=1:8;", "out=sum(vv);", "out",
                     lambda v: float(np.asarray(v).sum()), None),
    "matrix_sum_control": ("mm=reshape(1:4000,40,100);",
                           "out=sum(mm);", "out",
                           lambda v: float(
                               np.asarray(v).sum()), None),
    "fft4096_control": ("x=sin(1:4096);", "y=fft(x);", "y",
                        lambda v: float(np.real(
                            np.asarray(v).ravel()[0])), None),
    "scalar_loop_control": (None,
                            "s=0; for i=1:2000, s=s+i; end",
                            "s",
                            lambda v: float(
                                np.asarray(v).sum()), None),
}
BATCH = {"fft4096_control": 200, "scalar_loop_control": 200,
         "matrix_sum_control": 500}


def loadavg():
    return [float(v) for v in
            open("/proc/loadavg").read().split()[:3]]


def taraz_numpy(reps=15):
    mr.run_source("x=1;")  # ext load
    flag = mr._speed1396_enabled
    its, progs = {}, {}
    for name, (setup, src, _v, _c, _f) in FORMS.items():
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
    ns = {a: {k: [] for k in FORMS if FORMS[k][4]}
          for a in arms}
    names = list(FORMS)
    for rep in range(reps):
        order = arms[rep % 3:] + arms[:rep % 3]
        for arm in order:
            flag[0] = arm == "post"
            for name in names:
                n = BATCH.get(name, 2000)
                it, prog = its[name], progs[name]
                f = FORMS[name][4]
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
    flag[0] = True
    out = {}
    for name, (_s, _src, var, chk, f) in FORMS.items():
        its[name].run(progs[name])
        e = {"check": chk(its[name].env[var])}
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
    for attr in ("_speed1359_state", "_speed1381_state",
                 "_speed1396_state"):
        st = getattr(mr, attr, None)
        if st is not None:
            out[attr] = {k: str(st.get(k)) for k in
                         ("status", "error", "calib")}
    for attr in ("_speed1381_hits", "_speed1388_hits",
                 "_speed1396_hits"):
        h = getattr(mr, attr, None)
        if h is not None:
            out[attr] = h[0]
    return out


def octave_arms():
    if not OCTAVE:
        return "not measured: absent"
    cases = {
        "fft16": ("x=sin(1:16);", "y=fft(x);", "real(y(1))"),
        "sum2000": ("vv=1:2000;", "out=sum(vv);", "out"),
    }
    out = {}
    for name, (setup, call, chk) in cases.items():
        src = (f"{setup} ts=zeros(1,7); for r=1:7, tic; "
               f"{call} ts(r)=toc; end; "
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
vv = collect(1.0:2000)
sum(vv)
ts = Float64[]
for r in 1:7
    vv[1] = 1.0
    t0 = time_ns()
    s = 0.0
    for k in 1:2000
        vv[1] += 1.0  # defeat loop-invariant hoisting
        s += sum(vv)
    end
    push!(ts, (time_ns() - t0) / 2000 / 1000)
    r == 1 && println("sum2000 check ", s / 2000)
end
println("sum2000 ", median(ts))
try
    using FFTW
    x = sin.(1.0:16)
    fft(x)
    ts2 = Float64[]
    for r in 1:7
        t0 = time_ns()
        s = 0.0
        for k in 1:2000
            x[1] += 1e-9
            s += real(fft(x)[1])
        end
        push!(ts2, (time_ns() - t0) / 2000 / 1000)
        r == 1 && println("fft16 check ", s / 2000)
    end
    println("fft16 ", median(ts2))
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


def main():
    payload = {
        "step": 1396,
        "time": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "head": subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "julia": JULIA or "absent (not measured)",
        "octave": OCTAVE or "absent",
        "nproc": os.cpu_count(),
        "loadavg_start": loadavg(),
    }
    payload["forms"] = taraz_numpy()
    payload["loadavg_after_forms"] = loadavg()
    payload["octave_forms"] = octave_arms()
    payload["julia_forms"] = julia_arms()
    payload["loadavg_end"] = loadavg()
    for name in ("fft16", "sum2000"):
        e = payload["forms"][name]
        cur = e["taraz_post_us_median"]
        if isinstance(payload["octave_forms"], dict):
            e["ratio_vs_octave_post"] = cur / payload[
                "octave_forms"][name]["octave_us_median"]
        jf = payload["julia_forms"].get(name) \
            if isinstance(payload["julia_forms"], dict) \
            else None
        if isinstance(jf, dict):
            e["ratio_vs_julia_post"] = cur / jf[
                "julia_us_median"]
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
