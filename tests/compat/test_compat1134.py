#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1134 guard: categorical defect classes D01-D17 of
fuzz1130 closed (Lane 1 compatibility).

Witness: fuzz/fuzz1130.py (seed 11301130) unchanged --
13,438 cases, 49,009 elements, mismatches 3,060 -> 0.
Oracle: hand computation and documented MATLAB semantics
(MathWorks categorical/countcats/mode/median/fillmissing/
histcounts/crosstab/times/summary/categories/min/max pages):
row vector counts into a row, mode ties to the earliest
category and ignores undefined, ordinal median (even count:
ceiling of the mean rank), fillmissing constant/previous/
next/nearest, histcounts per category in category order,
crosstab over full category sets with missing pairs dropped,
times as the left-outer Cartesian product of categories,
unprotected concatenation merges categories while protected
concatenation errors, growth gaps are <undefined>, isequal
treats undefined as unequal and isequaln as equal, ordinal
comparisons require identical categories in the same order,
array manipulation acts as on any array, summary Counts
follow the input orientation, categories(A,'string'/
'categorical') output-type form (R2024a), empty text is
undefined and never a category, min/max are ordinal only and
rank by category order, logical indexing keeps the vector's
own orientation.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def num(src, var="y"):
    return np.asarray(val(src, var), dtype=float).tolist()


def names(src, var="y"):
    return val(src, var)


