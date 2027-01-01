#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1524 guard: multcompare on aoctool stats.

Oracle from notes/compat/step1524-lane1-fa.md, hand-derived
independently of the implementation: x=[0,1,2] in both groups,
y1=[1,2,4], y2=[3,4,4], separate lines.  Group lines 5/6+3x/2
and 19/6+x/2, MSE=1/6 on df=2, overall mean x=1 so pmm is
7/3 and 11/3.  Per-group variances: intercept 5/36, slope 1/12,
pmm 1/18; groups independent, so difference variances are the
sums.  With k=2 the Tukey critical value equals the two-sided
t critical value 4.3026527297, giving the c rows below.
"""
import math
import unittest

import numpy as np

import mr
from mr import EvalError

BASE = ("[h,a,ct,s]=aoctool([0;1;2;0;1;2],[1;2;4;3;4;4],"
        "[1;1;1;2;2;2],0.05,'','','','off');")


def run(src):
    return mr.run_source(src).env


def arr(env, name):
    return np.asarray(env[name], dtype=float)


class TestGuard1524(unittest.TestCase):
    def test_stats_covariance_fields(self):
        # Gholam: چهار فیلد تازهٔ stats با اوراکل دستی بالا.
        stats = run(BASE + "x=1")["s"].data[0][0]
        np.testing.assert_allclose(stats["pmm"],
                                   [[7 / 3], [11 / 3]],
                                   rtol=1e-12)
        np.testing.assert_allclose(
            stats["intercov"],
            [[5 / 36, 0], [0, 5 / 36]], atol=1e-15)
        np.testing.assert_allclose(
            stats["slopecov"],
            [[1 / 12, 0], [0, 1 / 12]], atol=1e-15)
        np.testing.assert_allclose(
            stats["pmmcov"],
            [[1 / 18, 0], [0, 1 / 18]], atol=1e-15)

    def test_all_three_estimates_oracle(self):
        cases = {
            "pmm": ([1, 2, -2.7675509099, -1.3333333333,
                     0.1008842432, 0.0571909584],
                    [[7 / 3, math.sqrt(1 / 18)],
                     [11 / 3, math.sqrt(1 / 18)]]),
            "intercept": ([1, 2, -4.6010304345, -2.3333333333,
                           -0.0656362322, 0.0474206556],
                          [[5 / 6, math.sqrt(5 / 36)],
                           [19 / 6, math.sqrt(5 / 36)]]),
            "slope": ([1, 2, -0.7565506214, 1, 2.7565506214,
                       0.1339745962],
                      [[1.5, math.sqrt(1 / 12)],
                       [0.5, math.sqrt(1 / 12)]]),
        }
        for estimate, (c_row, m) in cases.items():
            with self.subTest(estimate=estimate):
                env = run(BASE + "[c,m,hh,g]=multcompare(s,"
                          f"'Estimate','{estimate}',"
                          "'Display','off')")
                np.testing.assert_allclose(arr(env, "c"),
                                           [c_row], atol=1e-9)
                np.testing.assert_allclose(arr(env, "m"), m,
                                           rtol=1e-12)
                self.assertEqual(env["g"].data, [["1"], ["2"]])

    def test_default_estimate_is_pmm_assumption(self):
        # Gholam: پیش‌فرض pmm فرض برچسب‌خورده است (مستند صریح
        # نگفته)؛ این تست همان فرض را قفل می‌کند نه واقعیت را.
        env = run(BASE + "c=multcompare(s,'Display','off');"
                  "c2=multcompare(s,'Estimate','pmm',"
                  "'Display','off')")
        np.testing.assert_array_equal(arr(env, "c"),
                                      arr(env, "c2"))

    def test_named_errors(self):
        parallel = ("[h,a,ct,s]=aoctool([0;1;2;0;1;2],"
                    "[1;2;4;3;4;4],[1;1;1;2;2;2],0.05,'','',"
                    "'','off','parallel lines');")
        with self.assertRaises(EvalError):
            run(parallel + "c=multcompare(s,'Estimate',"
                           "'slope','Display','off')")
        # Parallel lines still compares intercepts/pmm.
        env = run(parallel + "c=multcompare(s,'Estimate',"
                             "'intercept','Display','off')")
        self.assertEqual(arr(env, "c").shape, (1, 6))
        same_line = parallel.replace("'parallel lines'",
                                     "'same line'")
        with self.assertRaises(EvalError):
            run(same_line + "c=multcompare(s,'Display','off')")
        with self.assertRaises(EvalError):
            run(BASE + "c=multcompare(s,'Estimate','column',"
                       "'Display','off')")
        with self.assertRaises(EvalError):
            run(BASE + "c=multcompare(s,'Dimension',1,"
                       "'Display','off')")

    def test_other_sources_unchanged(self):
        # Gholam: anovan از زنجیرهٔ قبلی (گام ۱۵۲۲) هنوز کار
        # می‌کند و override تازه آن را نمی‌بلعد.
        env = run("[p,t,s]=anovan([1 2 3 4 5 6]',"
                  "{[1 1 1 2 2 2]},'display','off');"
                  "[c,m]=multcompare(s,'display','off')")
        np.testing.assert_allclose(arr(env, "m")[:, 0], [2, 5],
                                   rtol=1e-12)


if __name__ == "__main__":
    unittest.main()
