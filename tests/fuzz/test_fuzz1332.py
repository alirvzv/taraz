#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1332 guard: string/text D03 closure (Lane 4).

Witness: fuzz/fuzz1332.py -- identical rerun of fuzz1320
(seed 13201320, 1,959 cases) defect mismatches 598 -> 556:
D03 pattern boundary rejected 42 -> 0, every other pinned
class unchanged, green 1,180 cases still 0 mismatches.
Extension 192 cases green (E01 extractBefore/After 48,
E02 extractBetween 48, E03 erase/replaceBetween 48,
E04 strip 48).  Fix lives in ext/compat/ext_compat1217.py
(pattern owner, intercept only with a pattern boundary);
mr.py untouched, text-boundary forms delegate unchanged.
"""
import unittest

import mr


def run(src):
    return mr.run_source(src).env["y"]


class TestPatternBoundary1332(unittest.TestCase):
    def test_extract_before_after(self):
        self.assertEqual(
            run("y=extractBefore('a1b2',digitsPattern);"), "a")
        self.assertEqual(
            run("y=extractAfter('a1b2',digitsPattern);"), "b2")
        self.assertEqual(
            run('y=extractBefore("a1b2",digitsPattern);').data,
            [["a"]])
        self.assertEqual(
            run("y=extractBefore('a1b2',"
                "characterListPattern('0123456789'));"), "a")

    def test_extract_between(self):
        self.assertEqual(
            run("y=extractBetween('a1[x]2',digitsPattern,"
                "digitsPattern);").data, [["[x]"]])
        self.assertEqual(
            run("y=extractBetween('a1[x]2y3[z]4',"
                "digitsPattern,digitsPattern);").data,
            [["[x]"], ["[z]"]])
        self.assertEqual(
            run('y=extractBetween("a1[x]2",digitsPattern,'
                "digitsPattern);").data, [["[x]"]])
        self.assertEqual(
            run("y=extractBetween('a1[x]2',digitsPattern,"
                "digitsPattern,'Boundaries',"
                "'inclusive');").data, [["1[x]2"]])

    def test_erase_replace_between(self):
        self.assertEqual(
            run("y=eraseBetween('a1[x]2',digitsPattern,"
                "digitsPattern);"), "a12")
        self.assertEqual(
            run("y=replaceBetween('a1[x]2',digitsPattern,"
                "digitsPattern,'X');"), "a1X2")
        self.assertEqual(
            run("y=eraseBetween('a1[x]2y',digitsPattern,"
                "digitsPattern,'Boundaries',"
                "'inclusive');"), "ay")

    def test_strip_pattern(self):
        self.assertEqual(
            run("y=strip('  abc  ',whitespacePattern);"),
            "abc")
        self.assertEqual(
            run("y=strip('12abc34',digitsPattern);"), "abc")
        self.assertEqual(
            run("y=strip('  abc  ','left',"
                "whitespacePattern);"), "abc  ")
        self.assertEqual(
            run("y=strip('  abc  ','right',"
                "whitespacePattern);"), "  abc")

    def test_text_forms_delegate_unchanged(self):
        # step 1357: D04 closed, text boundaries return
        # every match as a column cell for char input.
        self.assertEqual(
            run("y=extractBetween('a[x]b[y]c','[',']');").data,
            [["x"], ["y"]])
        self.assertEqual(run("y=strip('  abc  ');"), "abc")
        self.assertEqual(
            run("y=extractBefore('a1b2','1');"), "a")
        self.assertEqual(
            run("y=eraseBetween('a[x]b','[',']');"), "a[]b")


if __name__ == "__main__":
    unittest.main()
