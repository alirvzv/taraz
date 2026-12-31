#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1422 guard: D12 base2dec char matrix + D14 sscanf scanset.

Witness: fuzz/fuzz1422.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 232 mismatches, D12 36 -> 36 and D14 36 -> 36.
Extension 168 cases: E11 documented adjacent surface 48/48
green, X14 D12 deep 48/48 failing (12 kinds x4), X15 D14 deep
48/48 failing (12 kinds x4), O12 oracle-uncertain 24/24
mismatching their hypotheses, not pinned.  Octave 8.4.0
differential 14/14 on fixed expressions.

Oracle verdicts (MathWorks references read this run):
  - Multi-row char array / cellstr -> numeric column vector,
    string array -> same dimensions (base2dec/hex2dec/bin2dec).
  - baseStr cannot represent a negative number and base is an
    integer 2..36, so step 1375 O05's signed want and Octave's
    symbol-string base are oracle errors; Taraz already errors.
  - hex2dec/bin2dec text may carry 0x/0b prefixes and type
    suffixes since R2020a (bin2dec('0b11111111s8') == -1);
    Octave returns NaN there and is not the oracle for it.
  - sscanf %[...] is a character conversion (doc example
    %[mus] reads 'summer ' as 'summ'); character-only formats
    return a char row, mixed numeric+character returns numeric
    codes even when numeric fields are skipped.  A multi-row
    char input is read in column order.
  - count counts successful CONVERSIONS, not output elements
    (MathWorks Answers: 18-element A, count 5; Octave agrees).
    Step 1375 X04's count want (len(word)+1) was an oracle
    error; corrected want 2 is pinned below, and Taraz's
    element count for %s is an adjacent real defect.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestDocumentedGreen1422(unittest.TestCase):
    def test_string_and_cell_forms(self):  # غلام: صورت رشته‌ای و سلولی سبز
        self.assertEqual(
            run('y=hex2dec(["FF" "0A";"01" "02"]);').tolist(),
            [[255.0, 10.0], [1.0, 2.0]])
        self.assertEqual(
            run('y=base2dec(["1777" "172" "16"],8);').tolist(),
            [[1023.0, 122.0, 14.0]])
        self.assertEqual(
            run("y=hex2dec({'FF','0A';'01','02'});").tolist(),
            [[255.0], [1.0], [10.0], [2.0]])
        self.assertEqual(
            run("y=hex2dec(dec2hex([255;10]));").tolist(),
            [[255.0], [10.0]])
        self.assertEqual(run("y=base2dec('1B',12);").tolist(),
                         [[23.0]])

    def test_documented_rejections(self):  # غلام: ردهای مستند سبزند
        # غلام: منفی و مبنای نمادی خطای اوراکل O05 بودن، نه نقص
        for src in ("y=base2dec('-ff',16);",
                    "y=base2dec('yyyzx','xyz');",
                    "y=base2dec('ff',37);",
                    "y=hex2dec(['FF';'GG']);"):
            with self.assertRaises(Exception):
                run(src)

    def test_sscanf_adjacent_green(self):  # غلام: سطح مجاور sscanf سبز
        self.assertEqual(run("y=sscanf('Level1','Level%u');").tolist(),
                         [[1.0]])
        self.assertEqual(
            run("y=sscanf('alpha 42','%s%d');").tolist(),
            [[97.0], [108.0], [112.0], [104.0], [97.0], [42.0]])
        # غلام: گام ۱۴۲۶ — این assert اوراکل غلط بود؛ قالب آمیخته
        # حتی با سرکوب عددی خروجی عددی می‌دهد (سند '%*d %s' و
        # تفاضلی Octave)، پس کد نویسه‌ها درست است نه 'alpha'.
        self.assertEqual(
            run("y=sscanf('42alpha','%*d%s');").tolist(),
            [[97.0], [108.0], [112.0], [104.0], [97.0]])
        self.assertEqual(
            run("[v,c]=sscanf('alpha','%c');y=c;").tolist(), [[5.0]])
        self.assertEqual(
            run("[v,c,e]=sscanf('42','%d');y=isempty(e);").tolist(),
            [[1.0]])


