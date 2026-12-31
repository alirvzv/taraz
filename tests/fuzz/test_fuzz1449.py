#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1449 guard: D05 re-adjudicated, string(cell) and
convertvars type names pinned (Lane 4).

Witness: fuzz/fuzz1449.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 4,592 elements, 184 mismatches, D05 still 42
against the step-1320 oracle.  Extension 162 cases: V05 the
original 42 D05 shapes with documented wants 42/42 green, E15
documented adjacent surface 48/48 green, X20 string(cell)
non-text elements 24/24 failing, X21 convertvars documented
dataType names 24/24 failing, O16 oracle-uncertain 18/24
mismatching their hypotheses, not pinned.  Octave 8.4.0
differential 5/5; the convert* string functions do not exist
in Octave.

Oracle verdicts:
  - D05 is oracle error (step 1429 verdict re-proven here).
    convertStringsToChars converts only a string array, any
    other data type is returned identical; convertCharsToStrings
    is the mirror.  Mixed cell, struct and table inputs return
    unaltered.  Recursion is convertContainedStringsToChars
    only, and even that leaves tables unchanged; the table
    route is convertvars.  Do NOT add recursion to the plain
    functions.  There is no plain convertLike function in
    MATLAB (it is a matlab.net.http.HeaderField method), so
    exist == 0 is correct.
  - X20 is a proven real defect: documented string(cell)
    converts every element convertible to a 1-by-1 string,
    {137,'foo'} -> ["137","foo"]; Taraz errors on numeric,
    logical, datetime, duration, categorical and typed-integer
    elements although string() of each directly works.
  - X21 is a proven real defect: the convertvars reference
    lists dataType names "single", "int8".."int64",
    "uint8".."uint64", "cell", "calendarDuration" and "char"
    (example convertvars(T1,@isnumeric,"int32")); Taraz
    rejects all twelve names although every class exists and
    the @int32 handle route works.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestD05Retired1449(unittest.TestCase):
    def test_plain_functions_do_not_recurse(self):
        # غلام: سلول آمیخته و ساختار و جدول عیناً برمی‌گردند
        self.assertEqual(
            run("c=convertCharsToStrings({'a',1});y=class(c{1});"),
            "char")
        self.assertEqual(
            run('s=convertStringsToChars(struct(\'f\',"a"));'
                "y=class(s.f);"), "string")
        self.assertEqual(
            run('t=convertStringsToChars(table(["a";"b"]));'
                "y=class(t.Var1);"), "string")
        self.assertEqual(
            run('c=convertContainedStringsToChars({"a",1});y=c{1};'),
            "a")
        self.assertEqual(run("y=exist('convertLike');").tolist(),
                         [[0.0]])

    def test_documented_adjacent_green(self):
        # غلام: ‏char چندسطری و cellstr و contained گمشده سبزند
        self.assertEqual(run('y=double(char(["ab" "c"]));').tolist(),
                         [[97.0, 98.0], [99.0, 32.0]])
        self.assertEqual(
            run("c=cellstr([\"a\" string(missing)]);y=c{2};"), "")
        self.assertEqual(
            run("c=convertContainedStringsToChars("
                "{string(missing),1});y=size(c{1});").tolist(),
            [[1.0, 0.0]])
        self.assertEqual(run("y=string([1 2.5]);").data,
                         [["1", "2.5"]])
        self.assertEqual(
            run("t=convertvars(table([1;2]),'Var1',@int32);"
                "y=class(t.Var1);"), "int32")


class TestStringCellX20(unittest.TestCase):
    # Gholam: pins flipped step1452 after X20 closed 24->0
    # غلام: هر تست یک سطح X20 است تا اصلاح جزئی دیده شود
    def test_numeric_and_logical_elements(self):
        self.assertEqual(run("y=string({137,'foo'});").data,
                         [["137", "foo"]])
        self.assertEqual(run("y=string({true,'foo'});").data,
                         [["true", "foo"]])
        self.assertEqual(run("y=string({1.5,'x'});").data,
                         [["1.5", "x"]])

    def test_datetime_duration_elements(self):
        self.assertEqual(
            run("y=string({datetime(2024,1,2),'x'});").data,
            [["02-Jan-2024", "x"]])
        self.assertEqual(
            run("y=string({duration(1,0,0),'x'});").data,
            [["01:00:00", "x"]])

    def test_categorical_and_typed_integer_elements(self):
        self.assertEqual(
            run("y=string({categorical({'a'}),'b'});").data,
            [["a", "b"]])
        self.assertEqual(run("y=string({int8(3),'x'});").data,
                         [["3", "x"]])


class TestConvertvarsNamesX21(unittest.TestCase):
    # Gholam: pins flipped step1452 after X21 closed 24->0
    # غلام: هر تست یک خانوادهٔ نام X21 است
    def test_numeric_type_names(self):
        for name in ("single", "int8", "int16", "int32", "int64",
                     "uint8", "uint16", "uint32", "uint64"):
            self.assertEqual(
                run("t=convertvars(table([1.6;-1.6]),'Var1','"
                    + name + "');y=class(t.Var1);"), name)

    def test_char_name(self):
        self.assertEqual(
            run('t=convertvars(table(["ab";"c"]),\'Var1\',\'char\');'
                "y=class(t.Var1);"), "char")

    def test_calendar_duration_name(self):
        self.assertEqual(
            run("t=convertvars(table([1;2]),'Var1',"
                "'calendarDuration');y=class(t.Var1);"),
            "calendarDuration")

    def test_cell_name(self):
        self.assertEqual(
            run("t=convertvars(table({'a';'b'}),'Var1','cell');"
                "y=class(t.Var1);"), "cell")


if __name__ == "__main__":
    unittest.main()
