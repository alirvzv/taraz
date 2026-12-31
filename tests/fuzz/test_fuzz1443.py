#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1443 guard: D10/D19 remainder deepened, sscanf %i base
detection and size modifiers pinned (Lane 4).

Witness: fuzz/fuzz1443.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 4,592 elements, 184 mismatches, D10 still 40 and
D19 still 24 against the step-1320 oracle.  Extension 153
cases: V10 kind-0 D10 shapes with corrected wants 10/10 green,
V19 original D19 shapes with corrected wants 24/24 green, E14
documented adjacent surface 51/51 green, X18 sscanf %i base
detection 20/24 failing (4 plain-decimal controls green), X19
sscanf size modifiers 20/20 failing, O15 oracle-uncertain
24/24 mismatching their hypotheses, not pinned.  Octave 8.4.0
differential 14/14; compose does not exist in Octave.

Oracle verdicts:
  - D10 is oracle error.  Documented compose is row-wise:
    operators consumed by one input array are unavailable to
    the following arrays and excess columns repeat formatSpec
    as an additional column, so compose('%d-%d',[42 96],
    [97 44]) is {'42-96','97-44'}, never element-paired.  The
    30 mixed/scalar-broadcast D10 shapes re-apply '%d' to text
    under the repeat rule and Taraz errors; whether MATLAB
    errors or overrides is undocumented, so they stay
    uncertain and unpinned.  Do NOT implement element pairing.
  - D19 is oracle error.  A sscanf format with only character
    conversions (%s/%c/%[...]) returns a char row vector with
    pieces concatenated; numeric codes appear only when a
    numeric conversion is mixed in, even suppressed.  Do NOT
    "fix" %s-only to return codes.
  - X18 is a proven real defect: %i must detect base (0x hex,
    leading-0 octal; MathWorks Answers '0135' -> 93, Octave
    agrees), Taraz reads plain decimal.  Signed %i is
    excluded, Octave itself is inconsistent there.
  - X19 is a proven real defect: single-letter size modifiers
    (%ld long, %hd short, %lg double) are documented in the
    MATLAB sscanf reference and accepted by Octave; Taraz
    rejects every one.  Doubled modifiers stay uncertain.
