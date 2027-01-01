#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1489 guard: mvtpdf + mvtrnd.

Oracles independent of the implementation path: the univariate
t density (pre-existing tpdf) for d = 1, the hand-written
closed form at the origin, the documented correlation-form
scaling of C, the large-df multivariate-normal limit
(pre-existing mvnpdf), numerical integration of the bivariate
density to 1, and the documented covariance df/(df-2) * C of
mvtrnd draws under a fixed seed.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def val(env, name="a"):
    return float(np.asarray(env[name], dtype=float).ravel()[0])


class Test1489(unittest.TestCase):
    def test_origin_closed_form(self):
        # Gholam: مثال مستند خانوادهٔ t چندمتغیره با
        # Rho=[1 .6;.6 1] و nu=5 در مبدأ، با فرم بستهٔ دستی.
        env = run("a=mvtpdf([0 0],[1 0.6;0.6 1],5)")
        hand = (math.gamma(3.5)
                / (math.gamma(2.5) * 5 * math.pi
                   * math.sqrt(1 - 0.36)))
        self.assertAlmostEqual(val(env), hand, places=12)
        self.assertAlmostEqual(val(env), 0.1989436788648692,
                               places=12)

    def test_univariate_reduces_to_tpdf(self):
        env = run("a=mvtpdf([1.5;-0.5;0],[1],5);"
                   "b=[tpdf(1.5,5);tpdf(-0.5,5);tpdf(0,5)]")
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float),
            np.asarray(env["b"], dtype=float), rtol=1e-12)

    def test_correlation_form_scaling(self):
        # Gholam: قطر غیر۱ به فرم همبستگی مقیاس می‌شود و X
        # مقیاس نمی‌شود؛ [4 2;2 9] همان همبستگی ۱/۳ است.
        env = run("a=mvtpdf([1 -1;0.5 2],[4 2;2 9],4);"
                   "b=mvtpdf([1 -1;0.5 2],"
                   "[1 1/3;1/3 1],4)")
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float),
            np.asarray(env["b"], dtype=float), rtol=1e-12)
        env = run("a=mvtpdf(1.5,[4],5);b=tpdf(1.5,5)")
        self.assertAlmostEqual(val(env), val(env, "b"),
                               places=12)

    def test_df_vector_per_row(self):
        env = run("a=mvtpdf([0 0;1 1],[1 0.5;0.5 1],[3;10]);"
                   "b=[mvtpdf([0 0],[1 0.5;0.5 1],3);"
                   "mvtpdf([1 1],[1 0.5;0.5 1],10)]")
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float),
            np.asarray(env["b"], dtype=float), rtol=1e-12)

    def test_large_df_normal_limit(self):
        env = run("a=mvtpdf([1 -1],[1 0.5;0.5 1],1000000);"
                   "b=mvnpdf([1 -1],[0 0],[1 0.5;0.5 1])")
        self.assertAlmostEqual(val(env), val(env, "b"),
                               delta=1e-6)

    def test_density_integrates_to_one(self):
        env = run("[X1,X2]=meshgrid(-10:0.1:10,-10:0.1:10);"
                   "f=mvtpdf([X1(:) X2(:)],[1 0.6;0.6 1],5);"
                   "a=sum(f)*0.01")
        self.assertAlmostEqual(val(env), 1.0, delta=2e-3)

    def test_mvtrnd_shape_seed_and_covariance(self):
        env = run("rng(42);r=mvtrnd([1 0.5;0.5 1],5,200000);"
                   "c=cov(r);m=mean(r);s=size(r)")
        np.testing.assert_array_equal(
            np.asarray(env["s"], dtype=float), [[200000, 2]])
        target = (5.0 / 3.0) * np.array([[1.0, 0.5],
                                          [0.5, 1.0]])
        np.testing.assert_allclose(
            np.asarray(env["c"], dtype=float), target,
            rtol=0.03)
        np.testing.assert_allclose(
            np.asarray(env["m"], dtype=float), [[0.0, 0.0]],
            atol=0.01)
        env = run("rng(7);a=mvtrnd([1 0.5;0.5 1],3,4);"
                   "rng(7);b=mvtrnd([1 0.5;0.5 1],3,4)")
        np.testing.assert_array_equal(
            np.asarray(env["a"], dtype=float),
            np.asarray(env["b"], dtype=float))

    def test_mvtrnd_defaults_and_df_vector(self):
        env = run("rng(1);a=mvtrnd([1 0.5;0.5 1],3);"
                   "s=size(a)")
        np.testing.assert_array_equal(
            np.asarray(env["s"], dtype=float), [[1, 2]])
        env = run("rng(1);a=mvtrnd([1 0.5;0.5 1],[3;4;5],3);"
                   "s=size(a)")
        np.testing.assert_array_equal(
            np.asarray(env["s"], dtype=float), [[3, 2]])

    def test_mvtrnd_correlation_form_covariance(self):
        # Gholam: با C=[4 2;2 9] کوواریانس قرعه‌ها از فرم
        # همبستگی می‌آید (قطر df/(df-2))، نه از خود C.
        env = run("rng(42);r=mvtrnd([4 2;2 9],5,200000);"
                   "c=cov(r)")
        target = (5.0 / 3.0) * np.array(
            [[1.0, 1.0 / 3.0], [1.0 / 3.0, 1.0]])
        np.testing.assert_allclose(
            np.asarray(env["c"], dtype=float), target,
            rtol=0.03)

    def test_errors(self):
        for src in (
                "a=mvtpdf([0 0],[1 2;2 1],3)",
                "a=mvtpdf([0 0],[1 0.5;0.4 1],3)",
                "a=mvtpdf([0 0 0],[1 0.5;0.5 1],3)",
                "a=mvtpdf([0 0],[1 0.5;0.5 1],0)",
                "a=mvtpdf([0 0],[1 0.5;0.5 1],-3)",
                "a=mvtpdf([0 0;1 1],[1 0.5;0.5 1],[3;4;5])",
                "a=mvtpdf([0 0],[1 0.5;0.5 1])",
                "a=mvtrnd([1 2;2 1],3,5)",
                "a=mvtrnd([1 0.5;0.5 1],0,5)",
                "a=mvtrnd([1 0.5;0.5 1],3,0)",
                "a=mvtrnd([1 0.5;0.5 1],3,2.5)",
                "a=mvtrnd([1 0.5;0.5 1],[3;4],5)",
        ):
            with self.assertRaises(Exception, msg=src):
                run(src)

    def test_registry_and_help(self):
        self.assertIn("mvtpdf", mr.BUILTINS)
        self.assertIn("mvtrnd", mr.BUILTINS)
        for name in ("mvtpdf", "mvtrnd"):
            env = run(f"h=help('{name}')")
            self.assertTrue(str(env["h"]))


if __name__ == "__main__":
    unittest.main()
