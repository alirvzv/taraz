#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1002 guard: sort family with NaN.

Witness: fuzz/fuzz1002.py (seed 1002002) -- 3,739 cases,
0 mismatches.  Oracle: documented MATLAB semantics computed
independently in pure Python (Octave not installed on this
machine at run time).  No defect was found, so there is no
expectedFailure here; these tests pin the verified behaviour:
NaN placement (auto/first/last, both directions), stability
via the index output (incl. -0 vs 0), complex magnitude/phase
ordering, sortrows signed columns with NaN, issorted with
NaN, mink/maxk NaN-last, empty shapes, case-sensitive cellstr.
"""
import math
import unittest

import numpy as np

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


class TestSortNaNGreen(unittest.TestCase):
    def assertVec(self, src, expected):
        got = val(src)
        self.assertIsInstance(got, np.ndarray)
        flat = [complex(v) for v in np.ravel(got, order="F")]
        self.assertEqual(len(flat), len(expected))
        for g, e in zip(flat, expected):
            e = complex(e)
            for gp, ep in ((g.real, e.real), (g.imag, e.imag)):
                if math.isnan(ep):
                    self.assertTrue(math.isnan(gp), (src, flat))
                else:
                    self.assertEqual(gp, ep, (src, flat))

    def test_nan_placement_auto(self):
        self.assertVec("x = sort([3 NaN 1 Inf -Inf]);",
                       [float("-inf"), 1, 3, float("inf"), float("nan")])
        self.assertVec("x = sort([3 NaN 1], 'descend');",
                       [float("nan"), 3, 1])

    def test_missing_placement_override(self):
        self.assertVec(
            "x = sort([3 NaN 1], 'MissingPlacement', 'first');",
            [float("nan"), 1, 3])
        self.assertVec(
            "x = sort([3 NaN 1], 'descend', 'MissingPlacement', 'last');",
            [3, 1, float("nan")])

    def test_stability_index(self):
        self.assertVec("[x, idx] = sort([2 1 2 1]);", [1, 1, 2, 2])
        env = mr.run_source("[x, idx] = sort([2 1 2 1]);").env
        self.assertEqual(env["idx"].tolist(), [[2.0, 4.0, 1.0, 3.0]])
        env = mr.run_source("[x, idx] = sort([2 1 2 1], 'descend');").env
        self.assertEqual(env["idx"].tolist(), [[1.0, 3.0, 2.0, 4.0]])
        env = mr.run_source("[x, idx] = sort([0 -0 0 -0]);").env
        self.assertEqual(env["idx"].tolist(), [[1.0, 2.0, 3.0, 4.0]])

    def test_complex_magnitude_phase(self):
        # |2+i| = |1+2i| = sqrt(5); smaller phase first.
        self.assertVec("x = sort([1+2i, 2+1i, -3, 0]);",
                       [0, 2 + 1j, 1 + 2j, -3])
        self.assertVec(
            "x = sort([complex(NaN,1), complex(0,0), complex(1,NaN)]);",
            [0, complex(float("nan"), 1), complex(1, float("nan"))])

    def test_comparison_method_real(self):
        self.assertVec(
            "x = sort([2+9i, 1+0i, 2-9i], 'ComparisonMethod', 'real');",
            [1, 2 - 9j, 2 + 9j])

    def test_sortrows_signed_and_nan(self):
        got = val("x = sortrows([2 NaN; 1 5; 2 3]);")
        self.assertEqual(got[0].tolist(), [1.0, 5.0])
        self.assertEqual(got[1].tolist(), [2.0, 3.0])
        self.assertTrue(math.isnan(got[2, 1]))
        got = val("x = sortrows([1 2; 1 9; 2 0], [1 -2]);")
        self.assertEqual(got.tolist(),
                         [[1.0, 9.0], [1.0, 2.0], [2.0, 0.0]])
        got = val("x = sortrows([NaN 1; 2 5], 'MissingPlacement', 'first');")
        self.assertTrue(math.isnan(got[0, 0]))

    def test_issorted_nan(self):
        self.assertVec("x = issorted([1 NaN]);", [1])
        self.assertVec("x = issorted([NaN 1]);", [0])
        self.assertVec("x = issortedrows([1 NaN; 2 0]);", [1])

    def test_mink_maxk_nan_last(self):
        self.assertVec("x = mink([3 NaN 1], 3);", [1, 3, float("nan")])
        self.assertVec("x = maxk([3 NaN 1], 3);", [3, 1, float("nan")])
        env = mr.run_source("[x, idx] = mink([2 1 2 1], 3);").env
        self.assertEqual(env["idx"].tolist(), [[2.0, 4.0, 1.0]])

    def test_empty_shapes(self):
        self.assertVec("x = size(sort(zeros(0,3)));", [0, 3])
        self.assertVec("x = size(sort(zeros(3,0)));", [3, 0])
        self.assertVec("x = size(sortrows(zeros(0,3)));", [0, 3])
        self.assertVec("x = issorted([]);", [1])

    def test_cellstr_case_sensitive(self):
        got = val("[x, idx] = sort({'apple', 'Apple', 'banana'});")
        self.assertEqual([str(v) for v in got.flat_column_major()],
                         ["Apple", "apple", "banana"])

    def test_matrix_dim_and_3d(self):
        got = val("x = sort([3 NaN; 1 2], 2);")
        self.assertEqual(got[0, 0], 3.0)
        self.assertTrue(math.isnan(got[0, 1]))
        self.assertEqual(got[1].tolist(), [1.0, 2.0])
        got = val("A = cat(3, [3 1; 2 4], [8 6; 7 5]); x = sort(A, 3);")
        self.assertEqual(got.shape, (2, 2, 2))
        self.assertEqual(got[0, 0].tolist(), [3.0, 8.0])

    def test_errors(self):
        for src in ("x = sort([2 1], 'bogus');",
                    "x = sortrows([1 2; 3 4], 3);",
                    "x = sortrows([1 2; 3 4], 0);"):
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


if __name__ == "__main__":
    unittest.main()
