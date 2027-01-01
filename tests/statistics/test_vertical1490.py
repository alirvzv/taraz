#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1490 guard: mvtcdf.

Oracles independent of the Genz/Sobol implementation path:
the elliptical orthant closed form 1/4 + arcsin(rho)/(2*pi)
at the bivariate origin (and 1/(d+1) for equicorrelated
rho = 0.5 orthants), the pre-existing univariate tcdf for
d = 1, the documented correlation-form scaling of C, the
large-df multivariate-normal limit (pre-existing mvncdf),
numerical integration of the step-1489 mvtpdf density over
a rectangle, and the seeded mvtrnd empirical frequency.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def val(env, name="a"):
    return float(np.asarray(env[name], dtype=float).ravel()[0])


class Test1490(unittest.TestCase):
    def test_origin_orthant_closed_form(self):
        # Gholam: در مبدأ احتمال ربع برای هر توزیع بیضوی
        # 1/4+arcsin(rho)/(2*pi) است، مستقل از df.
        for rho, df in ((0.5, 3), (0.6, 5), (-0.4, 2)):
            env = run(f"a=mvtcdf([0 0],[1 {rho};{rho} 1],{df})")
            hand = 0.25 + math.asin(rho) / (2 * math.pi)
            self.assertAlmostEqual(val(env), hand, delta=2e-7)

    def test_univariate_reduces_to_tcdf(self):
        env = run("a=mvtcdf([1.5;-0.5;0],[1],5);"
                   "b=[tcdf(1.5,5);tcdf(-0.5,5);tcdf(0,5)]")
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float),
            np.asarray(env["b"], dtype=float), rtol=1e-12)
        env = run("a=mvtcdf([-1],[1.5],[4],5);"
                   "b=tcdf(1.5,5)-tcdf(-1,5)")
        self.assertAlmostEqual(val(env), val(env, "b"),
                               places=12)

    def test_correlation_form_scaling(self):
        # Gholam: قطر غیر۱ به فرم همبستگی مقیاس می‌شود و
        # کران‌ها مقیاس نمی‌شوند؛ [4 2;2 9] همبستگی ۱/۳ است.
        env = run("a=mvtcdf([1 -1],[4 2;2 9],4);"
                   "b=mvtcdf([1 -1],[1 1/3;1/3 1],4)")
        self.assertAlmostEqual(val(env), val(env, "b"),
                               places=12)

    def test_rectangle_vs_density_integral(self):
        # Gholam: انتگرال عددی چگالی mvtpdf گام ۱۴۸۹ روی
        # مستطیل [0,1]x[0,1] شاهد مستقل احتمال مستطیل است.
        env = run("[a,e]=mvtcdf([0 0],[1 1],[1 0.6;0.6 1],5);"
                   "[X1,X2]=meshgrid(0.005:0.01:0.995,"
                   "0.005:0.01:0.995);"
                   "f=mvtpdf([X1(:) X2(:)],[1 0.6;0.6 1],5);"
                   "b=sum(f)*0.0001")
        self.assertAlmostEqual(val(env), val(env, "b"),
                               delta=2e-4)
        self.assertLess(val(env, "e"), 1e-6)

    def test_rectangle_vs_mvtrnd_frequency(self):
        env = run("a=mvtcdf([-1 -1],[1 1],[1 0.5;0.5 1],3);"
                   "rng(42);r=mvtrnd([1 0.5;0.5 1],3,400000);"
                   "b=mean(all(r>=-1,2)&all(r<=1,2))")
        self.assertAlmostEqual(val(env), val(env, "b"),
                               delta=3e-3)

    def test_large_df_normal_limit(self):
        env = run("a=mvtcdf([1 -1],[1 0.5;0.5 1],1000000);"
                   "b=mvncdf([1 -1],[0 0],[1 0.5;0.5 1])")
        self.assertAlmostEqual(val(env), val(env, "b"),
                               delta=1e-4)

    def test_df_vector_and_determinism(self):
        env = run("a=mvtcdf([0 0;1 1],[1 0.5;0.5 1],[3;10]);"
                   "b=[mvtcdf([0 0],[1 0.5;0.5 1],3);"
                   "mvtcdf([1 1],[1 0.5;0.5 1],10)];"
                   "c=mvtcdf([0 0;1 1],[1 0.5;0.5 1],[3;10])")
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float),
            np.asarray(env["b"], dtype=float), rtol=1e-12)
        np.testing.assert_array_equal(
            np.asarray(env["a"], dtype=float),
            np.asarray(env["c"], dtype=float))

    def test_equicorrelated_orthants(self):
        # Gholam: برای همبستگی برابر ۰٫۵ احتمال اورتانت
        # 1/(d+1) است؛ d=3 با تلرانس پیش‌فرض و d=4 با
        # تلرانس پیش‌فرض ۱e-4 سنجیده می‌شود.
        env = run("[a,e]=mvtcdf([0 0 0],0.5*eye(3)+0.5,4)")
        self.assertAlmostEqual(val(env), 0.25, delta=1e-6)
        self.assertLess(val(env, "e"), 1e-6)
        env = run("a=mvtcdf([0 0 0 0],0.5*eye(4)+0.5,3)")
        self.assertAlmostEqual(val(env), 0.2, delta=5e-4)

    def test_options_and_statset(self):
        env = run("s=statset('mvtcdf');"
                   "a=mvtcdf([0 0],[1 0.5;0.5 1],3,s);"
                   "o=statset('TolFun',1e-4);"
                   "b=mvtcdf([0 0],[1 0.5;0.5 1],3,o)")
        self.assertAlmostEqual(val(env), 1.0 / 3.0, delta=2e-7)
        self.assertAlmostEqual(val(env, "b"), 1.0 / 3.0,
                               delta=1e-4)
        s = env["s"]
        self.assertEqual(s.data[0][0]["Display"], "off")
        self.assertEqual(
            float(np.asarray(
                s.data[0][0]["MaxFunEvals"]).ravel()[0]),
            10000000.0)

    def test_errors(self):
        for src in (
                "a=mvtcdf([0 0],[1 2;2 1],3)",
                "a=mvtcdf([0 0],[1 0.5;0.4 1],3)",
                "a=mvtcdf([0 0 0],[1 0.5;0.5 1],3)",
                "a=mvtcdf([0 0],[1 0.5;0.5 1],0)",
                "a=mvtcdf([0 0;1 1],[1 0.5;0.5 1],[3;4;5])",
                "a=mvtcdf([1 1],[0 0],[1 0.5;0.5 1],3)",
                "a=mvtcdf([0 0],[1],[1 0.5;0.5 1],3)",
                "a=mvtcdf([0 0],[1 0.5;0.5 1])",
                "a=mvtcdf([0 0],[1 0.5;0.5 1],3,"
                "struct('TolFun',-1))",
                "a=mvtcdf([0 0],[1 0.5;0.5 1],3,"
                "struct('Display','loud'))",
                "a=mvtcdf([0 0],[1 0.5;0.5 1],3,"
                "struct('Bogus',1))",
        ):
            with self.assertRaises(Exception, msg=src):
                run(src)

    def test_registry_and_help(self):
        self.assertIn("mvtcdf", mr.BUILTINS)
        env = run("h=help('mvtcdf')")
        self.assertTrue(str(env["h"]))


if __name__ == "__main__":
    unittest.main()
