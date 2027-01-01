#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1484 guard: linhyptest / plotSurvival /
discardResiduals on CoxModel (+ LinearModel forms).

Oracles independent of the implementation path: the last
linhyptest row equals the last coefficient's own pValue (the
documented readmissiontimes identity, 0.095973 for Weight),
the two-coefficient first row is exp(-W/2) for the
hand-computed Wald statistic W (chi-square with 2 df closed
form), the LinearModel single-row F is the squared tStat
with p from scipy's F survival function (the implementation
uses the incomplete beta), plotSurvival returns exactly the
survival curve, and discardResiduals empties Residuals while
the original model keeps its residuals.
"""
import math
import unittest

import numpy as np
from scipy import stats as _stats

import mr

X = "[2 0;5 1;3 0;8 1;4 0;7 1;6 0;9 1;5 0;10 1]"
T = "[4;6;8;11;13;16;18;21;25;30]"
CENS = "[0;0;1;0;0;1;0;0;1;0]"
FIT = f"m=fitcox({X},{T},'Censoring',{CENS});"


def run(src):
    return mr.run_source(src).env


def col(env, name):
    return np.asarray(env[name], dtype=float).ravel()


class Test1484(unittest.TestCase):
    def test_cox_linhyptest_rows_and_last_row_identity(self):
        # Gholam: سطر آخر همان pValue ضریب آخر است؛ مثال
        # مستند readmissiontimes همین هویت را نشان می‌دهد.
        env = run(FIT + "t=linhyptest(m);p=t.pValue;"
                  "q=t.Predictor;cp=m.Coefficients.pValue")
        self.assertEqual([env["q"].data[i][0]
                          for i in range(2)],
                         ["Empty Model", "X1"])
        self.assertAlmostEqual(col(env, "p")[1],
                               col(env, "cp")[1], places=12)
        self.assertTrue(np.all((col(env, "p") > 0)
                               & (col(env, "p") < 1)))

    def test_cox_linhyptest_first_row_wald_closed_form(self):
        env = run(FIT + "t=linhyptest(m);p=t.pValue;"
                  "b=m.Coefficients.Beta;"
                  "cv=m.CoefficientCovariance")
        beta = col(env, "b")
        cov = np.asarray(env["cv"], dtype=float)
        w = float(beta @ np.linalg.inv(cov) @ beta)
        # chi-square df=2 survival is exp(-W/2)
        self.assertAlmostEqual(col(env, "p")[0],
                               math.exp(-w / 2.0), places=12)

    def test_cox_linhyptest_three_predictors_labels(self):
        env = run("m=fitcox([1 0 3;2 1 1;3 0 4;4 1 2;5 0 5;"
                  "6 1 3;7 0 2;8 1 4],[3;5;4;8;7;11;9;13]);"
                  "t=linhyptest(m);q=t.Predictor;p=t.pValue;"
                  "cp=m.Coefficients.pValue")
        self.assertEqual([env["q"].data[i][0]
                          for i in range(3)],
                         ["Empty Model", "X1", "X1, X2"])
        self.assertAlmostEqual(col(env, "p")[2],
                               col(env, "cp")[2], places=12)

    def test_linear_linhyptest_f_is_t_squared(self):
        env = run("lm=fitlm([1;2;3;4;5],[2;4;5;8;9]);"
                  "[p,F,r]=linhyptest(lm,[0 1]);"
                  "t=lm.Coefficients.tStat")
        self.assertAlmostEqual(col(env, "F")[0],
                               col(env, "t")[1] ** 2, places=9)
        self.assertEqual(col(env, "r")[0], 1.0)
        self.assertAlmostEqual(
            col(env, "p")[0],
            float(_stats.f.sf(col(env, "F")[0], 1, 3)),
            places=12)

    def test_linear_linhyptest_with_c_hand_value(self):
        # Beta = [0.2;1.8], Cov = [[0.29333,-0.08],
        # [-0.08,0.026667]]; L=[1 1], c=2 is exactly true
        # (0.2+1.8=2), so F=0 and p=1; c=1 gives
        # d=1, var(L*Beta)=0.29333-0.16+0.026667=0.16,
        # F=1/0.16=6.25.
        env = run("lm=fitlm([1;2;3;4;5],[2;4;5;8;9]);"
                  "[p0,F0]=linhyptest(lm,[1 1],2);"
                  "[p1,F1]=linhyptest(lm,[1 1],1)")
        self.assertAlmostEqual(col(env, "F0")[0], 0.0,
                               places=12)
        self.assertAlmostEqual(col(env, "p0")[0], 1.0,
                               places=12)
        self.assertAlmostEqual(col(env, "F1")[0], 6.25,
                               places=9)

    def test_plot_survival_equals_survival_curve(self):
        env = run(FIT + "[s,tout]=plotSurvival(m,[2 0;5.9 0.5]);"
                  "[sb,tb]=survival(m,[2 0;5.9 0.5]);"
                  "st=plotSurvival(m,'Time',[5 10])")
        np.testing.assert_allclose(
            np.asarray(env["s"], dtype=float),
            np.asarray(env["sb"], dtype=float))
        np.testing.assert_allclose(col(env, "tout"),
                                   col(env, "tb"))
        self.assertEqual(np.asarray(env["st"]).shape, (2, 1))

    def test_plot_survival_stratified_cells(self):
        env = run(f"m=fitcox({X},{T},'Censoring',{CENS},"
                  "'Stratification',"
                  "[1;1;1;1;1;2;2;2;2;2]);"
                  "s=plotSurvival(m,[4.4 0.4;7.4 0.6],[1;2]);"
                  "sb=survival(m,[4.4 0.4;7.4 0.6],[1;2])")
        self.assertEqual(env["s"].shape, (2, 1))
        for k in (0, 1):
            np.testing.assert_allclose(
                np.asarray(env["s"].data[k][0], dtype=float),
                np.asarray(env["sb"].data[k][0], dtype=float))

    def test_discard_residuals_cox_and_linear(self):
        # Gholam: کپی خالی می‌شود، اصل سر جایش می‌ماند.
        env = run(FIT + "m2=discardResiduals(m);"
                  "r1=m.Residuals;r2=m2.Residuals;"
                  "b1=m.Coefficients.Beta;"
                  "b2=m2.Coefficients.Beta;"
                  "lm=fitlm([1;2;3;4;5],[2;4;5;8;9]);"
                  "lm2=discardResiduals(lm);"
                  "ro=lm.Residuals.Raw;rd=lm2.Residuals.Raw")
        self.assertEqual(env["r1"].height, 10)
        self.assertEqual(env["r2"].height, 0)
        self.assertEqual(env["r2"].names, env["r1"].names)
        np.testing.assert_allclose(col(env, "b1"),
                                   col(env, "b2"))
        self.assertEqual(np.asarray(env["ro"]).shape, (5, 1))
        self.assertEqual(np.asarray(env["rd"]).size, 0)

    def test_named_errors(self):
        for src in ("t=linhyptest(3)",
                    FIT + "t=linhyptest(m,[1 0])",
                    "lm=fitlm([1;2;3],[2;4;5]);"
                    "p=linhyptest(lm)",
                    "lm=fitlm([1;2;3],[2;4;5]);"
                    "p=linhyptest(lm,[1 0 0])",
                    "s=plotSurvival(3)",
                    FIT + "s=plotSurvival(m,'Bogus',1)",
                    FIT + "s=plotSurvival(m,'Time',5,"
                    "'ExtrapolationMethod','none')",
                    "m2=discardResiduals(3)",
                    FIT + "m2=discardResiduals(m,m)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
