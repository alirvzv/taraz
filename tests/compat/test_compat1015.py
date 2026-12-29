#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1015 guard (lane 1 compat): closes step-1007 defects
D1/D2 (GitHub issues #28/#29).

Before (probed through mr.run_source at step 1015 start):
  cumsum([1 NaN 3],'omitnan')   -> [1 NaN 4]
  cumsum([NaN 1 2],'omitnan')   -> [NaN 1 3]
  cumprod([2 NaN 3],'omitnan')  -> [2 NaN 6]
  cumprod([NaN 2 3],'omitnan')  -> [NaN 2 6]
  movmin([1 2 3],3,'includenan','Endpoints','fill') -> [1 1 2]
  movmax([3],5,'includenan','Endpoints','fill')     -> [3]
After: [1 1 4], [0 1 3], [2 2 6], [1 2 6], [NaN 1 NaN], [NaN]
-- documented MATLAB semantics (MathWorks cumsum example:
omitnan ignores NaN, running total stands at its position,
identity when leading; 'Endpoints','fill' pads NaN, which
'includenan' then honours).  Witness: fuzz/fuzz1007.py rerun
at step 1015 -- seed 1007007, 900 cases, 0 mismatches
(was 24: D1 x18 + D2 x6).  The AOT compiled path mirrored
both defects and is fixed in the same step; compiled checks
below pin interpreter/compiled agreement.
"""
import math
import shutil
import unittest

import mr

NAN = float("nan")
CC = shutil.which("cc") or shutil.which("gcc") \
    or shutil.which("clang")


def val(src, name="x"):
    return mr.run_source(src).env[name]


class TestCompat1015(unittest.TestCase):
    def assertVec(self, src, expected):
        got = [float(v) for v in val(src).ravel()]
        self.assertEqual(len(got), len(expected), src)
        for g, e in zip(got, expected):
            if math.isnan(e):
                self.assertTrue(math.isnan(g), src)
            else:
                self.assertAlmostEqual(g, e, places=9, msg=src)

    def test_d1_cumsum_omitnan(self):
        self.assertVec("x=cumsum([1 NaN 3],'omitnan')", [1, 1, 4])
        self.assertVec("x=cumsum([NaN 1 2],'omitnan')", [0, 1, 3])
        self.assertVec("x=cumsum([NaN NaN],'omitnan')", [0, 0])
        self.assertVec("x=cumsum(NaN,'omitnan')", [0])
        self.assertVec("x=cumsum([1 NaN 3],'omitnan','reverse')",
                       [4, 3, 3])
        self.assertVec("x=cumsum([1 NaN;3 4],'omitnan')",
                       [1, 0, 4, 4])
        self.assertVec("x=cumsum([1 NaN 3])", [1, NAN, NAN])

    def test_d1_cumprod_omitnan(self):
        self.assertVec("x=cumprod([2 NaN 3],'omitnan')", [2, 2, 6])
        self.assertVec("x=cumprod([NaN 2 3],'omitnan')", [1, 2, 6])
        self.assertVec("x=cumprod(NaN,'omitnan')", [1])
        self.assertVec("x=cumprod([2 NaN 3],'omitnan','reverse')",
                       [6, 3, 3])
        # scaled path: overflow position recovers, NaN holds it
        self.assertVec(
            "x=cumprod([1e200 NaN 1e200 1e-200],'omitnan')",
            [1e200, 1e200, math.inf, 1e200])

    def test_d2_movminmax_includenan_fill(self):
        self.assertVec(
            "x=movmin([1 2 3],3,'includenan','Endpoints','fill')",
            [NAN, 1, NAN])
        self.assertVec(
            "x=movmax([1 2 3],3,'includenan','Endpoints','fill')",
            [NAN, 3, NAN])
        self.assertVec(
            "x=movmax([3],5,'includenan','Endpoints','fill')",
            [NAN])
        self.assertVec(
            "x=movmin([3],5,'includenan','Endpoints','fill')",
            [NAN])

    def test_d2_omit_default_unchanged(self):
        # NaN pad dropped under omit-by-default: same numbers
        # the old +-Inf pad produced
        self.assertVec("x=movmin([1 2 3],3,'Endpoints','fill')",
                       [1, 1, 2])
        self.assertVec("x=movmax([1 2 3],3,'Endpoints','fill')",
                       [2, 3, 3])
        self.assertVec(
            "x=movmax([1 2 3],3,'omitnan','Endpoints','fill')",
            [2, 3, 3])
        self.assertVec("x=movmin([NaN NaN],3,'Endpoints','fill')",
                       [NAN, NAN])
        self.assertVec("x=movmin(NaN,3,'Endpoints','fill')", [NAN])
        self.assertVec("x=movmax(-Inf,3,'Endpoints','fill')",
                       [-math.inf])

    @unittest.skipUnless(CC, "no C compiler on this machine")
    def test_compiled_agrees(self):
        from aot import run_aot
        cases = [
            ("a=[1 0/0 3]; b=cumsum(a,'omitnan'); r=b(2);", 1.0),
            ("a=[0/0 1 2]; b=cumsum(a,'omitnan'); r=b(1);", 0.0),
            ("a=[2 0/0 3]; b=cumprod(a,'omitnan'); r=b(2);", 2.0),
            ("a=[0/0 2 3]; b=cumprod(a,'omitnan'); r=b(1);", 1.0),
            ("a=[0/0]; r=cumsum(a,'omitnan')+0;", 0.0),
            ("a=[0/0]; r=cumprod(a,'omitnan')+0;", 1.0),
            ("x=0/0; r=cumsum(x,'omitnan');", 0.0),
            ("x=0/0; r=cumprod(x,'omitnan');", 1.0),
            ("a=[1 2 3]; b=movmin(a,3,'includenan',"
             "'Endpoints','fill');"
             " r=(b(1)~=b(1))+(b(3)~=b(3));", 2.0),
            ("a=[1 2 3]; b=movmax(a,3,'includenan',"
             "'Endpoints','fill'); r=b(2);", 3.0),
            ("x=3; b=movmax(x,5,'includenan','Endpoints',"
             "'fill'); r=(b(1)~=b(1));", 1.0),
            ("a=[1 2 3]; b=movmin(a,3,'Endpoints','fill');"
             " r=b(1)*10+b(3);", 12.0),
        ]
        for src, expected in cases:
            value, path = run_aot(src, "r")
            self.assertEqual(path, "compiled", src)
            self.assertEqual(float(value), expected, src)


if __name__ == "__main__":
    unittest.main()
