#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1495 guard: inversegaussianpdf/cdf/inv/rnd/stat.

Oracles independent of the implementation path: hand values
at mu=lambda=1 (pdf(1)=1/sqrt(2*pi), cdf(1)=1/2+exp(2)*Phi(-2),
stat=[1 1]) and mu=2,lambda=3 (stat=[2 8/3]), SciPy's
invgauss (shape mu/lambda, scale lambda) as a differential
reference, consistency with makedist('InverseGaussian'),
numerical integration of the pdf, cdf/inv round-trips, and
seeded Monte Carlo mean.
"""
import math
import unittest

import numpy as np
from scipy import stats as st

import mr


def run(src):
    return mr.run_source(src).env


def arr(env, name="a"):
    return np.asarray(env[name], dtype=float)


class Test1495(unittest.TestCase):
    def test_hand_values(self):
        env = run(
            "a=inversegaussianpdf([0 1],1,1);"
            "b=inversegaussiancdf([0 1],1,1);"
            "c=inversegaussianinv([0 1],1,1);"
            "[m,v]=inversegaussianstat(1,1); d=[m v];"
            "[m2,v2]=inversegaussianstat(2,3); e=[m2 v2]")
        np.testing.assert_allclose(
            arr(env), [[0, 1 / math.sqrt(2 * math.pi)]],
            atol=1e-14)
        # Gholam: cdf(1) در mu=lambda=1 برابر
        # 1/2+exp(2)*Phi(-2) است، نه 1/2.
        phi_neg2 = 0.5 * math.erfc(2 / math.sqrt(2))
        np.testing.assert_allclose(
            arr(env, "b"), [[0, 0.5 + math.exp(2) * phi_neg2]],
            atol=1e-14)
        c = arr(env, "c").ravel()
        self.assertEqual(c[0], 0.0)
        self.assertTrue(math.isinf(c[1]) and c[1] > 0)
        np.testing.assert_allclose(
            arr(env, "d"), [[1.0, 1.0]], atol=1e-14)
        np.testing.assert_allclose(
            arr(env, "e"), [[2.0, 8.0 / 3.0]], atol=1e-14)

    def test_scipy_invgauss_differential(self):
        # Gholam: مرجع تفاضلی SciPy invgauss با شکل
        # mu/lambda و مقیاس lambda.
        for mu, lam in ((1.0, 1.0), (2.0, 3.0), (0.5, 0.25),
                        (3.0, 0.5), (1.5, 10.0)):
            ref = st.invgauss(mu / lam, scale=lam)
            xs = mu * np.exp(np.linspace(-3, 3, 41))
            src = ("x=[" + " ".join(repr(float(t)) for t in xs)
                   + f"]; a=inversegaussianpdf(x,{mu},{lam});"
                   f"b=inversegaussiancdf(x,{mu},{lam});"
                   "p=[0.01 0.1 0.3 0.5 0.7 0.9 0.99];"
                   f"c=inversegaussianinv(p,{mu},{lam});"
                   f"[m,v]=inversegaussianstat({mu},{lam});"
                   "d=[m v]")
            env = run(src)
            np.testing.assert_allclose(
                arr(env).ravel(), ref.pdf(xs), rtol=1e-12,
                atol=1e-14)
            np.testing.assert_allclose(
                arr(env, "b").ravel(), ref.cdf(xs), atol=1e-12)
            np.testing.assert_allclose(
                arr(env, "c").ravel(),
                ref.ppf([0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.99]),
                rtol=1e-10, atol=1e-12)
            d = arr(env, "d").ravel()
            self.assertAlmostEqual(d[0], ref.mean(), places=12)
            self.assertAlmostEqual(d[1], ref.var(), places=12)

    def test_makedist_consistency(self):
        # Gholam: سطح makedist موجود و خانوادهٔ تازه باید
        # عدد یکسان بدهند.
        env = run(
            "pd=makedist('InverseGaussian','mu',2,'lambda',3);"
            "a=[pdf(pd,1) inversegaussianpdf(1,2,3) "
            "cdf(pd,1) inversegaussiancdf(1,2,3) "
            "icdf(pd,0.5) inversegaussianinv(0.5,2,3) "
            "mean(pd) var(pd)]")
        a = arr(env).ravel()
        self.assertAlmostEqual(a[0], a[1], places=12)
        self.assertAlmostEqual(a[2], a[3], places=12)
        self.assertAlmostEqual(a[4], a[5], places=10)
        self.assertAlmostEqual(a[6], 2.0, places=12)
        self.assertAlmostEqual(a[7], 8.0 / 3.0, places=12)

    def test_pdf_integrates_and_roundtrip(self):
        # Gholam: انتگرال روی شبکهٔ لگاریتمی؛ میانگین از
        # انتگرال x*pdf برابر mu=2 است.
        env = run(
            "t=linspace(-8,8,160001); x=exp(t);"
            "y=inversegaussianpdf(x,2,3);"
            "a=trapz(x,y); b=trapz(x,x.*y);"
            "p=[0.05 0.2 0.5 0.8 0.95];"
            "c=inversegaussiancdf("
            "inversegaussianinv(p,2,3),2,3)")
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), 1.0, places=8)
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), 2.0, places=6)
        np.testing.assert_allclose(
            arr(env, "c"),
            [[0.05, 0.2, 0.5, 0.8, 0.95]], atol=1e-10)

    def test_broadcast_and_invalid_nan(self):
        env = run(
            "a=inversegaussianpdf([1 2],[1 2],[1 3]);"
            "b=inversegaussianpdf(1,0,1);"
            "c=inversegaussianinv(1.5,1,1);"
            "d=inversegaussianstat(1,-1);"
            "e=inversegaussiancdf(-2,1,1);"
            "f=inversegaussianpdf(1,-0.5,1)")
        ref = [st.invgauss(1.0, scale=1.0).pdf(1),
               st.invgauss(2.0 / 3.0, scale=3.0).pdf(2)]
        np.testing.assert_allclose(
            arr(env), [ref], rtol=1e-12, atol=1e-14)
        for name in ("b", "c", "d", "f"):
            self.assertTrue(
                math.isnan(float(arr(env, name)[0, 0])), name)
        self.assertEqual(float(arr(env, "e")[0, 0]), 0.0)

    def test_rnd_sizes_support_reproducible(self):
        env = run(
            "rng(7); r=inversegaussianrnd(2,3,2,3);"
            "a=size(r);"
            "rng(7); r2=inversegaussianrnd(2,3,[2 3]);"
            "b=max(max(abs(r-r2)));"
            "rng(8); s=inversegaussianrnd([2 1],[3 1]);"
            "c=[s(1)>0, s(2)>0]")
        np.testing.assert_allclose(arr(env), [[2, 3]])
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), 0.0, places=14)
        np.testing.assert_allclose(arr(env, "c"), [[1, 1]])

    def test_rnd_monte_carlo(self):
        # Gholam: میانگین مستند mu=2 با ۲۰۰۰۰ قرعهٔ
        # بذرثابت؛ sd حدود 1.633، خطای میانگین حدود 0.012.
        env = run(
            "rng(123); r=inversegaussianrnd(2,3,1,20000);"
            "a=[mean(r) min(r)]")
        a = arr(env).ravel()
        self.assertAlmostEqual(a[0], 2.0, delta=0.06)
        self.assertGreater(a[1], 0.0)

    def test_errors(self):
        for src in (
                "a=inversegaussianpdf(1,1)",
                "a=inversegaussiancdf(1,1,1,2)",
                "a=inversegaussianstat(1)",
                "a=inversegaussianrnd(1)",
                "rng(1); a=inversegaussianrnd([1 1],1,2,2)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
