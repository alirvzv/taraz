#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1046 guard: array-manipulation family (Lane 2).

Witness: fuzz/fuzz1046.py (seed 10461046) -- 2,268 cases, 126
mismatches, all in the three defect classes D1-D3 below; the rest
of the family (reshape incl. [] inference, size vector and 3-D,
repmat incl. zero counts and 3-D, flip/fliplr/flipud values,
rot90 any integer k, permute/ipermute roundtrip, squeeze except
D2, cat/horzcat/vertcat incl. [] absorption, transpose/ctranspose,
diag build/extract incl. vector/scalar build and empty diagonal,
tril/triu, circshift vector and scalar-shift forms, documented
errors) had 0 mismatches.  Oracle: documented MATLAB semantics
(MathWorks reference pages) computed independently in
Python/NumPy, column-major.  Octave is not available to this lane,
so no Octave oracle.

TestArrayManipGreen pins correct behaviour.
TestArrayManipDefects1046 originally pinned D1-D3 as expectedFailure.
Step 1050 closed D1 and D3 in mr.py (fuzz1046 same script 126 -> 6)
and refuted D2 with documentation: a trailing singleton dimension
does not exist in MATLAB (size(reshape([1 2 3],1,3,1)) is [1 3]),
so that array is a row vector and squeeze leaves it a row.  All
three tests now pin the documented behaviour as green:
  D1 flip/fliplr/flipud/rot90 drop the logical class: values are
     correct but the result is double, where MATLAB preserves the
     input class (reshape/repmat/cat/circshift/transpose do
     preserve it here).  119/2,268 fuzz cases, every logical
     flip/rot90 case.
  D2 squeeze of a 1-by-n-by-1 array returns a 1-by-n row instead
     of the documented n-by-1 column (a lone remaining dimension
     becomes a column vector; squeeze of 1-by-1-by-n is correct).
     6/2,268 fuzz cases, all of them shape (1,n,1).
  D3 flip with a noninteger dimension (flip(A,1.5)) silently
     flips along dimension 1 instead of erroring.  1/1 such case.
