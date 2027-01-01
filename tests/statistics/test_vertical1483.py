#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1483 guard: survival on CoxModel.

Oracles independent of the implementation path: baseline
survival is exp(-cumulative hazard) by definition, predictor
survival is baseline survival raised to the hand-computed
hazard ratio exp((x-baseline)Beta) with the Octave-example
coefficients, categorical survival at the reference level
equals baseline survival and at the other level equals
baseline raised to exp(Beta), 'Time' interpolation is the
hand midpoint of neighbouring baseline values, the five
documented extrapolation methods act as documented outside
the range, and stratified cells use each stratum's own
hazard block (checked against exp(-H) read off the model).
"""
import math
import unittest

import numpy as np

import mr

X = "[2 0;5 1;3 0;8 1;4 0;7 1;6 0;9 1;5 0;10 1]"
T = "[4;6;8;11;13;16;18;21;25;30]"
CENS = "[0;0;1;0;0;1;0;0;1;0]"
FIT = f"m=fitcox({X},{T},'Censoring',{CENS});"


def run(src):
    return mr.run_source(src).env


def col(env, name):
    return np.asarray(env[name], dtype=float).ravel()


class Test1483(unittest.TestCase):
    def test_baseline_survival_is_exp_minus_hazard(self):
        # Gholam: بقای مبنا تعریفاً exp(-H) است و Tout همان
        # زمان‌های Hazard.
        env = run(FIT + "[s,tout]=survival(m);hz=m.Hazard")
        hz = np.asarray(env["hz"], dtype=float)
        np.testing.assert_allclose(col(env, "tout"), hz[:, 0])
        np.testing.assert_allclose(col(env, "s"),
                                   np.exp(-hz[:, 1]))
        self.assertEqual(col(env, "s")[0], 1.0)
        self.assertTrue(np.all(np.diff(col(env, "s")) < 0))

    def test_predictor_survival_hazard_ratio_power(self):
        env = run(FIT + "s=survival(m,[2 0;5.9 0.5]);"
                  "sb=survival(m)")
        s = np.asarray(env["s"], dtype=float)
        sb = col(env, "sb")
        beta = np.array([-1.04227777, 3.37448423])
        hr = math.exp((np.array([2.0, 0.0])
                       - [5.9, 0.5]) @ beta)
        np.testing.assert_allclose(s[:, 0], sb ** hr,
                                   atol=1e-6)
        # at the baseline predictors survival is baseline
        np.testing.assert_allclose(s[:, 1], sb, atol=1e-12)

    def test_categorical_levels(self):
        # documented lightbulb shape: categorical 0/1,
        # survival(mdl,0) reference, survival(mdl,1) other
        env = run("m=fitcox([0;1;0;1;0;1;0;1],"
                  "[5;9;3;7;12;4;15;6],"
                  "'CategoricalPredictors','all');"
                  "s0=survival(m,0);s1=survival(m,1);"
                  "sb=survival(m);b=m.Coefficients.Beta")
        np.testing.assert_allclose(col(env, "s0"),
                                   col(env, "sb"))
        np.testing.assert_allclose(
            col(env, "s1"),
            col(env, "sb") ** math.exp(col(env, "b")[0]))

    def test_categorical_three_levels_reference(self):
        env = run("m=fitcox([1;2;3;1;2;3;1;2;3],"
                  "[5;9;3;7;12;4;15;6;10],"
                  "'CategoricalPredictors','all');"
                  "s1=survival(m,1);sb=survival(m);"
                  "s3=survival(m,3);b=m.Coefficients.Beta")
        np.testing.assert_allclose(col(env, "s1"),
                                   col(env, "sb"))
        np.testing.assert_allclose(
            col(env, "s3"),
            col(env, "sb") ** math.exp(col(env, "b")[1]))

    def test_time_interpolation_midpoint(self):
        env = run(FIT + "[sb,tout]=survival(m);"
                  "sm=survival(m,'Time',5)")
        sb, tout = col(env, "sb"), col(env, "tout")
        # hazard times start [4;4;6;...] (leading zero-hazard
        # row); 5 is midway between 4 and 6
        self.assertEqual(list(tout[:3]), [4.0, 4.0, 6.0])
        self.assertAlmostEqual(col(env, "sm")[0],
                               0.5 * (sb[1] + sb[2]),
                               places=12)

    def test_extrapolation_methods(self):
        env = run(FIT + "sb=survival(m);"
                  "sn=survival(m,'Time',[1 99]);"
                  "sx=survival(m,'Time',[1 99],"
                  "'ExtrapolationMethod','none');"
                  "st=survival(m,'Time',[1 99],"
                  "'ExtrapolationMethod','next');"
                  "sp=survival(m,'Time',[1 99],"
                  "'ExtrapolationMethod','previous')")
        sb = col(env, "sb")
        np.testing.assert_allclose(col(env, "sn"),
                                   [sb[0], sb[-1]])
        self.assertTrue(np.all(np.isnan(col(env, "sx"))))
        self.assertEqual(col(env, "st")[0], sb[0])
        self.assertTrue(np.isnan(col(env, "st")[1]))
        self.assertTrue(np.isnan(col(env, "sp")[0]))
        self.assertEqual(col(env, "sp")[1], sb[-1])

    def test_stratified_cells(self):
        env = run(f"m=fitcox({X},{T},'Censoring',{CENS},"
                  "'Stratification',"
                  "[1;1;1;1;1;2;2;2;2;2]);"
                  "s=survival(m,[4.4 0.4;7.4 0.6],[1;2]);"
                  "hz=m.Hazard")
        hz = np.asarray(env["hz"], dtype=float)
        cells = env["s"]
        self.assertEqual(cells.shape, (2, 1))
        for k in (0, 1):
            block = hz[hz[:, 2] == k + 1]
            got = np.asarray(cells.data[k][0],
                             dtype=float).ravel()
            # X at each stratum mean: hr = 1
            np.testing.assert_allclose(
                got, np.exp(-block[:, 1]))

    def test_named_errors(self):
        for src in ("s=survival(3)",
                    FIT + "s=survival(m,[1 2 3])",
                    FIT + "s=survival(m,'Bogus',1)",
                    FIT + "s=survival(m,'Time',5,"
                    "'ExtrapolationMethod','bogus')",
                    f"m=fitcox({X},{T},'Stratification',"
                    "[1;1;1;1;1;2;2;2;2;2]);"
                    "s=survival(m,[2 0])",
                    "m=fitcox([0;1;0;1],[5;9;3;7],"
                    "'CategoricalPredictors','all');"
                    "s=survival(m,7)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
