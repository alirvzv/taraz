#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1494 guard: birnbaumsaunderspdf/cdf/inv/rnd/stat.

Oracles independent of the implementation path: hand values
at beta=gamma=1 (pdf(1)=1/sqrt(2*pi), cdf(1)=1/2,
inv(0.5)=1, stat=[1.5 2.25]) and beta=0.5,gamma=2
(stat=[1.5 6]), SciPy's fatiguelife (c=gamma,
scale=beta) as a differential reference, consistency with
makedist('BirnbaumSaunders'), numerical integration of the
pdf, cdf/inv round-trips, and seeded Monte Carlo mean.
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


class Test1494(unittest.TestCase):
    def test_hand_values(self):
        env = run(
            "a=birnbaumsaunderspdf([0 1],1,1);"
            "b=birnbaumsaunderscdf([0 1],1,1);"
            "c=birnbaumsaundersinv([0 0.5 1],1,1);"
            "[m,v]=birnbaumsaundersstat(1,1); d=[m v];"
            "[m2,v2]=birnbaumsaundersstat(0.5,2); e=[m2 v2];"
            "f=birnbaumsaunderspdf(2,2,0.5)")
        np.testing.assert_allclose(
            arr(env), [[0, 1 / math.sqrt(2 * math.pi)]],
            atol=1e-14)
        np.testing.assert_allclose(
            arr(env, "b"), [[0, 0.5]], atol=1e-14)
        c = arr(env, "c").ravel()
        self.assertEqual(c[0], 0.0)
        self.assertAlmostEqual(c[1], 1.0, places=14)
        self.assertTrue(math.isinf(c[2]) and c[2] > 0)
        np.testing.assert_allclose(
            arr(env, "d"), [[1.5, 2.25]], atol=1e-14)
        np.testing.assert_allclose(
            arr(env, "e"), [[1.5, 6.0]], atol=1e-14)
        # Gholam: در x=beta چگالی 1/(beta*gamma*sqrt(2pi))
        # است؛ این‌جا beta*gamma=1.
        self.assertAlmostEqual(
            float(arr(env, "f")[0, 0]),
            1 / math.sqrt(2 * math.pi), places=14)

    def test_scipy_fatiguelife_differential(self):
        # Gholam: مرجع تفاضلی SciPy fatiguelife با c=gamma
        # و scale=beta (beta مقیاس مستند است).
        for beta, gamma in ((1.0, 1.0), (0.5, 2.0),
                            (2.0, 0.5), (0.25, 3.0),
                            (1.5, 0.75)):
            ref = st.fatiguelife(gamma, scale=beta)
            xs = beta * np.exp(np.linspace(-3, 3, 41))
            src = ("x=[" + " ".join(repr(float(t)) for t in xs)
                   + f"]; a=birnbaumsaunderspdf(x,{beta},{gamma});"
                   f"b=birnbaumsaunderscdf(x,{beta},{gamma});"
                   "p=[0.01 0.1 0.3 0.5 0.7 0.9 0.99];"
                   f"c=birnbaumsaundersinv(p,{beta},{gamma});"
                   f"[m,v]=birnbaumsaundersstat({beta},{gamma});"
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
            self.assertAlmostEqual(d[0], ref.mean(), places=12)
            self.assertAlmostEqual(d[1], ref.var(), places=12)

    def test_makedist_consistency(self):
        # Gholam: سطح makedist موجود و خانوادهٔ تازه باید
        # عدد یکسان بدهند.
        env = run(
            "pd=makedist('BirnbaumSaunders','beta',0.5,"
            "'gamma',2);"
            "a=[pdf(pd,2) birnbaumsaunderspdf(2,0.5,2) "
            "cdf(pd,2) birnbaumsaunderscdf(2,0.5,2) "
            "icdf(pd,0.5) birnbaumsaundersinv(0.5,0.5,2) "
            "mean(pd) var(pd)]")
        a = arr(env).ravel()
        self.assertAlmostEqual(a[0], a[1], places=14)
        self.assertAlmostEqual(a[2], a[3], places=14)
        self.assertAlmostEqual(a[4], a[5], places=14)
        self.assertAlmostEqual(a[6], 1.5, places=12)
        self.assertAlmostEqual(a[7], 6.0, places=12)

    def test_pdf_integrates_and_roundtrip(self):
        # Gholam: انتگرال روی شبکهٔ لگاریتمی تا دم‌ها
        # گرفته شوند؛ رفت‌وبرگشت cdf(inv(p))=p.
        env = run(
            "t=linspace(-8,8,160001); x=exp(t);"
            "y=birnbaumsaunderspdf(x,2,0.5);"
            "a=trapz(x,y); b=trapz(x,x.*y);"
            "p=[0.05 0.2 0.5 0.8 0.95];"
            "c=birnbaumsaunderscdf("
            "birnbaumsaundersinv(p,2,0.5),2,0.5)")
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), 1.0, places=8)
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), 2.25, places=6)
        np.testing.assert_allclose(
            arr(env, "c"),
            [[0.05, 0.2, 0.5, 0.8, 0.95]], atol=1e-12)

    def test_broadcast_and_invalid_nan(self):
        env = run(
            "a=birnbaumsaunderspdf([1 2],[1 2],[1 0.5]);"
            "b=birnbaumsaunderspdf(1,0,1);"
            "c=birnbaumsaundersinv(1.5,1,1);"
            "d=birnbaumsaundersstat(1,-1);"
            "e=birnbaumsaunderscdf(-2,1,1);"
            "f=birnbaumsaunderspdf(1,-0.5,1)")
        np.testing.assert_allclose(
            arr(env),
            [[1 / math.sqrt(2 * math.pi),
              1 / math.sqrt(2 * math.pi)]],
            atol=1e-14)
        for name in ("b", "c", "d", "f"):
            self.assertTrue(
                math.isnan(float(arr(env, name)[0, 0])), name)
        self.assertEqual(float(arr(env, "e")[0, 0]), 0.0)

    def test_rnd_sizes_support_reproducible(self):
        env = run(
            "rng(7); r=birnbaumsaundersrnd(2,0.5,2,3);"
            "a=size(r);"
            "rng(7); r2=birnbaumsaundersrnd(2,0.5,[2 3]);"
            "b=max(max(abs(r-r2)));"
            "rng(8); s=birnbaumsaundersrnd([2 1],[0.5 1]);"
            "c=[s(1)>0, s(2)>0]")
        np.testing.assert_allclose(arr(env), [[2, 3]])
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), 0.0, places=14)
        np.testing.assert_allclose(arr(env, "c"), [[1, 1]])

    def test_rnd_monte_carlo(self):
        # Gholam: میانگین مستند با ۲۰۰۰۰ قرعهٔ بذرثابت در
        # beta=2 و gamma=0.5؛ sd حدود 1.146، خطای میانگین
        # حدود 0.008.
        env = run(
            "rng(123); r=birnbaumsaundersrnd(2,0.5,1,20000);"
            "a=[mean(r) min(r)]")
        a = arr(env).ravel()
        self.assertAlmostEqual(a[0], 2.25, delta=0.05)
        self.assertGreater(a[1], 0.0)

    def test_errors(self):
        for src in (
                "a=birnbaumsaunderspdf(1,1)",
                "a=birnbaumsaunderscdf(1,1,1,2)",
                "a=birnbaumsaundersstat(1)",
                "a=birnbaumsaundersrnd(1)",
                "rng(1); a=birnbaumsaundersrnd([1 1],1,2,2)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
