#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__))))
"""Lane-5 competitor re-measure, step 1294 (2026-12-31).

Same script/method as step 1288 (fuzz/bench1288.py), post step1289 scalar struct-field loop fix, on
worktree HEAD c38c500 (step1282), plus the scalar-read arm
step 1280 owed: build then s=s+st(i).x scalar loop (the
step 1272 path; forms as fuzz/bench1272.py scalar loop /
pure / sin), vs native Julia Vector{NamedTuple} build then
scalar field-sum loop. Four n=2000 struct forms build-only,
build+readall (vectorised tail) and build+scalarread for the
three indexed forms; FFT n=16 vs NumPy/Julia; fresh-process
startup disp(1+1). Octave/Scilab/MATLAB recorded not
measured when absent; no number invented. Writes
bench1294-results.json beside this script. No product code
touched."""
import datetime
import json
import os
import resource
import shutil
import statistics
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
if OCTAVE is None and os.path.exists("/usr/bin/octave-cli"):
    OCTAVE = "/usr/bin/octave-cli"

FORMS = {
    "scalar": "for i=1:2000, s.x=i; s.y=2*i; end",
    "impure": "for i=1:2000, st(i).x=sin(i); st(i).y=2*i; end",
    "structcall": "for i=1:2000, st(i)=struct('x',i,'y',2*i); end",
    "fused": "for i=1:2000, st(i).x=i; st(i).y=2*i; end",
}
INDEXED = ["impure", "structcall", "fused"]
READALL_TAIL = "; out=[length(st) sum([st.x]) sum([st.y])];"
SCALAR_TAIL = "; s=0; for i=1:2000, s=s+st(i).x; end"
OCT_CHECK_SCALAR = "printf('%.17g %.17g\\n', ts_med, s);"
OCT_CHECK = {
    "scalar": "printf('%.17g %d %d\\n', ts_med, s.x, s.y);",
    "impure": ("printf('%.17g %d %.17g %d\\n', ts_med, length(st), "
               "sum([st.x]), sum([st.y]));"),
    "structcall": ("printf('%.17g %d %d %d\\n', ts_med, length(st), "
                   "sum([st.x]), sum([st.y]));"),
    "fused": ("printf('%.17g %d %d %d\\n', ts_med, length(st), "
              "sum([st.x]), sum([st.y]));"),
}
OCT_CHECK_READALL = ("printf('%.17g %d %.17g %d\\n', ts_med, "
                     "out(1), out(2), out(3));")
JULIA_FORMS = {
    "scalar": (
        "mutable struct S x::Int; y::Int end; "
        "build(n)=(s=S(0,0); for i in 1:n s.x=i; s.y=2i end; s); "
        "function main() build(2000); ts=Float64[]; out=nothing; "
        "for _ in 1:7 GC.gc(); t0=time_ns(); out=build(2000); "
        "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
        "println(ts[4]); println(out.x,\" \",out.y) end; main()"),
    "impure": (
        "const NT=NamedTuple{(:x,:y),Tuple{Float64,Int}}; "
        "build(n)=(a=NT[]; for i in 1:n push!(a,(x=sin(i),y=2i)) end; a); "
        "function main() build(2000); ts=Float64[]; out=nothing; "
        "for _ in 1:7 GC.gc(); t0=time_ns(); out=build(2000); "
        "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
        "println(ts[4]); println(length(out),\" \","
        "sum(v.x for v in out),\" \",sum(v.y for v in out)) end; main()"),
    "structcall": (
        "const NT=NamedTuple{(:x,:y),Tuple{Int,Int}}; "
        "build(n)=(a=NT[]; for i in 1:n push!(a,(x=i,y=2i)) end; a); "
        "function main() build(2000); ts=Float64[]; out=nothing; "
        "for _ in 1:7 GC.gc(); t0=time_ns(); out=build(2000); "
        "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
        "println(ts[4]); println(length(out),\" \","
        "sum(v.x for v in out),\" \",sum(v.y for v in out)) end; main()"),
}
JULIA_FORMS["fused"] = JULIA_FORMS["structcall"]
# Julia build+readall: sums returned from inside the build fn,
# timed region includes them (same as step 1247 readall arm).
JULIA_READALL = {
    "impure": (
        "const NT=NamedTuple{(:x,:y),Tuple{Float64,Int}}; "
        "build(n)=(a=NT[]; for i in 1:n push!(a,(x=sin(i),y=2i)) end; "
        "(length(a),sum(v.x for v in a),sum(v.y for v in a))); "
        "function main() build(2000); ts=Float64[]; out=nothing; "
        "for _ in 1:7 GC.gc(); t0=time_ns(); out=build(2000); "
        "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
        "println(ts[4]); println(out) end; main()"),
    "structcall": (
        "const NT=NamedTuple{(:x,:y),Tuple{Int,Int}}; "
        "build(n)=(a=NT[]; for i in 1:n push!(a,(x=i,y=2i)) end; "
        "(length(a),sum(v.x for v in a),sum(v.y for v in a))); "
        "function main() build(2000); ts=Float64[]; out=nothing; "
        "for _ in 1:7 GC.gc(); t0=time_ns(); out=build(2000); "
        "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
        "println(ts[4]); println(out) end; main()"),
}
JULIA_READALL["fused"] = JULIA_READALL["structcall"]

