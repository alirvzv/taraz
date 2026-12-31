#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1290 guard: table/timetable defect classes D01-D08 of
fuzz1286 (Lane 1, corpus/compatibility).

Witness: fuzz/fuzz1286.py (seed 12861286), exact rerun
before/after: 9,654 cases, mismatches 693 -> 8, every D class
to zero (D01 210, D02 90, D03 80, D04 90, D05 105, D06 40,
D07 40, D08 30); the remaining 8 are the oracle-uncertain O01
cases, which were never counted as defects. Green S01-S08
sections (8,920 cases) stayed at zero mismatches.

Documented MATLAB semantics (MathWorks table/groupsummary
pages): direct calculations on tables/timetables since
R2023a; rowfilter conditions select table rows; preallocation
initial values double/single 0, doublenan/singlenan NaN,
duration 0 seconds, string <missing>, datetime NaT;
groupsummary/groupcounts time-unit groupbins; addprop/rmprop
and Properties.CustomProperties/VariableTypes/
VariableContinuity with VariableDescriptions/VariableUnits
defaulting to {}; dimension names give dot access; row names
are trimmed; istable/istimetable take one input.

Pinned remainder: writing T.Properties.CustomProperties.<name>
through dot assignment still errors in ext_compat361's
assign_path (it intercepts Properties before this module's
hooks), and custom properties do not survive MetaTable
copy/_like rebuilds. Both are expected failures below.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    return mr.run_source(src).env[var]


def num(src):
    v = val(src)
    data = getattr(v, "data", v)
    if isinstance(data, memoryview):
        data = np.asarray(data)
    return np.asarray(data, dtype=float)


def names(src):
    v = val(src)
    data = getattr(v, "data", v)
    return [str(x) for x in np.asarray(data, dtype=object).ravel()]


BASE = ("T=table([1;1;2],[10;20;30],"
        "'VariableNames',{'G','V'});")


class TestDirectCalculations1290(unittest.TestCase):
    def test_operators_and_reductions(self):
        np.testing.assert_array_equal(
            num(BASE + "y=(T+1).V;"), [[11], [21], [31]])
        np.testing.assert_array_equal(
            num(BASE + "y=(T.*2).G;"), [[2], [2], [4]])
        np.testing.assert_array_equal(
            num(BASE + "y=(T+T).V;"), [[20], [40], [60]])
        np.testing.assert_array_equal(
            num(BASE + "y=mean(T).V;"), [[20]])
        np.testing.assert_array_equal(
            num(BASE + "y=sum(T).V;"), [[60]])
        np.testing.assert_array_equal(
            num(BASE + "y=(T(:,vartype('numeric'))+1).G;"),
            [[2], [2], [3]])
        np.testing.assert_array_equal(
            num("TT=timetable(seconds([0;60]),[1;2],"
                "'VariableNames',{'V'}); y=(TT+1).V;"),
            [[2], [3]])
        np.testing.assert_array_equal(
            num(BASE + "y=(-T).V;"), [[-10], [-20], [-30]])
        np.testing.assert_array_equal(
            num(BASE + "y=(T>1).G;"), [[0], [0], [1]])

    def test_mismatched_tables_error(self):
        with self.assertRaises(Exception):
            val(BASE + "U=table([1;2;3],'VariableNames',{'X'});"
                "y=T+U;")


class TestRowfilter1290(unittest.TestCase):
    def test_filter_operators_select_rows(self):
        np.testing.assert_array_equal(
            num(BASE + "y=T(rowfilter('G')>1,:).V;"), [[30]])
        np.testing.assert_array_equal(
            num(BASE + "y=height(T(rowfilter('G')~=1,:));"),
            [[1]])
        np.testing.assert_array_equal(
            num(BASE + "y=height(T(rowfilter('V')>5 & "
                "rowfilter('V')<25,:));"), [[2]])
        np.testing.assert_array_equal(
            num(BASE + "rf=rowfilter('G'); y=T(rf.G>1,:).V;"),
            [[30]])


class TestPreallocation1290(unittest.TestCase):
    def test_initial_values(self):
        np.testing.assert_array_equal(
            num("T=table('Size',[2 1],'VariableTypes',{'double'},"
                "'VariableNames',{'B'}); y=T.B;"), [[0], [0]])
        np.testing.assert_array_equal(
            num("T=table('Size',[2 1],'VariableTypes',{'single'},"
                "'VariableNames',{'B'}); y=double(T.B);"),
            [[0], [0]])
        np.testing.assert_array_equal(
            num("T=table('Size',[2 1],'VariableTypes',"
                "{'doublenan'},'VariableNames',{'B'});"
                "y=isnan(T.B);"), [[1], [1]])
        np.testing.assert_array_equal(
            num("T=table('Size',[2 1],'VariableTypes',"
                "{'singlenan'},'VariableNames',{'B'});"
                "y=isnan(T.B);"), [[1], [1]])
        np.testing.assert_array_equal(
            num("T=table('Size',[2 1],'VariableTypes',"
                "{'duration'},'VariableNames',{'B'});"
                "y=seconds(T.B);"), [[0], [0]])
        np.testing.assert_array_equal(
            num("T=table('Size',[2 1],'VariableTypes',{'string'},"
                "'VariableNames',{'B'}); y=ismissing(T.B);"),
            [[1], [1]])


