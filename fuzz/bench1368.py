#!/usr/bin/env python3
"""Lane-5 competitor re-measure, step 1368 (2026-12-31), rerun of step-1361 forms.

Scope: ready-vector sum(vv) n=2000 (largest gap 22.1-26.7x Julia
at step 1354), FFT n=16, struct build+read n=2000 (forms/method
of step 1321: scalar, fused st(i).x=, structcall, fused+readall
[st.x]/[st.y], fused+scalarread), step-1348 cell forms (lazy
sum, materialised sum, materialised concat [c{:}]), startup.
Method as step 1354: Taraz parsed program, process_time, median
of 41 rotated interleaved rounds, own interpreter per form, cell
built once and reused; struct via mr.run_source median of 41
(step-1321 method). Julia native equivalents, 3 fresh processes,
median of 15 (forms) / 7 (struct) in-process reps; Octave same
MATLAB source, median of 7 in 3 fresh processes, setup untimed.
FFT per call from batches of 2000, 7 interleaved batches.
Startup 7 rotated rounds disp(1+1), wall + child CPU.
Kernel warm via TARAZ_SPEED1348_SYNC=1; cold build not measured.
Checksums asserted. Loadavg stamped; ratios under parallel
load are order-of-magnitude, not definitive. JSON on stdout.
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
SCILAB = shutil.which("scilab-cli") or shutil.which("scilab")
MATLAB = shutil.which("matlab")

BUILD = "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
MATERIALISE = "x=cellfun(@(v) v, c);"
FORMS = {
    "cell_sum_lazy": (BUILD, "out=sum([c{:}]);", 2001000.0),
    "cell_sum_materialised": (BUILD + MATERIALISE,
                              "out=sum([c{:}]);", 2001000.0),
    "cell_concat_materialised": (BUILD + MATERIALISE,
                                 "out=[c{:}];", 2001000.0),
    "sum_vec": (None, "out=sum(vv);", 2001000.0),
}
SETUP = "vv=1:2000;"

STRUCT_FORMS = {
    "struct_scalar": "for i=1:2000, s.x=i; s.y=2*i; end",
    "struct_fused_build": "for i=1:2000, st(i).x=i; st(i).y=2*i; end",
    "struct_structcall_build":
        "for i=1:2000, st(i)=struct('x',i,'y',2*i); end",
    "struct_fused_readall":
        "for i=1:2000, st(i).x=i; st(i).y=2*i; end"
        "; out=[length(st) sum([st.x]) sum([st.y])];",
    "struct_fused_scalarread":
        "for i=1:2000, st(i).x=i; st(i).y=2*i; end"
        "; s=0; for i=1:2000, s=s+st(i).x; end",
}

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
forms = [("cell_sum_lazy", () -> sum(c), identity),
         ("cell_sum_materialised", () -> sum(c), identity),
         ("cell_concat_materialised",
          () -> Float64.(c), x -> sum(x)),
         ("sum_vec", () -> sum(vv), identity)]
for (name, f, chk) in forms
    t, out = med(f)
    println(name, " ", t, " ", chk(out))
end
using FFTW
x = sin.(1:16); fft(x)
t = @elapsed for i in 1:2000 fft(x) end
println("fft16 ", t / 2000, " ", real(fft(x)[1]))
"""

# Julia struct equivalents, step-1321 definitions verbatim in spirit.
def _jl(body):
    return ("function main() f(); ts=Float64[]; out=nothing; "
            "for _ in 1:7 GC.gc(); t0=time_ns(); out=f(); "
            "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
            "println(ts[4]); println(out) end; " + body + "; main()")


def _jl_build(nt, expr):
    return (f"const NT={nt}; f()=(a=NT[]; for i in 1:2000 "
            f"push!(a,{expr}) end; a); "
            "function main() f(); ts=Float64[]; out=nothing; "
            "for _ in 1:7 GC.gc(); t0=time_ns(); out=f(); "
            "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
            "println(ts[4]); println(length(out),\" \","
            "sum(v.x for v in out),\" \",sum(v.y for v in out)) "
            "end; main()")


