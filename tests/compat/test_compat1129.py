#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1129 guard: table/timetable defect classes D01-D12 of
fuzz1126 closed (Lane 1).

Witness: fuzz/fuzz1126.py (seed 11261126) unchanged --
6,353 cases, 63,422 elements, mismatches 630 -> 0.
Oracle: pandas 2.1.4 (test oracle only) inside the fuzzer,
hand computation, and documented MATLAB semantics (MathWorks
pivot/groupsummary/outerjoin/innerjoin/array2table/
synchronize/retime/readtable pages as recorded in
notes/fuzz/fuzz1126-fa.md): pivot table form since R2023a,
groupsummary accepts timetable and vartype datavars,
outerjoin FillValues, row names as join keys when no common
variables, empty table grows by variable assignment,
array2table default names append the column number to the
input array name, synchronize 'commonrange', retime 'none'
and EndValues, readtable VariableNamingRule 'modify'
('Last Name' -> 'LastName', 'Smoker (1 or 0)' ->
'Smoker_1or0_') / 'preserve' and Range.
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


class TestPivotTableForm1129(unittest.TestCase):
    def test_d01_rows_columns_method(self):
        self.assertTrue(np.allclose(
            flat("T=table({'a';'a';'b';'b'},{'x';'y';'x';'y'},"
                 "[1;2;3;4],'VariableNames',{'G','H','V'});"
                 " U=pivot(T,'Rows','G','Columns','H',"
                 "'DataVariable','V','Method','mean');"
                 " y=[height(U) width(U) U.x(1) U.y(1) U.x(2)"
                 " U.y(2)];"), [2, 3, 1, 2, 3, 4]))
        self.assertEqual(
            names("T=table({'a';'b'},{'x';'y'},[1;2],"
                  "'VariableNames',{'G','H','V'});"
                  " U=pivot(T,'Rows','G','Columns','H',"
                  "'DataVariable','V','Method','mean');"
                  " y=U.Properties.VariableNames;"),
            ["G", "x", "y"])

    def test_d01_rows_only_and_count_and_missing_cell(self):
        self.assertTrue(np.allclose(
            flat("T=table({'a';'a';'b'},[1;2;3],"
                 "'VariableNames',{'G','V'});"
                 " U=pivot(T,'Rows','G','DataVariable','V',"
                 "'Method','sum'); y=U.V;"), [3, 3]))
        self.assertTrue(np.allclose(
            flat("T=table({'a';'a';'b'},{'x';'x';'y'},"
                 "[1;nan;3],'VariableNames',{'G','H','V'});"
                 " U=pivot(T,'Rows','G','Columns','H',"
                 "'DataVariable','V','Method','count');"
                 " y=[U.x U.y];"), [1, 0, 0, 1]))
        self.assertTrue(np.allclose(
            flat("T=table({'a';'b'},{'x';'y'},[1;2],"
                 "'VariableNames',{'G','H','V'});"
                 " U=pivot(T,'Rows','G','Columns','H',"
                 "'DataVariable','V'); y=[U.x U.y];"),
            [1, np.nan, np.nan, 2], equal_nan=True))

    def test_d01_vector_form_unchanged(self):
        self.assertTrue(np.allclose(
            flat("[M,r,c]=pivot({'a','a','b'},{'x','y','x'},"
                 "[1 2 3]); y=M;"), [1, 2, 3, np.nan],
            equal_nan=True))

    def test_d01_errors(self):
        with self.assertRaises(Exception):
            mr.run_source(
                "T=table([1;2],'VariableNames',{'G'});"
                " U=pivot(T,'Rows','Z','DataVariable','G');")
        with self.assertRaises(Exception):
            mr.run_source(
                "T=table([1;2],[3;4],'VariableNames',{'G','V'});"
                " U=pivot(T,'Rows','G','DataVariable','V',"
                "'Method','bogus');")


