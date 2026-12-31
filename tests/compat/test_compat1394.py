#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1394 (Lane 1, compat): close fuzz1320 D18 wildcardPattern.

Documented MATLAB semantics (MathWorks wildcardPattern page, as
recorded in notes/fuzz/fuzz1320-fa.md D18): bare wildcardPattern
matches exactly one character, wildcardPattern(n) exactly n, and
wildcardPattern(min,max) between min and max (max may be Inf).
Before this step Taraz used a greedy zero-or-more fragment, so
extract('abc',wildcardPattern) gave {'abc';''}, count gave 2,
matches('',wildcardPattern) was true, and the (n)/(min,max)
forms were rejected outright (fuzz1326 pin).  The same bounds
parser also crashed with OverflowError on digitsPattern(1,inf)
instead of accepting the documented Inf max.
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env["y"]


def num(src):
    return np.asarray(run(src), dtype=float).tolist()


def cell(src):
    return run(src).data


class TestWildcard1394(unittest.TestCase):
    def test_bare_is_single_character(self):
        self.assertEqual(cell("y=extract('abc',wildcardPattern);"),
                         [["a"], ["b"], ["c"]])
        self.assertEqual(num("y=count('abc',wildcardPattern);"),
                         [[3.0]])
        self.assertEqual(num("y=matches('a',wildcardPattern);"),
                         [[1.0]])
        self.assertEqual(num("y=matches('abc',wildcardPattern);"),
                         [[0.0]])
        self.assertEqual(num("y=matches('',wildcardPattern);"),
                         [[0.0]])
        self.assertEqual(run("y=replace('abc',wildcardPattern,'#');"),
                         "###")
        self.assertEqual(cell("y=split('abc',wildcardPattern);"),
                         [[""], [""], [""], [""]])
        self.assertEqual(num("y=contains('abc',wildcardPattern);"),
                         [[1.0]])
        self.assertEqual(num("y=contains('',wildcardPattern);"),
                         [[0.0]])

    def test_exact_n(self):
        self.assertEqual(
            cell("y=extract('abcd',wildcardPattern(2));"),
            [["ab"], ["cd"]])
        self.assertEqual(num("y=count('abcde',wildcardPattern(2));"),
                         [[2.0]])
        self.assertEqual(num("y=matches('ab',wildcardPattern(2));"),
                         [[1.0]])
        self.assertEqual(num("y=matches('',wildcardPattern(0));"),
                         [[1.0]])

    def test_min_max_and_inf(self):
        self.assertEqual(
            cell("y=extract('abcd',wildcardPattern(1,2));"),
            [["ab"], ["cd"]])
        self.assertEqual(
            cell("y=extract('abcd',wildcardPattern(1,inf));"),
            [["abcd"]])
        self.assertEqual(
            num("y=matches('',wildcardPattern(0,inf));"), [[1.0]])
        self.assertEqual(
            num("y=matches('abcd',wildcardPattern(0,inf));"),
            [[1.0]])
        # غلام: کران Inf برای بقیهٔ سازنده‌های pattern هم مستند
        # است و پیش‌تر OverflowError خام می‌داد، نه خطای تمیز.
        self.assertEqual(
            cell("y=extract('a123b',digitsPattern(1,inf));"),
            [["123"]])

    def test_composed_forms_still_work(self):
        # غلام: asManyOfPattern روی تک‌نویسه باید صفر-یا-بیشتر
        # کل رشته شود؛ این همان راه مستند گرفتن همه‌چیز است.
        self.assertEqual(
            num("y=matches('a1b2',asManyOfPattern(wildcardPattern));"),
            [[1.0]])
        self.assertEqual(
            cell("y=extract('<x>',\"<\"+wildcardPattern+\">\");"),
            [["<x>"]])
        self.assertEqual(run("y=class(wildcardPattern);"), "pattern")

    def test_bad_bounds_are_eval_errors(self):
        for src in ("y=wildcardPattern(-1);",
                    "y=wildcardPattern(1.5);",
                    "y=wildcardPattern(inf);",
                    "y=wildcardPattern(3,2);",
                    "y=wildcardPattern(1,2,3);",
                    "y=digitsPattern(inf);"):
            with self.assertRaises(mr.EvalError, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
