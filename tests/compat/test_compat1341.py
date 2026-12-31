#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1341 guard (Lane 1, corpus/compatibility): fuzz1320
pinned class D17 (42 cases, the largest remaining after the
step-1338 oracle correction 556 -> 514) plus fuzz1338 N01
(24 cases) shared one root cause: a multirow char matrix
collapsed to its first row in upper/lower/reverse/strtrim/
deblank, sprintf %s, strlength and convertCharsToStrings.

Documented semantics applied: upper/lower/strtrim/deblank act
per row and keep a char matrix; sprintf %s consumes each row;
strlength and reverse and convertCharsToStrings convert
row-wise like string() (one element per row, trailing blank
padding trimmed), so strlength(['cat   ';'giraffe']) is
[3;7], not the fuzz1320 oracle's padded width, and
reverse(['ab';'c ']) is the char matrix ['ba';'c '], not the
oracle's padding-first reversal.  Those 12 oracle cases are
corrected, not coded to; the other 30 D17 cases and all 24
N01 cases close by code.  No MATLAB code copied; expected
values are the documented row-wise contracts above.
"""
import unittest

import mr


def raw(src):
    return mr.run_source(src).env["y"]


class TestCharMatrixRows1341(unittest.TestCase):
    def test_upper_lower_keep_matrix(self):
        y = raw("y=upper(['ab';'cd']);")
        self.assertIsInstance(y, mr.CharArray)
        self.assertEqual(y.rows, ("AB", "CD"))
        y = raw("y=lower(['AB';'CD']);")
        self.assertEqual(y.rows, ("ab", "cd"))
        # unequal rows: padding preserved, shape kept
        y = raw("y=upper(['a';'bcd']);")
        self.assertEqual(y.rows, ("A  ", "BCD"))

    def test_reverse_per_row(self):
        y = raw("y=reverse(['ab';'cd']);")
        self.assertIsInstance(y, mr.CharArray)
        self.assertEqual(y.rows, ("ba", "dc"))
        # padding trimmed before reversing, re-padded after
        y = raw("y=reverse(['ab';'c ']);")
        self.assertEqual(y.rows, ("ba", "c "))

    def test_strtrim_deblank_per_row(self):
        y = raw("y=strtrim([' a ';' b ']);")
        self.assertIsInstance(y, mr.CharArray)
        self.assertEqual(y.rows, ("a", "b"))
        y = raw("y=deblank(['a  ';'b ']);")
        self.assertIsInstance(y, mr.CharArray)
        self.assertEqual(y.rows, ("a", "b"))
        y = raw("y=strtrim([' aa';'b  ']);")
        self.assertEqual(y.rows, ("aa", "b "))

    def test_sprintf_consumes_each_row(self):
        self.assertEqual(raw("y=sprintf('%s|',['ab';'cd']);"),
                         "ab|cd|")
        self.assertEqual(raw("y=sprintf('%s|',['ab';'c ']);"),
                         "ab|c|")

    def test_strlength_per_row(self):
        y = raw("y=strlength(['ab';'cd']);")
        self.assertEqual(y.tolist(), [[2.0], [2.0]])
        y = raw("y=strlength(['cat   ';'giraffe']);")
        self.assertEqual(y.tolist(), [[3.0], [7.0]])

    def test_convert_chars_to_strings_per_row(self):
        y = raw("y=convertCharsToStrings(['ab';'cd']);")
        self.assertIsInstance(y, mr.StringArray)
        self.assertEqual(y.data, [["ab"], ["cd"]])
        y = raw("y=size(convertCharsToStrings(['ab';'cd']));")
        self.assertEqual(y.tolist(), [[2.0, 1.0]])

    def test_single_row_controls_unchanged(self):
        self.assertEqual(raw("y=upper('ab');"), "AB")
        self.assertEqual(raw("y=reverse('abc');"), "cba")
        self.assertEqual(raw("y=strtrim(' a ');"), "a")
        self.assertEqual(raw("y=deblank('a  ');"), "a")
        self.assertEqual(raw("y=sprintf('%s|','ab');"), "ab|")
        self.assertEqual(raw("y=strlength('abc');").tolist(),
                         [[3.0]])
        y = raw("y=convertCharsToStrings('ab');")
        self.assertEqual(y.data, [["ab"]])

    def test_string_and_cell_controls_unchanged(self):
        y = raw('y=upper(["ab";"cd"]);')
        self.assertEqual(y.data, [["AB"], ["CD"]])
        y = raw("y=upper({'ab';'cd'});")
        self.assertEqual(y.data, [["AB"], ["CD"]])
        y = raw('y=strlength(["ab";"cde"]);')
        self.assertEqual(y.tolist(), [[2.0], [3.0]])


if __name__ == "__main__":
    unittest.main()
