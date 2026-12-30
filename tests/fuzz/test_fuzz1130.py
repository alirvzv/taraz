#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1130 guard: categorical family, first dedicated fuzz pass
since the combined table+categorical pass at step 358.

Witness: fuzz/fuzz1130.py (seed 11301130) -- 13,438 cases, 49,009
compared elements, 3,060 mismatches in 17 defect classes D01-D17;
everything else 0 mismatches, including construction (sorted unique,
valueset order, numeric/logical/trimmed input, duplicate catnames
merging, NaN undefined), categories/double/string/cellstr,
isundefined/ismissing, equality and ismember/iscategory, sort and
unique (undefined distinct, category order), findgroups/groupcounts
(undefined forms its own group), addcats Before/After, removecats,
renamecats, mergecats, reordercats, setcats, ordinal relational
operators, matrix countcats per column and by dim, indexing,
transpose, reshape, discretize 'categorical', protected assignment
and concatenation errors, and nominal relational-operator errors.
Oracle: independent hand model in the fuzz script implementing
documented MATLAB semantics read live this run from MathWorks
(categorical, addcats, renamecats, mergecats, mode, fillmissing,
summary, isequaln, ge pages and the R2024a/R2024b release notes).
Not asserted: display formatting, exact error text, histogram/bar/
pie graphics, pattern matching, tall arrays.

TestCategoricalGreen1130 pins correct behaviour.
TestCategoricalDefects1130 pinned D01-D17 as expectedFailure
until step 1134 closed all 17 (witness 3,060 -> 0 mismatches,
same unchanged fuzz script); the pins are removed and the
classes below now pass as ordinary tests:
  D01 countcats row vector returns column counts (120).
  D02 mode unsupported on categorical (228).
  D03 median unsupported on ordinal categorical (120).
  D04 fillmissing unsupported on categorical (360).
  D05 histcounts rejects categorical (100).
  D06 crosstab rejects categorical (100).
  D07 times (.*) Cartesian product missing (100).
  D08 unprotected concatenation does not merge category sets (360).
  D09 growth-by-assignment gap is 0.0, not <undefined> (160).
  D10 isequal treats undefined as equal; ordinal isequal ignores
      category order (122).
  D11 ordinal == across different category order does not error (60).
  D12 flip/fliplr/flipud/circshift/cat(3)/squeeze shape (480,
      heaviest).
  D13 summary Counts wrong for a row vector (80).
  D14 categories(A,'string'/'categorical') form missing (80).
  D15 empty char '' is a category, not <undefined> (120).
  D16 min/max ignore ordinal category order (alphabetical) and do
      not error on nominal arrays (469).
  D17 logical indexing of a row categorical returns a column (1).
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


class TestCategoricalGreen1130(unittest.TestCase):
    def test_construct_compare_sort(self):
        self.assertEqual(
            val("c=categorical({'b','a','b','x'},{'a','b'});"
                " y=categories(c);"), [["a"], ["b"]])
        self.assertEqual(
            val("c=categorical({'b','a','b','x'},{'a','b'});"
                " y=string(sort(c));"), [["a", "b", "b", None]])
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','x'},{'a','b'}); y=c==c;"),
            [[True, False]]))
        self.assertEqual(
            val("c=categorical([2 1 2],[1 2 3],{'lo','mid','hi'});"
                " y=string(c);"), [["mid", "lo", "mid"]])

    def test_edit_and_ordinal(self):
        self.assertEqual(
            val("c=categorical({'b','a'}); c=addcats(c,'z','After','a');"
                " y=categories(c);"), [["a"], ["z"], ["b"]])
        self.assertEqual(
            val("c=categorical({'b','a','c'});"
                " c=mergecats(c,{'a','b'},'ab'); y=categories(c);"),
            [["ab"], ["c"]])
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','a'},{'a','b'},'Ordinal',true);"
                " y=c>='a';"), [[True, True]]))
        with self.assertRaises(Exception):
            mr.run_source("c=categorical({'b','a'}); y=c<'b';")

    def test_group_and_matrix(self):
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','a','b','x'},{'a','b'});"
                " y=groupcounts(c);"), [[1.0], [2.0], [1.0]]))
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','a';'a','b'}); y=countcats(c);"),
            [[1.0, 1.0], [1.0, 1.0]]))
        self.assertEqual(
            val("y=string(discretize([1 5 9],[0 4 8 12],'categorical'));"),
            [["[0, 4)", "[4, 8)", "[8, 12]"]])


