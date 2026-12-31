#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Lane-3 speed, step 1343: re-run the fixed same-script set
(cell build / cell sum / ready-vector sum / scalar loop /
matmul100) Taraz vs Julia vs NumPy (Octave if present), then
advance the Rust hot-kernel spike one measured step past
step 1337: kernel v2 = 8 two-sum accumulators (v1: 4),
branchless finite check via exponent bits, both compiled
target-cpu=native; plus ctypes floor (noop), kernel-only
timing, and n-scaling 2k/20k/200k for the ready-vector sum
(Taraz current / longdouble arm / Rust v1 / Rust v2 vs Julia
native vs NumPy f64/longdouble). Prototype wraps
Interpreter._exec in this process only; no product code is
touched, mr.py untouched, nothing landed, no commit.
Method mirrors 1337: parsed program steady state,
process_time, rotated interleaved rounds, median; Julia
median of 15 in each of 3 fresh processes. Checksums and
differential accuracy vs longdouble verified."""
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
            "matmul100": None}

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
for n in (2000, 20000, 200000)
    v = collect(1.0:n)
    t, out = med(() -> sum(v))
    println("sum_n", n, " ", t, " ", out)
end
"""

# v1: step-1337 kernel verbatim in structure (4 accumulators,
# per-element is_finite branch). v2: 8 accumulators, finite
# check accumulated branchlessly from exponent bits, merge
# unrolled by the compiler. sum_noop measures the ctypes floor.
RUST_SRC = r"""
#[no_mangle]
pub extern "C" fn sum_noop(_ptr: *const f64, _n: usize,
                           out: *mut f64) -> i32 {
    unsafe { *out = 0.0; }
    0
}
#[no_mangle]
pub extern "C" fn sum_v1(ptr: *const f64, n: usize,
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
#[no_mangle]
pub extern "C" fn sum_v2(ptr: *const f64, n: usize,
                         out: *mut f64) -> i32 {
    let xs = unsafe { std::slice::from_raw_parts(ptr, n) };
    let mut s = [0.0f64; 8];
    let mut c = [0.0f64; 8];
    let mut mx = 0u64;
    let mut i = 0usize;
    while i + 8 <= n {
        for k in 0..8 {
            let x = xs[i + k];
            mx = mx.max((x.to_bits() >> 52) & 0x7ff);
            let t = s[k] + x;
            let z = t - s[k];
            c[k] += (s[k] - (t - z)) + (x - z);
            s[k] = t;
        }
        i += 8;
    }
    while i < n {
        let x = xs[i];
        mx = mx.max((x.to_bits() >> 52) & 0x7ff);
        let t = s[0] + x;
        let z = t - s[0];
        c[0] += (s[0] - (t - z)) + (x - z);
        s[0] = t;
        i += 1;
    }
    let mut ms = 0.0f64;
    let mut mc = 0.0f64;
    for k in 0..8 {
        for x in [s[k], c[k]] {
            let t = ms + x;
            let z = t - ms;
            mc += (ms - (t - z)) + (x - z);
            ms = t;
        }
    }
    unsafe { *out = ms + mc; }
    // non-finite <=> exponent 0x7ff <=> max exponent 0x7ff
    if mx == 0x7ff { 1 } else { 0 }
}

#[no_mangle]
pub extern "C" fn sum_v3(ptr: *const f64, n: usize,
                         out: *mut f64) -> i32 {
    // v1 structure (4 accumulators) + branchless max-exponent
    // finite check: isolates the check from accumulator count.
    let xs = unsafe { std::slice::from_raw_parts(ptr, n) };
    let mut s = [0.0f64; 4];
    let mut c = [0.0f64; 4];
    let mut mx = 0u64;
    let mut i = 0usize;
    while i + 4 <= n {
        for k in 0..4 {
            let x = xs[i + k];
            mx = mx.max((x.to_bits() >> 52) & 0x7ff);
            let t = s[k] + x;
            let z = t - s[k];
            c[k] += (s[k] - (t - z)) + (x - z);
            s[k] = t;
        }
        i += 4;
    }
    while i < n {
        let x = xs[i];
        mx = mx.max((x.to_bits() >> 52) & 0x7ff);
        let t = s[0] + x;
        let z = t - s[0];
        c[0] += (s[0] - (t - z)) + (x - z);
        s[0] = t;
        i += 1;
    }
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
    if mx == 0x7ff { 1 } else { 0 }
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
                it.run(progs["cell_build"])
            t0 = time.process_time()
            it.run(progs[name])
            ts[name].append(time.process_time() - t0)
    out = {}
    for name in names:
        it.run(progs[name])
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
        "cell_build": cell_build,
        "cell_sum": lambda: sum(lst),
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
    tmp = tempfile.mkdtemp(prefix="speed1343-")
    src = os.path.join(tmp, "sum_kernels.rs")
    lib = os.path.join(tmp, "libsum_kernels.so")
    open(src, "w").write(RUST_SRC)
    r = subprocess.run([rustc, "-O", "-C", "opt-level=3",
                        "-C", "target-cpu=native",
                        "-C", "codegen-units=1",
                        "--crate-type", "cdylib", src,
                        "-o", lib],
                       capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        return None, r.stderr[-500:]
    dll = ctypes.CDLL(lib)
    for fn in ("sum_noop", "sum_v1", "sum_v2", "sum_v3"):
        f = getattr(dll, fn)
        f.restype = ctypes.c_int
        f.argtypes = [ctypes.c_void_p, ctypes.c_size_t,
                      ctypes.POINTER(ctypes.c_double)]
    ver = subprocess.run([rustc, "--version"],
                         capture_output=True, text=True).stdout.strip()
    return dll, {"lib": lib, "rustc": ver,
                 "flags": "-O opt-level=3 target-cpu=native "
                          "codegen-units=1"}


def _call(fn, v):
    out = ctypes.c_double()
    bad = fn(np.ascontiguousarray(v, dtype=np.float64).ctypes.data,
             v.size, ctypes.byref(out))
    return out.value, bad


def prototype(it, dll):
    """Arms for `out=sum(vv);` wrapping Interpreter._exec:
    current / longdouble (bit-exact contract) / Rust v1 /
    Rust v2, at n=2000/20000/200000, ABBA-rotated per n.
    Plus ctypes floor + kernel-only at n=2000 and the
    differential accuracy of v1/v2 vs longdouble."""
    prog = mr.parse_source("out=sum(vv);")
    orig_exec = mr.Interpreter._exec
    state = {"arm": "current"}
    fns = {"rust_v1": dll.sum_v1, "rust_v2": dll.sum_v2,
           "rust_v3": dll.sum_v3} if dll else {}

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
        if state["arm"] in fns:
            out = ctypes.c_double()
            if fns[state["arm"]](a.ctypes.data, a.size,
                                 ctypes.byref(out)):
                return orig_exec(self, st)  # non-finite
            self.env[st[1]] = np.array([[out.value]])
            return None
        self.env[st[1]] = np.array([[float(np.sum(
            a, dtype=np.longdouble))]])
        return None

    arms = ["current", "longdouble"] + list(fns)
    scaling = {}
    mr.Interpreter._exec = fast_exec
    try:
        for n in (2000, 20000, 200000):
            it.env["vv"] = np.arange(1.0, n + 1.0).reshape(1, n)
            expect = n * (n + 1) / 2
            rounds = 60 if n == 2000 else 40 if n == 20000 else 25
            ts = {a: [] for a in arms}
            for a in arms:
                state["arm"] = a
                it.run(prog)
                assert float(np.asarray(
                    it.env["out"]).ravel()[0]) == expect, (n, a)
            for r in range(rounds):
                order = arms[r % len(arms):] + arms[:r % len(arms)]
                for a in order:
                    state["arm"] = a
                    t0 = time.process_time()
                    it.run(prog)
                    ts[a].append(time.process_time() - t0)
            scaling[str(n)] = {
                a: {"us_median": statistics.median(v) * 1e6,
                    "us_min": min(v) * 1e6} for a, v in ts.items()}
            # NumPy reference at this n, same process
            v = np.arange(1.0, n + 1.0)
            for label, f in (("numpy_f64", lambda: np.sum(v)),
                             ("numpy_longdouble",
                              lambda: np.sum(v, dtype=np.longdouble))):
                f()
                tts = []
                for _ in range(rounds):
                    t0 = time.process_time()
                    f()
                    tts.append(time.process_time() - t0)
                scaling[str(n)][label] = {
                    "us_median": statistics.median(tts) * 1e6,
                    "us_min": min(tts) * 1e6}
    finally:
        mr.Interpreter._exec = orig_exec

    floor = None
    diff = None
    if dll is not None:
        v = np.arange(1.0, 2001.0)
        floor = {}
        ptr = v.ctypes.data
        out = ctypes.c_double()
        for label, fn in (("ctypes_noop", dll.sum_noop),
                          ("kernel_v1_only", dll.sum_v1),
                          ("kernel_v2_only", dll.sum_v2),
                          ("kernel_v3_only", dll.sum_v3)):
            fn(ptr, v.size, ctypes.byref(out))
            tts = []
            for _ in range(41):  # batched: single-call medians
                t0 = time.process_time()  # are timer-noise bound
                for _ in range(100):
                    fn(ptr, v.size, ctypes.byref(out))
                tts.append((time.process_time() - t0) / 100)
            floor[label] = {"us_median": statistics.median(tts) * 1e6,
                            "us_min": min(tts) * 1e6}
        rng = np.random.default_rng(1337)
        cases = []
        for scale in (1e-8, 1.0, 1e8, 1e16):
            for _ in range(200):
                cases.append(rng.standard_normal(2000) * scale)
        for _ in range(200):
            cases.append(rng.standard_normal(2000)
                         * 10.0 ** rng.integers(-12, 13, 2000))
        adv = np.ones(100000)
        adv[0] = 1e16
        adv[-1] = -1e16
        cases.append(adv)
        # extra adversarial: cancellation pairs, sorted magnitudes
        pairs = np.empty(4000)
        pairs[0::2] = 1e15 + np.arange(2000)
        pairs[1::2] = -1e15
        cases.append(pairs)
        cases.append(np.sort(np.abs(rng.standard_normal(5000))
                             * 10.0 ** rng.integers(-10, 11, 5000)))
        cases.append(np.sort(np.abs(rng.standard_normal(5000))
                             * 10.0 ** rng.integers(-10, 11, 5000))[::-1])
        diff = {}
        for label, fn in (("rust_v1", dll.sum_v1),
                          ("rust_v2", dll.sum_v2),
                          ("rust_v3", dll.sum_v3)):
            exact = 0
            max_ulp = 0
            worst = None
            for v in cases:
                ref = float(np.sum(v, dtype=np.longdouble))
                got, bad = _call(fn, v)
                assert bad == 0, label
                if got == ref:
                    exact += 1
                else:
                    ulp = abs(int(np.float64(got).view(np.int64))
                              - int(np.float64(ref).view(np.int64)))
                    if ulp > max_ulp:
                        max_ulp, worst = ulp, (ref, got)
            # non-finite must flag for fallback
            nf = [ _call(fn, np.array([1.0, x]))[1]
                   for x in (np.inf, -np.inf, np.nan)]
            diff[label] = {"cases": len(cases),
                           "bit_exact_vs_longdouble": exact,
                           "max_ulp_diff": int(max_ulp),
                           "worst": worst,
                           "nonfinite_flags": nf,
                           "step27_witness_got": float(
                               _call(fn, adv)[0]),
                           "step27_exact": 99998.0}
    return {"scaling": scaling, "floor_n2000": floor,
            "differential": diff}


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
    res["rust"] = info
    it.run(mr.parse_source(SETUP))
    res["prototype_sum_vec"] = prototype(it, dll)
    res["loadavg_end"] = loadavg()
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
        os.path.abspath(__file__)), "speed1343-results.json")
    json.dump(res, open(out_path, "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
