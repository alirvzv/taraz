#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1487 guard: mlecov and ecdfhist.

Oracles independent of the implementation path: closed-form
Fisher information (normal: sigma^2/n and sigma^2/(2n);
censored exponential: lambda^2/n_obs), the documented
MathWorks Poisson nloglf example value 2.1374e-04 at
phat=0.1462 with n=100 (lambda^2/n), and hand ecdfhist mass
arithmetic (area exactly 1, ties to the lower centre).
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def mat(env, name):
    return np.asarray(env[name], dtype=float)


class Test1487(unittest.TestCase):
    def test_mlecov_normal_pdf_fisher(self):
        env = run("a=mlecov([2.5 sqrt(1.25)],[1;2;3;4],"
                  "'pdf',@(x,mu,s) normpdf(x,mu,s))")
        np.testing.assert_allclose(
            mat(env, "a"), [[0.3125, 0.0], [0.0, 0.15625]],
            rtol=1e-6, atol=1e-9)

    def test_mlecov_logpdf_censored_exponential(self):
        # Gholam: لگ‌درست‌نمایی نمایی سانسورشده
        # n_obs*log(lam)-lam*sum(x) است، پس acov=lam^2/n_obs.
        env = run("a=mlecov(0.5,[1;2;3;4],"
                  "'logpdf',@(x,l) log(l)-l*x,"
                  "'logsf',@(x,l) -l*x,"
                  "'Censoring',[0;0;1;1])")
        self.assertAlmostEqual(mat(env, "a")[0, 0] / 0.125,
                               1.0, places=6)

    def test_mlecov_nloglf_documented_poisson(self):
        # Gholam: مثال مستند MathWorks: phat=0.1462 و n=100
        # مقدار 2.1374e-04 می‌دهد که lambda^2/n است.
        env = run("a=mlecov(0.1462,ones(100,1)/0.1462,"
                  "'nloglf',@(l,data,cens,freq) "
                  "-length(data)*log(l)+sum(l*data))")
        self.assertAlmostEqual(
            mat(env, "a")[0, 0] / (0.1462 ** 2 / 100),
            1.0, places=6)

    def test_mlecov_cell_form_and_frequency(self):
        # Gholam: فرم سلولی {handle, extra} و Frequency دوبرابر
        # یعنی نصف واریانس نسبت به دادهٔ تکی.
        env = run("a=mlecov(1,[1;2;3;4],"
                  "'pdf',{@(x,l,k) k*l*exp(-l*x),1},"
                  "'Frequency',[2;2;2;2])")
        # ll = 8*log(1) - 2*sum(x) در lam=1 با pdf=l*exp(-l x)
        # هسین -8/lam^2 = -8 پس acov=1/8.
        self.assertAlmostEqual(mat(env, "a")[0, 0] / 0.125,
                               1.0, places=6)

    def test_mlecov_interval_data(self):
        # Gholam: بازهٔ [t,Inf] همان سانسور راست است و
        # [t,t] مشاهدهٔ کامل؛ نتیجه باید با فرم Censoring
        # یکی شود.
        env = run("a=mlecov(0.5,[1 1;2 2;3 Inf;4 Inf],"
                  "'logpdf',@(x,l) log(l)-l*x,"
                  "'logsf',@(x,l) -l*x)")
        self.assertAlmostEqual(mat(env, "a")[0, 0] / 0.125,
                               1.0, places=6)

    def test_mlecov_censored_without_companion_errors(self):
        with self.assertRaises(Exception):
            run("a=mlecov(0.5,[1;2;3;4],"
                "'logpdf',@(x,l) log(l)-l*x,"
                "'Censoring',[0;0;1;1])")

    def test_ecdfhist_centers_hand_mass(self):
        env = run("[f,x]=ecdf([1;2;3;4]);"
                  "[n,c]=ecdfhist(f,x,[1 2 3 4])")
        np.testing.assert_allclose(mat(env, "n"),
                                   [[0.25, 0.25, 0.25, 0.25]])
        np.testing.assert_allclose(mat(env, "c"),
                                   [[1, 2, 3, 4]])

    def test_ecdfhist_default_area_one(self):
        env = run("[f,x]=ecdf([1;2;3;4]);[n,c]=ecdfhist(f,x)")
        n, c = mat(env, "n").ravel(), mat(env, "c").ravel()
        self.assertEqual(len(n), 10)
        width = c[1] - c[0]
        self.assertAlmostEqual(float(np.sum(n) * width), 1.0,
                               places=12)

    def test_ecdfhist_tie_goes_lower_and_edges(self):
        # Gholam: جرم در x=2 با مرکزهای 1 و 3 تساوی دارد و
        # مال مرکز پایین‌تر است؛ فرم edges بازه‌ای است.
        env = run("[n,c]=ecdfhist([0;1],[2;2],[1 3])")
        np.testing.assert_allclose(mat(env, "n"),
                                   [[0.5, 0.0]])
        env = run("[f,x]=ecdf([1;2;3;4]);"
                  "[n,c]=ecdfhist(f,x,'edges',[0 2 4])")
        # Gholam: جرم‌های 0.25 در 1 و 2 و 3 و 4؛ بازهٔ
        # [0,2) فقط 0.25 و [2,4] مقدار 0.75 دارد.
        np.testing.assert_allclose(mat(env, "n"),
                                   [[0.125, 0.375]])
        np.testing.assert_allclose(mat(env, "c"), [[1, 3]])

    def test_registry_and_help(self):
        self.assertIn("mlecov", mr.BUILTINS)
        self.assertIn("ecdfhist", mr.BUILTINS)
        env = run("h1=help('mlecov');h2=help('ecdfhist')")
        self.assertTrue(str(env["h1"]))
        self.assertTrue(str(env["h2"]))


if __name__ == "__main__":
    unittest.main()
