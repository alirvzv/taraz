#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1510 guard: extrema index semantics (fuzz1041 axis).

Witnesses, all against the MathWorks reference pages for
max/min/mink (read 2027-01-01):
- fuzz1041 D1: vecdim order changed tie-breaking; with
  vecdim [2 1] the returned linear index was the first
  extremum in row-major traversal instead of the smallest
  linear index ("first occurrence").  14/1,548 fuzz cases.
- 'linear' with a scalar dim is documented
  ([M,I] = max(A,[],2,"linear") -> I = [5;6] for
  A = [1 2 3; 4 5 6]) but Taraz errored, because step 1230
  assumed 'linear' only came with 'all'/vecdim; and for a
  partial vecdim it replaced I with one global scalar
  instead of the per-slice linear indices.
- fuzz1041 D2 was an oracle error, not a defect: MathWorks
  documents that when k is greater than or equal to the
  number of elements in the operating dimension, mink/maxk
  sort the input along that dimension.  The clamp stays.
"""
import unittest

import numpy as np

import mr


def val(src, name="y"):
    return mr.run_source(src).env[name]


def assert_arr(case, src, expected, name="y"):
    got = np.asarray(val(src, name), dtype=float)
    exp = np.asarray(expected, dtype=float)
    case.assertEqual(got.shape, exp.shape, src)
    case.assertTrue(np.array_equal(got, exp, equal_nan=True),
                    f"{src}: {got} != {exp}")


class Test1510VecdimTie(unittest.TestCase):
    def test_vecdim_order_tie_max_min(self):
        assert_arr(self, "[y,ii] = max([0 5; 5 0], [], [2 1])",
                   [[2]], "ii")
        assert_arr(self, "[y,ii] = min([5 0; 0 5], [], [2 1])",
                   [[2]], "ii")
        assert_arr(self, "[y,ii] = max([0 5; 5 0], [], [1 2])",
                   [[2]], "ii")

    def test_vecdim_partial_tie_3d(self):
        # Slice dim2=2 ties at linear 4 and 7: smallest wins;
        # slice dim2=1 is all zero, first element linear 1.
        src = ("A = zeros(2,2,2); A(2,2,1) = 99; "
               "A(1,2,2) = 99; [y,ii] = max(A, [], [3 1])")
        got = np.asarray(val(src, "ii"), dtype=float)
        self.assertEqual(got.shape, (1, 2, 1))
        self.assertEqual(got.ravel().tolist(), [1.0, 4.0])


class Test1510Linear(unittest.TestCase):
    def test_documented_scalar_dim_example(self):
        assert_arr(self, "[y,ii] = max([1 2 3; 4 5 6], [], 2, "
                         "'linear')", [[3], [6]])
        assert_arr(self, "[y,ii] = max([1 2 3; 4 5 6], [], 2, "
                         "'linear')", [[5], [6]], "ii")
        assert_arr(self, "[y,ii] = min([1 2 3; 4 5 6], [], 1, "
                         "'linear')", [[1, 3, 5]], "ii")

    def test_partial_vecdim_per_slice(self):
        src = ("A = zeros(2,2,2); A(2,1,1) = 9; "
               "A(1,2,2) = 8; [y,ii] = max(A, [], [2 1], "
               "'linear')")
        got = np.asarray(val(src, "ii"), dtype=float)
        self.assertEqual(got.shape, (1, 1, 2))
        self.assertEqual(got.ravel(order="F").tolist(), [2.0, 7.0])

    def test_all_and_default_dim_linear(self):
        assert_arr(self, "[y,ii] = max([1 5; 3 2], [], 'all', "
                         "'linear')", [[3]], "ii")
        assert_arr(self, "[y,ii] = max([1 2 3; 4 5 6], [], "
                         "'linear')", [[2, 4, 6]], "ii")

    def test_includenan_and_abs_linear(self):
        assert_arr(self, "[y,ii] = max([1 NaN; 3 4], [], 1, "
                         "'includenan', 'linear')",
                   [[2, 3]], "ii")
        assert_arr(self, "[y,ii] = max([-1 2; -9 4], [], 1, "
                         "'ComparisonMethod', 'abs', 'linear')",
                   [[2, 4]], "ii")

    def test_dim_beyond_ndims_linear(self):
        assert_arr(self, "[y,ii] = max([1 2; 3 4], [], 3, "
                         "'linear')", [[1, 3], [2, 4]], "ii")
        assert_arr(self, "[y,ii] = max([1 2; 3 4], [], 3)",
                   [[1, 1], [1, 1]], "ii")

    def test_char_and_grid_linear(self):
        self.assertEqual(val("[y,ii] = max('cba', [], 2, "
                             "'linear')"), "c")
        assert_arr(self, "[y,ii] = max('cba', [], 2, 'linear')",
                   [[1]], "ii")
        assert_arr(self, "[y,ii] = max(datetime(2024,1,"
                         "[3 1; 2 4]), [], 2, 'linear')",
                   [[1], [4]], "ii")

    def test_elementwise_linear_errors(self):
        with self.assertRaises(Exception):
            mr.run_source("y = max([1 2], [2 1], 'linear')")


class Test1510MinkClampDocumented(unittest.TestCase):
    def test_k_past_extent_sorts_slice(self):
        # MathWorks mink/maxk: k >= extent sorts the input
        # along the operating dimension (no error).
        assert_arr(self, "y = mink([3 1 2], 4)", [[1, 2, 3]])
        assert_arr(self, "[y,ii] = maxk([3 1; 2 4], 3, 1)",
                   [[3, 4], [2, 1]])
        assert_arr(self, "[y,ii] = maxk([3 1; 2 4], 3, 1)",
                   [[1, 2], [2, 1]], "ii")


if __name__ == "__main__":
    unittest.main()
