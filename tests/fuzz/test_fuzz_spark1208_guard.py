#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1208 spark guard: pin the seven collision verdicts.

Verdicts measured 2026-12-30 by fuzz/spark1208.py (3 seeds each,
survives iff criterion holds in >=2 seeds; thresholds pre-registered
in that script's header and not moved): cuckoo hashing SURVIVES,
AIMD DEAD, work-stealing DEAD, kanban pull DEAD, SIR hub
immunisation SURVIVES, bidirectional Dijkstra DEAD, CORDIC DEAD.
"""
import importlib.util

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "spark1208",
    _os.path.join(_os.path.dirname(_os.path.dirname(
        _os.path.dirname(_os.path.abspath(__file__)))),
        "fuzz", "spark1208.py"))
spark = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(spark)

EXPECTED = [True, False, False, False, True, False, False]


def verdicts():
    out = []
    for _name, fn in spark.COLLISIONS:
        wins = sum(int(fn(np.random.default_rng(seed))[0])
                   for seed in spark.SEEDS)
        out.append(wins >= 2)
    return out


def test_spark1208_verdicts_pinned():
    assert verdicts() == EXPECTED


def test_spark1208_survivor_numbers():
    # cuckoo: max probes exactly 2, mean in [1.33, 1.35] every seed
    for seed in spark.SEEDS:
        ok, detail = spark.c1(np.random.default_rng(seed))
        assert ok and "max 2" in detail
    # SIR hub immunisation: ratio <= 0.60 every seed (measured
    # 0.120-0.199)
    for seed in spark.SEEDS:
        ok, _detail = spark.c5(np.random.default_rng(seed))
        assert ok


if __name__ == "__main__":
    test_spark1208_verdicts_pinned()
    test_spark1208_survivor_numbers()
    print("spark1208 guard: 2 tests passed")