class TestD12Deep1422(unittest.TestCase):
    def test_x14_char_matrix_rows(self):
        self.assertEqual(
            run("y=hex2dec(char('FF','0A'));").tolist(),
            [[255.0], [10.0]])
        self.assertEqual(
            run("y=hex2dec(['FF';'0A';'01';'02';'03']);").tolist(),
            [[255.0], [10.0], [1.0], [2.0], [3.0]])
        self.assertEqual(
            run("y=size(hex2dec(['FF';'0A';'01']));").tolist(),
            [[3.0, 1.0]])
        self.assertEqual(
            run("y=sum(hex2dec(['FF';'0A']));").tolist(), [[265.0]])
        self.assertEqual(
            run("y=base2dec(['1B';'10';'0A'],12);").tolist(),
            [[23.0], [12.0], [10.0]])

    def test_x14_space_padded_rows(self):
        self.assertEqual(
            run("y=hex2dec(char('FF','A'));").tolist(),
            [[255.0], [10.0]])
        self.assertEqual(
            run("y=hex2dec([' FF';' 0A']);").tolist(),
            [[255.0], [10.0]])
        self.assertEqual(
            run("y=bin2dec(char('101','10'));").tolist(),
            [[5.0], [2.0]])

    def test_x14_literal_prefix_suffix(self):
        self.assertEqual(run("y=hex2dec('0xFF');").tolist(), [[255.0]])
        self.assertEqual(
            run("y=hex2dec(['0xFF';'0x0A']);").tolist(),
            [[255.0], [10.0]])
        self.assertEqual(run("y=bin2dec('0b101');").tolist(), [[5.0]])
        self.assertEqual(
            run("y=bin2dec('0b11111111s8');").tolist(), [[-1.0]])


class TestD14Deep1422(unittest.TestCase):
    def test_x15_scanset_forms(self):
        self.assertEqual(run("y=sscanf('summer ','%[mus]');"), "summ")
        self.assertEqual(run("y=sscanf(']a]b','%[]a]');"), "]a]")
        self.assertEqual(run("y=sscanf('a-b-c','%[a-]');"), "a-")
        self.assertEqual(
            run("y=sscanf('ABCdef','%[A-Z]%[a-z]');"), "ABCdef")
        self.assertEqual(
            run("y=sscanf('abc123def','%[^0-9]%d%[^0-9]');").tolist(),
            [[97.0], [98.0], [99.0], [123.0],
             [100.0], [101.0], [102.0]])

    def test_x15_suppression_literal_cycle(self):
        self.assertEqual(
            run("y=sscanf('alpha42','%*[a-z]%d');").tolist(),
            [[42.0]])
        self.assertEqual(
            run("y=sscanf('42alpha','%*d%[a-z]');").tolist(),
            [[97.0], [108.0], [112.0], [104.0], [97.0]])
        self.assertEqual(
            run("y=sscanf('a=1;b=2;','%[a-z]=%d;');").tolist(),
            [[97.0], [1.0], [98.0], [2.0]])
        self.assertEqual(run("y=sscanf('LevelA','Level%[A-Z]');"), "A")

    def test_x15_count_is_conversions(self):
        # غلام: want شمارش گام ۱۳۷۵ خطای اوراکل بود؛ درستش ۲ است
        self.assertEqual(
            run("[v,c]=sscanf('alpha42','%[a-z]%d');y=c;").tolist(),
            [[2.0]])
        self.assertEqual(
            run("[v,c]=sscanf('alpha','%[a-z]');y=c;").tolist(),
            [[1.0]])
        self.assertEqual(
            run("[v,c]=sscanf('alpha beta','%s');y=c;").tolist(),
            [[2.0]])
        self.assertEqual(
            run("[v,c]=sscanf('5 strings and 4 spaces',"
                "'%d%s%s%d%s');y=c;").tolist(), [[5.0]])

    def test_x15_nomatch_sizea_column_order(self):
        self.assertEqual(run("y=sscanf('42alpha','%[a-z]');"), "")
        self.assertEqual(
            run("[v,c,e,nx]=sscanf('42alpha','%[a-z]');"
                "y=[c nx];").tolist(), [[0.0, 1.0]])
        self.assertEqual(
            run("y=sscanf('alpha42','%[a-z]',2);"), "alpha")
        self.assertEqual(
            run("y=sscanf('kap2','%[a-z]%d',[2 2]);").tolist(),
            [[107.0, 112.0], [97.0, 2.0]])
        self.assertEqual(run("y=sscanf(['ab';'cd'],'%s');"), "acbd")


if __name__ == "__main__":
    unittest.main()
