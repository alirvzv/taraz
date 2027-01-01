#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1491 guard: wishrnd / iwishrnd / wishpdf / iwishpdf.

Oracles independent of the Bartlett implementation path:
hand closed forms at the identity (multivariate gamma
Gamma_2(3/2) = pi/2), the d = 1 reductions to scaled
chi-square / inverse scaled chi-square densities, the
Jacobian relation between wishpdf and iwishpdf, documented
factor identities D'*D = Sigma and DInv'*DInv = inv(Tau),
seeded Monte Carlo means against the documented
E[W] = nu*Sigma and E[W] = Tau/(nu-d-1), and seeded
reproducibility through the interpreter rng.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def arr(env, name="a"):
    return np.asarray(env[name], dtype=float)


class Test1491(unittest.TestCase):
    def test_wishpdf_identity_hand_value(self):
        # Gholam: Gamma_2(3/2)=pi/2 و tr(I)=2، پس چگالی
        # در I با Sigma=I و nu=3 برابر 1/(4*pi*e) است.
        env = run("a=wishpdf([1 0;0 1],[1 0;0 1],3)")
        self.assertAlmostEqual(
            float(arr(env)[0, 0]),
            1.0 / (4.0 * math.pi * math.e), places=14)

    def test_iwishpdf_identity_hand_value(self):
        # Gholam: در W=I و Tau=I و nu=5: توان |W| صفر،
        # tr(Tau*W^-1)=2 و Gamma_2(5/2)=pi^(1/2)*
        # Gamma(5/2)*Gamma(2)=3*pi/4، پس چگالی
        # exp(-1)/(2^5 * 3*pi/4) است.
        env = run("a=iwishpdf([1 0;0 1],[1 0;0 1],5)")
        hand = math.exp(-1.0) / (32.0 * 3.0 * math.pi / 4.0)
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), hand, places=14)

    def test_d1_reductions(self):
        # Gholam: d=1 ویشارت همان sigma*chi2_nu است و
        # ویشارت وارون همان Tau/chi2_nu؛ چگالی‌ها با فرم
        # بستهٔ دستی سنجیده می‌شوند.
        env = run("a=wishpdf([6],[2],4)")
        # chi2_4 pdf at 3, scaled by 1/2:
        hand = (3.0 * math.exp(-1.5) / 4.0) / 2.0
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), hand, places=14)
        env = run("a=iwishpdf([0.5],[2],4)")
        # Tau^(nu/2) w^(-(nu+2)/2) exp(-Tau/(2w)) /
        # (2^(nu/2) Gamma(nu/2)) with Tau=2, w=0.5, nu=4:
        hand = (2.0 ** 2 * 0.5 ** -3 * math.exp(-2.0)
                / (2.0 ** 2 * math.gamma(2.0)))
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), hand, places=14)

    def test_pdf_jacobian_relation(self):
        # Gholam: اگر X ویشارت(Sigma) باشد inv(X) ویشارت
        # وارون(inv(Sigma)) است با ژاکوبین |W|^-(d+1)؛ دو
        # پیاده‌سازی pdf باید این رابطه را دقیق نگه دارند.
        env = run(
            "W=[3 0.4;0.4 2]; S=[2 0.5;0.5 1];"
            "a=iwishpdf(W,inv(S),6);"
            "b=wishpdf(inv(W),S,6)*det(W)^(-3)")
        self.assertAlmostEqual(
            float(arr(env)[0, 0]),
            float(arr(env, "b")[0, 0]), places=12)

    def test_pdf_zero_outside_cone(self):
        env = run("a=wishpdf([1 2;2 1],[1 0;0 1],4);"
                  "b=iwishpdf([-1 0;0 1],[1 0;0 1],6);"
                  "c=wishpdf([1 0.5;0 1],[1 0;0 1],4)")
        self.assertEqual(float(arr(env)[0, 0]), 0.0)
        self.assertEqual(float(arr(env, "b")[0, 0]), 0.0)
        self.assertEqual(float(arr(env, "c")[0, 0]), 0.0)

    def test_factor_identities(self):
        # Gholam: هویت‌های مستند عامل‌ها: D'*D=Sigma و
        # DInv'*DInv=inv(Tau)، و DInv پایین‌مثلثی است.
        env = run(
            "S=[2 0.5;0.5 1]; rng(3); [W,D]=wishrnd(S,5);"
            "a=D'*D; rng(3); [V,DI]=iwishrnd(S,8);"
            "b=DI'*DI; c=inv(S); d=DI(1,2)")
        np.testing.assert_allclose(
            arr(env), [[2, 0.5], [0.5, 1]], atol=1e-12)
        np.testing.assert_allclose(
            arr(env, "b"), arr(env, "c"), atol=1e-12)
        self.assertAlmostEqual(
            float(arr(env, "d")[0, 0]), 0.0, places=14)

    def test_supplied_factor_same_seed_same_draw(self):
        # Gholam: عامل داده‌شده جای محاسبه را می‌گیرد؛ با
        # بذر یکسان قرعه با و بی عامل یکی است.
        env = run(
            "S=[2 0.5;0.5 1]; rng(7); [W,D]=wishrnd(S,5);"
            "rng(7); W2=wishrnd(S,5,D); a=max(max(abs(W-W2)));"
            "rng(9); [V,DI]=iwishrnd(S,8);"
            "rng(9); V2=iwishrnd(S,8,DI);"
            "b=max(max(abs(V-V2)))")
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), 0.0, places=14)
        self.assertAlmostEqual(
            float(arr(env, "b")[0, 0]), 0.0, places=14)

    def test_draws_symmetric_positive_definite(self):
        env = run(
            "rng(11); W=wishrnd([2 0.5;0.5 1],4);"
            "V=iwishrnd([2 0.5;0.5 1],7);"
            "a=[min(eig(W)), min(eig(V)), "
            "max(max(abs(W-W'))), max(max(abs(V-V')))]")
        a = arr(env).ravel()
        self.assertGreater(a[0], 0.0)
        self.assertGreater(a[1], 0.0)
        self.assertAlmostEqual(a[2], 0.0, places=12)
        self.assertAlmostEqual(a[3], 0.0, places=12)

    def test_monte_carlo_means(self):
        # Gholam: میانگین مستند E[W]=nu*Sigma و
        # E[V]=Tau/(nu-d-1) با ۴۰۰۰ قرعهٔ بذرثابت؛ تلرانس
        # از واریانس ویشارت می‌آید، نه از خود پیاده‌سازی.
        env = run(
            "S=[2 0.5;0.5 1]; rng(123); acc=zeros(2);"
            "for i=1:4000, acc=acc+wishrnd(S,5); end;"
            "a=acc/4000;"
            "rng(321); acc2=zeros(2);"
            "for i=1:4000, acc2=acc2+iwishrnd(S,10); end;"
            "b=acc2/4000")
        np.testing.assert_allclose(
            arr(env), 5.0 * np.array([[2, 0.5], [0.5, 1]]),
            atol=0.35)
        np.testing.assert_allclose(
            arr(env, "b"),
            np.array([[2, 0.5], [0.5, 1]]) / 7.0,
            atol=0.03)

    def test_seeded_reproducibility(self):
        env = run(
            "rng(42); W=wishrnd([1 0.3;0.3 1],6);"
            "rng(42); W2=wishrnd([1 0.3;0.3 1],6);"
            "a=max(max(abs(W-W2)))")
        self.assertAlmostEqual(
            float(arr(env)[0, 0]), 0.0, places=14)

    def test_errors(self):
        for src in (
                "a=wishrnd([1 0;0 1],1)",
                "a=iwishrnd([1 0;0 1],0.5)",
                "a=wishrnd([1 2;2 1],5)",
                "a=wishpdf([1 0;0 1],[1 0;0 -1],4)",
                "a=wishrnd([1 0;0 1])",
                "a=iwishpdf([1 0;0 1],[1 0;0 1])"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
