#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__))))
"""Lane-3 speed bench, step 1306: struct build plan
cache (ext/speed/ext_speed1306.py) against the
build+readall gap step 1299 left at 4.22-6.77x native
Julia.

Taraz arms interleave in one process through
mr._speed1306_enabled (pre / post / A/A, median of
41 rounds, process_time, checksums equal; both arms
warmed first so the post arm is the confirmed plan,
the pre arm the full current stack plus one flag
check): the three bench1294 build forms alone and
with the readall tail, and abs / scalar-loop
controls. Julia (if present) runs bench1294's exact
build+readall native forms, median of 7 in-process
rounds in 3 fresh processes; Octave (if present) runs
the same-syntax struct build+readall; NumPy floors
are the longdouble/float64 reductions, the column
copy, arange and sin on the same n=2000 data. No
product code is touched beyond the flag.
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
ENABLED = mr._speed1306_enabled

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

OCTAVE = shutil.which("octave") or shutil.which("octave-cli")
OCTAVE_READALL = {
    "impure": "for i=1:2000, st(i).x=sin(i); st(i).y=2*i; end",
    "structcall": "for i=1:2000, st(i)=struct('x',i,'y',2*i); end",
    "fused": "for i=1:2000, st(i).x=i; st(i).y=2*i; end",
}


def load():
    return open("/proc/loadavg").read().split()[:3]


def interleaved(run, rounds=41):
    """run() once; returns medians pre/post/A/A us."""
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
    taraz_post = {}
    for name, build in FORMS.items():
        for label, src in (("build", build),
                           ("build+tail", build + TAIL)):
            if label == "build+tail":
                outs = []
                for flag in (False, True):
                    ENABLED[0] = flag
                    outs.append(mr.run_source(src)
                                .env["out"].tobytes())
                assert outs[0] == outs[1], name
            pre, post, aa = interleaved(
                lambda src=src: mr.run_source(src))
            if label == "build+tail":
                taraz_post[name] = post
            print(f"{name:11s} {label:11s} pre {pre:7.1f} "
                  f"post {post:7.1f} (A/A {aa:7.1f}) us  "
                  f"{pre/post:.2f}x")
    for label, src in (
            ("abs loop", "x=sin(1:16); "
                         "for k=1:2000, y=abs(x); end"),
            ("scalar loop", "s=0; for i=1:2000, "
                            "s=s+i; end")):
        pre, post, aa = interleaved(
            lambda src=src: mr.run_source(src), rounds=15)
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
            ("col copy", lambda: x.copy().reshape(1, -1)),
            ("arange", lambda: np.arange(
                1, 2001, dtype=np.float64)),
            ("sin(iv)", lambda: np.sin(x))):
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
            julia_us = statistics.median(ts) * 1e6
            print(f"{name:11s} julia build+readall "
                  f"{julia_us:7.1f} us  check={check}  "
                  f"taraz-post/julia "
                  f"{taraz_post[name]/julia_us:.2f}x")
    else:
        print("julia ABSENT: not measured")
    # Octave same-syntax build+readall
    if OCTAVE:
        ver = subprocess.run([OCTAVE, "--version"],
                             capture_output=True,
                             text=True).stdout.splitlines()[0]
        print("octave present:", ver)
        for name, build in OCTAVE_READALL.items():
            code = (
                "ts=[]; for r=1:7, clear st; tic; "
                + build
                + "; out=[length(st) sum([st.x]) "
                  "sum([st.y])]; ts(end+1)=toc; end; "
                  "printf('%f\\n', median(ts)); "
                  "printf('%f %f %f\\n', out);")
            r = subprocess.run(
                [OCTAVE, "--no-gui", "--quiet",
                 "--eval", code],
                capture_output=True, text=True,
                timeout=300)
            assert r.returncode == 0, r.stderr[-500:]
            lines = r.stdout.splitlines()
            print(f"{name:11s} octave build+readall "
                  f"{float(lines[0])*1e6:9.1f} us  "
                  f"check={lines[1]}")
    else:
        print("octave ABSENT: not measured")
    print("load end", load())


if __name__ == "__main__":
    main()
