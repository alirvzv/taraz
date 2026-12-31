#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1304 guard (Lane 1, corpus/compatibility): categorical
defect classes D01-D12 of fuzz1300 (notes/fuzz/fuzz1300-fa.md).

Witness: fuzz/fuzz1300.py (seed 13001300), exact rerun
before/after: 7,604 cases, 55,005 elements, mismatches
1,344 -> 107; pinned D classes 1,264 -> 27.  Ten classes went
to zero (D01 87, D02 60, D04 216, D05 60, D07 80, D08 107,
D09 100, D10 160, D11 100, D12 54); D03's documented
OutputType forms closed (80 -> 23, the remainder is the
undocumented 'char' form whose oracle expected a cellstr --
MathWorks lists 'cellstr'/'string'/'categorical' only, and
'char' here returns a char matrix); D06 160 -> 4 (empty
repelem result is 1x0, so cellstr of it is 1x0, not the
oracle's 0x0 {}).  The other 80 are the oracle-uncertain
O01/O03 cases, never counted as defects.  Green S01-S04
sections (5,917 cases) stayed at zero mismatches.

Fixed corpus before the change: samples/run_external.py
141/141.
"""
import unittest

import numpy as np

import mr


def truth(src):
    v = mr.run_source(src).env["y"]
    return bool(np.asarray(getattr(v, "data", v)).ravel()[0])


class TestCategorical1304(unittest.TestCase):
    def test_d01_union_sorted(self):
        self.assertTrue(truth(
            "u=union(categorical({'d','b'}),"
            "categorical({'a','c'})); "
            "y=isequal(cellstr(u),{'a','b','c','d'}) && "
            "isequal(categories(u),{'a';'b';'c';'d'});"))
        self.assertTrue(truth(
            "y=isequal(cellstr(union(categorical({'b',''}),"
            "categorical({'a'}))),{'a','b',''});"))

    def test_d02_ordinal_setop_order_errors(self):
        for op in ("union", "intersect", "setdiff", "setxor"):
            self.assertTrue(truth(
                "y=false; try; %s(categorical({'a'},"
                "{'a','b'},'Ordinal',true),categorical({'b'},"
                "{'b','a'},'Ordinal',true)); catch; y=true; end;"
                % op), op)
        # same categories, same order: still works, sorted by
        # category order
        self.assertTrue(truth(
            "y=isequal(cellstr(union(categorical({'b'},"
            "{'b','a'},'Ordinal',true),categorical({'a'},"
            "{'b','a'},'Ordinal',true))),{'b','a'});"))

    def test_d03_categories_outputtype(self):
        self.assertTrue(truth(
            "y=isequal(cellstr(categories(categorical("
            "{'b','a'}),'OutputType','categorical')),"
            "{'a';'b'});"))
        self.assertTrue(truth(
            "y=isequal(categories(categorical({'b','a'}),"
            "'OutputType','string'),[\"a\";\"b\"]);"))
        self.assertTrue(truth(
            "y=isequal(categories(categorical({'b','a'}),"
            "'OutputType','cellstr'),{'a';'b'});"))
        # undocumented 'char': lenient char matrix, not cellstr
        self.assertTrue(truth(
            "v=categories(categorical({'bb','a'}),"
            "'OutputType','char'); y=strcmp(class(v),'char') "
            "&& isequal(cellstr(v),{'a';'bb'});"))

    def test_d04_summary_counts_row(self):
        self.assertTrue(truth(
            "s=summary(categorical({'b','a','b'}),2); "
            "y=isequal(s.Counts,[1 2]);"))
        self.assertTrue(truth(
            "s=summary(categorical({'b','a','b'}),"
            "'Statistics','counts'); "
            "y=isequal(s.Counts,[1 2]);"))
        # dim=1 keeps the per-column one-hot shape
        self.assertTrue(truth(
            "s=summary(categorical({'b','a','b'}),1); "
            "y=isequal(s.Counts,[0 1 0;1 0 1]);"))

    def test_d05_categorical_char_matrix(self):
        self.assertTrue(truth(
            "c=categorical(['ab';'cd';'ab']); "
            "y=isequal(size(c),[3 1]) && "
            "isequal(cellstr(c),{'ab';'cd';'ab'}) && "
            "isequal(categories(c),{'ab';'cd'});"))
        self.assertTrue(truth(
            "c=categorical('ab'); y=isequal(size(c),[1 1]) && "
            "isequal(cellstr(c),{'ab'});"))

    def test_d06_repelem(self):
        self.assertTrue(truth(
            "y=isequal(cellstr(repelem(categorical({'a','b'}),"
            "[2 1])),{'a','a','b'});"))
        self.assertTrue(truth(
            "y=isequal(cellstr(repelem(categorical({'a','b'}),"
            "2)),{'a','a','b','b'});"))
        self.assertTrue(truth(
            "c=repelem(categorical({'a'}),[0]); "
            "y=isequal(size(c),[1 0]);"))

    def test_d07_numeric_casts(self):
        self.assertTrue(truth(
            "v=uint8(categorical({'b','a','b'})); "
            "y=strcmp(class(v),'uint8') && "
            "isequal(double(v),[2 1 2]);"))
        self.assertTrue(truth(
            "v=single(categorical({'b','a'})); "
            "y=strcmp(class(v),'single') && "
            "isequal(double(v),[2 1]);"))
        # scalar categorical: the cast class survives in a
        # variable (typed-scalar fast path used to widen it)
        self.assertTrue(truth(
            "v=int32(categorical({'a'})); "
            "y=strcmp(class(v),'int32') && isequal(double(v),1);"))
        self.assertTrue(truth(
            "v=uint8(1); y=strcmp(class(v),'uint8');"))

    def test_d08_discretize_datetime_duration(self):
        self.assertTrue(truth(
            "d=discretize(datetime(2024,1,[1 15 28]),"
            "datetime(2024,1,[1 15 31]),'categorical',"
            "{'lo','hi'}); y=isequal(cellstr(d),"
            "{'lo','hi','hi'}) && isordinal(d);"))
        self.assertTrue(truth(
            "y=isequal(discretize(hours([1 5 9]),"
            "hours([0 4 8 12])),[1 2 3]);"))
        self.assertTrue(truth(
            "[y,e]=discretize(hours([1 5]),hours([0 4 8])); "
            "y=isequal(y,[1 2]) && isequal(hours(e),[0 4 8]);"))

    def test_d09_groupsummary_array_row(self):
        self.assertTrue(truth(
            "[B,BG,BC]=groupsummary([10 20 30 40],"
            "categorical({'a','a','b','b'}),'sum'); "
            "y=isequal(B,[30;70]) && isequal(BC,[2;2]) && "
            "isequal(cellstr(BG),{'a';'b'});"))
        self.assertTrue(truth(
            "[B,BG,BC]=groupsummary([10 20 30 40],"
            "categorical({'a','a','b','b'}),'mean'); "
            "y=isequal(B,[15;35]);"))

    def test_d10_splitapply_categorical(self):
        self.assertTrue(truth(
            "y=isequal(cellstr(splitapply(@(x) x(1),"
            "categorical({'a','b','c','d'}),[1 1 2 2])),"
            "{'a';'c'});"))
        self.assertTrue(truth(
            "y=isequal(cellstr(splitapply(@(x) x(end),"
            "categorical({'a','b','c','d'}),[1 1 2 2])),"
            "{'b';'d'});"))

    def test_d11_rows_setops(self):
        self.assertTrue(truth(
            "y=isequal(double(ismember(categorical("
            "{'a','x';'b','y'}),categorical({'b','y';'c','z'}),"
            "'rows')),[0;1]);"))
        self.assertTrue(truth(
            "y=isequal(cellstr(union(categorical("
            "{'a','x';'b','y'}),categorical({'b','y';'c','z'}),"
            "'rows')),{'a','x';'b','y';'c','z'});"))
        self.assertTrue(truth(
            "y=isequal(cellstr(setdiff(categorical("
            "{'a','x';'b','y'}),categorical({'b','y'}),"
            "'rows')),{'a','x'});"))
        self.assertTrue(truth(
            "y=isempty(intersect(categorical({'a','x'}),"
            "categorical({'b','y'}),'rows'));"))

    def test_d12_char_categorical(self):
        self.assertTrue(truth(
            "v=char(categorical({'ab','c'})); "
            "y=strcmp(class(v),'char') && "
            "isequal(size(v),[2 2]) && "
            "isequal(cellstr(v),{'ab';'c'});"))
        self.assertTrue(truth(
            "v=char(categorical({'ab'})); "
            "y=strcmp(class(v),'char') && strcmp(v,'ab');"))


if __name__ == "__main__":
    unittest.main()
