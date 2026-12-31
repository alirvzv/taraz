#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))))
"""Step 1366 bench: scalar struct-field read loop A/B/A
interleaved in one process (flag cleared = pre, the full
stack through step 1289's tolist+Python loop; flag set =
post, the sequential Rust kernel over the lazy column;
then pre again as stability witness), checksum verified
outside timing every rep and asserted bit-equal across
arms. Forms: the step-1361 fused build + scalar read
(run_source, its exact form), the read loop alone on a
prebuilt lazy struct, descending read, and controls the
kernel does not take (fused build alone, build+readall,
scalar s=s+i loop, small-count read). Julia same-script
(step-1361 definitions, 3 fresh processes, median of the
in-process median-of-7) and Octave same MATLAB source
when the binaries exist. Run with TARAZ_SPEED1366_SYNC=1
for a deterministic kernel."""
import os
import shutil
import statistics
import subprocess
import time

os.environ.setdefault("TARAZ_SPEED1366_SYNC", "1")
import numpy as np  # noqa: E402

import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1366_enabled
HITS = mr._speed1366_hits

BUILD = "for i=1:2000, st(i).x=i; st(i).y=2*i; end"
FULL = BUILD + "; s=0; for i=1:2000, s=s+st(i).x; end"
READALL = (BUILD + "; out=[length(st) sum([st.x]) "
           "sum([st.y])];")


def bench(fn, reps=45):
    """fn() -> check bytes. A/B/A arms rotated per rep."""
    times = {"pre": [], "post": [], "pre2": []}
    checks = {}
    arms = [("pre", False), ("post", True), ("pre2", False)]
    for rep in range(reps + 5):
        for name, enabled in arms[rep % 3:] + arms[:rep % 3]:
            ENABLED[0] = enabled
            t0 = time.process_time()
            chk = fn()
            dt = time.process_time() - t0
            if name in checks:
                assert chk == checks[name], name
            checks[name] = chk
            if rep >= 5:
                times[name].append(dt * 1e6)
    ENABLED[0] = True
    assert checks["pre"] == checks["post"] == \
        checks["pre2"], "checksum differs across arms"
    return {k: statistics.median(v)
            for k, v in times.items()}


def main():
    print("loadavg", os.getloadavg())
    # kernel trigger + state
    mr.run_source(FULL)
    print("state", {k: v for k, v in
                    mr._speed1366_state.items()
                    if k != "dll"})

    it = mr.Interpreter()
    it.run(mr.parse_source(BUILD))
    read_prog = mr.parse_source(
        "s=0; for i=1:2000, s=s+st(i).x; end")
    desc_prog = mr.parse_source(
        "s=0; for i=2000:-1:1, s=s+st(i).x; end")
    small_prog = mr.parse_source(
        "s=0; for i=1:50, s=s+st(i).x; end")
    scalar_prog = mr.parse_source(
        "s=0; for i=1:2000, s=s+i; end")

    def run_prog(prog, var="s"):
        def fn():
            it.run(prog)
            return np.asarray(it.env[var]).tobytes()
        return fn

    forms = {
        "full_build_scalarread": lambda:
            np.asarray(mr.run_source(FULL).env["s"]
                       ).tobytes(),
        "read_only": run_prog(read_prog),
        "read_descending": run_prog(desc_prog),
        "control_build_only": lambda:
            mr.run_source(BUILD).env["st"]
            ._cols1232[0].tobytes(),
        "control_build_readall": lambda:
            np.asarray(mr.run_source(READALL).env["out"]
                       ).tobytes(),
        "control_scalar_loop": run_prog(scalar_prog),
        "control_small_read50": run_prog(small_prog),
    }
    results = {}
    for name, fn in forms.items():
        h = HITS[0]
        med = bench(fn)
        results[name] = med
        print(f"{name:24s} pre={med['pre']:9.2f}us "
              f"post={med['post']:9.2f}us "
              f"pre2={med['pre2']:9.2f}us "
              f"ratio={med['pre'] / med['post']:.2f}x "
              f"hits={HITS[0] - h}")

    julia = os.path.expanduser("~/.juliaup/bin/julia")
    if not os.path.exists(julia):
        julia = shutil.which("julia")
    if julia:
        nt = "NamedTuple{(:x,:y),Tuple{Int,Int}}"
        def jl(body):
            return ("function main() f(); ts=Float64[]; "
                    "out=nothing; for _ in 1:7 GC.gc(); "
                    "t0=time_ns(); out=f(); "
                    "push!(ts,(time_ns()-t0)/1e9) end; "
                    "sort!(ts); println(ts[4]); "
                    "println(out) end; " + body
                    + "; main()")
        refs = {
            "full_build_scalarread": jl(
                f"const NT={nt}; f()=(a=NT[]; "
                "for i in 1:2000 push!(a,(x=i,y=2i)) end; "
                "s=0; for i in 1:2000 s+=a[i].x end; s)"),
            "control_build_only": jl(
                f"const NT={nt}; f()=(a=NT[]; "
                "for i in 1:2000 push!(a,(x=i,y=2i)) end; "
                "(length(a),sum(v.x for v in a)))"),
        }
        for name, code in refs.items():
            ts, check = [], None
            for _ in range(3):
                r = subprocess.run([julia, "-e", code],
                                   capture_output=True,
                                   text=True, timeout=180)
                if r.returncode != 0:
                    raise RuntimeError(
                        f"julia {name}: " + r.stderr[-500:])
                lines = r.stdout.splitlines()
                ts.append(float(lines[0]) * 1e6)
                check = lines[1]
            med = statistics.median(ts)
            print(f"julia_{name:24s} median={med:9.2f}us "
                  f"runs={[round(v, 2) for v in ts]} "
                  f"check={check!r} "
                  f"taraz_pre/julia="
                  f"{results[name]['pre'] / med:.2f}x "
                  f"taraz_post/julia="
                  f"{results[name]['post'] / med:.2f}x")
    else:
        print("julia absent")

    octave = shutil.which("octave-cli") or \
        shutil.which("octave")
    if octave:
        oc = ("ts=zeros(1,7); for r=1:7, clear st s; tic; "
              + FULL + "; ts(r)=toc; end; "
              "printf('%.17g %.17g\\n', median(ts), s);")
        ts, check = [], None
        for _ in range(3):
            r = subprocess.run(
                [octave, "--no-gui", "--quiet",
                 "--eval", oc],
                capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                raise RuntimeError("octave: "
                                   + r.stderr[-500:])
            parts = r.stdout.strip().split()
            ts.append(float(parts[0]) * 1e6)
            check = parts[1]
        med = statistics.median(ts)
        name = "full_build_scalarread"
        print(f"octave_{name:23s} median={med:9.2f}us "
              f"runs={[round(v, 1) for v in ts]} "
              f"check={check!r} "
              f"taraz_post/octave="
              f"{results[name]['post'] / med:.5f}x")
    else:
        print("octave absent")
    print("loadavg", os.getloadavg())


if __name__ == "__main__":
    main()