class TestCategoricalDefects1130(unittest.TestCase):
    def test_d01_countcats_row_orientation(self):
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','a','b'}); y=countcats(c);"),
            [[1.0, 2.0]]))

    def test_d02_mode(self):
        self.assertEqual(
            val("c=categorical({'b','a','b'}); y=string(mode(c));"),
            [["b"]])

    def test_d03_median_ordinal(self):
        self.assertEqual(
            val("c=categorical({'b','a','b'},{'a','b'},'Ordinal',true);"
                " y=string(median(c));"), [["b"]])

    def test_d04_fillmissing(self):
        self.assertEqual(
            val("c=categorical({'b','x','a'},{'a','b'});"
                " y=string(fillmissing(c,'previous'));"),
            [["b", "b", "a"]])

    def test_d05_histcounts(self):
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','a','b'}); y=histcounts(c);"),
            [[1.0, 2.0]]))

    def test_d06_crosstab(self):
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','a','b'});"
                " d=categorical({'x','x','y'}); y=crosstab(c,d);"),
            [[1.0, 0.0], [1.0, 1.0]]))

    def test_d07_times(self):
        self.assertEqual(
            val("c=categorical({'b','a'}); d=categorical({'x','y'});"
                " y=string(c.*d);"), [["b x", "a y"]])

    def test_d08_concat_merges_categories(self):
        self.assertEqual(
            val("c=categorical({'b','a'}); d=categorical({'a','c'});"
                " e=[c d]; y=categories(e);"),
            [["a"], ["b"], ["c"]])

    def test_d09_growth_gap_undefined(self):
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','a'}); c(4)='a'; y=isundefined(c);"),
            [[False, False, True, False]]))

    def test_d10_isequal_undefined(self):
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','x'},{'a','b'}); y=isequal(c,c);"),
            [[False]]))

    def test_d11_ordinal_eq_category_order(self):
        with self.assertRaises(Exception):
            mr.run_source(
                "c=categorical({'b','a'},{'a','b'},'Ordinal',true);"
                " d=categorical({'a','b'},{'b','a'},'Ordinal',true);"
                " y=c==d;")

    def test_d12_array_manipulation(self):
        self.assertEqual(
            val("c=categorical({'b','a','c'}); y=string(flip(c));"),
            [["c", "a", "b"]])
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','a'}); y=size(squeeze(c));"),
            [[1.0, 2.0]]))

    def test_d13_summary_row_counts(self):
        self.assertTrue(np.array_equal(
            val("c=categorical({'b','a','b'}); s=summary(c);"
                " y=s.Counts;"), [[1.0, 2.0]]))

    def test_d14_categories_type_form(self):
        self.assertEqual(
            val("c=categorical({'b','a'}); y=categories(c,'string');"),
            [["a"], ["b"]])

    def test_d15_empty_char_undefined(self):
        self.assertTrue(np.array_equal(
            val("c=categorical({'b',''}); y=isundefined(c);"),
            [[False, True]]))

    def test_d16_minmax_ordinal_order(self):
        self.assertEqual(
            val("c=categorical({'b','a'},{'b','a'},'Ordinal',true);"
                " y=string(min(c));"), [["b"]])
        with self.assertRaises(Exception):
            mr.run_source("c=categorical({'b','a'}); y=min(c);")

    def test_d17_logical_index_orientation(self):
        self.assertEqual(
            val("c=categorical({'b','a','b'}); y=string(c(c=='b'));"),
            [["b", "b"]])


if __name__ == "__main__":
    unittest.main()
