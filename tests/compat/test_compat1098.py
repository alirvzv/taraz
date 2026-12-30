#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1098 guard: table/timetable classes from fuzz1094.

Witness: fuzz/fuzz1094.py (seed 10941094) went 8,578 cases /
42 mismatches / 20 classes -> 8,578 / 8 / 5, and the remaining
8 are the oracle-wrong forms refuted against MathWorks docs
(D01 removevars vartype 1, D08 default join keys 3, D10 plain
table issorted 2, D11 addvars .C 1, D18 synchronize order 1).
Every assertion below is the documented form; refuted forms
assert the documented error/behaviour.  See
notes/compat/compat1098-fa.md.
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


def num(src):
    return float(np.asarray(val(src), dtype=float).ravel()[0])


def col(src):
    return [float(x) for x in np.asarray(val(src), dtype=float).ravel()]


def names(src):
    return val(src).data


class TestVartypeSubscript1098(unittest.TestCase):
    def test_d01_subscript_and_brace(self):
        self.assertEqual(names(
            "T=table([1;2],{'x';'y'},int32([3;4]),"
            "'VariableNames',{'A','B','C'});"
            " y=T(:,vartype('numeric')).Properties.VariableNames;"),
            [["A", "C"]])
        self.assertEqual(col(
            "T=table([1;2],{'x';'y'},'VariableNames',{'A','B'});"
            " y=T{:,vartype('numeric')};"), [1, 2])
        self.assertEqual(names(
            "T=table([1;2],{'x';'y'},'VariableNames',{'A','B'});"
            " y=T(:,vartype('cellstr')).Properties.VariableNames;"),
            [["B"]])
        self.assertEqual(names(
            "T=table(string({'a';'b'}),[1;2],"
            "'VariableNames',{'S','A'});"
            " y=T(:,vartype('string')).Properties.VariableNames;"),
            [["S"]])

    def test_d01_removevars_vartype_refuted(self):
        # removevars vars: string/char/cell/pattern/numeric/
        # logical in the docs; no vartype (unlike movevars).
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "T=table([1;2],[3;4],'VariableNames',{'A','B'});"
                " y=width(removevars(T,vartype('numeric')));")


class TestSizeCtor1098(unittest.TestCase):
    def test_d02_table_size_types(self):
        self.assertEqual(col(
            "T=table('Size',[3 2],'VariableTypes',"
            "{'double','string'},'VariableNames',{'A','B'});"
            " y=[height(T) width(T)];"), [3, 2])
        self.assertEqual(col(
            "T=table('Size',[2 4],'VariableTypes',"
            "{'double','string','logical','datetime'});"
            " y=[height(T) width(T)];"), [2, 4])
        self.assertTrue(bool(np.asarray(val(
            "T=table('Size',[2 1],'VariableTypes',{'double'});"
            " y=isnan(T.Var1(1));")).ravel()[0]))
        self.assertEqual(col(
            "T=table('Size',[2 2],'VariableTypes',"
            "{'cell','categorical'}); y=[height(T) width(T)];"),
            [2, 2])
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "T=table('Size',[2 1],'VariableTypes',"
                "{'timetable'});")

    def test_d02_timetable_size(self):
        self.assertEqual(col(
            "TT=timetable('Size',[3 1],'VariableTypes',{'double'},"
            "'StartTime',seconds(0),'TimeStep',seconds(10));"
            " y=height(TT);"), [3])
        self.assertEqual(col(
            "TT=timetable('Size',[2 1],'VariableTypes',{'double'},"
            "'RowTimes',seconds([5;15]));"
            " y=[height(TT) isnan(TT.Var1(1))];"), [2, 1])


class TestTimetableOrder1098(unittest.TestCase):
    def test_d03_unsorted_row_times(self):
        self.assertEqual(col(
            "TT=timetable(seconds([10;0;20]),[2;1;3]);"
            " y=sortrows(TT).Var1;"), [1, 2, 3])

    def test_d07_isregular_timetable(self):
        self.assertTrue(bool(np.asarray(val(
            "TT=timetable(seconds([0;10;20]),[1;2;3]);"
            " y=isregular(TT);")).ravel()[0]))
        self.assertFalse(bool(np.asarray(val(
            "TT=timetable(seconds([0;10;25]),[1;2;3]);"
            " y=isregular(TT);")).ravel()[0]))
        self.assertEqual(col(
            "[tf,dt]=isregular(timetable(seconds([0;10;20]),"
            "[1;2;3])); y=[tf seconds(dt)];"), [1, 10])

    def test_d10_issorted_timetable_only(self):
        self.assertTrue(bool(np.asarray(val(
            "TT=timetable(seconds([0;10;20]),[1;2;3]);"
            " y=issorted(TT);")).ravel()[0]))
        self.assertFalse(bool(np.asarray(val(
            "TT=timetable(seconds([10;0]),[2;1]);"
            " y=issorted(TT);")).ravel()[0]))
        with self.assertRaises(mr.EvalError):
            mr.run_source("T=table([1;2;3]); y=issorted(T);")

    def test_d14_rowtime_subscript(self):
        self.assertEqual(col(
            "TT=timetable(seconds([0;10;20]),[1;2;3]);"
            " y=TT(seconds(10),:).Var1;"), [2])
        self.assertEqual(col(
            "TT=timetable(datetime(2024,1,1)+days([0;1]),[5;6]);"
            " y=TT(datetime(2024,1,2),:).Var1;"), [6])
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "TT=timetable(seconds([0;10]),[1;2]);"
                " y=TT(seconds(7),:).Var1;")


