#!/usr/bin/env python3
"""Spark 1029 simulations (lane 6). No product code touched.

Pre-registered verdict rules (written before measuring):
1. Predicate pushdown (query optimizer) x interpreter loop:
   alive iff mask-vectorized conditional sum >=10x the for-loop
   form in Taraz itself, results equal.
2. Copy-on-write fork (OS) x agent REPL snapshot/rollback:
   alive iff deepcopy of a realistic env >=50 ms and >=20x the
   shallow COW snapshot cost.
3. Autotuning (ATLAS) x BLAS thread count by problem size:
   alive iff best/worst thread count >=1.5x at some size and the
   optimum differs by size (else one fixed setting suffices).
4. Inverted index (search engine) x builtin help search:
   alive iff linear scan >=3 ms/query, index query <= scan/10,
   and index build <=500 ms.
5. Delta debugging (ddmin) x corpus failure minimization:
   alive iff a 64-line failing script reduces to <=3 lines with
   <=300 oracle calls and <=5 s total.
6. Rsync-style delta x workspace save:
   alive iff delta bytes <=10% of full save AND delta total time
   (hash all + serialize changed) <=50% of full save time.
All timings: interleaved medians where arms compete in-process.
"""
import copy
import hashlib
import os
import pickle
import statistics
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import numpy as np  # noqa: E402
import mr  # noqa: E402

print("loadavg start", [round(x, 2) for x in os.getloadavg()])


def med(fn, reps=5):
    ts = []
    for _ in range(reps):
        t = time.perf_counter()
        r = fn()
        ts.append(time.perf_counter() - t)
    return statistics.median(ts), r


def run_taraz(code, env=None):
    it = mr.Interpreter()
    if env:
        it.env.update(env)
    it.run(mr.parse_source(code))
    return it


# --- 1. predicate pushdown -------------------------------------------
rng = np.random.default_rng(1)
x = rng.standard_normal(100_000)
loop_code = ("s = 0; for i = 1:numel(x), if x(i) > 0, "
             "s = s + x(i); end, end")
vec_code = "s = sum(x(x > 0));"
arms = {"loop": [], "vec": []}
res = {}
for _ in range(5):
    for name, code in (("loop", loop_code), ("vec", vec_code)):
        t = time.perf_counter()
        it = run_taraz(code, {"x": x.reshape(1, -1)})
        arms[name].append(time.perf_counter() - t)
        res[name] = float(np.asarray(it.env["s"]).ravel()[0])
loop_t, vec_t = statistics.median(arms["loop"]), statistics.median(arms["vec"])
print(f"1 pushdown: loop {loop_t*1e3:.1f} ms vec {vec_t*1e3:.2f} ms "
      f"ratio {loop_t/vec_t:.1f}x equal={abs(res['loop']-res['vec'])<1e-6} "
      f"s={res['vec']:.4f}")

# --- 2. COW snapshot ---------------------------------------------------
env = {f"A{k}": rng.standard_normal((1500, 1500)) for k in range(5)}
env.update({f"v{k}": float(k) for k in range(100)})
deep_t, _ = med(lambda: copy.deepcopy(env))
cow_t, snap = med(lambda: dict(env), reps=50)
write_t, _ = med(lambda: env["A0"].copy())  # first write after COW
mb = sum(v.nbytes for v in env.values() if isinstance(v, np.ndarray)) / 1e6
print(f"2 cow: env {mb:.0f} MB deepcopy {deep_t*1e3:.1f} ms "
      f"shallow {cow_t*1e6:.1f} us ratio {deep_t/cow_t:.0f}x "
      f"first-write copy {write_t*1e3:.2f} ms")

