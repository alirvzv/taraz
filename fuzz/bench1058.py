#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1058 bench: scalar cell-content reads in a loop.

Exact step-1054 competitor workload (notes/bench/
competitor2026-12-29e.py, re-measured in
notes/COMPETITOR-REMEASURE-2026-12-29f-fa.md): build
``c=cell(1,n); for i=1:n; c{i}=i; end`` then read
``s=0; for i=1:n; s=s+c{i}; end``. Same script, same
inputs, interleaved in one process: the pre arm seats the
captured predecessor methods (mr._speed1058_originals),
the post arm seats the ext_speed1058 wrappers
(mr._speed1058_patched), swapping the two methods on
mr.Interpreter between arms; a Python-list arm runs the
native equivalent. CPU time (process_time), median of 9
rounds, arm order rotated per round, checksum n(n+1)/2
asserted after every arm. The build phase is timed too
(ext_speed1058 does not touch assignment; it is the
unchanged control). Run from the repo root.
"""
import statistics
import time

import mr

PREV = mr._speed1058_originals
POST = mr._speed1058_patched
ROUNDS = 9
SIZES = (1000, 2000)

it = mr.Interpreter()
# warmup: lazy ext loading must not land inside a timed arm
it.run(mr.parse_source(
    "c=cell(1,10); for i=1:10; c{i}=i; end; s=0; "
    "for i=1:10; s=s+c{i}; end; s2=sum([c{:}]);"))


def seat(methods):
    mr.Interpreter._simple_scalar_value = \
        methods["_simple_scalar_value"]
    mr.Interpreter.eval_cell_contents = \
        methods["eval_cell_contents"]


def taraz(n):
    ast_b = mr.parse_source(
        f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;")
    ast_r = mr.parse_source(
        f"s=0; for i=1:{n}; s=s+c{{i}}; end;")
    t = {}
    for name, ast in (("build", ast_b), ("read", ast_r)):
        t0 = time.process_time()
        it.run(ast)
        t[name] = time.process_time() - t0
    assert float(it.env["s"][0, 0]) == n * (n + 1) / 2
    return t


def python_list(n):
    t = {}
    t0 = time.process_time()
    c = [None] * n
    for i in range(1, n + 1):
        c[i - 1] = i
    t["build"] = time.process_time() - t0
    t0 = time.process_time()
    s = 0
    for i in range(n):
        s = s + c[i]
    t["read"] = time.process_time() - t0
    assert s == n * (n + 1) / 2
    return t


def main():
    print(f"loadavg {[round(v, 2) for v in _os.getloadavg()]}")
    for n in SIZES:
        raw = {a: {"build": [], "read": []}
               for a in ("pre", "post", "pylist")}
        names = list(raw)
        for r in range(ROUNDS):
            order = names[r % 3:] + names[:r % 3]
            for arm in order:
                if arm == "pylist":
                    t = python_list(n)
                else:
                    seat(PREV if arm == "pre" else POST)
                    t = taraz(n)
                for phase in raw[arm]:
                    raw[arm][phase].append(t[phase])
        seat(POST)
        med = {a: {p: statistics.median(raw[a][p])
                   for p in raw[a]} for a in raw}
        print(f"n={n} checksum={n * (n + 1) // 2} OK "
              f"(CPU s, median of {ROUNDS} interleaved)")
        for phase in ("build", "read"):
            pre, post, py = (med["pre"][phase],
                             med["post"][phase],
                             med["pylist"][phase])
            print(f"  {phase:5s} pre {pre:.6f}  post {post:.6f}"
                  f"  pylist {py:.6f}  post/pre {post / pre:.3f}x"
                  f"  pre/pylist {pre / py:.0f}x"
                  f"  post/pylist {post / py:.0f}x"
                  f"  post {post / n * 1e6:.2f} us/elem")


if __name__ == "__main__":
    main()
