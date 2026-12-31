#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1286 guard: table/timetable family, deep pass (Lane 4).

Witness: fuzz/fuzz1286.py (seed 12861286) -- 9,654 cases, 25,616
compared elements.  Green with 0 mismatches (8,920 cases):
construction/variable types, row/column ops, sortrows/topkrows,
join/innerjoin/outerjoin, groupsummary/groupcounts/findgroups/
splitapply, addvars/removevars/renamevars/movevars/convertvars/
mergevars/stack/unstack/pivot/varfun/rowfun/grouptransform,
timetable timerange/retime/synchronize, conversions/set operations/
missing handling.  Last dedicated table pass was step 1126; its 12
defect classes spot-check closed and are not recounted.
Defects (documented MATLAB semantics, MathWorks pages read this
run): D01 direct calculations on table/timetable rejected
(210/210); D02 rowfilter unusable (90/90); D03 preallocation
initial values wrong / doublenan rejected (80/100); D04
groupsummary/groupcounts time bins rejected (90/90); D05
addprop/rmprop and Properties fields missing, metadata defaults
{''} not {} (105/105); D06 first dimension name dot access
missing (40/60); D07 row names not trimmed (40/40); D08 surplus
arguments to istable/istimetable accepted (30/30).
Oracle-uncertain, not defects, not pinned here: renamevars(T,@fun),
head(T,-1), T.A growth, unsorted timetable order, groupsummary
empty groupvars, outerjoin key suffix names, pivot without
Columns, removevars vartype, unstack AggregationFunction string.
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


class TestTableGreen1286(unittest.TestCase):
    def test_construction_and_ops(self):
        np.testing.assert_array_equal(
            num(BASE + "y=[height(T) width(T)];"), [[3, 2]])
        self.assertEqual(names(BASE + "y=T.Properties.VariableNames;"),
                         ["G", "V"])
        np.testing.assert_array_equal(
            num(BASE + "y=T(T.G>1,:).V;"), [[30]])
        np.testing.assert_array_equal(
            num(BASE + "y=sortrows(T,'V','descend').V;"),
            [[30], [20], [10]])

    def test_joins_and_groups(self):
        np.testing.assert_array_equal(
            num("L=table([1;2],[5;6],'VariableNames',{'K','A'});"
                "R=table([2;3],[7;8],'VariableNames',{'K','B'});"
                "y=innerjoin(L,R).B;"), [[7]])
        np.testing.assert_array_equal(
            num(BASE + "y=groupsummary(T,'G','mean','V').mean_V;"),
            [[15], [30]])
        np.testing.assert_array_equal(
            num(BASE + "y=groupcounts(T,'G').Percent;"),
            [[200 / 3], [100 / 3]])

    def test_timetable(self):
        np.testing.assert_array_equal(
            num("TT=timetable(seconds([0;60;120]),[1;2;3],"
                "'VariableNames',{'V'});"
                "y=retime(TT,seconds(30),'linear').V;"), [[1.5]])
        np.testing.assert_array_equal(
            num("TT=timetable(seconds([0;60;120]),[1;2;3],"
                "'VariableNames',{'V'});"
                "y=height(TT(timerange(seconds(0),seconds(120)),:));"),
            [[2]])


class TestTableDefects1286(unittest.TestCase):
    def test_d01_direct_calculations(self):
        np.testing.assert_array_equal(
            num(BASE + "y=(T+1).V;"), [[11], [21], [31]])
        np.testing.assert_array_equal(
            num(BASE + "y=mean(T).V;"), [[20]])

    def test_d02_rowfilter(self):
        np.testing.assert_array_equal(
            num(BASE + "y=T(rowfilter('G')>1,:).V;"), [[30]])

    def test_d03_preallocation_defaults(self):
        np.testing.assert_array_equal(
            num("T=table('Size',[2 1],'VariableTypes',{'double'},"
                "'VariableNames',{'B'}); y=T.B;"), [[0], [0]])
        np.testing.assert_array_equal(
            num("T=table('Size',[2 1],'VariableTypes',{'doublenan'},"
                "'VariableNames',{'B'}); y=isnan(T.B);"), [[1], [1]])

    def test_d04_time_bins(self):
        np.testing.assert_array_equal(
            num("T=table(datetime(2024,1,[1;1;2]),[1;2;3],"
                "'VariableNames',{'D','V'});"
                "y=groupsummary(T,'D','day','mean','V').mean_V;"),
            [[1.5], [3]])

    def test_d05_metadata_surface(self):
        np.testing.assert_array_equal(num("y=exist('addprop');"), [[5]])
        self.assertEqual(
            names(BASE + "y=T.Properties.VariableTypes;"),
            ["double", "double"])

    def test_d06_dimension_name_access(self):
        self.assertEqual(
            names("T=table([1;2],'VariableNames',{'A'},"
                  "'RowNames',{'a','b'}); y=T.Row;"), ["a", "b"])

    def test_d07_row_name_trimming(self):
        self.assertEqual(
            names("T=table([1;2],'VariableNames',{'A'},"
                  "'RowNames',{' a ','b'});"
                  "y=T.Properties.RowNames;"), ["a", "b"])

    def test_d08_surplus_arguments(self):
        with self.assertRaises(Exception):
            val(BASE + "y=istable(T,T);")


if __name__ == "__main__":
    unittest.main()
