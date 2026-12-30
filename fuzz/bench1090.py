#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Lane-3 speed step 1090: sortrows 100000x3 before/after.

Workload verbatim from fuzz/bench1086.py taraz_sortrows (step 1086,
notes/COMPETITOR-REMEASURE-2026-12-29i-fa.md): seed 20261229, the 1M
vector drawn first, then ROWS = rng.random((100000, 3)); per rep
A = ROWS.copy() and parse outside the timed region, CPU time of
it.run(parse_source("B=sortrows(A);")) inside. Arms interleaved
round by round with rotating order: before (git-archive snapshot of
HEAD, TARAZ_BEFORE_ROOT), after (this repo), np.lexsort reference.
Each rep runs in a fresh subprocess (two mr.py copies cannot share
one process: the ext loader keys on the module name) after one
untimed full-size warmup rep in that subprocess. Checksums must
match exactly across arms. Median CPU reported. Octave is absent on
this machine (checked 2026-12-30: no /usr/bin/octave); no Octave arm.
"""
import json
import os
import statistics
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AFTER_ROOT = os.path.normpath(os.path.join(HERE, ".."))
BEFORE_ROOT = os.environ.get("TARAZ_BEFORE_ROOT", "/tmp/taraz1090-before")
ROUNDS = 11


def dataset():
    rng = np.random.default_rng(20261229)
    rng.random(1_000_000)  # same draw order as bench1086
    return rng.random((100_000, 3))


def checksum(B):
    return (f"{B[0, 0]:.17g},{B[-1, 0]:.17g},"
            f"{int(bool(np.all(np.diff(B[:, 0]) >= 0)))}")


def worker(root):
    ROWS = dataset()
    if root == "lexsort":
        ROWS[np.lexsort((ROWS[:, 2], ROWS[:, 1], ROWS[:, 0]))]
        c0 = time.process_time()
        B = ROWS[np.lexsort((ROWS[:, 2], ROWS[:, 1], ROWS[:, 0]))]
        print(json.dumps([time.process_time() - c0, checksum(B)]))
        return
    sys.path.insert(0, root)
    import mr
    it = mr.Interpreter()
    it.run(mr.parse_source("B=sortrows([2 1;1 2]);"))
    for timed in (False, True):
        it.env["A"] = ROWS.copy()
        ast = mr.parse_source("B=sortrows(A);")
        c0 = time.process_time()
        it.run(ast)
        dt = time.process_time() - c0
    B = np.asarray(it.env["B"], dtype=float)
    print(json.dumps([dt, checksum(B)]))


def main():
    arms = {"before": BEFORE_ROOT, "after": AFTER_ROOT,
            "lexsort": "lexsort"}
    names = list(arms)
    times = {n: [] for n in names}
    checks = {}
    print("loadavg start", os.getloadavg(), flush=True)
    for r in range(ROUNDS):
        order = names[r % len(names):] + names[:r % len(names)]
        for n in order:
            out = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 "--worker", arms[n]],
                capture_output=True, text=True, check=True)
            dt, chk = json.loads(out.stdout.strip().splitlines()[-1])
            times[n].append(dt)
            checks.setdefault(n, chk)
            assert chk == checks[n], (n, chk, checks[n])
        print(f"round {r + 1}/{ROUNDS} done", flush=True)
    assert len(set(checks.values())) == 1, checks
    print("checksum", checks["before"])
    for n in names:
        ts = sorted(times[n])
        print(f"{n}: median {statistics.median(ts):.5f}s "
              f"min {ts[0]:.5f} max {ts[-1]:.5f} "
              f"rounds {[round(t, 5) for t in times[n]]}")
    print("loadavg end", os.getloadavg())


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--worker":
        worker(sys.argv[2])
    else:
        main()
