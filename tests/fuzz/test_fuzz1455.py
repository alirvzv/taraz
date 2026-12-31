#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1455 guard: table variable manipulation adjacent to
convertvars (Lane 4).

Witness: fuzz/fuzz1455.py -- 252 cases: E16 documented adjacent
surface 144/144 green, X22 char-matrix table variable 36/36
failing then, X23 mergevars MergeAsTable=true 36/36
failing then, both closed step 1458 (fuzz1455 rerun:
mismatches 30, all O17), O17
oracle-uncertain 30/36 mismatching their hypotheses, not pinned.
GNU Octave has no table type in core and no octave binary was on
this machine this run; the oracle is the MathWorks reference
read this run (renamevars/movevars/splitvars/mergevars/vartype
and the documented char-variable table example).  X20/X21 are
lane 1's this run and are not re-pinned here.

Defect verdicts:
  - X22 is a proven real defect: a char matrix is a table
    variable whose rows are the table rows, e.g.
    table(['M';'M';'F'],[27;52;31],'VariableNames',
    {'Gender','Age'}) is a 3x2 table in MATLAB; Taraz counts a
    char variable as 1 row, so construction with any other
    variable errors, a lone char variable reports height 1,
    and vartype('char') can never select anything.
  - X23 is a proven real defect: mergevars 'MergeAsTable',true
    is documented to merge into a nested table variable (the
    route for variables of different types); Taraz rejects it
    as unsupported although nested table variables already
    exist in Taraz and splitvars already splits them back.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def varnames(src):  # غلام: نام متغیرها به صورت فهرست پایتون
    return run(src).data[0]


BASE = ("t=table([10;11],[20;21],[30;31],[40;41],"
        "'VariableNames',{'A','B','C','D'});")


class TestAdjacentGreen1455(unittest.TestCase):
    def test_rename_move_forms(self):
        # غلام: rename و move با گزیننده‌های مستند سبزند
        self.assertEqual(
            varnames(BASE + "t2=renamevars(t,{'A','C'},"
                     "{'P','Q'});y=t2.Properties.VariableNames;"),
            ["P", "B", "Q", "D"])
        self.assertEqual(
            varnames(BASE + 't2=movevars(t,["C" "D"],'
                     '"Before","A");'
                     "y=t2.Properties.VariableNames;"),
            ["C", "D", "A", "B"])
        self.assertEqual(
            varnames(BASE + "t2=movevars(t,'A','After',4);"
                     "y=t2.Properties.VariableNames;"),
            ["B", "C", "D", "A"])

    def test_split_merge_forms(self):
        # غلام: split و merge پیش‌فرض و نام‌دار سبزند
        self.assertEqual(
            varnames("t=table([1 2;3 4],[5;6],"
                     "'VariableNames',{'A','B'});"
                     "t2=splitvars(t);"
                     "y=t2.Properties.VariableNames;"),
            ["A_1", "A_2", "B"])
        self.assertEqual(
            varnames(BASE + "t2=mergevars(t,{'B','D'});"
                     "y=t2.Properties.VariableNames;"),
            ["A", "Var2", "C"])
        self.assertEqual(
            varnames("u=table([1;2],[3;4],"
                     "'VariableNames',{'B','C'});"
                     "t=table([9;8],u,'VariableNames',{'A','BC'});"
                     "t2=splitvars(t,'BC');"
                     "y=t2.Properties.VariableNames;"),
            ["A", "B", "C"])

    def test_vartype_and_timetable_forms(self):
        # غلام: vartype و صورت‌های timetable سبزند
        self.assertEqual(
            varnames("t=table([1;2],int32([3;4]),[true;false],"
                     "{'a';'b'},'VariableNames',"
                     "{'A','B','C','D'});"
                     "y=t(:,vartype('numeric'))"
                     ".Properties.VariableNames;"),
            ["A", "B"])
        self.assertEqual(
            varnames("tt=timetable(seconds([1;2]),[1;2],[3;4],"
                     "'VariableNames',{'A','B'});"
                     "tt2=mergevars(tt,{'A','B'});"
                     "y=tt2.Properties.VariableNames;"),
            ["Var1"])


class TestCharTableVariableX22(unittest.TestCase):
    # غلام: هر تست یک سطح X22 است تا اصلاح جزئی دیده شود
    def test_documented_gender_age_construction(self):
        self.assertEqual(
            run("t=table(['M';'F'],[27;31],'VariableNames',"
                "{'Gender','Age'});y=size(t);").tolist(),
            [[2.0, 2.0]])
        self.assertEqual(
            run("t=table([27;31],['M';'F'],'VariableNames',"
                "{'Age','Gender'});y=class(t.Gender);"),
            "char")

    def test_lone_char_variable_height(self):
        self.assertEqual(
            run("t=table(['ab';'cd'],'VariableNames',{'ID'});"
                "y=height(t);").tolist(),
            [[2.0]])

    def test_vartype_char_selects_char_variable(self):
        self.assertEqual(
            varnames("t=table([1;2],['a';'b'],"
                     "'VariableNames',{'A','ID'});"
                     "y=t(:,vartype('char'))"
                     ".Properties.VariableNames;"),
            ["ID"])


class TestMergeAsTableX23(unittest.TestCase):
    # غلام: هر تست یک سطح X23 است تا اصلاح جزئی دیده شود
    def test_merged_variable_is_nested_table(self):
        self.assertEqual(
            run(BASE + "t2=mergevars(t,{'B','C'},"
                "'MergeAsTable',true);y=class(t2.Var2);"),
            "table")

    def test_nested_names_and_values_kept(self):
        self.assertEqual(
            varnames(BASE + "t2=mergevars(t,{'B','C'},"
                     "'MergeAsTable',true,"
                     "'NewVariableName','BC');"
                     "y=t2.BC.Properties.VariableNames;"),
            ["B", "C"])
        self.assertEqual(
            run(BASE + "t2=mergevars(t,{'B','C'},"
                "'MergeAsTable',true,'NewVariableName','BC');"
                "y=t2.BC.C;").tolist(),
            [[30.0], [31.0]])

    def test_mixed_types_merge_as_table(self):
        self.assertEqual(
            varnames('t=table([1;2],["a";"b"],'
                     "'VariableNames',{'A','B'});"
                     "t2=mergevars(t,{'A','B'},"
                     "'MergeAsTable',true,"
                     "'NewVariableName','AB');"
                     "y=t2.AB.Properties.VariableNames;"),
            ["A", "B"])

    def test_splitvars_roundtrip(self):
        self.assertEqual(
            varnames(BASE + "t2=mergevars(t,{'B','C'},"
                     "'MergeAsTable',true,"
                     "'NewVariableName','BC');"
                     "t3=splitvars(t2,'BC');"
                     "y=t3.Properties.VariableNames;"),
            ["A", "B", "C", "D"])


if __name__ == "__main__":
    unittest.main()
