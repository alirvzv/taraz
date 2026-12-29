#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1035 guard (Lane 1, compatibility): the four indexing
defect classes fuzz step 1031 found (notes/fuzz/fuzz1031-fa.md),
closed in mr.py.  Witness: the untouched fuzz/fuzz1031.py went
from 156 mismatches / 2,302 cases to 0.  Oracle: documented
MATLAB semantics as recorded by the fuzz step (MathWorks Array
Indexing and find reference pages, read 2026-12-29).

  D1 scalar trailing-singleton subscripts: A(2,1,1) on a matrix
     reads A(2,1); assignment likewise, shared or not, and the
     slice form A(:,:,1) = M.  A(1,1,2) still errors on read
     and still grows on assignment.
  D2 empty logical selection keeps a vector's orientation:
     row in, 1x0 out; column and matrix stay 0x1.
  D3 find with several outputs keeps a row vector's
     orientation in every output, empty hits as 1x0; matrix
     and column inputs keep column outputs.
  D4 Inf index is EvalError, never a raw OverflowError, in
     scalar, vector and assignment forms; NaN likewise.
"""
import unittest

import numpy as np

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


def assert_arr(case, src, expected):
    got = np.asarray(val(src), dtype=float)
    exp = np.asarray(expected, dtype=float)
    case.assertEqual(got.shape, exp.shape, src)
    case.assertTrue(np.array_equal(got, exp), f"{src}: {got} != {exp}")


class TestTrailingSingleton1035(unittest.TestCase):
    def test_read(self):
        assert_arr(self, "A=[1 2;3 4]; x=A(2,1,1)", [[3]])
        assert_arr(self, "A=[1 2;3 4]; x=A(2,1,1,1)", [[3]])
        assert_arr(self, "A=[1 2;3 4]; x=A(end,end,end)", [[4]])
        assert_arr(self, "A=[1 2 3]; x=A(1,2,1)", [[2]])
        assert_arr(self, "A=reshape(1:8,2,2,2); x=A(2,1,2,1)",
                   [[6]])

    def test_assign(self):
        assert_arr(self, "A=[1 2;3 4]; A(2,1,1)=99; x=A",
                   [[1, 2], [99, 4]])
        # shared array: value semantics, B untouched
        assert_arr(self,
                   "A=[1 2;3 4]; B=A; A(2,1,1)=99; x=[A(2,1) B(2,1)]",
                   [[99, 3]])
        assert_arr(self, "A=[1 2;3 4]; A(:,:,1)=[9 8;7 6]; x=A",
                   [[9, 8], [7, 6]])
        assert_arr(self,
                   "A=[1 2;3 4]; B=A; A(:,:,1)=[9 8;7 6]; x=B",
                   [[1, 2], [3, 4]])

    def test_past_singleton_still_bounded(self):
        with self.assertRaises(mr.EvalError):
            val("A=[1 2;3 4]; x=A(1,1,2)")
        assert_arr(self, "A=[1 2;3 4]; A(1,1,2)=99; x=size(A)",
                   [[2, 2, 2]])


class TestLogicalEmptyOrientation1035(unittest.TestCase):
    def test_row(self):
        assert_arr(self, "A=[1 2 3]; x=size(A(A>10))", [[1, 0]])
        assert_arr(self, "A=[1 2 3]; x=size(A([false false false]))",
                   [[1, 0]])
        assert_arr(self, "A=zeros(1,0); x=size(A(A>0))", [[1, 0]])

    def test_column_and_matrix_stay_column(self):
        assert_arr(self, "A=[1;2;3]; x=size(A(A>10))", [[0, 1]])
        assert_arr(self, "A=[1 2;3 4]; x=size(A(A>10))", [[0, 1]])
        assert_arr(self, "A=[1 -2 3]; x=A(A>0)", [[1, 3]])


class TestFindMultiOutputOrientation1035(unittest.TestCase):
    def test_row(self):
        assert_arr(self,
                   "[r,c,v]=find([0 5 0 7]); x=[size(r) size(c) size(v)]",
                   [[1, 2, 1, 2, 1, 2]])
        assert_arr(self, "[r,c,v]=find([0 5 0 7]); x=[r c v]",
                   [[1, 1, 2, 4, 5, 7]])
        assert_arr(self, "[r,c]=find([0 0]); x=[size(r); size(c)]",
                   [[1, 0], [1, 0]])
        assert_arr(self, "[r,c]=find(zeros(1,0)); x=size(r)",
                   [[1, 0]])

    def test_matrix_and_column_stay_column(self):
        assert_arr(self, "[r,c,v]=find([0 5;0 7]); x=[r c v]",
                   [[1, 2, 5], [2, 2, 7]])
        assert_arr(self,
                   "[r,c]=find([0;5]); x=[size(r) size(c)]",
                   [[1, 1, 1, 1]])
        assert_arr(self, "[r,c]=find([0;0]); x=size(r)", [[0, 1]])


class TestInfIndex1035(unittest.TestCase):
    def test_inf_is_eval_error(self):
        for src in ("A=[1 2 3]; x=A(Inf)",
                    "A=[1 2 3]; x=A(-Inf)",
                    "A=[1 2 3]; x=A([1 Inf])",
                    "A=[1 2 3]; x=A(1,Inf)",
                    "A=[1 2;3 4]; x=A(Inf,1)",
                    "A=[1 2 3]; A(Inf)=9; x=A",
                    "A=[1 2 3]; x=A(NaN)"):
            with self.assertRaises(mr.EvalError, msg=src):
                val(src)


if __name__ == "__main__":
    unittest.main()
