#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1459 guard: rows2vars table reorientation (Lane 4).

Witness: fuzz/fuzz1459.py -- 252 cases: E17 documented surface
144/144 green, X24 DataVariables vartype subscript 36/36
failing, X25 integer/single class loss 36/36 failing, O18
oracle-uncertain 21/36 mismatching their hypotheses, not
pinned.  GNU Octave has no table type in core (exist() 0/0/0
on the binary present this run); the oracle is the MathWorks
rows2vars reference read this run.  stack/unstack, the joins
and addvars/removevars were already pinned in steps
1094/1126/1286; rows2vars had only an exist() mention.
X22/X23 are lane 1's this run and are not re-pinned here.

Defect verdicts:
  - X24 is a proven real defect: 'DataVariables' is documented
    to accept a subscript object (e.g. vartype('numeric')), but
    Taraz reads the subscript as a variable name and errors
    that it is not in the table.
  - X25 is a proven real defect: rows2vars concatenates row
    contents into array variables when it can, and same-class
    concatenation keeps the class, but two int32 (or single,
    uint8, ...) variables reorient to a double variable.
    Taraz itself keeps the class under plain concatenation
    (class([int32(1);int32(2)]) is 'int32') and preserves the
    input variable class, so the loss is rows2vars-local.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def varnames(src):  # غلام: نام متغیرها به صورت فهرست پایتون
    return run(src).data[0]


def colnames(src):  # غلام: سلول ستونی نام‌ها به صورت فهرست پایتون
    return [row[0] for row in run(src).data]


BASE = ("t=table([10;11],[20;21],[30;31],"
        "'VariableNames',{'A','B','C'});")


class TestRows2varsGreen1459(unittest.TestCase):
    def test_default_and_rownames(self):
        # غلام: نام پیش‌فرض و OriginalVariableNames و نام سطرها سبزند
        self.assertEqual(
            varnames(BASE + "t2=rows2vars(t);"
                     "y=t2.Properties.VariableNames;"),
            ["OriginalVariableNames", "Var1", "Var2"])
        self.assertEqual(
            colnames(BASE + "t2=rows2vars(t);"
                     "y=t2.OriginalVariableNames;"),
            ["A", "B", "C"])
        self.assertEqual(
            run(BASE + "t2=rows2vars(t);y=t2.Var1;").tolist(),
            [[10.0], [20.0], [30.0]])
        self.assertEqual(
            varnames("t=table([1;2],[3;4],"
                     "'VariableNames',{'A','B'},"
                     "'RowNames',{'Smith','Johnson'});"
                     "t2=rows2vars(t);"
                     "y=t2.Properties.VariableNames;"),
            ["OriginalVariableNames", "Smith", "Johnson"])

    def test_source_and_datavariables(self):
        # غلام: منبع نام و گزینش متغیر داده با صورت‌های مستند سبزند
        self.assertEqual(
            varnames("t=table({'Smith';'Johnson'},[3;4],"
                     "'VariableNames',{'Name','B'});"
                     "t2=rows2vars(t,'VariableNamesSource',"
                     "[true false]);"
                     "y=t2.Properties.VariableNames;"),
            ["OriginalVariableNames", "Smith", "Johnson"])
        self.assertEqual(
            colnames(BASE + 't2=rows2vars(t,"DataVariables",'
                     '["C" "A"]);y=t2.OriginalVariableNames;'),
            ["C", "A"])
        self.assertEqual(
            run("t=table({'x';'y'},[3;4],"
                "'VariableNames',{'A','B'});t2=rows2vars(t);"
                "y=class(t2.Var1);"),
            "cell")

    def test_timetable_and_naming_rule(self):
        # غلام: timetable جدول می‌دهد و نام زمان اصلاح و حفظ می‌شود
        tt = ("tt=timetable(datetime(2016,6,9,6,3,0)"
              "+hours([0;6]),[59.5;63],"
              "'VariableNames',{'Temp'});")
        self.assertEqual(
            run(tt + "t2=rows2vars(tt);y=class(t2);"), "table")
        self.assertEqual(
            varnames(tt + "t2=rows2vars(tt);"
                     "y=t2.Properties.VariableNames;"),
            ["OriginalVariableNames", "x2016_06_0906_03_00",
             "x2016_06_0912_03_00"])
        self.assertEqual(
            varnames(tt + "t2=rows2vars(tt,"
                     "'VariableNamingRule','preserve');"
                     "y=t2.Properties.VariableNames;"),
            ["OriginalVariableNames", "2016-06-09 06:03:00",
             "2016-06-09 12:03:00"])


