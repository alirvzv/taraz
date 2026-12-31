#!/usr/bin/env python3
"""Lane-3 speed bench, step 1388: prepared-vector sum/mean
(n=2000, n=20000) re-measured same-script interleaved against
NumPy, plus Octave (same MATLAB source) and Julia
(~/.juliaup/bin/julia when present). If
ext/speed/ext_speed1388.py is loaded, Taraz runs A/B/A in one
process by toggling mr._speed1388_enabled (pre = full current
stack plus one flag check); NumPy arms interleave inside every
block. Controls: fft n=16 (batch), scalar loop, sum n=8
(delegate), matrix sum. Checksums asserted every arm. NumPy
sum/mean is float64 pairwise, NOT Taraz's long-double rounding
contract: a floor reference, not same-semantics. Octave:
single-shot tic/toc median of 7 in 3 fresh processes (step
1383 method). Julia: batches of 2000, median of 7 batches in
3 fresh processes. Loadavg stamped; absolute numbers under
parallel-lane load are not definitive, in-run ratios are the
witness. JSON on stdout."""
import os
import sys

for _k in ("TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1366_SYNC",
           "TARAZ_SPEED1381_SYNC", "TARAZ_SPEED1388_SYNC"):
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

FORMS = {
    "sum2000": ("vv=1:2000;", "out=sum(vv);", "out", 2001000.0,
                np.arange(1, 2001, dtype=float), np.sum),
    "mean2000": ("vv=1:2000;", "out=mean(vv);", "out", 1000.5,
                 np.arange(1, 2001, dtype=float), np.mean),
    "sum20000": ("vv=1:20000;", "out=sum(vv);", "out",
                 200010000.0, np.arange(1, 20001, dtype=float),
                 np.sum),
    "sum8_control": ("vv=1:8;", "out=sum(vv);", "out", 36.0,
                     None, None),
    "matrix_sum_control": ("mm=reshape(1:4000,40,100);",
                           "out=sum(mm);", "out", 8002000.0,
                           None, None),
    "scalar_loop_control": (None, "s=0; for i=1:2000, s=s+i; end",
                            "s", 2001000.0, None, None),
}


def loadavg():
    return [float(v) for v in open("/proc/loadavg").read().split()[:3]]


def taraz_numpy(rounds=61):
    mr.run_source("x=1;")  # ext load
    flag = getattr(mr, "_speed1388_enabled", None)
    arms = ("pre", "post", "pre2") if flag is not None else ("cur",)
    its, progs = {}, {}
    for name, (setup, src, _v, _e, _a, _f) in FORMS.items():
        it = mr.Interpreter()
        if setup:
            it.run(mr.parse_source(setup))
        its[name] = it
        progs[name] = mr.parse_source(src)
    for name in FORMS:
        for _ in range(8):
            its[name].run(progs[name])
            a, f = FORMS[name][4], FORMS[name][5]
            if f is not None:
                f(a)
    ts = {a: {k: [] for k in FORMS} for a in arms}
    ns = {a: {k: [] for k in FORMS if FORMS[k][5]} for a in arms}
    names = list(FORMS)
    for arm in arms:
        if flag is not None:
            flag[0] = arm == "post"
        for r in range(rounds):
            order = names[r % len(names):] + names[:r % len(names)]
            for name in order:
                a, f = FORMS[name][4], FORMS[name][5]
                pair = ("taraz", "numpy") if r % 2 == 0 \
                    else ("numpy", "taraz")
                for which in pair:
                    if which == "taraz":
                        t0 = time.process_time()
                        its[name].run(progs[name])
                        ts[arm][name].append(
                            time.process_time() - t0)
                    elif f is not None:
                        t0 = time.process_time()
                        f(a)
                        ns[arm][name].append(
                            time.process_time() - t0)
    if flag is not None:
        flag[0] = True
    out = {}
    for name, (_s, _src, var, exp, a, f) in FORMS.items():
        its[name].run(progs[name])
        chk = float(np.asarray(its[name].env[var],
                               dtype=float).sum())
        assert chk == exp, (name, chk)
        e = {"check": chk}
        for arm in arms:
            e[f"taraz_{arm}_us_median"] = \
                statistics.median(ts[arm][name]) * 1e6
            e[f"taraz_{arm}_us_min"] = min(ts[arm][name]) * 1e6
            if f is not None:
                e[f"numpy_{arm}_us_median"] = \
                    statistics.median(ns[arm][name]) * 1e6
                e[f"ratio_vs_numpy_{arm}"] = (
                    e[f"taraz_{arm}_us_median"]
                    / e[f"numpy_{arm}_us_median"])
        if f is not None:
            assert float(f(a)) == exp
        if flag is not None:
            e["post_vs_pre"] = (e["taraz_pre_us_median"]
                                / e["taraz_post_us_median"])
            e["post_vs_pre2"] = (e["taraz_pre2_us_median"]
                                 / e["taraz_post_us_median"])
        out[name] = e
    # fft16 control, batches of 2000
    x = np.sin(np.arange(1, 17, dtype=float))
    it = mr.Interpreter()
    it.env["x"] = x.reshape(1, -1).copy()
    prog = mr.parse_source("y = fft(x);")
    it.run(prog)
    fts = {a: [] for a in arms}
    for arm in arms:
        if flag is not None:
            flag[0] = arm == "post"
        for _ in range(7):
            t0 = time.process_time()
            for _ in range(2000):
                it.run(prog)
            fts[arm].append((time.process_time() - t0) / 2000 * 1e6)
    if flag is not None:
        flag[0] = True
    it.run(prog)
    e = {"check": float(np.real(np.asarray(it.env["y"]).ravel()[0]))}
    for arm in arms:
        e[f"taraz_{arm}_us_median"] = statistics.median(fts[arm])
    if flag is not None:
        e["post_vs_pre"] = (e["taraz_pre_us_median"]
                            / e["taraz_post_us_median"])
    out["fft16_control"] = e
    for attr in ("_speed1359_state", "_speed1381_state",
                 "_speed1388_state"):
        st = getattr(mr, attr, None)
        if st is not None:
            out[attr] = {k: str(st.get(k)) for k in
                         ("status", "error", "calib")}
    for attr in ("_speed1359_hits", "_speed1388_hits"):
        h = getattr(mr, attr, None)
        if h is not None:
            out[attr] = h[0]
    return out


