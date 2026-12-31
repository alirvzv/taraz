#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__))))
"""Lane-3 speed bench, step 1331: lazy numeric cell column
(ext/speed/ext_speed1331.py) for the cell-build loop, the
largest competitor gap after step 1325 (~12x Julia).
Arms interleave in one process via mr._speed1331_enabled:
pre (flag cleared = full pre-step stack), post, A/A;
median of 41, process_time, rotated order, checksums
verified per form. Controls: cell read / concat /
concat_sum / scalar loop must not regress. Differential
probes diff pre vs post bit-for-bit (values, errors,
aliasing, materialisation paths). Same-script Julia forms
after; Octave reported absent if absent; NumPy floors.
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

BUILD = "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
FORMS = {
    "build": (BUILD + " out=i;", None),
    "build_affine": ("c=cell(1,2000); for i=1:2000; "
                     "c{i}=2*i+1; end; out=i;", None),
    "build_growth": ("clear c; for i=1:2000; c{i}=i; end; "
                     "out=i;", None),
    "read_ctrl": ("s=0; for i=1:2000; s=s+c{i}; end; "
                  "out=s;", BUILD),
    "concat_ctrl": ("v=[c{:}]; out=sum(v);", BUILD),
    "concat_sum_ctrl": ("out=sum([c{:}]);", BUILD),
    "scalar_ctrl": ("s=0; for i=1:20000; s=s+i; end; "
                    "out=s;", None),
}
EXPECTED = {
    "build": 2000.0, "build_affine": 2000.0,
    "build_growth": 2000.0, "read_ctrl": 2001000.0,
    "concat_ctrl": 2001000.0, "concat_sum_ctrl": 2001000.0,
    "scalar_ctrl": 200010000.0,
}
ARMS = (("pre", False), ("post", True), ("aa", True))

JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
JULIA_CELL = (
    "function med(f) f(); ts=Float64[]; out=nothing; "
    "for _ in 1:15 GC.gc(); t0=time_ns(); out=f(); "
    "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
    "(ts[8],out) end; "
    "build()=(c=Vector{Any}(undef,2000); "
    "for i in 1:2000 c[i]=i end; c); "
    "affine()=(c=Vector{Any}(undef,2000); "
    "for i in 1:2000 c[i]=2*i+1 end; c); "
    "c=build(); readf()=(s=0; for i in 1:2000 s+=c[i] end; s); "
    "concatf()=sum(c); "
    "for f in (build,affine,readf,concatf) "
    "t,out=med(f); println(t); "
    "println(f===build||f===affine ? sum(out) : out) end")


def set_arm(enabled):
    mr._speed1331_enabled[0] = enabled


def probes(it):
    cases = [
        BUILD + " out=sum([c{:}]);",
        BUILD + " d=c; d{1}=99; out=[c{1} d{1} sum([c{:}])];",
        BUILD + " x=c{2}; x(1)=77; out=[c{2} x];",
        BUILD + " c{1}=99; out=sum([c{:}]);",
        BUILD + " t=c'; out=[size(t) sum([t{:}])];",
        BUILD + " out=[length(c) numel(c) size(c) c{5}];",
        BUILD + " v=[c{:} 5]; out=[length(v) sum(v)];",
        BUILD + " d=num2cell(1:3); v=[c{:} d{:}]; "
                "out=sum(v);",
        BUILD + " out=cellfun(@(x) x+1, c); out=sum([out{:}]);",
        "c=cell(2000,1); for i=1:2000; c{i,1}=2*i+1; end; "
        "out=[size(c) sum([c{:}]) c{3,1}];",
        "c=cell(1,2000); k=3; for i=1:2000; c{i}=k*i-1; end; "
        "out=sum([c{:}]);",
        "c=cell(1,200); for i=1:200; c{i}=5; end; "
        "out=sum([c{:}]);",
        "c=cell(1,200); for i=1:200; c{i}=1e308*i; end; "
        "out=c{2};",
        "for i=1:200; c{i,1}=i; end; out=[size(c) "
        "sum([c{:}])];",
        "c=cell(1,200); for i=1:200; c{i}=i*i; end; "
        "out=sum([c{:}]);",
        "c=cell(1,2000); for i=1:1000; c{i}=i; end; "
        "out=[c{500} isempty(c{1500})];",
        "c=cell(1,200); for i=1:2:199; c{i}=i; end; "
        "out=c{199};",
        BUILD + " s=1; for i=2000:-1:1; s=s+c{i}; end; "
        "out=s;",
        BUILD + " s=0; for i=1:2000; s=c{i}-s; end; out=s;",
        "sum=3; " + BUILD + " out=sum([c{:}]);",
        BUILD + " out=c{2001};",
        BUILD + " out=isequal(c, c);",
        BUILD + " e=c; e{1}=1; out=isequal(c, e);",
    ]
    for src in cases:
        results = []
        for _, enabled in ARMS[:2]:
            set_arm(enabled)
            try:
                it.run(mr.parse_source(
                    "clear c d e t v x s out k sum; " + src))
                v = np.asarray(it.env["out"])
                results.append(("ok", v.dtype.str, v.tobytes()))
            except Exception as e:  # noqa: BLE001
                results.append(("err", type(e).__name__,
                                str(e)))
        assert results[0] == results[1], (src, results)
    print(f"differential probes: {len(cases)}/{len(cases)} "
          "pre==post")
    # laziness witnesses (post arm only)
    set_arm(True)
    it.run(mr.parse_source(BUILD))
    c = it.env["c"]
    assert type(c) is mr._speed1331_lazy
    assert c._buf1331 is not None
    it.run(mr.parse_source("out=sum([c{:}]);"))
    assert c._buf1331 is not None, "concat_sum materialised"
    it.run(mr.parse_source(
        "s=0; for i=1:2000; s=s+c{i}; end;"))
    assert c._buf1331 is not None, "read materialised"
    it.run(mr.parse_source("x=c{5};"))
    assert c._buf1331 is not None, "c{5} materialised"
    it.run(mr.parse_source("c{1}=99;"))
    assert c._buf1331 is None, "slot write kept buffer"
    it.run(mr.parse_source("out=sum([c{:}]);"))
    assert float(it.env["out"][0, 0]) == 2001000.0 - 1 + 99
    print("laziness witnesses: build/concat_sum/read/c{5} "
          "stay lazy, slot write invalidates")


def main():
    it = mr.Interpreter()
    probes(it)
    print(f"loadavg start {os.getloadavg()}")
    times = {name: {arm: [] for arm, _ in ARMS}
             for name in FORMS}
    parsed = {name: (mr.parse_source(src),
                     mr.parse_source(setup) if setup else None)
              for name, (src, setup) in FORMS.items()}
    # Block-interleaved (ABBA rotation, 15 runs per block):
    # single-run interleaving let the pre arm's 2000-array
    # garbage and frequency state leak into the next arm
    # (post read 125 us interleaved vs ~47 us blocked, A/A
    # 49 us), so arms run in short rotating blocks instead.
    for name, (stmts, setup) in parsed.items():
        for block in range(6):
            arms = list(ARMS)
            arms = arms[block % 3:] + arms[:block % 3]
            if block % 2:
                arms.reverse()
            for arm, enabled in arms:
                set_arm(enabled)
                for rep in range(15):
                    if setup is not None:
                        it.run(setup)
                    t0 = time.process_time()
                    it.run(stmts)
                    dt = time.process_time() - t0
                    got = float(it.env["out"][0, 0])
                    assert got == EXPECTED[name], \
                        (name, arm, got)
                    if block >= 1:
                        times[name][arm].append(dt * 1e6)
    set_arm(True)
    print(f"loadavg end {os.getloadavg()}")
    print(f"{'form':<18} {'pre':>9} {'post':>9} {'aa':>9} "
          f"{'speedup':>8}")
    for name in FORMS:
        med = {arm: statistics.median(times[name][arm])
               for arm, _ in ARMS}
        print(f"{name:<18} {med['pre']:9.1f} {med['post']:9.1f} "
              f"{med['aa']:9.1f} {med['pre']/med['post']:7.2f}x")
    # NumPy floors
    floors = {
        "np_arange": lambda: np.arange(1.0, 2001.0),
        "np_views_list": lambda: list(
            np.arange(1.0, 2001.0).reshape(2000, 1, 1)),
        "py_float_list": lambda: [float(i)
                                  for i in range(2000)],
    }
    for name, fn in floors.items():
        ts = []
        for _ in range(41):
            t0 = time.process_time()
            fn()
            ts.append((time.process_time() - t0) * 1e6)
        print(f"floor {name}: {statistics.median(ts):.1f} us")
    if JULIA:
        for proc in range(3):
            r = subprocess.run([JULIA, "-e", JULIA_CELL],
                               capture_output=True, text=True,
                               timeout=300)
            lines = r.stdout.strip().splitlines()
            vals = [float(lines[i]) * 1e6
                    for i in range(0, len(lines), 2)]
            sums = [lines[i]
                    for i in range(1, len(lines), 2)]
            print(f"julia proc{proc}: build/affine/read/"
                  f"concat_sum us = "
                  f"{[round(v, 1) for v in vals]} sums={sums}")
    else:
        print("julia absent")
    print("octave:", shutil.which("octave") or "absent")


if __name__ == "__main__":
    main()
