#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1300 guard: categorical family, deep pass (Lane 4).

Witness: fuzz/fuzz1300.py (seed 13001300) -- 7,604 cases, 55,005
compared elements.  Green with 0 mismatches (5,917 cases): construction
from cellstr/string/numeric/logical/datetime with valueset/catnames/
Ordinal/Protected, trimming and undefined conversions; equality and
ordinal relational comparisons, sort with undefined placement, unique
sorted/stable/TreatMissingAsDistinct, ismember with locations,
indexing/reshape/repmat/flip/circshift, growth gaps and deletion;
addcats/removecats/renamecats/mergecats/reordercats/setcats with their
documented errors; countcats (vector, matrix, dim 1 and 2), mode,
ordinal median/min/max, histcounts, crosstab, groupcounts/groupsummary
table forms and column array form, findgroups (NaN for undefined),
discretize 'categorical' with IncludedEdge, fillmissing/rmmissing,
cartesian .*, summary plain vector/table column/matrix dim=2.
Step 1130's seventeen defect classes spot-check closed, not recounted.
Defects (documented MATLAB semantics, MathWorks pages read this run):
D01 union of nominal categoricals not in sorted order (87/160; the
160 intersect sorted controls are green); D02 set operations on
ordinal categoricals with different category order do not error
(60/60); D03 categories OutputType name-value rejected, documented
since R2024a (80/80); D04 summary Counts one-hot per element for a
row vector with dim=2 and with Statistics name-value (216/240);
D05 categorical(char matrix) collapses to the first row (60/60);
D06 repelem on categorical errors (160/160); D07 single/integer casts
of categorical error (80/80); D08 discretize of datetime/duration
errors incl. 'categorical' (107/107); D09 groupsummary array form
with row-vector inputs returns raw data and BC=1 (100/100);
D10 splitapply with categorical data errors (160/160); D11 'rows' set
operations on categorical error (100/100); D12 char(categorical)
returns a cell array, not a character array (54/60).
Oracle-uncertain, not defects, not pinned here: duration category
names (40/40), standardizeMissing keeping the replaced category
(40/40); addcats of an existing category and fillmissing 'constant'
with a new category name matched the oracle (0/40 each).
"""
import unittest

import mr


def val(src, var="y"):
    return mr.run_source(src).env[var]


def truth(src):
    import numpy as np
    d = getattr(val(src), "data", val(src))
    return bool(np.asarray(d).ravel()[0])


class TestCategoricalGreen1300(unittest.TestCase):
    def test_construct_convert(self):
        self.assertTrue(truth(
            "c=categorical({'b','','a'}); "
            "y=isequal(categories(c),{'a';'b'}) && "
            "isequal(cellstr(c),{'b','','a'}) && "
            "isequaln(double(c),[2 NaN 1]);"))
        self.assertTrue(truth(
            "c=categorical([1 2 3],[1 2 3],{'one','two','two'}); "
            "y=isequal(cellstr(c),{'one','two','two'});"))
        self.assertTrue(truth(
            "c=categorical({'low','high','mid'},{'low','mid','high'},"
            "'Ordinal',true); y=isordinal(c) && isprotected(c) && "
            "isequal(cellstr(median(c)),{'mid'});"))

    def test_sort_unique_groups(self):
        self.assertTrue(truth(
            "c=categorical({'b','','a',''}); "
            "y=isequal(cellstr(sort(c)),{'a','b','',''}) && "
            "isequal(cellstr(unique(c,'stable')),{'b','','a',''}) && "
            "isequal(cellstr(unique(c,'TreatMissingAsDistinct',false)),"
            "{'a','b',''});"))
        self.assertTrue(truth(
            "[g,id]=findgroups(categorical({'b','a','b',''})); "
            "y=isequaln(g,[2 1 2 NaN]) && isequal(cellstr(id),{'a';'b'});"))
        self.assertTrue(truth(
            "T=table(categorical({'b';'a';'b'}),[1;2;3],"
            "'VariableNames',{'G','X'}); "
            "G=groupsummary(T,'G','sum','X'); "
            "y=isequal(G.sum_X,[2;4]) && isequal(G.GroupCount,[1;2]);"))

    def test_counts_discretize_edit(self):
        self.assertTrue(truth(
            "c=categorical({'b','a','a';'a','b','b'}); "
            "y=isequal(countcats(c,2),[2 1;1 2]) && "
            "isequal(countcats(c),[1 1 1;1 1 1]);"))
        self.assertTrue(truth(
            "d=discretize([0.5 1.5 2.5 3.5],[1 2 3],'categorical',"
            "{'lo','hi'}); y=isordinal(d) && "
            "isequal(cellstr(d),{'','lo','hi',''});"))
        self.assertTrue(truth(
            "c=mergecats(categorical({'a','b','c'}),{'a','b'},'m'); "
            "y=isequal(categories(c),{'m';'c'}) && "
            "isequal(cellstr(c),{'m','m','c'});"))


class TestCategoricalDefects1300(unittest.TestCase):
    def test_d01_union_sorted(self):
        self.assertTrue(truth(
            "y=isequal(cellstr(union(categorical({'d','b'}),"
            "categorical({'a','c'}))),{'a','b','c','d'});"))

    def test_d02_ordinal_setop_order_errors(self):
        self.assertTrue(truth(
            "y=false; try; union(categorical({'a'},{'a','b'},"
            "'Ordinal',true),categorical({'b'},{'b','a'},"
            "'Ordinal',true)); catch; y=true; end;"))

    def test_d03_categories_outputtype(self):
        self.assertTrue(truth(
            "y=isequal(cellstr(categories(categorical({'b','a'}),"
            "'OutputType','categorical')),{'a';'b'});"))

    def test_d04_summary_counts_row(self):
        self.assertTrue(truth(
            "s=summary(categorical({'b','a','b'}),2); "
            "y=isequal(s.Counts,[1 2]);"))
        self.assertTrue(truth(
            "s=summary(categorical({'b','a','b'}),'Statistics',"
            "'counts'); y=isequal(s.Counts,[1 2]);"))

    def test_d05_categorical_char_matrix(self):
        self.assertTrue(truth(
            "c=categorical(['ab';'cd';'ab']); "
            "y=isequal(size(c),[3 1]) && "
            "isequal(cellstr(c),{'ab';'cd';'ab'});"))

    def test_d06_repelem(self):
        self.assertTrue(truth(
            "y=isequal(cellstr(repelem(categorical({'a','b'}),"
            "[2 1])),{'a','a','b'});"))

    def test_d07_numeric_casts(self):
        self.assertTrue(truth(
            "v=uint8(categorical({'b','a','b'})); "
            "y=strcmp(class(v),'uint8') && isequal(double(v),[2 1 2]);"))
        self.assertTrue(truth(
            "v=single(categorical({'b','a'})); "
            "y=strcmp(class(v),'single') && isequal(double(v),[2 1]);"))

    def test_d08_discretize_datetime_duration(self):
        self.assertTrue(truth(
            "d=discretize(datetime(2024,1,[1 15 28]),"
            "datetime(2024,1,[1 15 31]),'categorical',{'lo','hi'}); "
            "y=isequal(cellstr(d),{'lo','hi','hi'}) && isordinal(d);"))
        self.assertTrue(truth(
            "y=isequal(discretize(hours([1 5 9]),hours([0 4 8 12])),"
            "[1 2 3]);"))

    def test_d09_groupsummary_array_row(self):
        self.assertTrue(truth(
            "[B,BG,BC]=groupsummary([10 20 30 40],"
            "categorical({'a','a','b','b'}),'sum'); "
            "y=isequal(B,[30;70]) && isequal(BC,[2;2]);"))

    def test_d10_splitapply_categorical(self):
        self.assertTrue(truth(
            "y=isequal(cellstr(splitapply(@(x) x(1),"
            "categorical({'a','b','c','d'}),[1 1 2 2])),{'a';'c'});"))

    def test_d11_rows_setops(self):
        self.assertTrue(truth(
            "y=isequal(double(ismember(categorical({'a','x';'b','y'}),"
            "categorical({'b','y';'c','z'}),'rows')),[0;1]);"))
        self.assertTrue(truth(
            "y=isequal(cellstr(union(categorical({'a','x';'b','y'}),"
            "categorical({'b','y';'c','z'}),'rows')),"
            "{'a','x';'b','y';'c','z'});"))

    def test_d12_char_categorical(self):
        self.assertTrue(truth(
            "v=char(categorical({'ab','c'})); "
            "y=strcmp(class(v),'char') && isequal(size(v),[2 2]) && "
            "isequal(cellstr(v),{'ab';'c'});"))


if __name__ == "__main__":
    unittest.main()
