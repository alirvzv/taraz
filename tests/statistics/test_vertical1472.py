#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1472 guard: bare makedist list, makedist('-reset'),
and the ShiftedExponential/ShiftedGamma/ShiftedWeibull
distributions (aliases Exponential2/Gamma3/Weibull3).

Oracles independent of the implementation path: the documented
32-name makedist table written out here, with every listed name
actually created through mr; analytic shifted-exponential
formulas; scipy gamma/weibull_min constructions with loc=theta
written out here; exact exponential MLE arithmetic; synthetic
gamma/weibull samples whose fitted parameters must land near
the generating values and whose fitted nll must not exceed the
nll at the generating parameters by more than a tolerance.
"""
import math
import unittest

import numpy as np
from scipy import stats

import mr

DOCUMENTED = [
    "Beta", "Binomial", "BirnbaumSaunders", "Burr",
    "Exponential", "ExtremeValue", "Gamma",
    "GeneralizedExtremeValue", "GeneralizedPareto",
    "HalfNormal", "InverseGaussian", "Logistic",
    "Loglogistic", "Lognormal", "Loguniform", "Multinomial",
    "Nakagami", "NegativeBinomial", "Normal", "Pearson",
    "PiecewiseLinear", "Poisson", "Rayleigh", "Rician",
    "ShiftedExponential", "ShiftedGamma", "ShiftedWeibull",
    "Stable", "tLocationScale", "Triangular", "Uniform",
    "Weibull",
]


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def cell_names(src):
    v = mr.run_source(src).env["y"]
    return [c for row in v.data for c in row]


class Test1472(unittest.TestCase):
    def close(self, src, expected, atol=1e-9):
        got = run(src)
        exp = np.concatenate(
            [np.asarray(e, dtype=float).ravel()
             for e in expected]).reshape(got.shape)
        self.assertTrue(np.allclose(got, exp, atol=atol),
                        f"{src}: got {got.tolist()} want {exp.tolist()}")

    # ------------------------------------------------ bare list
    def test_bare_list_matches_documented_table(self):
        for src in ("y=makedist", "y=makedist()",
                    "y=makedist('-reset')"):
            self.assertEqual(cell_names(src), DOCUMENTED, src)

    def test_every_listed_name_creates(self):
        # Gholam: فهرست نباید نام نساختنی داشته باشد.
        for name in DOCUMENTED:
            mr.run_source(f"pd=makedist('{name}'); y=1")

    def test_user_variable_wins_over_bare(self):
        self.close("makedist=7; y=makedist", [7], atol=0)

    # ------------------------------------------------ ShiftedExponential
    def test_shifted_exponential_analytic(self):
        mu, theta = 2.0, 1.0
        xs = np.array([0.5, 1.0, 3.0])
        pdf = np.where(xs >= theta,
                       np.exp(-(xs - theta) / mu) / mu, 0.0)
        cdf = np.where(xs >= theta,
                       1 - np.exp(-(xs - theta) / mu), 0.0)
        self.close(
            "pd=makedist('ShiftedExponential','mu',2,'theta',1); "
            "y=[pdf(pd,[0.5 1 3]) cdf(pd,[0.5 1 3]) "
            "cdf(pd,3,'upper') icdf(pd,0.5) mean(pd) var(pd) "
            "std(pd) median(pd)]",
            [pdf, cdf, math.exp(-1.0), theta + mu * math.log(2),
             3.0, 4.0, 2.0, theta + mu * math.log(2)], atol=1e-12)
        self.close("pd=makedist('Exponential2'); "
                   "y=[pd.mu pd.theta mean(pd)]",
                   [[1, 0], 1], atol=1e-12)
        self.close("y=[pdf('Exponential2',3,2,1) "
                   "cdf('ShiftedExponential',3,2,1,'upper') "
                   "icdf('Exponential2',0.5,2,1)]",
                   [math.exp(-1) / 2, math.exp(-1),
                    1 + 2 * math.log(2)], atol=1e-12)

    def test_shifted_exponential_fit_exact(self):
        x = np.array([1.2, 2.3, 3.1, 4.5, 2.2, 5.0])
        theta = x.min()
        mu = float(np.mean(x - theta))
        lit = " ".join("%.12g" % v for v in x)
        self.close(
            f"pd=fitdist([{lit}]','ShiftedExponential'); "
            "y=[pd.mu pd.theta pd.NLogL]",
            [[mu, theta],
             -float(np.sum(stats.expon.logpdf(x - theta,
                                              scale=mu)))],
            atol=1e-10)
        # censored: theta = min uncensored, mu = excess/uncensored
        cens = np.array([0, 0, 1, 0, 0, 1], dtype=float)
        mu_c = float(np.sum(x - theta) / np.sum(cens == 0))
        self.close(
            f"pd=fitdist([{lit}]','Exponential2','Censoring',"
            "[0 0 1 0 0 1]'); y=[pd.mu pd.theta]",
            [[mu_c, theta]], atol=1e-10)

    # ------------------------------------------------ ShiftedGamma
    def test_shifted_gamma_scipy_oracle(self):
        a, b, theta = 2.5, 1.7, 0.4
        d = stats.gamma(a, scale=b, loc=theta)
        self.close(
            "pd=makedist('ShiftedGamma','a',2.5,'b',1.7,"
            "'theta',0.4); y=[pdf(pd,[0 0.4 3]) cdf(pd,3) "
            "icdf(pd,0.9) mean(pd) var(pd) median(pd) iqr(pd)]",
            [d.pdf([0, 0.4, 3]), d.cdf(3), d.ppf(0.9),
             d.mean(), d.var(), d.median(),
             d.ppf(0.75) - d.ppf(0.25)], atol=1e-10)
        self.close("pd=makedist('Gamma3'); y=[pd.a pd.b pd.theta]",
                   [[1, 1, 0]], atol=1e-12)
        self.close("y=pdf('Gamma3',3,2.5,1.7,0.4)",
                   [d.pdf(3)], atol=1e-12)
        got = run("y=pdf('ShiftedGamma',3,-1,1,0)").ravel()
        self.assertTrue(math.isnan(got[0]))

    def test_shifted_gamma_fit_recovers(self):
        rng = np.random.default_rng(7)
        x = 2.0 + stats.gamma.rvs(3.0, scale=2.0, size=600,
                                  random_state=rng)
        lit = " ".join("%.10g" % v for v in x)
        got = run(f"pd=fitdist([{lit}]','ShiftedGamma'); "
                  "y=[pd.a pd.b pd.theta pd.NLogL]").ravel()
        a, b, theta, nll = got
        self.assertAlmostEqual(a, 3.0, delta=0.9)
        self.assertAlmostEqual(b, 2.0, delta=0.7)
        self.assertAlmostEqual(theta, 2.0, delta=0.9)
        self.assertLess(theta, x.min())
        nll_true = -float(np.sum(
            stats.gamma.logpdf(x - 2.0, 3.0, scale=2.0)))
        self.assertLessEqual(nll, nll_true + 1.0)

    # ------------------------------------------------ ShiftedWeibull
    def test_shifted_weibull_scipy_oracle(self):
        A, B, theta = 3.0, 1.8, 0.5
        d = stats.weibull_min(B, scale=A, loc=theta)
        self.close(
            "pd=makedist('ShiftedWeibull','A',3,'B',1.8,"
            "'theta',0.5); y=[pdf(pd,[0 0.5 3]) cdf(pd,3) "
            "icdf(pd,0.9) mean(pd) var(pd) median(pd)]",
            [d.pdf([0, 0.5, 3]), d.cdf(3), d.ppf(0.9),
             d.mean(), d.var(), d.median()], atol=1e-10)
        self.close("pd=makedist('Weibull3'); y=[pd.A pd.B pd.theta]",
                   [[1, 1, 0]], atol=1e-12)

    def test_shifted_weibull_fit_recovers(self):
        rng = np.random.default_rng(11)
        x = 1.5 + stats.weibull_min.rvs(2.0, scale=3.0, size=600,
                                        random_state=rng)
        lit = " ".join("%.10g" % v for v in x)
        got = run(f"pd=fitdist([{lit}]','Weibull3'); "
                  "y=[pd.A pd.B pd.theta pd.NLogL]").ravel()
        A, B, theta, nll = got
        self.assertAlmostEqual(A, 3.0, delta=0.6)
        self.assertAlmostEqual(B, 2.0, delta=0.5)
        self.assertAlmostEqual(theta, 1.5, delta=0.6)
        self.assertLess(theta, x.min())
        nll_true = -float(np.sum(stats.weibull_min.logpdf(
            x - 1.5, 2.0, scale=3.0)))
        self.assertLessEqual(nll, nll_true + 1.0)

    # ------------------------------------------------ shared behaviour
    def test_random_truncate_negloglik(self):
        got = run("rng(4); pd=makedist('ShiftedGamma','a',3,"
                  "'b',2,'theta',2); x=random(pd,8000,1); "
                  "y=[mean(x) std(x) min(x)]").ravel()
        self.assertAlmostEqual(got[0], 8.0, delta=0.15)
        self.assertAlmostEqual(got[1], math.sqrt(12.0), delta=0.15)
        self.assertGreaterEqual(got[2], 2.0)
        d = stats.gamma(3, scale=2, loc=2)
        mass = d.cdf(10) - d.cdf(4)
        self.close(
            "pd=truncate(makedist('ShiftedGamma','a',3,'b',2,"
            "'theta',2),4,10); y=[cdf(pd,4) cdf(pd,7) cdf(pd,10) "
            "pdf(pd,3)]",
            [0, (d.cdf(7) - d.cdf(4)) / mass, 1, 0], atol=1e-10)
        self.close(
            "pd=makedist('ShiftedWeibull','A',3,'B',2,'theta',1); "
            "y=negloglik(pd,[2 4])",
            [-float(np.sum(stats.weibull_min.logpdf(
                [1.0, 3.0], 2.0, scale=3.0)))], atol=1e-10)
        got = run("rng(4); y=random('Gamma3',3,2,2,5,1); "
                  "y=[size(y) min(y)]").ravel()
        self.assertEqual(got[:2].tolist(), [5.0, 1.0])
        self.assertGreaterEqual(got[2], 2.0)

    def test_paramci_proflik_bracket(self):
        rng = np.random.default_rng(7)
        x = 2.0 + stats.gamma.rvs(3.0, scale=2.0, size=400,
                                  random_state=rng)
        lit = " ".join("%.10g" % v for v in x)
        ci = run(f"pd=fitdist([{lit}]','ShiftedGamma'); "
                 "y=paramci(pd)")
        est = run(f"pd=fitdist([{lit}]','ShiftedGamma'); "
                  "y=[pd.a pd.b pd.theta]").ravel()
        self.assertEqual(ci.shape, (2, 3))
        self.assertTrue(np.all(ci[0] < est), (ci, est))
        self.assertTrue(np.all(est < ci[1]), (ci, est))
        got = run(f"pd=fitdist([{lit}]','ShiftedGamma'); "
                  "[nll,vals,ci]=proflik(pd,3); "
                  "y=[numel(nll) ci(1) ci(2) pd.theta]").ravel()
        self.assertEqual(got[0], 41.0)
        self.assertLess(got[1], got[3])
        self.assertGreater(got[2], got[3])

    def test_fitdist_by_and_options(self):
        got = run("x=[1.2 2.3 3.1 5.2 6.3 7.1]'; "
                  "pd=fitdist(x,'ShiftedExponential','By',"
                  "[1 1 1 2 2 2]'); y=[numel(pd) pd(1).theta "
                  "pd(2).theta]").ravel()
        self.assertEqual(got.tolist(), [2.0, 1.2, 5.2])
        self.close(
            "pd=fitdist([1.2 2.3 3.1]','ShiftedExponential',"
            "'Options',statset('MaxIter',100)); y=pd.theta",
            [1.2], atol=1e-12)

    def test_errors(self):
        bad = [
            "pd=makedist('ShiftedGamma','a',0); y=1",
            "pd=makedist('ShiftedGamma','c',1); y=1",
            "pd=makedist('ShiftedWeibull','B',-2); y=1",
            "pd=makedist('ShiftedExponential','mu',0); y=1",
            "y=makedist('-reset','x')",
            "pd=makedist('ShiftedGamma'); y=paramci(pd)",
            "pd=makedist('ShiftedGamma'); y=icdf(pd,1.5)",
            "pd=truncate(makedist('ShiftedGamma','theta',5),"
            "0,4); y=1",
            "pd=fitdist([2 2 2]','ShiftedExponential'); y=1",
            "pd=fitdist([1 2 3]','ShiftedGamma','Bogus',1); y=1",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


if __name__ == "__main__":
    unittest.main()
