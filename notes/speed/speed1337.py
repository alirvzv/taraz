#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Lane-3 speed, step 1337: same-script fixed-set benchmark
(cell build / cell sum / ready-vector sum / scalar loop /
matmul100) Taraz vs Julia vs NumPy (Octave if present), plus
ONE standalone prototype for the largest ratio: an eval_call
fast path for sum(var) on a float64 row/col vector, arm A
keeping the current longdouble accumulation bit-for-bit,
arm B calling a small Rust Neumaier/two-sum cdylib kernel
(compiled to /tmp, ctypes, data pointer). Prototype is
monkeypatched on one Interpreter instance in this process
only; no product code is touched, nothing is landed.
Method: Taraz parsed program, steady state, process_time,
rotated interleaved rounds, median; Julia native equivalents,
median of 15 in each of 3 fresh processes, median of those;
NumPy same-process rotated rounds. Checksums verified.
"""
import ctypes
import json
import os
import shutil
import statistics
import subprocess
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
import mr  # noqa: E402
import numpy as np  # noqa: E402

JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")

FORMS = {
    "cell_build": "c=cell(1,2000); for i=1:2000; c{i}=i; end;",
    "cell_sum": "out=sum([c{:}]);",
    "sum_vec": "out=sum(vv);",
    "scalar_loop": "s=0; for i=1:20000; s=s+i; end; out=s;",
    "matmul100": "out=A*A;",
}
SETUP = ("vv=1:2000; c=cell(1,2000); "
         "for i=1:2000; c{i}=i; end; "
         "A=sin((1:100)'*(1:100));")
EXPECTED = {"cell_build": None, "cell_sum": 2001000.0,
            "sum_vec": 2001000.0, "scalar_loop": 200010000.0,
            "matmul100": None}  # matmul: cross-checked vs NumPy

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
loopf() = (s = 0.0; for i in 1:20000 s += i end; s)
A = sin.((1:100) .* (1:100)')
forms = [("cell_build", build, x -> sum(x)),
         ("cell_sum", () -> sum(c), identity),
         ("sum_vec", () -> sum(vv), identity),
         ("scalar_loop", loopf, identity),
         ("matmul100", () -> A * A, x -> sum(x))]
for (name, f, chk) in forms
    t, out = med(f)
    println(name, " ", t, " ", chk(out))
end
"""

RUST_SRC = r"""
// Neumaier-style compensated sum: 4 independent two-sum
// accumulators (ILP), merged with compensation at the end.
// Returns hi+lo in *out; returns 1 if any input was
// non-finite (caller falls back), else 0.
#[no_mangle]
pub extern "C" fn sum_comp(ptr: *const f64, n: usize,
                           out: *mut f64) -> i32 {
    let xs = unsafe { std::slice::from_raw_parts(ptr, n) };
    let mut s = [0.0f64; 4];
    let mut c = [0.0f64; 4];
    let mut bad = 0i32;
    let mut i = 0usize;
    while i + 4 <= n {
        for k in 0..4 {
            let x = xs[i + k];
            if !x.is_finite() { bad = 1; }
            let t = s[k] + x;
            let z = t - s[k];
            c[k] += (s[k] - (t - z)) + (x - z);
            s[k] = t;
        }
        i += 4;
    }
    while i < n {
        let x = xs[i];
        if !x.is_finite() { bad = 1; }
        let t = s[0] + x;
        let z = t - s[0];
        c[0] += (s[0] - (t - z)) + (x - z);
        s[0] = t;
        i += 1;
    }
    // merge accumulators + compensations, compensated
    let mut ms = 0.0f64;
    let mut mc = 0.0f64;
    for k in 0..4 {
        for x in [s[k], c[k]] {
            let t = ms + x;
            let z = t - ms;
            mc += (ms - (t - z)) + (x - z);
            ms = t;
        }
    }
    unsafe { *out = ms + mc; }
    bad
}
"""


def loadavg():
    return [float(x) for x in open("/proc/loadavg").read().split()[:3]]


