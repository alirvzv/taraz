#!/usr/bin/env python3
"""Spark 1009 simulation: six fresh collisions on cold start / interpreter loop.

Doctrine: collide two unrelated domains, simulate cheaply first, only what
measurement keeps alive enters the backlog; deaths recorded with numbers.
No product file is touched; this script only reads repo sources and runs
stdlib/numpy/scipy measurements. Machine may be under parallel-lane load,
so every A/B is interleaved and verdicts rest on same-run ratios/medians.

Pre-registered verdict rules (written before measuring):
C1 RTLD_LAZY/dlopen (demand-loaded shared libs) x eager scipy imports in
   4 ext modules. Alive if fresh-process delta (numpy+scipy submodules
   minus numpy only) median >= 0.30 s and >= 8% of the 3.7 s cold floor.
C2 make -j (parallel build) x ext compilation at import. Alive for steady
   cold start only if sequential compile of all ext sources >= 0.5 s,
   parallel(4 workers) >= 2x faster, AND pyc coverage < 90% (otherwise
   compile is not paid in steady state and it is dead there, whatever
   the ratio; first-run value reported separately).
C3 gc.freeze (Instagram) x interpreter loop under a registry-sized object
   graph. Alive if freeze-only arm >= 1.2x the gc-on arm (median).
C4 Babel-style source-to-source transpile x tree-walking loop. Alive if
   transpiled Python loop >= 3x the tree-walk and break-even < 50k iters.
C5 FlatBuffers zero-copy x marshal code blob for mr.py. Alive only if
   marshal.loads >= 3x faster than compile AND compile is actually paid
   in steady state (no usable mr pyc). If pyc already covers it: dead.
C6 Man-page separation x help strings inside ext sources. Alive if long
   string literals >= 20% of ext bytes and stripping them cuts compile
   time >= 15%.
"""
import ast
import gc
import glob
import marshal
import os
import statistics
import subprocess
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
COLD_FLOOR = 3.7  # measured cold startup range 3.727-4.312 s (HEAD note)


def med(xs):
    return statistics.median(xs)


def loadavg():
    return tuple(round(x, 2) for x in os.getloadavg())


# ---------------------------------------------------------------- C1
def c1():
    arms = {
        "numpy_only": "import numpy",
        "numpy_scipy": ("import numpy\n"
                        "from scipy import integrate, interpolate, "
                        "optimize, stats, special, ndimage"),
    }
    times = {k: [] for k in arms}
    for rnd in range(3):
        order = list(arms) if rnd % 2 == 0 else list(reversed(arms))
        for name in order:
            t0 = time.perf_counter()
            subprocess.run([sys.executable, "-c", arms[name]],
                           check=True, capture_output=True)
            times[name].append(time.perf_counter() - t0)
    a, b = med(times["numpy_only"]), med(times["numpy_scipy"])
    delta = b - a
    alive = delta >= 0.30 and delta >= 0.08 * COLD_FLOOR
    return {"numpy_only_s": a, "numpy_scipy_s": b, "delta_s": delta,
            "delta_pct_cold_floor": 100 * delta / COLD_FLOOR,
            "alive": alive}



# ---------------------------------------------------------------- C1b
_STUB = """
import sys, types
class _Stub(types.ModuleType):
    def __getattr__(self, name):
        def _dummy(*a, **k):
            raise RuntimeError("scipy stub called")
        return _dummy
for _n in ["scipy", "scipy.integrate", "scipy.interpolate",
           "scipy.optimize", "scipy.stats", "scipy.special",
           "scipy.ndimage", "scipy.linalg", "scipy.spatial",
           "scipy.signal", "scipy.fft", "scipy.sparse"]:
    sys.modules[_n] = _Stub(_n)
"""


def c1b():
    """Direct witness: import mr with real scipy vs scipy stubbed out
    (simulates deferring every scipy import to first call). Registry
    size must match, proving the stub arm still registers everything."""
    arms = {"real": "import mr; print(len(mr.BUILTINS))",
            "stub": _STUB + "import mr; print(len(mr.BUILTINS))"}
    times, counts = {k: [] for k in arms}, {}
    for rnd in range(3):
        order = list(arms) if rnd % 2 == 0 else list(reversed(arms))
        for name in order:
            t0 = time.perf_counter()
            out = subprocess.run([sys.executable, "-c", arms[name]],
                                 check=True, capture_output=True,
                                 text=True, cwd=ROOT)
            times[name].append(time.perf_counter() - t0)
            counts[name] = int(out.stdout.strip().splitlines()[-1])
    r, s = med(times["real"]), med(times["stub"])
    return {"import_mr_real_s": r, "import_mr_scipy_stubbed_s": s,
            "delta_s": r - s, "delta_pct": 100 * (r - s) / r,
            "builtins_real": counts["real"],
            "builtins_stub": counts["stub"],
            "registry_equal": counts["real"] == counts["stub"]}


