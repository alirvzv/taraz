#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1281 spark guard: pin the collision verdicts, alive and dead.

Verdicts measured 2026-12-30 by fuzz/spark1281.py (3 seeds each,
survives iff criterion holds in >=2 seeds; thresholds pre-registered
in that script's header and not moved; all seven arms deterministic
counts/objectives, no wall clock, disclosed in
notes/spark1281-fa.md): all seven SURVIVE in 3/3 seeds -- welford
online variance, karatsuba polynomial, quickselect median,
robin-hood field table, jump-consistent sharding, simhash
near-duplicate, kmp repetitive search. No collision died this
round; the caveats (declared regimes, uncounted additions/table
construction, mean probe unchanged under Robin Hood) are recorded
in the note, not hidden.
"""
import importlib.util

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "spark1281",
    _os.path.join(_os.path.dirname(_os.path.dirname(
        _os.path.dirname(_os.path.abspath(__file__)))),
        "fuzz", "spark1281.py"))
spark = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(spark)


def _wins(fn):
    return sum(int(fn(np.random.default_rng(seed))[0])
               for seed in spark.SEEDS)


def test_spark1281_verdicts():
    # welford: error ratio 2.8e-12 to 1.1e-10 vs textbook variance
    # on 1e9-offset data, exact shifted-fsum witness
    assert _wins(spark.c1) == 3
    # karatsuba: multiplication ratio 0.316, exact vs NumPy convolve
    assert _wins(spark.c2) == 3
    # quickselect: comparison ratio 0.129-0.284 vs mergesort,
    # exact median vs NumPy
    assert _wins(spark.c3) == 3
    # robin hood: p99 probe ratio 0.319-0.348, mean probe ratio
    # exactly 1.0, every key found in both tables
    assert _wins(spark.c4) == 3
    # jump consistent hash: moved-key ratio 0.062-0.064 vs modulo,
    # max bucket share 1.027-1.034x mean at 17 buckets
    assert _wins(spark.c5) == 3
    # simhash: accuracy 0.995-0.998 at the declared Hamming cut 16,
    # mean near-duplicate Hamming 9.0-9.6
    assert _wins(spark.c6) == 3
    # kmp: comparison ratio 0.044-0.053 vs naive scan on repetitive
    # text, match position equals bytes.find witness
    assert _wins(spark.c7) == 3


if __name__ == "__main__":
    test_spark1281_verdicts()
    print("spark1281 guard: 1 test passed")
