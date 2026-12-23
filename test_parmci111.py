#!/usr/bin/env python3
"""Guard for Plan-2 step 111: parmci / test-statistic contracts.

Documented MathWorks forms that Taraz broke (wave-2 external
campaign remainder: wblfit second output):
- [parmhat, parmci] = wblfit(data, alpha, censoring, freq):
  parmci is 2x2, not the scalar mean life (mean life stays as a
  third, Taraz-only output).
- [parmhat, parmci] = gevfit(data, alpha): parmci is 2x3, not the
  scalar log-likelihood (loglik/stats stay as extra outputs), and
  no invented 10-observation floor.
- [parmhat, parmci] = gpfit(data, alpha, theta): theta defaults
  to 0, and parmci is a real interval, not parmhat repeated.
- gamfit/betafit/evfit parmci: positive parameters get log-scale
  asymptotic intervals, so bounds cannot go negative.
- [h, p, jbstat, critval] = jbtest(x, alpha) and adtest likewise:
  the statistic is a scalar and alpha is positional.

Witnesses are recomputed here from the likelihood definitions
with scipy (different step sizes / optimiser than the modules),
not copied from the implementation.
"""
import math
import unittest

import numpy as np
from scipy import optimize, special, stats

from mr import run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


def log_ci(parm, nll, log_mask, alpha=0.05):
    """Asymptotic CI in transformed space, recomputed from nll."""
    parm = np.asarray(parm, float)
    log_mask = np.asarray(log_mask, bool)
    q0 = np.where(log_mask, np.log(np.abs(parm)), parm)

    def nll_q(q):
        return nll(np.where(log_mask, np.exp(q), q))

    k = len(q0)
    h = 1e-4 * np.maximum(1.0, np.abs(q0))
    hess = np.zeros((k, k))
    for i in range(k):
        ei = np.eye(k)[i] * h[i]
        hess[i, i] = (nll_q(q0 + ei) - 2 * nll_q(q0)
                      + nll_q(q0 - ei)) / h[i] ** 2
        for j in range(i + 1, k):
            ej = np.eye(k)[j] * h[j]
            hess[i, j] = hess[j, i] = (
                nll_q(q0 + ei + ej) - nll_q(q0 + ei - ej)
                - nll_q(q0 - ei + ej) + nll_q(q0 - ei - ej)) \
                / (4 * h[i] * h[j])
    se = np.sqrt(np.diag(np.linalg.inv(hess)))
    z = special.ndtri(1 - alpha / 2)
    lo, hi = q0 - z * se, q0 + z * se
    return np.vstack([np.where(log_mask, np.exp(lo), lo),
                      np.where(log_mask, np.exp(hi), hi)])


T = [152, 340, 521, 688, 905, 1140, 1395, 1710, 2080, 2540,
     3120, 3900]
TLIT = "[" + " ".join(str(v) for v in T) + "]"


class TestWblfit(unittest.TestCase):
    def test_parmci_shape_and_values(self):
        e = env(f"[p, ci, ml] = wblfit({TLIT});")
        p, ci = arr(e, "p"), arr(e, "ci")
        self.assertEqual(p.shape, (1, 2))
        self.assertEqual(ci.shape, (2, 2))
        t = np.array(T, float)
        # scipy MLE, independent of Taraz's profile bisection
        shape, _, scale = stats.weibull_min.fit(t, floc=0)
        self.assertAlmostEqual(p[0, 0], scale, places=4)
        self.assertAlmostEqual(p[0, 1], shape, places=6)

        def nll(parm):
            a, b = parm
            return -np.sum(np.log(b / a) + (b - 1) * np.log(t / a)
                           - (t / a) ** b)
        want = log_ci(p[0], nll, [True, True])
        np.testing.assert_allclose(ci, want, rtol=2e-3)
        self.assertTrue(np.all(ci[0] < p[0]))
        self.assertTrue(np.all(p[0] < ci[1]))
        # mean life preserved as third output
        self.assertAlmostEqual(
            arr(e, "ml")[0, 0],
            scale * math.gamma(1 + 1 / shape), places=4)

    def test_alpha_censoring_freq_forms(self):
        e = env(f"[p, ci] = wblfit({TLIT}, 0.01);")
        e05 = env(f"[p, ci] = wblfit({TLIT});")
        width = lambda c: np.log(c[1] / c[0])
        self.assertTrue(np.all(width(arr(e, "ci"))
                               > width(arr(e05, "ci"))))
        cens = "[0 0 0 0 0 0 0 0 0 0 0 1]"
        e = env(f"[p, ci] = wblfit({TLIT}, 0.05, {cens});")
        self.assertEqual(arr(e, "ci").shape, (2, 2))
        # legacy Taraz form wblfit(times, cens) still works
        e2 = env(f"[p, ci] = wblfit({TLIT}, {cens});")
        np.testing.assert_allclose(arr(e, "p"), arr(e2, "p"))
        # freq weights duplicate observations
        e = env("[p, ci] = wblfit([100 200 300], 0.05, [], [2 1 1]);")
        e2 = env("[p, ci] = wblfit([100 100 200 300]);")
        np.testing.assert_allclose(arr(e, "p"), arr(e2, "p"))