class TestSortrowsRowNames1098(unittest.TestCase):
    def test_d04_sortrows_rownames(self):
        self.assertEqual(col(
            "T=table([2;1],'RowNames',{'b','a'});"
            " y=sortrows(T,'RowNames').Var1;"), [1, 2])
        self.assertEqual(col(
            "T=table([2;1],'RowNames',{'b','a'});"
            " [B,I]=sortrows(T,'RowNames','descend');"
            " y=[B.Var1; I];"), [2, 1, 1, 2])
        self.assertEqual(col(
            "T=table([2;1],[5;6],'VariableNames',{'A','B'},"
            "'RowNames',{'b','a'});"
            " y=sortrows(T,{'RowNames','B'}).A;"), [1, 2])
        with self.assertRaises(mr.EvalError):
            mr.run_source("T=table([1;2]); y=sortrows(T,'RowNames');")


class TestFillmissingTable1098(unittest.TestCase):
    def test_d05_fillmissing_table(self):
        self.assertEqual(col(
            "T=table([1;NaN;3]); y=fillmissing(T,'previous').Var1;"),
            [1, 1, 3])
        # DataVariables limits filling to A; B keeps its NaN
        # (checked via TF of A and F.A only, exact values).
        self.assertEqual(col(
            "T=table([1;NaN],[NaN;4],'VariableNames',{'A','B'});"
            " [F,TF]=fillmissing(T,'previous',"
            "'DataVariables','A'); y=[F.A TF.A];"),
            [1, 0, 1, 1])
        self.assertTrue(np.isnan(num(
            "T=table([1;NaN],[NaN;4],'VariableNames',{'A','B'});"
            " F=fillmissing(T,'previous','DataVariables','A');"
            " y=F.B(1);")))
        self.assertEqual(col(
            "TT=timetable(seconds([0;10;20]),[1;NaN;3]);"
            " y=fillmissing(TT,'linear').Var1;"), [1, 2, 3])
        self.assertEqual(val(
            "T=table({'a';'';'c'});"
            " y=fillmissing(T,'previous').Var1;").data,
            [["a"], ["a"], ["c"]])
        self.assertEqual(col(
            "T=table([1;NaN;3]); [F,TF]=fillmissing(T,'constant',0);"
            " y=[F.Var1 TF.Var1];"), [1, 0, 0, 1, 3, 0])


class TestRetime1098(unittest.TestCase):
    def test_d06_aggregation_and_steps(self):
        self.assertEqual(col(
            "TT=timetable(datetime(2024,1,1)+hours([0;1;2]),"
            "[10;20;30]); y=retime(TT,'daily','sum').Var1;"), [60])
        self.assertEqual(col(
            "TT=timetable(datetime(2024,1,1)+hours([0;1;25]),"
            "[10;20;30]); y=retime(TT,'daily','sum').Var1;"),
            [30, 30])
        self.assertEqual(col(
            "TT=timetable(datetime(2024,1,15)+days([0;20;40]),"
            "[1;2;3]); y=retime(TT,'monthly','sum').Var1;"),
            [1, 5])
        self.assertEqual(col(
            "TT=timetable(seconds([0;10;20;30]),[1;2;3;4]);"
            " y=retime(TT,'regular','mean','TimeStep',"
            "seconds(20)).Var1;"), [1.5, 3.5])
        self.assertEqual(col(
            "TT=timetable(seconds([0;10;20]),[1;2;3]);"
            " y=retime(TT,seconds([0;15]),'sum').Var1;"), [3, 3])
        self.assertEqual(col(
            "TT=timetable(seconds([0;10;20]),[1;2;3]);"
            " y=retime(TT,'minutely','count').Var1;"), [3])
        self.assertEqual(col(
            "TT=timetable(seconds([0;10;20]),[1;2;3]);"
            " y=retime(TT,seconds([10;20]),'sum',"
            "'IncludedEdge','right').Var1;"), [2, 3])
        self.assertEqual(col(
            "TT=timetable(seconds([0;10;20]),[1;2;3]);"
            " y=retime(TT,'regular',@(x) sum(x),'TimeStep',"
            "seconds(20)).Var1;"), [3, 3])

    def test_d06_interp_methods(self):
        self.assertEqual(col(
            "TT=timetable(seconds([0;10;20]),[0;100;200]);"
            " y=retime(TT,'regular','fillwithconstant',"
            "'TimeStep',seconds(15),'Constant',-1).Var1;"),
            [0, -1])
        self.assertEqual(col(
            "TT=timetable(seconds([0;10;20]),[0;100;0]);"
            " y=retime(TT,seconds(5),'spline').Var1;"), [75])


