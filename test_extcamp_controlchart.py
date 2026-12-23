#!/usr/bin/env python3
"""Guard: controlchart (external-sample campaign 2026-12-23).

The documented stats = controlchart(X) call was undefined.
Witnesses are hand-computed: grand mean of the sample matrix,
sigma by the default 'std' method (mean subgroup std / c4(5),
c4(5)=0.9399856) and by 'range' (Rbar / d2(5)=2.326), subgroup
means/ranges, and xbar limits mu +/- 3 sigma/sqrt(n).
"""
import unittest

import numpy as np

from mr import run_source

X = ("X = [74.01 73.99 74.02 74.00 73.98;"
     "74.03 74.01 73.99 74.02 74.00;"
     "73.98 74.00 73.97 74.01 73.99;"
     "74.02 74.04 74.01 73.99 74.00];")
DATA = np.array(
    [[74.01, 73.99, 74.02, 74.00, 73.98],
     [74.03, 74.01, 73.99, 74.02, 74.00],
     [73.98, 74.00, 73.97, 74.01, 73.99],
     [74.02, 74.04, 74.01, 73.99, 74.00]])


def field(env, name, f):
    return env[name].data[0][0][f]


class TestControlchart(unittest.TestCase):
    def test_stats_fields(self):
        e = run_source(X + "s = controlchart(X);").env
        self.assertAlmostEqual(
            float(np.asarray(field(e, "s", "mu")).ravel()[0]),
            DATA.mean(), places=12)
        np.testing.assert_allclose(
            np.asarray(field(e, "s", "mean"), float).ravel(),
            DATA.mean(axis=1), rtol=0, atol=1e-12)
        np.testing.assert_allclose(
            np.asarray(field(e, "s", "range"), float).ravel(),
            DATA.max(axis=1) - DATA.min(axis=1), rtol=0, atol=1e-12)
        self.assertEqual(
            float(np.asarray(field(e, "s", "n")).ravel()[0]), 5.0)

    def test_sigma_methods(self):
        e = run_source(X + "s = controlchart(X);").env
        c4 = 0.9399856029866254
        want = DATA.std(axis=1, ddof=1).mean() / c4
        self.assertAlmostEqual(
            float(np.asarray(field(e, "s", "sigma")).ravel()[0]),
            want, places=12)
        e = run_source(
            X + "s = controlchart(X, 'sigma', 'range');").env
        rbar = (DATA.max(axis=1) - DATA.min(axis=1)).mean()
        self.assertAlmostEqual(
            float(np.asarray(field(e, "s", "sigma")).ravel()[0]),
            rbar / 2.326, places=12)

    def test_plotdata_limits(self):
        e = run_source(X + "[s, p] = controlchart(X);").env
        mu = DATA.mean()
        sigma = float(np.asarray(field(e, "s", "sigma")).ravel()[0])
        self.assertAlmostEqual(
            float(np.asarray(field(e, "p", "ucl")).ravel()[0]),
            mu + 3 * sigma / np.sqrt(5), places=12)
        self.assertAlmostEqual(
            float(np.asarray(field(e, "p", "lcl")).ravel()[0]),
            mu - 3 * sigma / np.sqrt(5), places=12)


if __name__ == "__main__":
    unittest.main()