class TestDataVariablesVartypeX24(unittest.TestCase):
    # غلام: هر تست یک سطح X24 است تا اصلاح جزئی دیده شود
    @unittest.expectedFailure
    def test_vartype_numeric_selects_all(self):
        self.assertEqual(
            colnames(BASE + "t2=rows2vars(t,'DataVariables',"
                     "vartype('numeric'));"
                     "y=t2.OriginalVariableNames;"),
            ["A", "B", "C"])

    @unittest.expectedFailure
    def test_vartype_string_selects_one(self):
        self.assertEqual(
            colnames('t=table([1;2],["a";"b"],[true;false],'
                     "'VariableNames',{'A','B','C'});"
                     "t2=rows2vars(t,'DataVariables',"
                     "vartype('string'));"
                     "y=t2.OriginalVariableNames;"),
            ["B"])

    @unittest.expectedFailure
    def test_vartype_with_names_source(self):
        self.assertEqual(
            colnames("t=table({'Smith';'Johnson'},[3;4],[5;6],"
                     "'VariableNames',{'Name','B','C'});"
                     "t2=rows2vars(t,'VariableNamesSource',"
                     "'Name','DataVariables',"
                     "vartype('numeric'));"
                     "y=t2.OriginalVariableNames;"),
            ["B", "C"])

    @unittest.expectedFailure
    def test_vartype_on_timetable(self):
        self.assertEqual(
            run("tt=timetable(seconds([1;2]),[1;2],[3;4],"
                "'VariableNames',{'A','B'});"
                "t2=rows2vars(tt,'DataVariables',"
                "vartype('numeric'));y=size(t2);").tolist(),
            [[2.0, 3.0]])


class TestIntegerClassLossX25(unittest.TestCase):
    # غلام: هر تست یک سطح X25 است تا اصلاح جزئی دیده شود
    @unittest.expectedFailure
    def test_int32_variables_keep_class(self):
        self.assertEqual(
            run("t=table(int32([1;2]),int32([3;4]),"
                "'VariableNames',{'A','B'});t2=rows2vars(t);"
                "y=class(t2.Var1);"),
            "int32")
        self.assertEqual(
            run("t=table(int32([1;2]),int32([3;4]),"
                "'VariableNames',{'A','B'});t2=rows2vars(t);"
                "y=class(t2.Var2);"),
            "int32")

    @unittest.expectedFailure
    def test_single_and_uint_keep_class(self):
        self.assertEqual(
            run("t=table(single([1;2]),single([3;4]),"
                "'VariableNames',{'A','B'});t2=rows2vars(t);"
                "y=class(t2.Var1);"),
            "single")
        self.assertEqual(
            run("t=table(uint8([1;2]),uint8([3;4]),"
                "'VariableNames',{'A','B'});t2=rows2vars(t);"
                "y=class(t2.Var1);"),
            "uint8")

    @unittest.expectedFailure
    def test_multicolumn_integer_keeps_class(self):
        self.assertEqual(
            run("t=table(int32([1 2;3 4]),int32([5 6;7 8]),"
                "'VariableNames',{'A','B'});t2=rows2vars(t);"
                "y=class(t2.Var1);"),
            "int32")


if __name__ == "__main__":
    unittest.main()