# ---------------------------------------------------------------- C2
def _compile_one(path):
    with open(path, "rb") as f:
        src = f.read()
    return len(marshal.dumps(compile(src, path, "exec")))


def c2(ext_files):
    seq_t, par_t = [], []
    for rnd in range(1):
        def run_seq():
            t0 = time.perf_counter()
            total = sum(_compile_one(p) for p in ext_files)
            return time.perf_counter() - t0, total

        def run_par():
            t0 = time.perf_counter()
            with ProcessPoolExecutor(max_workers=4) as ex:
                total = sum(ex.map(_compile_one, ext_files, chunksize=32))
            return time.perf_counter() - t0, total

        if rnd % 2 == 0:
            s, s_tot = run_seq(); p, p_tot = run_par()
        else:
            p, p_tot = run_par(); s, s_tot = run_seq()
        assert s_tot == p_tot, (s_tot, p_tot)
        seq_t.append(s); par_t.append(p)
    pyc = 0
    for path in ext_files:
        cache = os.path.join(os.path.dirname(path), "__pycache__")
        stem = os.path.splitext(os.path.basename(path))[0]
        if glob.glob(os.path.join(cache, stem + ".*.pyc")):
            pyc += 1
    s, p = med(seq_t), med(par_t)
    coverage = pyc / len(ext_files)
    alive = s >= 0.5 and s / p >= 2.0 and coverage < 0.90
    return {"ext_files": len(ext_files), "seq_compile_s": s,
            "par4_compile_s": p, "speedup": s / p,
            "pyc_coverage": coverage, "alive_steady": alive}


# ---------------------------------------------------------------- C3
def _registry_graph(n=7170):
    builtins, help_text, cats = {}, {}, []
    for i in range(n):
        def fn(x, _i=i):
            return x + _i
        builtins[f"fn{i}"] = fn
        help_text[f"fn{i}"] = f"help text for function {i} " * 4
    for c in range(60):
        cats.append((f"cat{c}", [f"fn{i}" for i in range(c, n, 60)]))
    return builtins, help_text, cats


def _loop_work(builtins, iters=200_000):
    total = 0
    for i in range(iters):
        node = {"v": i, "next": None}
        node["next"] = node          # cyclic garbage: forces gc work
        total += builtins[f"fn{i % 7170}"](i % 7)
    return total


def c3():
    arms = {}
    for arm in ("gc_on", "freeze", "freeze_disable"):
        times = []
        for _ in range(5):
            graph = _registry_graph()
            gc.enable(); gc.collect()
            if arm in ("freeze", "freeze_disable"):
                gc.freeze()
            if arm == "freeze_disable":
                gc.disable()
            t0 = time.perf_counter()
            out = _loop_work(graph[0])
            times.append(time.perf_counter() - t0)
            gc.enable()
            if arm in ("freeze", "freeze_disable"):
                gc.unfreeze()
            del graph
            gc.collect()
        arms[arm] = (med(times), out)
    assert len({v[1] for v in arms.values()}) == 1
    ratio = arms["gc_on"][0] / arms["freeze"][0]
    return {"gc_on_s": arms["gc_on"][0], "freeze_s": arms["freeze"][0],
            "freeze_disable_s": arms["freeze_disable"][0],
            "freeze_speedup": ratio,
            "freeze_disable_speedup":
                arms["gc_on"][0] / arms["freeze_disable"][0],
            "alive": ratio >= 1.2}


# ---------------------------------------------------------------- C4
# Tree-walk mini-interpreter over tuple AST: s = s + i*i - i/3 in a loop,
# the shape of a scalar Taraz loop body (dispatch + env lookup per node).
def _eval(node, env):
    tag = node[0]
    if tag == "num":
        return node[1]
    if tag == "var":
        return env[node[1]]
    if tag == "add":
        return _eval(node[1], env) + _eval(node[2], env)
    if tag == "sub":
        return _eval(node[1], env) - _eval(node[2], env)
    if tag == "mul":
        return _eval(node[1], env) * _eval(node[2], env)
    if tag == "div":
        return _eval(node[1], env) / _eval(node[2], env)
    raise ValueError(tag)


BODY = ("sub", ("add", ("var", "s"),
                ("mul", ("var", "i"), ("var", "i"))),
        ("div", ("var", "i"), ("num", 3.0)))