# --- 3. BLAS thread autotune -------------------------------------------
snippet = """
import numpy as np, time, statistics, sys
n = int(sys.argv[1]); reps = int(sys.argv[2])
a = np.random.default_rng(0).standard_normal((n, n))
b = a @ a
ts = []
for _ in range(reps):
    t = time.perf_counter(); c = a @ a; ts.append(time.perf_counter()-t)
print(statistics.median(ts))
"""
results = {}
for size, reps in ((256, 30), (1200, 5)):
    for threads in (1, 2, 4):
        vals = []
        for _ in range(3):
            e = dict(os.environ, OMP_NUM_THREADS=str(threads),
                     OPENBLAS_NUM_THREADS=str(threads),
                     MKL_NUM_THREADS=str(threads))
            out = subprocess.run(
                [sys.executable, "-c", snippet, str(size), str(reps)],
                capture_output=True, text=True, env=e, timeout=120)
            vals.append(float(out.stdout.strip()))
        results[(size, threads)] = statistics.median(vals) * 1e3
        print(f"3 autotune: n={size} threads={threads} "
              f"{results[(size, threads)]:.2f} ms")

# --- 4. inverted index over help ---------------------------------------
help_map = mr.BUILTIN_HELP
print(f"4 help entries {len(help_map)}")


def scan(q):
    q = q.lower()
    return [k for k, v in help_map.items()
            if q in k.lower() or q in v.lower()]


scan_t, hits = med(lambda: scan("fft"), reps=20)
import re  # noqa: E402


def build_index():
    idx = {}
    for k, v in help_map.items():
        for tok in set(re.findall(r"[a-z][a-z0-9_]{2,}", (k + " " + v).lower())):
            idx.setdefault(tok, set()).add(k)
    return idx


build_t, index = med(build_index, reps=3)
query_t, ihits = med(lambda: index.get("fft", set()), reps=50)
print(f"4 index: scan {scan_t*1e3:.2f} ms ({len(hits)} hits) "
      f"build {build_t*1e3:.0f} ms tokens {len(index)} "
      f"query {query_t*1e6:.1f} us ({len(ihits)} hits)")

# --- 5. ddmin on a failing script --------------------------------------
lines = [f"a{k} = {k} + 1;" for k in range(63)]
lines.insert(40, "y = tureval(a1);")
script = lines[:]
calls = 0


def fails(candidate):
    global calls
    calls += 1
    try:
        run_taraz("\n".join(candidate))
        return False
    except Exception as e:  # noqa: BLE001 - oracle: same failure class
        return "tureval" in str(e)


assert fails(script)
t0 = time.perf_counter()
calls = 0
n = 2
while len(script) >= 2:
    chunk = max(1, len(script) // n)
    reduced = False
    i = 0
    while i < len(script):
        cand = script[:i] + script[i + chunk:]
        if cand and fails(cand):
            script, reduced = cand, True
            n = max(2, n - 1)
        else:
            i += chunk
    if not reduced:
        if chunk == 1:
            break
        n = min(len(script), n * 2)
dd_t = time.perf_counter() - t0
print(f"5 ddmin: 64 -> {len(script)} lines {script} "
      f"oracle calls {calls} time {dd_t:.2f} s")

# --- 6. delta workspace save -------------------------------------------
ws = {f"M{k}": rng.standard_normal((800, 800)) for k in range(20)}
full_t, blob = med(lambda: pickle.dumps(ws, protocol=4), reps=3)


def delta():
    hashes = {k: hashlib.sha256(v.tobytes()).digest()
              for k, v in ws.items()}
    changed = {"M7": ws["M7"] * 2}
    return pickle.dumps(changed, protocol=4), hashes


delta_t, (dblob, _) = med(delta, reps=3)
print(f"6 delta: full {len(blob)/1e6:.1f} MB {full_t*1e3:.0f} ms | "
      f"delta(1/20 changed) {len(dblob)/1e6:.2f} MB "
      f"{delta_t*1e3:.0f} ms bytes {100*len(dblob)/len(blob):.1f}% "
      f"time {100*delta_t/full_t:.0f}%")

print("loadavg end", [round(x, 2) for x in os.getloadavg()])