class TestGevGp(unittest.TestCase):
    X = [12, 15, 9, 20, 14, 11, 18, 13, 16, 10, 22, 17]
    XLIT = "[" + " ".join(str(v) for v in X) + "]"

    def test_gevfit_parmci(self):
        e = env(f"[p, ci, ll, st] = gevfit({self.XLIT});")
        p, ci = arr(e, "p"), arr(e, "ci")
        self.assertEqual(p.shape, (1, 3))
        self.assertEqual(ci.shape, (2, 3))
        x = np.array(self.X, float)
        # scipy genextreme shape c = -k in MATLAB's sign convention
        c, loc, scale = stats.genextreme.fit(x)
        np.testing.assert_allclose(
            p[0], [-c, scale, loc], rtol=1e-4, atol=1e-4)

        def nll(parm):
            k, sg, mu = parm
            z = (x - mu) / sg
            t = 1 + k * z
            if np.any(t <= 0):
                return 1e100
            return len(x) * math.log(sg) \
                + (1 + 1 / k) * np.sum(np.log(t)) \
                + np.sum(t ** (-1 / k))
        want = log_ci(p[0], nll, [False, True, False])
        np.testing.assert_allclose(ci, want, rtol=5e-3)
        self.assertTrue(ci[0, 1] > 0)
        self.assertLess(arr(e, "ll")[0, 0], 0)

    def test_gevfit_small_sample_and_alpha(self):
        e = env("[p, ci] = gevfit([3 5 4 8 6 7]);")
        self.assertEqual(arr(e, "ci").shape, (2, 3))
        e = env(f"[p, ci] = gevfit({self.XLIT}, 0.01);")
        e05 = env(f"[p, ci] = gevfit({self.XLIT});")
        self.assertGreater(arr(e, "ci")[1, 2] - arr(e, "ci")[0, 2],
                           arr(e05, "ci")[1, 2]
                           - arr(e05, "ci")[0, 2])

    def test_gpfit_theta_default_zero_and_ci(self):
        x = list(-2 * np.log(1 - (np.arange(1, 21) - 0.5) / 20))
        lit = "[" + " ".join(str(v) for v in x) + "]"
        e = env(f"[p, ci] = gpfit({lit});")
        p, ci = arr(e, "p"), arr(e, "ci")
        self.assertEqual(ci.shape, (2, 2))
        c, _, scale = stats.genpareto.fit(np.array(x), floc=0)
        np.testing.assert_allclose(p[0], [c, scale],
                                   rtol=1e-4, atol=1e-4)
        self.assertTrue(np.all(ci[0] < p[0]))
        self.assertTrue(np.all(p[0] < ci[1]))
        self.assertGreater(ci[0, 1], 0)


class TestPositiveCi(unittest.TestCase):
    def test_gamfit_betafit_evfit_bounds_positive(self):
        e = env("[p, ci] = gamfit([0.5 1.2 2 3.1 0.8]);")
        self.assertTrue(np.all(arr(e, "ci") > 0))
        e = env("[p, ci] = betafit([0.1 0.3 0.5 0.7]);")
        self.assertTrue(np.all(arr(e, "ci") > 0))
        x = np.array([0.5, 1.2, 2, 3.1, 0.8])

        def nll(parm):
            a, b = parm
            return -np.sum((a - 1) * np.log(x) - x / b
                           - special.gammaln(a)
                           - a * math.log(b))
        e = env("[p, ci] = gamfit([0.5 1.2 2 3.1 0.8]);")
        want = log_ci(arr(e, "p")[0], nll, [True, True])
        np.testing.assert_allclose(arr(e, "ci"), want, rtol=2e-3)
        e = env("[p, ci] = evfit([0.2 1.1 0.7 2.0 0.4 1.5]);")
        self.assertGreater(arr(e, "ci")[0, 1], 0)


class TestNormalityStats(unittest.TestCase):
    X = [0.1, -0.5, 1.2, 0.3, -1.1, 0.8, -0.2, 0.4, 1.5, -0.7]
    LIT = "[" + " ".join(str(v) for v in X) + "]"

    def test_jbtest_scalar_stat_positional_alpha(self):
        e = env(f"[h, p, jb, cv] = jbtest({self.LIT}, 0.01);")
        x = np.array(self.X)
        xc = x - x.mean()
        m2 = np.mean(xc ** 2)
        skew = np.mean(xc ** 3) / m2 ** 1.5
        kurt = np.mean(xc ** 4) / m2 ** 2
        want = len(x) / 6 * (skew ** 2 + (kurt - 3) ** 2 / 4)
        self.assertEqual(arr(e, "jb").shape, (1, 1))
        self.assertAlmostEqual(arr(e, "jb")[0, 0], want, places=10)
        self.assertAlmostEqual(arr(e, "cv")[0, 0],
                               stats.chi2.ppf(0.99, 2), places=10)
        self.assertAlmostEqual(arr(e, "p")[0, 0],
                               math.exp(-want / 2), places=10)

    def test_adtest_scalar_stat_positional_alpha(self):
        e = env(f"[h, p, ad, cv] = adtest({self.LIT}, 0.01);")
        self.assertEqual(arr(e, "ad").shape, (1, 1))
        # scipy's Anderson-Darling statistic, Stephens adjustment
        # A2* = A2*(1 + 0.75/n + 2.25/n^2) for estimated mu/sigma
        a2 = stats.anderson(np.array(self.X), "norm").statistic
        n = len(self.X)
        want = a2 * (1 + 0.75 / n + 2.25 / n ** 2)
        self.assertAlmostEqual(arr(e, "ad")[0, 0], want, places=6)
        e05 = env(f"[h, p, ad, cv] = adtest({self.LIT});")
        self.assertGreater(arr(e, "cv")[0, 0],
                           arr(e05, "cv")[0, 0])


if __name__ == "__main__":
    unittest.main()
