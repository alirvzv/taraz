#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1485 guard: hazardratio on categorical and
stratified CoxModel.

Oracles independent of the implementation path: hand
exp((encoded-baseline)*Beta) arithmetic from the model's own
Beta and the documented dummy encoding / stratum-mean
baseline, the baseline-row identity hazardratio == 1, the
categorical level-vs-reference ratio exp(Beta_dummy), and
consistency with survival (step 1483): log(s)/log(s_base)
equals the hazard ratio.
"""
import math
import unittest

import numpy as np

import mr

# continuous X1 (mean 5.5) + categorical X2 in {1,2,3}
CAT_FIT = ("m=fitcox([2 1;5 2;3 3;8 1;4 2;7 3;6 1;9 2;"
           "5 3;10 1],[4;6;8;11;13;16;18;21;25;30],"
           "'CategoricalPredictors',2);")
# stratified: stratum 1 X mean 0.5, stratum 2 X mean 0.5 too;
# use uneven means: s1 rows X=[0,0,1] mean 1/3, s2 X=[1,1,0,1]
STRAT_FIT = ("m=fitcox([0;0;1;1;1;0;1;0;1;0],"
             "[3;5;8;4;9;12;7;15;11;18],"
             "'Stratification',[1;1;1;2;2;2;2;1;2;1]);")


def run(src):
    return mr.run_source(src).env


def col(env, name):
    return np.asarray(env[name], dtype=float).ravel()


class Test1485(unittest.TestCase):
    def test_categorical_hand_arithmetic(self):
        env = run(CAT_FIT + "h=hazardratio(m,[2 1;2 2;2 3;"
                  "5.5 1]);b=m.Coefficients.Beta")
        beta = col(env, "b")  # [X1, X2_2, X2_3]
        self.assertEqual(len(beta), 3)
        want = [math.exp((2 - 5.9) * beta[0]),
                math.exp((2 - 5.9) * beta[0] + beta[1]),
                math.exp((2 - 5.9) * beta[0] + beta[2]),
                math.exp((5.5 - 5.9) * beta[0])]
        # Gholam: میانگین X1 دادهٔ بالا ۵٫۹ است نه ۵٫۵؛
        # اوراکل دستی با همان عدد حساب می‌شود.
        np.testing.assert_allclose(col(env, "h"), want,
                                   rtol=1e-12)

    def test_categorical_baseline_row_is_one(self):
        # X1 at its mean 5.9 and reference level 1 -> hr 1
        env = run(CAT_FIT + "h=hazardratio(m,[5.9 1])")
        self.assertAlmostEqual(col(env, "h")[0], 1.0,
                               places=12)

    def test_categorical_level_ratio_is_exp_beta(self):
        env = run(CAT_FIT + "h=hazardratio(m,[4 1;4 2;4 3]);"
                  "b=m.Coefficients.Beta")
        h, beta = col(env, "h"), col(env, "b")
        self.assertAlmostEqual(h[1] / h[0],
                               math.exp(beta[1]), places=12)
        self.assertAlmostEqual(h[2] / h[0],
                               math.exp(beta[2]), places=12)

    def test_categorical_baseline_override_forms(self):
        env = run(CAT_FIT
                  + "h0=hazardratio(m,[4 2],'Baseline',0);"
                  "hp=hazardratio(m,[4 2],'Baseline',[4 1]);"
                  "b=m.Coefficients.Beta")
        beta = col(env, "b")
        self.assertAlmostEqual(
            col(env, "h0")[0],
            math.exp(4 * beta[0] + beta[1]), places=12)
        # predictor-length baseline [4 1] encodes to [4 0 0]
        self.assertAlmostEqual(
            col(env, "hp")[0], math.exp(beta[1]), places=12)

    def test_stratified_stratum_mean_baseline(self):
        env = run(STRAT_FIT + "h=hazardratio(m,[1;1;0],[1;2;1]);"
                  "b=m.Coefficients.Beta")
        beta = col(env, "b")[0]
        # stratum 1 X = [0,0,1,0,0] mean 0.2;
        # stratum 2 X = [1,1,0,1,1] mean 0.8
        want = [math.exp((1 - 0.2) * beta),
                math.exp((1 - 0.8) * beta),
                math.exp((0 - 0.2) * beta)]
        np.testing.assert_allclose(col(env, "h"), want,
                                   rtol=1e-12)

    def test_stratified_baseline_override_zero(self):
        env = run(STRAT_FIT
                  + "h=hazardratio(m,[1;0],[2;1],'Baseline',0);"
                  "b=m.Coefficients.Beta")
        beta = col(env, "b")[0]
        np.testing.assert_allclose(
            col(env, "h"), [math.exp(beta), 1.0], rtol=1e-12)

    def test_survival_consistency_categorical(self):
        env = run(CAT_FIT + "h=hazardratio(m,[8 3]);"
                  "[s,t]=survival(m,[8 3]);[s0,t0]=survival(m)")
        s, s0 = col(env, "s"), col(env, "s0")
        ok = (s0 > 0) & (s0 < 1)
        ratio = np.log(s[ok]) / np.log(s0[ok])
        np.testing.assert_allclose(
            ratio, col(env, "h")[0], rtol=1e-9)

    def test_continuous_form_unchanged(self):
        env = run("m=fitcox([2 0;5 1;3 0;8 1;4 0;7 1;6 0;9 1],"
                  "[4;6;8;11;13;16;18;21]);"
                  "h=hazardratio(m,[2 0]);b=m.Coefficients.Beta;"
                  "bl=m.Baseline")
        beta, base = col(env, "b"), col(env, "bl")
        self.assertAlmostEqual(
            col(env, "h")[0],
            math.exp(float((np.array([2.0, 0.0]) - base)
                           @ beta)), places=12)

    def test_named_errors(self):
        for src in (CAT_FIT + "h=hazardratio(m,[4 9])",
                    STRAT_FIT + "h=hazardratio(m,1)",
                    STRAT_FIT + "h=hazardratio(m,1,7)",
                    STRAT_FIT + "h=hazardratio(m,[1;1],1)",
                    CAT_FIT + "h=hazardratio(m,[4 2],1)",
                    CAT_FIT + "h=hazardratio(m,[4 2 1])"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