class TestGroupsummary1129(unittest.TestCase):
    def test_d02_timetable(self):
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;60;120]),[1;1;2],"
                 "[10;20;30],'VariableNames',{'G','V'});"
                 " U=groupsummary(TT,'G','mean','V');"
                 " y=[istimetable(U) U.mean_V'];"),
            [0, 15, 30]))
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;60;120]),[1;1;2],"
                 "'VariableNames',{'G'});"
                 " U=groupcounts(TT,'G'); y=U.GroupCount;"),
            [2, 1]))

    def test_d04_vartype_datavars_and_inputvariables(self):
        self.assertTrue(np.allclose(
            flat("T=table([1;1;2],[10;20;30],{'a';'b';'c'},"
                 "'VariableNames',{'G','V','C'});"
                 " U=groupsummary(T,'G','mean',"
                 "vartype('numeric')); y=U.mean_V;"), [15, 30]))
        self.assertTrue(np.allclose(
            flat("T=table([1;2],[10;20],{'a';'b'},"
                 "'VariableNames',{'A','B','C'});"
                 " U=varfun(@mean,T,'InputVariables',"
                 "vartype('numeric')); y=table2array(U);"),
            [1.5, 15]))
        self.assertTrue(np.allclose(
            flat("T=table([1;2],[10;20],{'a';'b'},"
                 "'VariableNames',{'A','B','C'});"
                 " U=rowfun(@(a,b)a+b,T,'InputVariables',"
                 "vartype('numeric'),'OutputVariableNames','S');"
                 " y=U.S;"), [11, 22]))

    def test_d07_zero_row_output(self):
        self.assertTrue(np.allclose(
            flat("T=table(zeros(0,1),zeros(0,1),"
                 "'VariableNames',{'G','V'});"
                 " U=groupsummary(T,'G','mean','V');"
                 " y=[height(U) width(U)];"), [0, 3]))
        self.assertEqual(
            names("T=table(zeros(0,1),zeros(0,1),"
                  "'VariableNames',{'G','V'});"
                  " U=groupsummary(T,'G',{'mean','sum'},'V');"
                  " y=U.Properties.VariableNames;"),
            ["G", "GroupCount", "mean_V", "sum_V"])
        self.assertTrue(np.allclose(
            flat("T=table(zeros(0,1),'VariableNames',{'G'});"
                 " U=groupcounts(T,'G');"
                 " y=[height(U) width(U)];"), [0, 3]))


class TestBraceAssignment1129(unittest.TestCase):
    def test_d03_single_cell_and_block(self):
        self.assertTrue(np.allclose(
            flat("T=table([1;2;3],[10;20;30],"
                 "'VariableNames',{'A','B'}); T{2,'B'}=99;"
                 " y=T.B;"), [10, 99, 30]))
        self.assertTrue(np.allclose(
            flat("T=table([1;2;3],[10;20;30],"
                 "'VariableNames',{'A','B'});"
                 " T{2:3,'B'}=[99;88]; y=T.B;"), [10, 99, 88]))
        self.assertTrue(np.allclose(
            flat("T=table([1;2],[10;20],"
                 "'VariableNames',{'A','B'});"
                 " T{:,{'A','B'}}=[7 70;8 80]; y=[T.A T.B];"),
            [7, 70, 8, 80]))

    def test_d03_cell_and_timetable(self):
        self.assertEqual(
            names("T=table([1;2],{'a';'b'},"
                  "'VariableNames',{'A','C'}); T{2,'C'}='z';"
                  " y=T.C;"), ["a", "z"])
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;60]),[10;20],"
                 "'VariableNames',{'V'}); TT{2,'V'}=99;"
                 " y=[istimetable(TT) TT.V(2)];"), [1, 99]))


class TestJoins1129(unittest.TestCase):
    def test_d05_fillvalues_scalar_and_cell(self):
        self.assertTrue(np.allclose(
            flat("L=table([1;2],[10;20],'VariableNames',{'K','A'});"
                 " R=table([2;3],[200;300],"
                 "'VariableNames',{'K','B'});"
                 " U=outerjoin(L,R,'MergeKeys',true,"
                 "'FillValues',0); y=[U.K U.A U.B];"),
            [1, 10, 0, 2, 20, 200, 3, 0, 300]))
        self.assertTrue(np.allclose(
            flat("L=table([1;2],[10;20],'VariableNames',{'K','A'});"
                 " R=table([2;3],[200;300],"
                 "'VariableNames',{'K','B'});"
                 " [U,il,ir]=outerjoin(L,R,'MergeKeys',true,"
                 "'FillValues',{-1,-2,-3});"
                 " y=[U.A U.B il ir];"),
            [10, -3, 1, 0, 20, 200, 2, 1, -2, 300, 0, 2]))

    def test_d06_rownames_key(self):
        self.assertTrue(np.allclose(
            flat("L=table([10;20],'VariableNames',{'A'},"
                 "'RowNames',{'a','b'}); R=table([100;200],"
                 "'VariableNames',{'B'},'RowNames',{'b','c'});"
                 " U=innerjoin(L,R); y=[U.A U.B];"), [20, 100]))
        self.assertTrue(np.allclose(
            flat("L=table([10;20],'VariableNames',{'A'},"
                 "'RowNames',{'a','b'}); R=table([100;200],"
                 "'VariableNames',{'B'},'RowNames',{'b','c'});"
                 " y=height(outerjoin(L,R));"), [3]))

    def test_d06_common_variable_still_wins(self):
        self.assertTrue(np.allclose(
            flat("T=table([1;2],'RowNames',{'a','b'});"
                 " U=table([3;4],'RowNames',{'b','c'});"
                 " V=innerjoin(T,U); y=[height(V) width(V)];"),
            [0, 1]))


