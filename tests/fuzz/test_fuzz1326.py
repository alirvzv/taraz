#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1326 guard: string/text closure pass (Lane 4).

Witness: fuzz/fuzz1326.py -- identical rerun of fuzz1320
(1,959 cases) defect mismatches 715 -> 598: D02 missing pattern
constructors 45 -> 0, D15 textscan %q 36 -> 0, D16 textwrap
36 -> 0; every other D01-D19 class unchanged and pinned with
its owner in notes/fuzz/fuzz1326-fa.md.  Extension 248 cases
green (E01 constructors 140, E02 textscan %q 60, E03 textwrap
48); P01 pinned sharpening 24/24 failing (pattern+text,
pattern composition with the new constructors, pattern
boundary with a new-constructor pattern, wildcardPattern(n),
maskedPattern existence).
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env["y"]


def sdata(src):
    return run(src).data


def num(src):
    return np.asarray(run(src), dtype=float)


class TestStringClosed1326(unittest.TestCase):
    def test_d02_constructors_class(self):
        for ctor in ("characterListPattern('abc')",
                     "asManyOfPattern(digitsPattern,2,3)",
                     "optionalPattern(digitsPattern)",
                     "lookAheadBoundary(digitsPattern)",
                     "lookBehindBoundary(digitsPattern)",
                     "textBoundary('start')",
                     "lineBoundary",
                     "regexpPattern('\\d+')",
                     "caseSensitivePattern(lettersPattern)",
                     "caseInsensitivePattern(lettersPattern)"):
            self.assertEqual(run(f"y=class({ctor});"), "pattern")

    def test_d02_constructors_use(self):
        self.assertEqual(
            run("y=extract('a123b4',"
                "asManyOfPattern(digitsPattern,2,3));").data,
            [["123"]])
        self.assertEqual(
            num("y=matches('b',characterListPattern('abc'));")
            .tolist(), [[1.0]])
        self.assertEqual(
            num("y=contains('1a',"
                "lookBehindBoundary(digitsPattern));").tolist(),
            [[1.0]])
        self.assertEqual(
            run("y=extract('a12b3',regexpPattern('\\d+'));").data,
            [["12"], ["3"]])
        self.assertEqual(
            run("y=insertBefore('a1b2',"
                "characterListPattern('12'),'#');"), "a#1b#2")

    def test_d15_textscan_q(self):
        got = run("y=textscan('\"a b\" 1','%q %d');")
        self.assertEqual(got.data[0][0].data, [["a b"]])
        self.assertEqual(got.data[0][1].tolist(), [[1.0]])
        got = run("y=textscan('\"a,b\",1','%q %d',"
                  "'Delimiter',',');")
        self.assertEqual(got.data[0][0].data, [["a,b"]])

    def test_d16_textwrap(self):
        self.assertEqual(
            run("y=textwrap({'hello world foo'},5);").data,
            [["hello"], ["world"], ["foo"]])
        self.assertEqual(
            sdata('y=textwrap("hello world foo",5);'),
            [["hello"], ["world"], ["foo"]])


class TestStringPinned1326(unittest.TestCase):
    # closed step 1347 (mr.py): no longer expectedFailure
    def test_p01_pattern_plus_text(self):
        got = run("y=extract('a1',\"a\"+digitsPattern);")
        self.assertEqual(got.data, [["a1"]])

    def test_p01_wildcard_n(self):
        got = run("y=extract('abcd',wildcardPattern(2));")
        self.assertEqual(got.data, [["ab"], ["cd"]])

    @unittest.expectedFailure
    def test_p01_masked_pattern(self):
        self.assertEqual(
            run("y=class(maskedPattern(digitsPattern));"),
            "pattern")


if __name__ == "__main__":
    unittest.main()