"""
import unittest

import numpy as np

import mr


def val(src, name="y"):
    return mr.run_source(src).env[name]


def assert_arr(case, src, expected):
    got = np.asarray(val(src))
    exp = np.asarray(expected, dtype=float)
    case.assertEqual(got.shape, exp.shape, src)
    case.assertTrue(np.allclose(got.astype(float), exp, equal_nan=True), src)


class TestArrayManipGreen(unittest.TestCase):
    def test_reshape_columnwise_and_infer(self):
        assert_arr(self, "y=reshape([1 2 3 4],2,2)", [[1, 3], [2, 4]])
        assert_arr(self, "y=reshape([1 2 3 4 5 6],2,[])", [[1, 3, 5], [2, 4, 6]])
        assert_arr(self, "y=reshape([1 2 3 4],[],1)", [[1], [2], [3], [4]])

    def test_reshape_errors(self):
        for src in ["y=reshape([1 2 3],2,2)", "y=reshape([1 2 3 4],[],[])",
                    "y=reshape([1 2 3 4],-2,2)"]:
            with self.assertRaises(Exception, msg=src):
                val(src)

    def test_repmat(self):
        assert_arr(self, "y=repmat([1 2],2,1)", [[1, 2], [1, 2]])
        assert_arr(self, "y=repmat(7,[2 3])", [[7, 7, 7], [7, 7, 7]])
        got = np.asarray(val("y=repmat([1 2],0,3)"))
        self.assertEqual(got.shape, (0, 6))

    def test_flip_values(self):
        assert_arr(self, "y=flip([1 2;3 4])", [[3, 4], [1, 2]])
        assert_arr(self, "y=flip([1 2 3])", [[3, 2, 1]])
        assert_arr(self, "y=fliplr([1 2;3 4])", [[2, 1], [4, 3]])
        assert_arr(self, "y=flipud([1 2;3 4])", [[3, 4], [1, 2]])

    def test_rot90(self):
        assert_arr(self, "y=rot90([1 2;3 4])", [[2, 4], [1, 3]])
        assert_arr(self, "y=rot90([1 2;3 4],-1)", [[3, 1], [4, 2]])
        assert_arr(self, "y=rot90([1 2 3],2)", [[3, 2, 1]])

    def test_permute_ipermute(self):
        got = np.asarray(val("y=ipermute(permute(reshape(1:24,2,3,4),[3 1 2]),[3 1 2])"))
        exp = np.arange(1, 25).reshape((2, 3, 4), order="F")
        self.assertEqual(got.shape, exp.shape)
        self.assertTrue(np.allclose(got, exp))
        got = np.asarray(val("y=permute(reshape(1:24,2,3,4),[3 1 2])"))
        self.assertEqual(got.shape, (4, 2, 3))

    def test_squeeze_green(self):
        assert_arr(self, "y=squeeze(reshape([1 2 3],1,1,3))", [[1], [2], [3]])
        assert_arr(self, "y=squeeze([1 2 3])", [[1, 2, 3]])
        assert_arr(self, "y=squeeze(5)", [[5]])

    def test_cat(self):
        assert_arr(self, "y=[1 2;[3 4]]", [[1, 2], [3, 4]])
        assert_arr(self, "y=cat(2,[1;2],[])", [[1], [2]])
        got = np.asarray(val("y=cat(3,[1 2],[3 4])"))
        self.assertEqual(got.shape, (1, 2, 2))

    def test_transpose_complex(self):
        got = np.asarray(val("y=[1+2i 3;4 5]'"))
        self.assertTrue(np.allclose(got, [[1 - 2j, 4], [3, 5]]))
        got = np.asarray(val("y=[1+2i 3;4 5].'"))
        self.assertTrue(np.allclose(got, [[1 + 2j, 4], [3, 5]]))

    def test_diag(self):
        assert_arr(self, "y=diag([1 2 3],1)",
                   [[0, 1, 0, 0], [0, 0, 2, 0], [0, 0, 0, 3], [0, 0, 0, 0]])
        assert_arr(self, "y=diag([1 2 3;4 5 6],1)", [[2], [6]])
        got = np.asarray(val("y=diag([1 2;3 4],2)"))
        self.assertEqual(got.shape, (0, 1))

    def test_tril_triu(self):
        assert_arr(self, "y=tril([1 2;3 4],-1)", [[0, 0], [3, 0]])
        assert_arr(self, "y=triu([1 2;3 4],1)", [[0, 2], [0, 0]])

    def test_circshift(self):
        assert_arr(self, "y=circshift([1 2 3],1)", [[3, 1, 2]])
        assert_arr(self, "y=circshift([1 2;3 4],[1 -1])", [[4, 3], [2, 1]])

    def test_logical_preserved_elsewhere(self):
        for src in ["y=reshape(logical([1 0;0 1]),1,4)",
                    "y=circshift(logical([1 0;0 1]),[1 0])",
                    "y=cat(2,logical([1 0]),logical([0 1]))"]:
            self.assertEqual(np.asarray(val(src)).dtype, bool, src)


class TestArrayManipDefects1046(unittest.TestCase):
    def test_d1_flip_rot90_logical_class(self):
        for src in ["y=flip(logical([1 0;0 1]))", "y=fliplr(logical([1 0]))",
                    "y=flipud(logical([1;0]))", "y=rot90(logical([1 0;0 1]))"]:
            self.assertEqual(np.asarray(val(src)).dtype, bool, src)

    def test_d2_squeeze_1_n_1_is_row_documented(self):
        # Step 1050: refuted as a defect -- trailing singleton dims do
        # not exist, reshape([1 2 3],1,3,1) is a 1-by-3 row vector and
        # squeeze leaves row vectors unchanged (documented).
        got = np.asarray(val("y=squeeze(reshape([1 2 3],1,3,1))"))
        self.assertEqual(got.shape, (1, 3))

    def test_d3_flip_noninteger_dim_errors(self):
        with self.assertRaises(Exception):
            val("y=flip([1 2;3 4],1.5)")


if __name__ == "__main__":
    unittest.main()
