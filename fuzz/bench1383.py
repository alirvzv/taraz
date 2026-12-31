#!/usr/bin/env python3
"""Lane-5 competitor re-measure, step 1383 (2026-12-31).

Scope (same-script forms of steps 1368/1376): ready-vector
sum(vv) n=2000, struct fused build and build+scalar-read
n=2000, FFT n=16 and n=64, startup disp(1+1). Arms: Taraz vs
GNU Octave (same MATLAB source) vs NumPy where applicable.
Julia is not on PATH this run and is not measured; MATLAB
absent; no invented numbers. Method as step 1368: Taraz
parsed program / mr.run_source, process_time, median of 41
rotated interleaved rounds; Octave median of 7 in 3 fresh
processes, setup untimed; FFT per call from batches of 2000,
7 interleaved batches; startup 7 rotated rounds, wall+CPU.
Kernels warm via TARAZ_SPEED1348_SYNC=1 and
TARAZ_SPEED1366_SYNC=1; cold build not measured. Checksums
asserted. Loadavg stamped: other lanes run in parallel, so
ratios are order-of-magnitude, not clean-room. JSON on stdout.
No product code touched."""
import os
import sys

os.environ.setdefault("TARAZ_SPEED1348_SYNC", "1")
os.environ.setdefault("TARAZ_SPEED1366_SYNC", "1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import datetime  # noqa: E402
import json  # noqa: E402
import resource  # noqa: E402
import shutil  # noqa: E402
import statistics  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

import mr  # noqa: E402

JULIA = shutil.which("julia")  # PATH only; absent this run
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
MATLAB = shutil.which("matlab")

STRUCT_FORMS = {
    "struct_fused_build": "for i=1:2000, st(i).x=i; st(i).y=2*i; end",
    "struct_fused_scalarread":
        "for i=1:2000, st(i).x=i; st(i).y=2*i; end"
        "; s=0; for i=1:2000, s=s+st(i).x; end",
}


def loadavg():
    return [float(v) for v in open("/proc/loadavg").read().split()[:3]]


def sum_vec(rounds=41):
    mr.run_source("x=1;")
    it = mr.Interpreter()
    it.run(mr.parse_source("vv=1:2000;"))
    prog = mr.parse_source("out=sum(vv);")
    for _ in range(3):
        it.run(prog)
    vv_np = np.arange(1, 2001, dtype=float)
    tar_ts, np_ts = [], []
    for r in range(rounds):
        arms = [("taraz", lambda: it.run(prog)),
                ("numpy", lambda: float(np.sum(vv_np)))]
        if r % 2:
            arms.reverse()
        for label, fn in arms:
            t0 = time.process_time()
            fn()
            (tar_ts if label == "taraz" else np_ts).append(
                time.process_time() - t0)
    it.run(prog)
    chk = float(np.asarray(it.env["out"], dtype=float).sum())
    assert chk == 2001000.0, chk
    tar = statistics.median(tar_ts) * 1e6
    npy = statistics.median(np_ts) * 1e6
    return {"taraz_us_median": tar, "taraz_us_min": min(tar_ts) * 1e6,
            "numpy_us_median": npy, "ratio_vs_numpy": tar / npy,
            "check": chk}


def struct_timing(rounds=41):
    for src in STRUCT_FORMS.values():
        for _ in range(5):
            mr.run_source(src)
    tar_all = {k: [] for k in STRUCT_FORMS}
    names = list(STRUCT_FORMS)
    for r in range(rounds):
        order = names[r % len(names):] + names[:r % len(names)]
        for name in order:
            t0 = time.process_time()
            mr.run_source(STRUCT_FORMS[name])
            tar_all[name].append(time.process_time() - t0)
    out = {}
    for name, src in STRUCT_FORMS.items():
        if name.endswith("scalarread"):
            env = mr.run_source(src).env
            check = [float(np.asarray(env["s"]).ravel()[0])]
        else:
            tail = "; out=[length(st) sum([st.x]) sum([st.y])];"
            env = mr.run_source(src + tail).env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        out[name] = {"taraz_us_median":
                     statistics.median(tar_all[name]) * 1e6,
                     "taraz_us_min": min(tar_all[name]) * 1e6,
                     "check_taraz": check}
    if OCTAVE:
        chk_tail = {
            "struct_fused_scalarread":
                "printf('%.17g %.17g\\n', ts_med, s);",
        }
        default_tail = ("printf('%.17g %d %d %d\\n', ts_med,"
                        " length(st), sum([st.x]), sum([st.y]));")
        for name, src in STRUCT_FORMS.items():
            oc = ("ts=zeros(1,7); for r=1:7, clear st s out; tic; "
                  + src + "; ts(r)=toc; end; ts_med=median(ts); "
                  + chk_tail.get(name, default_tail))
            ts, check = [], None
            for _ in range(3):
                r = subprocess.run(
                    [OCTAVE, "--no-gui", "--quiet", "--eval", oc],
                    capture_output=True, text=True, timeout=300)
                if r.returncode != 0:
                    raise RuntimeError(f"octave {name}: "
                                       + r.stderr[-500:])
                parts = r.stdout.strip().split()
                ts.append(float(parts[0]))
                check = " ".join(parts[1:])
            med = statistics.median(ts) * 1e6
            out[name]["octave_us_median"] = med
            out[name]["check_octave"] = check
            out[name]["ratio_vs_octave"] = (
                out[name]["taraz_us_median"] / med)
    return out


def fft_n(n):
    x = np.sin(np.arange(1, n + 1, dtype=float))
    it = mr.Interpreter()
    it.env["x"] = x.reshape(1, -1)
    prog = mr.parse_source("y = fft(x);")
    it.run(prog)
    reps, tar_ts, np_ts = 2000, [], []
    for r in range(7):
        arms = [("taraz", lambda: it.run(prog)),
                ("numpy", lambda: np.fft.fft(x))]
        if r % 2:
            arms.reverse()
        for label, fn in arms:
            t0 = time.process_time()
            for _ in range(reps):
                fn()
            dt = (time.process_time() - t0) / reps * 1e6
            (tar_ts if label == "taraz" else np_ts).append(dt)
    tar, npy = statistics.median(tar_ts), statistics.median(np_ts)
    return {"taraz_us_per_call_median": tar,
            "numpy_us_per_call_median": npy,
            "ratio_vs_numpy": tar / npy,
            "check_taraz_real_y1": float(np.real(
                np.asarray(it.env["y"]).ravel()[0])),
            "check_numpy_real_y1": float(np.real(np.fft.fft(x)[0]))}


def octave_bench():
    if not OCTAVE:
        return "not measured: absent (octave/octave-cli not found)"
    out = {}
    oc = ("vv=1:2000; ts=zeros(1,7); for r=1:7, tic; out=sum(vv); "
          "ts(r)=toc; end; printf('%.17g %.17g\\n', median(ts), out);")
    ts, chk = [], None
    for _ in range(3):
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                            "--eval", oc], capture_output=True,
                           text=True, timeout=300)
        if r.returncode != 0:
            raise RuntimeError("octave sum: " + r.stderr[-500:])
        a, b = r.stdout.strip().split()
        ts.append(float(a)); chk = float(b)
    out["sum_vec"] = {"octave_us_median": statistics.median(ts) * 1e6,
                      "check": chk}
    for n in (16, 64):
        oc = (f"x=sin(1:{n}); y=fft(x); ts=zeros(1,7); "
              "for r=1:7, tic; for k=1:2000, y=fft(x); end; "
              "ts(r)=toc/2000; end; "
              "printf('%.17g %.17g\\n', median(ts), real(y(1)));")
        ts, chk = [], None
        for _ in range(3):
            r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                                "--eval", oc], capture_output=True,
                               text=True, timeout=300)
            if r.returncode != 0:
                raise RuntimeError(f"octave fft{n}: "
                                   + r.stderr[-500:])
            a, b = r.stdout.strip().split()
            ts.append(float(a)); chk = float(b)
        out[f"fft{n}"] = {"octave_us_median":
                          statistics.median(ts) * 1e6, "check": chk}
    return out