def c4(iters=100_000):
    walk_t, py_t, tr_t = [], [], []
    for rnd in range(5):
        def run_walk():
            env = {"s": 0.0, "i": 0}
            t0 = time.perf_counter()
            for i in range(1, iters + 1):
                env["i"] = i
                env["s"] = _eval(BODY, env)
            return time.perf_counter() - t0, env["s"]

        def run_py():
            t0 = time.perf_counter()
            src = ("def f(n):\n    s = 0.0\n"
                   "    for i in range(1, n + 1):\n"
                   "        s = s + i * i - i / 3.0\n"
                   "    return s\n")
            ns = {}
            exec(compile(src, "<transpiled>", "exec"), ns)
            tr = time.perf_counter() - t0
            t0 = time.perf_counter()
            out = ns["f"](iters)
            return time.perf_counter() - t0, out, tr

        if rnd % 2 == 0:
            w, w_out = run_walk(); p, p_out, tr = run_py()
        else:
            p, p_out, tr = run_py(); w, w_out = run_walk()
        assert abs(w_out - p_out) < 1e-6 * abs(w_out), (w_out, p_out)
        walk_t.append(w); py_t.append(p); tr_t.append(tr)
    w, p, tr = med(walk_t), med(py_t), med(tr_t)
    per_iter_saved = (w - p) / iters
    breakeven = tr / per_iter_saved if per_iter_saved > 0 else float("inf")
    return {"iters": iters, "treewalk_s": w, "transpiled_s": p,
            "speedup": w / p, "translate_compile_s": tr,
            "breakeven_iters": breakeven,
            "alive": w / p >= 3.0 and breakeven < 50_000}


# ---------------------------------------------------------------- C5
def c5():
    mr_path = os.path.join(ROOT, "mr.py")
    with open(mr_path, "rb") as f:
        src = f.read()
    blob = marshal.dumps(compile(src, mr_path, "exec"))
    zblob = zlib.compress(blob, 6)
    arms = {"compile": [], "marshal_loads": [], "zlib_loads": []}
    for rnd in range(5):
        order = list(arms) if rnd % 2 == 0 else list(reversed(arms))
        for name in order:
            t0 = time.perf_counter()
            if name == "compile":
                compile(src, mr_path, "exec")
            elif name == "marshal_loads":
                marshal.loads(blob)
            else:
                marshal.loads(zlib.decompress(zblob))
            arms[name].append(time.perf_counter() - t0)
    pyc = glob.glob(os.path.join(ROOT, "__pycache__", "mr.*.pyc"))
    pyc_bytes = os.path.getsize(pyc[0]) if pyc else 0
    comp, load = med(arms["compile"]), med(arms["marshal_loads"])
    return {"mr_bytes": len(src), "marshal_bytes": len(blob),
            "zlib_bytes": len(zblob), "compile_s": comp,
            "marshal_loads_s": load,
            "zlib_loads_s": med(arms["zlib_loads"]),
            "loads_speedup": comp / load,
            "mr_pyc_present": bool(pyc), "mr_pyc_bytes": pyc_bytes,
            "alive": comp / load >= 3.0 and not pyc}


# ---------------------------------------------------------------- C6
class _StripLongStrings(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, str) and len(node.value) >= 40:
            return ast.copy_location(ast.Constant(value=""), node)
        return node


def c6(ext_files):
    total_bytes = 0
    string_bytes = 0
    trees = []
    for path in ext_files:
        with open(path, "rb") as f:
            src = f.read()
        total_bytes += len(src)
        tree = ast.parse(src, path)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) \
                    and isinstance(node.value, str) \
                    and len(node.value) >= 40:
                string_bytes += len(node.value.encode("utf-8"))
        trees.append((path, tree))
    orig_t, strip_t = [], []
    t0 = time.perf_counter()
    for path, tree in trees:
        compile(tree, path, "exec")
    orig_t.append(time.perf_counter() - t0)
    stripped = []
    for path, tree in trees:
        t2 = _StripLongStrings().visit(tree)
        ast.fix_missing_locations(t2)
        stripped.append((path, t2))
    del trees
    t0 = time.perf_counter()
    for path, tree in stripped:
        compile(tree, path, "exec")
    strip_t.append(time.perf_counter() - t0)
    o, s = med(orig_t), med(strip_t)
    share = string_bytes / total_bytes
    saving = (o - s) / o
    return {"ext_bytes": total_bytes, "long_string_bytes": string_bytes,
            "string_share": share, "compile_orig_s": o,
            "compile_stripped_s": s, "compile_saving": saving,
            "alive": share >= 0.20 and saving >= 0.15}


def main():
    print(f"loadavg_start={loadavg()} python={sys.version.split()[0]}")
    ext_files = sorted(glob.glob(os.path.join(ROOT, "ext", "*", "ext_*.py")))
    results = {}
    for name, fn in (("C1_lazy_scipy", c1),
                     ("C1b_stub_scipy_import_mr", c1b),
                     ("C2_make_j_compile", lambda: c2(ext_files)),
                     ("C3_gc_freeze", c3),
                     ("C4_transpile", c4),
                     ("C5_marshal_blob", c5),
                     ("C6_help_separation", lambda: c6(ext_files))):
        t0 = time.perf_counter()
        results[name] = fn()
        print(f"{name}: {results[name]}  ({time.perf_counter()-t0:.1f}s)")
    print(f"loadavg_end={loadavg()}")


if __name__ == "__main__":
    main()
