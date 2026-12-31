#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))))
"""Step 1352 bench: matmul A/B/A interleaved in one process
(flag cleared = pre/delegate, flag set = post/kernel, then
pre again as stability witness), checksum verified outside
timing every rep, plus Julia same-script (3 fresh processes,
median of 15). The scalar-loop control bypasses eval_bin
entirely (fast-loop layer, verified by call count), so
control_scalar_stmt (xx*yy) is the wrapper-overhead
control. Run with
TARAZ_SPEED1352_SYNC=1 for a deterministic kernel."""
import os
import shutil
import statistics
import subprocess
import time

os.environ.setdefault("TARAZ_SPEED1352_SYNC", "1")
import numpy as np  # noqa: E402

import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1352_enabled
HITS = mr._speed1352_hits

SETUP = ("A=sin((1:100)'*(1:100)); "
         "A50=sin((1:50)'*(1:50)); "
         "A200=sin((1:200)'*(1:200)); "
         "R=reshape(sin(1:37*53),37,53); "
         "S=reshape(cos(1:53*41),53,41); "
         "A8=ones(8,8); vv=1:2000; xx=1.5; yy=2.5;")
FORMS = {
    "matmul100": "out=A*A;",
    "matmul50": "out=A50*A50;",
    "matmul200": "out=A200*A200;",
    "matmul_rect37x53x41": "out=R*S;",
    "matmul_transpose": "out=A'*A;",
    "control_small8": "out=A8*A8;",
    "control_sum_vec": "out=sum(vv);",
    "control_scalar_loop": "s=0; for i=1:20000; s=s+i; end; out=s;",
    "control_scalar_mul": "s=1; for i=1:20000; s=s*1.00001; end; out=s;",
    "control_elemwise": "out=A.*A;",
    "control_scalar_stmt": "out=xx*yy;",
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
A = sin.((1:100) .* (1:100)')
A200 = sin.((1:200) .* (1:200)')
vv = collect(1.0:2000)
for (name, f, chk) in [("matmul100", () -> A * A, x -> sum(x)),
                       ("matmul200", () -> A200 * A200, x -> sum(x)),
                       ("sum_vec", () -> sum(vv), identity)]
    t, out = med(f)
    println(name, " ", t, " ", chk(out))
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
            chk = float(np.asarray(it.env["out"]).sum())
            if name in checks:
                assert chk == checks[name], (src, name, chk)
            checks[name] = chk
            if rep >= 5:
                times[name].append(dt * 1e6)
    ENABLED[0] = True
    assert checks["pre"] == checks["post"] == checks["pre2"], \
        (src, checks)
    return {k: statistics.median(v) for k, v in times.items()}, \
        checks["post"]


def main():
    print("loadavg", os.getloadavg())
    it = mr.Interpreter()
    it.run(mr.parse_source(SETUP))
    # trigger kernel build/calibration before timing
    it.run(mr.parse_source("out=A*A;"))
    print("state", {k: v for k, v in mr._speed1352_state.items()
                    if k != "dll"})
    results = {}
    for name, src in FORMS.items():
        reps = 25 if name == "matmul200" else 45
        h = HITS[0]
        med, chk = bench_form(it, src, reps=reps)
        results[name] = (med, chk)
        print(f"{name:24s} pre={med['pre']:9.1f}us "
              f"post={med['post']:9.1f}us "
              f"pre2={med['pre2']:9.1f}us "
              f"ratio={med['pre'] / med['post']:.2f}x "
              f"hits={HITS[0] - h} check={chk!r}")
    # NumPy same operands, for reference
    a = np.asarray(it.env["A"])
    for arm in ("numpy100",):
        ts = []
        for rep in range(30):
            t0 = time.process_time(); c = a @ a
            if rep >= 5:
                ts.append((time.process_time() - t0) * 1e6)
        print(f"{arm:24s} median={statistics.median(ts):.1f}us "
              f"check={float(c.sum())!r}")
    # Julia same script, 3 fresh processes
    julia = os.path.expanduser("~/.juliaup/bin/julia")
    if not os.path.exists(julia):
        julia = shutil.which("julia")
    if julia:
        runs = {}
        for _ in range(3):
            out = subprocess.run([julia, "-e", JULIA_SRC],
                                 capture_output=True, text=True,
                                 timeout=300)
            for line in out.stdout.splitlines():
                name, t, chk = line.split()
                runs.setdefault(name, []).append(
                    (float(t) * 1e6, float(chk)))
        for name, vals in runs.items():
            med = statistics.median(v[0] for v in vals)
            print(f"julia_{name:18s} median={med:.1f}us "
                  f"runs={[round(v[0], 1) for v in vals]} "
                  f"check={vals[0][1]!r}")
    else:
        print("julia absent")


if __name__ == "__main__":
    main()
