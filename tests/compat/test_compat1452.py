#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1452 guard (Lane 1 compat): string(cell) elementwise
conversion (fuzz1449 X20) and convertvars documented dataType
names (X21).

Witness numbers: before this step X20 mismatched 24/24 and X21
24/24 (fuzz/fuzz1449.py extension); after, both are 0
(notes/compat/compat1452-fa.md).  Oracles: MathWorks string
reference (each cell element must convert to a 1-by-1 string;
{137,'foo'} -> ["137","foo"]) and convertvars reference
(dataType names "single", "int8".."int64", "uint8".."uint64",
"char", "cell", "calendarDuration"; example
convertvars(T1,@isnumeric,"int32")), as recorded in
notes/fuzz/fuzz1449-fa.md, plus the direct string() behaviour
that was already green (E15).

Deliberately NOT changed (fuzz1449 O16, no live MATLAB
evidence): vector / [] / nested-cell elements inside
string(cell) keep erroring, and a per-variable cell of type
names in convertvars is not wired.
"""
import unittest

import numpy as np

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def texts(src):
    return run(src).data


def num(src):
    return np.asarray(run(src), dtype=float).tolist()


class TestStringCellX20(unittest.TestCase):
    def test_numeric_and_logical_elements(self):
        # غلام: مثال خود سند و عنصر منطقی و اعشاری
        self.assertEqual(texts("y=string({137,'foo'});"),
                         [["137", "foo"]])
        self.assertEqual(texts("y=string({true,'foo'});"),
                         [["true", "foo"]])
        self.assertEqual(texts("y=string({false,1.5});"),
                         [["false", "1.5"]])
        self.assertEqual(texts("y=string({137,2,3});"),
                         [["137", "2", "3"]])

    def test_datetime_duration_calduration_elements(self):
        # غلام: تاریخ و مدت و مدت تقویمی عنصری تبدیل می‌شوند
        self.assertEqual(
            texts("y=string({datetime(2024,1,2),'x'});"),
            [["02-Jan-2024", "x"]])
        self.assertEqual(texts("y=string({duration(1,0,0),'x'});"),
                         [["01:00:00", "x"]])
        self.assertEqual(texts("y=string({calmonths(14),'x'});"),
                         [["1y 2mo", "x"]])

    def test_categorical_and_typed_elements(self):
        # غلام: دسته‌ای و صحیح تایپ‌دار و single
        self.assertEqual(
            texts("y=string({categorical({'a'}),'b'});"),
            [["a", "b"]])
        self.assertEqual(texts("y=string({int8(3),'x'});"),
                         [["3", "x"]])
        self.assertEqual(texts("y=string({uint16(7),single(2)});"),
                         [["7", "2"]])

    def test_shape_solo_and_missing(self):
        # غلام: شکل سلول حفظ می‌شود، گمشده گمشده می‌ماند
        self.assertEqual(texts("y=string({137;'foo'});"),
                         [["137"], ["foo"]])
        self.assertEqual(texts("y=string({137});"), [["137"]])
        self.assertEqual(texts("y=string({string(missing),137});"),
                         [[None, "137"]])
        self.assertEqual(
            num("y=size(string({137,'a';true,'b'}));"),
            [[2.0, 2.0]])

    def test_uncertain_elements_unchanged(self):
        # غلام: برداری و تهی و تو در تو (O16) همچنان خطا
        for src in ("y=string({[1 2],'x'});",
                    "y=string({[],'x'});",
                    "y=string({{'a'},'x'});"):
            with self.assertRaises(Exception, msg=src):
                run(src)


class TestConvertvarsNamesX21(unittest.TestCase):
    def test_numeric_type_names(self):
        # غلام: نه نام عددی به سازندهٔ هم‌نام وصل‌اند
        for name in ("single", "int8", "int16", "int32", "int64",
                     "uint8", "uint16", "uint32", "uint64"):
            self.assertEqual(
                run("t=convertvars(table([1.6;-1.6]),'Var1','"
                    + name + "');y=class(t.Var1);"), name, name)
        # غلام: مثال خود سند با گزینندهٔ isnumeric و نام رشته‌ای
        self.assertEqual(
            run('t=convertvars(table([1;2]),@isnumeric,"int32");'
                "y=class(t.Var1);"), "int32")
        # غلام: گرد کردن و اشباع سازنده، نه برش خام
        self.assertEqual(
            num("t=convertvars(table([1.6;-1.6]),'Var1','int8');"
                "y=double(t.Var1);"), [[2.0], [-2.0]])
        self.assertEqual(
            num("t=convertvars(table([-1.6;300]),'Var1','uint8');"
                "y=double(t.Var1);"), [[0.0], [255.0]])

    def test_char_name_padded_matrix(self):
        # غلام: ‏char ماتریس نویسه‌ای پددار است، پهنایش آزاد
        self.assertEqual(
            run('t=convertvars(table(["ab";"c"]),\'Var1\',\'char\');'
                "y=class(t.Var1);"), "char")
        self.assertEqual(
            num('t=convertvars(table(["ab";"c"]),\'Var1\',\'char\');'
                "y=size(t.Var1);"), [[2.0, 2.0]])
        self.assertEqual(
            num('t=convertvars(table(["ab";"c"]),\'Var1\',\'char\');'
                "y=double(t.Var1);"),
            [[97.0, 98.0], [99.0, 32.0]])

    def test_calendar_duration_name(self):
        # غلام: عدد به سال تقویمی بدل می‌شود (calyears)
        self.assertEqual(
            run("t=convertvars(table([1;2]),'Var1',"
                "'calendarDuration');y=class(t.Var1);"),
            "calendarDuration")
        self.assertEqual(
            texts("t=convertvars(table([1;2]),@isnumeric,"
                  "'calendarDuration');y=string(t.Var1);"),
            [["1y"], ["2y"]])
        # غلام: سال کسری به نزدیک‌ترین ماه گرد می‌شود
        self.assertEqual(
            run("t=convertvars(table([1.6;-1.6]),'Var1',"
                "'calendarDuration');y=class(t.Var1);"),
            "calendarDuration")

    def test_cell_name(self):
        # غلام: سلول می‌ماند و غیرسلول عنصری پیچیده می‌شود
        self.assertEqual(
            run("t=convertvars(table({'a';'b'}),'Var1','cell');"
                "y=class(t.Var1);"), "cell")
        self.assertEqual(
            run("t=convertvars(table({'a';'b'}),'Var1','cell');"
                "y=t.Var1{2};"), "b")
        self.assertEqual(
            run("t=convertvars(table([1;2]),'Var1','cell');"
                "y=class(t.Var1);"), "cell")
        self.assertEqual(
            num("t=convertvars(table([1;2]),'Var1','cell');"
                "y=t.Var1{2};"), [[2.0]])

    def test_existing_names_and_unknown_unchanged(self):
        # غلام: نام‌های کاری پیشین و رد نام ناشناخته سر جایشان
        self.assertEqual(
            run("t=convertvars(table({'a';'b'}),'Var1',"
                "'categorical');y=class(t.Var1);"), "categorical")
        self.assertEqual(
            run("t=convertvars(table([1;2]),'Var1','string');"
                "y=class(t.Var1);"), "string")
        with self.assertRaises(Exception):
            run("t=convertvars(table([1;2]),'Var1','float');")
        with self.assertRaises(Exception):
            run("t=convertvars(table([1;2]),'Var1','bogus');")


if __name__ == "__main__":
    unittest.main()
