#!/usr/bin/env python3
"""Lane-5 competitor re-measure, step 1354 (2026-12-31).

Same-script set of steps 1343/1345 (cell build n=2000, lazy cell
sum, ready-vector sum, scalar loop n=20000, matmul 100x100)
plus the step-1348 forms (materialised cell sum and materialised
concat [c{:}]), FFT n=16 vs NumPy (and Julia FFTW), and startup
(taraz_cli -e disp(1+1) vs python vs julia). Julia native
equivalents in 3 fresh processes, median of 15 in-process reps
each; Octave same MATLAB source when present (absent = not
measured, no number invented). Taraz: parsed program, rotated
interleaved rounds, process_time median, each form in its own
interpreter, cell built once and reused (step-1348 method). Kernel built synchronously
(TARAZ_SPEED1348_SYNC=1, as step 1348) so numbers are steady
state; cold kernel build is not measured. Checksums asserted.
Loadavg stamped per section: ratios under parallel load are
order-of-magnitude, not definitive. Prints JSON on stdout.
No product code touched."""
import os
import sys

os.environ.setdefault("TARAZ_SPEED1348_SYNC", "1")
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

JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")

BUILD = "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
MATERIALISE = "x=cellfun(@(v) v, c);"
# name -> (untimed setup or None, timed source, expected sum(out))
FORMS = {
    "cell_build": (None, BUILD, None),
    "cell_sum_lazy": (BUILD, "out=sum([c{:}]);", 2001000.0),
    "cell_sum_materialised": (BUILD + MATERIALISE,
                              "out=sum([c{:}]);", 2001000.0),
    "cell_concat_materialised": (BUILD + MATERIALISE,
                                 "out=[c{:}];", 2001000.0),
    "sum_vec": (None, "out=sum(vv);", 2001000.0),
    "scalar_loop": (None,
                    "s=0; for i=1:20000; s=s+i; end; out=s;",
                    200010000.0),
    "matmul100": (None, "out=A*A;", None),
}
SETUP = "vv=1:2000; A=sin((1:100)'*(1:100));"

JULIA_SRC = r"""
function med(f)
    f(); ts = Float64[]; out = nothing
    for _ in 1:15
        GC.gc(); t0 = time_ns(); out = f()
        push!(ts, (time_ns() - t0) / 1e9)
    end
    sort!(ts); (ts[8], out)
end
build() = (c = Vector{Any}(undef, 2000);
           for i in 1:2000 c[i] = i end; c)
c = build()
vv = collect(1.0:2000)
loopf() = (s = 0.0; for i in 1:20000 s += i end; s)
A = sin.((1:100) .* (1:100)')
forms = [("cell_build", build, x -> sum(x)),
         ("cell_sum_lazy", () -> sum(c), identity),
         ("cell_sum_materialised", () -> sum(c), identity),
         ("cell_concat_materialised",
          () -> Float64.(c), x -> sum(x)),
         ("sum_vec", () -> sum(vv), identity),
         ("scalar_loop", loopf, identity),
         ("matmul100", () -> A * A, x -> sum(x))]
for (name, f, chk) in forms
    t, out = med(f)
    println(name, " ", t, " ", chk(out))
end
using FFTW
x = sin.(1:16); fft(x)
t = @elapsed for i in 1:2000 fft(x) end
println("fft16 ", t / 2000, " ", real(fft(x)[1]))
"""


def loadavg():
    return [float(v) for v in open("/proc/loadavg").read().split()[:3]]


def taraz_and_numpy(rounds=41):
    mr.run_source("x=1;")  # ext load
    progs = {k: mr.parse_source(v[1]) for k, v in FORMS.items()}
    # One interpreter per form, setup once, cell reused across
    # reps (step-1348 method): rebuilding a 2000-cell untimed
    # before each rep churns GC into the timed sections.
    its = {}
    for name, (setup, _src, _exp) in FORMS.items():
        it = mr.Interpreter()
        it.run(mr.parse_source(SETUP))
        if setup:
            it.run(mr.parse_source(setup))
        its[name] = it
    # warm every form (kernel steady state) outside timing
    for name in FORMS:
        for _ in range(3):
            its[name].run(progs[name])
    a_np = np.sin(np.outer(np.arange(1, 101), np.arange(1, 101)))
    vv_np = np.arange(1, 2001, dtype=float)
    lst = list(range(1, 2001))
    py_arms = {
        "cell_sum_lazy": lambda: sum(lst),
        "sum_vec": lambda: float(np.sum(vv_np)),
        "matmul100": lambda: float(np.sum(a_np @ a_np)),
    }
    ts = {k: [] for k in FORMS}
    py_ts = {k: [] for k in py_arms}
    names = list(FORMS)
    for r in range(rounds):
        order = names[r % len(names):] + names[:r % len(names)]
        for name in order:
            t0 = time.process_time()
            its[name].run(progs[name])
            ts[name].append(time.process_time() - t0)
            if name in py_arms:
                t0 = time.process_time()
                py_arms[name]()
                py_ts[name].append(time.process_time() - t0)
    out = {}
    for name in names:
        it = its[name]
        it.run(progs[name])
        if name == "cell_build":
            it.run(mr.parse_source("out=sum([c{:}]);"))
        chk = float(np.asarray(it.env["out"], dtype=float).sum())
        expected = FORMS[name][2]
        if expected is not None:
            assert chk == expected, (name, chk)
        entry = {"taraz_us_median": statistics.median(ts[name]) * 1e6,
                 "taraz_us_min": min(ts[name]) * 1e6,
                 "check": chk}
        if name in py_ts:
            med = statistics.median(py_ts[name]) * 1e6
            entry["numpy_python_us_median"] = med
            entry["ratio_vs_numpy_python"] = (
                entry["taraz_us_median"] / med)
        out[name] = entry
    out["_kernel1348"] = {
        k: str(mr._speed1348_state.get(k))
        for k in ("status", "error")}
    out["_kernel1325_status"] = mr._speed1325_state["status"]
    return out


