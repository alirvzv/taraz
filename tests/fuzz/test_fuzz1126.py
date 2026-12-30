#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1126 guard: table/timetable family, first fuzz pass.

Witness: fuzz/fuzz1126.py (seed 11261126) -- 6,353 cases, 63,422
compared elements, 630 mismatches in 12 defect classes D01-D12;
everything else 0 mismatches, including random construction/indexing,
head/tail (default 8), sortrows with NaN placement, groupsummary/
groupcounts/findgroups/splitapply vs pandas groupby (NaN data omitted
by method names, missing grouping values form a group by default,
IncludeEmptyGroups combinations, binning), join/innerjoin/outerjoin
vs a hand oracle (sorted by key, left-major within a key, many-to-many
duplicates), varfun/rowfun, addvars/removevars/renamevars/movevars,
stack/unstack, summary statistics, conversions, multi-variable set
operations, timetable timerange/retime/synchronize and readtable/
writetable round trips.
Oracle: pandas 2.1.4 (test oracle only), hand computation, and
documented MATLAB semantics (MathWorks table/groupsummary/pivot/
readtable/array2table/synchronize/outerjoin/retime/head/timerange
pages, read live this run).
Not asserted: display formatting, exact error/warning text,
spreadsheet import, tall arrays, pattern objects.

TestTableGreen1126 pins correct behaviour.
TestTableDefects1126 pins D01-D12; they were expectedFailure
at step 1126 and closed at step 1129 (fuzz mismatches 630 -> 0):
  D01 pivot table form (Rows/Columns/DataVariable/Method) missing.
      Heaviest class (160).
  D02 groupsummary rejects timetable input.
  D03 brace assignment T{2,'B'}=v fails.
  D04 vartype selector rejected as groupsummary datavars and as
      varfun/rowfun InputVariables.
  D05 outerjoin FillValues option unknown.
  D06 innerjoin does not use row names as keys when no common
      variable names exist.
  D07 empty table cannot grow (T=table(); T.A=[1;2]) and
      groupsummary on a 0-row table errors.
  D08 array2table default names Var1.. instead of X1.. (input name).
  D09 synchronize 'commonrange' time basis rejected.
  D10 retime method 'none' and EndValues option unsupported.
  D11 readtable naming: default 'modify' gives Last_Name /
      Smoker__1_or_0_ instead of LastName / Smoker_1or0_, and
      VariableNamingRule option unknown.
  D12 readtable Range option unknown.
