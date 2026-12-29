#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1041 guard: extrema family min/max/bounds/mink/maxk (Lane 2).

Witness: fuzz/fuzz1041.py (seed 10411041) -- 1,548 cases, 16
mismatches, all in the two defect classes D1-D2 below; the rest of
the family (default dim, explicit dim incl. dim beyond ndims,
vecdim/'all' values, omitnan/includenan, elementwise min(A,B) with
expansion and NaN-on-one-side, complex magnitude/phase ordering,
bounds dim/'all', mink/maxk with dim and complex input, logical
class, empty/scalar, documented errors) had 0 mismatches.  Oracle:
documented MATLAB semantics (MathWorks reference pages for
min/max/bounds/mink/maxk) computed independently in Python/NumPy.
Octave is not available to this lane, so no Octave oracle.

TestExtremaGreen pins correct behaviour.  TestExtremaDefects1041
pins D1-D2 as expectedFailure; lane 2 may not patch mr.py:
  D1 vecdim order changes tie-breaking: with vecdim [2 1] the
     returned linear index is the first maximum in row-major
     traversal instead of the smallest linear index (MATLAB).
     Value is correct; only I is wrong.  14/1,548 fuzz cases,
     all of them vecdim=[2 1] ties ('all' and [1 2] are correct).
  D2 mink/maxk with k larger than the slice length silently
     returns the whole sorted slice instead of erroring.
     2/2 such fuzz cases.
"""
import math
import unittest

import numpy as np

import mr


def val(src, name="y"):
    return mr.run_source(src).env[name]


def assert_arr(case, src, expected, name="y"):
    got = np.asarray(val(src, name), dtype=complex)
    exp = np.asarray(expected, dtype=complex)
    case.assertEqual(got.shape, exp.shape, src)
    for a, b in zip(got.ravel(), exp.ravel()):
        for x, y in ((a.real, b.real), (a.imag, b.imag)):
            if math.isnan(y):
                case.assertTrue(math.isnan(x), f"{src}: {got} != {exp}")
            elif math.isinf(y):
                case.assertEqual(x, y, src)
            else:
                case.assertAlmostEqual(x, y, places=12, msg=src)


class TestExtremaGreen(unittest.TestCase):
    def test_default_dim_and_index(self):
        assert_arr(self, "[y,ii] = min([3 1 2])", [[1]])
        assert_arr(self, "[y,ii] = min([3 1 2])", [[2]], "ii")
        assert_arr(self, "y = max([3 1; 2 4])", [[3, 4]])
        assert_arr(self, "y = min([3; 1; 2])", [[1]])

    def test_dim_and_beyond_ndims(self):
        assert_arr(self, "y = min([3 1; 2 4], [], 2)", [[1], [2]])
        assert_arr(self, "[y,ii] = max([3 1; 2 4], [], 3)",
                   [[3, 1], [2, 4]])
        assert_arr(self, "[y,ii] = max([3 1; 2 4], [], 3)",
                   [[1, 1], [1, 1]], "ii")

    def test_all_and_vecdim_values(self):
        assert_arr(self, "[y,ii] = min([3 1; 2 4], [], 'all')", [[1]])
        assert_arr(self, "[y,ii] = min([3 1; 2 4], [], 'all')", [[3]], "ii")
        assert_arr(self, "y = max([3 1; 2 4], [], [1 2])", [[4]])
        assert_arr(self, "y = max([3 1; 2 4], [], [1])", [[3, 4]])

    def test_nanflag(self):
        assert_arr(self, "y = min([3 NaN 1])", [[1]])
        assert_arr(self, "y = min([3 NaN 1], [], 2, 'includenan')",
                   [[float("nan")]])
        assert_arr(self, "y = max([NaN NaN], [], 'all')", [[float("nan")]])

    def test_elementwise(self):
        assert_arr(self, "y = min([3 1], [2 5])", [[2, 1]])
        assert_arr(self, "y = max([3 1; 2 4], 2)", [[3, 2], [2, 4]])
        assert_arr(self, "y = min([NaN 1], [2 NaN])", [[2, 1]])
        assert_arr(self, "y = min([1 2; 3 4], [10 20])", [[1, 2], [3, 4]])

    def test_complex_magnitude_phase(self):
        # equal magnitudes: largest phase wins -> -1+1i (phase 3*pi/4)
        assert_arr(self, "y = max([1+1i 1-1i -1+1i])", [[-1 + 1j]])
        assert_arr(self, "y = min([1+1i 1-1i -1-1i])", [[-1 - 1j]])
        assert_arr(self, "y = min([2 1i])", [[1j]])

    def test_bounds(self):
        assert_arr(self, "[lo,hi] = bounds([3 1; 2 4])", [[2, 1]], "lo")
        assert_arr(self, "[lo,hi] = bounds([3 1; 2 4])", [[3, 4]], "hi")
        assert_arr(self, "[lo,hi] = bounds([3 1; 2 4], 'all')", [[1]], "lo")
        assert_arr(self, "[lo,hi] = bounds([3 1; 2 4], 'all')", [[4]], "hi")
        assert_arr(self, "[lo,hi] = bounds([3 NaN 1])", [[1]], "lo")

    def test_mink_maxk(self):
        assert_arr(self, "[y,ii] = mink([3 1 2], 2)", [[1, 2]])
        assert_arr(self, "[y,ii] = mink([3 1 2], 2)", [[2, 3]], "ii")
        assert_arr(self, "[y,ii] = maxk([3 1 2], 2)", [[3, 2]])
        assert_arr(self, "y = mink([3 1; 2 4], 1, 2)", [[1], [2]])
        assert_arr(self, "y = maxk([3 1 2], 3)", [[3, 2, 1]])

    def test_logical_empty_scalar(self):
        got = val("y = min([true false; true true])")
        self.assertEqual(np.asarray(got).dtype, bool)
        assert_arr(self, "y = min([])", np.empty((0, 0)))
        assert_arr(self, "y = min(7)", [[7]])

    def test_documented_errors(self):
        for src in ("y = min([3 1], [], 0)",
                    "y = max([3 1], [], 1.5)",
                    "y = min([3 1], [], [1 0])",
                    "y = min([3 1], [], 1, 'foo')",
                    "y = mink([3 1 2], 0)",
                    "y = mink([3 1 2], 1.5)",
                    "y = bounds([3 1], 0)"):
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


class TestExtremaDefects1041(unittest.TestCase):
    @unittest.expectedFailure
    def test_d1_vecdim_order_tie_index(self):
        # MATLAB: smallest linear index (2); Taraz with [2 1]: 3.
        assert_arr(self, "[y,ii] = max([0 5; 5 0], [], [2 1])",
                   [[2]], "ii")

    @unittest.expectedFailure
    def test_d1_vecdim_order_tie_index_min(self):
        assert_arr(self, "[y,ii] = min([5 0; 0 5], [], [2 1])",
                   [[2]], "ii")

    @unittest.expectedFailure
    def test_d2_mink_k_too_large(self):
        with self.assertRaises(Exception):
            mr.run_source("y = mink([3 1 2], 4)")

    @unittest.expectedFailure
    def test_d2_maxk_k_too_large_dim(self):
        with self.assertRaises(Exception):
            mr.run_source("y = maxk([3 1; 2 4], 3, 1)")


if __name__ == "__main__":
    unittest.main()
