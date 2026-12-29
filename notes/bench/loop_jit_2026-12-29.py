#!/usr/bin/env python3
"""Hot-loop auto-compile witness, 2026-12-29 (swarm phase 2, lane 2).

Same loop source, same process, tier on vs tier off interleaved
rep by rep so machine load drift hits both sides; median of 5.
Setup (the array a) is outside the timed region, matching
bench_matlab.m, whose tic wraps only the loop. Also measures the
small-n break-even that sets _JIT_THRESHOLD and profiles the
interpreter loop with the tier off.
"""
import cProfile
import io
import os
import pstats
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))
import numpy as np  # noqa: E402
import mr  # noqa: E402

SHAPES = [
    ("indexed1e6", "s = 0; for i = 1:1000000; s = s + a(i); end",
     lambda: {"a": np.arange(1, 1000001, dtype=float).reshape(1, -1)}),
    ("counter1e6", "s = 0; for i = 1:1000000; s = s + i; end",
     dict),
    ("arraywrite1e6", "for i = 1:1000000; a(i) = i * 2; end; "
     "s = a(1000000);",
     lambda: {"a": np.zeros((1, 1000000))}),
    ("sqrt200k", "s = 0; for i = 1:200000; s = s + sqrt(i); end",
     dict),
    ("multistmt1e6", "s = 0; t = 0; for i = 1:1000000; "
     "s = s + i; t = t + s; end", dict),
    ("nested1000x1000", "s = 0; for i = 1:1000; for j = 1:1000; "
     "s = s + i * j; end; end", dict),
]


def run_once(stmts, setup, enabled):
    interp = mr.Interpreter()
    interp.env.update(setup())
    mr._JIT_ENABLED = enabled
    t0 = time.perf_counter()
    interp.run(stmts)
    dt = time.perf_counter() - t0
    return dt, float(interp.env["s"].item())


def main():
    print(f"loadavg start {os.getloadavg()}")
    for name, src, setup in SHAPES:
        stmts = mr.parse_source(src)
        on, off, vals = [], [], set()
        for rep in range(5):
            order = [(True, on), (False, off)] if rep % 2 == 0 \
                else [(False, off), (True, on)]
            for enabled, acc in order:
                dt, v = run_once(stmts, setup, enabled)
                acc.append(dt)
                vals.add(v)
        mr._JIT_ENABLED = True
        print(f"{name}: jit median {statistics.median(on):.4f}s "
              f"interp median {statistics.median(off):.4f}s "
              f"speedup {statistics.median(off) / statistics.median(on):.1f}x "
              f"values {vals} on={[round(x, 3) for x in on]} "
              f"off={[round(x, 3) for x in off]}", flush=True)
    # Break-even: force the tier on at small n (threshold 0) and
    # compare against the interpreter at the same n.
    for name, tmpl, setup in [
            ("counter", "s = 0; for i = 1:{n}; s = s + i; end", dict),
            ("indexed", "s = 0; for i = 1:{n}; s = s + a(i); end",
             None)]:
        for n in (100, 500, 1000, 2000, 4000, 8000, 16000):
            stmts = mr.parse_source(tmpl.format(n=n))
            if setup is None:  # array sized to the loop, as in use
                setup_n = lambda n=n: {
                    "a": np.arange(1, n + 1, dtype=float)
                    .reshape(1, -1)}
            else:
                setup_n = setup
            on, off = [], []
            mr._JIT_THRESHOLD = 0
            for rep in range(5):
                for enabled, acc in [(True, on), (False, off)]:
                    dt, _v = run_once(stmts, setup_n, enabled)
                    acc.append(dt)
            mr._JIT_THRESHOLD = 2048
            mr._JIT_ENABLED = True
            print(f"breakeven {name} n={n}: jit "
                  f"{statistics.median(on) * 1000:.3f}ms interp "
                  f"{statistics.median(off) * 1000:.3f}ms", flush=True)
    # Interpreter profile, tier off, indexed shape.
    stmts = mr.parse_source(
        "s = 0; for i = 1:200000; s = s + a(i); end")
    interp = mr.Interpreter()
    interp.env["a"] = np.arange(1, 200001, dtype=float).reshape(1, -1)
    mr._JIT_ENABLED = False
    prof = cProfile.Profile()
    prof.enable()
    interp.run(stmts)
    prof.disable()
    mr._JIT_ENABLED = True
    out = io.StringIO()
    pstats.Stats(prof, stream=out).sort_stats("cumulative") \
        .print_stats(12)
    print(out.getvalue())
    print(f"loadavg end {os.getloadavg()}")


if __name__ == "__main__":
    main()
