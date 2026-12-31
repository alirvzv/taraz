#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__))))
"""Lane-3 speed bench, step 1325: the landed ext module
ext/speed/ext_speed1325.py (Rust [C{:}] kernel + direct
sum/length/numel dispatch, from the step-1319 prototype),
measured in place -- no prototype seating. Arms interleave
in one process via mr._speed1325_enabled/_dispatch flags:
pre (both off = step-1313 stack), kernel only, full, A/A;
median of 41, process_time, rotated order, checksums equal.
Correctness probes diff pre vs kernel vs full bit-for-bit,
including sum shadowing; fallback probes run subprocesses
(kill switch; rustc absent + fresh cache + sync build).
Same-script Julia forms and NumPy floors after; Octave
reported absent if absent. Cold-compile and import cost
measured in subprocesses. No product code is touched here.
"""
import os
import shutil
import statistics
import subprocess
import sys
import time

os.environ["TARAZ_SPEED1325_SYNC"] = "1"  # deterministic warm
ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
os.chdir(ROOT)
import mr  # noqa: E402
import numpy as np  # noqa: E402

SETUP = ("c=cell(1,2000); for i=1:2000; c{i}=i; end; "
         "d=num2cell(2001:4000); "
         "g=num2cell(reshape(1:2000,40,50)); vv=1:2000;")
FORMS = {
    "concat": "v=[c{:}]; out=[length(v) sum(v)];",
    "concat_sum": "s2=sum([c{:}]); out=[s2 s2];",
    "two_seg": "v=[c{:} d{:}]; out=[length(v) sum(v)];",
    "two_row": "v=[c{:}; d{:}]; out=[numel(v) sum(sum(v))];",
    "grid40x50": "v=[g{:}]; out=[length(v) sum(v)];",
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
    "grid40x50": (2000.0, 2001000.0),
    "read_ctrl": (2001000.0, 2001000.0),
    "scalar_ctrl": (200010000.0, 200010000.0),
}
# arm -> (kernel enabled, dispatch enabled)
ARMS = (("pre", False, False), ("kernel", True, False),
        ("full", True, True), ("aa", True, True))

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
    "vec=collect(1.0:2000.0); vecsumf()=sum(vec); "
    "for f in (build,readf,concatf,vecsumf) "
    "t,out=med(f); println(t); "
    "println(f===build ? sum(out) : out) end")


def set_arm(kernel, dispatch):
    mr._speed1325_enabled[0] = kernel
    mr._speed1325_dispatch[0] = dispatch


def correctness_probes(it):
    probes = [
        "c=cell(1,100); for i=1:100; c{i}=i; end; "
        "c{50}=int64(7); out=sum([c{:}]);",
        "c=cell(1,100); for i=1:100; c{i}=i; end; "
        "c{50}=[1 2]; out=[c{:}];",
        "c=num2cell(1:100); c{3}=[]; out=sum([c{:}]);",
        "c=num2cell(1:100); c{3}='x'; out=[c{:}];",
        "c=num2cell(complex(1:100,1)); out=sum([c{:}]);",
        "c=num2cell(single(1:100)); out=sum([c{:}]);",
        "c=num2cell(reshape(1:100,10,10)); "
        "out=[c{:}]; out=out(1:5);",
        # shadowing: sum/length as variables must behave
        # exactly as the pre stack on the taken form
        "sum=3; c=num2cell(1:100); out=sum([c{:}]);",
        "length=3; c=num2cell(1:100); out=length([c{:}]);",
        "c=num2cell(1:100); out=[length([c{:}]) "
        "numel([c{:}])];",
        # below the 64 threshold: delegate, same result
        "c=num2cell(1:10); out=sum([c{:}]);",
        # -0.0 / NaN payloads survive the byte copy
        "c=num2cell([1 -0 2]); c=repmat(c,1,30); "
        "out=[c{:}]; out=out(2);",
    ]
    for src in probes:
        results = []
        for _, kernel, dispatch in ARMS[:3]:
            set_arm(kernel, dispatch)
            try:
                it.run(mr.parse_source(src))
                v = it.env["out"]
                results.append(("ok", np.asarray(v).dtype.str,
                                np.asarray(v).tobytes()))
            except Exception as e:  # noqa: BLE001
                results.append(("err", type(e).__name__))
        assert results[0] == results[1] == results[2], \
            (src, results)
    print(f"correctness probes: {len(probes)}/{len(probes)} "
          "identical pre/kernel/full")


def subprocess_probe(label, env_extra, code):
    env = dict(os.environ, **env_extra)
    r = subprocess.run([sys.executable, "-c", code], env=env,
                       capture_output=True, text=True,
                       timeout=300, cwd=ROOT)
    print(f"{label}: rc={r.returncode} "
          f"{r.stdout.strip()} {r.stderr.strip()[-200:]}")
    assert r.returncode == 0, label


