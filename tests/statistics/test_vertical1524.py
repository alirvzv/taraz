#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1524 guard: documented MATLAB boxcox (Box-Cox transform).

Hand oracle, worked independently of the implementation (scout
note notes/statistics/step1524-lane2-fa.md):
- Fixed lambda: boxcox(0,[1 e e^2])=[0 1 2];
  boxcox(2,[1 2 3])=[0 1.5 4]; boxcox(0.5,[1 4 9])=[0 2 4];
  boxcox(-1,[1 2])=[0 0.5].
- y=[1 2 4 8]: log(y) is symmetric about its mean, so the profile
  log-likelihood ll below is even in lambda and lambda=0 exactly,
  transdat=[0 log2 2log2 3log2].  ll values at lambda in
  -2,-1,-0.5,0,0.5,1,2 are -5.993611831487786,
  -3.944686812246937, -3.348399234512205, -3.139118503661433,
  -3.348399234512206, -3.944686812246938, -5.993611831487788,
  rebuilt here from the ll formula itself, plus a fine grid on
  [-3,3] so global maximality does not rest on seven points.
- y=[1 2 3 4]: maximising ll independently of boxcox gives
  lambda=0.6604633512573262 with ll=-0.4051049583253774, against
  ll(0)=-0.5671637063943784 and ll(1)=-0.4462871026284195.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def profile_ll(lam, y):
    # Gholam: فرمول درست‌نمایی پروفایل مستقل از پیاده‌سازی؛ شاهد
    # عددی از همین فرمول بازسازی می‌شود، نه از خروجی boxcox
    y = np.asarray(y, dtype=float)
    t = np.log(y) if lam == 0.0 else (y ** lam - 1.0) / lam
    n = y.size
    return (-(n / 2.0) * math.log(float(np.sum((t - t.mean()) ** 2)) / n)
            + (lam - 1.0) * float(np.sum(np.log(y))))


class Test1524(unittest.TestCase):
    def test_fixed_lambda_exact_cases(self):
        cases = [
            ("a=boxcox(0,[1 exp(1) exp(2)])", [0.0, 1.0, 2.0]),
            ("a=boxcox(2,[1 2 3])", [0.0, 1.5, 4.0]),
            ("a=boxcox(0.5,[1 4 9])", [0.0, 2.0, 4.0]),
            ("a=boxcox(-1,[1 2])", [0.0, 0.5]),
            ("a=boxcox(1,[1 2 3])", [0.0, 1.0, 2.0]),
        ]
        for src, want in cases:
            env = run(src)
            self.assertEqual(env["a"].shape, (1, len(want)), src)
            self.assertTrue(np.allclose(env["a"], [want],
                                        rtol=0, atol=1e-12), src)

    def test_column_orientation_preserved(self):
        env = run("a=boxcox(2,[1;2;3])")
        self.assertEqual(env["a"].shape, (3, 1))
        self.assertTrue(np.allclose(env["a"], [[0.0], [1.5], [4.0]]))
        env = run("[t,l]=boxcox([1;2;4;8])")
        self.assertEqual(env["t"].shape, (4, 1))

    def test_symmetric_data_lambda_zero_exact(self):
        env = run("[t,l]=boxcox([1 2 4 8])")
        self.assertEqual(float(env["l"].ravel()[0]), 0.0)
        want = [0.0, math.log(2), 2 * math.log(2), 3 * math.log(2)]
        self.assertTrue(np.allclose(env["t"], [want],
                                    rtol=0, atol=1e-12))
        # Gholam: جدول ll دستی یادداشت اسکاوت از فرمول بازسازی و
        # شبکهٔ ریز هم چک می‌شود تا قله سراسری ثابت شود
        table = {-2: -5.993611831487786, -1: -3.944686812246937,
                 -0.5: -3.348399234512205, 0: -3.139118503661433,
                 0.5: -3.348399234512206, 1: -3.944686812246938,
                 2: -5.993611831487788}
        for lam, want_ll in table.items():
            self.assertAlmostEqual(profile_ll(lam, [1, 2, 4, 8]),
                                   want_ll, places=12)
        grid = np.linspace(-3, 3, 12001)
        best = max(profile_ll(float(g), [1, 2, 4, 8]) for g in grid)
        self.assertAlmostEqual(best, table[0], places=9)

    def test_estimated_lambda_1234(self):
        env = run("[t,l]=boxcox([1 2 3 4])")
        lam = float(env["l"].ravel()[0])
        # Gholam: عدد اوراکل اسکاوت تا ~2e-8 دقیق است؛ ریشهٔ
        # مشتق تحلیلی 0.6604633697450342 می‌شود
        self.assertAlmostEqual(lam, 0.6604633512573262, places=7)
        self.assertAlmostEqual(profile_ll(lam, [1, 2, 3, 4]),
                               -0.4051049583253774, places=9)
        self.assertGreater(profile_ll(lam, [1, 2, 3, 4]),
                           profile_ll(0.0, [1, 2, 3, 4]))
        self.assertGreater(profile_ll(lam, [1, 2, 3, 4]),
                           profile_ll(1.0, [1, 2, 3, 4]))
        # Gholam: تبدیل برگشتی همان تبدیل با لامبدای برآوردی است
        want = [(v ** lam - 1.0) / lam for v in (1, 2, 3, 4)]
        self.assertTrue(np.allclose(env["t"], [want], atol=1e-12))
        # Gholam: صورت تک‌خروجی همان تبدیل را می‌دهد
        env1 = run("t=boxcox([1 2 3 4])")
        self.assertTrue(np.allclose(env1["t"], [want], atol=1e-9))

    def test_scale_invariance_of_estimate(self):
        # Gholam: ضرب داده در ثابت نباید لامبدای برآوردی را عوض کند
        env = run("[t,l]=boxcox(100*[1 2 3 4])")
        self.assertAlmostEqual(float(env["l"].ravel()[0]),
                               0.6604633512573262, places=7)

    def test_errors(self):
        for src in ("a=boxcox([1 0 2])",
                    "a=boxcox([1 -2 3])",
                    "a=boxcox(0,[1 0])",
                    "a=boxcox([1 2;3 4])",
                    "a=boxcox(2,[1 2;3 4])",
                    "a=boxcox([1 nan 3])",
                    "a=boxcox([1 inf 3])",
                    "a=boxcox([1 2],[1 2 3])",
                    "a=boxcox(nan,[1 2 3])",
                    "a=boxcox()",
                    "a=boxcox(1,[1 2],3)",
                    "[t,l]=boxcox([5 5 5])",
                    "[t,l]=boxcox(5)"):
            with self.assertRaises(Exception, msg=src) as cm:
                run(src)
            self.assertIn("boxcox", str(cm.exception), src)


if __name__ == "__main__":
    unittest.main()
