#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1382 guard: D11 string curly-brace indexing deep (Lane 4).

Witness: fuzz/fuzz1382.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 4,011 elements, 492 mismatches, green 1,180, D11 36
unchanged (every class unchanged).  Extension 120 cases: E05
adjacent documented surface 48/48 green (() indexing returns a
string, cellstr {} returns char, char(s) and cellstr(s) convert);
X05 D11 deep 48/48 failing (scalar, row/column element, 2-D and
linear index, class char, end, chained s{1}(2), char concat,
comma-separated list [u,v]=s{1:2}); O06 oracle-uncertain 24
(missing/empty extraction, curly assignment), not pinned.
Documented MATLAB semantics: {} on a string array returns the
element text as a char vector, mirroring cellstr.  GNU Octave
8.4.0 has no string class (class("alpha") is char) so it cannot
oracle D11 directly; the equivalent cellstr forms matched 6/6.
X05 deepens D11 and must not be added to the pinned count
(corrected pinned 336 after the step-1375 D19 audit, plus N07 24
catalogued separately).
"""
import unittest

import mr


def run(src):
    return mr.run_source(src).env["y"]


class TestAdjacentGreen1382(unittest.TestCase):
    def test_paren_indexing_returns_string(self):
        got = run('s=["alpha" "beta"];y=s(2);')
        self.assertEqual(got.data, [["beta"]])
        got = run('s=["alpha" "beta"];y=class(s(1));')
        self.assertEqual(got, "string")

    def test_cellstr_curly_and_conversions(self):
        got = run("s={'alpha','beta'};y=s{2};")
        self.assertEqual(got, "beta")
        got = run('s="alpha";y=char(s);')
        self.assertEqual(got, "alpha")
        got = run('s=["alpha" "beta"];t=cellstr(s);y=t{2};')
        self.assertEqual(got, "beta")


class TestStringCurlyDefects1382(unittest.TestCase):

    def test_x05_scalar_and_element(self):
        got = run('s="alpha";y=s{1};')
        self.assertEqual(got, "alpha")
        got = run('s=["alpha" "beta"];y=s{2};')
        self.assertEqual(got, "beta")


    def test_x05_class_is_char_and_end(self):
        got = run('s=["alpha" "beta"];y=class(s{1});')
        self.assertEqual(got, "char")
        got = run('s=["alpha" "beta" "gamma"];y=s{end};')
        self.assertEqual(got, "gamma")


    def test_x05_two_dimensional_and_linear(self):
        got = run('s=["a" "b";"c" "d"];y=s{2,2};')
        self.assertEqual(got, "d")
        got = run('s=["a" "b";"c" "d"];y=s{3};')
        self.assertEqual(got, "b")  # column-major


    def test_x05_chained_char_and_concat(self):
        got = run('s=["alpha" "beta"];y=s{1}(2);')
        self.assertEqual(got, "l")
        got = run("s=[\"alpha\" \"beta\"];y=[s{1} '-' s{2}];")
        self.assertEqual(got, "alpha-beta")


    def test_x05_comma_separated_list(self):
        got = run('s=["alpha" "beta"];[u,v]=s{1:2};y=v;')
        self.assertEqual(got, "beta")


if __name__ == "__main__":
    unittest.main()