# Julia build+scalarread: build Vector{NamedTuple}, then scalar
# field-sum loop s += a[i].x inside timed region (step1272 path).
JULIA_SCALAR = {
    "impure": (
        "const NT=NamedTuple{(:x,:y),Tuple{Float64,Int}}; "
        "build(n)=(a=NT[]; for i in 1:n push!(a,(x=sin(i),y=2i)) end; "
        "s=0.0; for i in 1:n s+=a[i].x end; s); "
        "function main() build(2000); ts=Float64[]; out=nothing; "
        "for _ in 1:7 GC.gc(); t0=time_ns(); out=build(2000); "
        "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
        "println(ts[4]); println(out) end; main()"),
    "structcall": (
        "const NT=NamedTuple{(:x,:y),Tuple{Int,Int}}; "
        "build(n)=(a=NT[]; for i in 1:n push!(a,(x=i,y=2i)) end; "
        "s=0; for i in 1:n s+=a[i].x end; s); "
        "function main() build(2000); ts=Float64[]; out=nothing; "
        "for _ in 1:7 GC.gc(); t0=time_ns(); out=build(2000); "
        "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
        "println(ts[4]); println(out) end; main()"),
}
JULIA_SCALAR["fused"] = JULIA_SCALAR["structcall"]


def stamp(label):
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                          cwd=ROOT, capture_output=True,
                          text=True).stdout.strip()
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    print(f"[{label}] {now} HEAD={head} loadavg="
          f"{open('/proc/loadavg').read().split()[:3]}", flush=True)
    return {"label": label, "time": now, "head": head,
            "loadavg": open('/proc/loadavg').read().split()[:3]}


def octave_eval(code, timeout=300):
    r = subprocess.run([OCTAVE, "--no-gui", "--quiet", "--eval", code],
                       capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"octave failed: {r.stderr[-500:]}")
    return r.stdout.strip().splitlines()


