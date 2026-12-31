#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1386 (Lane 1, compat): close fuzz1382 D11 string curly
indexing.  Before: every s{k} on a StringArray raised EvalError.
Documented MATLAB semantics (notes/fuzz/fuzz1382-fa.md): {} on a
string array returns the element text as char, mirroring cellstr,
with a comma-separated list for several elements; () still
returns string.  Witness: fuzz/fuzz1382.py primary rerun D11
36 -> 0, extension X05 48/48 failing -> green, O06 uncertain
24 -> 18 (empty-string extraction now returns '' char; missing
extraction and curly assignment stay rejected, unpinned)."""
import unittest

import mr


def run(src):
    return mr.run_source(src).env["y"]


class TestStringCurly1386(unittest.TestCase):
    def test_scalar_and_elements(self):
        self.assertEqual(run('s="alpha";y=s{1};'), "alpha")
        self.assertEqual(run('s=["alpha" "beta"];y=s{2};'), "beta")
        self.assertEqual(run('s=["a";"b"];y=s{2,1};'), "b")
        self.assertEqual(run('s=["a" "b";"c" "d"];y=s{3};'), "b")

    def test_char_class_and_chaining(self):
        self.assertEqual(run('s=["alpha" "beta"];y=class(s{1});'),
                         "char")
        self.assertEqual(run('s=["alpha" "beta"];y=s{1}(2);'), "l")
        self.assertEqual(run('s="";y=s{1};'), "")

    def test_comma_separated_list(self):
        self.assertEqual(
            run('s=["alpha" "beta"];[u,v]=s{1:2};y=v;'), "beta")
        self.assertEqual(
            run("s=[\"alpha\" \"beta\"];y=sprintf('%s-%s',s{1:2});"),
            "alpha-beta")

    def test_paren_still_string(self):
        got = run('s=["alpha" "beta"];y=s(2);')
        self.assertEqual(got.data, [["beta"]])

    def test_missing_stays_error(self):
        with self.assertRaises(Exception):
            run('s=string(missing);y=s{1};')


if __name__ == "__main__":
    unittest.main()
