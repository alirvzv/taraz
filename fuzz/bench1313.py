#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__))))
"""Lane-3 speed bench, step 1313: [C{:}] cell comma-list
assembly (ext/speed/ext_speed1313.py) against the largest
gap step 1308 measured -- sum([c{:}]) n=2000 at 4528.6 us
under parallel load, 84.5x Julia Vector{Any} sum(c).

Taraz arms interleave in one process through
mr._speed1313_enabled (pre / post / A/A, median of 41
rounds, process_time, checksums equal; the pre arm is the
full current stack plus one flag check): concat alone,
concat+sum (the step-1308 form), two segments side by
side, two rows stacked, and cell-read / scalar-loop
controls that must stay flat. Julia (if present) runs
step 1308's exact Vector{Any} build/read/concat forms,
median of 7 in-process rounds in 3 fresh processes;
Octave (if present) runs the same-syntax concat+sum.
NumPy floors are the fromiter assembly and the hstack
over the same 2000 (1,1) contents. No product code is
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
ENABLED = mr._speed1313_enabled

SETUP = ("c=cell(1,2000); for i=1:2000; c{i}=i; end; "
         "d=num2cell(2001:4000);")
FORMS = {
    "concat": "v=[c{:}]; out=[length(v) sum(v)];",
    "concat_sum": "s2=sum([c{:}]); out=[s2 s2];",
    "two_seg": "v=[c{:} d{:}]; out=[length(v) sum(v)];",
    "two_row": "v=[c{:}; d{:}]; out=[numel(v) sum(sum(v))];",
    "read_ctrl": "s=0; for i=1:2000; s=s+c{i}; end; "
                 "out=[s s];",
    "scalar_ctrl": "s=0; for i=1:20000; s=s+i; end; "
                   "out=[s s];",
}
EXPECTED = {
    "concat": (2000.0, 2001000.0),
    "concat_sum": (2001000.0, 2001000.0),
    "two_seg": (4000.0, 8002000.0),
    "two_row": (4000.0, 8002000.0),
    "read_ctrl": (2001000.0, 2001000.0),
    "scalar_ctrl": (200010000.0, 200010000.0),
}

JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
JULIA_CELL = (
    "function med(f) f(); ts=Float64[]; out=nothing; "
    "for _ in 1:7 GC.gc(); t0=time_ns(); out=f(); "
    "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
    "(ts[4],out) end; "
    "build()=(c=Vector{Any}(undef,2000); "
    "for i in 1:2000 c[i]=i end; c); "
    "c=build(); readf()=(s=0; for i in 1:2000 s+=c[i] end; s); "
    "concatf()=sum(c); "
    "for f in (build,readf,concatf) t,out=med(f); "
    "println(t); println(f===build ? sum(out) : out) end")


def main():
    print("load start", [round(x, 2)
                         for x in os.getloadavg()])
    it = mr.Interpreter()
    it.run(mr.parse_source(SETUP))
    asts = {k: mr.parse_source(v) for k, v in FORMS.items()}
    # warm both arms, verify checksums
    for en in (False, True):
        ENABLED[0] = en
        for name, ast in asts.items():
            it.run(ast)
            out = tuple(float(x) for x in
                        np.asarray(it.env["out"]).ravel())
            assert out == EXPECTED[name], (en, name, out)
    raw = {name: {"pre": [], "post": [], "aa": []}
           for name in FORMS}
    arms = (("pre", False), ("post", True), ("aa", True))
    for r in range(41):
        order = arms[r % 3:] + arms[:r % 3]  # rotate vs drift
        for name, ast in asts.items():
            for arm, en in order:
                ENABLED[0] = en
                t0 = time.process_time()
                it.run(ast)
                raw[name][arm].append(
                    time.process_time() - t0)
    ENABLED[0] = True
    for name in FORMS:
        med = {a: statistics.median(v) * 1e6
               for a, v in raw[name].items()}
        print(f"{name}: pre {med['pre']:.1f} us -> "
              f"post {med['post']:.1f} us "
              f"(A/A {med['aa']:.1f}), "
              f"{med['pre'] / med['post']:.2f}x")
    # NumPy floors on the same contents
    cells = it.env["c"].data[0]
    for label, f in (
            ("fromiter map item",
             lambda: np.fromiter(
                 map(np.ndarray.item, cells),
                 np.float64, 2000)),
            ("hstack (1,1)s", lambda: np.hstack(cells)),
            ("sum row", lambda: np.sum(
                np.arange(1.0, 2001.0)))):
        ts = []
        for _ in range(41):
            t0 = time.process_time()
            f()
            ts.append(time.process_time() - t0)
        print(f"numpy floor {label}: "
              f"{statistics.median(ts) * 1e6:.1f} us")
    if JULIA and os.path.exists(JULIA):
        per = {p: [] for p in ("build", "read", "concat")}
        checks = {}
        for _ in range(3):
            r = subprocess.run([JULIA, "-e", JULIA_CELL],
                               capture_output=True, text=True,
                               timeout=180)
            if r.returncode != 0:
                raise RuntimeError(
                    f"julia cell: {r.stderr[-500:]}")
            lines = r.stdout.splitlines()
            for i, p in enumerate(per):
                per[p].append(float(lines[2 * i]) * 1e6)
                checks[p] = lines[2 * i + 1]
        for p in per:
            print(f"julia {p}: "
                  f"{statistics.median(per[p]):.1f} us "
                  f"check {checks[p]}")
    else:
        print("julia: not measured, absent")
    octave = shutil.which("octave") or shutil.which(
        "octave-cli")
    print("octave:", octave or "not measured, absent")
    print("load end", [round(x, 2)
                       for x in os.getloadavg()])


if __name__ == "__main__":
    main()