def julia_median(code, name):
    ts, check = [], None
    for _ in range(3):
        r = subprocess.run([JULIA, "-e", code],
                           capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            raise RuntimeError(f"julia {name}: {r.stderr[-500:]}")
        lines = r.stdout.splitlines()
        ts.append(float(lines[0])); check = lines[1]
    return statistics.median(ts), check


def octave_median(src, check_tail):
    oc = ("ts=zeros(1,7); for r=1:7, clear st s out; tic; " + src +
          "; ts(r)=toc; end; ts_med=median(ts); " + check_tail)
    ts, check = [], None
    for _ in range(3):
        lines = octave_eval(oc)
        parts = lines[0].split()
        ts.append(float(parts[0])); check = " ".join(parts[1:])
    return statistics.median(ts), check


def taraz_arms():
    """Build-only (4 forms) + build+readall (3 indexed), one
    interleaved 41-round CPU-median pass, as step 1247."""
    import mr
    import numpy as np
    mr.run_source("x=1;")  # ext load outside timing
    arms = {k: v for k, v in FORMS.items()}
    for k in INDEXED:
        arms[k + "_readall"] = FORMS[k] + READALL_TAIL
    # Scalar-read arms run in a SECOND interleaved pass: mixing
    # the 8ms scalar loops into the first pass inflated the
    # build/readall medians 20-50% (control: bench1280.py same
    # HEAD/load minutes apart), so passes stay separate.
    scalar_arms = {k + "_scalarread": FORMS[k] + SCALAR_TAIL
                   for k in INDEXED}
    for src in list(arms.values()) + list(scalar_arms.values()):
        for _ in range(5):  # 5 warm runs each
            mr.run_source(src)
    tar_all = {}
    for group in (arms, scalar_arms):
        for k in group:
            tar_all[k] = []
        for _ in range(41):  # interleaved rounds across arms
            for name, src in group.items():
                t0 = time.process_time(); mr.run_source(src)
                tar_all[name].append(time.process_time() - t0)
    arms.update(scalar_arms)
    out = {}
    for name, src in arms.items():
        if name.endswith("_scalarread"):
            env = mr.run_source(src).env
            check = [float(np.asarray(env["s"]).ravel()[0])]
        elif name.endswith("_readall"):
            env = mr.run_source(src).env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        elif name == "scalar":
            env = mr.run_source(src + "; out=[s.x s.y];").env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        else:
            tail = "; out=[length(st) sum([st.x]) sum([st.y])];"
            env = mr.run_source(src + tail).env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        out[name] = {"taraz_s_median": statistics.median(tar_all[name]),
                     "taraz_s_min": min(tar_all[name]),
                     "check_taraz": check}
        print("taraz", name, out[name], flush=True)
    return out


def struct_timing():
    tar = taraz_arms()
    out = {}
    for name in FORMS:
        entry = dict(tar[name])
        if JULIA:
            med, check = julia_median(JULIA_FORMS[name], name)
            entry["julia_s_median"] = med
            entry["check_julia"] = check
            entry["ratio_vs_julia"] = entry["taraz_s_median"] / med
        else:
            entry["julia"] = "not measured: absent"
        if OCTAVE:
            med, check = octave_median(FORMS[name], OCT_CHECK[name])
            entry["octave_s_median"] = med
            entry["check_octave"] = check
            entry["ratio_vs_octave"] = entry["taraz_s_median"] / med
        else:
            entry["octave"] = "not measured: absent"
        out[name] = entry
        print("struct", name, entry, flush=True)
    readall = {}
    for name in INDEXED:
        entry = dict(tar[name + "_readall"])
        if JULIA:
            med, check = julia_median(JULIA_READALL[name],
                                      name + "_readall")
            entry["julia_s_median"] = med
            entry["check_julia"] = check
            entry["ratio_vs_julia"] = entry["taraz_s_median"] / med
        else:
            entry["julia"] = "not measured: absent"
        if OCTAVE:
            med, check = octave_median(FORMS[name] + READALL_TAIL,
                                       OCT_CHECK_READALL)
            entry["octave_s_median"] = med
            entry["check_octave"] = check
            entry["ratio_vs_octave"] = entry["taraz_s_median"] / med
        else:
            entry["octave"] = "not measured: absent"
        readall[name] = entry
        print("readall", name, entry, flush=True)
    scalarread = {}
    for name in INDEXED:
        entry = dict(tar[name + "_scalarread"])
        if JULIA:
            med, check = julia_median(JULIA_SCALAR[name],
                                      name + "_scalarread")
            entry["julia_s_median"] = med
            entry["check_julia"] = check
            entry["ratio_vs_julia"] = entry["taraz_s_median"] / med
        else:
            entry["julia"] = "not measured: absent"
        if OCTAVE:
            med, check = octave_median(FORMS[name] + SCALAR_TAIL,
                                       OCT_CHECK_SCALAR)
            entry["octave_s_median"] = med
            entry["check_octave"] = check
            entry["ratio_vs_octave"] = entry["taraz_s_median"] / med
        else:
            entry["octave"] = "not measured: absent"
        scalarread[name] = entry
        print("scalarread", name, entry, flush=True)
    return out, readall, scalarread


def fft_timing():
    import mr
    import numpy as np
    n, reps = 16, 2000
    x = np.sin(np.arange(1, n + 1, dtype=float))
    it = mr.Interpreter()
    it.env["x"] = x.reshape(1, -1)
    prog = mr.parse_source("y = fft(x);")
    it.run(prog)
    tar_ts, np_ts = [], []
    for _ in range(7):
        t0 = time.process_time()
        for _ in range(reps):
            it.run(prog)
        tar_ts.append((time.process_time() - t0) / reps)
        t0 = time.process_time()
        for _ in range(reps):
            np.fft.fft(x)
        np_ts.append((time.process_time() - t0) / reps)
    tar = statistics.median(tar_ts)
    out = {
        "n": n,
        "taraz_s_per_call_median": tar,
        "numpy_s_per_call_median": statistics.median(np_ts),
        "ratio_vs_numpy": tar / statistics.median(np_ts),
        "check_taraz_real_y1": float(np.real(
            np.asarray(it.env["y"]).ravel()[0])),
        "check_numpy_real_y1": float(np.real(np.fft.fft(x)[0])),
    }
    if JULIA:
        jl = (f"using FFTW; x=sin.(1:{n}); fft(x); "
              f"t=@elapsed for i in 1:{reps} fft(x) end; "
              f"println(t/{reps}); println(real(fft(x)[1]))")
        per, check = [], None
        for _ in range(3):
            r = subprocess.run([JULIA, "-e", jl], capture_output=True,
                               text=True, timeout=180)
            lines = r.stdout.splitlines()
            per.append(float(lines[0])); check = float(lines[1])
        out["julia_fftw_s_per_call_median"] = statistics.median(per)
        out["ratio_vs_julia"] = tar / statistics.median(per)
        out["check_julia_real_y1"] = check
    else:
        out["julia"] = "not measured: absent"
    if OCTAVE:
        oc = (f"x=sin(1:{n}); y=fft(x); ts=zeros(1,7); "
              f"for r=1:7, tic; for k=1:{reps}, y=fft(x); end; "
              f"ts(r)=toc/{reps}; end; "
              f"printf('%.17g\\n%.17g\\n', median(ts), real(y(1)));")
        per, check = [], None
        for _ in range(3):
            lines = octave_eval(oc)
            per.append(float(lines[0])); check = float(lines[1])
        out["octave_s_per_call_median"] = statistics.median(per)
        out["ratio_vs_octave"] = tar / statistics.median(per)
        out["check_octave_real_y1"] = check
    else:
        out["octave"] = "not measured: absent"
    print("fft", out, flush=True)
    return out


def startup_timing():
    cmds = {
        "taraz": [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
                  "-e", "disp(1+1)"],
        "python": [sys.executable, "-c", "print(1+1)"],
    }
    if JULIA:
        cmds["julia"] = [JULIA, "-e", "println(1+1)"]
    if OCTAVE:
        cmds["octave"] = [OCTAVE, "--no-gui", "--quiet",
                          "--eval", "disp(1+1)"]
    data = {k: {"walls": [], "cpus": [], "output": None} for k in cmds}
    for _ in range(7):
        for name, cmd in cmds.items():
            before = resource.getrusage(resource.RUSAGE_CHILDREN)
            t0 = time.time()
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=60)
            data[name]["walls"].append(time.time() - t0)
            after = resource.getrusage(resource.RUSAGE_CHILDREN)
            data[name]["cpus"].append((after.ru_utime + after.ru_stime)
                                      - (before.ru_utime
                                         + before.ru_stime))
            data[name]["output"] = r.stdout.strip()
    out = {}
    for name, d in data.items():
        out[name] = {"wall_median": statistics.median(d["walls"]),
                     "cpu_median": statistics.median(d["cpus"]),
                     "output": d["output"]}
        print("startup", name, out[name], flush=True)
    for ref in ("julia", "python", "octave"):
        if ref in out:
            out[f"ratio_cpu_vs_{ref}"] = (out["taraz"]["cpu_median"]
                                          / out[ref]["cpu_median"])
            out[f"ratio_wall_vs_{ref}"] = (out["taraz"]["wall_median"]
                                           / out[ref]["wall_median"])
        else:
            out[ref] = "not measured: absent"
    return out


