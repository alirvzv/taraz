#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1492 guard: triangpdf/cdf/inv/rnd/stat.

Oracles independent of the closed-form implementation path:
hand values at a=0, b=2, c=3 (peak 2/3, cdf(1)=1/6,
cdf(2)=2/3, inv(0.5)=sqrt(3), mean 5/3, var 7/18), SciPy's
triang as a differential reference (the same reference the
generic pdf('Triangular',...) path uses), consistency with
makedist('Triangular') from step 1467, numerical integration
of the pdf, cdf/inv round-trips, and seeded Monte Carlo
mean/variance/support for triangrnd.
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


class Test1492(unittest.TestCase):
    def test_hand_values(self):
        env = run(
            "a=triangpdf([0 1 2 2.5 3],0,2,3);"
            "b=triangcdf([0 1 2 3],0,2,3);"
            "c=trianginv([0 0.5 2/3 1],0,2,3);"
            "[m,v]=triangstat(0,2,3); d=[m v]")
        np.testing.assert_allclose(
            arr(env), [[0, 1 / 3, 2 / 3, 1 / 3, 0]], atol=1e-14)
        np.testing.assert_allclose(
            arr(env, "b"), [[0, 1 / 6, 2 / 3, 1]], atol=1e-14)
        np.testing.assert_allclose(
            arr(env, "c"),
            [[0, math.sqrt(3), 2, 3]], atol=1e-14)
        np.testing.assert_allclose(
            arr(env, "d"), [[5 / 3, 7 / 18]], atol=1e-14)

    def test_scipy_differential(self):
        # Gholam: مرجع تفاضلی SciPy triang با پارامتربندی
        # خودش (c شکل نرمال‌شده، loc و scale)؛ سه پیکربندی
        # از جمله قله روی هر دو سر بازه.
        for a, b, c in ((0.0, 2.0, 3.0), (-1.0, -1.0, 4.0),
                        (1.0, 5.0, 5.0), (2.0, 2.5, 9.0)):
            ref = st.triang((b - a) / (c - a), loc=a,
                            scale=c - a)
            xs = np.linspace(a - 1, c + 1, 41)
            src = ("x=[" + " ".join(repr(float(t)) for t in xs)
                   + f"]; a=triangpdf(x,{a},{b},{c});"
                   f"b=triangcdf(x,{a},{b},{c});"
                   "p=[0.01 0.1 0.3 0.5 0.7 0.9 0.99];"
                   f"c=trianginv(p,{a},{b},{c});"
                   f"[m,v]=triangstat({a},{b},{c}); d=[m v]")
            env = run(src)
            np.testing.assert_allclose(
                arr(env).ravel(), ref.pdf(xs), atol=1e-12)
            np.testing.assert_allclose(
                arr(env, "b").ravel(), ref.cdf(xs), atol=1e-12)
            np.testing.assert_allclose(
                arr(env, "c").ravel(),
                ref.ppf([0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.99]),
                atol=1e-12)
            np.testing.assert_allclose(
                arr(env, "d").ravel(),
                [ref.mean(), ref.var()], atol=1e-12)

    def test_makedist_consistency(self):
        # Gholam: سطح makedist گام ۱۴۶۷ و خانوادهٔ تازه
        # باید عدد یکسان بدهند.
        env = run(
            "pd=makedist('Triangular','a',0,'b',2,'c',3);"
            "a=[pdf(pd,1) triangpdf(1,0,2,3) "
            "cdf(pd,1) triangcdf(1,0,2,3) "
            "icdf(pd,0.5) trianginv(0.5,0,2,3) "
            "mean(pd) var(pd)]")
        a = arr(env).ravel()
        self.assertAlmostEqual(a[0], a[1], places=14)
        self.assertAlmostEqual(a[2], a[3], places=14)
        self.assertAlmostEqual(a[4], a[5], places=14)
        self.assertAlmostEqual(a[6], 5 / 3, places=14)
        self.assertAlmostEqual(a[7], 7 / 18, places=14)

    def test_pdf_integrates_and_roundtrip(self):
        env = run(
            "x=linspace(0,3,30001); y=triangpdf(x,0,2,3);"
            "a=trapz(x,y); b=trapz(x,x.*y);"
            "p=[0.05 0.2 0.5 0.8 0.95];"
            "c=triangcdf(trianginv(p,0,2,3),0,2,3)")
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), 1.0, places=8)
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), 5 / 3, places=6)
        np.testing.assert_allclose(
            arr(env, "c"),
            [[0.05, 0.2, 0.5, 0.8, 0.95]], atol=1e-12)

    def test_broadcast_and_invalid_nan(self):
        env = run(
            "a=triangpdf(1,[0 0],[2 1],[3 4]);"
            "b=triangpdf(1,3,2,0); c=trianginv(1.5,0,2,3);"
            "d=triangstat(2,1,3); [m,v]=triangstat(0,2,3);"
            "e=[m v]")
        np.testing.assert_allclose(
            arr(env), [[1 / 3, 0.5]], atol=1e-14)
        self.assertTrue(math.isnan(float(arr(env, "b")[0, 0])))
        self.assertTrue(math.isnan(float(arr(env, "c")[0, 0])))
        self.assertTrue(math.isnan(float(arr(env, "d")[0, 0])))
        np.testing.assert_allclose(
            arr(env, "e"), [[5 / 3, 7 / 18]], atol=1e-14)

    def test_rnd_sizes_support_reproducible(self):
        env = run(
            "rng(7); r=triangrnd(0,2,3,2,3); a=size(r);"
            "rng(7); r2=triangrnd(0,2,3,[2 3]);"
            "b=max(max(abs(r-r2)));"
            "rng(8); s=triangrnd([0 10],[2 12],[3 13]);"
            "c=[s(1)>=0 && s(1)<=3, s(2)>=10 && s(2)<=13]")
        np.testing.assert_allclose(arr(env), [[2, 3]])
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), 0.0, places=14)
        np.testing.assert_allclose(arr(env, "c"), [[1, 1]])

    def test_rnd_monte_carlo(self):
        # Gholam: میانگین و واریانس مستند با ۲۰۰۰۰ قرعهٔ
        # بذرثابت؛ تلرانس از خطای استاندارد می‌آید.
        env = run(
            "rng(123); r=triangrnd(0,2,3,1,20000);"
            "a=[mean(r) var(r) min(r) max(r)]")
        a = arr(env).ravel()
        self.assertAlmostEqual(a[0], 5 / 3, delta=0.02)
        self.assertAlmostEqual(a[1], 7 / 18, delta=0.02)
        self.assertGreaterEqual(a[2], 0.0)
        self.assertLessEqual(a[3], 3.0)

    def test_errors(self):
        for src in (
                "a=triangpdf(1,0,2)",
                "a=triangcdf(1,0,2,3,4)",
                "a=triangstat(0,2)",
                "a=triangrnd(0,2)",
                "rng(1); a=triangrnd([0 1],2,3,2,2)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
