#!/usr/bin/env python3
"""Lane-5 competitor re-measure, step 1390 (2026-12-31).

Scope (same-script forms of steps 1368/1376/1383 plus
matmul100 of step 1354): ready-vector sum(vv) n=2000, struct
fused build and build+scalar-read n=2000, FFT n=16 and n=64,
matmul 100x100 (A=sin((1:100)'*(1:100)), out=A*A), startup
disp(1+1). Arms: Taraz vs GNU Octave 8.4 (same MATLAB source)
vs NumPy where applicable vs Julia located at
~/.juliaup/bin/julia (not on PATH; native equivalents as step
1368, FFT via FFTW). MATLAB absent; no invented numbers.
Method as step 1383: Taraz parsed program / mr.run_source,
process_time, median of 41 rotated interleaved rounds; Octave
median of 7 in 3 fresh processes, setup untimed; Julia 3 fresh
processes, median of 15 in-process reps (struct: median of 7,
step-1368 definitions), FFT per call from batches of 2000
(median of 3 batches per process); Taraz/NumPy FFT 7
interleaved batches of 2000; startup 7 rotated rounds,
wall+CPU. NumPy matmul arm is a@a only (checksum separate).
Kernels warm via TARAZ_SPEED1348_SYNC=1 and
TARAZ_SPEED1366_SYNC=1; cold build not measured. Checksums
asserted/printed. mr.py sha256 stamped at start and end: the
coordinator edits mr.py in parallel (D11), so Taraz numbers
measure the working tree, not a clean HEAD, and a changed
hash mid-run invalidates cross-arm comparison. Loadavg
stamped: other lanes run in parallel, so ratios are
order-of-magnitude, not clean-room. JSON on stdout.
No product code touched."""
import os
import sys

