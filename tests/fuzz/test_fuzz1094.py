#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1094 guard: table / timetable family.

Witness: fuzz/fuzz1094.py (seed 10941094) -- 8,578 cases, 42
mismatches in 20 defect classes D01-D20 below; the rest had 0
mismatches, including random models vs Python: 220 sortrows tables
(ties/NaN/directions/stable), 160 head/tail/index tables, 160
innerjoin+outerjoin pairs (multiset compare), 120 unique tables,
120 timetable retime-linear interpolations.
Oracle: documented MATLAB semantics (MathWorks table/timetable/
sortrows/join family/vartype/retime/synchronize/fillmissing/
isregular/horzcat/issorted/isequal pages, spot-checked live).
Not asserted: sum(T) table arithmetic, numeric row times,
TT.Properties.RowTimes assignment, groupcounts(T) w/o groupvars,
exact inner/outerjoin row order.  See fuzz/fuzz1094.py header.

TestTableGreen pins correct behaviour.
TestTableDefects1094 held D01-D20 as expectedFailure; step 1098
(ext_compat1098) closed the real defects and refuted the
oracle-wrong forms, so every pin is flipped and the three
refuted-form tests (D08/D10/D18) assert documented behaviour:
  D01 vartype selector in T(:,vartype(...)) fixed; removevars
      takes no vartype (documented) and stays an error.
  D02 table/timetable 'Size'/'VariableTypes' preallocation ctor.
  D03 unsorted timetable row times accepted; sortrows(TT) sorts.
  D04 sortrows(T,'RowNames') by row labels.
  D05 fillmissing on table/timetable (+DataVariables, TF table).
  D06 retime aggregation methods + predefined steps.
  D07 isregular(TT) on row times.
  D08 join by row labels via documented 'Keys','Row'; default
      keys are same-name variables (oracle refuted).
  D09 T.Variables read/write.
  D10 issorted(TT) by row times; issorted(table) stays an error
      (documented input types; oracle refuted).
  D11 nested table variable; addvars(T,table) nests it (access
      .VarN.<inner>, oracle's .C refuted).
  D12 horzcat row-name matching; disjoint row names error.
  D13 vertcat duplicate row names error.
  D14 timetable row-time subscript TT(seconds(10),:).
  D15 isequal/isequaln of tables.
  D16 zero-variable subtable keeps height (size 2x0).
  D17 istabular defined.
  D18 synchronize documented order works; fuzz form refuted.
  D19 unstack fills missing combinations with NaN.
  D20 join with 0x0 ([]) key variable.
Witness after step 1098: same fuzz script/seed, 8,578 cases,
8 mismatches in 5 classes, all oracle-wrong remainder (D01
removevars 1, D08 default form 3, D10 plain table 2, D11
addvars .C 1, D18 1).  See notes/compat/compat1098-fa.md.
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


class TestTableGreen(unittest.TestCase):
    def test_shape_and_access(self):
        self.assertEqual(col("T=table([1 2;3 4]); y=[height(T) width(T)];"),
                         [2, 1])
        self.assertEqual(col("T=table(); y=[height(T) width(T) isempty(T)];"),
                         [0, 0, 1])
        self.assertEqual(val("a=[1;2]; T=table(a,a);"
                             " y=T.Properties.VariableNames;").data,
                         [["a", "a_1"]])
        self.assertEqual(col("T=table([1;2],'VariableNames',{'A'},"
                             "'RowNames',{'r1','r2'}); y=T('r2',:).A;"), [2])
        self.assertEqual(col("T=table((1:20)'); y=tail(T,3).Var1;"),
                         [18, 19, 20])
        with self.assertRaises(mr.EvalError):
            mr.run_source("T=table([1;2],[3;4],'VariableNames',{'A','A'});")
        with self.assertRaises(mr.EvalError):
            mr.run_source("T=table([1;2]); U=[T T];")

    def test_sortrows_and_joins(self):
        self.assertEqual(col("T=table([NaN;1;2]); y=sortrows(T).Var1;")[:2],
                         [1, 2])
        self.assertEqual(col("T=table([1;1;1],[3;1;2],"
                             "'VariableNames',{'A','B'});"
                             " y=sortrows(T,'A').B;"), [3, 1, 2])
        self.assertEqual(num("T=table([1;1;2],[10;11;20],"
                             "'VariableNames',{'K','A'});"
                             " U=table([1;1],[100;101],"
                             "'VariableNames',{'K','B'});"
                             " y=height(innerjoin(T,U,'Keys','K'));"), 4)
        self.assertEqual(val("T=table([1;2],[10;20],"
                             "'VariableNames',{'K','A'});"
                             " U=table([2;3],[200;300],"
                             "'VariableNames',{'K','B'});"
                             " y=outerjoin(T,U,'Keys','K')"
                             ".Properties.VariableNames;").data,
                         [["K_Tleft", "A", "K_Tright", "B"]])
        with self.assertRaises(mr.EvalError):
            mr.run_source("T=table([1;2],[10;20],'VariableNames',{'K','A'});"
                          " U=table([2;3],[200;300],"
                          "'VariableNames',{'K','B'});"
                          " V=join(T,U,'Keys','K');")

    def test_timetable_green(self):
        self.assertEqual(col("TT=timetable(seconds([0;10;20]),[0;100;200]);"
                             " y=retime(TT,seconds([5;15]),'linear').Var1;"),
                         [50, 150])
        self.assertEqual(col("TT=timetable(seconds([0;10;20]),[1;2;3]);"
                             " y=TT(timerange(seconds(5),seconds(15)),:)"
                             ".Var1;"), [2])
        self.assertEqual(num("TT=timetable(seconds([0;0]),[10;20]);"
                             " y=height(TT);"), 2)


class TestTableDefects1094(unittest.TestCase):
    def test_d01_vartype_subscript(self):
        self.assertEqual(val("T=table([1;2],{'x';'y'},"
                             "'VariableNames',{'A','B'});"
                             " y=T(:,vartype('numeric'))"
                             ".Properties.VariableNames;").data, [["A"]])

    def test_d02_size_variabletypes_ctor(self):
        self.assertEqual(col("T=table('Size',[3 2],'VariableTypes',"
                             "{'double','string'},'VariableNames',"
                             "{'A','B'}); y=[height(T) width(T)];"), [3, 2])

    def test_d03_unsorted_row_times(self):
        self.assertEqual(col("TT=timetable(seconds([10;0;20]),[2;1;3]);"
                             " y=sortrows(TT).Var1;"), [1, 2, 3])

    def test_d04_sortrows_rownames(self):
        self.assertEqual(col("T=table([2;1],'RowNames',{'b','a'});"
                             " y=sortrows(T,'RowNames').Var1;"), [1, 2])

    def test_d05_fillmissing_table(self):
        self.assertEqual(col("T=table([1;NaN;3]);"
                             " y=fillmissing(T,'previous').Var1;"),
                         [1, 1, 3])

    def test_d06_retime_aggregation(self):
        self.assertEqual(col("TT=timetable(datetime(2024,1,1)+hours([0;1;2]),"
                             "[10;20;30]);"
                             " y=retime(TT,'daily','sum').Var1;"), [60])

    def test_d07_isregular_timetable(self):
        self.assertTrue(bool(np.asarray(
            val("TT=timetable(seconds([0;10;20]),[1;2;3]);"
                " y=isregular(TT);")).ravel()[0]))

    def test_d08_join_by_row_names(self):
        # step 1098: row labels join only via 'Keys','Row'
        # (documented); the default keys are same-name
        # variables, so bare innerjoin(T,U) must NOT key by
        # row names (fuzz oracle refuted).
        self.assertEqual(col("T=table([1;2],'VariableNames',{'A'},"
                             "'RowNames',{'a','b'});"
                             " U=table([3;4],'VariableNames',{'B'},"
                             "'RowNames',{'b','c'});"
                             " V=innerjoin(T,U,'Keys','Row');"
                             " y=[V.A V.B];"),
                         [2, 3])
        self.assertEqual(col("T=table([1;2],'RowNames',{'a','b'});"
                             " U=table([3;4],'RowNames',{'b','c'});"
                             " V=innerjoin(T,U);"
                             " y=[height(V) width(V)];"),
                         [0, 1])

    def test_d09_variables_access(self):
        self.assertEqual(col("T=table([1;2],[3;4]); y=T.Variables;"),
                         [1, 3, 2, 4])

    def test_d10_issorted_table(self):
        # step 1098: issorted takes timetable (row times),
        # not table (documented input types; tables use
        # issortedrows).  Fuzz oracle refuted for plain table.
        self.assertTrue(bool(np.asarray(
            val("TT=timetable(seconds([0;10;20]),[1;2;3]);"
                " y=issorted(TT);")).ravel()[0]))
        with self.assertRaises(mr.EvalError):
            mr.run_source("T=table([1;2;3]); y=issorted(T);")

    def test_d11_nested_table(self):
        self.assertEqual(num("U=table([1;2],'VariableNames',{'A'});"
                             " T=table(U,[3;4],'VariableNames',{'N','B'});"
                             " y=height(T);"), 2)

    def test_d12_horzcat_rowname_matching(self):
        self.assertEqual(col("T=table([1;2],'VariableNames',{'A'},"
                             "'RowNames',{'a','b'});"
                             " U=table([3;4],'VariableNames',{'B'},"
                             "'RowNames',{'b','a'}); y=[T U].B;"), [4, 3])

    def test_d13_vertcat_duplicate_rownames(self):
        with self.assertRaises(mr.EvalError):
            mr.run_source("T=table([1;2],'RowNames',{'a','b'});"
                          " U=table([3;4],'RowNames',{'b','c'}); V=[T;U];")

    def test_d14_rowtime_subscript(self):
        self.assertEqual(col("TT=timetable(seconds([0;10;20]),[1;2;3]);"
                             " y=TT(seconds(10),:).Var1;"), [2])

    def test_d15_isequal_tables(self):
        self.assertTrue(bool(np.asarray(
            val("T=table([1;2],'VariableNames',{'A'});"
                " U=table([1;2],'VariableNames',{'A'});"
                " y=isequal(T,U);")).ravel()[0]))

    def test_d16_zero_var_height(self):
        self.assertEqual(col("T=table([1;2],[3;4]); y=size(T(:,[]));"),
                         [2, 0])

    def test_d17_istabular(self):
        self.assertTrue(bool(np.asarray(
            val("T=table([1;2]); y=istabular(T);")).ravel()[0]))

    def test_d18_synchronize_regular(self):
        # step 1098: documented order is
        # synchronize(TT1,TT2,'regular',method,'TimeStep',dt)
        # and duplicate Var1 becomes Var1_1/Var1_2; the fuzz
        # form (method after the name-value pair, .Var1) is
        # oracle-wrong and stays an error.
        self.assertEqual(col("TT=timetable(seconds([0;10]),[0;100]);"
                             " y=synchronize(TT,TT,'regular','linear',"
                             "'TimeStep',seconds(5)).Var1_1;"),
                         [0, 50, 100])
        with self.assertRaises(mr.EvalError):
            mr.run_source("TT=timetable(seconds([0;10]),[0;100]);"
                          " y=synchronize(TT,TT,'regular','TimeStep',"
                          "seconds(5),'linear').Var1;")

    def test_d19_unstack_missing_fill(self):
        got = col("T=table([1;1;2],{'x';'y';'x'},[10;20;30],"
                  "'VariableNames',{'G','S','V'});"
                  " U=unstack(T,'V','S'); y=U.y;")
        self.assertTrue(np.isnan(got[1]))

    def test_d20_join_empty_key_var(self):
        self.assertEqual(num("L=table([],[],'VariableNames',{'K','A'});"
                             " R=table([1;2],[10;20],"
                             "'VariableNames',{'K','B'});"
                             " y=height(innerjoin(L,R,'Keys','K'));"), 0)


if __name__ == "__main__":
    unittest.main()
