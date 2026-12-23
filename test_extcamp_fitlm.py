#!/usr/bin/env python3
"""Guard: fitlm Coefficients table (external campaign wave 2).

mdl.Coefficients was a bare [Estimate SE tStat pValue] matrix,
so the documented mdl.Coefficients.Estimate(i) form died on
field access. It is now the MATLAB table with (Intercept)/x1..
row names; fitglm shares the form.
"""
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


class TestFitlmCoefficients(unittest.TestCase):
    def test_estimate_field_access(self):
        e = env("mdl = fitlm((1:5)', 1 + 2*(1:5)' + "
                "[0.1;-0.2;0.15;-0.1;0.05]);"
                "b = mdl.Coefficients.Estimate;"
                "se = mdl.Coefficients.SE;"
                "p = mdl.Coefficients.pValue;")
        np.testing.assert_allclose(
            np.asarray(e["b"], dtype=float).ravel(), [1, 2],
            atol=1e-12)
        self.assertEqual(np.asarray(e["se"]).shape, (2, 1))
        self.assertLess(
            float(np.asarray(e["p"]).ravel()[1]), 1e-4)

    def test_no_intercept_rows(self):
        e = env("mdl = fitlm((1:5)', 2*(1:5)', "
                "'Intercept', false);"
                "b = mdl.Coefficients.Estimate;")
        np.testing.assert_allclose(
            np.asarray(e["b"], dtype=float).ravel(), [2],
            atol=1e-12)


if __name__ == "__main__":
    unittest.main()
