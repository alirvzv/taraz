#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1426 guard (Lane 1): D17 char-matrix root for
hex2dec/bin2dec/base2dec (fuzz1422 X14) and sscanf scansets
(fuzz1422 X15).

Before: fuzz/fuzz1422.py extension X14 48/48 and X15 48/48
failing, E11 48/48 green; primary fuzz1320 rerun 1,959 cases,
232 mismatches, D12 36 and D14 36.
After: X14 0/48 and X15 0/48 failing; primary 184 mismatches,
D12 0 and D14 24 (the remaining D14 wants are text-only
scansets expected as numeric codes, an oracle error against
the documented character-only rule).  E11 shows 2/48: its
'%*d%s' want was the old char result, while the documented
mixed-format rule (and Octave differential) gives numeric
codes even when the numeric field is suppressed.

Oracles: MathWorks base2dec/hex2dec/bin2dec/sscanf references
(multi-row char -> column vector, 0x/0b prefixes and type
suffixes since R2020a, %[...] pattern conversion, mixed
format -> numeric codes, sizeA fields/[m n], char-matrix
input read in column order), the MathWorks Answers count
example (18 elements, count 5), and GNU Octave differential
for scanset syntax edges.  No MATLAB code copied.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def num(src):  # غلام: خروجی عددی به صورت لیست
    return run(src).tolist()


class TestX14CharMatrixRows(unittest.TestCase):
    def test_rows_each_value(self):  # غلام: هر سطر یک مقدار ستونی
        self.assertEqual(num("y=hex2dec(char('FF','0A'));"),
                         [[255.0], [10.0]])
        self.assertEqual(
            num("y=hex2dec(['FF';'0A';'01';'02';'03']);"),
            [[255.0], [10.0], [1.0], [2.0], [3.0]])
        self.assertEqual(num("y=size(hex2dec(['FF';'0A';'01']));"),
                         [[3.0, 1.0]])
        self.assertEqual(num("y=sum(hex2dec(['FF';'0A']));"),
                         [[265.0]])
        self.assertEqual(num("y=hex2dec(['FF';'0A'])';"),
                         [[255.0, 10.0]])
        self.assertEqual(num("y=base2dec(['1B';'10';'0A'],12);"),
                         [[23.0], [12.0], [10.0]])
        self.assertEqual(num("y=base2dec(['100';'211'],3);"),
                         [[9.0], [22.0]])
        self.assertEqual(num("y=bin2dec(['101';'010']);"),
                         [[5.0], [2.0]])

    def test_padded_and_spaced_rows(self):  # غلام: پدینگ و فاصله‌ها
        self.assertEqual(num("y=hex2dec(char('FF','A'));"),
                         [[255.0], [10.0]])
        self.assertEqual(num("y=hex2dec([' FF';' 0A']);"),
                         [[255.0], [10.0]])
        self.assertEqual(num("y=hex2dec(['FF ';'0A ']);"),
                         [[255.0], [10.0]])
        self.assertEqual(num("y=bin2dec(char('101','10'));"),
                         [[5.0], [2.0]])
        self.assertEqual(num("y=hex2dec(' FF ');"), [[255.0]])

    def test_prefix_and_suffix(self):  # غلام: پیشوند و پسوند مستند
        self.assertEqual(num("y=hex2dec('0xFF');"), [[255.0]])
        self.assertEqual(num("y=hex2dec('0Xff');"), [[255.0]])
        self.assertEqual(num("y=hex2dec(['0xFF';'0x0A']);"),
                         [[255.0], [10.0]])
        self.assertEqual(num('y=hex2dec("0xFF");'), [[255.0]])
        self.assertEqual(num("y=hex2dec({'0xFF';'0x0A'});"),
                         [[255.0], [10.0]])
        self.assertEqual(num("y=bin2dec('0b101');"), [[5.0]])
        self.assertEqual(num("y=bin2dec('0B111');"), [[7.0]])
        self.assertEqual(num("y=bin2dec('0b11111111s8');"),
                         [[-1.0]])
        self.assertEqual(num("y=hex2dec('0xFFs8');"), [[-1.0]])
        self.assertEqual(num("y=hex2dec('0xFFs32');"), [[255.0]])
        self.assertEqual(num("y=hex2dec('0xFFu8');"), [[255.0]])
        self.assertEqual(num("y=hex2dec('0xFFFFs16');"), [[-1.0]])
        self.assertEqual(num("y=bin2dec('0b01111111s8');"),
                         [[127.0]])

    def test_documented_rejections(self):  # غلام: ردهای مستند می‌مانند
        for src in ("y=base2dec('-ff',16);",
                    "y=hex2dec(['FF';'GG']);",
                    "y=hex2dec('0x');",
                    "y=bin2dec('0b102');",
                    "y=base2dec('0xFF',16);",
                    "y=hex2dec('FFs8');"):
            with self.assertRaises(Exception, msg=src):
                run(src)