def main():
    print("load start", [round(x, 2)
                         for x in os.getloadavg()])
    it = mr.Interpreter()
    it.run(mr.parse_source(SETUP))
    # first eligible form triggers the sync build (warm)
    set_arm(True, True)
    t0 = time.process_time()
    it.run(mr.parse_source(FORMS["concat_sum"]))
    print(f"kernel state {mr._speed1325_state['status']} "
          f"error={mr._speed1325_state['error']} "
          f"first-eligible {time.process_time() - t0:.3f}s "
          "(cached .so reuse if fast)")
    assert mr._speed1325_state["status"] == "ready"
    correctness_probes(it)
    it = mr.Interpreter()  # probes leave sum/length shadows
    it.run(mr.parse_source(SETUP))
    asts = {k: mr.parse_source(v) for k, v in FORMS.items()}
    for _, kernel, dispatch in ARMS[:3]:
        set_arm(kernel, dispatch)
        for name, ast in asts.items():
            it.run(ast)
            out = tuple(float(x) for x in
                        np.asarray(it.env["out"]).ravel())
            assert out == EXPECTED[name], (name, out)
    raw = {name: {a: [] for a, _, _ in ARMS} for name in FORMS}
    for r in range(41):
        order = ARMS[r % 4:] + ARMS[:r % 4]
        for name, ast in asts.items():
            for arm, kernel, dispatch in order:
                set_arm(kernel, dispatch)
                t0 = time.process_time()
                it.run(ast)
                raw[name][arm].append(
                    time.process_time() - t0)
    set_arm(True, True)
    for name in FORMS:
        med = {a: statistics.median(v) * 1e6
               for a, v in raw[name].items()}
        print(f"{name}: pre {med['pre']:.1f} us -> "
              f"kernel {med['kernel']:.1f} -> "
              f"full {med['full']:.1f} us "
              f"(A/A {med['aa']:.1f}), "
              f"{med['pre'] / med['full']:.2f}x")
    for label, src in (
            ("taraz cell build",
             "c2=cell(1,2000); for i=1:2000; c2{i}=i; end; "
             "out=[c2{2000} c2{2000}];"),
            ("taraz vec sum", "s2=sum(vv); out=[s2 s2];")):
        ast = mr.parse_source(src)
        ts = []
        for _ in range(41):
            t0 = time.process_time()
            it.run(ast)
            ts.append(time.process_time() - t0)
        print(f"{label}: "
              f"{statistics.median(ts) * 1e6:.1f} us")
    cells = it.env["c"].data[0]
    for label, f in (
            ("fromiter map item",
             lambda: np.fromiter(
                 map(np.ndarray.item, cells),
                 np.float64, 2000)),
            ("sum row", lambda: np.sum(
                np.arange(1.0, 2001.0)))):
        ts = []
        for _ in range(41):
            t0 = time.process_time()
            f()
            ts.append(time.process_time() - t0)
        print(f"floor {label}: "
              f"{statistics.median(ts) * 1e6:.1f} us")
    if JULIA and os.path.exists(JULIA):
        per = {p: [] for p in ("build", "read", "concat",
                               "vecsum")}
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
    # fallback + cost probes in fresh processes
    probe_src = (
        "import mr, numpy as np; it=mr.Interpreter(); "
        "it.run(mr.parse_source('c=num2cell(1:2000); "
        "out=sum([c{:}]);')); "
        "print(float(np.asarray(it.env['out']).ravel()[0]), "
        "getattr(mr,'_speed1325_state',{}).get('status'), "
        "getattr(mr,'_speed1325_state',{}).get('error'))")
    subprocess_probe("kill switch",
                     {"TARAZ_NO_SPEED1325": "1"}, probe_src)
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        # rustc absent: empty PATH, HOME without .cargo,
        # fresh cache, sync build -> failed + delegate
        subprocess_probe(
            "rustc absent fallback",
            {"PATH": td, "HOME": td,
             "TARAZ_SPEED1325_CACHE": os.path.join(td, "cache"),
             "TARAZ_SPEED1325_SYNC": "1"}, probe_src)
        # cold compile cost, fresh cache, sync
        t0 = time.time()
        subprocess_probe(
            "cold compile",
            {"TARAZ_SPEED1325_CACHE": os.path.join(td, "cold"),
             "TARAZ_SPEED1325_SYNC": "1"}, probe_src)
        print(f"cold compile wall (incl import+run): "
              f"{time.time() - t0:.2f}s")
    for label, extra in (("import on", {}),
                         ("import kill-switch",
                          {"TARAZ_NO_SPEED1325": "1"})):
        ts = []
        for _ in range(3):
            env = dict(os.environ, **extra)
            t0 = time.time()
            subprocess.run([sys.executable, "-c",
                            "import mr; mr.run_source('x=1;')"],
                           env=env, capture_output=True,
                           timeout=120, cwd=ROOT, check=True)
            ts.append(time.time() - t0)
        print(f"{label}: median {statistics.median(ts):.3f}s")
    print("load end", [round(x, 2) for x in os.getloadavg()])


if __name__ == "__main__":
    main()