os.environ.setdefault("TARAZ_SPEED1348_SYNC", "1")
os.environ.setdefault("TARAZ_SPEED1366_SYNC", "1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import datetime  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import resource  # noqa: E402
import shutil  # noqa: E402
import statistics  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

import mr  # noqa: E402

JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
MATLAB = shutil.which("matlab")

JULIA_SRC = r"""
function med(f)
    f(); ts = Float64[]; out = nothing
    for _ in 1:15
        GC.gc(); t0 = time_ns(); out = f()
        push!(ts, (time_ns() - t0) / 1e9)
    end
    sort!(ts); (ts[8], out)
end
vv = collect(1.0:2000)
A = sin.((1:100) .* (1:100)')
for (name, f, chk) in [("sum_vec", () -> sum(vv), identity),
                       ("matmul100", () -> A * A, x -> sum(x))]
    t, out = med(f)
    println(name, " ", t, " ", chk(out))
end
using FFTW
for n in (16, 64)
    x = sin.(1:n); fft(x); ts = Float64[]
    for _ in 1:3
        t = @elapsed for i in 1:2000 fft(x) end
        push!(ts, t / 2000)
    end
    sort!(ts)
    println("fft", n, " ", ts[2], " ", real(fft(x)[1]))
end
"""


def _jl_build(expr):
    nt = "NamedTuple{(:x,:y),Tuple{Int,Int}}"
    return (f"const NT={nt}; f()=(a=NT[]; for i in 1:2000 "
            f"push!(a,{expr}) end; a); "
            "function main() f(); ts=Float64[]; out=nothing; "
            "for _ in 1:7 GC.gc(); t0=time_ns(); out=f(); "
            "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
            "println(ts[4]); println(length(out),\" \","
            "sum(v.x for v in out),\" \",sum(v.y for v in out)) "
            "end; main()")


def _jl_scalarread():
    nt = "NamedTuple{(:x,:y),Tuple{Int,Int}}"
    return (f"const NT={nt}; f()=(a=NT[]; for i in 1:2000 "
            "push!(a,(x=i,y=2i)) end; s=0; for i in 1:2000 "
            "s+=a[i].x end; s); "
            "function main() f(); ts=Float64[]; out=nothing; "
            "for _ in 1:7 GC.gc(); t0=time_ns(); out=f(); "
            "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
            "println(ts[4]); println(out) end; main()")


JULIA_STRUCT = {
    "struct_fused_build": _jl_build("(x=i,y=2i)"),
    "struct_fused_scalarread": _jl_scalarread(),
}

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


def matmul100(rounds=41):
    it = mr.Interpreter()
    it.run(mr.parse_source("A=sin((1:100)'*(1:100));"))
    prog = mr.parse_source("out=A*A;")
    for _ in range(3):
        it.run(prog)
    a_np = np.sin(np.outer(np.arange(1, 101), np.arange(1, 101)))
    tar_ts, np_ts = [], []
    for r in range(rounds):
        arms = [("taraz", lambda: it.run(prog)),
                ("numpy", lambda: a_np @ a_np)]
        if r % 2:
            arms.reverse()
        for label, fn in arms:
            t0 = time.process_time()
            fn()
            (tar_ts if label == "taraz" else np_ts).append(
                time.process_time() - t0)
    it.run(prog)
    chk = float(np.asarray(it.env["out"], dtype=float).sum())
    chk_np = float(np.sum(a_np @ a_np))
    tar = statistics.median(tar_ts) * 1e6
    npy = statistics.median(np_ts) * 1e6
    return {"taraz_us_median": tar, "taraz_us_min": min(tar_ts) * 1e6,
            "numpy_us_median": npy, "ratio_vs_numpy": tar / npy,
            "check_taraz_sum_out": chk, "check_numpy_sum_out": chk_np}


def julia_bench():
    if not JULIA:
        return "not measured: julia binary not found"
    out = {}
    try:
        acc = {}
        for _ in range(3):
            r = subprocess.run(
                [JULIA, "--startup-file=no", "-e", JULIA_SRC],
                capture_output=True, text=True, timeout=600)
            if r.returncode != 0:
                return ("julia main failed rc=%d: %s"
                        % (r.returncode, r.stderr[-500:]))
            for line in r.stdout.strip().splitlines():
                name, t, chk = line.split()
                acc.setdefault(name, []).append((float(t), chk))
        for name, vals in acc.items():
            out[name] = {
                "julia_us_median":
                    statistics.median(v[0] for v in vals) * 1e6,
                "check_julia": vals[-1][1]}
        for name, src in JULIA_STRUCT.items():
            ts, chk = [], None
            for _ in range(3):
                r = subprocess.run(
                    [JULIA, "--startup-file=no", "-e", src],
                    capture_output=True, text=True, timeout=600)
                if r.returncode != 0:
                    return ("julia %s failed rc=%d: %s"
                            % (name, r.returncode, r.stderr[-500:]))
                lines = r.stdout.strip().splitlines()
                ts.append(float(lines[0])); chk = lines[1]
            out[name] = {"julia_us_median":
                         statistics.median(ts) * 1e6,
                         "check_julia": chk}
    except subprocess.TimeoutExpired:
        return "julia timed out"
    return out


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
    oc = ("A=sin((1:100)'*(1:100)); out=A*A; ts=zeros(1,7); "
          "for r=1:7, tic; out=A*A; ts(r)=toc; end; "
          "printf('%.17g %.17g\\n', median(ts), sum(out(:)));")
    ts, chk = [], None
    for _ in range(3):
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                            "--eval", oc], capture_output=True,
                           text=True, timeout=300)
        if r.returncode != 0:
            raise RuntimeError("octave matmul100: "
                               + r.stderr[-500:])
        a, b = r.stdout.strip().split()
        ts.append(float(a)); chk = float(b)
    out["matmul100"] = {"octave_us_median":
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
    if JULIA:
        cmds["julia"] = [JULIA, "--startup-file=no",
                         "-e", "println(1+1)"]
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
    for ref in ("python", "octave", "julia"):
        if ref in out:
            out[f"ratio_cpu_vs_{ref}"] = (
                out["taraz"]["cpu_s_median"] / out[ref]["cpu_s_median"])
            out[f"ratio_wall_vs_{ref}"] = (
                out["taraz"]["wall_s_median"]
                / out[ref]["wall_s_median"])
    return out


def mr_hash():
    return hashlib.sha256(
        open(os.path.join(ROOT, "mr.py"), "rb").read()).hexdigest()


def main():
    payload = {
        "step": 1390,
        "time": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "head": subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "git_status_short": subprocess.run(
            ["git", "status", "--short"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "mr_py_sha256_start": mr_hash(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "julia": JULIA or "absent (not measured)",
        "julia_version": (subprocess.run(
            [JULIA, "--version"], capture_output=True,
            text=True).stdout.strip() if JULIA else "absent"),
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
    payload["matmul100"] = matmul100()
    payload["loadavg_after_matmul"] = loadavg()
    payload["octave_forms"] = octave_bench()
    payload["loadavg_after_octave"] = loadavg()
    payload["julia_forms"] = julia_bench()
    payload["loadavg_after_julia"] = loadavg()
    payload["startup"] = startup()
    payload["loadavg_end"] = loadavg()
    payload["mr_py_sha256_end"] = mr_hash()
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
        if "matmul100" in of:
            m = of["matmul100"]["octave_us_median"]
            payload["matmul100"]["octave_us_median"] = m
            payload["matmul100"]["ratio_vs_octave"] = (
                payload["matmul100"]["taraz_us_median"] / m)
    if isinstance(payload["julia_forms"], dict):
        jf = payload["julia_forms"]
        tar_key = {"sum_vec": "taraz_us_median",
                   "matmul100": "taraz_us_median",
                   "fft16": "taraz_us_per_call_median",
                   "fft64": "taraz_us_per_call_median"}
        for key, tk in tar_key.items():
            if key in jf:
                m = jf[key]["julia_us_median"]
                payload[key]["julia_us_median"] = m
                payload[key]["ratio_vs_julia"] = payload[key][tk] / m
        for key in STRUCT_FORMS:
            if key in jf:
                m = jf[key]["julia_us_median"]
                payload["struct"][key]["julia_us_median"] = m
                payload["struct"][key]["ratio_vs_julia"] = (
                    payload["struct"][key]["taraz_us_median"] / m)
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