def startup():
    cmds = {"taraz": [sys.executable,
                      os.path.join(ROOT, "taraz_cli.py"),
                      "-e", "disp(1+1)"],
            "python": [sys.executable, "-c", "print(1+1)"]}
    if OCTAVE:
        cmds["octave"] = [OCTAVE, "--no-gui", "--quiet",
                          "--eval", "disp(1+1)"]
    data = {k: {"walls": [], "cpus": [], "output": None}
            for k in cmds}
    names = list(cmds)
    for r in range(7):
        order = names[r % len(names):] + names[:r % len(names)]
        for name in order:
            before = resource.getrusage(resource.RUSAGE_CHILDREN)
            t0 = time.time()
            res = subprocess.run(cmds[name], capture_output=True,
                                 text=True, timeout=120)
            data[name]["walls"].append(time.time() - t0)
            after = resource.getrusage(resource.RUSAGE_CHILDREN)
            data[name]["cpus"].append(
                (after.ru_utime + after.ru_stime)
                - (before.ru_utime + before.ru_stime))
            data[name]["output"] = res.stdout.strip()
            assert res.returncode == 0, (name, res.stderr[-300:])
    out = {k: {"wall_s_median": statistics.median(d["walls"]),
               "cpu_s_median": statistics.median(d["cpus"]),
               "output": d["output"]} for k, d in data.items()}
    for ref in ("python", "octave"):
        if ref in out:
            out[f"ratio_cpu_vs_{ref}"] = (
                out["taraz"]["cpu_s_median"] / out[ref]["cpu_s_median"])
            out[f"ratio_wall_vs_{ref}"] = (
                out["taraz"]["wall_s_median"]
                / out[ref]["wall_s_median"])
    return out


