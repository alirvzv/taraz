#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1512 guard: matchpairs (fresh-corpus scout witness).

The assignment idiom died undefined-function although matchpairs
is the documented MATLAB linear-assignment entry point.  Also
covers the stale-pin batch paid in this step: 15 expectedFailure
pins in test_fuzz1293 (6), test_fuzz1218 (1) and test_fuzz1171
(8) already passed and are unpinned; 1503 -> 1488 pins.
Differential witness: 300 random small matrices (min/max,
negative/zero/large costUnmatched) checked against brute-force
enumeration of every matching during development.
"""
import unittest

import numpy as np

import mr


def env(src):
    return mr.run_source(src).env


class Test1512Matchpairs(unittest.TestCase):
    def test_basic_min(self):
        e = env("[M,uR,uC] = matchpairs([1 10; 10 1], 100)")
        self.assertEqual(e["M"].tolist(), [[1.0, 1.0], [2.0, 2.0]])
        self.assertEqual(e["uR"].shape, (0, 1))
        self.assertEqual(e["uC"].shape, (0, 1))

    def test_unmatched_when_pair_too_expensive(self):
        e = env("[M,uR,uC] = matchpairs([5 9; 9 5], 1)")
        self.assertEqual(e["M"].shape, (0, 2))
        self.assertEqual(e["uR"].ravel().tolist(), [1.0, 2.0])
        self.assertEqual(e["uC"].ravel().tolist(), [1.0, 2.0])

    def test_rectangular_and_partial(self):
        e = env("[M,uR,uC] = matchpairs([1 50 50; 50 2 50], 10)")
        self.assertEqual(e["M"].tolist(), [[1.0, 1.0], [2.0, 2.0]])
        self.assertEqual(e["uC"].ravel().tolist(), [3.0])

    def test_max_goal(self):
        e = env("[M,uR,uC] = matchpairs([10 -5; -5 10], 0, 'max')")
        self.assertEqual(e["M"].tolist(), [[1.0, 1.0], [2.0, 2.0]])
        e = env("[M,uR,uC] = matchpairs([-1 -2; -3 -4], 0, 'max')")
        self.assertEqual(e["M"].shape, (0, 2))

    def test_sparse_and_forbidden(self):
        e = env("[M,uR,uC] = matchpairs(sparse([1 10; 10 1]), 100)")
        self.assertEqual(e["M"].tolist(), [[1.0, 1.0], [2.0, 2.0]])
        e = env("[M,uR,uC] = matchpairs([inf 1; 1 inf], 100)")
        self.assertEqual(e["M"].tolist(), [[1.0, 2.0], [2.0, 1.0]])

    def test_errors(self):
        for src in ("matchpairs([1 2])",
                    "matchpairs([1 NaN], 1)",
                    "matchpairs([1 2], [1 2])",
                    "matchpairs([1 2], 1, 'sideways')",
                    "matchpairs([-inf 1], 1)"):
            with self.assertRaises(Exception, msg=src):
                env(src)


if __name__ == "__main__":
    unittest.main()
