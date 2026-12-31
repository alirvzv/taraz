#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1429 guard: D05 refuted as oracle error (Lane 4).

Witness: fuzz/fuzz1429.py -- primary rerun of fuzz1320
verbatim: 1,959 cases, 196 mismatches, D05 42 under the
step-1320 oracle.  Extension 114 cases: V05 (the original 42
D05 shapes with documented wants) 42/42 green, E12 documented
adjacent surface 48/48 green, O13 oracle-uncertain 20/24
mismatching their hypotheses, not pinned.  No defect class
was found on this surface, so there is no expectedFailure
here; these tests pin the CORRECTED oracle so the compat
lane does not "fix" D05 by adding recursion.

Oracle verdicts (MathWorks references read this run):
  - convertStringsToChars converts only a string array;
    "If A has any other data type, then B is identical to A".
    Mixed cell, struct and table inputs return unaltered.
  - convertCharsToStrings is the mirror: char vector ->
    string scalar, multi-row char -> string column, cell
    array of character vectors -> same-size string array,
    anything else unaltered (a mixed cell included).
  - Recursion into cell/struct is convertContainedStrings
    ToChars (R2018b); there is no convertContainedChars
    ToStrings in MATLAB, so exist == 0 is correct.
  - Even the contained form leaves tables unchanged
    (documented, MathWorks Answers R2025b); the table route
    is convertvars(...,vartype("string"),'cellstr').
  - Step 1332's warning covered the convertStringsToChars
    half (18 cases); the whole 42 is oracle error.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestD05Refuted1429(unittest.TestCase):
    def test_plain_functions_do_not_recurse(self):
        # غلام: سلول آمیخته و ساختار و جدول عیناً برمی‌گردند
        self.assertEqual(
            run("c=convertCharsToStrings({'a',1});y=class(c{1});"),
            "char")
        self.assertEqual(
            run("c=convertCharsToStrings({{'a'},1});"
                "y=class(c{1}{1});"), "char")
        self.assertEqual(
            run("s=convertCharsToStrings(struct('f','a','n',1));"
                "y=class(s.f);"), "char")
        self.assertEqual(
            run('c=convertStringsToChars({"a",1});y=class(c{1});'),
            "string")
        self.assertEqual(
            run('s=convertStringsToChars(struct(\'f\',"a"));'
                "y=class(s.f);"), "string")
        self.assertEqual(
            run('t=convertStringsToChars(table(["a";"b"]));'
                "y=class(t.Var1);"), "string")
        self.assertEqual(
            run("t=convertCharsToStrings(table({'a';'b'}));"
                "y=class(t.Var1);"), "cell")

    def test_documented_conversions_still_convert(self):
        # غلام: صورت‌های مستند تبدیل همچنان کار می‌کنند
        self.assertEqual(run("y=convertCharsToStrings('a');").data,
                         [["a"]])
        self.assertEqual(
            run("y=convertCharsToStrings({'a','b'});").data,
            [["a", "b"]])
        self.assertEqual(
            run("y=convertCharsToStrings(char('ab','c'));").data,
            [["ab"], ["c"]])
        self.assertEqual(run('y=convertStringsToChars("a");'), "a")
        self.assertEqual(
            run('y=convertStringsToChars(["a" "b"]);').data,
            [["a", "b"]])
        self.assertEqual(
            run("[u,v]=convertCharsToStrings('a',1);y=v;").tolist(),
            [[1.0]])

    def test_contained_recursion_and_missing_mirror(self):
        # غلام: بازگشت مال contained است و آینه‌اش در متلب نیست
        self.assertEqual(
            run('c=convertContainedStringsToChars({"a",1});y=c{1};'),
            "a")
        self.assertEqual(
            run('c=convertContainedStringsToChars({{"a"},1});'
                "y=class(c{1}{1});"), "char")
        self.assertEqual(
            run('s=convertContainedStringsToChars('
                'struct(\'f\',"a"));y=s.f;'), "a")
        self.assertEqual(
            run("s=struct('f',{\"a\",\"b\"});"
                "s=convertContainedStringsToChars(s);y=s(2).f;"),
            "b")
        self.assertEqual(
            run("y=exist('convertContainedCharsToStrings');"
                ).tolist(), [[0.0]])
        self.assertEqual(
            run("y=exist('convertContainedStringsToChars');"
                ).tolist(), [[5.0]])

    def test_table_route_is_convertvars(self):
        # غلام: جدول در contained ثابت و convertvars مسیر درست است
        self.assertEqual(
            run('t=convertContainedStringsToChars('
                'table(["a";"b"]));y=class(t.Var1);'), "string")
        self.assertEqual(
            run("t=convertvars(table({'a';'b'}),'Var1','string');"
                "y=class(t.Var1);"), "string")
        self.assertEqual(
            run('t=convertvars(table(["a";"b"]),'
                "vartype('string'),'cellstr');y=t.Var1{2};"), "b")


if __name__ == "__main__":
    unittest.main()
