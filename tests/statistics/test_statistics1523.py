#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1523 guard: documented MATLAB aoctool (ANCOVA), headless.

Hand oracle, worked independently of the implementation: two
groups, x=[0,1,2] in each, y1=[1,2,4], y2=[3,4,4].
- Separate lines by per-group OLS: group 1 slope Sxy/Sxx=3/2,
  intercept 7/3-3/2=5/6, residuals 1/6,-1/3,1/6 (SSE 1/6);
  group 2 slope 1/2, intercept 11/3-1/2=19/6, residuals
  -1/6,1/3,-1/6 (SSE 1/6).  Sum-to-zero form: Intercept
  (5/6+19/6)/2=2, deviations -7/6/+7/6, Slope (3/2+1/2)/2=1,
  slope deviations +1/2/-1/2; SSE=1/3, df=2, s=sqrt(1/6).
  Var(group intercept)=sigma^2(1/3+1/2) with sigma^2=1/6 gives
  SE(Intercept)=SE(deviation)=sqrt(5/72); Var(group slope)
  =sigma^2/2 gives SE(Slope)=SE(slope deviation)=sqrt(1/24).
- atab sequential SS: Total 8 (mean 3); separate-means SSE
  14/3+2/3=16/3 so group SS=8/3; parallel common slope
  (3+1)/(2+2)=1, SSE 2/3+2/3=4/3 so x SS=4; interaction
  SS=4/3-1/3=1; Error 1/3.  F against MSE=1/6: 16, 24, 6.
  For F(1,2), Prob>F = 1-sqrt(F/(F+2)) exactly.
- Parallel lines: intercepts 4/3 and 8/3, so Intercept=2,
  deviations -2/3/+2/3, Slope=1, s=sqrt((4/3)/3)=2/3, df=3.
  Same line: pooled slope 4/4=1, Intercept=2, SSE=4, s=1.
  Separate means: Intercept=3, deviations -2/3/+2/3,
  s=sqrt(4/3).  Same mean: Intercept=3, s=sqrt(8/5).
