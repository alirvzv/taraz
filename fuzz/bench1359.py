#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))))
"""Step 1359 bench: ready-vector sum/mean A/B/A interleaved
in one process (flag cleared = pre/delegate, flag set =
post/kernel, then pre again as stability witness), checksum
verified outside timing every rep and asserted bit-equal
across arms, plus Julia same-script (3 fresh processes,
median of 15) when the binary exists. Controls are forms
the kernel does not take (matrix sum, prod, scalar loop,
small vector). Run with TARAZ_SPEED1359_SYNC=1 for a
deterministic kernel."""
import os
import shutil
import statistics
import struct
import subprocess
import time

os.environ.setdefault("TARAZ_SPEED1359_SYNC", "1")
import numpy as np  # noqa: E402

import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1359_enabled
HITS = mr._speed1359_hits

SETUP = ("vv=1:2000; ww=(1:2000)'; vv20=1:20000; "
         "vv256=sin(1:256); vv16=sin(1:16); vv8=1:8; "
         "A=reshape(sin(1:10000),100,100);")
FORMS = {
    "sum_vec2000": "out=sum(vv);",
    "mean_vec2000": "out=mean(vv);",
    "sum_col2000": "out=sum(ww);",
    "sum_vec20000": "out=sum(vv20);",
    "sum_vec256": "out=sum(vv256);",
    "sum_vec16": "out=sum(vv16);",
    "control_small8": "out=sum(vv8);",
    "control_matrix_sum": "out=sum(A);",
    "control_prod_vec": "out=prod(vv256);",
    "control_scalar_loop":
        "s=0; for i=1:20000; s=s+i; end; out=s;",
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
vv = collect(1.0:2000)
vv20 = collect(1.0:20000)
for (name, f) in [("sum_vec2000", () -> sum(vv)),
                  ("mean_vec2000", () -> sum(vv) / 2000),
                  ("sum_vec20000", () -> sum(vv20))]
    t, out = med(f)
    println(name, " ", t, " ", out)
end
"""


def bench_form(it, src, reps=45):
    prog = mr.parse_source(src)
    times = {"pre": [], "post": [], "pre2": []}
    checks = {}
    arms = [("pre", False), ("post", True), ("pre2", False)]
    for rep in range(reps + 5):
        for name, enabled in arms[rep % 3:] + arms[:rep % 3]:
            ENABLED[0] = enabled
            t0 = time.process_time()
            it.run(prog)
            dt = time.process_time() - t0
            v = np.asarray(it.env["out"])
            chk = (v.dtype.str, v.shape, v.tobytes())
            if name in checks:
                assert chk == checks[name], (src, name)
            checks[name] = chk
            if rep >= 5:
                times[name].append(dt * 1e6)
    ENABLED[0] = True
    assert checks["pre"] == checks["post"] == checks["pre2"], \
        (src, "checksum differs across arms")
    scalar = struct.unpack(
        "<d", checks["post"][2][:8])[0] \
        if checks["post"][1] == (1, 1) else None
    return {k: statistics.median(v)
            for k, v in times.items()}, scalar


def main():
    print("loadavg", os.getloadavg())
    it = mr.Interpreter()
    it.run(mr.parse_source(SETUP))
    it.run(mr.parse_source("out=sum(vv);"))  # kernel trigger
    print("state", {k: v for k, v in mr._speed1359_state.items()
                    if k != "dll"})
    results = {}
    for name, src in FORMS.items():
        h = HITS[0]
        med, chk = bench_form(it, src)
        results[name] = med
        print(f"{name:22s} pre={med['pre']:9.2f}us "
              f"post={med['post']:9.2f}us "
              f"pre2={med['pre2']:9.2f}us "
              f"ratio={med['pre'] / med['post']:.2f}x "
              f"hits={HITS[0] - h} check={chk!r}")
    julia = os.path.expanduser("~/.juliaup/bin/julia")
    if not os.path.exists(julia):
        julia = shutil.which("julia")
    if julia:
        runs = {}
        for _ in range(3):
            out = subprocess.run([julia, "-e", JULIA_SRC],
                                 capture_output=True, text=True,
                                 timeout=300)
            if out.returncode != 0:
                raise RuntimeError("julia: "
                                   + out.stderr[-500:])
            for line in out.stdout.splitlines():
                name, t, chk = line.split()
                runs.setdefault(name, []).append(
                    (float(t) * 1e6, float(chk)))
        for name, vals in runs.items():
            med = statistics.median(v[0] for v in vals)
            print(f"julia_{name:16s} median={med:.2f}us "
                  f"runs={[round(v[0], 2) for v in vals]} "
                  f"check={vals[0][1]!r} "
                  f"taraz_post/julia="
                  f"{results[name]['post'] / med:.2f}x "
                  f"taraz_pre/julia="
                  f"{results[name]['pre'] / med:.2f}x")
    else:
        print("julia absent")
    print("loadavg", os.getloadavg())


if __name__ == "__main__":
    main()