"""
import unittest

import numpy as np

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def num(src):
    return np.asarray(run(src), dtype=float).tolist()


class TestD10D19Retired1443(unittest.TestCase):
    def test_d10_rowwise_not_element_paired(self):
        # غلام: سطر نخست هر دو عملگر را می‌خورد، دومی ستون تازه است
        self.assertEqual(
            run("y=compose('%d-%d',[42 96],[97 44]);").data,
            [["42-96", "97-44"]])
        self.assertEqual(
            run('y=compose("%d-%d",[1;2],[3;4]);').data,
            [["1-3"], ["2-4"]])
        self.assertEqual(
            run("y=compose('%f %f %d %s',[1.5 2.5],[3],\"x\");").data,
            [["1.500000 2.500000 3 x"]])

    def test_d19_s_only_returns_char(self):
        # غلام: ‏%s فقط‌نویسه‌ای چسبیده و بی‌جداکننده، کلاس char
        self.assertEqual(run("y=sscanf('mu lambda','%s');"),
                         "mulambda")
        self.assertEqual(run("y=sscanf('mu lambda','%s %s');"),
                         "mulambda")
        self.assertEqual(run("y=class(sscanf('mu','%s'));"), "char")
        # غلام: تبدیل عددی سرکوب‌شده هم خروجی را عددی می‌کند
        self.assertEqual(num("y=sscanf('12 abc','%*d %s');"),
                         [[97.0], [98.0], [99.0]])

    def test_compose_documented_adjacent(self):
        # غلام: مختلط فقط حقیقی، پرچم و دقت و گریز مستند
        self.assertEqual(run("y=compose('%d',3+4i);").data, [["3"]])
        self.assertEqual(run("y=compose('%.2s',\"alpha\");").data,
                         [["al"]])
        self.assertEqual(run("y=compose('%#x',255);").data,
                         [["0xff"]])
        self.assertEqual(run("y=compose('\\x5A');").data, [["Z"]])
        self.assertEqual(run("y=compose('%bx',pi);").data,
                         [["400921fb54442d18"]])
        self.assertEqual(run("y=compose('%s','ab');").data, [["ab"]])
        self.assertEqual(
            num("y=size(compose('%d',zeros(0,3)));"), [[0.0, 3.0]])
        # غلام: نوع دادهٔ مستند فقط عددی و منطقی و نویسه و رشته است
        with self.assertRaises(Exception):
            run("y=compose('%s',datetime(2024,1,2));")
        with self.assertRaises(Exception):
            run("y=compose([\"%d\" \"%s\"],1);")

    def test_sscanf_documented_adjacent(self):
        # غلام: عرض و آمیختهٔ نویسه‌ای و سرکوب و لفظی سبز می‌مانند
        self.assertEqual(run("y=sscanf('abcdef ghi','%2s');"),
                         "abcdefghi")
        self.assertEqual(run("y=sscanf('ab cd','%s%c');"), "ab cd")
        self.assertEqual(run("y=sscanf('mu lambda','%*s %s');"),
                         "lambda")
        self.assertEqual(num("y=sscanf('x=42','x=%d');"), [[42.0]])
        self.assertEqual(num("y=sscanf('12345','%2d');"),
                         [[12.0], [34.0], [5.0]])
        self.assertEqual(
            num("[a,c,e,n]=sscanf('mu lambda','%s');"
                "y=[c n length(e)];"),
            [[2.0, 10.0, 0.0]])
        self.assertEqual(
            num("[a,c,e,n]=sscanf('42 abc','%d %d');y=[a' c n];"),
            [[42.0, 1.0, 4.0]])


class TestSscanfIBaseX18(unittest.TestCase):
    # غلام: X18 در گام ۱۴۴۶ بسته شد، پین‌ها برداشته شدند
    def test_i_hex_prefix(self):
        self.assertEqual(num("y=sscanf('0x1F','%i');"), [[31.0]])
        self.assertEqual(num("y=sscanf('0X1f','%i');"), [[31.0]])

    def test_i_octal_prefix(self):
        self.assertEqual(num("y=sscanf('010','%i');"), [[8.0]])
        self.assertEqual(num("y=sscanf('0135','%i');"), [[93.0]])

    def test_i_mixed_cycle_and_octal_stop(self):
        self.assertEqual(
            num("y=sscanf('0x10 010 42','%i %i %i');"),
            [[16.0], [8.0], [42.0]])
        self.assertEqual(num("y=sscanf('08','%i');"),
                         [[0.0], [8.0]])


class TestSscanfModifiersX19(unittest.TestCase):
    # غلام: X19 در گام ۱۴۴۶ بسته شد، پین‌ها برداشته شدند
    def test_long_integer_modifiers(self):
        self.assertEqual(num("y=sscanf('42','%ld');"), [[42.0]])
        self.assertEqual(num("y=sscanf('42','%li');"), [[42.0]])
        self.assertEqual(num("y=sscanf('42','%lu');"), [[42.0]])
        self.assertEqual(num("y=sscanf('ff','%lx');"), [[255.0]])
        self.assertEqual(num("y=sscanf('17','%lo');"), [[15.0]])

    def test_short_modifiers(self):
        self.assertEqual(num("y=sscanf('42','%hd');"), [[42.0]])
        self.assertEqual(num("y=sscanf('42','%hu');"), [[42.0]])

    def test_float_modifiers(self):
        self.assertEqual(num("y=sscanf('3.5','%lf');"), [[3.5]])
        self.assertEqual(num("y=sscanf('3.5','%lg');"), [[3.5]])
        self.assertEqual(num("y=sscanf('3.5','%le');"), [[3.5]])


if __name__ == "__main__":
    unittest.main()