class Compat1134(unittest.TestCase):
    def test_d01_countcats_orientation(self):
        src = "c=categorical({'b','a','b'}); "
        self.assertEqual(num(src + "y=countcats(c);"), [[1, 2]])
        self.assertEqual(num(src + "y=countcats(c');"),
                         [[1], [2]])
        self.assertEqual(
            num("c=categorical({'b'}); y=countcats(c);"), [[1]])
        self.assertEqual(
            num("c=categorical({'b'}); y=countcats(c');"), [[1]])

    def test_d02_mode(self):
        self.assertEqual(
            names("c=categorical({'b','a','b'});"
                  " y=string(mode(c));"), [["b"]])
        self.assertEqual(
            num("c=categorical({'b','a','b'});"
                " [m,f]=mode(c); y=f;"), [[2]])
        # tie goes to the earliest category, undefined ignored
        self.assertEqual(
            names("c=categorical({'b','a','x'},{'a','b'});"
                  " y=string(mode(c));"), [["a"]])

    def test_d03_median_ordinal(self):
        src = ("c=categorical({'b','a','b'},{'a','b'},"
               "'Ordinal',true); ")
        self.assertEqual(names(src + "y=string(median(c));"),
                         [["b"]])
        # even count: ceiling of the mean rank
        self.assertEqual(
            names("c=categorical({'a','b'},{'a','b','c'},"
                  "'Ordinal',true); y=string(median(c));"),
            [["b"]])
        with self.assertRaises(Exception):
            mr.run_source(
                "c=categorical({'a','b'}); y=median(c);")

    def test_d04_fillmissing(self):
        self.assertEqual(
            names("c=categorical({'b','x','a'},{'a','b'});"
                  " y=string(fillmissing(c,'previous'));"),
            [["b", "b", "a"]])
        self.assertEqual(
            names("c=categorical({'x','b','x','a'},{'a','b'});"
                  " y=string(fillmissing(c,'next'));"),
            [["b", "b", "a", "a"]])
        self.assertEqual(
            names("c=categorical({'b','x','b'},{'a','b'});"
                  " y=string(fillmissing(c,'constant','a'));"),
            [["b", "a", "b"]])
        self.assertEqual(
            names("c=categorical({'x','b','x','x','a'},"
                  "{'a','b'});"
                  " y=string(fillmissing(c,'nearest'));"),
            [["b", "b", "b", "a", "a"]])

    def test_d05_histcounts(self):
        self.assertEqual(
            num("c=categorical({'b','a','b'});"
                " y=histcounts(c);"), [[1, 2]])
        self.assertEqual(
            names("c=categorical({'b','a','b'});"
                  " [n,cats]=histcounts(c); y=cats;"),
            [["a", "b"]])
        self.assertEqual(
            num("c=categorical({'b','a','b'});"
                " y=histcounts(c,{'b'});"), [[2]])

    def test_d06_crosstab(self):
        self.assertEqual(
            num("c=categorical({'b','a','b'});"
                " d=categorical({'x','x','y'});"
                " y=crosstab(c,d);"),
            [[1, 0], [1, 1]])
        # unused category keeps its zero row
        self.assertEqual(
            num("c=categorical({'b','b'},{'a','b','c'});"
                " d=categorical({'x','y'}); y=crosstab(c,d);"),
            [[0, 0], [1, 1], [0, 0]])

    def test_d07_times(self):
        self.assertEqual(
            names("c=categorical({'b','a'},{'b','a'});"
                  " d=categorical({'y','x'},{'y','x'});"
                  " e=c.*d; y=categories(e);"),
            [["b y"], ["b x"], ["a y"], ["a x"]])
        self.assertEqual(
            names("c=categorical({'b','a'});"
                  " d=categorical({'x','y'});"
                  " y=string(c.*d);"), [["b x", "a y"]])

    def test_d08_concat_merge(self):
        self.assertEqual(
            names("c=categorical({'b','a'});"
                  " d=categorical({'a','c'}); e=[c d];"
                  " y=categories(e);"),
            [["a"], ["b"], ["c"]])
        with self.assertRaises(Exception):
            mr.run_source(
                "c=categorical({'b','a'},{'a','b'},"
                "'Ordinal',true);"
                " d=categorical({'a','c'},{'a','c'},"
                "'Ordinal',true); e=[c d];")

    def test_d09_growth_gap_undefined(self):
        self.assertEqual(
            val("c=categorical({'b','a'}); c(4)='a';"
                " y=isundefined(c);").tolist(),
            [[False, False, True, False]])

    def test_d10_isequal(self):
        src = "c=categorical({'b','x'},{'a','b'}); "
        self.assertEqual(num(src + "y=isequal(c,c);"), [[0]])
        self.assertEqual(num(src + "y=isequaln(c,c);"), [[1]])
        self.assertEqual(
            num("c=categorical({'b','a'},{'a','b'},"
                "'Ordinal',true);"
                " d=categorical({'b','a'},{'b','a'},"
                "'Ordinal',true); y=isequal(c,d);"), [[0]])

    def test_d11_ordinal_comparison_error(self):
        with self.assertRaises(Exception):
            mr.run_source(
                "c=categorical({'b','a'},{'a','b'},"
                "'Ordinal',true);"
                " d=categorical({'a','b'},{'b','a'},"
                "'Ordinal',true); y=c==d;")
        self.assertEqual(
            val("c=categorical({'b','a'});"
                " y=c=='b';").tolist(), [[True, False]])

    def test_d12_array_manipulation(self):
        src = "c=categorical({'b','a','c','d'}); "
        self.assertEqual(names(src + "y=string(flip(c));"),
                         [["d", "c", "a", "b"]])
        self.assertEqual(
            names(src + "y=string(circshift(c,1));"),
            [["d", "b", "a", "c"]])
        self.assertEqual(num(src + "e=cat(3,c,c); y=size(e);"),
                         [[1, 4, 2]])
        self.assertEqual(num(src + "y=size(squeeze(c));"),
                         [[1, 4]])
        self.assertEqual(num(src + "y=size(squeeze(c'));"),
                         [[4, 1]])
        self.assertEqual(
            names("c=categorical({'b','a'}); e=cat(3,c,c);"
                  " y=string(e(:,:,2));"), [["b", "a"]])
        self.assertEqual(
            names("c=categorical({'b','a';'c','d'});"
                  " y=string(rot90(c));"),
            [["a", "d"], ["b", "c"]])

    def test_d13_summary_counts(self):
        self.assertEqual(
            num("c=categorical({'b','a','b'}); s=summary(c);"
                " y=s.Counts;"), [[1, 2]])
        self.assertEqual(
            num("c=categorical({'b','a','b'}); s=summary(c');"
                " y=s.Counts;"), [[1], [2]])
        self.assertEqual(
            num("c=categorical({'b'}); s=summary(c);"
                " y=s.Counts;"), [[1]])
        self.assertEqual(
            num("c=categorical({'b'}); s=summary(c');"
                " y=s.Counts;"), [[1]])

    def test_d14_categories_type_form(self):
        src = "c=categorical({'b','a'}); "
        self.assertEqual(names(src + "y=categories(c,'string');"),
                         [["a"], ["b"]])
        self.assertEqual(
            names(src + "y=string(categories(c,'categorical'));"),
            [["a", "b"]])
        self.assertEqual(names(src + "y=categories(c);"),
                         [["a"], ["b"]])

    def test_d15_empty_text_undefined(self):
        self.assertEqual(
            val("c=categorical({'','a',''});"
                " y=isundefined(c);").tolist(),
            [[True, False, True]])
        self.assertEqual(
            names("c=categorical({'','a'}); y=categories(c);"),
            [["a"]])

    def test_d16_min_max_ordinal(self):
        src = ("c=categorical({'b','a'},{'b','a'},"
               "'Ordinal',true); ")
        self.assertEqual(names(src + "y=string(min(c));"),
                         [["b"]])
        self.assertEqual(names(src + "y=string(max(c));"),
                         [["a"]])
        with self.assertRaises(Exception):
            mr.run_source(
                "c=categorical({'b','a'}); y=min(c);")
        with self.assertRaises(Exception):
            mr.run_source(
                "c=categorical({'b','a'}); y=max(c);")

    def test_d17_logical_indexing_orientation(self):
        self.assertEqual(
            names("c=categorical({'b','a','b'});"
                  " y=string(c(c=='b'));"), [["b", "b"]])
        self.assertEqual(
            names("c=categorical({'b','a','b'}); d=c';"
                  " y=string(d(d=='b'));"), [["b"], ["b"]])


if __name__ == "__main__":
    unittest.main()