class TestEmptyTable1129(unittest.TestCase):
    def test_d07_growth(self):
        self.assertTrue(np.allclose(
            flat("T=table(); T.A=[1;2]; y=[height(T) T.A(2)];"),
            [2, 2]))
        self.assertTrue(np.allclose(
            flat("T=table(); T.A=[1;2]; T.B=[10;20];"
                 " y=[height(T) width(T) T.B(1)];"), [2, 2, 10]))
        self.assertTrue(np.allclose(
            flat("U=addvars(table(),[1;2],'NewVariableNames','A');"
                 " y=[height(U) U.A(2)];"), [2, 2]))
        self.assertTrue(np.allclose(
            flat("T=table(); T{:,'A'}=[1;2];"
                 " y=[height(T) T.A(2)];"), [2, 2]))


class TestArray2table1129(unittest.TestCase):
    def test_d08_input_name(self):
        self.assertEqual(
            names("X=[1 10;2 20]; T=array2table(X);"
                  " y=T.Properties.VariableNames;"), ["X1", "X2"])
        self.assertEqual(
            names("T=array2table([1 10;2 20]);"
                  " y=T.Properties.VariableNames;"),
            ["Var1", "Var2"])
        self.assertEqual(
            names("X=[1 10;2 20];"
                  " T=array2table(X,'VariableNames',{'A','B'});"
                  " y=T.Properties.VariableNames;"), ["A", "B"])


class TestSynchronizeRetime1129(unittest.TestCase):
    def test_d09_commonrange(self):
        self.assertTrue(np.allclose(
            flat("A=timetable(seconds([0;60;120]),[10;20;30],"
                 "'VariableNames',{'X'});"
                 " B=timetable(seconds([60;120;180]),"
                 "[200;300;400],'VariableNames',{'Y'});"
                 " U=synchronize(A,B,'commonrange');"
                 " y=seconds(U.Time);"), [60, 120]))
        self.assertTrue(np.allclose(
            flat("A=timetable(seconds([0;120]),[10;30],"
                 "'VariableNames',{'X'});"
                 " B=timetable(seconds([60;180]),[200;400],"
                 "'VariableNames',{'Y'});"
                 " U=synchronize(A,B,'commonrange','linear');"
                 " y=[seconds(U.Time) U.X U.Y];"),
            [60, 20, 200, 120, 30, 300]))

    def test_d10_none_and_endvalues(self):
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;120]),[10;30],"
                 "'VariableNames',{'V'});"
                 " U=retime(TT,'regular','none','TimeStep',"
                 "seconds(60)); y=U.V;"),
            [10, np.nan, 30], equal_nan=True))
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;60]),[10;20],"
                 "'VariableNames',{'V'});"
                 " U=retime(TT,seconds([0;60;120]),'linear',"
                 "'EndValues',0); y=U.V;"), [10, 20, 0]))
        self.assertTrue(np.allclose(
            flat("TT=timetable(seconds([0;60]),[10;20],"
                 "'VariableNames',{'V'});"
                 " U=retime(TT,seconds([-60;0;60;120]),'linear',"
                 "'EndValues','extrap'); y=U.V;"),
            [0, 10, 20, 30]))


class TestReadtable1129(unittest.TestCase):
    def test_d11_modify_and_preserve(self):
        path = write_csv(
            "Last Name,Age,Smoker (1 or 0)\nSmith,38,1\n")
        self.assertEqual(
            names(f"U=readtable('{path}');"
                  " y=U.Properties.VariableNames;"),
            ["LastName", "Age", "Smoker_1or0_"])
        self.assertEqual(
            names(f"U=readtable('{path}',"
                  "'VariableNamingRule','preserve');"
                  " y=U.Properties.VariableNames;"),
            ["Last Name", "Age", "Smoker (1 or 0)"])
        with self.assertRaises(Exception):
            mr.run_source(
                f"U=readtable('{path}','VariableNamingRule',"
                "'bogus');")

    def test_d12_range(self):
        path = write_csv("Last Name,Age\nSmith,38\nJones,40\n")
        self.assertTrue(np.allclose(
            flat(f"U=readtable('{path}','Range','A1'); y=U.Age;"),
            [38, 40]))
        self.assertTrue(np.allclose(
            flat(f"U=readtable('{path}','Range','B1:B2');"
                 " y=[height(U) U.Age];"), [1, 38]))
        self.assertEqual(
            names(f"U=readtable('{path}','Range',[1 2 3 2]);"
                  " y=U.Properties.VariableNames;"), ["Age"])


if __name__ == "__main__":
    unittest.main()