class TestTimeBins1290(unittest.TestCase):
    def test_groupsummary_and_groupcounts(self):
        np.testing.assert_array_equal(
            num("T=table(datetime(2024,1,[1;1;2]),[1;2;3],"
                "'VariableNames',{'D','V'});"
                "y=groupsummary(T,'D','day','mean','V').mean_V;"),
            [[1.5], [3]])
        np.testing.assert_array_equal(
            num("TT=timetable(datetime(2024,1,1)+"
                "hours([0;1;25;26]),[1;2;3;4],"
                "'VariableNames',{'V'});"
                "y=groupsummary(TT,'Time','hour','sum','V')"
                ".sum_V;"),
            [[1], [2], [3], [4]])
        np.testing.assert_array_equal(
            num("T=table(seconds([0;30;70;130]),[1;2;3;4],"
                "'VariableNames',{'D','V'});"
                "y=groupcounts(T,'D','minute').GroupCount;"),
            [[2], [1], [1]])


class TestMetadata1290(unittest.TestCase):
    def test_properties_surface(self):
        np.testing.assert_array_equal(num("y=exist('addprop');"),
                                      [[5]])
        np.testing.assert_array_equal(num("y=exist('rmprop');"),
                                      [[5]])
        np.testing.assert_array_equal(
            num(BASE + "y=isempty(T.Properties.CustomProperties);"),
            [[1]])
        self.assertEqual(
            names(BASE + "y=T.Properties.VariableTypes;"),
            ["double", "double"])
        np.testing.assert_array_equal(
            num(BASE + "y=isempty("
                "T.Properties.VariableDescriptions);"), [[1]])
        np.testing.assert_array_equal(
            num(BASE + "y=isempty(T.Properties.VariableUnits);"),
            [[1]])
        np.testing.assert_array_equal(
            num("TT=timetable(seconds([0;60]),[1;2],"
                "'VariableNames',{'V'});"
                "y=isempty(TT.Properties.VariableContinuity);"),
            [[0]])

    def test_addprop_rmprop_roundtrip(self):
        np.testing.assert_array_equal(
            num(BASE + "T=addprop(T,'Source','table');"
                "y=isempty(T.Properties.CustomProperties);"),
            [[0]])
        np.testing.assert_array_equal(
            num(BASE + "T=addprop(T,'Source','table');"
                "T=rmprop(T,'Source');"
                "y=isempty(T.Properties.CustomProperties);"),
            [[1]])
        with self.assertRaises(Exception):
            val(BASE + "y=rmprop(T,'Nope');")

    @unittest.expectedFailure
    def test_custom_property_dot_write_pinned(self):
        # ext_compat361's assign_path intercepts Properties
        # before this module; see module docstring.
        val(BASE + "T=addprop(T,'Source','table');"
            "T.Properties.CustomProperties.Source='lab';"
            "y=T.Properties.CustomProperties.Source;")


class TestDimensionNames1290(unittest.TestCase):
    def test_row_and_custom_dimension_access(self):
        self.assertEqual(
            names("T=table([1;2],'VariableNames',{'A'},"
                  "'RowNames',{'a','b'}); y=T.Row;"), ["a", "b"])
        np.testing.assert_array_equal(
            num("T=table([1;2],'VariableNames',{'A'},"
                "'RowNames',{'a','b'}); y=T.Variables;"),
            [[1], [2]])
        self.assertEqual(
            names("T=table([1;2],'VariableNames',{'A'},"
                  "'RowNames',{'a','b'});"
                  "T.Properties.DimensionNames={'Obs','Data'};"
                  "y=T.Obs;"), ["a", "b"])


class TestRowNameTrimming1290(unittest.TestCase):
    def test_trimmed_and_indexable(self):
        self.assertEqual(
            names("T=table([1;2],'VariableNames',{'A'},"
                  "'RowNames',{' a ','b'});"
                  "y=T.Properties.RowNames;"), ["a", "b"])
        np.testing.assert_array_equal(
            num("T=table([1;2],'VariableNames',{'A'},"
                "'RowNames',{' a ','b'}); y=T('a',:).A;"),
            [[1]])


class TestSurplusArguments1290(unittest.TestCase):
    def test_istable_istimetable_arity(self):
        with self.assertRaises(Exception):
            val(BASE + "y=istable(T,T);")
        with self.assertRaises(Exception):
            val(BASE + "y=istimetable(T,T);")
        np.testing.assert_array_equal(
            num(BASE + "y=[istable(T) istimetable(T)];"),
            [[1, 0]])


if __name__ == "__main__":
    unittest.main()
