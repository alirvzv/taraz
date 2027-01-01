#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1493 guard: loglogisticpdf/cdf/inv/rnd/stat.

Oracles independent of the closed-form implementation path:
hand values at mu=0, sigma=1 (pdf(1)=1/4, cdf(1)=1/2,
inv(0.5)=1, stat=[Inf Inf]) and mu=0, sigma=0.25 (mean
(pi/4)/sin(pi/4), pdf(1)=1), SciPy's fisk (c=1/sigma,
scale=exp(mu)) as a differential reference, consistency with
makedist('Loglogistic'), numerical integration of the pdf,
cdf/inv round-trips, and seeded Monte Carlo mean for
loglogisticrnd at sigma=0.25.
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


class Test1493(unittest.TestCase):
    def test_hand_values(self):
        env = run(
            "a=loglogisticpdf([0 1],0,1);"
            "b=loglogisticcdf([0 1],0,1);"
            "c=loglogisticinv([0 0.5 1],0,1);"
            "[m,v]=loglogisticstat(0,1); d=[m v];"
            "[m2,v2]=loglogisticstat(0,0.25); e=[m2 v2];"
            "f=loglogisticpdf(1,0,0.25)")
        np.testing.assert_allclose(
            arr(env), [[0, 0.25]], atol=1e-14)
        np.testing.assert_allclose(
            arr(env, "b"), [[0, 0.5]], atol=1e-14)
        c = arr(env, "c").ravel()
        self.assertEqual(c[0], 0.0)
        self.assertAlmostEqual(c[1], 1.0, places=14)
        self.assertTrue(math.isinf(c[2]) and c[2] > 0)
        d = arr(env, "d").ravel()
        self.assertTrue(all(math.isinf(t) and t > 0 for t in d))
        mean25 = (math.pi / 4) / math.sin(math.pi / 4)
        var25 = (math.pi / 2) / math.sin(math.pi / 2) - mean25 ** 2
        np.testing.assert_allclose(
            arr(env, "e"), [[mean25, var25]], atol=1e-14)
        self.assertAlmostEqual(
            float(arr(env, "f")[0, 0]), 1.0, places=14)

    def test_stat_thresholds(self):
        # Gholam: آستانه‌های مستند: واریانس از sigma=0.5 و
        # میانگین از sigma=1 بی‌نهایت می‌شود.
        env = run(
            "[m1,v1]=loglogisticstat(0,0.5);"
            "[m2,v2]=loglogisticstat(0,0.75);"
            "[m3,v3]=loglogisticstat(0,2);"
            "a=[m1 v1 m2 v2 m3 v3]")
        a = arr(env).ravel()
        self.assertAlmostEqual(
            a[0], (math.pi / 2) / math.sin(math.pi / 2),
            places=14)
        self.assertTrue(math.isinf(a[1]))
        self.assertAlmostEqual(
            a[2], (0.75 * math.pi) / math.sin(0.75 * math.pi),
            places=14)
        self.assertTrue(all(math.isinf(t) for t in a[3:]))

    def test_scipy_fisk_differential(self):
        # Gholam: مرجع تفاضلی SciPy fisk با c=1/sigma و
        # scale=exp(mu)؛ میانگین/واریانس فقط جایی که متناهی
        # است (SciPy بیرون آن NaN می‌دهد، مستند Inf).
        for mu, sigma in ((0.0, 1.0), (0.0, 0.25),
                          (0.5, 0.4), (-1.0, 0.75), (2.0, 0.1)):
            ref = st.fisk(1.0 / sigma, scale=math.exp(mu))
            xs = np.exp(np.linspace(mu - 4 * sigma,
                                    mu + 4 * sigma, 41))
            src = ("x=[" + " ".join(repr(float(t)) for t in xs)
                   + f"]; a=loglogisticpdf(x,{mu},{sigma});"
                   f"b=loglogisticcdf(x,{mu},{sigma});"
                   "p=[0.01 0.1 0.3 0.5 0.7 0.9 0.99];"
                   f"c=loglogisticinv(p,{mu},{sigma});"
                   f"[m,v]=loglogisticstat({mu},{sigma});"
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
                rtol=1e-12, atol=1e-14)
            d = arr(env, "d").ravel()
            if sigma < 1:
                self.assertAlmostEqual(
                    d[0], ref.mean(), places=12)
            else:
                self.assertTrue(math.isinf(d[0]))
            if sigma < 0.5:
                self.assertAlmostEqual(
                    d[1], ref.var(), places=12)
            else:
                self.assertTrue(math.isinf(d[1]))

    def test_makedist_consistency(self):
        # Gholam: سطح makedist موجود و خانوادهٔ تازه باید
        # عدد یکسان بدهند (نقطهٔ sigma=0.25 و واریانس Inf
        # در sigma=0.75).
        env = run(
            "pd=makedist('Loglogistic','mu',0,'sigma',0.25);"
            "a=[pdf(pd,1) loglogisticpdf(1,0,0.25) "
            "cdf(pd,1) loglogisticcdf(1,0,0.25) "
            "icdf(pd,0.5) loglogisticinv(0.5,0,0.25) "
            "mean(pd) var(pd)];"
            "pd2=makedist('Loglogistic','mu',0,'sigma',0.75);"
            "[m,v]=loglogisticstat(0,0.75);"
            "b=[mean(pd2) m var(pd2) v]")
        a = arr(env).ravel()
        self.assertAlmostEqual(a[0], a[1], places=14)
        self.assertAlmostEqual(a[2], a[3], places=14)
        self.assertAlmostEqual(a[4], a[5], places=14)
        mean25 = (math.pi / 4) / math.sin(math.pi / 4)
        self.assertAlmostEqual(a[6], mean25, places=12)
        b = arr(env, "b").ravel()
        self.assertAlmostEqual(b[0], b[1], places=12)
        self.assertTrue(math.isinf(b[2]) and math.isinf(b[3]))

    def test_pdf_integrates_and_roundtrip(self):
        # Gholam: انتگرال روی شبکهٔ لگاریتمی تا دم‌ها
        # گرفته شوند؛ رفت‌وبرگشت cdf(inv(p))=p.
        env = run(
            "t=linspace(-8,8,160001); x=exp(t);"
            "y=loglogisticpdf(x,0,0.25);"
            "a=trapz(x,y); b=trapz(x,x.*y);"
            "p=[0.05 0.2 0.5 0.8 0.95];"
            "c=loglogisticcdf(loglogisticinv(p,0.3,0.4),"
            "0.3,0.4)")
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), 1.0, places=8)
        mean25 = (math.pi / 4) / math.sin(math.pi / 4)
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), mean25, places=6)
        np.testing.assert_allclose(
            arr(env, "c"),
            [[0.05, 0.2, 0.5, 0.8, 0.95]], atol=1e-12)

    def test_broadcast_and_invalid_nan(self):
        env = run(
            "a=loglogisticpdf(1,[0 0],[1 0.25]);"
            "b=loglogisticpdf(1,0,0);"
            "c=loglogisticinv(1.5,0,1);"
            "d=loglogisticstat(0,-1);"
            "e=loglogisticcdf(-2,0,1);"
            "f=loglogisticpdf(1,0,-0.5)")
        np.testing.assert_allclose(
            arr(env), [[0.25, 1.0]], atol=1e-14)
        for name in ("b", "c", "d", "f"):
            self.assertTrue(
                math.isnan(float(arr(env, name)[0, 0])), name)
        self.assertEqual(float(arr(env, "e")[0, 0]), 0.0)

    def test_rnd_sizes_support_reproducible(self):
        env = run(
            "rng(7); r=loglogisticrnd(0,0.25,2,3); a=size(r);"
            "rng(7); r2=loglogisticrnd(0,0.25,[2 3]);"
            "b=max(max(abs(r-r2)));"
            "rng(8); s=loglogisticrnd([0 1],[0.25 0.5]);"
            "c=[s(1)>0, s(2)>0]")
        np.testing.assert_allclose(arr(env), [[2, 3]])
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), 0.0, places=14)
        np.testing.assert_allclose(arr(env, "c"), [[1, 1]])

    def test_rnd_monte_carlo(self):
        # Gholam: میانگین مستند با ۲۰۰۰۰ قرعهٔ بذرثابت در
        # sigma=0.25؛ تلرانس از خطای استاندارد می‌آید
        # (sd حدود 0.58، خطای میانگین حدود 0.004).
        env = run(
            "rng(123); r=loglogisticrnd(0,0.25,1,20000);"
            "a=[mean(r) min(r)]")
        a = arr(env).ravel()
        mean25 = (math.pi / 4) / math.sin(math.pi / 4)
        self.assertAlmostEqual(a[0], mean25, delta=0.03)
        self.assertGreater(a[1], 0.0)

    def test_errors(self):
        for src in (
                "a=loglogisticpdf(1,0)",
                "a=loglogisticcdf(1,0,1,2)",
                "a=loglogisticstat(0)",
                "a=loglogisticrnd(0)",
                "rng(1); a=loglogisticrnd([0 1],0.25,2,2)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
