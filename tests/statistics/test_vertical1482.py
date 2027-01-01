#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1482 guard: fitcox depth.

Oracles independent of the implementation path: the GNU
Octave statistics coxphfit worked example (the documented
fitcox fit must land on the same coefficients and
log-likelihood), the documented default Baseline mean(X)
and categorical baseline 0, hazardratio as exp((X-baseline)
Beta) computed by hand, the coefci Wald interval with the
tabulated z(0.975) = 1.959964, dummy-variable equivalence
(categorical 0/1 equals the continuous 0/1 column), and
stratification collapsing to the plain fit under one level.
"""
import math
import unittest

import numpy as np

import mr

X = "[2 0;5 1;3 0;8 1;4 0;7 1;6 0;9 1;5 0;10 1]"
T = "[4;6;8;11;13;16;18;21;25;30]"
CENS = "[0;0;1;0;0;1;0;0;1;0]"


def run(src):
    return mr.run_source(src).env


def col(env, name):
    return np.asarray(env[name], dtype=float).ravel()


class Test1482(unittest.TestCase):
    def test_octave_example_coefficients(self):
        # Gholam: همان مثال مستند Octave؛ fitcox باید روی
        # همان b و logl بنشیند.
        env = run(f"m=fitcox({X},{T},'Censoring',{CENS});"
                  "b=m.Coefficients.Beta;l=m.LogLikelihood;"
                  "se=m.StandardError;nc=m.NumCoefficients")
        np.testing.assert_allclose(col(env, "b"),
                                   [-1.0423, 3.3745], atol=5e-5)
        self.assertAlmostEqual(float(col(env, "l")[0]),
                               -7.6974, places=4)
        self.assertTrue(np.all(col(env, "se") > 0))
        self.assertEqual(float(col(env, "nc")[0]), 2.0)

    def test_default_baseline_is_mean_x(self):
        env = run(f"m=fitcox({X},{T},'Censoring',{CENS});"
                  "base=m.Baseline;hz=m.Hazard")
        np.testing.assert_allclose(col(env, "base"),
                                   [5.9, 0.5])
        hazard = np.asarray(env["hz"], dtype=float)
        self.assertEqual(hazard.shape, (8, 2))
        np.testing.assert_allclose(hazard[0], [4, 0.0])
        self.assertTrue(np.all(np.diff(hazard[:, 1]) > 0))

    def test_hazardratio_by_hand(self):
        env = run(f"m=fitcox({X},{T},'Censoring',{CENS});"
                  "h=hazardratio(m,[2 0]);"
                  "h0=hazardratio(m,[5.9 0.5]);"
                  "hb=hazardratio(m,[2 0],'Baseline',0)")
        beta = np.array([-1.04227777, 3.37448423])
        expect = math.exp((np.array([2.0, 0.0])
                           - [5.9, 0.5]) @ beta)
        self.assertAlmostEqual(float(col(env, "h")[0]),
                               expect, places=5)
        self.assertAlmostEqual(float(col(env, "h0")[0]), 1.0,
                               places=10)
        self.assertAlmostEqual(
            float(col(env, "hb")[0]),
            math.exp(np.array([2.0, 0.0]) @ beta), places=5)

    def test_coefci_wald(self):
        env = run(f"m=fitcox({X},{T},'Censoring',{CENS});"
                  "ci=coefci(m);b=m.Coefficients.Beta;"
                  "se=m.StandardError")
        ci = np.asarray(env["ci"], dtype=float)
        z = 1.959963984540054
        np.testing.assert_allclose(
            ci[:, 0], col(env, "b") - z * col(env, "se"),
            atol=1e-7)
        np.testing.assert_allclose(
            ci[:, 1], col(env, "b") + z * col(env, "se"),
            atol=1e-7)

    def test_categorical_dummy_equivalence(self):
        # Gholam: دسته‌ای ۰/۱ همان ستون پیوستهٔ ۰/۱ است و
        # Baseline دسته‌ای صفر مستند است.
        data = "[0;0;1;1;0;1;0;1]"
        times = "[5;9;3;7;12;4;15;6]"
        env = run(f"mc=fitcox({data},{times},"
                  "'CategoricalPredictors','all');"
                  f"mp=fitcox({data},{times});"
                  "bc=mc.Coefficients.Beta;"
                  "bp=mp.Coefficients.Beta;base=mc.Baseline")
        np.testing.assert_allclose(col(env, "bc"),
                                   col(env, "bp"), atol=1e-9)
        np.testing.assert_allclose(col(env, "base"), [0.0])
        coef = env["mc"].data[0][0]["Coefficients"]
        self.assertEqual(coef.rownames, ["X1_1"])

    def test_stratification_levels_and_collapse(self):
        data = "[0;1;0;1;0;1;0;1]"
        times = "[5;9;3;7;12;4;15;6]"
        env = run(f"m=fitcox({data},{times},"
                  "'Stratification',[1;1;1;1;2;2;2;2]);"
                  "s=m.Stratification;hz=m.Hazard;"
                  f"m1=fitcox({data},{times},"
                  "'Stratification',ones(8,1));"
                  f"m0=fitcox({data},{times});"
                  "b1=m1.Coefficients.Beta;"
                  "b0=m0.Coefficients.Beta")
        np.testing.assert_allclose(col(env, "s"), [1, 2])
        hazard = np.asarray(env["hz"], dtype=float)
        self.assertEqual(hazard.shape[1], 3)
        np.testing.assert_allclose(col(env, "b1"),
                                   col(env, "b0"), atol=1e-9)

    def test_predictor_names_and_residuals(self):
        env = run(f"m=fitcox({X},{T},'Censoring',{CENS},"
                  "'PredictorNames',{'Age','Sex'});"
                  "pn=m.PredictorNames;rn=m.ResponseName")
        names = env["pn"]
        flat = [names.data[r][0] for r in range(2)]
        self.assertEqual(flat, ["Age", "Sex"])
        resid = env["m"].data[0][0]["Residuals"]
        self.assertEqual(
            resid.names,
            ["CoxSnell", "Deviance", "Martingale",
             "Schoenfeld", "ScaledSchoenfeld", "Score",
             "ScaledScore"])
        cs = np.asarray(resid.cols[0], dtype=float).ravel()
        mart = np.asarray(resid.cols[2], dtype=float).ravel()
        event = 1 - np.array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0],
                             dtype=float)
        np.testing.assert_allclose(cs + mart, event,
                                   atol=1e-9)

    def test_named_errors(self):
        for src in (f"m=fitcox({X},{T},'Bogus',1)",
                    "m=fitcox([0;1],[1])",
                    "h=hazardratio(3,[1])",
                    f"m=fitcox({X},{T},"
                    "'CategoricalPredictors',9)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
