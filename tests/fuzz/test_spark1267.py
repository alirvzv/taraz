#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1267 spark guard: pin the collision verdicts, alive and dead.

Verdicts measured 2026-12-30 by fuzz/spark1267.py (3 seeds each,
survives iff criterion holds in >=2 seeds; thresholds pre-registered
in that script's header and not moved; all seven arms deterministic
counts/objectives, no wall clock, disclosed in
notes/spark1267-fa.md): six SURVIVE -- kahan compensated summation,
count-min hot-builtin profile, moore-hodgson tardy jobs, dsatur
conflict coloring (2/3 seeds), winograd convolution,
importance-sampling rare event. One DEAD -- splay field lookup
(0/3 seeds, comparison ratio 0.702-0.843 against the 0.70 bar).
"""
import importlib.util

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "spark1267",
    _os.path.join(_os.path.dirname(_os.path.dirname(
        _os.path.dirname(_os.path.abspath(__file__)))),
        "fuzz", "spark1267.py"))
spark = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(spark)


def _wins(fn):
    return sum(int(fn(np.random.default_rng(seed))[0])
               for seed in spark.SEEDS)


def test_spark1267_verdicts():
    # kahan: error ratio 0.0005-0.0094 vs naive summation
    assert _wins(spark.c1) == 3
    # count-min: byte ratio 0.347, top-50 recall 0.98-1.00,
    # mean relative overestimate 0.024-0.025
    assert _wins(spark.c2) == 3
    # splay: DEAD, comparison ratio 0.702-0.843 vs the 0.70 bar,
    # inorder witness held in all seeds
    assert _wins(spark.c3) == 0
    # moore-hodgson: tardy ratio 0.189-0.312 vs EDD, brute-force
    # optimality witness held in all seeds
    assert _wins(spark.c4) == 3
    # dsatur: 5 vs 6 colors in two seeds, 6 vs 6 in the third
    assert _wins(spark.c5) == 2
    # winograd: multiplication ratio 0.667, max error <= 1.8e-15
    assert _wins(spark.c6) == 3
    # importance sampling: relative error 0.0002-0.0087 vs exact p
    assert _wins(spark.c7) == 3


if __name__ == "__main__":
    test_spark1267_verdicts()
    print("spark1267 guard: 1 test passed")
