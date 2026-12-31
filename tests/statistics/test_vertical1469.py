#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1469 guard: fitdist 'Options' + Kernel + Stable.

Oracles independent of the implementation path: analytic scaled
kernels (unit-variance scaling), the log/logit support transforms
written out here, characteristic-function inversion of the Nolan
0-parameterisation for Stable pdf, closed-form special cases
(alpha=2 Normal, alpha=1 beta=0 Cauchy, alpha=1/2 beta=1 Levy),
seeded parameter recovery for the Stable MLE, and Monte Carlo
cdf agreement for random.
"""
import math
import unittest

import numpy as np
from scipy import integrate, stats

import mr


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def cf_pdf(x, alpha, beta, gam, delta):
    """Nolan S(alpha,beta,gam,delta;0) density by CF inversion."""
    def phi(t):
        if t == 0:
            return 1.0 + 0j
        if alpha == 1:
            big_phi = -2.0 / math.pi * math.log(abs(gam * t))
        else:
            big_phi = (1 - abs(gam * t) ** (1 - alpha)) \
                * math.tan(math.pi * alpha / 2)
        return np.exp(1j * t * delta - abs(gam * t) ** alpha
                      * (1 - 1j * beta * np.sign(t) * big_phi))
    return integrate.quad(
        lambda t: np.real(np.exp(-1j * t * x) * phi(t)) / math.pi,
        0, np.inf, limit=200)[0]


class TestKernel1469(unittest.TestCase):
    def close(self, src, expected, atol=1e-9):
        got = run(src)
        exp = np.asarray(expected, dtype=float).reshape(got.shape)
        self.assertTrue(np.allclose(got, exp, atol=atol),
                        f"{src}: got {got.tolist()} want {exp.tolist()}")

    def test_box_analytic(self):
        # one point at 0, Width 1: box density 1/(2 sqrt3) on
        # [-sqrt3, sqrt3], cdf linear there
        r = math.sqrt(3)
        self.close("pd=fitdist(0,'Kernel','Kernel','box',"
                   "'Width',1); y=[pdf(pd,0) pdf(pd,2) cdf(pd,0) "
                   "cdf(pd,1) mean(pd) var(pd)]",
                   [1 / (2 * r), 0, 0.5, (1 + r) / (2 * r), 0, 1])

    def test_triangle_epanechnikov_analytic(self):
        r6, r5 = math.sqrt(6), math.sqrt(5)
        self.close("pd=fitdist(0,'Kernel','Kernel','triangle',"
                   "'Width',2); y=[pdf(pd,0) cdf(pd,0)]",
                   [1 / (2 * r6), 0.5])
        self.close("pd=fitdist(0,'Kernel','Kernel',"
                   "'epanechnikov','Width',1); "
                   "y=[pdf(pd,0) pdf(pd,1) cdf(pd,0)]",
                   [3 / (4 * r5), 3 / (4 * r5) * (1 - 1 / 5), 0.5])

    def test_normal_mixture_and_default_width(self):
        x = np.array([1., 2, 3, 4, 5])
        mad = np.median(np.abs(x - np.median(x)))
        bw = mad / 0.6744897501960817 * (4 / (3 * 5)) ** 0.2
        dens = np.mean(stats.norm.pdf((3 - x) / bw)) / bw
        self.close("pd=fitdist([1 2 3 4 5]','Kernel'); "
                   "y=[pd.Bandwidth pdf(pd,3) cdf(pd,3) mean(pd) "
                   "var(pd)]",
                   [bw, dens, 0.5, 3, np.var(x) + bw ** 2], atol=1e-10)

    def test_frequency_and_censoring(self):
        # Frequency 2 on first point = repeated observation
        self.close("pd=fitdist([0;2],'Kernel','Width',1,"
                   "'Frequency',[3;1]); y=mean(pd)", [0.5])
        # KM jumps 1/3 and 1/3, normalised to 1/2 and 1/2 so
        # the density integrates to one
        self.close("pd=fitdist([1;2;3],'Kernel','Width',0.5,"
                   "'Censoring',[0;0;1]); y=mean(pd)", [1.5])

    def test_support_positive_and_bounded(self):
        # log transform: f_X(x) = f_Y(log x)/x
        x = np.array([1., 2, 3, 4])
        y = np.log(x)
        bw = 0.4
        dens = np.mean(stats.norm.pdf((math.log(2) - y) / bw)) \
            / bw / 2
        cdf = np.mean(stats.norm.cdf((math.log(2) - y) / bw))
        self.close("pd=fitdist([1;2;3;4],'Kernel','Width',0.4,"
                   "'Support','positive'); "
                   "y=[pdf(pd,2) cdf(pd,2) pdf(pd,-1) cdf(pd,0)]",
                   [dens, cdf, 0, 0], atol=1e-10)
        self.close("pd=fitdist([0.2;0.5;0.8],'Kernel','Width',0.5,"
                   "'Support',[0 1]); "
                   "y=[cdf(pd,0) cdf(pd,1) pdf(pd,2) median(pd)]",
                   [0, 1, 0, 0.5], atol=1e-9)

    def test_icdf_random_truncate_negloglik(self):
        self.close("pd=fitdist([1 2 3 4 5]','Kernel','Width',1);"
                   " y=[icdf(pd,0.5) iqr(pd)>0]",
                   [3, 1], atol=1e-8)
        got = run("rng(7); pd=fitdist([1 2 3 4 5]','Kernel',"
                  "'Width',1); x=random(pd,4000,1); "
                  "y=[mean(x) std(x)]")
        self.assertAlmostEqual(got.ravel()[0], 3, delta=0.15)
        self.assertAlmostEqual(got.ravel()[1], math.sqrt(3),
                               delta=0.15)
        self.close("pd=truncate(fitdist([1 2 3 4 5]','Kernel',"
                   "'Width',1),2,4); y=[cdf(pd,2) cdf(pd,4) "
                   "mean(pd)]", [0, 1, 3], atol=1e-8)
        x = np.array([1., 2, 3, 4, 5])
        dens = np.array([np.mean(stats.norm.pdf((v - x)))
                         for v in x])
        self.close("pd=fitdist([1 2 3 4 5]','Kernel','Width',1);"
                   " y=negloglik(pd,[1 2 3 4 5]')",
                   [-np.sum(np.log(dens))], atol=1e-9)

    def test_by_and_errors(self):
        self.close("pd=fitdist([1 2 3 4 5]','Kernel','By',"
                   "[1 1 2 2 2]'); y=numel(pd)", [2])
        for src in ["pd=fitdist([1;2],'Kernel','Kernel','cosine')",
                    "pd=fitdist([1;2],'Kernel','Width',-1)",
                    "pd=fitdist([-1;2],'Kernel','Support',"
                    "'positive')",
                    "pd=fitdist([1;1;1],'Kernel')",
                    "pd=makedist('Kernel')",
                    "ci=paramci(fitdist([1;2;3],'Kernel'))"]:
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


class TestStable1469(unittest.TestCase):
    def close(self, src, expected, atol=1e-7):
        got = run(src)
        exp = np.asarray(expected, dtype=float).reshape(got.shape)
        self.assertTrue(np.allclose(got, exp, atol=atol),
                        f"{src}: got {got.tolist()} want {exp.tolist()}")

    def test_defaults_and_special_cases(self):
        self.close("pd=makedist('Stable'); y=[pd.alpha pd.beta "
                   "pd.gam pd.delta mean(pd) var(pd)]",
                   [2, 0, 1, 0, 0, 2])
        # alpha=2: Normal(mu=delta, sigma=sqrt2 gam)
        self.close("pd=makedist('Stable','alpha',2,'gam',0.5,"
                   "'delta',1); y=[pdf(pd,1) cdf(pd,1)]",
                   [stats.norm.pdf(1, 1, math.sqrt(2) * 0.5), 0.5],
                   atol=1e-9)
        # alpha=1,beta=0: Cauchy(delta,gam)
        self.close("pd=makedist('Stable','alpha',1,'gam',2,"
                   "'delta',1); y=[pdf(pd,1) cdf(pd,3)]",
                   [1 / (2 * math.pi), 0.75], atol=1e-9)
        # alpha=1/2,beta=1: Levy shifted, y=x-delta+gam>0
        gam, delta, x = 1.3, 0.2, 2.0
        yv = x - delta + gam
        dens = math.sqrt(gam / (2 * math.pi)) \
            * math.exp(-gam / (2 * yv)) * yv ** -1.5
        self.close("pd=makedist('Stable','alpha',0.5,'beta',1,"
                   "'gam',1.3,'delta',0.2); y=pdf(pd,2)",
                   [dens], atol=5e-5)  # FFT grid density

    def test_pdf_against_cf_inversion(self):
        for alpha, beta, gam, delta in [(1.5, 0.5, 1.0, 0.3),
                                        (1.0, 0.5, 2.0, 0.3),
                                        (0.8, -0.4, 1.3, -0.2)]:
            for x in (-1.0, 0.0, 1.0):
                got = run(
                    f"pd=makedist('Stable','alpha',{alpha},"
                    f"'beta',{beta},'gam',{gam},'delta',{delta});"
                    f" y=pdf(pd,{x})").ravel()[0]
                self.assertAlmostEqual(
                    got, cf_pdf(x, alpha, beta, gam, delta),
                    delta=2e-6, msg=f"{alpha} {beta} {x}")

    def test_mean_var_generic_and_icdf(self):
        self.close("pd=makedist('Stable','alpha',1.5,'beta',0.5,"
                   "'gam',1,'delta',0.3); y=mean(pd)",
                   [0.3 - 0.5 * math.tan(3 * math.pi / 4)])
        got = run("pd=makedist('Stable','alpha',0.9); "
                  "y=[mean(pd) var(pd)]")
        self.assertTrue(np.isnan(got).all())
        self.close("y=pdf('Stable',0,1.5,0.5,1,0.3)",
                   [cf_pdf(0, 1.5, 0.5, 1.0, 0.3)], atol=2e-6)
        self.close("pd=makedist('Stable','alpha',1.5,'beta',0.3,"
                   "'gam',2,'delta',1); y=cdf(pd,icdf(pd,0.7))",
                   [0.7], atol=1e-8)
        got = run("y=pdf('Stable',0,3,0,1,0)")
        self.assertTrue(np.isnan(got).all())

    def test_random_matches_cdf(self):
        for alpha, beta, gam, delta in [(1.5, 0.3, 2, 1),
                                        (1.0, 0.5, 2, 0),
                                        (0.8, -0.4, 1, 0)]:
            got = run(
                f"rng(11); pd=makedist('Stable','alpha',{alpha},"
                f"'beta',{beta},'gam',{gam},'delta',{delta});"
                f" x=random(pd,20000,1); y=mean(x<{delta})"
            ).ravel()[0]
            want = run(
                f"pd=makedist('Stable','alpha',{alpha},"
                f"'beta',{beta},'gam',{gam},'delta',{delta});"
                f" y=cdf(pd,{delta})").ravel()[0]
            self.assertAlmostEqual(got, want, delta=0.02,
                                   msg=f"{alpha} {beta}")

    def test_fitdist_recovers_and_paramci(self):
        got = run("rng(1); x=random(makedist('Stable',"
                  "'alpha',1.5,'beta',0.3,'gam',2,'delta',1),"
                  "2000,1); pd=fitdist(x,'Stable'); "
                  "y=[pd.alpha pd.beta pd.gam pd.delta "
                  "pd.NumObservations]")
        alpha, beta, gam, delta, n = got.ravel()
        self.assertAlmostEqual(alpha, 1.5, delta=0.08)
        self.assertAlmostEqual(beta, 0.3, delta=0.15)
        self.assertAlmostEqual(gam, 2.0, delta=0.15)
        self.assertAlmostEqual(delta, 1.0, delta=0.15)
        self.assertEqual(n, 2000)
        ci = run("rng(1); x=random(makedist('Stable',"
                 "'alpha',1.5,'beta',0.3,'gam',2,'delta',1),"
                 "500,1); pd=fitdist(x,'Stable'); ci=paramci(pd);"
                 " est=[pd.alpha pd.beta pd.gam pd.delta];"
                 " y=[(ci(1,:)<=est) (ci(2,:)>=est)]")
        self.assertTrue(np.all(ci == 1))
        out = mr.run_source(
            "rng(1); x=random(makedist('Stable','alpha',1.5),"
            "300,1); pd=fitdist(x,'Stable'); "
            "[nll,param,ci]=proflik(pd,1,pd.alpha); y=nll")
        nll = float(np.asarray(out.env["y"]).ravel()[0])
        pd_nll = float(np.asarray(
            mr.run_source(
                "rng(1); x=random(makedist('Stable','alpha',1.5),"
                "300,1); pd=fitdist(x,'Stable'); y=pd.NLogL"
            ).env["y"]).ravel()[0])
        self.assertAlmostEqual(nll, pd_nll, delta=1.0)

    def test_errors(self):
        for src in ["pd=makedist('Stable','alpha',2.5)",
                    "pd=makedist('Stable','beta',2)",
                    "pd=makedist('Stable','gam',0)",
                    "pd=makedist('Stable','mu',0)",
                    "pd=fitdist([1;2;3],'Stable','Censoring',"
                    "[0;0;1])",
                    "ci=paramci(makedist('Stable'))"]:
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


class TestOptions1469(unittest.TestCase):
    def test_options_accepted_everywhere(self):
        got = run("pd=fitdist([1 2 3 4 5]','Normal','Options',"
                  "statset('MaxIter',10,'Display','off')); y=pd.mu")
        self.assertAlmostEqual(got.ravel()[0], 3.0)
        got = run("pd=fitdist([1 2 3 4 5]','Weibull','Options',"
                  "[]); y=pd.a")
        self.assertGreater(got.ravel()[0], 0)
        got = run("pd=fitdist([1 2 3 4 5 6 7 8]','Kernel',"
                  "'Options',statset('MaxIter',5)); y=mean(pd)")
        self.assertAlmostEqual(got.ravel()[0], 4.5)
        res = mr.run_source(
            "pd=fitdist([1 2 3 4 5]','Stable','Options',"
            "statset('Display','final','MaxIter',500)); y=pd.alpha")
        self.assertTrue(any("Stable" in line
                            for line in res.output))

    def test_options_validated(self):
        for src in ["pd=fitdist([1;2;3],'Normal','Options',"
                    "statset('MaxIter',-1))",
                    "pd=fitdist([1;2;3],'Normal','Options',"
                    "statset('Display','loud'))",
                    "pd=fitdist([1;2;3],'Normal','Options',42)"]:
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


if __name__ == "__main__":
    unittest.main()
