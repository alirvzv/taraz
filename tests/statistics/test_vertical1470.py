#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1470 guard: Loglogistic + Loguniform + PiecewiseLinear.

Oracles independent of the implementation path: scipy fisk
(Loglogistic with c=1/sigma, scale=exp(mu)) and reciprocal
(Loguniform), analytic piecewise-linear segment masses written
out here, seeded parameter recovery for the Loglogistic MLE,
and Monte Carlo cdf agreement for random.
"""
import math
import unittest

import numpy as np
from scipy import stats

import mr


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


class Test1470(unittest.TestCase):
    def close(self, src, expected, atol=1e-9):
        got = run(src)
        exp = np.concatenate(
            [np.asarray(e, dtype=float).ravel()
             for e in expected]).reshape(got.shape)
        self.assertTrue(np.allclose(got, exp, atol=atol),
                        f"{src}: got {got.tolist()} want {exp.tolist()}")

    def test_loglogistic_vs_scipy_fisk(self):
        mu, sigma = 0.7, 0.4
        fr = stats.fisk(c=1 / sigma, scale=math.exp(mu))
        xs = [0.2, 1.0, 2.5, 8.0]
        self.close(
            "pd=makedist('Loglogistic','mu',0.7,'sigma',0.4); "
            "y=[pdf(pd,[0.2 1 2.5 8]) cdf(pd,[0.2 1 2.5 8]) "
            "icdf(pd,[0.1 0.5 0.9]) median(pd) iqr(pd)]",
            [fr.pdf(xs), fr.cdf(xs), fr.ppf([0.1, 0.5, 0.9]),
             fr.median(), fr.ppf(0.75) - fr.ppf(0.25)], atol=1e-10)
        self.close(
            "pd=makedist('Loglogistic','mu',0.7,'sigma',0.4); "
            "y=[mean(pd) var(pd) std(pd)]",
            [fr.mean(), fr.var(), fr.std()], atol=1e-9)

    def test_loglogistic_defaults_and_moments_edge(self):
        # sigma=1: mean infinite; sigma=0.75: mean finite, var Inf
        got = run("pd=makedist('Loglogistic'); "
                  "y=[pd.mu pd.sigma pdf(pd,1) cdf(pd,1) "
                  "mean(pd) median(pd)]")
        self.assertEqual(got.ravel()[:4].tolist(),
                         [0.0, 1.0, 0.25, 0.5])
        self.assertTrue(math.isinf(got.ravel()[4]))
        self.assertEqual(got.ravel()[5], 1.0)
        got = run("pd=makedist('Loglogistic','mu',0,'sigma',"
                  "0.75); y=[mean(pd) var(pd)]")
        b = math.pi * 0.75
        self.assertAlmostEqual(got.ravel()[0], b / math.sin(b),
                               places=10)
        self.assertTrue(math.isinf(got.ravel()[1]))

    def test_loglogistic_generic_and_upper(self):
        fr = stats.fisk(c=2.0, scale=math.exp(0.3))
        self.close("y=[pdf('Loglogistic',2,0.3,0.5) "
                   "cdf('Loglogistic',2,0.3,0.5) "
                   "cdf('Loglogistic',2,0.3,0.5,'upper') "
                   "icdf('Loglogistic',0.9,0.3,0.5)]",
                   [fr.pdf(2), fr.cdf(2), fr.sf(2), fr.ppf(0.9)],
                   atol=1e-10)
        # invalid generic parameters give NaN, tree convention
        got = run("y=pdf('Loglogistic',1,0,-1)")
        self.assertTrue(math.isnan(got.ravel()[0]))

    def test_loglogistic_fit_recovery(self):
        rng = np.random.default_rng(1470)
        u = rng.random(4000)
        x = np.exp(0.8 + 0.35 * np.log(u / (1 - u)))
        src = ("pd=fitdist([%s]','Loglogistic'); "
               "y=[pd.mu pd.sigma pd.NumObservations]"
               % " ".join("%.10g" % v for v in x))
        got = run(src).ravel()
        self.assertAlmostEqual(got[0], 0.8, delta=0.05)
        self.assertAlmostEqual(got[1], 0.35, delta=0.03)
        self.assertEqual(got[2], 4000)

    def test_loglogistic_fit_options_by_censoring(self):
        self.close(
            "pd=fitdist([0.5 1 2 4 8]','Loglogistic','Options',"
            "statset('MaxIter',500)); y=[pd.mu>0 pd.sigma>0]",
            [1, 1])
        got = run("pd=fitdist([0.5 1 2 4 0.25 0.5 1 2]',"
                  "'Loglogistic','By',[1 1 1 1 2 2 2 2]'); "
                  "y=[pd(1).mu pd(2).mu]")
        self.assertGreater(got.ravel()[0], got.ravel()[1])
        # frequency 2 on a point equals repeating it
        a = run("pd=fitdist([0.5 1 2]','Loglogistic',"
                "'Frequency',[2 1 1]'); y=[pd.mu pd.sigma]")
        b = run("pd=fitdist([0.5 0.5 1 2]','Loglogistic'); "
                "y=[pd.mu pd.sigma]")
        self.assertTrue(np.allclose(a, b, atol=1e-8))
        # censored fit runs and stays finite
        got = run("pd=fitdist([0.5 1 2 4 8 16]','Loglogistic',"
                  "'Censoring',[0 0 0 0 1 1]'); "
                  "y=[pd.mu pd.sigma]")
        self.assertTrue(np.all(np.isfinite(got)))

    def test_loglogistic_mle_paramci_proflik(self):
        rng = np.random.default_rng(7)
        u = rng.random(1500)
        x = np.exp(0.5 + 0.3 * np.log(u / (1 - u)))
        lit = " ".join("%.10g" % v for v in x)
        got = run("y=mle([%s]','distribution','loglogistic')"
                  % lit).ravel()
        self.assertAlmostEqual(got[0], 0.5, delta=0.06)
        self.assertAlmostEqual(got[1], 0.3, delta=0.04)
        ci = run("pd=fitdist([%s]','Loglogistic'); y=paramci(pd)"
                 % lit)
        self.assertEqual(ci.shape, (2, 2))
        self.assertTrue(ci[0, 0] < 0.5 < ci[1, 0])
        self.assertTrue(ci[0, 1] < 0.3 < ci[1, 1])
        ci_lr = run("pd=fitdist([%s]','Loglogistic'); "
                    "y=paramci(pd,'Type','lr')" % lit)
        self.assertTrue(np.allclose(ci, ci_lr, atol=0.05))
        prof = run("pd=fitdist([%s]','Loglogistic'); "
                   "[nll,vals,ci]=proflik(pd,1); y=[numel(nll) "
                   "min(nll)-pd.NLogL ci(1)<pd.mu ci(2)>pd.mu]"
                   % lit).ravel()
        self.assertEqual(prof[0], 41)
        self.assertAlmostEqual(prof[1], 0.0, delta=1e-6)
        self.assertEqual(prof[2:].tolist(), [1.0, 1.0])

    def test_loguniform_vs_scipy_reciprocal(self):
        fr = stats.reciprocal(2.0, 9.0)
        xs = [1.0, 2.0, 3.0, 9.0, 10.0]
        self.close(
            "pd=makedist('Loguniform','Lower',2,'Upper',9); "
            "y=[pdf(pd,[1 2 3 9 10]) cdf(pd,[1 2 3 9 10]) "
            "icdf(pd,[0 0.5 1]) mean(pd) var(pd) median(pd)]",
            [fr.pdf(xs), fr.cdf(xs), fr.ppf([0, 0.5, 1]),
             fr.mean(), fr.var(), fr.median()], atol=1e-10)
        self.close("pd=makedist('Loguniform'); "
                   "y=[pd.Lower pd.Upper]", [1, 4])
        self.close("y=[pdf('Loguniform',2,1,4) "
                   "cdf('Loguniform',2,1,4) "
                   "icdf('Loguniform',0.5,1,4)]",
                   [1 / (2 * math.log(4)), 0.5, 2.0], atol=1e-12)

    def test_piecewiselinear_analytic(self):
        # docs example: 6..8 four times as likely as 8..10
        self.close(
            "pd=makedist('PiecewiseLinear','x',[6 8 10],'Fx',"
            "[0 0.8 1]); y=[pdf(pd,7) pdf(pd,9) pdf(pd,5) "
            "cdf(pd,6) cdf(pd,7) cdf(pd,10) icdf(pd,0.4) "
            "icdf(pd,0.9) mean(pd) median(pd)]",
            [0.4, 0.1, 0, 0, 0.4, 1, 7, 9, 7.4, 7.25],
            atol=1e-12)
        # var: segment masses 0.8 uniform[6,8], 0.2 uniform[8,10]
        m2 = 0.8 * (36 + 48 + 64) / 3 + 0.2 * (64 + 80 + 100) / 3
        self.close("pd=makedist('PiecewiseLinear','x',[6 8 10],"
                   "'Fx',[0 0.8 1]); y=var(pd)",
                   [m2 - 7.4 ** 2], atol=1e-12)
        self.close("pd=makedist('PiecewiseLinear'); "
                   "y=[pdf(pd,0.5) cdf(pd,0.5) mean(pd)]",
                   [1, 0.5, 0.5])

    def test_piecewiselinear_atom_at_first_knot(self):
        # ecdf-shaped: Fx(1)=0.25 is an atom at x=0
        self.close(
            "pd=makedist('PiecewiseLinear','x',[0 2],'Fx',"
            "[0.25 1]); y=[cdf(pd,-1) cdf(pd,0) cdf(pd,1) "
            "icdf(pd,0.1) icdf(pd,0.625) mean(pd)]",
            [0, 0.25, 0.625, 0, 1, 0.75 * 1.0], atol=1e-12)

    def test_random_and_truncate(self):
        got = run("rng(11); pd=makedist('Loglogistic','mu',0,"
                  "'sigma',0.4); x=random(pd,6000,1); "
                  "y=[median(x) mean(x<1)]")
        self.assertAlmostEqual(got.ravel()[0], 1.0, delta=0.05)
        self.assertAlmostEqual(got.ravel()[1], 0.5, delta=0.03)
        got = run("rng(11); x=random('Loguniform',1,4,6000,1); "
                  "y=[min(x)>=1 max(x)<=4 median(x)]")
        self.assertEqual(got.ravel()[:2].tolist(), [1.0, 1.0])
        self.assertAlmostEqual(got.ravel()[2], 2.0, delta=0.08)
        self.close(
            "pd=truncate(makedist('Loguniform','Lower',1,"
            "'Upper',16),2,8); y=[cdf(pd,2) cdf(pd,4) cdf(pd,8) "
            "pdf(pd,4)]",
            [0, 0.5, 1, 1 / (4 * math.log(4))], atol=1e-12)
        self.close(
            "pd=truncate(makedist('PiecewiseLinear','x',[0 1 2],"
            "'Fx',[0 0.5 1]),0.5,1.5); y=[cdf(pd,1) mean(pd) "
            "pdf(pd,0.75)]",
            [0.5, 1.0, 1.0], atol=1e-12)

    def test_negloglik(self):
        fr = stats.fisk(c=2.0, scale=1.0)
        self.close("pd=makedist('Loglogistic','mu',0,'sigma',"
                   "0.5); y=negloglik(pd,[0.5 1 2])",
                   [-np.sum(fr.logpdf([0.5, 1, 2]))], atol=1e-10)

    def test_errors(self):
        bad = [
            "pd=makedist('Loglogistic','sigma',0); y=1",
            "pd=makedist('Loglogistic','alpha',1); y=1",
            "pd=makedist('Loguniform','Lower',4,'Upper',2); y=1",
            "pd=makedist('Loguniform','Lower',0); y=1",
            "pd=makedist('PiecewiseLinear','x',[0 0 1],'Fx',"
            "[0 0.5 1]); y=1",
            "pd=makedist('PiecewiseLinear','x',[0 1],'Fx',"
            "[0.5 0.4]); y=1",
            "pd=makedist('PiecewiseLinear','x',[0 1 2],'Fx',"
            "[0 1]); y=1",
            "pd=fitdist([1 2 3]','Loguniform'); y=1",
            "pd=fitdist([1 2 3]','PiecewiseLinear'); y=1",
            "pd=fitdist([-1 2 3]','Loglogistic'); y=1",
            "pd=makedist('Loguniform'); y=paramci(pd)",
            "pd=makedist('PiecewiseLinear'); y=proflik(pd,1)",
            "pd=makedist('Loglogistic'); y=icdf(pd,1.5)",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


if __name__ == "__main__":
    unittest.main()
