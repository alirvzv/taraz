#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1433 guard (Lane 1, compatibility): depth of fuzz1320
D01 + D04.  The classes themselves closed at steps 1347/1357
(fuzz1320 rerun at this step: D01 0/40, D04 0/40); two
documented holes in the same families remained.

D01: MathWorks pattern page documents pat = pattern(txt) as a
literal pattern composing with + and |; the name pattern was
the antenna function here and rejected text.  Probe before:
0/12, after: 12/12.  Antenna pattern(ant,freq,az,el) is
unchanged.

D04: extractBetween on a non-scalar array returned only the
first match per element (literal boundaries) or errored
(pattern boundaries).  MATLAB requires every element to
contain the same number of substrings (documented error text
in MathWorks Answers) and returns all matches expanding in
the first dimension (tall-array note on the reference page).
Probe before: multi-match 0/5 and unequal-count error 0/3;
after: 5/5 and 3/3.  Scalar, numeric-position and no-match
forms keep their previous behaviour.

Octave 8.4.0 on this machine has none of extractBetween,
lettersPattern or pattern (exist == 0), so the oracle is the
MathWorks documentation only.  No MATLAB code copied.
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env["y"]


def data(src):
    v = run(src)
    if isinstance(v, np.ndarray):
        return v.tolist()
    return getattr(v, "data", getattr(v, "rows", v))


class TestPatternLiteral1433(unittest.TestCase):
    def test_pattern_txt_class_and_literal(self):
        self.assertEqual(data("y=class(pattern('a'));"), "pattern")
        self.assertEqual(data('y=class(pattern("a"));'), "pattern")
        # literal text is escaped, not a regex
        self.assertEqual(data("y=extract('x.y',pattern('.'));"),
                         [["."]])
        self.assertEqual(data("y=count('a.b.c',pattern('.'));"),
                         [[2.0]])
        self.assertEqual(data("y=contains('abc',pattern('b'));"),
                         [[True]])

    def test_pattern_txt_composes(self):
        self.assertEqual(
            data("y=matches('a1',pattern('a')+digitsPattern);"),
            [[True]])
        self.assertEqual(
            data("y=matches('a1',digitsPattern+pattern('a'));"),
            [[False]])
        self.assertEqual(
            data("y=extract('a1 b2',pattern('a')|pattern('b'));"),
            [["a"], ["b"]])
        self.assertEqual(
            data("y=matches('ab',pattern('a')+pattern('b'));"),
            [[True]])
        self.assertEqual(
            data('y=class(pattern(\'a\')+"-"+digitsPattern);'),
            "pattern")
        self.assertEqual(data("y=replace('a1',pattern('a'),'z');"),
                         "z1")
        self.assertEqual(
            data("y=extractBetween('a[x]b[y]c',pattern('['),"
                 "pattern(']'));"),
            [["x"], ["y"]])

    def test_antenna_pattern_unchanged(self):
        v = data("y=pattern(dipole(),75e6,0,0);")
        self.assertEqual(len(v), 1)
        self.assertEqual(len(v[0]), 1)


class TestExtractBetweenArray1433(unittest.TestCase):
    def test_array_all_matches_first_dim(self):
        self.assertEqual(
            data('y=extractBetween(["a[x]b[y]";"c[z]d[w]"],'
                 '"[","]");'),
            [["x"], ["y"], ["z"], ["w"]])
        self.assertEqual(
            data('y=extractBetween(["a[x]b[y]" "c[z]d[w]"],'
                 '"[","]");'),
            [["x", "z"], ["y", "w"]])
        self.assertEqual(
            data("y=extractBetween({'a[x]b[y]','c[z]d[w]'},"
                 "'[',']');"),
            [["x", "z"], ["y", "w"]])
        self.assertEqual(
            data('y=extractBetween(["a[x]b[y]";"c[z]d[w]"],'
                 '"[","]",\'Boundaries\',\'inclusive\');'),
            [["[x]"], ["[y]"], ["[z]"], ["[w]"]])

    def test_array_pattern_boundary_all_matches(self):
        self.assertEqual(
            data('y=extractBetween(["a1x2b3y4";"c5z6d7w8"],'
                 "digitsPattern,digitsPattern);"),
            [["x"], ["y"], ["z"], ["w"]])
        self.assertEqual(
            data('y=extractBetween(["a[x]b[y]";"c[z]d[w]"],'
                 '["[";"["],["]";"]"]);'),
            [["x"], ["y"], ["z"], ["w"]])

    def test_array_unequal_counts_error(self):
        for src in (
                'y=extractBetween(["a[x]b[y]";"c[z]d"],"[","]");',
                'y=extractBetween(["a[x]b";"c"],"[","]");',
                "y=extractBetween({'a[x]b[y]','c[z]d'},'[',']');"):
            with self.assertRaises(Exception, msg=src):
                run(src)

    def test_adjacent_forms_unchanged(self):
        self.assertEqual(
            data("y=extractBetween('a[x]b[y]c','[',']');"),
            [["x"], ["y"]])
        self.assertEqual(
            data('y=extractBetween(["a[x]b";"c[y]d"],"[","]");'),
            [["x"], ["y"]])
        self.assertEqual(
            data('y=extractBetween(["Edgar Allen Poe";'
                 '"Louisa May Alcott"],[7;8],[11;10]);'),
            [["Allen"], ["May"]])
        self.assertEqual(
            data('y=extractBetween(["a[x]b";"c(y)d"],'
                 '["[";"("],["]";")"]);'),
            [["x"], ["y"]])


if __name__ == "__main__":
    unittest.main()
