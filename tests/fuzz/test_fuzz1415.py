#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1415 guard: D10 compose multi-argument deep (Lane 4).

Witness: fuzz/fuzz1415.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 232 mismatches, D10 40 -> 40 against the OLD oracle.
Verdict (confirming step 1367): D10 is an ORACLE ERROR, not a
defect.  Documented MathWorks semantics (compose reference read
this run): compose is row-wise, the output has the same number
of rows as A, operators consumed by one input array become
unavailable to the following arrays, excess columns in the last
array add an output column, fewer columns leave the last
operators unchanged, and a zero-column A returns str with the
same size as A.  So compose('%d-%d',[1 2],[3 4]) is
{'1-2','3-4'}, not the element-paired {'1-3','2-4'} fuzz1320
expected.  Octave has no compose (exist('compose') == 0), so the
oracle is the MathWorks documentation, labelled as such.
Extension 132 cases: E10 documented surface 72/72 green, X13
adjacent defects 36/36 failing (9 kinds x4), O11
oracle-uncertain 24/24 mismatching their hypotheses, not pinned.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestDocumentedGreen1415(unittest.TestCase):
    def test_d10_row_form_is_documented(self):  # غلام: صورت عین D10 سبز است
        self.assertEqual(
            run("y=compose('%d-%d',[1 2],[3 4]);").data,
            [["1-2", "3-4"]])
        self.assertEqual(
            run('y=compose("%d-%d",[1;2],[3;4]);').data,
            [["1-3"], ["2-4"]])
        self.assertEqual(
            run("y=compose('%s-%s',[\"a\" \"b\"],[\"c\" \"d\"]);").data,
            [["a-b", "c-d"]])

    def test_operator_partition_and_leftovers(self):  # غلام: تقسیم عملگر سند
        self.assertEqual(
            run("y=compose('%f %f %d %s',[1.5 2.5],[3],\"x\");").data,
            [["1.500000 2.500000 3 x"]])
        self.assertEqual(
            run("y=compose('%d:%d; %d:%d',[12 27;11 16]);").data,
            [["12:27; %d:%d"], ["11:16; %d:%d"]])
        self.assertEqual(
            run("y=compose('%d-%d',[1;2],[3 4;5 6]);").data,
            [["1-3", "4-%d"], ["2-5", "6-%d"]])

    def test_txt_and_override_surface(self):  # غلام: سطح سبز txt و بازنویسی
        self.assertEqual(run("y=compose('\\n %s');").data,
                         [["\n %s"]])
        self.assertEqual(
            run("y=compose({'a\\tb';'c\\nd'});").data,
            [["a\tb"], ["c\nd"]])
        self.assertEqual(run("y=compose('%d',pi);").data,
                         [["3.141593e+00"]])
        self.assertEqual(run("y=class(compose('%d',1));"), "cell")
        self.assertEqual(run('y=class(compose("%d",1));'), "string")
        with self.assertRaises(Exception):
            run("y=compose('%d-%d',[1;2;3],[4;5]);")
        with self.assertRaises(Exception):
            run("y=compose('hello',1);")


class TestAdjacentDefects1415(unittest.TestCase):
    def test_x13_char_matrix_data(self):
        self.assertEqual(
            run("y=compose('%s',['ab';'cd']);").data,
            [["ab"], ["cd"]])
        self.assertEqual(
            run("y=compose('%s-%d',['ab';'cd'],[1;2]);").data,
            [["ab-1"], ["cd-2"]])
        self.assertEqual(
            run("y=compose('%d-%s',[1;2],['a';'b']);").data,
            [["1-a"], ["2-b"]])

    def test_x13_multidimensional_data(self):
        self.assertEqual(
            run("y=class(compose('%d-%d',reshape(1:8,2,2,2)));"),
            "cell")
        self.assertEqual(
            run('y=class(compose("%s",reshape('
                '["a" "b";"c" "d"],2,1,2)));'), "string")

    def test_x13_zero_column_size(self):
        self.assertEqual(
            run("y=size(compose('%d',zeros(2,0)));").tolist(),
            [[2.0, 0.0]])
        self.assertEqual(
            run("y=size(compose('%s',strings(3,0)));").tolist(),
            [[3.0, 0.0]])

    def test_x13_nan_inf_integer_conversion(self):
        self.assertEqual(run("y=compose('%d',NaN);").data, [["NaN"]])
        self.assertEqual(run("y=compose('%d',Inf);").data, [["Inf"]])
        self.assertEqual(run("y=compose('%d',-Inf);").data,
                         [["-Inf"]])

    def test_x13_int64_exact(self):
        self.assertEqual(
            run("y=compose('%d',intmax('int64'));").data,
            [["9223372036854775807"]])
        self.assertEqual(
            run("y=compose('%x',intmax('uint64'));").data,
            [["ffffffffffffffff"]])

    def test_x13_numeric_conversion_on_char(self):
        self.assertEqual(run("y=compose('%d','a');").data, [["97"]])
        self.assertEqual(run("y=compose('%d-%d','a','b');").data,
                         [["97-98"]])


if __name__ == "__main__":
    unittest.main()
