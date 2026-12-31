#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__))))
"""Lane-3 speed bench, step 1299: vectorised struct
read (ext/speed/ext_speed1299.py) against the
competitor1294 gap -- build+readall n=2000,
5.53-10.30x native Julia.

Taraz arms interleave in one process through
mr._speed1299_enabled (pre / post / A/A, median of
41 rounds, process_time, checksums equal): the three
bench1294 build forms with the readall tail, the
tail alone on a fresh lazy build each round, the
single-term and column forms, and abs / scalar-loop
controls. Julia (if present) runs bench1294's exact
build+readall native forms, median of 7 in-process
rounds in 3 fresh processes; NumPy floors are the
longdouble and float64 reductions and the column
copy on the same n=2000 data. No product code is
touched beyond the flag.
"""
import os
import shutil
import statistics
import subprocess
import time

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
os.chdir(ROOT)
import mr  # noqa: E402
import numpy as np  # noqa: E402

mr.run_source("x=1;")  # ext load outside timing
ENABLED = mr._speed1299_enabled

FORMS = {
    "impure": "for i=1:2000, st(i).x=sin(i); "
              "st(i).y=2*i; end",
    "structcall": "for i=1:2000, "
                  "st(i)=struct('x',i,'y',2*i); end",
    "fused": "for i=1:2000, st(i).x=i; st(i).y=2*i; end",
}
TAIL = "; out=[length(st) sum([st.x]) sum([st.y])];"

JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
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


def load():
    return open("/proc/loadavg").read().split()[:3]


def interleaved(run, rounds=41):
    """run(flag) once; returns medians pre/post/A/A us."""
    for flag in (False, True, True):
        ENABLED[0] = flag
        for _ in range(5):
            run()
    ts = {0: [], 1: [], 2: []}
    for _ in range(rounds):
        for arm, flag in enumerate((False, True, True)):
            ENABLED[0] = flag
            t0 = time.process_time()
            run()
            ts[arm].append(time.process_time() - t0)
    ENABLED[0] = True
    return [statistics.median(ts[a]) * 1e6
            for a in (0, 1, 2)]


def main():
    print("load start", load())
    checks = {}
    for name, build in FORMS.items():
        src = build + TAIL
        outs = []
        for flag in (False, True):
            ENABLED[0] = flag
            outs.append(mr.run_source(src).env["out"]
                        .tobytes())
        assert outs[0] == outs[1], name
        checks[name] = mr.run_source(src).env["out"]
        pre, post, aa = interleaved(
            lambda: mr.run_source(src))
        print(f"{name:11s} build+tail pre {pre:7.1f} "
              f"post {post:7.1f} (A/A {aa:7.1f}) us  "
              f"{pre/post:.2f}x  out={checks[name]}")
        # tail alone: fresh lazy build each round,
        # build untimed, tail statement timed
        build_stmts = mr.parse_source(build)
        tail_stmts = mr.parse_source(TAIL[2:])
        state = {}

        def tail_run():
            it = mr.Interpreter()
            it.run(build_stmts)
            state["it"] = it
            t0 = time.process_time()
            it.run(tail_stmts)
            state["dt"] = time.process_time() - t0
        # interleaved() times the whole run() call, so
        # measure the tail with its own loop instead
        ts = {0: [], 1: [], 2: []}
        for _ in range(41):
            for arm, flag in enumerate((False, True, True)):
                ENABLED[0] = flag
                tail_run()
                ts[arm].append(state["dt"])
        ENABLED[0] = True
        pre, post, aa = [statistics.median(ts[a]) * 1e6
                         for a in (0, 1, 2)]
        print(f"{name:11s} tail-only  pre {pre:7.1f} "
              f"post {post:7.1f} (A/A {aa:7.1f}) us  "
              f"{pre/post:.2f}x")
    # single-term / column forms on the fused build
    build_stmts = mr.parse_source(FORMS["fused"])
    for label, tail in (
            ("sum([st.x])", "out=sum([st.x]);"),
            ("mean([st.x])", "out=mean([st.x]);"),
            ("length(st)", "out=length(st);"),
            ("[st.x]", "v=[st.x];"),
            ("[st.x st.y]", "v=[st.x st.y];")):
        stmts = mr.parse_source(tail)
        ts = {0: [], 1: [], 2: []}
        for _ in range(41):
            for arm, flag in enumerate((False, True, True)):
                ENABLED[0] = flag
                it = mr.Interpreter()
                it.run(build_stmts)
                t0 = time.process_time()
                it.run(stmts)
                ts[arm].append(time.process_time() - t0)
        ENABLED[0] = True
        pre, post, aa = [statistics.median(ts[a]) * 1e6
                         for a in (0, 1, 2)]
        print(f"{label:11s} tail-only  pre {pre:7.1f} "
              f"post {post:7.1f} (A/A {aa:7.1f}) us  "
              f"{pre/post:.2f}x")
    # controls: no-regression witnesses
    for label, src in (
            ("abs loop", "x=sin(1:16); "
                         "for k=1:2000, y=abs(x); end"),
            ("scalar loop", "s=0; for i=1:2000, "
                            "s=s+i; end")):
        pre, post, aa = interleaved(
            lambda: mr.run_source(src), rounds=15)
        print(f"{label:11s} control    pre {pre:7.1f} "
              f"post {post:7.1f} (A/A {aa:7.1f}) us")
    # NumPy floors on the same data
    x = np.arange(1, 2001, dtype=float)
    x2 = x.reshape(1, -1)
    for label, fn in (
            ("np.sum ld", lambda: np.sum(
                x2, axis=1, keepdims=True,
                dtype=np.longdouble)),
            ("np.sum f64", lambda: np.sum(
                x2, axis=1, keepdims=True)),
            ("col copy", lambda: x.copy().reshape(1, -1))):
        fn()
        ts = []
        for _ in range(101):
            t0 = time.process_time()
            for _ in range(200):
                fn()
            ts.append((time.process_time() - t0) / 200)
        print(f"{label:11s} numpy      "
              f"{statistics.median(ts)*1e6:7.2f} us")
    # Julia native build+readall, bench1294 forms
    if JULIA:
        ver = subprocess.run([JULIA, "--version"],
                             capture_output=True,
                             text=True).stdout.strip()
        print("julia present:", ver)
        for name, code in JULIA_READALL.items():
            ts, check = [], None
            for _ in range(3):
                r = subprocess.run([JULIA, "-e", code],
                                   capture_output=True,
                                   text=True, timeout=180)
                assert r.returncode == 0, r.stderr[-500:]
                lines = r.stdout.splitlines()
                ts.append(float(lines[0]))
                check = lines[1]
            print(f"{name:11s} julia build+readall "
                  f"{statistics.median(ts)*1e6:7.1f} us  "
                  f"check={check}")
    else:
        print("julia ABSENT: not measured")
    print("load end", load())


if __name__ == "__main__":
    main()
