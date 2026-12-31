#!/usr/bin/env python3
"""One-command proof for Taraz: core tests + NIST StRD + benchmark subset.

Usage:  python verify.py

Runs, in order:
  1. the core test suite (test_mr.py),
  2. external validation against NIST Statistical Reference Datasets
     (validation/nist_strd.py, certified values, LRE = correct digits),
  3. a small same-script benchmark subset (matrix multiply, sort, FFT)
     timed in Taraz and in NumPy at identical shapes.

Prints a results table and exits non-zero if any stage fails.
The benchmark is a labelled subset, not the full benchmark suite;
see BENCHMARK-fa.md and benchmarks.json for the dated full numbers.
"""
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
# Benchmark gate: the subset runs the same NumPy kernels on both
# sides, so Taraz may trail by interpreter dispatch, never by an
# order of magnitude.  5x is far above same-machine noise; past
# it, `verify.py` fails instead of blessing a slowdown.
BENCH_RATIO_LIMIT = 5.0


def run_stage(argv):
    """Run a stage, return (returncode, stdout, wall_seconds)."""
    t0 = time.perf_counter()
    proc = subprocess.run(
        argv, cwd=ROOT, capture_output=True, text=True)
    return proc.returncode, proc.stdout, time.perf_counter() - t0


def core_tests():
    rc, out, secs = run_stage([sys.executable, "test_mr.py"])
    m = re.search(r"(\d+) tests passed", out)
    passed = int(m.group(1)) if m else 0
    ok = rc == 0 and passed > 0
    return ok, f"{passed} passed", secs


def nist_validation():
    rc, out, secs = run_stage(
        [sys.executable, os.path.join("validation", "nist_strd.py")])
    rows = [ln for ln in out.splitlines() if " : " in ln]
    lres = [float(x) for x in re.findall(r"min ([\d.]+)", out)]
    ok = rc == 0 and len(rows) > 0 and bool(lres)
    detail = (f"{len(rows)} validation rows, worst min-LRE "
              f"{min(lres):.2f} digits") if lres else "no rows parsed"
    return ok, detail, secs


def benchmark_subset():
    """Taraz tic/toc vs NumPy perf_counter, same shapes, best of 5.

    Data are generated inside each system (same shape and
    distribution, not bit-identical arrays); generation is outside
    the timed region on both sides.
    """
    sys.path.insert(0, ROOT)
    import numpy as np
    import mr

    def bench_np(fn, reps=5):
        best = None
        for _ in range(reps):
            t0 = time.perf_counter()
            fn()
            dt = time.perf_counter() - t0
            best = dt if best is None else min(best, dt)
        return best * 1000.0

    def bench_taraz(setup, op, reps=5):
        src = setup + " tic; " + op + " t = toc;"
        best = None
        for _ in range(reps):
            interp = mr.run_source(src)
            ms = float(np.asarray(interp.env["t"]).ravel()[0]) * 1000.0
            best = ms if best is None else min(best, ms)
        return best

    rng = np.random.default_rng(42)
    a = rng.standard_normal((400, 400))
    x = rng.standard_normal(200000)
    sig = rng.standard_normal(65536)
    cases = [
        ("matmul 400x400", "A = randn(400, 400);", "C = A * A;",
         lambda: a @ a),
        ("sort 200k", "x = randn(1, 200000);", "y = sort(x);",
         lambda: np.sort(x)),
        ("fft 65536", "sig = randn(1, 65536);", "f = fft(sig);",
         lambda: np.fft.fft(sig)),
    ]
    lines = []
    total = 0.0
    worst = 0.0
    for name, setup, op, np_fn in cases:
        t_ms = bench_taraz(setup, op)
        n_ms = bench_np(np_fn)
        total += t_ms
        ratio = t_ms / n_ms if n_ms > 0 else float("inf")
        worst = max(worst, ratio)
        lines.append(f"{name}: Taraz {t_ms:.2f} ms, "
                     f"NumPy {n_ms:.2f} ms ({ratio:.2f}x)")
    lines.append(f"worst ratio {worst:.2f}x "
                 f"(limit {BENCH_RATIO_LIMIT:g}x)")
    return worst <= BENCH_RATIO_LIMIT, "; ".join(lines), \
        total / 1000.0


def main():
    print("Taraz verification — core tests, NIST StRD, benchmark subset")
    print("=" * 72)
    stages = [
        ("Core test suite (test_mr.py)", core_tests),
        ("NIST StRD external validation", nist_validation),
        ("Benchmark subset (same shapes, best of 5)", benchmark_subset),
    ]
    results = []
    for label, fn in stages:
        try:
            ok, detail, secs = fn()
        except Exception as exc:  # stage crash is a failure, not a pass
            ok, detail, secs = False, f"stage error: {exc!r}", 0.0
        results.append((label, ok, detail, secs))
        print(f"[{'PASS' if ok else 'FAIL'}] {label} ({secs:.1f}s)")
        for part in detail.split("; "):
            print(f"       {part}")
    print("=" * 72)
    all_ok = all(ok for _, ok, _, _ in results)
    print("RESULT:", "ALL PASS" if all_ok else "FAILURE — see above")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
