#!/usr/bin/env python3
"""Daily speed benchmark 2026-12-30 (Taraz local tree vs raw NumPy).

Method matches 2026-12-29 (results-2026-12-29.json): identical
workloads/sizes, setup outside timing, 1 warmup + 5 timed reps,
median reported, seconds. Taraz side runs the local engine
in-process (mr.Interpreter, fresh interpreter per rep, statements
parsed once) with the exact same NumPy arrays injected, so both
sides see identical data (seed 42). Taraz/NumPy reps interleave so
load drift hits both. Loop measured with the hot-loop JIT tier on
(default user path) and off (TARAZ_NO_JIT equivalent, comparable
to the README table / 2026-12-29). Octave is not installed on this
machine and was not installed for this run.
"""
import json
import os
import resource
import statistics
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402
from scipy import fft as spfft  # noqa: E402
import mr  # noqa: E402

rng = np.random.default_rng(42)
DATA = {}
DATA["fft_v"] = rng.random(1048576)
DATA["fft2_M"] = rng.random((1024, 1024))
DATA["mm500_A"] = rng.random((500, 500)); DATA["mm500_B"] = rng.random((500, 500))
DATA["mm1000_A"] = rng.random((1000, 1000)); DATA["mm1000_B"] = rng.random((1000, 1000))
DATA["solve_A"] = rng.random((1000, 1000)); DATA["solve_b"] = rng.random(1000)
DATA["sort_v"] = rng.random(1000000)
DATA["loop_a"] = np.arange(1, 1000001, dtype=float)
DATA["loop_r"] = rng.random(1000000)


def taraz_run(src, env):
    interp = mr.Interpreter()
    interp.env.update(env)
    stmts = mr.parse_source(src)
    t0 = time.perf_counter(); c0 = time.process_time()
    interp.run(stmts)
    return (time.perf_counter() - t0, time.process_time() - c0), interp.env


def bench_pair(name, taraz_src, taraz_env_fn, numpy_fn, chk_taraz, chk_numpy):
    load0 = os.getloadavg()
    # warmups (setup + first run outside timing)
    _, env = taraz_run(taraz_src, taraz_env_fn())
    ct = chk_taraz(env)
    cn = chk_numpy(numpy_fn())
    tt, tn, tc, nc = [], [], [], []
    for rep in range(5):
        order = ["taraz", "numpy"] if rep % 2 == 0 else ["numpy", "taraz"]
        for side in order:
            if side == "taraz":
                (dt, dc), _ = taraz_run(taraz_src, taraz_env_fn())
                tt.append(dt); tc.append(dc)
            else:
                t0 = time.perf_counter(); c0 = time.process_time()
                numpy_fn()
                tn.append(time.perf_counter() - t0)
                nc.append(time.process_time() - c0)
    out = {"taraz_median_s": statistics.median(tt),
           "numpy_median_s": statistics.median(tn),
           "taraz_reps_s": tt, "numpy_reps_s": tn,
           "taraz_cpu_median_s": statistics.median(tc),
           "numpy_cpu_median_s": statistics.median(nc),
           "checksum_taraz": ct, "checksum_numpy": cn,
           "loadavg_before": load0, "loadavg_after": os.getloadavg()}
    print(f"{name}: taraz {out['taraz_median_s']:.6f}s "
          f"numpy {out['numpy_median_s']:.6f}s chk {ct:.6g}/{cn:.6g} "
          f"load {load0[0]:.2f}->{out['loadavg_after'][0]:.2f}", flush=True)
    return out