def taraz_bench(it, rounds=41):
    progs = {k: mr.parse_source(v) for k, v in FORMS.items()}
    for p in progs.values():
        it.run(p)
    ts = {k: [] for k in FORMS}
    names = list(FORMS)
    for r in range(rounds):
        order = names[r % len(names):] + names[:r % len(names)]
        for name in order:
            if name == "cell_sum":
                it.run(progs["cell_build"])  # fresh lazy cell
            t0 = time.process_time()
            it.run(progs[name])
            ts[name].append(time.process_time() - t0)
    out = {}
    for name in names:
        it.run(progs[name])
        chk = None
        if name == "cell_build":
            it.run(mr.parse_source("out=sum([c{:}]);"))
            chk = float(np.asarray(it.env["out"]).ravel()[0])
        elif name == "matmul100":
            chk = float(np.asarray(it.env["out"]).sum())
        else:
            chk = float(np.asarray(it.env["out"]).ravel()[0])
        out[name] = {"us_median": statistics.median(ts[name]) * 1e6,
                     "us_min": min(ts[name]) * 1e6, "check": chk}
    return out


def julia_bench():
    if not JULIA:
        return None
    per = {}
    for _ in range(3):
        r = subprocess.run([JULIA, "-e", JULIA_SRC],
                           capture_output=True, text=True,
                           timeout=300)
        if r.returncode != 0:
            raise RuntimeError("julia: " + r.stderr[-500:])
        for line in r.stdout.splitlines():
            name, t, chk = line.split()
            per.setdefault(name, []).append(
                (float(t) * 1e6, float(chk)))
    return {k: {"us_median": statistics.median(
                    [t for t, _ in v]),
                "us_runs": [t for t, _ in v],
                "check": v[0][1]} for k, v in per.items()}


def numpy_bench(rounds=41):
    vv = np.arange(1.0, 2001.0)
    lst = list(range(1, 2001))
    A = np.sin(np.outer(np.arange(1, 101), np.arange(1, 101)))

    def cell_build():
        c = [None] * 2000
        for i in range(2000):
            c[i] = i + 1
        return c

    fns = {
        "cell_build": cell_build,          # python list equiv
        "cell_sum": lambda: sum(lst),      # python list equiv
        "sum_vec_f64": lambda: np.sum(vv),
        "sum_vec_longdouble": lambda: np.sum(
            vv, dtype=np.longdouble),
        "matmul100": lambda: A @ A,
    }
    ts = {k: [] for k in fns}
    names = list(fns)
    for k, f in fns.items():
        f()
    for r in range(rounds):
        order = names[r % len(names):] + names[:r % len(names)]
        for name in order:
            t0 = time.process_time()
            fns[name]()
            ts[name].append(time.process_time() - t0)
    return {k: {"us_median": statistics.median(v) * 1e6,
                "us_min": min(v) * 1e6} for k, v in ts.items()}