"""
import os
import tempfile
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def flat(src, var="y"):
    return np.asarray(val(src, var), dtype=float).ravel()


def names(src):
    got = val(src)
    return [str(x) for row in got for x in row]


def write_csv(text):
    fd, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w") as fh:
        fh.write(text)
    return path


class TestTableGreen1126(unittest.TestCase):
    def test_construction_indexing_head_tail(self):
        self.assertTrue(np.allclose(
            flat("T=table((1:20)','VariableNames',{'A'}); U=head(T);"
                 " y=[height(U) U.A(end)];"), [8, 8]))
        self.assertTrue(np.allclose(
            flat("T=table([1;2;3],[10;20;30],{'a';'b';'a'},"
                 "'VariableNames',{'A','B','C'}); U=T(T.A>1,:); y=U.B;"),
            [20, 30]))
        self.assertEqual(
            names("T=table([1;2],'VariableNames',{'A B'});"
                  " y=T.Properties.VariableNames;"), ["A B"])
        self.assertTrue(np.allclose(
            flat("T=table([2;nan;1],'VariableNames',{'A'});"
                 " U=sortrows(T,'A','descend'); y=U.A;"),
            [np.nan, 2, 1], equal_nan=True))

    def test_groupsummary_and_joins(self):
        self.assertTrue(np.allclose(
            flat("T=table([1;1;2],[10;nan;30],'VariableNames',{'G','V'});"
                 " U=groupsummary(T,'G','mean','V');"
                 " y=[U.G U.GroupCount U.mean_V];"),
            [1, 2, 10, 2, 1, 30]))
        self.assertTrue(np.allclose(
            flat("T=table([1;nan;nan],[10;20;30],"
                 "'VariableNames',{'G','V'});"
                 " U=groupsummary(T,'G','mean','V');"
                 " y=[U.GroupCount U.mean_V];"), [1, 10, 2, 25]))
        self.assertTrue(np.allclose(
            flat("L=table([3;1;2],[30;10;20],'VariableNames',{'K','A'});"
                 " R=table([2;3;4],[200;300;400],"
                 "'VariableNames',{'K','B'}); U=innerjoin(L,R);"
                 " y=[U.K U.A U.B];"), [2, 20, 200, 3, 30, 300]))
        self.assertTrue(np.allclose(
            flat("L=table([1;2],[10;20],'VariableNames',{'K','A'});"
                 " R=table([2;3],[200;300],'VariableNames',{'K','B'});"
                 " U=outerjoin(L,R,'MergeKeys',true); y=[U.K U.A U.B];"),
            [1, 10, np.nan, 2, 20, 200, 3, np.nan, 300], equal_nan=True))

    def test_varfun_rowfun_stack_summary(self):
        self.assertTrue(np.allclose(
            flat("T=table([1;2;3],[10;20;30],'VariableNames',{'A','B'});"
                 " U=varfun(@mean,T); y=table2array(U);"), [2, 20]))
        self.assertTrue(np.allclose(
            flat("T=table([1;2],[10;20],'VariableNames',{'A','B'});"
                 " U=rowfun(@(a,b)a+b,T,'OutputVariableNames','S'); y=U.S;"),
            [11, 22]))
        self.assertTrue(np.allclose(
            flat("T=table([1;2],[10;20],[100;200],"
                 "'VariableNames',{'ID','X','Y'});"
                 " U=stack(T,{'X','Y'},'NewDataVariableName','V',"
                 "'IndexVariableName','Var'); W=unstack(U,'V','Var');"
                 " y=[W.X W.Y];"), [10, 100, 20, 200]))
        self.assertTrue(np.allclose(
            flat("T=table([1;2;4],'VariableNames',{'A'}); S=summary(T);"
                 " y=[S.A.Min S.A.Median S.A.Max S.A.NumMissing];"),
            [1, 2, 4, 0]))

    def test_timetable_and_readtable(self):
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;60;120]),[10;20;30],"
                 "'VariableNames',{'V'});"
                 " U=TT(timerange(seconds(0),seconds(120)),:); y=U.V;"),
            [10, 20]))
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;30;70;110]),[10;20;30;40],"
                 "'VariableNames',{'V'}); U=retime(TT,'minutely','mean');"
                 " y=U.V;"), [15, 35]))
        path = write_csv("A,B,C\n1,10,x\n2,,y\n3,30,z\n")
        self.assertTrue(np.allclose(
            flat(f"U=readtable('{path}'); y=[U.A U.B];"),
            [1, 10, 2, np.nan, 3, 30], equal_nan=True))
        self.assertEqual(
            names(f"U=readtable('{path}'); y=U.Properties.VariableNames;"),
            ["A", "B", "C"])


class TestTableDefects1126(unittest.TestCase):
    def test_d01_pivot_table_form(self):
        self.assertTrue(np.allclose(
            flat("T=table({'a';'a';'b';'b'},{'x';'y';'x';'y'},[1;2;3;4],"
                 "'VariableNames',{'G','H','V'});"
                 " U=pivot(T,'Rows','G','Columns','H','DataVariable','V',"
                 "'Method','mean'); y=[height(U) width(U)];"), [2, 3]))

    def test_d02_groupsummary_timetable(self):
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;60;120]),[1;1;2],[10;20;30],"
                 "'VariableNames',{'G','V'});"
                 " U=groupsummary(TT,'G','mean','V'); y=U.mean_V;"),
            [15, 30]))

    def test_d03_brace_assignment(self):
        self.assertTrue(np.allclose(
            flat("T=table([1;2;3],[10;20;30],'VariableNames',{'A','B'});"
                 " T{2,'B'}=99; y=T.B;"), [10, 99, 30]))

    def test_d04_vartype_selector(self):
        self.assertTrue(np.allclose(
            flat("T=table([1;1;2],[10;20;30],{'a';'b';'c'},"
                 "'VariableNames',{'G','V','C'});"
                 " U=groupsummary(T,'G','mean',vartype('numeric'));"
                 " y=U.mean_V;"), [15, 30]))
        self.assertTrue(np.allclose(
            flat("T=table([1;2],[10;20],{'a';'b'},"
                 "'VariableNames',{'A','B','C'});"
                 " U=varfun(@mean,T,'InputVariables',vartype('numeric'));"
                 " y=table2array(U);"), [1.5, 15]))

    def test_d05_outerjoin_fillvalues(self):
        self.assertTrue(np.allclose(
            flat("L=table([1;2],[10;20],'VariableNames',{'K','A'});"
                 " R=table([2;3],[200;300],'VariableNames',{'K','B'});"
                 " U=outerjoin(L,R,'MergeKeys',true,'FillValues',0);"
                 " y=[U.K U.A U.B];"),
            [1, 10, 0, 2, 20, 200, 3, 0, 300]))

    def test_d06_innerjoin_rownames_key(self):
        self.assertTrue(np.allclose(
            flat("L=table([10;20],'VariableNames',{'A'},"
                 "'RowNames',{'a','b'}); R=table([100;200],"
                 "'VariableNames',{'B'},'RowNames',{'b','c'});"
                 " U=innerjoin(L,R); y=[U.A U.B];"), [20, 100]))

    def test_d07_empty_table_growth(self):
        self.assertTrue(np.allclose(
            flat("T=table(); T.A=[1;2]; y=[height(T) T.A(2)];"), [2, 2]))
        self.assertTrue(np.allclose(
            flat("T=table(zeros(0,1),zeros(0,1),"
                 "'VariableNames',{'G','V'});"
                 " U=groupsummary(T,'G','mean','V'); y=height(U);"), [0]))

    def test_d08_array2table_default_names(self):
        self.assertEqual(
            names("X=[1 10;2 20]; T=array2table(X);"
                  " y=T.Properties.VariableNames;"), ["X1", "X2"])

    def test_d09_synchronize_commonrange(self):
        self.assertTrue(np.allclose(
            flat("A=timetable(seconds([0;60;120]),[10;20;30],"
                 "'VariableNames',{'X'});"
                 " B=timetable(seconds([60;120;180]),[200;300;400],"
                 "'VariableNames',{'Y'});"
                 " U=synchronize(A,B,'commonrange'); y=seconds(U.Time);"),
            [60, 120]))

    def test_d10_retime_none_endvalues(self):
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;120]),[10;30],"
                 "'VariableNames',{'V'});"
                 " U=retime(TT,'regular','none','TimeStep',seconds(60));"
                 " y=U.V;"), [10, np.nan, 30], equal_nan=True))
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;60]),[10;20],"
                 "'VariableNames',{'V'});"
                 " U=retime(TT,seconds([0;60;120]),'linear',"
                 "'EndValues',0); y=U.V;"), [10, 20, 0]))

    def test_d11_readtable_naming(self):
        path = write_csv("Last Name,Age,Smoker (1 or 0)\nSmith,38,1\n")
        self.assertEqual(
            names(f"U=readtable('{path}'); y=U.Properties.VariableNames;"),
            ["LastName", "Age", "Smoker_1or0_"])
        self.assertEqual(
            names(f"U=readtable('{path}','VariableNamingRule','preserve');"
                  " y=U.Properties.VariableNames;"),
            ["Last Name", "Age", "Smoker (1 or 0)"])

    def test_d12_readtable_range(self):
        path = write_csv("Last Name,Age\nSmith,38\n")
        self.assertTrue(np.allclose(
            flat(f"U=readtable('{path}','Range','A1'); y=U.Age;"), [38]))


if __name__ == "__main__":
    unittest.main()
