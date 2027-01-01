#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1496 guard: ricianpdf/cdf/inv/rnd/stat.

Oracles independent of the implementation path: hand values
at s=0, sigma=1 (Rayleigh reduction: pdf(1)=exp(-1/2),
cdf(1)=1-exp(-1/2), stat=[sqrt(pi/2) (4-pi)/2]), SciPy's
rice (b=s/sigma, scale=sigma) as a differential reference
including large s/sigma, consistency with makedist('Rician'),
numerical integration of the pdf, cdf/inv round-trips, and
seeded Monte Carlo mean/variance.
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


class Test1496(unittest.TestCase):
    def test_hand_values_rayleigh(self):
        # Gholam: در s=0 توزیع رایسی همان ریلی با مقیاس
        # sigma است؛ مقادیر دستی بسته‌اند.
        env = run(
            "a=ricianpdf([0 1],0,1);"
            "b=riciancdf([0 1],0,1);"
            "c=ricianinv([0 1],0,1);"
            "[m,v]=ricianstat(0,1); d=[m v];"
            "e=ricianinv(1-exp(-0.5),0,1)")
        np.testing.assert_allclose(
            arr(env), [[0, math.exp(-0.5)]], atol=1e-14)
        np.testing.assert_allclose(
            arr(env, "b"), [[0, 1 - math.exp(-0.5)]],
            atol=1e-14)
        c = arr(env, "c").ravel()
        self.assertEqual(c[0], 0.0)
        self.assertTrue(math.isinf(c[1]) and c[1] > 0)
        np.testing.assert_allclose(
            arr(env, "d"),
            [[math.sqrt(math.pi / 2), (4 - math.pi) / 2]],
            atol=1e-14)
        self.assertAlmostEqual(
            float(arr(env, "e")[0, 0]), 1.0, places=12)

    def test_scipy_rice_differential(self):
        # Gholam: مرجع تفاضلی SciPy rice با b=s/sigma و
        # مقیاس sigma، از جمله s/sigma بزرگ.
        for s, sig in ((0.0, 1.0), (1.0, 1.0), (2.0, 0.5),
                       (0.5, 2.0), (10.0, 1.0), (3.0, 0.25)):
            ref = st.rice(s / sig, scale=sig)
            xs = np.linspace(0.01, s + 6 * sig, 41)
            src = ("x=[" + " ".join(repr(float(t)) for t in xs)
                   + f"]; a=ricianpdf(x,{s},{sig});"
                   f"b=riciancdf(x,{s},{sig});"
                   "p=[0.01 0.1 0.3 0.5 0.7 0.9 0.99];"
                   f"c=ricianinv(p,{s},{sig});"
                   f"[m,v]=ricianstat({s},{sig}); d=[m v]")
            env = run(src)
            np.testing.assert_allclose(
                arr(env).ravel(), ref.pdf(xs), rtol=1e-12,
                atol=1e-14)
            np.testing.assert_allclose(
                arr(env, "b").ravel(), ref.cdf(xs), atol=1e-12)
            # Gholam: ppf خود SciPy تا حدود 5e-10 خطا دارد
            # (cdf(ppf(p))-p تا 4e-9)؛ تلرانس 1e-8 است.
            np.testing.assert_allclose(
                arr(env, "c").ravel(),
                ref.ppf([0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.99]),
                rtol=1e-8, atol=1e-12)
            d = arr(env, "d").ravel()
            self.assertAlmostEqual(d[0], ref.mean(), places=12)
            self.assertAlmostEqual(d[1], ref.var(), places=12)

    def test_large_ratio_no_overflow(self):
        # Gholam: در s/sigma=50 میانگین SciPy rice NaN
        # می‌شود؛ فرم i0e/i1e باید متناهی و نزدیک s بماند.
        env = run(
            "a=ricianpdf(51,50,1); b=riciancdf(51,50,1);"
            "[m,v]=ricianstat(50,1); c=[m v]")
        ref = st.rice(50.0, scale=1.0)
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), ref.pdf(51), places=14)
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), ref.cdf(51), places=12)
        c = arr(env, "c").ravel()
        self.assertTrue(math.isfinite(c[0]))
        self.assertAlmostEqual(c[0], 50.01000100060074,
                               places=10)
        self.assertAlmostEqual(c[1], 0.99979991991313,
                               places=10)

    def test_makedist_consistency(self):
        # Gholam: سطح makedist موجود و خانوادهٔ تازه باید
        # عدد یکسان بدهند.
        env = run(
            "pd=makedist('Rician','s',2,'sigma',0.5);"
            "a=[pdf(pd,1) ricianpdf(1,2,0.5) "
            "cdf(pd,1) riciancdf(1,2,0.5) "
            "icdf(pd,0.5) ricianinv(0.5,2,0.5) "
            "mean(pd) var(pd)]")
        a = arr(env).ravel()
        self.assertAlmostEqual(a[0], a[1], places=12)
        self.assertAlmostEqual(a[2], a[3], places=12)
        self.assertAlmostEqual(a[4], a[5], places=10)
        ref = st.rice(4.0, scale=0.5)
        self.assertAlmostEqual(a[6], ref.mean(), places=12)
        self.assertAlmostEqual(a[7], ref.var(), places=12)

    def test_pdf_integrates_and_roundtrip(self):
        # Gholam: انتگرال pdf برابر ۱ و میانگین از انتگرال
        # x*pdf برابر مقدار مستند است.
        env = run(
            "x=linspace(0,8,160001);"
            "y=ricianpdf(x,2,0.5);"
            "a=trapz(x,y); b=trapz(x,x.*y);"
            "p=[0.05 0.2 0.5 0.8 0.95];"
            "c=riciancdf(ricianinv(p,2,0.5),2,0.5)")
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), 1.0, places=8)
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]),
            st.rice(4.0, scale=0.5).mean(), places=6)
        np.testing.assert_allclose(
            arr(env, "c"),
            [[0.05, 0.2, 0.5, 0.8, 0.95]], atol=1e-10)

    def test_broadcast_and_invalid_nan(self):
        env = run(
            "a=ricianpdf([1 2],[0 2],[1 0.5]);"
            "b=ricianpdf(1,-1,1);"
            "c=ricianinv(1.5,1,1);"
            "d=ricianstat(1,0);"
            "e=riciancdf(-2,1,1);"
            "f=ricianpdf(1,1,-0.5)")
        ref = [st.rice(0.0, scale=1.0).pdf(1),
               st.rice(4.0, scale=0.5).pdf(2)]
        np.testing.assert_allclose(
            arr(env), [ref], rtol=1e-12, atol=1e-14)
        for name in ("b", "c", "d", "f"):
            self.assertTrue(
                math.isnan(float(arr(env, name)[0, 0])), name)
        self.assertEqual(float(arr(env, "e")[0, 0]), 0.0)

    def test_rnd_sizes_support_reproducible(self):
        env = run(
            "rng(7); r=ricianrnd(2,0.5,2,3);"
            "a=size(r);"
            "rng(7); r2=ricianrnd(2,0.5,[2 3]);"
            "b=max(max(abs(r-r2)));"
            "rng(8); s=ricianrnd([2 0],[0.5 1]);"
            "c=[s(1)>=0, s(2)>=0]")
        np.testing.assert_allclose(arr(env), [[2, 3]])
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), 0.0, places=14)
        np.testing.assert_allclose(arr(env, "c"), [[1, 1]])

    def test_rnd_monte_carlo(self):
        # Gholam: میانگین و واریانس مستند در s=2 و
        # sigma=0.5 با ۲۰۰۰۰ قرعهٔ بذرثابت.
        env = run(
            "rng(123); r=ricianrnd(2,0.5,1,20000);"
            "a=[mean(r) var(r) min(r)]")
        a = arr(env).ravel()
        ref = st.rice(4.0, scale=0.5)
        self.assertAlmostEqual(a[0], ref.mean(), delta=0.02)
        self.assertAlmostEqual(a[1], ref.var(), delta=0.03)
        self.assertGreaterEqual(a[2], 0.0)

    def test_errors(self):
        for src in (
                "a=ricianpdf(1,1)",
                "a=riciancdf(1,1,1,2)",
                "a=ricianstat(1)",
                "a=ricianrnd(1)",
                "rng(1); a=ricianrnd([1 1],1,2,2)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
