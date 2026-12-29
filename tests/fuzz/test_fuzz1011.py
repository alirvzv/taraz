#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1011 guard: set operations unique/ismember/intersect/union/
setdiff/setxor with NaN/Inf/-0/strings/stability and
'stable'/'sorted'/'rows'.

Witness: fuzz/fuzz1011_setops.py (seed 10111011) -- 1,262 cases,
9,528 result elements, 22 mismatches, all in the catalogued defect
classes D1-D6 below.  Oracles: documented MATLAB semantics computed
independently in Python (NaN distinct in unique/union/setdiff/
setxor, never a member in ismember/intersect; Locb lowest index,
'legacy' highest; ia/ib/ic column vectors of first occurrences;
complex by magnitude then phase; a 'rows' row holding NaN is
distinct from every row) and GNU Octave 8.4.0 batch comparison
excluding the verified Octave/MATLAB divergences (Locb highest,
empty-operand orientation, representative-zero sign, empty index
shape, unique 'stable' ic empty, legacy).

TestSetOpsGreen pins correct behaviour.  TestSetOpsDefects1011
pinned D1-D6 as expectedFailure; step 1030 closed all six in
mr.py set-operation code (_set_options, _set_operand, _set_result
with the new _set_pack/_set_dtype helpers, _unique_builtin,
_set_binary_builtin, _ismember_builtin), so the pins now assert
the fixed behaviour:
  D1 cellstr result always a column; a row-vector cellstr input
     must give a row result (unique/union/intersect/setdiff/
     setxor).  _set_result hard-codes CellArray([[s] ...]).
  D2 setdiff orientation uses the both-row rule; MATLAB documents
     the A-row rule (setdiff([3 1 2],[2;9]) is a row).  The mr.py
     comment at ~line 25156 claims the opposite.
  D3 numeric class not preserved: unique(int8(...)) etc. return
     double instead of int8/single/uint8/int16.
  D4 sparse input rejected; MATLAB and Octave accept it.
  D5 option names are case-insensitive ('Stable' accepted);
     MATLAB and Octave raise.  _set_options lower-cases the flag.
  D6 legacy union sources common elements from A; pre-R2012b
     MATLAB (and Octave 'legacy') sources them from B:
     union([3 1 3],[2 1],'legacy') has ia=3, ib=[2 1].
