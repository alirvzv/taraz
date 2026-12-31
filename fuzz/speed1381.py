#!/usr/bin/env python3
"""Lane-3 speed bench, step 1381: same-script benchmark of HEAD
(step1378) for ready-vector sum/mean (n=2000, n=20000), struct
scalar read (ready + fused build+read), FFT n=16/64, against
Octave (same MATLAB source) and NumPy (native equivalent).
Julia is not on PATH in this environment and is not measured;
no Julia number is invented here.

Taraz: parsed program on its own interpreter, setup untimed,
process_time, median of 41 rotated interleaved rounds after
warmup; struct build+read via mr.run_source (step-1366/1368
method, parse included). FFT per call from batches of 2000,
7 interleaved batches, Taraz vs NumPy. Octave: median of 7
tic/toc reps in 3 fresh processes (FFT batched 2000 inside
tic, divided). NumPy sum/mean is float64 pairwise -- NOT the
same rounding contract as Taraz long-double accumulation, so
its ratio is a floor reference, not same-semantics. Struct
scalar read has no same-semantics NumPy arm (sequential
accumulation); none is fabricated.

If ext/speed/ext_speed1381.py is loaded, Taraz forms run
A/B/A in one process by toggling mr._speed1381_enabled
(pre = full current stack plus one flag check). Checksums
asserted every arm. Loadavg stamped; absolute numbers under
parallel-lane load are not definitive, in-run ratios are the
witness. JSON on stdout."""
import os
import sys

os.environ.setdefault("TARAZ_SPEED1359_SYNC", "1")
os.environ.setdefault("TARAZ_SPEED1366_SYNC", "1")
os.environ.setdefault("TARAZ_SPEED1381_SYNC", "1")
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
JULIA_ON_PATH = shutil.which("julia")

# name: (setup, program, checksum env var, expected sum)
FORMS = {
    "sum2000": ("vv=1:2000;", "out=sum(vv);", "out", 2001000.0),
    "mean2000": ("vv=1:2000;", "out=mean(vv);", "out", 1000.5),
    "sum20000": ("vv=1:20000;", "out=sum(vv);", "out",
                 200010000.0),
    "mean20000": ("vv=1:20000;", "out=mean(vv);", "out",
                  10000.5),
    "struct_read_ready": (
        "for i=1:2000, st(i).x=i; st(i).y=2*i; end",
        "s=0; for i=1:2000, s=s+st(i).x; end", "s", 2001000.0),
    "control_scalar_loop": (
        None, "s=0; for i=1:2000, s=s+i; end", "s", 2001000.0),
}
STRUCT_BUILD_READ = ("for i=1:2000, st(i).x=i; st(i).y=2*i; end"
                     "; s=0; for i=1:2000, s=s+st(i).x; end")


def loadavg():
    return [float(v) for v in open("/proc/loadavg").read().split()[:3]]