def main():
    res = {"loadavg_start": os.getloadavg(), "jit_default": mr._JIT_ENABLED,
           "workloads": {}}
    W = res["workloads"]

    v = DATA["fft_v"]
    W["fft1048576"] = bench_pair(
        "fft1048576", "y = fft(v);", lambda: {"v": v.reshape(1, -1).copy()},
        lambda: spfft.fft(v),
        lambda e: float(abs(np.asarray(e["y"]).sum())),
        lambda y: float(abs(y.sum())))

    M = DATA["fft2_M"]
    W["fft2_1024x1024"] = bench_pair(
        "fft2_1024x1024", "y = fft2(M);", lambda: {"M": M.copy()},
        lambda: spfft.fft2(M),
        lambda e: float(abs(np.asarray(e["y"]).sum())),
        lambda y: float(abs(y.sum())))

    for n in (500, 1000):
        A, B = DATA[f"mm{n}_A"], DATA[f"mm{n}_B"]
        W[f"matmul{n}"] = bench_pair(
            f"matmul{n}", "C = A * B;",
            lambda A=A, B=B: {"A": A.copy(), "B": B.copy()},
            lambda A=A, B=B: A @ B,
            lambda e: float(np.asarray(e["C"]).sum()),
            lambda C: float(C.sum()))

    A, b = DATA["solve_A"], DATA["solve_b"]
    W["solve1000"] = bench_pair(
        "solve1000", "x = A \\ b;",
        lambda: {"A": A.copy(), "b": b.reshape(-1, 1).copy()},
        lambda: np.linalg.solve(A, b),
        lambda e: float(np.linalg.norm(A @ np.asarray(e["x"]).ravel() - b)),
        lambda x: float(np.linalg.norm(A @ x - b)))

    v = DATA["sort_v"]
    W["sort1e6"] = bench_pair(
        "sort1e6", "w = sort(v);", lambda: {"v": v.reshape(1, -1).copy()},
        lambda: np.sort(v),
        lambda e: float(np.asarray(e["w"]).ravel()[0]
                        + np.asarray(e["w"]).ravel()[-1]),
        lambda w: float(w[0] + w[-1]))

    a = DATA["loop_a"]
    alist = a.tolist()

    def py_indexed():
        s = 0.0
        for i in range(1000000):
            s += alist[i]
        return s

    def py_scalar():
        s = 0.0
        for i in range(1, 1000001):
            s += i
        return s

    for jit in (True, False):
        mr._JIT_ENABLED = jit
        tag = "jit_on" if jit else "jit_off"
        W[f"loop1e6_scalar_{tag}"] = bench_pair(
            f"loop1e6_scalar_{tag}",
            "s = 0; for i = 1:1000000; s = s + i; end", dict,
            py_scalar,
            lambda e: float(np.asarray(e["s"]).item()),
            lambda s: float(s))
        W[f"loop1e6_indexed_{tag}"] = bench_pair(
            f"loop1e6_indexed_{tag}",
            "s = 0; for i = 1:1000000; s = s + a(i); end",
            lambda: {"a": a.reshape(1, -1).copy()},
            py_indexed,
            lambda e: float(np.asarray(e["s"]).item()),
            lambda s: float(s))
    mr._JIT_ENABLED = True
    r = DATA["loop_r"]; rlist = r.tolist()
    def py_indexed_r():
        s = 0.0
        for i in range(1000000):
            s += rlist[i]
        return s
    W["loop1e6_indexed_random_jit_on"] = bench_pair(
        "loop1e6_indexed_random_jit_on",
        "s = 0; for i = 1:1000000; s = s + a(i); end",
        lambda: {"a": r.reshape(1, -1).copy()}, py_indexed_r,
        lambda e: float(np.asarray(e["s"]).item()), lambda s: float(s))
    def py_squares():
        s = 0.0
        for i in range(1, 1000001):
            s += i * i
        return s
    W["loop1e6_squares_jit_on"] = bench_pair(
        "loop1e6_squares_jit_on",
        "s = 0; for i = 1:1000000; s = s + i * i; end", dict, py_squares,
        lambda e: float(np.asarray(e["s"]).item()), lambda s: float(s))

    # Cold start, real script, local tree CLI: wall + child CPU, 9 runs.
    walls, cpus = [], []
    for _ in range(9):
        r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        t0 = time.perf_counter()
        p = subprocess.run([os.path.join(ROOT, "taraz"), "-e", "disp(1+1)"],
                           capture_output=True, text=True, cwd=ROOT)
        walls.append(time.perf_counter() - t0)
        r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpus.append((r1.ru_utime + r1.ru_stime)
                    - (r0.ru_utime + r0.ru_stime))
        assert p.returncode == 0 and p.stdout.strip() == "2", p
    res["coldstart_disp_1plus1"] = {
        "wall_median_s": statistics.median(walls), "wall_reps_s": walls,
        "cpu_median_s": statistics.median(cpus), "cpu_reps_s": cpus}
    print(f"coldstart: wall {statistics.median(walls):.4f}s "
          f"cpu {statistics.median(cpus):.4f}s", flush=True)

    # AOT compiled scalar loop, whole process.
    hot_m = "/tmp/taraz_bench_hot_20261230.m"
    hot_bin = "/tmp/taraz_bench_hot_20261230"
    with open(hot_m, "w") as f:
        f.write("s = 0;\nfor i = 1:1000000\n  s = s + i;\nend\ndisp(s)\n")
    p = subprocess.run([os.path.join(ROOT, "taraz"), "build", hot_m,
                        "-o", hot_bin], capture_output=True, text=True,
                       cwd=ROOT)
    res["aot_build"] = {"returncode": p.returncode,
                        "stdout": p.stdout[-500:], "stderr": p.stderr[-500:]}
    if p.returncode == 0:
        subprocess.run([hot_bin], capture_output=True, text=True)  # warmup
        ts, outs = [], []
        for _ in range(5):
            t0 = time.perf_counter()
            q = subprocess.run([hot_bin], capture_output=True, text=True)
            ts.append(time.perf_counter() - t0)
            outs.append(q.stdout.strip())
        res["aot_loop1e6_scalar_whole_process"] = {
            "median_s": statistics.median(ts), "reps_s": ts, "outputs": outs}
        print(f"aot loop: {statistics.median(ts):.6f}s out={outs[0]}",
              flush=True)
    else:
        print(f"AOT build failed rc={p.returncode}: {p.stderr[-300:]}",
              flush=True)

    res["loadavg_end"] = os.getloadavg()
    with open("/tmp/bench_2026-12-30_raw.json", "w") as f:
        json.dump(res, f, indent=1)
    print("raw written /tmp/bench_2026-12-30_raw.json")


if __name__ == "__main__":
    main()
