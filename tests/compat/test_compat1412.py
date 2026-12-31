#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1412 guard (Lane 1): X12 closed -- textscan %q adjacent
defects pinned by fuzz1410 (notes/fuzz/fuzz1410-fa.md) and
textwrap output class/position.

Before (fuzz/fuzz1410.py rerun this step): primary 1,959 cases,
232 mismatches, D15 0 and D16 0; extension 100 cases, 50
mismatches = X12 40/40 failing + O10 10/12 oracle-uncertain.
After: extension 13 mismatches = O10 10/12 (unchanged, unpinned)
+ 3 X12 qwidth cases whose fuzz oracle truncated the want to
two %3q chunks; Octave returns three chunks for a 9-char word,
exactly like Taraz now, so X12 is semantically 0/40.
Semantics are the documented MathWorks ones recorded in the
1410 note; Octave on this machine agrees on the %q probes
(doubled quotes, empty delimiter field, literal comma, %3q
width, position 7, MultipleDelimsAsOne).  O10 forms (trailing
chars after closing quote, unclosed quote, %Nq width on quoted
text, textwrap trailing spaces, CommentStyle) stay unpinned.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestTextscanX12(unittest.TestCase):
    def test_doubled_quotes_collapse(self):  # غلام: "" جفتی یکی می‌شود
        y = run("""y=textscan('"a ""b"" c" 1','%q %d');""")
        self.assertEqual(y.data[0][0].data, [['a "b" c']])
        self.assertEqual(y.data[0][1].tolist(), [[1.0]])

    def test_empty_delimiter_field_kept(self):  # غلام: میدان تهی حفظ می‌شود
        y = run("y=textscan('a,,b','%q%q%q','Delimiter',',');")
        self.assertEqual([c.data for c in y.data[0]],
                         [[["a"]], [[""]], [["b"]]])
        # غلام: میدان تهی عددی EmptyValue می‌گیرد
        y = run("y=textscan('1,,3','%f','Delimiter',',',"
                "'EmptyValue',-1);")
        self.assertEqual(y.data[0][0].tolist(),
                         [[1.0], [-1.0], [3.0]])

    def test_texttype_string(self):  # غلام: ستون متنی رشته‌ای
        y = run("""y=textscan('"a b" 1','%q %d','TextType','string');""")
        self.assertEqual(y.data[0][0].data, [["a b"]])
        self.assertEqual(
            run("""C=textscan('"a b" 1','%q %d','TextType',"""
                """'string');y=class(C{1});"""), "string")
        self.assertEqual(
            run("""C=textscan('"a b" 1','%q %d');y=class(C{1});"""),
            "cell")
        with self.assertRaises(Exception):
            run("""y=textscan('"a b" 1','%q %d','TextType','bogus');""")

    def test_multiple_delims_as_one(self):  # غلام: جداکنندهٔ تکراری یکی
        y = run("""y=textscan('"a b",,1','%q%d','Delimiter',',',"""
                """'MultipleDelimsAsOne',true);""")
        self.assertEqual(y.data[0][0].data, [["a b"]])
        self.assertEqual(y.data[0][1].tolist(), [[1.0]])

    def test_literal_format_text(self):  # غلام: لفظی قالب خوانده می‌شود
        y = run("""y=textscan('"a b",1','%q,%d');""")
        self.assertEqual(y.data[0][0].data, [["a b"]])
        self.assertEqual(y.data[0][1].tolist(), [[1.0]])
        y = run("y=textscan('1,2','%d,%d');")
        self.assertEqual(y.data[0][0].tolist(), [[1.0]])
        self.assertEqual(y.data[0][1].tolist(), [[2.0]])

    def test_position_output(self):  # غلام: خروجی دوم موقعیت است
        self.assertEqual(
            run("""[c,p]=textscan('"a b" 1','%q %d');y=p;"""
                ).tolist(), [[7.0]])
        self.assertEqual(
            run("[c,p]=textscan('1 2 3','%d',2);y=p;").tolist(),
            [[3.0]])

    def test_q_width_unquoted(self):  # غلام: %Nq سقف نویسهٔ بی‌نقل‌قول
        y = run("y=textscan('abcdef','%3q');")
        self.assertEqual(y.data[0][0].data, [["abc"], ["def"]])
        # غلام: واژهٔ بلندتر تکه‌های بیشتر می‌دهد (Octave هم ۳ تکه)؛
        # اوراکل fuzz1410 این‌جا want را ۲ تکه بریده بود و ۳ مورد
        # از ۴۰ X12 همان خطای اوراکل است، نه نقص.
        y = run("y=textscan('betasigma','%3q');")
        self.assertEqual(y.data[0][0].data,
                         [["bet"], ["asi"], ["gma"]])

    def test_documented_surface_stays(self):  # غلام: سطح سبز E09 نریزد
        y = run("""y=textscan('"a,b",1','%q%d','Delimiter',',');""")
        self.assertEqual(y.data[0][0].data, [["a,b"]])
        self.assertEqual(y.data[0][1].tolist(), [[1.0]])
        y = run("y=textscan('1 2 3 4','%f %f','CollectOutput',true);")
        self.assertEqual(y.data[0][0].tolist(),
                         [[1.0, 2.0], [3.0, 4.0]])
        y = run("y=textscan('1 2 3','%d');")
        self.assertEqual(y.data[0][0].tolist(),
                         [[1.0], [2.0], [3.0]])


class TestTextwrapX12(unittest.TestCase):
    def test_string_input_returns_cellstr(self):  # غلام: خروجی همیشه سلول
        self.assertEqual(run('y=class(textwrap("hello world",5));'),
                         "cell")
        self.assertEqual(
            run('y=class(textwrap(["a b" "c d"],3));'), "cell")
        self.assertEqual(
            run("y=textwrap(\"hello world\",100);").data,
            [["hello world"]])
        self.assertEqual(
            run("y=strjoin(textwrap(\"hello world foo\",5),' ');"),
            "hello world foo")

    def test_position_output_zeros(self):  # غلام: خروجی دوم صفر است
        self.assertEqual(
            run("[w,p]=textwrap({'hello world'},5);y=p;").tolist(),
            [[0.0, 0.0, 0.0, 0.0]])
        self.assertEqual(
            run('[w,p]=textwrap("hello world",5);y=p;').tolist(),
            [[0.0, 0.0, 0.0, 0.0]])


if __name__ == "__main__":
    unittest.main()