class TestJoinRowKeys1098(unittest.TestCase):
    def test_d08_keys_row_documented(self):
        self.assertEqual(col(
            "T=table([1;2],'VariableNames',{'A'},"
            "'RowNames',{'a','b'});"
            " U=table([3;4],'VariableNames',{'B'},"
            "'RowNames',{'b','c'});"
            " V=innerjoin(T,U,'Keys','Row'); y=[V.A V.B];"), [2, 3])
        self.assertEqual(col(
            "T=table([1;2],'VariableNames',{'A'},"
            "'RowNames',{'a','b'});"
            " U=table([3;4],'VariableNames',{'B'},"
            "'RowNames',{'b','c'});"
            " V=innerjoin(T,U,'LeftKeys','Row','RightKeys','Row');"
            " y=[V.A V.B];"), [2, 3])
        self.assertEqual(num(
            "T=table([1;2],'VariableNames',{'A'},"
            "'RowNames',{'a','b'});"
            " U=table([3;4],'VariableNames',{'B'},"
            "'RowNames',{'b','c'});"
            " y=height(outerjoin(T,U,'Keys','Row'));"), 3)

    def test_d08_default_keys_refuted(self):
        # Default keys are same-name variables, not row names:
        # Var1 values {1,2} vs {3,4} share nothing.
        self.assertEqual(col(
            "T=table([1;2],'RowNames',{'a','b'});"
            " U=table([3;4],'RowNames',{'b','c'});"
            " V=innerjoin(T,U); y=[height(V) width(V)];"), [0, 1])

    def test_d20_empty_key_var(self):
        self.assertEqual(num(
            "L=table([],[],'VariableNames',{'K','A'});"
            " R=table([1;2],[10;20],'VariableNames',{'K','B'});"
            " y=height(innerjoin(L,R,'Keys','K'));"), 0)
        self.assertEqual(num(
            "L=table([],[],'VariableNames',{'K','A'});"
            " R=table([1;2],[10;20],'VariableNames',{'K','B'});"
            " y=height(outerjoin(L,R,'Keys','K'));"), 2)


class TestVariablesAccess1098(unittest.TestCase):
    def test_d09_variables_read_write(self):
        self.assertEqual(col(
            "T=table([1;2],[3;4]); y=T.Variables;"), [1, 3, 2, 4])
        self.assertEqual(col(
            "T=table([1;2],'VariableNames',{'A'});"
            " T.Variables=[9;9]; y=[width(T) T.A(1)];"), [1, 9])
        self.assertEqual(col(
            "T=table([1;2],[3;4]); T.Variables=[9 8;7 6];"
            " y=[T.Var1 T.Var2];"), [9, 8, 7, 6])
        # A variable actually named Variables wins.
        self.assertEqual(col(
            "T=table([1;2],'VariableNames',{'Variables'});"
            " y=T.Variables;"), [1, 2])


class TestNestedTable1098(unittest.TestCase):
    def test_d11_nested_variable(self):
        self.assertEqual(num(
            "U=table([1;2],'VariableNames',{'A'});"
            " T=table(U,[3;4],'VariableNames',{'N','B'});"
            " y=height(T);"), 2)
        self.assertEqual(col(
            "T=table(table([9;9],'VariableNames',{'C'}),[1;2],"
            "'VariableNames',{'N','A'}); y=T.N.C;"), [9, 9])
        # addvars input table nests as one variable (Var2);
        # the fuzz oracle's .C does not exist in MATLAB either.
        self.assertEqual(col(
            "T=table([1;2]);"
            " U=addvars(T,table([9;9],'VariableNames',{'C'}));"
            " y=U.Var2.C;"), [9, 9])
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "T=table([1;2]);"
                " y=addvars(T,table([9;9],"
                "'VariableNames',{'C'})).C;")