"""
import math
import unittest

import numpy as np

import mr

X = "[0;1;2;0;1;2]"
Y = "[1;2;4;3;4;4]"
G = "[1;1;1;2;2;2]"


def run(src):
    return mr.run_source(src).env


def cell_num(cell, r, c):
    return float(np.asarray(cell.data[r][c], dtype=float).ravel()[0])


def ctab_map(cell):
    return {cell.data[r][0]: [cell_num(cell, r, c)
                              for c in range(1, 5)]
            for r in range(1, cell.shape[0])}


class Test1523(unittest.TestCase):
    def test_separate_lines_default_oracle(self):
        env = run(f"[h,a,c,s]=aoctool({X},{Y},{G})")
        self.assertEqual(env["h"].shape, (2, 1))
        self.assertNotEqual(env["h"].ravel()[0], env["h"].ravel()[1])
        rows = ctab_map(env["c"])
        self.assertEqual(env["c"].data[0],
                         ["Term", "Estimate", "Std. Err.", "t",
                          "Prob>|t|"])
        # Gholam: برآوردهای دستی سربرگ فایل؛ سطر گروه تکراری است
        # پس نقشه فقط برای Intercept و Slope و انحراف آخر به کار
        # می‌رود و بقیه ردیفی چک می‌شود
        self.assertAlmostEqual(rows["Intercept"][0], 2.0)
        self.assertAlmostEqual(rows["Intercept"][1],
                               math.sqrt(5 / 72))
        self.assertAlmostEqual(rows["Slope"][0], 1.0)
        self.assertAlmostEqual(rows["Slope"][1], math.sqrt(1 / 24))
        ests = [cell_num(env["c"], r, 1) for r in range(1, 7)]
        self.assertTrue(np.allclose(
            ests, [2, -7 / 6, 7 / 6, 1, 0.5, -0.5]))
        stats = env["s"].data[0][0]
        self.assertEqual(stats["source"], "aoctool")
        self.assertEqual(stats["gnames"].data, [["1"], ["2"]])
        self.assertTrue(np.allclose(stats["n"], [[3], [3]]))
        self.assertAlmostEqual(float(stats["s"].ravel()[0]),
                               math.sqrt(1 / 6))
        self.assertEqual(float(stats["df"].ravel()[0]), 2.0)
        self.assertEqual(float(stats["model"].ravel()[0]), 5.0)
        self.assertTrue(np.allclose(stats["intercepts"],
                                    [[5 / 6], [19 / 6]]))
        self.assertTrue(np.allclose(stats["slopes"], [[1.5], [0.5]]))

    def test_atab_oracle(self):
        env = run(f"[h,a,c,s]=aoctool({X},{Y},{G},0.05,"
                  "'Weight','MPG','Year','off')")
        self.assertEqual(env["a"].data[0],
                         ["Source", "d.f.", "Sum Sq", "Mean Sq",
                          "F", "Prob>F"])
        self.assertEqual([env["a"].data[r][0] for r in range(1, 6)],
                         ["Year", "Weight", "Year*Weight",
                          "Error", "Total"])
        ss = [cell_num(env["a"], r, 2) for r in range(1, 6)]
        self.assertTrue(np.allclose(ss, [8 / 3, 4, 1, 1 / 3, 8]))
        f = [cell_num(env["a"], r, 4) for r in range(1, 4)]
        self.assertTrue(np.allclose(f, [16, 24, 6]))
        p = [cell_num(env["a"], r, 5) for r in range(1, 4)]
        self.assertTrue(np.allclose(
            p, [1 - math.sqrt(v / (v + 2)) for v in (16, 24, 6)]))

    def test_other_models_oracle(self):
        cases = {
            "same mean": ([3.0], math.sqrt(8 / 5), 5, 1),
            "separate means": ([3, -2 / 3, 2 / 3],
                               math.sqrt(4 / 3), 4, 2),
            "same line": ([2.0, 1.0], 1.0, 4, 3),
            "parallel lines": ([2, -2 / 3, 2 / 3, 1], 2 / 3, 3, 4),
        }
        for model, (ests, s, df, code) in cases.items():
            env = run(f"[h,a,c,s]=aoctool({X},{Y},{G},0.05,"
                      f"'','','','off','{model}')")
            got = [cell_num(env["c"], r, 1)
                   for r in range(1, env["c"].shape[0])]
            self.assertTrue(np.allclose(got, ests), model)
            stats = env["s"].data[0][0]
            self.assertAlmostEqual(float(stats["s"].ravel()[0]), s,
                                   msg=model)
            self.assertEqual(float(stats["df"].ravel()[0]), df,
                             msg=model)
            self.assertEqual(float(stats["model"].ravel()[0]), code,
                             msg=model)

    def test_cellstr_group_and_nan_row_dropped(self):
        # Gholam: ردیف NaN حذف می‌شود و گروه‌ها مرتب الفبایی‌اند؛
        # 'a' همان گروه ۲ دستی و 'b' گروه ۱ است
        env = run("[h,a,c,s]=aoctool([0;1;2;0;1;2;9],"
                  "[1;2;4;3;4;4;nan],"
                  "{'b';'b';'b';'a';'a';'a';'a'})")
        stats = env["s"].data[0][0]
        self.assertEqual(stats["gnames"].data, [["a"], ["b"]])
        self.assertTrue(np.allclose(stats["intercepts"],
                                    [[19 / 6], [5 / 6]]))
        self.assertTrue(np.allclose(stats["n"], [[3], [3]]))

    def test_errors(self):
        for src in (f"[h,a,c,s]=aoctool({X},{Y},{G},2)",
                    f"[h,a,c,s]=aoctool({X},{Y},{G},0.05,'','','',"
                    "'off','bogus')",
                    f"[h,a,c,s]=aoctool({X},{Y},{G},0.05,'','','',"
                    "'maybe')",
                    "[h,a,c,s]=aoctool([0;1],[1;2],[1;1])",
                    "[h,a,c,s]=aoctool([0;0;1;1],[1;2;3;4],"
                    "[1;1;2;2])",
                    f"[h,a,c,s]=aoctool({X},[1;2],{G})"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
