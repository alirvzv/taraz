#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1050 guard (Lane 1): close fuzz1046 D1 + D3; D2 rejected.

Witness: fuzz/fuzz1046.py (seed 10461046), same script before/after:
2,268 cases, mismatches 126 -> 6.  Closed: D1 flip/fliplr/flipud/
rot90 dropped the logical class (119 cases) and D3 flip(A,1.5)
silently flipped along dim 1 (1 case).  The 6 remaining are D2,
squeeze(reshape(v,1,n,1)) expected n-by-1 by the fuzz oracle.
That expectation contradicts documented MATLAB: trailing singleton
dimensions beyond the second do not exist (size(reshape([1 2 3],
1,3,1)) is [1 3], ndims is 2), and the squeeze page states a 2-D
array is unaffected so row vectors remain rows -- the same oracle
itself expects squeeze([1 2 3]) to stay a row, and the two inputs
are the same array in MATLAB.  Step 370 D7 already fixed squeeze
on exactly this documented basis.  D2 is therefore pinned here as
documented behaviour (row stays row), not as a defect; the fuzz
oracle needs the correction, in lane 2's file.
"""
import unittest

import numpy as np

import mr


def val(src, name="y"):
    return mr.run_source(src).env[name]


class TestFlipRot90LogicalClass1050(unittest.TestCase):
    def test_flip_logical(self):
        got = np.asarray(val("y=flip(logical([1 0;0 1]))"))
        self.assertEqual(got.dtype, bool)
        self.assertTrue(np.array_equal(
            got, np.array([[False, True], [True, False]])))

    def test_flip_logical_dim_and_default_row(self):
        got = np.asarray(val("y=flip(logical([1 0 1]),2)"))
        self.assertEqual(got.dtype, bool)
        self.assertTrue(np.array_equal(got, np.array([[True, False, True]])))
        got = np.asarray(val("y=flip(logical([1;0;1]))"))
        self.assertEqual(got.dtype, bool)
        self.assertTrue(np.array_equal(
            got, np.array([[True], [False], [True]])))

    def test_fliplr_flipud_logical(self):
        got = np.asarray(val("y=fliplr(logical([1 0;1 1]))"))
        self.assertEqual(got.dtype, bool)
        self.assertTrue(np.array_equal(
            got, np.array([[False, True], [True, True]])))
        got = np.asarray(val("y=flipud(logical([1 0;1 1]))"))
        self.assertEqual(got.dtype, bool)
        self.assertTrue(np.array_equal(
            got, np.array([[True, True], [True, False]])))

    def test_rot90_logical_any_k(self):
        for src, exp in [
                ("y=rot90(logical([1 0;0 1]))",
                 [[False, True], [True, False]]),
                ("y=rot90(logical([1 0;0 1]),2)",
                 [[True, False], [False, True]]),
                ("y=rot90(logical([1 0 1]),-1)",
                 [[True], [False], [True]])]:
            got = np.asarray(val(src))
            self.assertEqual(got.dtype, bool, src)
            self.assertTrue(np.array_equal(got, np.array(exp)), src)

    def test_flip_logical_3d(self):
        got = np.asarray(val(
            "y=flip(reshape(logical([1 0 0 1 0 1 1 0]),2,2,2),3)"))
        self.assertEqual(got.dtype, bool)
        self.assertEqual(got.shape, (2, 2, 2))

    def test_other_classes_unchanged(self):
        got = np.asarray(val("y=flip([1+2i 3;4 5])"))
        self.assertTrue(np.iscomplexobj(got))
        self.assertTrue(np.allclose(got, [[4, 5], [1 + 2j, 3]]))
        got = np.asarray(val("y=rot90(uint8([1 2;3 4]))"))
        self.assertEqual(got.dtype, np.uint8)
        got = np.asarray(val("y=flip([1 2;3 4],2)"))
        self.assertEqual(got.dtype, float)
        self.assertTrue(np.allclose(got, [[2, 1], [4, 3]]))

    def test_sparse_logical_stays_sparse_logical(self):
        self.assertTrue(bool(np.asarray(val(
            "y=issparse(flip(sparse(logical([1 0;0 1]))))"))[0, 0]))
        self.assertTrue(bool(np.asarray(val(
            "y=islogical(flip(sparse(logical([1 0;0 1]))))"))[0, 0]))


class TestFlipDimValidation1050(unittest.TestCase):
    def test_noninteger_dim_errors(self):
        for src in ["y=flip([1 2;3 4],1.5)", "y=flip([1 2;3 4],0)",
                    "y=flip([1 2;3 4],-1)", "y=flip([1 2;3 4],NaN)",
                    "y=flip([1 2;3 4],1+1i)"]:
            with self.assertRaises(Exception, msg=src):
                val(src)

    def test_integer_dim_beyond_ndims_is_noop(self):
        got = np.asarray(val("y=flip([1 2;3 4],3)"))
        self.assertTrue(np.allclose(got, [[1, 2], [3, 4]]))
        got = np.asarray(val("y=flip(logical([1 0]),5)"))
        self.assertEqual(got.dtype, bool)


class TestSqueezeDocumented1050(unittest.TestCase):
    """D2 rejected on the docs: 1-by-n-by-1 is a 2-D row vector in
    MATLAB (trailing singletons do not exist), and squeeze leaves
    2-D arrays / row vectors unchanged; 1-by-1-by-n is genuinely
    3-D and squeezes to a column."""

    def test_trailing_singleton_is_row_vector(self):
        self.assertTrue(np.allclose(
            np.asarray(val("y=size(reshape([1 2 3],1,3,1))")),
            [[1, 3]]))
        self.assertTrue(np.allclose(
            np.asarray(val("y=ndims(reshape([1 2 3],1,3,1))")),
            [[2]]))

    def test_squeeze_row_stays_row(self):
        got = np.asarray(val("y=squeeze(reshape([1 2 3],1,3,1))"))
        self.assertEqual(got.shape, (1, 3))
        got = np.asarray(val("y=squeeze([1 2 3])"))
        self.assertEqual(got.shape, (1, 3))

    def test_squeeze_1_1_n_is_column(self):
        got = np.asarray(val("y=squeeze(reshape([1 2 3],1,1,3))"))
        self.assertEqual(got.shape, (3, 1))
        self.assertTrue(np.allclose(got, [[1], [2], [3]]))


if __name__ == "__main__":
    unittest.main()
