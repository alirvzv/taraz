#!/usr/bin/env python3
"""Step 1348 bench: sum([c{:}]) fast path, A/B/A
interleaved in one process (pre / post / pre2 arms rotate
per round, flag mr._speed1348_enabled), median
process_time, checksum verified every rep outside the
timing. Forms: lazy sum, materialised-lazy sum (cellfun
materialised -- the resurrected core path), plain num2cell
sum, materialised concat; flat controls: lazy concat
(delegates to 1331), sum(vv), scalar loop. Kernel built
synchronously on first eligible use for determinism
(TARAZ_SPEED1348_SYNC=1, cached cdylib from step 1325).
"""
import os
import statistics
import sys
import time

os.environ.setdefault("TARAZ_SPEED1348_SYNC", "1")
sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

import numpy as np  # noqa: E402

import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1348_enabled
HITS = mr._speed1348_hits
ROUNDS = 45
WARM = 5

LAZY = "c=cell(1,2000); for i=1:2000; c{i}=i; end; vv=1:2000;"
MAT = LAZY + " x=cellfun(@(v) v, c);"
FORMS = [
    ("lazy_sum", LAZY, "out=sum([c{:}]);", 2001000.0),
    ("materialised_sum", MAT, "out=sum([c{:}]);", 2001000.0),
    ("plain_sum", "c=num2cell(1:2000);",
     "out=sum([c{:}]);", 2001000.0),
    ("materialised_concat", MAT, "out=[c{:}];", 2001000.0),
    ("control_lazy_concat", LAZY, "out=[c{:}];", 2001000.0),
    ("control_sum_vec", LAZY, "out=sum(vv);", 2001000.0),
    ("control_scalar_loop", LAZY,
     "s=0; for i=1:20000; s=s+i; end; out=s;",
     200010000.0),
]
ARMS = [("pre", False), ("post", True), ("pre2", False)]


def main():
    print("loadavg", os.getloadavg())
    for name, setup, src, expected in FORMS:
        it = mr.Interpreter()
        it.run(mr.parse_source(setup))
        prog = mr.parse_source(src)
        raw = {a: [] for a, _ in ARMS}
        hits = {}
        for rnd in range(ROUNDS + WARM):
            order = ARMS[rnd % 3:] + ARMS[:rnd % 3]
            for arm, enabled in order:
                ENABLED[0] = enabled
                h = HITS[0]
                t0 = time.process_time()
                it.run(prog)
                dt = time.process_time() - t0
                chk = float(np.asarray(it.env["out"]).sum())
                assert chk == expected, (name, arm, chk)
                if rnd >= WARM:
                    raw[arm].append(dt * 1e6)
                    hits[arm] = hits.get(arm, 0) + HITS[0] - h
        ENABLED[0] = True
        med = {a: statistics.median(v) for a, v in raw.items()}
        print(f"{name:22s} pre {med['pre']:9.1f}  "
              f"post {med['post']:9.1f}  "
              f"pre2 {med['pre2']:9.1f} us  "
              f"ratio {med['pre'] / med['post']:6.2f}x  "
              f"hits {hits}")
    print("kernel1325", mr._speed1325_state["status"],
          "kernel1348", mr._speed1348_state["status"],
          mr._speed1348_state["error"])


if __name__ == "__main__":
    main()