def version_of(cmd):
    if not cmd:
        return None
    r = subprocess.run(cmd + ["--version"], capture_output=True,
                       text=True, timeout=60)
    return (r.stdout or r.stderr).strip().splitlines()[0]


def main():
    stamps = [stamp("start")]
    import numpy as np
    payload = {
        "date": datetime.date.today().isoformat(),
        "step": 1294,
        "julia_path": JULIA,
        "julia_version": version_of([JULIA]) if JULIA else None,
        "octave_path": OCTAVE,
        "octave_version": version_of([OCTAVE]) if OCTAVE else None,
        "python_version": sys.version.split()[0],
        "numpy_version": np.__version__,
        "scilab_present": bool(shutil.which("scilab")),
        "matlab_present": bool(shutil.which("matlab")),
        "kernel": os.uname().release,
        "machine": os.uname().machine,
        "cpus": os.cpu_count(),
    }
    print("presence", {k: payload[k] for k in
                       ("julia_version", "octave_version",
                        "scilab_present", "matlab_present")}, flush=True)
    (payload["struct_n2000"], payload["struct_readall_n2000"],
     payload["struct_scalarread_n2000"]) = struct_timing()
    stamps.append(stamp("after-struct"))
    payload["fft_n16"] = fft_timing()
    stamps.append(stamp("after-fft"))
    payload["startup"] = startup_timing()
    stamps.append(stamp("end"))
    payload["stamps"] = stamps
    path = os.path.join(ROOT, "fuzz",
                        "bench1294-results.json")
    with open(path, "w") as fh:
        json.dump(payload, fh, indent=1)
    print("wrote", path)


if __name__ == "__main__":
    main()
