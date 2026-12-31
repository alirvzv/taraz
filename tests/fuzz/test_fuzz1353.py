#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1353 guard: extractBetween D04 deep (Lane 4).

Witness: fuzz/fuzz1353.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 3,921 elements, 532 mismatches, green 1,180, D04 40
unchanged; corrected pinned 440 (D05 oracle error 42 and O01
oracle-uncertain 50 excluded).  Extension 228 cases: E01 adjacent
surface 48/48 green (string scalar/array single match, cellstr,
numeric positions scalar and per-element, Boundaries, pattern
boundaries returning every match, erase/replaceBetween multi,
per-element boundary arrays, extractBefore first occurrence);
D04 deep X01 char multi 48, X02 string multi 36, X03 shapes 36,
all failing; new N06 single-match char vector returns plain char
instead of the documented 1x1 cell, 36 failing.  O03
oracle-uncertain 20 of 24 (array-element multi expansion,
no-match shape, nested, overlapping same-delimiter), not pinned.
"""
import unittest

import mr


def run(src):
    return mr.run_source(src).env["y"]


class TestExtractBetweenGreen1353(unittest.TestCase):
    def test_string_single_and_array(self):
        self.assertEqual(run('y=extractBetween("a[x]b","[","]");').data,
                         [["x"]])
        self.assertEqual(
            run('y=extractBetween(["a[x]b";"c[y]d"],"[","]");').data,
            [["x"], ["y"]])
        self.assertEqual(run("y=extractBetween({'a[x]b','c[y]d'},"
                             "'[',']');").data, [["x", "y"]])

    def test_numeric_and_boundaries(self):
        self.assertEqual(
            run('y=extractBetween(["Edgar Allen Poe";'
                '"Louisa May Alcott"],[7;8],[11;10]);').data,
            [["Allen"], ["May"]])
        self.assertEqual(
            run('y=extractBetween("a[x]b","[","]",'
                "'Boundaries','inclusive');").data, [["[x]"]])

    def test_pattern_boundary_multi_already(self):
        self.assertEqual(
            run("y=extractBetween('a[x]b[y]c',\"[\"|\"<\",\"]\"|\">\");")
            .data, [["x"], ["y"]])
        self.assertEqual(run("y=eraseBetween('a[x]b[y]c','[',']');"),
                         "a[]b[]c")


# closed step 1357 (ext/phase): no longer expectedFailure
class TestExtractBetweenDefects1353(unittest.TestCase):
    def test_x01_char_multi(self):
        got = run("y=extractBetween('a[x]b[y]c','[',']');")
        self.assertEqual(got.data, [["x"], ["y"]])

    def test_x02_string_multi(self):
        got = run('y=extractBetween("a[x]b[y]c","[","]");')
        self.assertEqual(got.data, [["x"], ["y"]])

    def test_x03_same_delimiter_multi(self):
        got = run("y=extractBetween('a--x--b--y--c','--','--');")
        self.assertEqual(got.data, [["x"], ["y"]])

    def test_n06_char_single_cell(self):
        got = run("y=extractBetween('a[x]b','[',']');")
        self.assertEqual(got.data, [["x"]])

    def test_n06_char_numeric_cell(self):
        got = run("y=extractBetween('mushrooms, peppers, and onions',"
                  "12,18);")
        self.assertEqual(got.data, [["peppers"]])


if __name__ == "__main__":
    unittest.main()
