#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1357 guard (Lane 1, compatibility): fuzz1353 classes
D04 + N06 closed.  Documented extractBetween semantics
(MathWorks reference page, crawled 2026-12-31; no live MATLAB
on this machine, Octave has no string class): every
non-overlapping start/end pair in scalar text is returned
expanding in the first dimension; output is a string array
for string input and otherwise a cell array of character
vectors, so a single char-vector match is a 1x1 cell
({'peppers'} in the documented example), never plain char.
Numeric positions are inclusive by default; 'Boundaries'
forces inclusive/exclusive for either form.

Measured with the exact fuzz/fuzz1353.py script (seed
13531353, primary rerun of fuzz1320 seed 13201320):
D04 40 -> 0, X01 48 -> 0, X02 36 -> 0, X03 36 -> 0,
N06 36 -> 0, E01 adjacent green 48/48 unchanged, primary
mismatches 532 -> 492, O03 oracle-uncertain 20 -> 16
(nested delimiters now match the first-end-closes guess;
array-element expansion, no-match shape and overlapping
same-delimiter scanning stay unpinned).  Non-scalar input
keeps its shape with one result per element, as before.
No MATLAB code copied; expected values are the documented
contracts above.
"""
import unittest

import mr


def run(src):
    return mr.run_source(src).env["y"]


class TestExtractBetweenMulti1357(unittest.TestCase):
    def test_char_multi_column_cell(self):
        self.assertEqual(
            run("y=extractBetween('a[x]b[y]c','[',']');").data,
            [["x"], ["y"]])
        self.assertEqual(
            run("y=extractBetween('<a>x<b>y<c>','<','>');").data,
            [["a"], ["b"], ["c"]])
        self.assertEqual(
            run("y=class(extractBetween('a[x]b[y]c','[',']'));"),
            "cell")

    def test_string_multi_column_string(self):
        self.assertEqual(
            run('y=extractBetween("a[x]b[y]c","[","]");').data,
            [["x"], ["y"]])
        self.assertEqual(
            run('y=size(extractBetween("a[x]b[y]c","[","]"));')
            .tolist(), [[2.0, 1.0]])

    def test_boundaries_and_delimiter_shapes(self):
        self.assertEqual(
            run("y=extractBetween('a[x]b[y]c','[',']',"
                "'Boundaries','inclusive');").data,
            [["[x]"], ["[y]"]])
        self.assertEqual(
            run("y=extractBetween('a--x--b--y--c','--','--');")
            .data, [["x"], ["y"]])
        self.assertEqual(
            run("y=extractBetween('a[]b[]c','[',']');").data,
            [[""], [""]])
        self.assertEqual(
            run("y=extractBetween('[a][b]','[',']');").data,
            [["a"], ["b"]])
        self.assertEqual(
            run("y=extractBetween('BEGIN a END BEGIN b END',"
                "'BEGIN ',' END');").data, [["a"], ["b"]])


class TestExtractBetweenSingleCharCell1357(unittest.TestCase):
    def test_char_single_is_1x1_cell(self):
        self.assertEqual(
            run("y=extractBetween('a[x]b','[',']');").data,
            [["x"]])
        self.assertEqual(
            run("y=class(extractBetween('a[x]b','[',']'));"),
            "cell")

    def test_char_numeric_positions_cell(self):
        # documented example shape: {'peppers'}
        self.assertEqual(
            run("y=extractBetween('mushrooms, peppers, and "
                "onions',12,18);").data, [["peppers"]])
        self.assertEqual(
            run("y=extractBetween('xay',1,3,'Boundaries',"
                "'exclusive');").data, [["a"]])
        self.assertEqual(
            run("y=extractBetween('a[x]b','[',']','Boundaries',"
                "'inclusive');").data, [["[x]"]])


class TestExtractBetweenAdjacentGreen1357(unittest.TestCase):
    def test_array_inputs_keep_shape(self):
        self.assertEqual(
            run('y=extractBetween(["a[x]b";"c[y]d"],"[","]");')
            .data, [["x"], ["y"]])
        self.assertEqual(
            run("y=extractBetween({'a[x]b','c[y]d'},'[',']');")
            .data, [["x", "y"]])
        self.assertEqual(
            run('y=extractBetween(["Edgar Allen Poe";'
                '"Louisa May Alcott"],[7;8],[11;10]);').data,
            [["Allen"], ["May"]])

    def test_pattern_boundary_and_siblings_unchanged(self):
        self.assertEqual(
            run("y=extractBetween('a[x]b[y]c',\"[\"|\"<\","
                "\"]\"|\">\");").data, [["x"], ["y"]])
        self.assertEqual(run("y=eraseBetween('a[x]b[y]c','[',']');"),
                         "a[]b[]c")
        self.assertEqual(run("y=extractBefore('a]b]c',']');"), "a")


if __name__ == "__main__":
    unittest.main()
