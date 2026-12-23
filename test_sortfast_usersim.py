#!/usr/bin/env python3
"""Guard: numeric sort fast path (benchmark 2026-12-23).

sort of 1e6 took 4.94s through the per-element Python loop
(350x NumPy). Real numeric data without NaN now goes through
NumPy's stable argsort; ties keep MATLAB order, NaN placement
and descending order are unchanged.
"""
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


class SortFastPath(unittest.TestCase):
    def test_ties_stable_with_index(self):
        e = env("[b, i] = sort([3 1 2 1]);")
        np.testing.assert_array_equal(np.asarray(e["b"], float),
                                      [[1, 1, 2, 3]])
        np.testing.assert_array_equal(np.asarray(e["i"], float),
                                      [[2, 4, 3, 1]])

    def test_descend_ties_stable(self):
        e = env("[b, i] = sort([3 1 2 1], 'descend');")
        np.testing.assert_array_equal(np.asarray(e["b"], float),
                                      [[3, 2, 1, 1]])
        np.testing.assert_array_equal(np.asarray(e["i"], float),
                                      [[1, 3, 2, 4]])

    def test_nan_placement_unchanged(self):
        e = env("a = sort([2 NaN 1]); d = sort([2 NaN 1], 'descend');")
        a = np.asarray(e["a"], float).ravel()
        d = np.asarray(e["d"], float).ravel()
        self.assertEqual(a[:2].tolist(), [1, 2])
        self.assertTrue(np.isnan(a[2]))
        self.assertTrue(np.isnan(d[0]))
        self.assertEqual(d[1:].tolist(), [2, 1])

    def test_matrix_dims(self):
        e = env("A = [3 1; 2 4]; c = sort(A); r = sort(A, 2);")
        np.testing.assert_array_equal(np.asarray(e["c"], float),
                                      [[2, 1], [3, 4]])
        np.testing.assert_array_equal(np.asarray(e["r"], float),
                                      [[1, 3], [2, 4]])


if __name__ == "__main__":
    unittest.main()
