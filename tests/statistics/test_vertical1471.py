#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1471 guard: Multinomial + Pearson distributions.

Oracles independent of the implementation path: analytic label
pmf/cdf/moments for Multinomial; for Pearson, numerical
integration of the pdf returned by mr (mass/mean/var/skew/kurt
must reproduce mu/sigma/gamma/kurt for every type 0-7), scipy
norm/gamma/t/beta/invgamma constructions written out here for
the types with a named equivalent, the Pearson ODE checked
against a numerical log-density derivative and the returned
coefs, and Monte Carlo cdf agreement for random.
"""
import math
import unittest

import numpy as np
from scipy import stats
from scipy.integrate import quad

import mr


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def pearson_pdf_grid(mu, sigma, gamma, kurt, xs):
    lit = " ".join("%.12g" % v for v in xs)
    return run("pd=makedist('Pearson','mu',%.12g,'sigma',%.12g,"
               "'gamma',%.12g,'kurt',%.12g); y=pdf(pd,[%s])"
               % (mu, sigma, gamma, kurt, lit)).ravel()


class Test1471(unittest.TestCase):
    def close(self, src, expected, atol=1e-9):
        got = run(src)
        exp = np.concatenate(
            [np.asarray(e, dtype=float).ravel()
             for e in expected]).reshape(got.shape)
        self.assertTrue(np.allclose(got, exp, atol=atol),
                        f"{src}: got {got.tolist()} want {exp.tolist()}")

    # ------------------------------------------------ Multinomial
    def test_multinomial_analytic(self):
        p = np.array([0.2, 0.3, 0.5])
        labels = np.array([1.0, 2.0, 3.0])
        mean = float(labels @ p)
        var = float(labels ** 2 @ p - mean ** 2)
        self.close(
            "pd=makedist('Multinomial','Probabilities',"
            "[0.2 0.3 0.5]); y=[pdf(pd,[0 1 2 3 4 2.5]) "
            "cdf(pd,[0 1 2 3]) icdf(pd,[0 0.2 0.21 0.5 0.51 1]) "
            "mean(pd) var(pd) std(pd) median(pd) iqr(pd)]",
            [[0, 0.2, 0.3, 0.5, 0, 0], [0, 0.2, 0.5, 1.0],
             [1, 1, 2, 2, 3, 3],
             mean, var, math.sqrt(var), 2, 1], atol=1e-12)
        self.close("pd=makedist('Multinomial'); "
                   "y=[pd.Probabilities mean(pd) var(pd)]",
                   [[0.5, 0.5], 1.5, 0.25], atol=1e-12)
        self.close(
            "pd=makedist('Multinomial','Probabilities',"
            "[0.2 0.3 0.5]); y=negloglik(pd,[1 2 3 3])",
            [-math.log(0.2 * 0.3 * 0.5 * 0.5)], atol=1e-12)

    def test_multinomial_random_and_truncate(self):
        got = run("rng(3); pd=makedist('Multinomial',"
                  "'Probabilities',[0.2 0.3 0.5]); "
                  "x=random(pd,8000,1); y=[mean(x==1) mean(x==2) "
                  "mean(x==3) min(x) max(x)]").ravel()
        self.assertTrue(np.allclose(got[:3], [0.2, 0.3, 0.5],
                                    atol=0.02), got)
        self.assertEqual(got[3:].tolist(), [1.0, 3.0])
        # random(pd,10,5): every entry is one trial label
        got = run("rng(3); pd=makedist('Multinomial',"
                  "'Probabilities',[0.2 0.3 0.5]); "
                  "x=random(pd,10,5); y=[size(x) min(min(x)) "
                  "max(max(x))]").ravel()
        self.assertEqual(got[:2].tolist(), [10.0, 5.0])
        self.assertGreaterEqual(got[2], 1.0)
        self.assertLessEqual(got[3], 3.0)
        # truncate to labels 2..3 renormalises 0.3/0.5 over 0.8
        self.close(
            "pd=truncate(makedist('Multinomial',"
            "'Probabilities',[0.2 0.3 0.5]),2,3); "
            "y=[pdf(pd,1) pdf(pd,2) pdf(pd,3) cdf(pd,2) "
            "mean(pd)]",
            [0, 0.375, 0.625, 0.375, 2 * 0.375 + 3 * 0.625],
            atol=1e-12)

    # ------------------------------------------------ Pearson types
    def test_pearson_moments_by_integration_all_types(self):
        cases = [
            (0.0, 1.0, 0.0, 3.0),      # type 0
            (1.0, 2.0, 0.5, 2.5),      # type 1
            (0.0, 1.0, 0.0, 2.0),      # type 2
            (0.0, 1.0, 1.0, 4.5),      # type 3
            (0.0, 1.0, 1.0, 5.0),      # type 4
            (0.0, 1.0, -1.0, 5.0),     # type 4 reflected
            (0.0, 1.0, 8 / 3, 22.0),   # type 5
            (2.0, 1.0, 2.0, 10.0),     # type 6 (docs example)
            (0.0, 1.0, 0.0, 6.0),      # type 7
        ]
        for mu, sigma, gamma, kurt in cases:
            # sinh-spaced grid resolves centre and tails
            t = np.linspace(-9, 9, 6001)
            xs = mu + sigma * np.sinh(t) * 1.5
            dens = pearson_pdf_grid(mu, sigma, gamma, kurt, xs)
            w = np.gradient(xs)
            mass = float(np.sum(dens * w))
            m1 = float(np.sum(xs * dens * w)) / mass
            cen = xs - m1
            m2 = float(np.sum(cen ** 2 * dens * w)) / mass
            m3 = float(np.sum(cen ** 3 * dens * w)) / mass
            m4 = float(np.sum(cen ** 4 * dens * w)) / mass
            self.assertAlmostEqual(mass, 1.0, delta=2e-4,
                                   msg=(gamma, kurt))
            self.assertAlmostEqual(m1, mu, delta=2e-3,
                                   msg=(gamma, kurt))
            self.assertAlmostEqual(math.sqrt(m2), sigma,
                                   delta=2e-3, msg=(gamma, kurt))
            self.assertAlmostEqual(m3 / m2 ** 1.5, gamma,
                                   delta=5e-3, msg=(gamma, kurt))
            self.assertAlmostEqual(m4 / m2 ** 2, kurt,
                                   delta=2e-2, msg=(gamma, kurt))

    def test_pearson_named_equivalents(self):
        # type 0 = Normal, defaults
        self.close("pd=makedist('Pearson'); y=[pd.mu pd.sigma "
                   "pd.gamma pd.kurt pdf(pd,0) cdf(pd,1) "
                   "icdf(pd,0.975) mean(pd) var(pd) median(pd)]",
                   [[0, 1, 0, 3], stats.norm.pdf(0),
                    stats.norm.cdf(1), stats.norm.ppf(0.975),
                    0, 1, 0], atol=1e-10)
        # type 3, gamma=1: alpha=4, shifted gamma
        d = stats.gamma(4, scale=0.5)
        self.close("pd=makedist('Pearson','gamma',1,'kurt',4.5); "
                   "y=[pdf(pd,0) cdf(pd,0) icdf(pd,0.9)]",
                   [d.pdf(2), d.cdf(2), d.ppf(0.9) - 2], atol=1e-10)
        # type 7, kurt=6: nu=6 scaled t
        sc = math.sqrt(4 / 6)
        self.close("pd=makedist('Pearson','gamma',0,'kurt',6); "
                   "y=[pdf(pd,0) cdf(pd,1) icdf(pd,0.975)]",
                   [stats.t.pdf(0, 6) / sc, stats.t.cdf(1 / sc, 6),
                    sc * stats.t.ppf(0.975, 6)], atol=1e-10)
        # type 2, kurt=2: alpha=1.5 symmetric beta, half=2
        d = stats.beta(1.5, 1.5)
        self.close("pd=makedist('Pearson','gamma',0,'kurt',2); "
                   "y=[pdf(pd,0) cdf(pd,1) icdf(pd,0.75) "
                   "pdf(pd,3)]",
                   [d.pdf(0.5) / 4, d.cdf(0.75),
                    2 * (2 * d.ppf(0.75) - 1), 0], atol=1e-10)
        # type 5, gamma=8/3 kurt=22: invgamma alpha=6 standardised
        d = stats.invgamma(6)
        m, v = d.stats(moments="mv")
        sd = math.sqrt(float(v))
        self.close("pd=makedist('Pearson','gamma',8/3,'kurt',22); "
                   "y=[pdf(pd,0) cdf(pd,0) icdf(pd,0.9)]",
                   [d.pdf(float(m)) * sd, d.cdf(float(m)),
                    (d.ppf(0.9) - float(m)) / sd], atol=1e-9)

    def test_pearson_icdf_cdf_roundtrip_and_ode(self):
        for gamma, kurt in [(0.5, 2.5), (1.0, 5.0), (2.0, 10.0)]:
            got = run("pd=makedist('Pearson','mu',1,'sigma',2,"
                      "'gamma',%g,'kurt',%g); "
                      "y=icdf(pd,cdf(pd,[-1 0.5 3]))"
                      % (gamma, kurt)).ravel()
            self.assertTrue(np.allclose(got, [-1, 0.5, 3],
                                        atol=1e-6), (gamma, kurt, got))
        # ODE: d(log p)/dx = -(a+x)/(c1+c2 x+c3 x^2), with
        # a = b1*sigma-mu from the standardised coefficients
        # recomputed here from (gamma,kurt).
        mu, sigma, gamma, kurt = 1.0, 2.0, 1.0, 5.0
        b1_, b2_ = gamma ** 2, kurt
        a_den = 10 * b2_ - 12 * b1_ - 18
        b1 = gamma * (b2_ + 3) / a_den
        a_num = b1 * sigma - mu
        coefs = run("[f,t,c]=pearspdf(0.5,1,2,1,5); y=c").ravel()
        h = 1e-6
        for x in (-1.0, 0.5, 3.0):
            lp = math.log(pearson_pdf_grid(
                mu, sigma, gamma, kurt, [x + h])[0])
            lm = math.log(pearson_pdf_grid(
                mu, sigma, gamma, kurt, [x - h])[0])
            deriv = (lp - lm) / (2 * h)
            ode = -(a_num + x) / (coefs[0] + coefs[1] * x
                                  + coefs[2] * x * x)
            self.assertAlmostEqual(deriv, ode, delta=1e-5)

    def test_pearson_specific_functions_and_types(self):
        cases = [(0, 3, 0), (0.5, 2.5, 1), (0, 2, 2), (1, 4.5, 3),
                 (1, 5, 4), (8 / 3, 22, 5), (2, 10, 6), (0, 6, 7)]
        for gamma, kurt, typ in cases:
            got = run("[f,t,c]=pearspdf([],0,1,%.12g,%.12g); y=t"
                      % (gamma, kurt)).ravel()
            self.assertEqual(got[0], typ, (gamma, kurt))
        self.close("y=[pearspdf(0,0,1,0,3) pearscdf(0,0,1,0,3) "
                   "pearscdf(0,0,1,0,3,'upper') "
                   "pearsinv(0.975,0,1,0,3)]",
                   [stats.norm.pdf(0), 0.5, 0.5,
                    stats.norm.ppf(0.975)], atol=1e-10)
        # mu/sigma arrays broadcast against x (documented)
        self.close("y=pearscdf([0 1],[-1 1],2,0,3)",
                   [stats.norm.cdf(0.5), stats.norm.cdf(0)],
                   atol=1e-10)
        # invalid parameters: NaN value and NaN type (documented)
        got = run("[f,t]=pearspdf(0,0,1,2,3); y=[f t]").ravel()
        self.assertTrue(np.all(np.isnan(got)))
        # generic form + invalid generic gives NaN (tree rule)
        self.close("y=[pdf('Pearson',0,0,1,1,5) "
                   "cdf('Pearson',0,0,1,1,5,'upper')]",
                   [pearson_pdf_grid(0, 1, 1, 5, [0.0])[0],
                    1 - run("pd=makedist('Pearson','gamma',1,"
                            "'kurt',5); y=cdf(pd,0)").ravel()[0]],
                   atol=1e-10)
        got = run("y=pdf('Pearson',0,0,-1,0,3)").ravel()
        self.assertTrue(math.isnan(got[0]))

    def test_pearson_random_truncate_negloglik(self):
        got = run("rng(5); pd=makedist('Pearson','gamma',1,"
                  "'kurt',5); x=random(pd,8000,1); "
                  "y=[mean(x) std(x) mean(x<icdf(pd,0.9))]").ravel()
        self.assertAlmostEqual(got[0], 0.0, delta=0.05)
        self.assertAlmostEqual(got[1], 1.0, delta=0.05)
        self.assertAlmostEqual(got[2], 0.9, delta=0.02)
        got = run("rng(5); [r,t]=pearsrnd(2,1,2,10,4000,1); "
                  "y=[t mean(r)]").ravel()
        self.assertEqual(got[0], 6.0)
        self.assertAlmostEqual(got[1], 2.0, delta=0.08)
        # truncate type 4 to [-1,2]: cdf endpoints and mass ratio
        base = run("pd=makedist('Pearson','gamma',1,'kurt',5); "
                   "y=[cdf(pd,-1) cdf(pd,0) cdf(pd,2)]").ravel()
        self.close(
            "pd=truncate(makedist('Pearson','gamma',1,"
            "'kurt',5),-1,2); y=[cdf(pd,-1) cdf(pd,0) cdf(pd,2)]",
            [0, (base[1] - base[0]) / (base[2] - base[0]), 1],
            atol=1e-9)
        dens = pearson_pdf_grid(0, 1, 1, 5, [0.0, 1.0])
        self.close("pd=makedist('Pearson','gamma',1,'kurt',5); "
                   "y=negloglik(pd,[0 1])",
                   [-float(np.sum(np.log(dens)))], atol=1e-10)

    def test_errors(self):
        bad = [
            "pd=makedist('Multinomial','Probabilities',"
            "[0.2 0.3]); y=1",
            "pd=makedist('Multinomial','Probabilities',"
            "[-0.5 1.5]); y=1",
            "pd=makedist('Multinomial','p',[0.5 0.5]); y=1",
            "pd=makedist('Pearson','sigma',0); y=1",
            "pd=makedist('Pearson','gamma',2,'kurt',5); y=1",
            "pd=makedist('Pearson','kurt',1); y=1",
            "pd=makedist('Pearson','type',1); y=1",
            "pd=fitdist([1 2 3]','Multinomial'); y=1",
            "pd=fitdist([1 2 3]','Pearson'); y=1",
            "pd=makedist('Multinomial'); y=paramci(pd)",
            "pd=makedist('Pearson'); y=proflik(pd,1)",
            "pd=makedist('Pearson'); y=icdf(pd,1.5)",
            "pd=truncate(makedist('Multinomial',"
            "'Probabilities',[0.2 0.3 0.5]),5,6); y=1",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


if __name__ == "__main__":
    unittest.main()