def taraz_forms(rounds=41):
    mr.run_source("x=1;")  # ext load
    flag = getattr(mr, "_speed1381_enabled", None)
    arms = ("pre", "post", "pre2") if flag is not None else ("cur",)
    its, progs = {}, {}
    for name, (setup, src, _v, _e) in FORMS.items():
        it = mr.Interpreter()
        if setup:
            it.run(mr.parse_source(setup))
        its[name] = it
        progs[name] = mr.parse_source(src)
    for name in FORMS:
        for _ in range(5):
            its[name].run(progs[name])
    ts = {a: {k: [] for k in FORMS} for a in arms}
    names = list(FORMS)
    for arm in arms:
        if flag is not None:
            flag[0] = arm == "post"
        for r in range(rounds):
            order = names[r % len(names):] + names[:r % len(names)]
            for name in order:
                t0 = time.process_time()
                its[name].run(progs[name])
                ts[arm][name].append(time.process_time() - t0)
    if flag is not None:
        flag[0] = True
    out = {}
    for name, (_s, _src, var, exp) in FORMS.items():
        its[name].run(progs[name])
        chk = float(np.asarray(its[name].env[var],
                               dtype=float).sum())
        assert chk == exp, (name, chk)
        e = {"check": chk}
        for arm in arms:
            e[f"taraz_{arm}_us_median"] = \
                statistics.median(ts[arm][name]) * 1e6
            e[f"taraz_{arm}_us_min"] = min(ts[arm][name]) * 1e6
        if flag is not None:
            e["post_vs_pre"] = (e["taraz_pre_us_median"]
                                / e["taraz_post_us_median"])
        out[name] = e
    # struct fused build+read, run_source (parse included)
    for _ in range(5):
        mr.run_source(STRUCT_BUILD_READ)
    ts2 = {a: [] for a in arms}
    for arm in arms:
        if flag is not None:
            flag[0] = arm == "post"
        for _ in range(rounds):
            t0 = time.process_time()
            mr.run_source(STRUCT_BUILD_READ)
            ts2[arm].append(time.process_time() - t0)
    if flag is not None:
        flag[0] = True
    env = mr.run_source(STRUCT_BUILD_READ).env
    chk = float(np.asarray(env["s"], dtype=float).ravel()[0])
    assert chk == 2001000.0, chk
    e = {"check": chk}
    for arm in arms:
        e[f"taraz_{arm}_us_median"] = \
            statistics.median(ts2[arm]) * 1e6
    if flag is not None:
        e["post_vs_pre"] = (e["taraz_pre_us_median"]
                            / e["taraz_post_us_median"])
    out["struct_build_read"] = e
    for attr in ("_speed1359_state", "_speed1366_state",
                 "_speed1381_state"):
        st = getattr(mr, attr, None)
        if st is not None:
            out[attr] = {k: str(st.get(k)) for k in
                         ("status", "error", "calib")}
    return out


def numpy_arms(rounds=41):
    arms = {
        "sum2000": (np.arange(1, 2001, dtype=float), np.sum),
        "mean2000": (np.arange(1, 2001, dtype=float), np.mean),
        "sum20000": (np.arange(1, 20001, dtype=float), np.sum),
        "mean20000": (np.arange(1, 20001, dtype=float), np.mean),
    }
    ts = {k: [] for k in arms}
    names = list(arms)
    for k in names:
        a, f = arms[k]
        for _ in range(5):
            f(a)
    for r in range(rounds):
        order = names[r % len(names):] + names[:r % len(names)]
        for name in order:
            a, f = arms[name]
            t0 = time.process_time()
            f(a)
            ts[name].append(time.process_time() - t0)
    return {k: {"numpy_f64_us_median":
                statistics.median(ts[k]) * 1e6,
                "check": float(arms[k][1](arms[k][0]))}
            for k in names}


def fft_arms():
    mr.run_source("x=1;")
    flag = getattr(mr, "_speed1381_enabled", None)
    out = {}
    for n in (16, 64, 4096):
        x = np.sin(np.arange(1, n + 1, dtype=float))
        it = mr.Interpreter()
        it.env["x"] = x.reshape(1, -1).copy()
        prog = mr.parse_source("y = fft(x);")
        it.run(prog)
        reps = 2000 if n < 2048 else 200
        labels = ["numpy"]
        if flag is not None:
            labels += ["pre", "post", "pre2"]
        else:
            labels += ["cur"]
        ts = {k: [] for k in labels}
        for r in range(7):
            order = labels[r % len(labels):] + labels[:r % len(labels)]
            for label in order:
                if flag is not None and label != "numpy":
                    flag[0] = label == "post"
                fn = (lambda: np.fft.fft(x)) if label == "numpy" \
                    else (lambda: it.run(prog))
                t0 = time.process_time()
                for _ in range(reps):
                    fn()
                ts[label].append((time.process_time() - t0)
                                 / reps * 1e6)
        if flag is not None:
            flag[0] = True
            it.run(prog)
        e = {f"{k}_us_per_call_median": statistics.median(ts[k])
             for k in labels}
        e["check_taraz_real_y1"] = float(
            np.real(np.asarray(it.env["y"]).ravel()[0]))
        e["check_numpy_real_y1"] = float(np.real(np.fft.fft(x)[0]))
        cur = e.get("post_us_per_call_median",
                    e.get("cur_us_per_call_median"))
        e["ratio_vs_numpy"] = cur / e["numpy_us_per_call_median"]
        if flag is not None:
            e["post_vs_pre"] = (e["pre_us_per_call_median"]
                                / e["post_us_per_call_median"])
        out[f"fft{n}"] = e
    return out


