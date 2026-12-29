#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1031 guard: indexing family (Lane 2).

Witness: fuzz/fuzz1031.py (seed 10311031) -- 2,302 cases, 156
mismatches, all in the four defect classes D1-D4 below; the rest of
the family (find single-output + k/'first'/'last', find [row,col,v]
on matrices/columns/3-D, nonzeros, ind2sub/sub2ind incl. extra
outputs and scalar broadcast, linear/subscript/logical indexing,
colon/end, subscript folding, trailing-slice forms, indexed
assignment and growth, documented errors) had 0 mismatches.
Oracle: documented MATLAB semantics from the MathWorks Array
Indexing and find/ind2sub/sub2ind reference pages (read 2026-12-29)
computed independently in Python/NumPy, column-major.  Octave is not
on this machine (`which octave` empty, 2026-12-29), so no Octave
oracle.

TestIndexingGreen pins correct behaviour.  TestIndexingDefects1031
pins D1-D4 as expectedFailure; lane 2 may not patch product code:
  D1 scalar trailing-singleton subscripts error: A=[1 2;3 4];
     A(2,1,1) errors although trailing dimensions are singleton and
     MATLAB returns 3 (A(:,:,1) and A(1:2,1:2,1) work); assignment
     A(2,1,1)=99 likewise.  90/90 checks.
  D2 logical indexing of a row vector with an all-false mask returns
     0x1 instead of the documented orientation-preserving 1x0:
     A=[1 2 3]; size(A(A>10)) is [0 1], MATLAB [1 0] (nonempty row
     masks and single-output find already preserve orientation).
     26/26 checks.
  D3 find with multiple outputs on a row vector returns column
     vectors instead of row vectors: [r,c,v]=find([0 5 0 7]) gives
     2x1 outputs, MATLAB gives 1x2 (vector orientation is preserved
     for every find output; single-output find already does).
     39/39 checks.
  D4 Inf index leaks a raw Python OverflowError instead of
     EvalError: A=[1 2 3]; A(Inf).  1/1 check.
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


class TestIndexingGreen(unittest.TestCase):
    def test_find(self):
        assert_arr(self, "x=find([0 5 0 7])", [[2, 4]])
        assert_arr(self, "x=find([0 5;0 7])", [[3], [4]])
        assert_arr(self, "x=find([0 5 0 7],1,'last')", [[4]])
        assert_arr(self, "x=find([0 0])", [[]])
        assert_arr(self, "[r,c,v]=find([0 5;0 7]); x=[r c v]",
                   [[1, 2, 5], [2, 2, 7]])
        assert_arr(self, "x=nonzeros([0 5 0 7])", [[5], [7]])

    def test_ind2sub_sub2ind(self):
        assert_arr(self, "[i,j]=ind2sub([3 4],7); x=[i j]", [[1, 3]])
        assert_arr(self, "[i,j,k]=ind2sub([3 4],7); x=[i j k]", [[1, 3, 1]])
        assert_arr(self, "x=sub2ind([3 4],2,3)", [[8]])
        assert_arr(self, "x=sub2ind([3 4],[1 3],2)", [[4, 6]])

    def test_linear_and_subscript(self):
        assert_arr(self, "A=[10 20 30;40 50 60]; x=A([4 1])", [[50, 10]])
        assert_arr(self, "A=[5 6 7]; x=A([2;1])", [[6, 5]])
        assert_arr(self, "A=[5;6;7]; x=A([2 1])", [[6], [5]])
        assert_arr(self, "A=[1 2;3 4]; x=A(:)", [[1], [3], [2], [4]])
        assert_arr(self, "A=[1 2;3 4]; x=A(end:-1:1,end:-1:1)",
                   [[4, 3], [2, 1]])
        assert_arr(self, "A=[1 2;3 4]; x=A(:,:,1)", [[1, 2], [3, 4]])
        assert_arr(self, "A=reshape(1:24,2,3,4); x=A(1,:)",
                   [[1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23]])

    def test_logical(self):
        assert_arr(self, "A=[1 -2 3]; x=A(A>0)", [[1, 3]])
        assert_arr(self, "A=[1 2;3 4]; x=A(A>2)", [[3], [4]])
        assert_arr(self, "A=[1 2;3 4]; x=A([true],:)", [[1, 2]])
        assert_arr(self, "A=[1 2;3 4]; x=A([true false])", [[1]])

    def test_assignment_growth(self):
        assert_arr(self, "A=[1 2 3]; A(end+1)=9; x=A", [[1, 2, 3, 9]])
        assert_arr(self, "A=[1 2;3 4]; A(6)=9; x=A",
                   [[1, 2, 0], [3, 4, 9]])
        assert_arr(self, "A=[1;2;3]; A(5)=9; x=A",
                   [[1], [2], [3], [0], [9]])
        assert_arr(self, "A=[1 2;3 4]; A(:)=[9 8 7 6]; x=A",
                   [[9, 7], [8, 6]])
        assert_arr(self, "A=[1 2 3]; A([2 2])=[7 8]; x=A", [[1, 8, 3]])
        assert_arr(self, "C={10 20}; C{4}=9; x=[C{1} isempty(C{3}) C{4}]",
                   [[10, 1, 9]])

    def test_errors(self):
        for src in ("A=[1 2;3 4]; x=A(0)", "A=[1 2;3 4]; x=A(5)",
                    "A=[1 2 3]; x=A(NaN)",
                    "A=[1 2 3]; x=A([true false false true])",
                    "x=find([1 2],1,'middle')",
                    "[i,j]=ind2sub([3 4],13)", "x=sub2ind([3 4],4,1)"):
            with self.assertRaises(mr.EvalError, msg=src):
                val(src)


class TestIndexingDefects1031(unittest.TestCase):
    @unittest.expectedFailure
    def test_d1_trailing_scalar_read(self):
        assert_arr(self, "A=[1 2;3 4]; x=A(2,1,1)", [[3]])
        assert_arr(self, "A=[1 2;3 4]; x=A(2,1,1,1)", [[3]])
        assert_arr(self, "A=[1 2;3 4]; x=A(end,end,end)", [[4]])

    @unittest.expectedFailure
    def test_d1_trailing_scalar_assign(self):
        assert_arr(self, "A=[1 2;3 4]; A(2,1,1)=99; x=A(2,1)", [[99]])

    @unittest.expectedFailure
    def test_d2_logical_empty_orientation(self):
        assert_arr(self, "A=[1 2 3]; x=size(A(A>10))", [[1, 0]])
        assert_arr(self, "A=[1 2 3]; x=size(A([false false false]))",
                   [[1, 0]])

    @unittest.expectedFailure
    def test_d3_find_multioutput_orientation(self):
        assert_arr(self, "[r,c,v]=find([0 5 0 7]); x=[size(r) size(c) size(v)]",
                   [[1, 2, 1, 2, 1, 2]])
        assert_arr(self, "[r,c]=find([0 0]); x=size(r)", [[1, 0]])

    @unittest.expectedFailure
    def test_d4_inf_index_raw_leak(self):
        with self.assertRaises(mr.EvalError):
            val("A=[1 2 3]; x=A(Inf)")


if __name__ == "__main__":
    unittest.main()
