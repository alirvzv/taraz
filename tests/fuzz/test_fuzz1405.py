#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1405 guard: D07 mode string deep (Lane 4).

Witness: fuzz/fuzz1405.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 308 mismatches on first run and 268 on rerun (compat lane closing D06 concurrently), D07 36 before and after.  Extension
64 cases: E08 documented surface 36/36 green (numeric tie takes
smallest, dim, F frequency, C all-tied cell, NaN ignored,
mode([]) NaN, categorical tie/dim/F/undefined-ignored,
datetime/duration, and string/char/cellstr rejection);
X11 class preservation was 15/18 failing (uint8/int16/single/logical
all returned double), closed step 1409; O09
oracle-uncertain 1/10 mismatching, not pinned.

Verdict: D07 is a FALSE defect.  Documented MATLAB mode syntax is
only mode(A), mode(A,dim), [M,F], [M,F,C] -- no 'all' flag --
and A can be numeric, categorical, datetime or duration only;
string/char/cellstr are not documented inputs and MATLAB
rejects them too.  The fuzz1320 D07 want was a wrong oracle and
its 36 were retired step 1409, not fixed.  X11 was the real adjacent
defect: documented "M is the same class as A" (Octave agrees:
uint8 and logical preserved); closed step 1409.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestDocumentedGreen1405(unittest.TestCase):
    def test_numeric_tie_dim_freq_all(self):  # غلام: تساوی و بعد و بسامد
        self.assertEqual(run("y=mode([2 2 1 1]);").tolist(), [[1.0]])
        self.assertEqual(run("y=mode([1 2;2 2],2);").tolist(),
                         [[1.0], [2.0]])
        self.assertEqual(run("[m,f]=mode([1 2 2 2]);y=f;").tolist(),
                         [[3.0]])
        self.assertEqual(
            run("[m,f,c]=mode([3 3 1 1 2]);y=c{1};").tolist(),
            [[1.0], [3.0]])

    def test_nan_and_empty(self):  # غلام: NaN نادیده و تهی NaN است
        self.assertEqual(run("y=mode([1 NaN NaN 2]);").tolist(),
                         [[1.0]])
        self.assertTrue(run("y=mode([]);").tolist()[0][0] !=
                        run("y=mode([]);").tolist()[0][0])

    def test_categorical_surface(self):  # غلام: categorical مستند است
        self.assertEqual(
            run('y=string(mode(categorical({"b","a"})));').data,
            [["a"]])
        self.assertEqual(
            run('c=categorical({"b","a","b"});c(4)=missing;'
                'y=string(mode(c));').data, [["b"]])
        self.assertEqual(
            run('y=class(mode(categorical({"b","a","b"})));'),
            "categorical")

    def test_string_char_cellstr_rejected(self):  # غلام: رد مستند، نقص نیست
        for src in ('y=mode(["b" "a" "b"]);', "y=mode('abca');",
                    "y=mode({'b','a','b'});"):
            with self.assertRaises(Exception):
                run(src)


class TestClassPreservation1405(unittest.TestCase):  # غلام: X11 گام ۱۴۰۹ بسته شد
    def test_x11_integer_class(self):
        self.assertEqual(run("y=class(mode(uint8([2 2 1])));"),
                         "uint8")
        self.assertEqual(run("y=class(mode(int16([2 2 1])));"),
                         "int16")

    def test_x11_single_class(self):
        self.assertEqual(run("y=class(mode(single([2 2 1])));"),
                         "single")

    def test_x11_logical_class(self):
        self.assertEqual(run("y=class(mode([true true false]));"),
                         "logical")


if __name__ == "__main__":
    unittest.main()