def octave_arms():
    if not OCTAVE:
        return "not measured: absent"
    cases = {
        "sum2000": ("vv=1:2000; ts=zeros(1,7); for r=1:7, tic; "
                    "out=sum(vv); ts(r)=toc; end; "
                    "printf('%.17g %.17g\\n', median(ts), out);"),
        "mean2000": ("vv=1:2000; ts=zeros(1,7); for r=1:7, tic; "
                     "out=mean(vv); ts(r)=toc; end; "
                     "printf('%.17g %.17g\\n', median(ts), out);"),
        "sum20000": ("vv=1:20000; ts=zeros(1,7); for r=1:7, tic; "
                     "out=sum(vv); ts(r)=toc; end; "
                     "printf('%.17g %.17g\\n', median(ts), out);"),
        "mean20000": ("vv=1:20000; ts=zeros(1,7); for r=1:7, tic; "
                      "out=mean(vv); ts(r)=toc; end; "
                      "printf('%.17g %.17g\\n', median(ts), out);"),
        "struct_read_ready": (
            "for i=1:2000, st(i).x=i; st(i).y=2*i; end; "
            "ts=zeros(1,7); for r=1:7, tic; s=0; "
            "for i=1:2000, s=s+st(i).x; end; ts(r)=toc; end; "
            "printf('%.17g %.17g\\n', median(ts), s);"),
        "struct_build_read": (
            "ts=zeros(1,7); for r=1:7, clear st; tic; "
            "for i=1:2000, st(i).x=i; st(i).y=2*i; end; s=0; "
            "for i=1:2000, s=s+st(i).x; end; ts(r)=toc; end; "
            "printf('%.17g %.17g\\n', median(ts), s);"),
        "fft16": ("x=sin(1:16); y=fft(x); ts=zeros(1,7); "
                  "for r=1:7, tic; for k=1:2000, y=fft(x); end; "
                  "ts(r)=toc/2000; end; "
                  "printf('%.17g %.17g\\n', median(ts), real(y(1)));"),
        "fft64": ("x=sin(1:64); y=fft(x); ts=zeros(1,7); "
                  "for r=1:7, tic; for k=1:2000, y=fft(x); end; "
                  "ts(r)=toc/2000; end; "
                  "printf('%.17g %.17g\\n', median(ts), real(y(1)));"),
    }
    out = {}
    for name, src in cases.items():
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


def main():
    payload = {
        "step": 1381,
        "time": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "head": subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "julia_on_path": JULIA_ON_PATH or "absent (not measured)",
        "octave": OCTAVE or "absent",
        "nproc": os.cpu_count(),
        "loadavg_start": loadavg(),
    }
    payload["forms"] = taraz_forms()
    payload["loadavg_after_forms"] = loadavg()
    payload["numpy"] = numpy_arms()
    payload["fft"] = fft_arms()
    st = getattr(mr, "_speed1381_state", None)
    if st is not None:
        payload["speed1381_state_after_fft"] = {
            k: str(st.get(k)) for k in ("status", "error",
                                        "calib")}
        payload["speed1381_hits"] = mr._speed1381_hits[0]
    payload["loadavg_after_fft"] = loadavg()
    payload["octave_forms"] = octave_arms()
    payload["loadavg_end"] = loadavg()
    # ratios vs numpy / octave on current (post if present)
    for name, e in payload["forms"].items():
        if not isinstance(e, dict) or "check" not in e:
            continue
        cur = e.get("taraz_post_us_median",
                    e.get("taraz_cur_us_median"))
        if name in payload["numpy"]:
            e["ratio_vs_numpy_f64"] = (
                cur / payload["numpy"][name]
                ["numpy_f64_us_median"])
        if isinstance(payload["octave_forms"], dict) \
                and name in payload["octave_forms"]:
            e["ratio_vs_octave"] = (
                cur / payload["octave_forms"][name]
                ["octave_us_median"])
    if isinstance(payload["octave_forms"], dict):
        for n in (16, 64):
            o = payload["octave_forms"][f"fft{n}"][
                "octave_us_median"]
            e = payload["fft"][f"fft{n}"]
            e["octave_us_per_call_median"] = o
            cur = e.get("post_us_per_call_median",
                        e.get("cur_us_per_call_median"))
            e["ratio_vs_octave"] = cur / o
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
