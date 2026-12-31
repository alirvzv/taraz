#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1446 guard (Lane 1 compat): sscanf %i base detection
(fuzz1443 X18) and single-letter size modifiers h/l (X19).

Witness numbers: before this step X18 mismatched 20/24 (the 4
plain-decimal controls were green) and X19 mismatched 20/20;
after, both are 0 (notes/compat/compat1446-fa.md).  Oracles:
MathWorks sscanf reference (%i is signed integer in decimal,
octal or hex; %hd short, %ld long, %lg double) and MathWorks
Answers ('0135' under %i is 93), GNU Octave 8.4.0 differential
on this machine for the edge shapes (width truncation, bare
0x, octal stop, modifier families, doubled/h-float/wide-char
rejection).

Deliberately NOT pinned: signed hex/octal under %i (Octave
itself reads -010 as -10 and +0x10 as 0, so the signed oracle
is uncertain; signed decimal keeps its prior behaviour) and
any saturation/truncation for %ld/%hd (read as unmodified,
exactly like %d today; the 32/64-bit saturation question
stays open in fuzz1443 O15).
"""
import unittest

import numpy as np

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def num(src):
    return np.asarray(run(src), dtype=float).tolist()


class TestSscanfIBase1446(unittest.TestCase):
    def test_i_hex_prefix(self):
        # غلام: ‏0x و 0X هگزند، نه صفر دهدهی
        self.assertEqual(num("y=sscanf('0x1F','%i');"), [[31.0]])
        self.assertEqual(num("y=sscanf('0X1f','%i');"), [[31.0]])
        self.assertEqual(num("y=sscanf('0xff','%i');"), [[255.0]])

    def test_i_octal_prefix(self):
        # غلام: صفر پیشرو اکتال است (0135 سند پاسخ مت‌ورکس)
        self.assertEqual(num("y=sscanf('010','%i');"), [[8.0]])
        self.assertEqual(num("y=sscanf('0135','%i');"), [[93.0]])
        self.assertEqual(num("y=sscanf('0777','%i');"), [[511.0]])

    def test_i_mixed_cycle_and_octal_stop(self):
        # غلام: چرخهٔ قالب و توقف اکتال روی ۸ و ۹
        self.assertEqual(
            num("y=sscanf('0x10 010 42','%i %i %i');"),
            [[16.0], [8.0], [42.0]])
        self.assertEqual(num("y=sscanf('08','%i');"),
                         [[0.0], [8.0]])
        self.assertEqual(num("y=sscanf('018','%i');"),
                         [[1.0], [8.0]])
        self.assertEqual(
            num("[a,c,e,n]=sscanf('08','%i');y=[a' c n];"),
            [[0.0, 8.0, 2.0, 3.0]])

    def test_i_plain_decimal_unchanged(self):
        # غلام: دهدهی ساده و علامت‌دار دهدهی دست‌نخورده
        self.assertEqual(num("y=sscanf('42','%i');"), [[42.0]])
        self.assertEqual(num("y=sscanf('-42','%i');"), [[-42.0]])
        self.assertEqual(num("y=sscanf('+42','%i');"), [[42.0]])
        self.assertEqual(num("y=sscanf('0','%i');"), [[0.0]])

    def test_i_width_and_suppress(self):
        # غلام: پهنا میدان را پیش از تشخیص مبنا می‌برد و
        # سرکوب‌شده هم هگز را کامل مصرف می‌کند (شاهد Octave)
        self.assertEqual(num("y=sscanf('0x1F','%2i');"),
                         [[0.0], [1.0]])
        self.assertEqual(num("y=sscanf('0x1F','%3i');"), [[1.0]])
        self.assertEqual(num("y=sscanf('010','%2i');"),
                         [[1.0], [0.0]])
        self.assertEqual(num("y=sscanf('0x10 7','%*i %d');"),
                         [[7.0]])
        self.assertEqual(num("y=sscanf('0x','%i');"), [[0.0]])


class TestSscanfModifiers1446(unittest.TestCase):
    def test_long_integer_modifiers(self):
        # غلام: ‏l روی صحیح‌ها مثل بی‌اصلاح‌گر خوانده می‌شود
        self.assertEqual(num("y=sscanf('42','%ld');"), [[42.0]])
        self.assertEqual(num("y=sscanf('42','%li');"), [[42.0]])
        self.assertEqual(num("y=sscanf('42','%lu');"), [[42.0]])
        self.assertEqual(num("y=sscanf('ff','%lx');"), [[255.0]])
        self.assertEqual(num("y=sscanf('FF','%lX');"), [[255.0]])
        self.assertEqual(num("y=sscanf('17','%lo');"), [[15.0]])
        # غلام: ‏%li همان تشخیص مبنای %i را دارد
        self.assertEqual(num("y=sscanf('0x10','%li');"), [[16.0]])
        self.assertEqual(num("y=sscanf('010','%li');"), [[8.0]])
        # غلام: بازهٔ بالای ۳۲ بیت مثل %d کنونی خوانده
        # می‌شود؛ اشباع ساختگی افزوده نشده است
        self.assertEqual(num("y=sscanf('3000000000','%ld');"),
                         [[3000000000.0]])

    def test_short_integer_modifiers(self):
        # غلام: ‏h روی صحیح‌ها مثل بی‌اصلاح‌گر خوانده می‌شود
        self.assertEqual(num("y=sscanf('42','%hd');"), [[42.0]])
        self.assertEqual(num("y=sscanf('42','%hu');"), [[42.0]])
        self.assertEqual(num("y=sscanf('42','%hi');"), [[42.0]])
        self.assertEqual(num("y=sscanf('ff','%hx');"), [[255.0]])
        self.assertEqual(num("y=sscanf('17','%ho');"), [[15.0]])

    def test_float_modifiers(self):
        # غلام: ‏l روی شناورهای مستند مثل بی‌اصلاح‌گر است
        self.assertEqual(num("y=sscanf('3.5','%lf');"), [[3.5]])
        self.assertEqual(num("y=sscanf('3.5','%lg');"), [[3.5]])
        self.assertEqual(num("y=sscanf('3.5','%le');"), [[3.5]])
        self.assertEqual(num("y=sscanf('3.5','%lE');"), [[3.5]])
        self.assertEqual(num("y=sscanf('3.5','%lG');"), [[3.5]])

    def test_modifier_width_and_suppress(self):
        # غلام: اصلاح‌گر بین پهنا و تبدیل می‌نشیند و با
        # سرکوب هم کار می‌کند
        self.assertEqual(num("y=sscanf('12345','%2ld');"),
                         [[12.0], [34.0], [5.0]])
        self.assertEqual(num("y=sscanf('42 7','%*ld %d');"),
                         [[7.0]])

    def test_undocumented_modifiers_rejected(self):
        # غلام: دوتایی و h شناور و l نویسه‌ای نامعتبر
        # می‌مانند (شاهد Octave)؛ حدس زده نمی‌شود
        for fmt, txt in [("%lld", "42"), ("%hhd", "42"),
                         ("%hf", "3.5"), ("%ls", "ab"),
                         ("%lc", "a"), ("%lF", "3.5"),
                         ("%l2d", "42"), ("%l", "42")]:
            with self.assertRaises(Exception, msg=fmt):
                run(f"y=sscanf('{txt}','{fmt}');")


if __name__ == "__main__":
    unittest.main()
