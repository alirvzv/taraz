#!/usr/bin/env python3
"""Step 1034 lane-5 competitor gap re-measure. No product code touched.

Axes (parent brief):
1. Logical-mask indexing vs NumPy, same input, interleaved rounds:
   y=x(x>0), s=sum(x(x>0)), x(x>0)=0 on a 100k vector (rng(1), as in
   spark 1029), and y=A(A>0) on a 400x250 matrix (100k elements).
   Taraz side: pre-parsed AST, one reused Interpreter, env reset
   outside the timed region (copies for the assignment arm are made
   outside timing on both sides). NumPy side: identical arrays.
   Primary clock process_time (CPU), wall recorded too; median of
   9 interleaved rounds, arm order alternates each round.
2. Cold startup: fresh ./taraz -e "disp(1+1)" x7, wall + child CPU
   (RUSAGE_CHILDREN delta), stdout verified == "2".
3. Indexed interpreter loop 1M (s=s+a(i), a=1:1e6 as in the
   2026-12-29 head-to-head bench), Taraz side only, median of 3,
   checksum verified. Octave is absent on this machine (checked by
   the caller with `which octave`); no competitor number is made up.
"""
import json
import os
import resource
import statistics
import subprocess
import sys
import time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402
import mr  # noqa: E402

out = {"loadavg_start": [round(v, 2) for v in os.getloadavg()],
       "numpy": np.__version__, "python": sys.version.split()[0]}

# --- 1. mask indexing -------------------------------------------------
rng = np.random.default_rng(1)
x = rng.standard_normal(100_000)
A = rng.standard_normal((400, 250))
it = mr.Interpreter()
ROUNDS = 9

OPS = [
    # name, taraz code, env setup, numpy fn, checksum extractors
    ("vec_index", "y = x(x > 0);",
     lambda: it.env.update(x=x.reshape(1, -1).copy()),
     lambda: x[x > 0]),
    ("vec_sum_mask", "s = sum(x(x > 0));",
     lambda: it.env.update(x=x.reshape(1, -1).copy()),
     lambda: np.sum(x[x > 0])),
    ("vec_assign", "x(x > 0) = 0;",
     lambda: it.env.update(x=x.reshape(1, -1).copy()),
     None),  # special-cased: needs a fresh copy per round
    ("mat_index", "y = A(A > 0);",
     lambda: it.env.update(A=A.copy()),
     lambda: A[A > 0]),
]

mask = {}
for name, code, setup, np_fn in OPS:
    ast = mr.parse_source(code)
    t_cpu, t_wall, n_cpu, n_wall = [], [], [], []
    t_chk = n_chk = None
    for r in range(ROUNDS):
        arms = ("taraz", "numpy") if r % 2 == 0 else ("numpy", "taraz")
        for arm in arms:
            if arm == "taraz":
                setup()
                c0, w0 = time.process_time(), time.perf_counter()
                it.run(ast)
                t_cpu.append(time.process_time() - c0)
                t_wall.append(time.perf_counter() - w0)
                if name == "vec_assign":
                    t_chk = (int(np.count_nonzero(it.env["x"])),
                             float(np.sum(it.env["x"])))
                elif name == "vec_sum_mask":
                    t_chk = float(np.asarray(it.env["s"]).ravel()[0])
                else:
                    y = np.asarray(it.env["y"])
                    t_chk = (int(y.size), float(np.sum(y)))
            else:
                if name == "vec_assign":
                    xc = x.copy()
                    c0, w0 = time.process_time(), time.perf_counter()
                    xc[xc > 0] = 0
                    n_cpu.append(time.process_time() - c0)
                    n_wall.append(time.perf_counter() - w0)
                    n_chk = (int(np.count_nonzero(xc)), float(np.sum(xc)))
                else:
                    c0, w0 = time.process_time(), time.perf_counter()
                    res = np_fn()
                    n_cpu.append(time.process_time() - c0)
                    n_wall.append(time.perf_counter() - w0)
                    if name == "vec_sum_mask":
                        n_chk = float(res)
                    else:
                        n_chk = (int(res.size), float(np.sum(res)))
    med = statistics.median
    mask[name] = {
        "taraz_cpu_ms": med(t_cpu) * 1e3, "numpy_cpu_ms": med(n_cpu) * 1e3,
        "taraz_wall_ms": med(t_wall) * 1e3, "numpy_wall_ms": med(n_wall) * 1e3,
        "ratio_cpu": med(t_cpu) / med(n_cpu),
        "taraz_raw_cpu_ms": [round(v * 1e3, 3) for v in t_cpu],
        "numpy_raw_cpu_ms": [round(v * 1e3, 3) for v in n_cpu],
        "checksum_taraz": t_chk, "checksum_numpy": n_chk,
    }
    m = mask[name]
    print(f"mask {name}: taraz {m['taraz_cpu_ms']:.2f} ms cpu "
          f"({m['taraz_wall_ms']:.2f} wall) vs numpy "
          f"{m['numpy_cpu_ms']:.3f} ms cpu ({m['numpy_wall_ms']:.3f} wall) "
          f"ratio {m['ratio_cpu']:.1f}x chk {t_chk} vs {n_chk}")
out["mask"] = mask
out["loadavg_after_mask"] = [round(v, 2) for v in os.getloadavg()]

# --- 3. indexed interpreter loop 1M (Taraz side only) -----------------
it.env.update(a=np.arange(1, 1_000_001, dtype=float).reshape(1, -1))
ast = mr.parse_source("s = 0; for i = 1:1000000; s = s + a(i); end")
loop_cpu, loop_wall = [], []
for _ in range(3):
    c0, w0 = time.process_time(), time.perf_counter()
    it.run(ast)
    loop_cpu.append(time.process_time() - c0)
    loop_wall.append(time.perf_counter() - w0)
s_val = float(np.asarray(it.env["s"]).ravel()[0])
out["loop1m"] = {"cpu_s": loop_cpu, "wall_s": loop_wall,
                 "cpu_median_s": statistics.median(loop_cpu),
                 "wall_median_s": statistics.median(loop_wall),
                 "checksum": s_val,
                 "checksum_ok": s_val == 500000500000.0}
print(f"loop1m: cpu {loop_cpu} median {statistics.median(loop_cpu):.3f} s "
      f"wall median {statistics.median(loop_wall):.3f} s s={s_val:.0f}")
out["loadavg_after_loop"] = [round(v, 2) for v in os.getloadavg()]

# --- 2. cold startup, fresh process x7 --------------------------------
walls, cpus, stdouts = [], [], []
for _ in range(7):
    ru0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    w0 = time.perf_counter()
    r = subprocess.run(["./taraz", "-e", "disp(1+1)"], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    walls.append(time.perf_counter() - w0)
    ru1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpus.append((ru1.ru_utime + ru1.ru_stime)
                - (ru0.ru_utime + ru0.ru_stime))
    stdouts.append((r.returncode, r.stdout.strip()))
out["startup"] = {"wall_s": walls, "cpu_s": cpus,
                  "wall_median_s": statistics.median(walls),
                  "cpu_median_s": statistics.median(cpus),
                  "outputs": stdouts}
print(f"startup: wall {[round(v, 3) for v in walls]} "
      f"median {statistics.median(walls):.3f} s; "
      f"cpu median {statistics.median(cpus):.3f} s; outputs {stdouts}")
out["loadavg_end"] = [round(v, 2) for v in os.getloadavg()]
print("loadavg end", out["loadavg_end"])

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "competitor1034-results.json"), "w") as f:
    json.dump(out, f, indent=1, default=str)
print("wrote competitor1034-results.json")