class TestConcat1098(unittest.TestCase):
    def test_d12_horzcat_rowname_matching(self):
        self.assertEqual(col(
            "T=table([1;2],'VariableNames',{'A'},"
            "'RowNames',{'a','b'});"
            " U=table([3;4],'VariableNames',{'B'},"
            "'RowNames',{'b','a'}); y=[T U].B;"), [4, 3])
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "T=table([1;2],'VariableNames',{'A'},"
                "'RowNames',{'a','b'});"
                " U=table([3;4],'VariableNames',{'B'},"
                "'RowNames',{'c','d'}); V=[T U];")

    def test_d12_timetable_concat_keeps_kind(self):
        self.assertEqual(col(
            "TT=timetable(seconds([0;10]),[1;2],"
            "'VariableNames',{'A'});"
            " U=timetable(seconds([10;0]),[4;3],"
            "'VariableNames',{'B'}); V=[TT U]; y=V.B;"), [3, 4])
        self.assertTrue(bool(np.asarray(val(
            "TT=timetable(seconds([0;10]),[1;2],"
            "'VariableNames',{'A'});"
            " U=timetable(seconds([0;10]),[3;4],"
            "'VariableNames',{'B'}); V=[TT U];"
            " y=istimetable(V);")).ravel()[0]))
        self.assertEqual(col(
            "TT=timetable(seconds([0;10]),[1;2]);"
            " U=timetable(seconds([20]),[3]); V=[TT;U];"
            " y=height(V);"), [3])

    def test_d13_vertcat_duplicate_rownames(self):
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "T=table([1;2],'RowNames',{'a','b'});"
                " U=table([3;4],'RowNames',{'b','c'}); V=[T;U];")


class TestIsequalIstabular1098(unittest.TestCase):
    def test_d15_isequal_tables(self):
        self.assertTrue(bool(np.asarray(val(
            "T=table([1;2],'VariableNames',{'A'});"
            " U=table([1;2],'VariableNames',{'A'});"
            " y=isequal(T,U);")).ravel()[0]))
        self.assertEqual(col(
            "T=table([1;NaN],'VariableNames',{'A'});"
            " U=table([1;NaN],'VariableNames',{'A'});"
            " y=[isequal(T,U) isequaln(T,U)];"), [0, 1])
        self.assertFalse(bool(np.asarray(val(
            "T=table([1;2],'RowNames',{'a','b'});"
            " U=table([1;2],'RowNames',{'a','c'});"
            " y=isequal(T,U);")).ravel()[0]))
        self.assertFalse(bool(np.asarray(val(
            "TT=timetable(seconds([0;10]),[1;2]);"
            " UU=timetable(seconds([0;20]),[1;2]);"
            " y=isequal(TT,UU);")).ravel()[0]))

    def test_d17_istabular(self):
        self.assertEqual(
            [bool(x) for x in np.asarray(val(
                "y=[istabular(table([1])) "
                "istabular(timetable(seconds(0),1)) "
                "istabular([1 2])];")).ravel()],
            [True, True, False])


class TestZeroVarHeight1098(unittest.TestCase):
    def test_d16_zero_variable_height(self):
        self.assertEqual(col(
            "T=table([1;2],[3;4]); y=size(T(:,[]));"), [2, 0])
        self.assertEqual(col(
            "T=table([1;2],[3;4]);"
            " U=removevars(T,{'Var1','Var2'}); y=size(U);"),
            [2, 0])
        self.assertEqual(col(
            "T=table([1;2;3]);"
            " y=[height(head(T(:,[]),2)) "
            "height(tail(T(:,[]),1))];"), [2, 1])


class TestUnstackSynchronize1098(unittest.TestCase):
    def test_d19_unstack_missing_nan(self):
        got = col(
            "T=table([1;1;2],{'x';'y';'x'},[10;20;30],"
            "'VariableNames',{'G','S','V'});"
            " U=unstack(T,'V','S'); y=U.y;")
        self.assertEqual(got[0], 20)
        self.assertTrue(np.isnan(got[1]))
        self.assertEqual(col(
            "T=table(categorical({'x';'y';'x'}),[1;1;2],"
            "[10;20;30],'VariableNames',{'S','G','V'});"
            " U=unstack(T,'V','S'); y=[U.G U.x];"), [1, 10, 2, 30])

    def test_d18_synchronize_documented_order(self):
        self.assertEqual(col(
            "TT=timetable(seconds([0;10]),[0;100]);"
            " y=synchronize(TT,TT,'regular','linear','TimeStep',"
            "seconds(5)).Var1_1;"), [0, 50, 100])
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "TT=timetable(seconds([0;10]),[0;100]);"
                " y=synchronize(TT,TT,'regular','TimeStep',"
                "seconds(5),'linear').Var1;")


if __name__ == "__main__":
    unittest.main()
