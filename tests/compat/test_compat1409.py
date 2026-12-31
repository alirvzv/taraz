#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1409 guard: mode class preservation (fuzz1405 X11) and
D07 retirement.

Documented MathWorks semantics: M is the same class as A, and
each C element is a sorted vector of the tied values, so it
carries A's class too.  Before this step uint8/int16/single/
logical all came back double (X11, 15 of 18 fuzz cases failing;
values were right, only the class was lost).  D07 (mode on a
string array) is a false defect: documented mode inputs are
numeric, categorical, datetime and duration only, so string,
char and cellstr rejection is correct behaviour, pinned here
and retired in fuzz1320 as green S07.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


INT_CLASSES = ("int8", "int16", "int32", "int64",
               "uint8", "uint16", "uint32", "uint64")


class TestModeClass1409(unittest.TestCase):
    def test_integer_classes_m_and_c(self):  # غلام: همهٔ صحیح‌ها
        for cls in INT_CLASSES:
            with self.subTest(cls=cls):
                self.assertEqual(
                    run(f"y=class(mode({cls}([2 2 1])));"), cls)
                self.assertEqual(
                    run(f"y=mode({cls}([2 2 1]));").tolist(),
                    [[2]])
                self.assertEqual(
                    run(f"[m,f,c]=mode({cls}([1 1 2 2]));"
                        "y=class(c{1});"), cls)
                self.assertEqual(
                    run(f"[m,f,c]=mode({cls}([1 1 2 2]));"
                        "y=c{1};").tolist(), [[1], [2]])
                self.assertEqual(
                    run(f"y=class(mode({cls}([2 1;2 2]),2));"),
                    cls)

    def test_single_and_logical_m_and_c(self):  # غلام: single/logical
        self.assertEqual(run("y=class(mode(single([2 2 1])));"),
                         "single")
        self.assertEqual(
            run("[m,f,c]=mode(single([1 1 2 2]));"
                "y=class(c{1});"), "single")
        self.assertEqual(
            run("[m,f,c]=mode(single([1 1 2 2]));y=c{1};")
            .tolist(), [[1.0], [2.0]])
        self.assertEqual(
            run("y=class(mode([true true false]));"), "logical")
        self.assertEqual(run("y=mode([true true false]);")
                         .tolist(), [[True]])
        self.assertEqual(
            run("[m,f,c]=mode([true true false false]);"
                "y=class(c{1});"), "logical")
        self.assertEqual(
            run("[m,f,c]=mode([true true false false]);y=c{1};")
            .tolist(), [[False], [True]])
        self.assertEqual(
            run("y=class(mode([true false;true true],2));"),
            "logical")

    def test_double_and_freq_unchanged(self):  # غلام: double دست‌نخورده
        self.assertEqual(run("y=class(mode([1 2 2]));"), "double")
        self.assertEqual(run("y=mode([2 2 1 1]);").tolist(),
                         [[1.0]])
        self.assertEqual(
            run("[m,f]=mode(uint8([1 2 2 2]));y=f;").tolist(),
            [[3.0]])
        self.assertEqual(
            run("[m,f]=mode([true true false]);y=class(f);"),
            "double")

    def test_single_all_nan_keeps_class(self):  # غلام: NaN در single
        got = run("y=mode(single([NaN NaN]));")
        self.assertEqual(run("y=class(mode(single([NaN NaN])));"),
                         "single")
        self.assertTrue(got.tolist()[0][0] != got.tolist()[0][0])
        self.assertEqual(
            run("[m,f,c]=mode(single([NaN NaN]));"
                "y=class(c{1});"), "single")

    def test_d07_string_rejection_is_documented(self):
        # غلام: D07 بازنشسته؛ رد رشته/char/cellstr رفتار درست است
        for src in ('y=mode(["b" "a" "b"]);', "y=mode('abca');",
                    "y=mode({'b','a','b'});"):
            with self.assertRaises(Exception):
                run(src)


if __name__ == "__main__":
    unittest.main()