def octave_arms():
    if not OCTAVE:
        return "not measured: absent"
    cases = {
        "sum2000": "vv=1:2000; out=sum(vv);",
        "mean2000": "vv=1:2000; out=mean(vv);",
        "sum20000": "vv=1:20000; out=sum(vv);",
    }
    out = {}
    for name, stmt in cases.items():
        setup, call = stmt.split("; ", 1)
        src = (f"{setup}; ts=zeros(1,7); for r=1:7, tic; {call} "
               "ts(r)=toc; end; "
               "printf('%.17g %.17g\\n', median(ts), out);")
        ts, chk = [], None
        for _ in range(3):
            r = subprocess.run(
                [OCTAVE, "--no-gui", "--quiet", "--eval", src],
                capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                raise RuntimeError(f"octave {name}: "
                                   + r.stderr[-500:])
            a, b = r.stdout.strip().split()
            ts.append(float(a))
            chk = float(b)
        out[name] = {"octave_us_median":
                     statistics.median(ts) * 1e6, "check": chk}
    return out


def julia_arms():
    if not JULIA:
        return "not measured: absent"
    src = r"""
using Statistics
for (name, n, f) in (("sum2000", 2000, sum),
                     ("mean2000", 2000, mean),
                     ("sum20000", 20000, sum))
    vv = collect(1.0:n)
    f(vv)
    ts = Float64[]
    for r in 1:7
        vv[1] = 1.0
        t0 = time_ns()
        s = 0.0
        for k in 1:2000
            vv[1] += 1.0  # defeat loop-invariant hoisting
            s += f(vv)
        end
        push!(ts, (time_ns() - t0) / 2000 / 1000)
        r == 1 && println(name, " check ", s / 2000)
    end
    println(name, " ", median(ts))
end
"""
    runs = {}
    for _ in range(3):
        r = subprocess.run([JULIA, "--startup-file=no", "-e", src],
                           capture_output=True, text=True,
                           timeout=600)
        if r.returncode != 0:
            raise RuntimeError("julia: " + r.stderr[-500:])
        for line in r.stdout.strip().splitlines():
            p = line.split()
            if len(p) == 3 and p[1] == "check":
                runs.setdefault(p[0], {})["check"] = float(p[2])
            elif len(p) == 2:
                runs.setdefault(p[0], {}).setdefault(
                    "us", []).append(float(p[1]))
    return {k: {"julia_us_median": statistics.median(v["us"]),
                "check": v["check"]} for k, v in runs.items()}


def main():
    payload = {
        "step": 1388,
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
    arm = "post" if "taraz_post_us_median" in \
        payload["forms"]["sum2000"] else "cur"
    for name in ("sum2000", "mean2000", "sum20000"):
        e = payload["forms"][name]
        cur = e[f"taraz_{arm}_us_median"]
        if isinstance(payload["octave_forms"], dict):
            e["ratio_vs_octave"] = cur / payload["octave_forms"][
                name]["octave_us_median"]
        if isinstance(payload["julia_forms"], dict):
            e["ratio_vs_julia"] = cur / payload["julia_forms"][
                name]["julia_us_median"]
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