def main():
    payload = {
        "step": 1383,
        "time": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "head": subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "julia_on_path": JULIA or "absent (not on PATH; not measured)",
        "octave": OCTAVE or "absent",
        "matlab": MATLAB or "absent",
        "nproc": os.cpu_count(),
        "loadavg_start": loadavg(),
    }
    payload["sum_vec"] = sum_vec()
    payload["loadavg_after_sum"] = loadavg()
    payload["struct"] = struct_timing()
    payload["loadavg_after_struct"] = loadavg()
    payload["fft16"] = fft_n(16)
    payload["fft64"] = fft_n(64)
    payload["loadavg_after_fft"] = loadavg()
    payload["octave_forms"] = octave_bench()
    payload["loadavg_after_octave"] = loadavg()
    payload["startup"] = startup()
    payload["loadavg_end"] = loadavg()
    payload["_kernels"] = {
        "1348": {k: str(getattr(mr, "_speed1348_state", {}).get(k))
                 for k in ("status", "error")},
        "1366": {k: str(getattr(mr, "_speed1366_state", {}).get(k))
                 for k in ("status", "error")},
    }
    if isinstance(payload["octave_forms"], dict):
        of = payload["octave_forms"]
        if "sum_vec" in of:
            m = of["sum_vec"]["octave_us_median"]
            payload["sum_vec"]["octave_us_median"] = m
            payload["sum_vec"]["ratio_vs_octave"] = (
                payload["sum_vec"]["taraz_us_median"] / m)
        for key in ("fft16", "fft64"):
            if key in of:
                m = of[key]["octave_us_median"]
                payload[key]["octave_us_per_call_median"] = m
                payload[key]["ratio_vs_octave"] = (
                    payload[key]["taraz_us_per_call_median"] / m)
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
