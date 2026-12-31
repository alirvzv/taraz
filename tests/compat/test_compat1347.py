#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1347 guard (Lane 1, corpus/compatibility): fuzz1320
pinned class D01 (40 cases, joint-largest remaining after step
1341) deepened by fuzz1344 X01-X04 (168 cases): MATLAB pattern
values compose with literal text and other patterns using +
(concatenation) and | (alternation), and ~ negates a boundary
pattern.  Documented example: pat = "R" + digitsPattern(4) +
("a"|"b"); text-only alternation "com"|"org" is a pattern too.

Measured with the exact fuzz/fuzz1344.py script: D01 40 -> 0,
X01 48 -> 6, X02 36 -> 0, X03 48 -> 0, X04 36 -> 6, and the
~ half of N03 that needs no missing constructor 24 -> 12.
The 6 X01 remainder is an oracle error (extractBefore with
lettersPattern+digitsPattern on 'xmu36' matches from position 1,
so the text before it is ''), and the 6 X04 remainder is the
pre-existing empty-match behaviour of extract over
asManyOfPattern in the ext consumer, not composition.  No
MATLAB code copied; expected values are the documented
composition contracts above.  Octave has no pattern class, so
no differential check against it is possible.
"""
import unittest

import mr


def raw(src):
    return mr.run_source(src).env["y"]


def cell(src):
    return raw(src).data


class TestPatternComposition1347(unittest.TestCase):
    def test_concat_pattern_pattern(self):
        self.assertEqual(
            cell("y=extract('a1 b22',lettersPattern+digitsPattern);"),
            [["a1"], ["b22"]])
        self.assertEqual(
            raw("y=class(lettersPattern+digitsPattern);"), "pattern")
        self.assertTrue(raw(
            "y=isa(lettersPattern+digitsPattern,'pattern');")[0, 0])
        self.assertTrue(raw(
            "y=matches('abc123',lettersPattern+digitsPattern);")[0, 0])
        self.assertEqual(
            raw("y=erase('a1 b22',lettersPattern+digitsPattern);"),
            " ")
        self.assertEqual(
            raw("y=replace('a1 b22',lettersPattern+digitsPattern,'#');"),
            "# #")
        self.assertTrue(raw(
            "y=startsWith('a1 b',lettersPattern+digitsPattern);")[0, 0])
        self.assertTrue(raw(
            "y=endsWith('b a1',lettersPattern+digitsPattern);")[0, 0])
        self.assertEqual(
            raw("y=insertBefore('a12',lettersPattern+digitsPattern,'X');"),
            "Xa12")

    def test_concat_text_and_pattern(self):
        # the documented example form
        self.assertEqual(
            cell("y=extract('R2020b',\"R\"+digitsPattern(4)+(\"a\"|\"b\"));"),
            [["R2020b"]])
        self.assertEqual(raw("y=class(\"x\"+digitsPattern);"), "pattern")
        self.assertEqual(
            cell("y=extract('8540x 8540y',digitsPattern+\"x\");"),
            [["8540x"]])
        self.assertTrue(raw(
            "y=matches('beta-4785',lettersPattern+\"-\"+digitsPattern);"
        )[0, 0])
        self.assertEqual(
            raw("y=count('grape7479 grape7479',\"grape\"+digitsPattern);")
            [0, 0], 2.0)
        # literal text is literal, not a regex fragment
        self.assertEqual(
            cell("y=extract('a.b axb',\"a.\"+lettersPattern);"),
            [["a.b"]])

    def test_alternation(self):
        self.assertEqual(
            raw("y=count('a1 b2',digitsPattern|lettersPattern);")[0, 0],
            4.0)
        self.assertEqual(
            cell("y=extract('cat dog bird',\"cat\"|\"dog\");"),
            [["cat"], ["dog"]])
        self.assertEqual(
            raw("y=class(\"com\"|\"org\"|\"net\");"), "pattern")
        self.assertEqual(
            raw("y=erase('[1,2]',\",\"|\"]\"|\"[\");"), "12")
        self.assertEqual(
            cell("y=extract('fig 90',\"fig\"|digitsPattern);"),
            [["fig"], ["90"]])
        # + binds tighter than |, as in MATLAB
        self.assertEqual(
            cell("y=extract('rho79 banana',"
                 "lettersPattern+digitsPattern|lettersPattern);"),
            [["rho79"], ["banana"]])

    def test_wrappers_over_composed(self):
        self.assertTrue(raw(
            "y=matches('43',optionalPattern(lettersPattern)"
            "+digitsPattern);")[0, 0])
        self.assertEqual(
            cell("y=extract('Dad divided',"
                 "caseInsensitivePattern(\"d\"+lettersPattern+\"d\"));"),
            [["Dad"], ["divided"]])
        self.assertTrue(raw(
            "y=matches('nu12',"
            "caseSensitivePattern(lettersPattern+digitsPattern));")[0, 0])
        self.assertTrue(raw(
            "y=contains('lambda55',"
            "lookAheadBoundary(lettersPattern+digitsPattern));")[0, 0])
        # composed pattern as an extractBefore boundary
        self.assertEqual(
            raw("y=extractBefore('x a12',lettersPattern+digitsPattern);"),
            "x ")

    def test_negate_boundary(self):
        self.assertEqual(raw("y=class(~textBoundary('start'));"),
                         "pattern")
        self.assertEqual(raw("y=class(~lineBoundary);"), "pattern")
        self.assertEqual(
            raw("y=replace('ab',~textBoundary('start'),'|');"), "a|b|")
        self.assertEqual(
            raw("y=replace('ab',~~textBoundary('start'),'|');"), "|ab")
        with self.assertRaises(Exception):
            raw("y=~lettersPattern;")

    def test_existing_operators_unchanged(self):
        self.assertEqual(raw("y='A'+1;")[0, 0], 66.0)
        self.assertEqual(raw("y=\"a\"+\"b\";").data, [["ab"]])
        self.assertTrue(raw("y=1|0;")[0, 0])
        self.assertEqual(raw("y=class(digitsPattern);"), "pattern")
        with self.assertRaises(Exception):
            raw("y=digitsPattern+1;")
        with self.assertRaises(Exception):
            raw("y=[\"a\" \"b\"]|\"c\";")


if __name__ == "__main__":
    unittest.main()
