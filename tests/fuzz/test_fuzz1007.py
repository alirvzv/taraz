#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1007 guard: cumulative + moving-window family.

Witness: fuzz/fuzz1007.py (seed 1007007) -- 900 cases,
24 mismatches in two defect classes.  Oracle: documented MATLAB
semantics computed independently in pure Python (Octave not
installed on this machine at run time).  Domain was uncovered:
notes/fuzz/ has no cumsum/mov* note (interp 298, FFT 302,
date 354 already covered).

Defects pinned as expectedFailure (core, mr.py -- not fixable
from an ext file, issue-ready):
  D1 cumsum/cumprod 'omitnan' puts NaN at the NaN position
     instead of the running total / identity (MathWorks cumsum
     example: omitnan NaN column reads 0 until a value arrives).
       cumsum([1 NaN 3],'omitnan')  -> [1 NaN 4], want [1 1 4]
       cumsum([NaN 1 2],'omitnan')  -> [NaN 1 3], want [0 1 3]
       cumprod([2 NaN 3],'omitnan') -> [2 NaN 6], want [2 2 6]
       cumprod([NaN 2 3],'omitnan') -> [NaN 2 6], want [1 2 6]
  D2 movmax/movmin 'includenan' + 'Endpoints','fill' ignores
     the fill NaN (movmean honours it; movmax honours a data
     NaN under includenan).
       movmin([1 2 3],3,'includenan','Endpoints','fill')
         -> [1 1 2], want [NaN 1 NaN]
       movmax([3],5,'includenan','Endpoints','fill')
         -> [3], want [NaN]
"""
import math
import unittest

import mr

NAN = float("nan")


def val(src, name="x"):
    return mr.run_source(src).env[name]


class TestCumMovGreen(unittest.TestCase):
    def assertVec(self, src, expected):
        got = [float(v) for v in val(src).ravel()]
        self.assertEqual(len(got), len(expected), src)
        for g, e in zip(got, expected):
            if math.isnan(e):
                self.assertTrue(math.isnan(g), src)
            else:
                self.assertAlmostEqual(g, e, places=9, msg=src)

    def test_cum_basics(self):
        self.assertVec("x=cumsum([1 2 3])", [1, 3, 6])
        self.assertVec("x=cumsum([1 2 3],'reverse')", [6, 5, 3])
        self.assertVec("x=cumprod([2 3 4])", [2, 6, 24])
        self.assertVec("x=cummax([3 1 4 1])", [3, 3, 4, 4])
        self.assertVec("x=cummin([3 1 4 1])", [3, 1, 1, 1])
        self.assertVec("x=cumsum([1 NaN 3])", [1, NAN, NAN])
        self.assertVec("x=cummax([3 NaN 1])", [3, 3, 3])
        self.assertVec("x=cummax([3 NaN 1],'includenan')", [3, NAN, NAN])
        self.assertVec("x=cummax([NaN 1 2])", [NAN, 1, 2])

    def test_cum_index(self):
        r = mr.run_source("[x,i]=cummax([3 1 4 4])")
        self.assertEqual([float(v) for v in r.env["i"].ravel()],
                         [1, 1, 3, 3])
        r = mr.run_source("[x,i]=cummin([3 1 1 2])")
        self.assertEqual([float(v) for v in r.env["i"].ravel()],
                         [1, 2, 2, 2])

    def test_mov_basics(self):
        self.assertVec("x=movmean([1 2 3 4],3)", [1.5, 2, 3, 3.5])
        self.assertVec("x=movmean([1 2 3 4],2)", [1, 1.5, 2.5, 3.5])
        self.assertVec("x=movsum([1 2 3 4],3)", [3, 6, 9, 7])
        self.assertVec("x=movmean([1 2 3 4],[1 0])", [1, 1.5, 2.5, 3.5])
        self.assertVec("x=movmean([1 2 3 4],3,'Endpoints','discard')",
                       [2, 3])
        self.assertVec("x=movmean([1 2 3 4],3,'Endpoints','fill')",
                       [NAN, 2, 3, NAN])
        self.assertVec("x=movmean([1 2 3],3,'Endpoints',0)",
                       [1, 2, 5 / 3])
        self.assertVec("x=movmean([1 NaN 3 4],3,'omitnan')",
                       [1, 2, 3.5, 3.5])
        self.assertVec("x=movmax([1 NaN 3],3)", [1, 3, 3])
        self.assertVec("x=movmax([1 NaN 3],3,'includenan')",
                       [NAN, NAN, NAN])
        self.assertVec("x=movmedian([1 2 3 4],3)", [1.5, 2, 3, 3.5])
        self.assertVec("x=movvar([1 2 3 4],3)", [0.5, 1, 1, 0.5])
        self.assertVec("x=movstd([1 2 3 4],3,1)",
                       [0.5, math.sqrt(2 / 3), math.sqrt(2 / 3), 0.5])
        self.assertVec("x=movsum([NaN NaN],3,'omitnan')", [0, 0])
        self.assertVec("x=movmean([NaN NaN],3,'omitnan')", [NAN, NAN])


class TestCumMovDefects(unittest.TestCase):
    @unittest.expectedFailure
    def test_d1_cumsum_omitnan(self):
        got = [float(v) for v in
               val("x=cumsum([1 NaN 3],'omitnan')").ravel()]
        self.assertEqual(got, [1, 1, 4])

    @unittest.expectedFailure
    def test_d1_cumsum_omitnan_leading(self):
        got = [float(v) for v in
               val("x=cumsum([NaN 1 2],'omitnan')").ravel()]
        self.assertEqual(got, [0, 1, 3])

    @unittest.expectedFailure
    def test_d1_cumprod_omitnan(self):
        got = [float(v) for v in
               val("x=cumprod([2 NaN 3],'omitnan')").ravel()]
        self.assertEqual(got, [2, 2, 6])

    @unittest.expectedFailure
    def test_d1_cumprod_omitnan_leading(self):
        got = [float(v) for v in
               val("x=cumprod([NaN 2 3],'omitnan')").ravel()]
        self.assertEqual(got, [1, 2, 6])

    @unittest.expectedFailure
    def test_d2_movmin_includenan_fill(self):
        got = [float(v) for v in val(
            "x=movmin([1 2 3],3,'includenan','Endpoints','fill')"
        ).ravel()]
        self.assertTrue(math.isnan(got[0]) and math.isnan(got[2]))

    @unittest.expectedFailure
    def test_d2_movmax_includenan_fill(self):
        got = [float(v) for v in val(
            "x=movmax([3],5,'includenan','Endpoints','fill')").ravel()]
        self.assertTrue(math.isnan(got[0]))


if __name__ == "__main__":
    unittest.main()