class TestX15Scanset(unittest.TestCase):
    def test_scanset_forms(self):  # غلام: صورت‌های پایه و نحو مجموعه
        self.assertEqual(run("y=sscanf('summer ','%[mus]');"),
                         "summ")
        self.assertEqual(run("y=sscanf(']a]b','%[]a]');"), "]a]")
        self.assertEqual(run("y=sscanf('a-b-c','%[a-]');"), "a-")
        self.assertEqual(run("y=sscanf('a^b','%[a^]');"), "a^")
        self.assertEqual(run("y=sscanf('abc]def','%[^]]');"),
                         "abc")
        self.assertEqual(
            run("y=sscanf('ABCdef','%[A-Z]%[a-z]');"), "ABCdef")
        self.assertEqual(run("y=sscanf('delta fig','%[a-z ]');"),
                         "delta fig")
        self.assertEqual(run(r"y=sscanf('ab cd','%[^\n]');"),
                         "ab cd")
        # غلام: لبه‌های تفاضلی Octave — بازهٔ وارونه و مجموعهٔ تهی
        self.assertEqual(run("y=sscanf('abc','%[z-a]');"), "a")
        self.assertEqual(run("y=sscanf('ab','%[]');"), "")
        self.assertEqual(run("y=sscanf('ab','%[^]');"), "ab")

    def test_suppression_width_literal(self):  # غلام: سرکوب و عرض و لفظی
        self.assertEqual(num("y=sscanf('alpha42','%*[a-z]%d');"),
                         [[42.0]])
        self.assertEqual(
            num("y=sscanf('42alpha','%*d%[a-z]');"),
            [[97.0], [108.0], [112.0], [104.0], [97.0]])
        self.assertEqual(
            num("y=sscanf('alpha42','%[a-z]%*d');"),
            [[97.0], [108.0], [112.0], [104.0], [97.0]])
        self.assertEqual(num("y=sscanf('a=1;b=2;','%[a-z]=%d;');"),
                         [[97.0], [1.0], [98.0], [2.0]])
        self.assertEqual(run("y=sscanf('LevelA','Level%[A-Z]');"),
                         "A")
        self.assertEqual(
            num("y=sscanf('l8g7','%1[a-z]%d');"),
            [[108.0], [8.0], [103.0], [7.0]])
        self.assertEqual(run("y=sscanf('alpha42','%*3[a-z]%s');"),
                         "ha42")
        self.assertEqual(
            num("y=sscanf('abc123def','%[^0-9]%d%[^0-9]');"),
            [[97.0], [98.0], [99.0], [123.0],
             [100.0], [101.0], [102.0]])
        self.assertEqual(run("y=sscanf('omega75','%[a-z]%c');"),
                         "omega7")

    def test_output_class_rule(self):  # غلام: کلاس خروجی از خود قالب
        self.assertEqual(run("y=class(sscanf('alpha','%[a-z]'));"),
                         "char")
        self.assertEqual(
            run("y=class(sscanf('42alpha','%*d%[a-z]'));"),
            "double")
        self.assertEqual(
            num("y=sscanf('42alpha','%*d%s');"),
            [[97.0], [108.0], [112.0], [104.0], [97.0]])
        self.assertEqual(run("y=sscanf('hello world','%s');"),
                         "helloworld")

    def test_count_is_conversions(self):  # غلام: شمارش تبدیل است
        self.assertEqual(
            num("[v,c]=sscanf('alpha42','%[a-z]%d');y=c;"),
            [[2.0]])
        self.assertEqual(
            num("[v,c]=sscanf('alpha','%[a-z]');y=c;"), [[1.0]])
        self.assertEqual(
            num("[v,c]=sscanf('alpha beta','%s');y=c;"), [[2.0]])
        self.assertEqual(
            num("[v,c]=sscanf('5 strings and 4 spaces',"
                "'%d%s%s%d%s');y=[c numel(v)];"),
            [[5.0, 18.0]])
        self.assertEqual(
            num("[v,c]=sscanf('alpha','%c');y=c;"), [[5.0]])
        self.assertEqual(
            num("[v,c]=sscanf('abc','%3c');y=c;"), [[1.0]])

    def test_nomatch_and_sizea(self):  # غلام: بی‌تطابق و sizeA
        self.assertEqual(run("y=sscanf('42alpha','%[a-z]');"), "")
        self.assertEqual(
            num("[v,c,e,nx]=sscanf('42alpha','%[a-z]');"
                "y=[c nx isempty(e)];"),
            [[0.0, 1.0, 0.0]])
        self.assertEqual(
            num("[v,c,e]=sscanf('alpha42','%[a-z]');"
                "y=isempty(e);"),
            [[0.0]])
        self.assertEqual(run("y=sscanf('alpha42','%[a-z]',2);"),
                         "alpha")
        self.assertEqual(
            num("y=sscanf('kap2','%[a-z]%d',[2 2]);"),
            [[107.0, 112.0], [97.0, 2.0]])
        self.assertEqual(
            num("y=sscanf('alpha42','%[a-z]%d',Inf);"),
            [[97.0], [108.0], [112.0], [104.0], [97.0], [42.0]])
        self.assertEqual(
            num("y=sscanf('alpha42','%[a-z]%d',1);"),
            [[97.0], [108.0], [112.0], [104.0], [97.0]])
        self.assertEqual(
            num("y=size(sscanf('alpha','%[a-z]',[2 3]));"),
            [[2.0, 3.0]])
        self.assertEqual(
            run("y=sscanf('alpha','%[a-z]',[2 3]);").rows,
            ("apa", "lh\0"))

    def test_char_matrix_column_order(self):  # غلام: ورودی ستون‌محور
        self.assertEqual(run("y=sscanf(['ab';'cd'],'%s');"),
                         "acbd")
        self.assertEqual(run("y=sscanf(['ab';'c '],'%s');"),
                         "acb")
        self.assertEqual(
            num("y=sscanf(['a1';'b2'],'%[a-z]%d');"),
            [[97.0], [98.0], [12.0]])


if __name__ == "__main__":
    unittest.main()
