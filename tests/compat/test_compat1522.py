#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1522 guard: multcompare on anovan stats (documented
[p,tbl,stats]=anovan(...); c=multcompare(stats) errored before
this step) with 'Dimension' marginal means, and capaplot's
documented scalar within-specs probability (it returned a
101x2 density curve as first output before).

Oracles independent of the implementation: hand Tukey HSD for
the balanced one-way case (q0.95(k=2,df=4)*sqrt(MSE/n)), cell
means of the balanced 2x2 interaction design, an unbalanced
two-way main-effects LS mean recomputed here by dummy-coded
OLS (a different coding from the effect coding under test),
and the normal CDF closed form for capaplot.
"""
import math
import unittest

import numpy as np
from scipy import stats as st

import mr
from mr import EvalError


def run(src):
    return mr.run_source(src).env


def arr(env, name):
    return np.asarray(env[name], dtype=float)


class TestCompat1522(unittest.TestCase):
    def test_anovan_oneway_witness(self):
        env = run("[p,t,s]=anovan([1 2 3 4 5 6]',"
                  "{[1 1 1 2 2 2]},'display','off');"
                  "[c,m,h,g]=multcompare(s,'display','off')")
        # Means 2 and 5, MSE=1, df=4, n=3 each.
        half = st.studentized_range.ppf(0.95, 2, 4) \
            * math.sqrt(1.0 / 3.0)
        np.testing.assert_allclose(
            arr(env, "m"),
            [[2, 1 / math.sqrt(3)], [5, 1 / math.sqrt(3)]],
            rtol=1e-12)
        np.testing.assert_allclose(
            arr(env, "c")[0, :5],
            [1, 2, -3 - half, -3, -3 + half], rtol=1e-12)
        self.assertAlmostEqual(arr(env, "c")[0, 5],
                               0.021311641128756727, places=12)
        np.testing.assert_array_equal(arr(env, "h"), [[1]])
        np.testing.assert_array_equal(arr(env, "g"), [[1], [2]])

    def test_anovan_dimension_and_cells(self):
        base = ("[p,t,s]=anovan([1 2 3 4 5 6 7 8]',"
                "{[1 1 2 2 1 1 2 2],[1 2 1 2 1 2 1 2]},"
                "'model','interaction','display','off');")
        # Cell means 3,4,5,6; MSE=8, df=4.
        env = run(base + "[c,m]=multcompare(s,'Dimension',"
                         "[1 2],'display','off')")
        np.testing.assert_allclose(
            arr(env, "m")[:, 0], [3, 4, 5, 6], rtol=1e-12)
        np.testing.assert_allclose(
            arr(env, "m")[:, 1], [2, 2, 2, 2], rtol=1e-12)
        # Marginal means over factor 2: 4 and 5, SE sqrt(8/4).
        env = run(base + "[c,m]=multcompare(s,'Dimension',2,"
                         "'display','off')")
        np.testing.assert_allclose(
            arr(env, "m"),
            [[4, math.sqrt(2)], [5, math.sqrt(2)]],
            rtol=1e-12)
        # Default dimension is 1: means 3.5 and 5.5.
        env = run(base + "[c,m]=multcompare(s,'display','off')")
        np.testing.assert_allclose(
            arr(env, "m")[:, 0], [3.5, 5.5], rtol=1e-12)

    def test_anovan_unbalanced_ls_means(self):
        # Unbalanced 2x2 main effects; LS means by dummy-coded
        # OLS here, marginalising the other factor equally.
        y = np.array([1., 2, 3, 10, 4, 12, 13])
        a = np.array([1, 1, 1, 1, 2, 2, 2])
        b = np.array([1, 1, 2, 2, 1, 2, 2])
        X = np.column_stack([np.ones(7), (a == 2), (b == 2)])
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ beta
        mse = float(resid @ resid) / 4
        # LS mean A=1: beta0 + beta_b/2; A=2 adds beta_a.
        ls = np.array([beta[0] + beta[2] / 2,
                       beta[0] + beta[1] + beta[2] / 2])
        L = np.array([[1, 0, 0.5], [1, 1, 0.5]])
        cov = mse * L @ np.linalg.inv(X.T @ X) @ L.T
        env = run("[p,t,s]=anovan([1 2 3 10 4 12 13]',"
                  "{[1 1 1 1 2 2 2],[1 1 2 2 1 2 2]},"
                  "'display','off');"
                  "[c,m]=multcompare(s,'display','off')")
        np.testing.assert_allclose(arr(env, "m")[:, 0], ls,
                                   rtol=1e-10)
        np.testing.assert_allclose(
            arr(env, "m")[:, 1], np.sqrt(np.diag(cov)),
            rtol=1e-10)
        se_diff = math.sqrt(cov[0, 0] + cov[1, 1]
                            - 2 * cov[0, 1])
        half = st.studentized_range.ppf(0.95, 2, 4) \
            / math.sqrt(2) * se_diff
        np.testing.assert_allclose(
            arr(env, "c")[0, 2:5],
            [ls[0] - ls[1] - half, ls[0] - ls[1],
             ls[0] - ls[1] + half], rtol=1e-10)

    def test_anovan_ctypes_and_errors(self):
        base = ("[p,t,s]=anovan([1 2 3 4 5 6]',"
                "{[1 1 1 2 2 2]},'display','off');")
        env = run(base + "c1=multcompare(s,'CType','hsd',"
                         "'display','off');"
                         "c2=multcompare(s,'CType',"
                         "'tukey-kramer','display','off');"
                         "c3=multcompare(s,'CType','lsd',"
                         "'display','off')")
        np.testing.assert_allclose(arr(env, "c1"),
                                   arr(env, "c2"), rtol=1e-12)
        # LSD half-width: t0.975,4 * sqrt(2/3).
        half = st.t.ppf(0.975, 4) * math.sqrt(2 / 3)
        self.assertAlmostEqual(arr(env, "c3")[0, 4], -3 + half,
                               places=10)
        for src in (base + "c=multcompare(s,'Dimension',2)",
                    base + "c=multcompare(s,'Dimension',0)",
                    base + "c=multcompare(s,'CType','dunnett')",
                    "[p,t,s]=anova1([1 2 3;4 5 6]','off');"
                    "c=multcompare(s,'Dimension',1)"):
            with self.assertRaises(EvalError):
                run(src)

    def test_capaplot_scalar_probability(self):
        env = run("p=capaplot([10 20 30 40 50],[5 60])")
        mu, sigma = 30.0, math.sqrt(250.0)
        expected = st.norm.cdf((60 - mu) / sigma) \
            - st.norm.cdf((5 - mu) / sigma)
        self.assertEqual(arr(env, "p").shape, (1, 1))
        self.assertAlmostEqual(float(arr(env, "p")[0, 0]),
                               expected, places=12)
        self.assertAlmostEqual(expected, 0.9141870654, places=9)
        env = run("[p,h,st,c,n]=capaplot([1 2 3 4 5],[0 6],"
                  "'normal')")
        self.assertEqual(arr(env, "h").shape, (101, 2))
        self.assertEqual(arr(env, "n").sum(), 5)
        with self.assertRaises(EvalError):
            run("p=capaplot([1 2 3 4 5],[0 6],'weibull')")


    def test_findall_after_jitter_plot(self):
        # Regression: the lazy predecessor placeholder was
        # recorded as the findall delegate, so the wrapper
        # called itself (recursion-depth EvalError).
        env = run("J=jitter([0 1 2 3 4 5],[-1 1 -1 1 -1 1],"
                  "'SymbolTime',2,'SymbolThresholds',0,"
                  "'Plot',1);"
                  " s=numel(findall(0,'type','figure'));")
        self.assertGreater(float(arr(env, "s")[0, 0]), 0)


if __name__ == "__main__":
    unittest.main()
