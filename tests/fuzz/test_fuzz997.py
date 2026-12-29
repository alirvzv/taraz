#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 997 guard: deletion with [].

Witness: fuzz/fuzz997.py (seed 997997) -- 274 cases, 1,244
result elements, 8 mismatches, all in the catalogued core
defect classes D1-D4 below.  Oracle: GNU Octave 8.4.0 for
dimension deletion, char deletion, empty shapes and short
logical masks; documented MATLAB semantics computed
independently in Python for linear deletion (row reshape;
Octave reshapes to a column, a known divergence).

TestDeletionGreen pins correct behaviour.  TestCoreDefects997
pinned D1-D4 as expectedFailure until lane 1 patched mr.py
(compat note notes/compat/compat1004-fa.md); they are plain
tests now:
  D1 char deletion t([2 4])=[] (mr.py str branch, ~line 16254).
  D2 empty shape 0x0 instead of 1x0/0x1 after deleting all of
     a vector/cell/struct array (mr.py _exec_numeric_delete
     ~line 16433 and the cell/struct paths).
  D3 short logical mask rejected instead of false-padded
     (mr.py _index_lists ~line 14505).
  D4 all-false logical deletion reshapes to a row (Octave and
     MATLAB before R2026b keep the shape; R2026b reshapes).
"""
import unittest

import numpy as np

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


class TestDeletionGreen(unittest.TestCase):
    def assertMat(self, src, expected):
        got = val(src)
        exp = np.asarray(expected, dtype=float)
        self.assertEqual(np.shape(got), exp.shape, src)
        self.assertTrue(np.array_equal(np.asarray(got, dtype=float),
                                       exp), src)

    def test_multi_column(self):
        self.assertMat(
            "A=[1 2 3;4 5 6;7 8 9]; A(:,[1 3])=[]; x=A;",
            [[2], [5], [8]])

    def test_multi_row(self):
        self.assertMat(
            "A=[1 2 3;4 5 6;7 8 9]; A([1 3],:)=[]; x=A;",
            [[4, 5, 6]])

    def test_linear_row_reshape(self):
        self.assertMat(
            "A=reshape(1:12,3,4); A([2 5 11])=[]; x=A;",
            [[1, 3, 4, 6, 7, 8, 9, 10, 12]])

    def test_column_vector_stays_column(self):
        self.assertMat("A=[1;2;3;4]; A(2)=[]; x=A;", [[1], [3], [4]])

    def test_unsorted_duplicates(self):
        self.assertMat(
            "A=[1 2 3;4 5 6;7 8 9]; A(:,[3 1 3])=[]; x=A;",
            [[2], [5], [8]])

    def test_end_index(self):
        self.assertMat("A=[1 2 3;4 5 6]; A(:,[1 end])=[]; x=A;",
                       [[2], [5]])
        self.assertMat("A=[1 2 3 4 5]; A(end-1:end)=[]; x=A;",
                       [[1, 2, 3]])

    def test_logical_masks(self):
        self.assertMat(
            "A=[1 2 3;4 5 6]; A(:,logical([1 0 1]))=[]; x=A;",
            [[2], [5]])
        self.assertMat("A=[1 2 3 4]; A(A>2)=[]; x=A;", [[1, 2]])

    def test_3d_slice(self):
        self.assertMat(
            "A=reshape(1:24,2,3,4); A(:,:,[1 3])=[]; x=size(A);",
            [[2, 3, 2]])

    def test_growth_after_deletion(self):
        self.assertMat(
            "A=[1 2 3;4 5 6]; A(:,2)=[]; A(:,3)=[7;8]; x=A;",
            [[1, 3, 7], [4, 6, 8]])

    def test_cell_and_struct(self):
        self.assertMat("C={1,'a',3;4,'b',6}; C(:,[1 3])=[]; x=size(C);",
                       [[2, 1]])
        self.assertMat(
            "s(1).a=1; s(2).a=2; s(3).a=3; s([1 3])=[]; x=size(s);",
            [[1, 1]])

    def test_errors(self):
        for src in ("A=[1 2;3 4]; A(1,1)=[]; x=A;",
                    "A=[1 2 3;4 5 6]; A(1,[1 2])=[]; x=A;",
                    "A=[1 2 3;4 5 6]; A(:,4)=[]; x=A;",
                    "A=[1 2 3]; A(0)=[]; x=A;"):
            with self.assertRaises(Exception, msg=src):
                val(src)


class TestCoreDefects997(unittest.TestCase):
    def test_d1_char_deletion(self):
        self.assertEqual(val("t='abcdef'; t([2 4])=[]; x=t;"), "acef")
        self.assertEqual(val("t='abcdef'; t(:)=[]; x=t;"), "")
        self.assertEqual(val("t='abcdef'; t(1,[2 4])=[]; x=t;"),
                         "acef")
        self.assertEqual(
            val("s.t='abcdef'; s.t([2 4])=[]; x=s.t;"), "acef")

    def test_d2_empty_shape_row(self):
        self.assertMatSize("A=[1 2]; A([1 2])=[]; x=size(A);", (1, 0))
        self.assertMatSize("A=5; A(1)=[]; x=size(A);", (1, 0))

    def test_d2_empty_shape_col(self):
        self.assertMatSize("A=[1;2]; A([1 2])=[]; x=size(A);", (0, 1))

    def test_d2_empty_shape_containers(self):
        self.assertMatSize("C={1,2}; C([1 2])=[]; x=size(C);", (1, 0))
        self.assertMatSize("C={1;2}; C([1 2])=[]; x=size(C);", (0, 1))
        self.assertMatSize(
            "s(1).a=1; s(2).a=2; s([1 2])=[]; x=size(s);", (1, 0))
        self.assertMatSize(
            "s(1,1).a=1; s(2,1).a=2; s([1 2])=[]; x=size(s);",
            (0, 1))
        self.assertMatSize(
            "C={1,2;3,4}; C([1 2],:)=[]; x=size(C);", (0, 2))

    def test_d3_short_mask(self):
        got = val("A=[1 2 3]; A([true false])=[]; x=A;")
        self.assertTrue(np.array_equal(got, np.array([[2.0, 3.0]])))
        got = val("A=[1 2 3;4 5 6]; A(:,[true false])=[]; x=A;")
        self.assertTrue(np.array_equal(
            got, np.array([[2.0, 3.0], [5.0, 6.0]])))
        with self.assertRaises(Exception):
            val("A=[1 2 3]; A([false false false true])=[]; x=A;")

    def test_d4_all_false_mask_keeps_shape(self):
        self.assertMatSize("A=[1 2 3;4 5 6]; A(A<0)=[]; x=size(A);",
                           (2, 3))
        self.assertMatSize("A=[1 2 3;4 5 6]; A([])=[]; x=size(A);",
                           (2, 3))

    def assertMatSize(self, src, shape):
        got = val(src)
        self.assertEqual(tuple(int(v) for v in np.asarray(got).ravel()),
                         shape, src)


if __name__ == "__main__":
    unittest.main()