_NT = "NamedTuple{(:x,:y),Tuple{Int,Int}}"
JULIA_STRUCT = {
    "struct_scalar": _jl(
        "mutable struct S x::Int; y::Int end; "
        "f()=(s=S(0,0); for i in 1:2000 s.x=i; s.y=2i end; "
        "(s.x,s.y))"),
    "struct_fused_build": _jl_build(_NT, "(x=i,y=2i)"),
    "struct_structcall_build": _jl_build(_NT, "(x=i,y=2i)"),
    "struct_fused_readall": _jl(
        f"const NT={_NT}; f()=(a=NT[]; for i in 1:2000 "
        "push!(a,(x=i,y=2i)) end; "
        "(length(a),sum(v.x for v in a),sum(v.y for v in a)))"),
    "struct_fused_scalarread": _jl(
        f"const NT={_NT}; f()=(a=NT[]; for i in 1:2000 "
        "push!(a,(x=i,y=2i)) end; s=0; for i in 1:2000 "
        "s+=a[i].x end; s)"),
}


def loadavg():
    return [float(v) for v in open("/proc/loadavg").read().split()[:3]]


def taraz_and_numpy(rounds=41):
    mr.run_source("x=1;")
    progs = {k: mr.parse_source(v[1]) for k, v in FORMS.items()}
    its = {}
    for name, (setup, _src, _exp) in FORMS.items():
        it = mr.Interpreter()
        it.run(mr.parse_source(SETUP))
        if setup:
            it.run(mr.parse_source(setup))
        its[name] = it
    for name in FORMS:
        for _ in range(3):
            its[name].run(progs[name])
    vv_np = np.arange(1, 2001, dtype=float)
    lst = list(range(1, 2001))
    py_arms = {"cell_sum_lazy": lambda: sum(lst),
               "sum_vec": lambda: float(np.sum(vv_np))}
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
        chk = float(np.asarray(it.env["out"], dtype=float).sum())
        assert chk == FORMS[name][2], (name, chk)
        entry = {"taraz_us_median": statistics.median(ts[name]) * 1e6,
                 "taraz_us_min": min(ts[name]) * 1e6, "check": chk}
        if name in py_ts:
            med = statistics.median(py_ts[name]) * 1e6
            entry["numpy_python_us_median"] = med
            entry["ratio_vs_numpy_python"] = (
                entry["taraz_us_median"] / med)
        out[name] = entry
    out["_kernel1348"] = {k: str(mr._speed1348_state.get(k))
                          for k in ("status", "error")}
    return out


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
        elif name.endswith("readall"):
            env = mr.run_source(src).env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        elif name == "struct_scalar":
            env = mr.run_source(src + "; out=[s.x s.y];").env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        else:
            tail = "; out=[length(st) sum([st.x]) sum([st.y])];"
            env = mr.run_source(src + tail).env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        out[name] = {"taraz_us_median":
                     statistics.median(tar_all[name]) * 1e6,
                     "taraz_us_min": min(tar_all[name]) * 1e6,
                     "check_taraz": check}
    # Julia refs
    if JULIA:
        for name, code in JULIA_STRUCT.items():
            ts, check = [], None
            for _ in range(3):
                r = subprocess.run([JULIA, "-e", code],
                                   capture_output=True, text=True,
                                   timeout=180)
                if r.returncode != 0:
                    raise RuntimeError(f"julia {name}: "
                                       + r.stderr[-500:])
                lines = r.stdout.splitlines()
                ts.append(float(lines[0])); check = lines[1]
            med = statistics.median(ts) * 1e6
            out[name]["julia_us_median"] = med
            out[name]["check_julia"] = check
            out[name]["ratio_vs_julia"] = (
                out[name]["taraz_us_median"] / med)
    # Octave refs, same MATLAB source
    if OCTAVE:
        chk_tail = {
            "struct_scalar":
                "printf('%.17g %d %d\\n', ts_med, s.x, s.y);",
            "struct_fused_scalarread":
                "printf('%.17g %.17g\\n', ts_med, s);",
            "struct_fused_readall":
                "printf('%.17g %d %.17g %d\\n', ts_med, out(1),"
                " out(2), out(3));",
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
    tar, npy = statistics.median(tar_ts), statistics.median(np_ts)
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
    out = {}
    for name, (setup, src, _exp) in FORMS.items():
        oc = (SETUP + "ts=zeros(1,7); for r=1:7, " + (setup or "") +
              " tic; " + src + " ts(r)=toc; end; "
              "printf('%.17g %.17g\\n', median(ts), sum(out(:)));")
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


def scilab_bench():
    """Scilab present on this machine (step 1354 said absent;
    /usr/bin/scilab-cli exists). Same source where semantics
    match: sum_vec, fft16, struct fused build + scalarread.
    Cell [c{:}] is a list in Scilab, sum() undefined on it:
    not same-script, not measured. Median of 7 in 3 fresh
    processes, tic/toc, setup untimed where separable."""
    if not SCILAB:
        return "not measured: absent"
    cases = {
        "sum_vec": ("vv=1:2000; ts=zeros(1,7); for r=1:7, tic(); "
                    "out=sum(vv); ts(r)=toc(); end; "
                    "mprintf('%.17g %.17g\\n', median(ts), out);"),
        "fft16": ("x=sin(1:16); y=fft(x); ts=zeros(1,7); "
                  "for r=1:7, tic(); for k=1:2000, y=fft(x); end; "
                  "ts(r)=toc()/2000; end; "
                  "mprintf('%.17g %.17g\\n', median(ts), real(y(1)));"),
        "struct_fused_build": (
            "ts=zeros(1,7); for r=1:7, clear st; tic(); "
            "for i=1:2000, st(i).x=i; st(i).y=2*i; end; "
            "ts(r)=toc(); end; s=0; for i=1:2000, s=s+st(i).x; end; "
            "mprintf('%.17g %.17g\\n', median(ts), s);"),
        "struct_fused_scalarread": (
            "ts=zeros(1,7); for r=1:7, clear st; tic(); "
            "for i=1:2000, st(i).x=i; st(i).y=2*i; end; "
            "s=0; for i=1:2000, s=s+st(i).x; end; "
            "ts(r)=toc(); end; "
            "mprintf('%.17g %.17g\\n', median(ts), s);"),
    }
    out = {}
    for name, src in cases.items():
        ts, chk = [], None
        for _ in range(3):
            r = subprocess.run([SCILAB, "-nb", "-e", src + " exit"],
                               capture_output=True, text=True,
                               timeout=300)
            if r.returncode != 0:
                raise RuntimeError(f"scilab {name}: "
                                   + (r.stderr or r.stdout)[-500:])
            a, b = r.stdout.strip().split()[-2:]
            ts.append(float(a)); chk = float(b)
        out[name] = {"scilab_us_median": statistics.median(ts) * 1e6,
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
    if SCILAB:
        cmds["scilab"] = [SCILAB, "-nb", "-e", "disp(1+1); exit"]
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
    for ref in ("julia", "python", "octave", "scilab"):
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
        "step": 1368,
        "time": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "head": subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "julia": JULIA or "absent",
        "octave": OCTAVE or "absent",
        "scilab": SCILAB or "absent",
        "matlab": MATLAB or "absent",
        "nproc": os.cpu_count(),
        "loadavg_start": loadavg(),
    }
    payload["forms"] = taraz_and_numpy()
    payload["loadavg_after_forms"] = loadavg()
    payload["struct"] = struct_timing()
    payload["loadavg_after_struct"] = loadavg()
    payload["fft16"] = fft16()
    payload["loadavg_after_fft"] = loadavg()
    payload["julia_forms"] = julia_bench()
    payload["loadavg_after_julia"] = loadavg()
    payload["octave_forms"] = octave_bench()
    payload["scilab_forms"] = scilab_bench()
    payload["loadavg_after_scilab"] = loadavg()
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
    if isinstance(payload["octave_forms"], dict):
        for name, o in payload["octave_forms"].items():
            if name in payload["forms"]:
                payload["forms"][name]["octave_us_median"] = \
                    o["octave_us_median"]
                payload["forms"][name]["ratio_vs_octave"] = (
                    payload["forms"][name]["taraz_us_median"]
                    / o["octave_us_median"])
        if "fft16" in payload["octave_forms"]:
            o = payload["octave_forms"]["fft16"]["octave_us_median"]
            payload["fft16"]["octave_us_per_call_median"] = o
            payload["fft16"]["ratio_vs_octave"] = (
                payload["fft16"]["taraz_us_per_call_median"] / o)
    if isinstance(payload["scilab_forms"], dict):
        sf = payload["scilab_forms"]
        if "sum_vec" in sf:
            m = sf["sum_vec"]["scilab_us_median"]
            payload["forms"]["sum_vec"]["scilab_us_median"] = m
            payload["forms"]["sum_vec"]["ratio_vs_scilab"] = (
                payload["forms"]["sum_vec"]["taraz_us_median"] / m)
        if "fft16" in sf:
            m = sf["fft16"]["scilab_us_median"]
            payload["fft16"]["scilab_us_per_call_median"] = m
            payload["fft16"]["ratio_vs_scilab"] = (
                payload["fft16"]["taraz_us_per_call_median"] / m)
        for name in ("struct_fused_build",
                     "struct_fused_scalarread"):
            if name in sf:
                m = sf[name]["scilab_us_median"]
                payload["struct"][name]["scilab_us_median"] = m
                payload["struct"][name]["ratio_vs_scilab"] = (
                    payload["struct"][name]["taraz_us_median"] / m)
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