"""
import math
import unittest

import numpy as np

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


class TestSetOpsGreen(unittest.TestCase):
    def assertMat(self, src, expected, name="x"):
        got = val(src, name)
        exp = np.array(expected, dtype=float)
        self.assertEqual(got.shape, exp.shape, src)
        self.assertTrue(np.array_equal(
            np.asarray(got, dtype=float), exp, equal_nan=True), src)

    def test_unique_sorted_stable_first_last(self):
        self.assertMat("[x,ia,ic]=unique([3 1 3 2])", [[1, 2, 3]])
        self.assertMat("[x,ia,ic]=unique([3 1 3 2])", [[2], [4], [1]], "ia")
        self.assertMat("[x,ia,ic]=unique([3 1 3 2])",
                       [[3], [1], [3], [2]], "ic")
        self.assertMat("[x,ia,ic]=unique([3;1;3;2],'stable')",
                       [[3], [1], [2]])
        self.assertMat("[x,ia]=unique([3 1 3],'last')", [[2], [3]], "ia")

    def test_unique_nan_inf_negzero(self):
        self.assertMat("x=unique([1 NaN NaN 2])",
                       [[1, 2, float("nan"), float("nan")]])
        self.assertMat("x=unique([NaN 1 NaN],'stable')",
                       [[float("nan"), 1, float("nan")]])
        self.assertMat("x=unique([Inf -Inf Inf])",
                       [[float("-inf"), float("inf")]])
        self.assertMat("x=unique([0 -0 1])", [[0, 1]])
        self.assertEqual(val("x=1./unique([-0 0])")[0, 0], float("-inf"))
        self.assertEqual(val("x=1./unique([0 -0])")[0, 0], float("inf"))
        self.assertMat(
            "x=unique([1 NaN NaN],'TreatMissingAsDistinct',false)",
            [[1, float("nan")]])

    def test_unique_rows_and_nan_rows(self):
        self.assertMat("[x,ia,ic]=unique([1 2;1 2;0 5],'rows')",
                       [[0, 5], [1, 2]])
        self.assertMat("[x,ia,ic]=unique([1 2;1 2;0 5],'rows','stable')",
                       [[1, 2], [0, 5]])
        self.assertMat("x=unique([1 NaN;1 NaN;1 2],'rows')",
                       [[1, 2], [1, float("nan")], [1, float("nan")]])
        self.assertMat("x=unique([3 1 3],'rows')", [[3, 1, 3]])

    def test_unique_complex_magnitude_phase(self):
        got = val("x=unique([1+10i 2 0-5i 1+10i])")
        self.assertEqual(got.shape, (1, 3))
        self.assertEqual(list(got[0]), [2 + 0j, -5j, 1 + 10j])

    def test_ismember_lowest_locb_and_nan(self):
        self.assertMat("[x,loc]=ismember([2 2 5],[5 2 2])",
                       [[2, 2, 1]], "loc")
        self.assertMat("[x,loc]=ismember([2 2],[2 2 2],'legacy')",
                       [[3, 3]], "loc")
        got = val("x=ismember([1 NaN Inf -0],[NaN Inf 0])")
        self.assertEqual(list(got[0]), [False, False, True, True])
        self.assertMat("[x,loc]=ismember([1 2;3 4],[3 4;1 2],'rows')",
                       [[2], [1]], "loc")
        got = val("x=ismember([1 NaN],[1 NaN],'rows')")
        self.assertEqual(list(got[:, 0]), [False])

    def test_binary_ops_sorted_stable(self):
        self.assertMat("[x,ia,ib]=intersect([3 1 2 3],[2 3 3])",
                       [[2, 3]])
        self.assertMat("[x,ia,ib]=intersect([3 1 2],[2 3],'stable')",
                       [[3, 2]])
        self.assertMat("[x,ia,ib]=union([5 7 1],[3 1 1])",
                       [[1, 3, 5, 7]])
        self.assertMat("[x,ia,ib]=union([5 7 1],[3 1 1])",
                       [[3], [1], [2]], "ia")
        self.assertMat("[x,ia,ib]=union([5 7 1],[3 1 1],'stable')",
                       [[5, 7, 1, 3]])
        self.assertMat("[x,ia]=setdiff([3 1 2 1],[2],'stable')",
                       [[3, 1]])
        self.assertMat("[x,ia,ib]=setxor([3 1 2],[2 4])", [[1, 3, 4]])
        self.assertMat("[x,ia,ib]=setxor([3 1 2],[2 4],'stable')",
                       [[3, 1, 4]])

    def test_binary_nan_semantics(self):
        self.assertMat("x=intersect([1 NaN],[NaN 1])", [[1]])
        self.assertMat("x=union([1 NaN],[NaN 2])",
                       [[1, 2, float("nan"), float("nan")]])
        self.assertMat("x=setdiff([1 NaN 2],[NaN])",
                       [[1, 2, float("nan")]])
        self.assertMat("x=setxor([1 NaN],[NaN 2])",
                       [[1, 2, float("nan"), float("nan")]])

    def test_binary_rows(self):
        self.assertMat("[x,ia,ib]=union([1 2;3 4],[3 4;5 6],'rows')",
                       [[1, 2], [3, 4], [5, 6]])
        self.assertMat("[x,ia]=setdiff([1 2;3 4;1 2],[3 4],'rows')",
                       [[1, 2]])
        self.assertMat("[x,ia,ib]=setxor([1 2;3 4],[3 4;5 6],'rows')",
                       [[1, 2], [5, 6]])
        self.assertMat("[x,ia,ib]=intersect([1 2;3 4],[3 4;5 6],'rows')",
                       [[3, 4]])

    def test_orientation_and_empty(self):
        self.assertMat("x=unique([3;1;3])", [[1], [3]])
        self.assertMat("x=union([],[2 1])", [[1], [2]])
        self.assertMat("x=size(unique(zeros(1,0)))", [[1, 0]])
        self.assertMat("x=size(union([],[]))", [[0, 0]])
        self.assertMat("x=size(intersect([1 2],[]))", [[0, 1]])
        self.assertMat("x=size(setxor([1 2],[]))", [[2, 1]])

    def test_char_string_cellstr_column(self):
        self.assertEqual(val("x=unique('banana')"), "abn")
        self.assertEqual(val("x=intersect('abc','bc')"), "bc")
        self.assertTrue(bool(val(
            "x=isequal(unique([\"b\",\"a\",\"b\"]),[\"a\",\"b\"])")[0, 0]))
        self.assertTrue(bool(val(
            "x=isequal(unique({'b';'a';'b'}),{'a';'b'})")[0, 0]))
        self.assertMat("x=size(unique([\"b\";\"a\";\"b\"]))", [[2, 1]])

    def test_legacy_unique_intersect_setdiff(self):
        self.assertMat("[x,ia,ic]=unique([3 1 3 1],'legacy')",
                       [[4, 3]], "ia")
        self.assertMat("[x,ia,ib]=intersect([3 1 3],[3 3 1],'legacy')",
                       [[2, 3]], "ia")
        self.assertMat("[x,ia]=setdiff([3 1 3 2],[1],'legacy')",
                       [[4, 3]], "ia")

    def test_errors_raise(self):
        for src in ("x=unique([2 1],'bogus')",
                    "x=unique([2 1],'stable','sorted')",
                    "x=ismember({'a'},{'a'},'rows')",
                    "x=intersect([1 2],[2],'rows')",
                    "x=ismember(1,{'a'})"):
            with self.assertRaises(Exception, msg=src):
                val(src)


class TestSetOpsDefects1011(unittest.TestCase):
    def test_d1_cellstr_row_orientation(self):
        self.assertMatSize("x=unique({'b','a','b'})", (1, 2))
        self.assertMatSize("x=union({'b','a'},{'c','a'})", (1, 3))
        self.assertMatSize("x=intersect({'b','a','c'},{'a','c'})", (1, 2))
        self.assertMatSize("x=setdiff({'b','a','c'},{'a'})", (1, 2))
        self.assertMatSize("x=setxor({'b','a'},{'a','c'})", (1, 2))

    def assertMatSize(self, src, shape):
        got = val(src + "; x=size(x);")
        self.assertEqual(tuple(int(v) for v in got.flatten()), shape, src)

    def test_d2_setdiff_a_row_rule(self):
        got = val("x=setdiff([3 1 2],[2;9])")
        self.assertEqual(got.shape, (1, 2))
        got = val("x=setdiff([1 2],[])")
        self.assertEqual(got.shape, (1, 2))

    def test_d3_class_preserved(self):
        self.assertEqual(val("x=class(unique(int8([2 1 2])))"), "int8")
        self.assertEqual(val("x=class(unique(single([2 1])))"), "single")
        self.assertEqual(
            val("x=class(union(single([1]),single([2])))"), "single")
        self.assertEqual(
            val("x=class(setdiff(int16([1 2]),int16([2])))"), "int16")

    def test_d4_sparse_accepted(self):
        got = val("x=unique(sparse([2 1 2]))")
        self.assertEqual(list(np.asarray(got, dtype=float).flatten()),
                         [1.0, 2.0])

    def test_d5_option_case_sensitive(self):
        with self.assertRaises(Exception):
            val("x=unique([2 1],'Stable')")

    def test_d6_legacy_union_sources_from_b(self):
        ia = val("[x,ia,ib]=union([3 1 3],[2 1],'legacy')", "ia")
        ib = val("[x,ia,ib]=union([3 1 3],[2 1],'legacy')", "ib")
        self.assertEqual(list(np.asarray(ia, dtype=float).flatten()),
                         [3.0])
        self.assertEqual(list(np.asarray(ib, dtype=float).flatten()),
                         [2.0, 1.0])


if __name__ == "__main__":
    unittest.main()