def build_rust():
    rustc = shutil.which("rustc") or os.path.expanduser(
        "~/.cargo/bin/rustc")
    if not os.path.exists(rustc):
        return None, "rustc absent"
    tmp = tempfile.mkdtemp(prefix="speed1337-")
    src = os.path.join(tmp, "sum_comp.rs")
    lib = os.path.join(tmp, "libsum_comp.so")
    open(src, "w").write(RUST_SRC)
    r = subprocess.run([rustc, "-O", "-C", "opt-level=3",
                        "--crate-type", "cdylib", src,
                        "-o", lib],
                       capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        return None, r.stderr[-500:]
    dll = ctypes.CDLL(lib)
    dll.sum_comp.restype = ctypes.c_int
    dll.sum_comp.argtypes = [ctypes.c_void_p, ctypes.c_size_t,
                             ctypes.POINTER(ctypes.c_double)]
    return dll, lib


def prototype(it, dll):
    """Standalone fast path for `out=sum(var);` wrapping
    Interpreter._exec (the top statement layer; an eval_call
    wrapper never fires for this form -- measured: instance
    spies on eval/eval_call/call_named stayed silent, the
    statement chain captures its callees in closures).
    Guards mirror ext_speed1331's shadowing gate. Arm A
    keeps longdouble accumulation bit-for-bit; arm B calls
    the Rust compensated kernel. ABBA-rotated, one process.
    Differential accuracy of arm B vs longdouble included."""
    prog = mr.parse_source("out=sum(vv);")
    orig_exec = mr.Interpreter._exec
    state = {"arm": "current"}

    def fast_exec(self, st):
        if (state["arm"] == "current" or len(st) != 5
                or st[0] != "assign" or st[4] is not True
                or not isinstance(st[1], str)
                or st[2][0] != "call" or st[2][1] != "sum"
                or len(st[2][2]) != 1
                or st[2][2][0][0] != "var"
                or "sum" in self.env or "sum" in self.functions
                or "sum" in self.classes or self._imports
                or self._import_wildcards or self._frames
                or getattr(self, "_echo_results", False)):
            return orig_exec(self, st)
        a = self.env.get(st[2][2][0][1])
        if (type(a) is not np.ndarray or a.dtype != np.float64
                or a.ndim != 2 or min(a.shape) != 1
                or not a.flags.c_contiguous
                or self._find_plain_cached("sum") is not None):
            return orig_exec(self, st)
        if state["arm"] == "rust" and dll is not None:
            out = ctypes.c_double()
            if dll.sum_comp(a.ctypes.data, a.size,
                            ctypes.byref(out)):
                return orig_exec(self, st)  # non-finite
            self.env[st[1]] = np.array([[out.value]])
            return None
        self.env[st[1]] = np.array([[float(np.sum(
            a, dtype=np.longdouble))]])
        return None

    arms = ["current", "longdouble"] + (["rust"] if dll else [])
    ts = {a: [] for a in arms}
    mr.Interpreter._exec = fast_exec
    try:
        for a in arms:  # warm
            state["arm"] = a
            it.run(prog)
            assert float(np.asarray(it.env["out"]).ravel()[0]) \
                == 2001000.0, a
        for r in range(60):
            order = arms[r % len(arms):] + arms[:r % len(arms)]
            for a in order:
                state["arm"] = a
                t0 = time.process_time()
                it.run(prog)
                ts[a].append(time.process_time() - t0)
    finally:
        mr.Interpreter._exec = orig_exec
    timing = {a: {"us_median": statistics.median(v) * 1e6,
                  "us_min": min(v) * 1e6} for a, v in ts.items()}

    diff = None
    if dll is not None:
        rng = np.random.default_rng(1337)
        cases = []
        for scale in (1e-8, 1.0, 1e8, 1e16):
            for _ in range(200):
                cases.append(rng.standard_normal(2000) * scale)
        for _ in range(200):  # mixed magnitudes
            cases.append(rng.standard_normal(2000)
                         * 10.0 ** rng.integers(-12, 13, 2000))
        adv = np.ones(100000)
        adv[0] = 1e16
        adv[-1] = -1e16
        cases.append(adv)  # step-27 witness, exact 99998
        exact = 0
        max_ulp = 0
        worst = None
        for v in cases:
            ref = float(np.sum(v, dtype=np.longdouble))
            got = _rust_sum(dll, v)
            if got == ref:
                exact += 1
            else:
                ulp = abs(int(np.float64(got).view(np.int64))
                          - int(np.float64(ref).view(np.int64)))
                if ulp > max_ulp:
                    max_ulp, worst = ulp, (ref, got)
        diff = {"cases": len(cases),
                "bit_exact_vs_longdouble": exact,
                "max_ulp_diff": int(max_ulp), "worst": worst,
                "step27_witness_got": float(_rust_sum(dll, adv)),
                "step27_exact": 99998.0}
    return {"timing": timing, "differential_rust": diff}


def _rust_sum(dll, v):
    out = ctypes.c_double()
    dll.sum_comp(np.ascontiguousarray(v, dtype=np.float64)
                 .ctypes.data, v.size, ctypes.byref(out))
    return out.value


def main():
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                          cwd=ROOT, capture_output=True,
                          text=True).stdout.strip()
    res = {"head": head, "loadavg_start": loadavg(),
           "julia": JULIA, "octave": OCTAVE,
           "numpy_version": np.__version__}
    it = mr.Interpreter()
    it.run(mr.parse_source(SETUP))
    res["taraz"] = taraz_bench(it)
    res["loadavg_mid"] = loadavg()
    res["julia_bench"] = julia_bench()
    res["numpy"] = numpy_bench()
    dll, info = build_rust()
    res["rust_lib"] = info
    it.run(mr.parse_source(SETUP))
    res["prototype_sum_vec"] = prototype(it, dll)
    res["loadavg_end"] = loadavg()
    # checksums
    for name, exp in EXPECTED.items():
        if exp is not None:
            assert abs(res["taraz"][name]["check"] - exp) < 1e-9, name
            assert abs(res["julia_bench"][name]["check"]
                       - exp) < 1e-9, name
    A = np.sin(np.outer(np.arange(1, 101), np.arange(1, 101)))
    assert abs(res["taraz"]["matmul100"]["check"]
               - float((A @ A).sum())) < 1e-6
    assert abs(res["julia_bench"]["matmul100"]["check"]
               - float((A @ A).sum())) < 1e-6
    out_path = os.path.join(os.path.dirname(
        os.path.abspath(__file__)), "speed1337-results.json")
    json.dump(res, open(out_path, "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