def fft16():
    x = np.sin(np.arange(1, 17, dtype=float))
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
    tar = statistics.median(tar_ts)
    npy = statistics.median(np_ts)
    return {"taraz_us_per_call_median": tar,
            "numpy_us_per_call_median": npy,
            "ratio_vs_numpy": tar / npy,
            "check_taraz_real_y1": float(np.real(
                np.asarray(it.env["y"]).ravel()[0])),
            "check_numpy_real_y1": float(np.real(np.fft.fft(x)[0]))}


def julia_bench():
    if not JULIA:
        return "not measured: absent"
    per = {}
    for _ in range(3):
        r = subprocess.run([JULIA, "-e", JULIA_SRC],
                           capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            raise RuntimeError("julia: " + r.stderr[-500:])
        for line in r.stdout.splitlines():
            name, t, chk = line.split()
            per.setdefault(name, []).append((float(t), float(chk)))
    return {k: {"julia_us_median":
                statistics.median(t for t, _ in v) * 1e6,
                "check": v[0][1]} for k, v in per.items()}


def octave_bench():
    if not OCTAVE:
        return "not measured: absent (octave/octave-cli not found)"
    # Same MATLAB source, median of 7 in each of 3 fresh processes.
    out = {}
    for name, (setup, src, _exp) in FORMS.items():
        tail = "out=sum([c{:}]);" if name == "cell_build" else ""
        # setup untimed inside each rep, only src timed
        oc = (SETUP + "ts=zeros(1,7); for r=1:7, " + (setup or "") +
              " tic; " + src + " ts(r)=toc; end; " + tail +
              " printf('%.17g %.17g\\n', median(ts), sum(out(:)));")
        ts, chk = [], None
        for _ in range(3):
            r = subprocess.run(
                [OCTAVE, "--no-gui", "--quiet", "--eval", oc],
                capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                raise RuntimeError("octave: " + r.stderr[-500:])
            a, b = r.stdout.strip().split()
            ts.append(float(a)); chk = float(b)
        out[name] = {"octave_us_median": statistics.median(ts) * 1e6,
                     "check": chk}
    oc = ("x=sin(1:16); y=fft(x); ts=zeros(1,7); "
          "for r=1:7, tic; for k=1:2000, y=fft(x); end; "
          "ts(r)=toc/2000; end; "
          "printf('%.17g %.17g\\n', median(ts), real(y(1)));")
    ts, chk = [], None
    for _ in range(3):
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                            "--eval", oc], capture_output=True,
                           text=True, timeout=300)
        if r.returncode != 0:
            raise RuntimeError("octave fft: " + r.stderr[-500:])
        a, b = r.stdout.strip().split()
        ts.append(float(a)); chk = float(b)
    out["fft16"] = {"octave_us_median": statistics.median(ts) * 1e6,
                    "check": chk}
    return out


def startup():
    cmds = {"taraz": [sys.executable,
                      os.path.join(ROOT, "taraz_cli.py"),
                      "-e", "disp(1+1)"],
            "python": [sys.executable, "-c", "print(1+1)"]}
    if JULIA:
        cmds["julia"] = [JULIA, "-e", "println(1+1)"]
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
    for ref in ("julia", "python", "octave"):
        if ref in out:
            out[f"ratio_cpu_vs_{ref}"] = (
                out["taraz"]["cpu_s_median"] / out[ref]["cpu_s_median"])
            out[f"ratio_wall_vs_{ref}"] = (
                out["taraz"]["wall_s_median"]
                / out[ref]["wall_s_median"])
    if not OCTAVE:
        out["octave"] = "not measured: absent"
    return out


def main():
    payload = {
        "step": 1354,
        "time": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "head": subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "julia": JULIA or "absent",
        "octave": OCTAVE or "absent",
        "nproc": os.cpu_count(),
        "loadavg_start": loadavg(),
    }
    payload["forms"] = taraz_and_numpy()
    payload["loadavg_after_taraz"] = loadavg()
    payload["fft16"] = fft16()
    payload["loadavg_after_fft"] = loadavg()
    payload["julia_forms"] = julia_bench()
    payload["loadavg_after_julia"] = loadavg()
    payload["octave_forms"] = octave_bench()
    payload["startup"] = startup()
    payload["loadavg_end"] = loadavg()
    if isinstance(payload["julia_forms"], dict):
        for name, j in payload["julia_forms"].items():
            if name in payload["forms"]:
                payload["forms"][name]["julia_us_median"] = \
                    j["julia_us_median"]
                payload["forms"][name]["ratio_vs_julia"] = (
                    payload["forms"][name]["taraz_us_median"]
                    / j["julia_us_median"])
        if "fft16" in payload["julia_forms"]:
            j = payload["julia_forms"]["fft16"]["julia_us_median"]
            payload["fft16"]["julia_fftw_us_per_call_median"] = j
            payload["fft16"]["ratio_vs_julia"] = (
                payload["fft16"]["taraz_us_per_call_median"] / j)
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
