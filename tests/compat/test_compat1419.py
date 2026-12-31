#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1419 guard (Lane 1): close fuzz1415 X13 compose defects.

Witness: fuzz/fuzz1415.py extension X13 36/36 failing before,
0 after (E10 stays 72/72 green; O11 oracle-uncertain untouched).
Oracle is the MathWorks compose documentation (Octave has no
compose): data may be numeric/logical/char/string, scalar,
vector, matrix or multidimensional; a zero-column A returns
str with the same size as A.  The documentation does not state
the exact ND output shape, so row-wise-per-page is the stated
assumption pinned here: reshape(1:8,2,2,2) with '%d-%d' gives
a 2x1x2 cell, page 1 {'1-3';'2-4'}, page 2 {'5-7';'6-8'}.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestComposeX13Closed1419(unittest.TestCase):
    def test_char_matrix_row_by_row(self):  # غلام: ماتریس نویسه‌ای سطر‌به‌سطر
        self.assertEqual(
            run("y=compose('%s',['ab';'cd']);").data,
            [["ab"], ["cd"]])
        self.assertEqual(
            run("y=compose('%s-%d',['ab';'cd'],[1;2]);").data,
            [["ab-1"], ["cd-2"]])
        self.assertEqual(
            run("y=compose('%d-%s',[1;2],['a';'b']);").data,
            [["1-a"], ["2-b"]])

    def test_nd_data_accepted_per_page(self):  # غلام: چندبعدی صفحه‌به‌صفحه
        y = run("y=compose('%d-%d',reshape(1:8,2,2,2));")
        self.assertEqual(y.shape, (2, 1, 2))
        self.assertEqual(y.data, [["1-3"], ["2-4"]])
        self.assertEqual(y._nd_flat,
                         ["1-3", "2-4", "5-7", "6-8"])
        self.assertEqual(
            run('y=class(compose("%s",reshape('
                '["a" "b";"c" "d"],2,1,2)));'), "string")
        self.assertEqual(
            run("y=class(compose('%d-%d',reshape(1:8,2,2,2),"
                "reshape(9:16,2,2,2)));"), "cell")

    def test_zero_column_same_size(self):  # غلام: صفرستونی هم‌اندازه
        self.assertEqual(
            run("y=size(compose('%d',zeros(2,0)));").tolist(),
            [[2.0, 0.0]])
        self.assertEqual(
            run("y=size(compose('%s',strings(3,0)));").tolist(),
            [[3.0, 0.0]])

    def test_nan_inf_integer_conversion(self):  # غلام: NaN و Inf چاپ می‌شوند
        self.assertEqual(run("y=compose('%d',NaN);").data,
                         [["NaN"]])
        self.assertEqual(run("y=compose('%d',Inf);").data,
                         [["Inf"]])
        self.assertEqual(run("y=compose('%d',-Inf);").data,
                         [["-Inf"]])
        self.assertEqual(run("y=compose('%u',NaN);").data,
                         [["NaN"]])

    def test_int64_uint64_exact(self):  # غلام: دقیق بالای flintmax
        self.assertEqual(
            run("y=compose('%d',intmax('int64'));").data,
            [["9223372036854775807"]])
        self.assertEqual(
            run("y=compose('%d',intmax('uint64'));").data,
            [["18446744073709551615"]])
        self.assertEqual(
            run("y=compose('%x',intmax('uint64'));").data,
            [["ffffffffffffffff"]])
        self.assertEqual(
            run("y=compose('%d-%d',intmax('int64'),1);").data,
            [["9223372036854775807-1"]])

    def test_numeric_conversion_on_char(self):  # غلام: کد نویسه خوانده می‌شود
        self.assertEqual(run("y=compose('%d','a');").data,
                         [["97"]])
        self.assertEqual(run("y=compose('%f','a');").data,
                         [["97.000000"]])
        self.assertEqual(run("y=compose('%d-%d','ab');").data,
                         [["97-98"]])
        self.assertEqual(
            run("y=compose('%d-%d','a','b');").data,
            [["97-98"]])
        # غلام: عنصر رشته‌ای زیر تبدیل عددی همچنان خطاست
        with self.assertRaises(Exception):
            run('y=compose("%d","a");')

    def test_documented_surface_unchanged(self):  # غلام: سطح سبز E10 سر جایش
        self.assertEqual(
            run("y=compose('%d-%d',[1 2],[3 4]);").data,
            [["1-2", "3-4"]])
        self.assertEqual(run("y=compose('%s','hello');").data,
                         [["hello"]])
        self.assertEqual(run("y=compose('%d',pi);").data,
                         [["3.141593e+00"]])


if __name__ == "__main__":
    unittest.main()
