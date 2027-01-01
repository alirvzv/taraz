#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1488 guard: copulaparam.

Oracles independent of the implementation path: the documented
MathWorks values copulaparam('Gaussian',-0.5) = -0.7071 and
copulaparam('Clayton', tau) = 2.8820 for
tau = copulastat('Gaussian', 0.8, 'type', 'kendall') = 0.5903,
closed-form Kendall/Spearman inversions, and round trips
through the pre-existing copulastat (whose Archimedean
Spearman path is a Simpson integral, not this module's
Gauss-Legendre quadrature).  copulastat has no nu argument and
uses the Gaussian Spearman form for t, so the t Spearman
inversion is checked against the large-nu Gaussian limit and
monotonicity in nu instead.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def val(env, name="a"):
    return float(np.asarray(env[name], dtype=float).ravel()[0])


class Test1488(unittest.TestCase):
    def test_gaussian_kendall_documented(self):
        env = run("a=copulaparam('Gaussian',-0.5)")
        self.assertAlmostEqual(val(env), -0.7071, places=4)
        self.assertAlmostEqual(val(env), -math.sqrt(0.5),
                               places=12)

    def test_clayton_documented_from_gaussian_tau(self):
        # Gholam: مثال مستند MathWorks؛ copulastat این‌جا
        # ماتریس Rho می‌گیرد و tau درایهٔ (1,2) است.
        env = run("t=copulastat('Gaussian',[1 0.8;0.8 1],"
                  "'type','kendall');"
                  "a=copulaparam('Clayton',t(1,2))")
        self.assertAlmostEqual(val(env), 2.8820, places=4)
        tau = 2.0 / math.pi * math.asin(0.8)
        self.assertAlmostEqual(val(env), 2.0 * tau / (1.0 - tau),
                               places=10)

    def test_gaussian_spearman_exact_and_matrix(self):
        env = run("a=copulaparam('Gaussian',0.5,"
                  "'Type','Spearman')")
        self.assertAlmostEqual(
            val(env), 2.0 * math.sin(math.pi / 12.0), places=12)
        env = run("a=copulaparam('Gaussian',"
                  "[1 0.5903344706017332;"
                  "0.5903344706017332 1])")
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float),
            [[1.0, 0.8], [0.8, 1.0]], atol=1e-12)

    def test_archimedean_kendall_closed_form(self):
        self.assertAlmostEqual(
            val(run("a=copulaparam('Clayton',0.5)")), 2.0,
            places=12)
        self.assertAlmostEqual(
            val(run("a=copulaparam('Gumbel',0.5)")), 2.0,
            places=12)
        self.assertAlmostEqual(
            val(run("a=copulaparam('Clayton',0)")), 0.0,
            places=12)
        self.assertAlmostEqual(
            val(run("a=copulaparam('Gumbel',0)")), 1.0,
            places=12)
        self.assertAlmostEqual(
            val(run("a=copulaparam('Frank',0)")), 0.0,
            places=12)

    def test_frank_kendall_round_trip_and_sign(self):
        env = run("a=copulaparam('Frank',0.4567009581601168);"
                  "b=copulaparam('Frank',-0.4567009581601168);"
                  "t=copulastat('Frank',a)")
        self.assertAlmostEqual(val(env, "a"), 5.0, places=6)
        self.assertAlmostEqual(val(env, "b"), -5.0, places=6)
        self.assertAlmostEqual(val(env, "t"),
                               0.4567009581601168, places=9)

    def test_kendall_round_trips(self):
        for family, alpha in (("Clayton", 3.0), ("Gumbel", 2.5),
                              ("Frank", -4.0)):
            env = run(
                f"t=copulastat('{family}',{alpha});"
                f"a=copulaparam('{family}',t)")
            self.assertAlmostEqual(val(env), alpha, places=7,
                                   msg=family)
        env = run("t=copulastat('Gaussian',[1 0.3;0.3 1]);"
                  "a=copulaparam('Gaussian',t(1,2))")
        self.assertAlmostEqual(val(env), 0.3, places=12)

    def test_spearman_round_trips_archimedean(self):
        for family, alpha in (("Clayton", 2.0), ("Gumbel", 2.0),
                              ("Frank", 5.0), ("Frank", -5.0)):
            env = run(
                f"s=copulastat('{family}',{alpha},"
                "'type','spearman');"
                f"a=copulaparam('{family}',s,"
                "'Type','Spearman')")
            self.assertAlmostEqual(val(env), alpha, places=5,
                                   msg=f"{family} {alpha}")

    def test_gaussian_spearman_round_trip(self):
        env = run("s=copulastat('Gaussian',[1 -0.4;-0.4 1],"
                  "'type','spearman');"
                  "a=copulaparam('Gaussian',s(1,2),"
                  "'Type','Spearman')")
        self.assertAlmostEqual(val(env), -0.4, places=12)

    def test_t_kendall_scalar_and_matrix(self):
        env = run("a=copulaparam('t',0.5,4)")
        self.assertAlmostEqual(val(env), math.sqrt(0.5),
                               places=12)
        env = run("a=copulaparam('t',"
                  "[1 0.5 -0.5;0.5 1 0;-0.5 0 1],4)")
        r = math.sqrt(0.5)
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float),
            [[1.0, r, -r], [r, 1.0, 0.0], [-r, 0.0, 1.0]],
            atol=1e-12)

    def test_t_spearman_large_nu_and_monotone_in_nu(self):
        # Gholam: حد nu بزرگ همان فرم دقیق گاوسی است و برای
        # r مثبت ثابت، nu کوچک‌تر rho بزرگ‌تری می‌خواهد.
        gauss_r = 6.0 / math.pi * math.asin(0.25)
        env = run(f"a=copulaparam('t',{gauss_r!r},1000,"
                  "'Type','Spearman')")
        self.assertAlmostEqual(val(env), 0.5, delta=2e-3)
        env = run("a=copulaparam('t',0.45,4,'Type','Spearman');"
                  "b=copulaparam('t',0.45,100,'Type','Spearman');"
                  "c=copulaparam('Gaussian',0.45,"
                  "'Type','Spearman')")
        self.assertGreater(val(env, "a"), val(env, "b"))
        self.assertGreater(val(env, "b"), val(env, "c"))

    def test_errors(self):
        for src in (
                "a=copulaparam('Clayton',-0.2)",
                "a=copulaparam('Gumbel',1)",
                "a=copulaparam('Frank',1)",
                "a=copulaparam('Gaussian',1.5)",
                "a=copulaparam('Clayton',[0.2 0.3;0.3 0.2])",
                "a=copulaparam('t',0.5)",
                "a=copulaparam('t',0.5,-3)",
                "a=copulaparam('Gaussian',0.5,4)",
                "a=copulaparam('Nope',0.5)",
                "a=copulaparam('Gaussian',0.5,'Type','Pearson')",
                "a=copulaparam('Clayton',-0.2,'Type','Spearman')",
        ):
            with self.assertRaises(Exception, msg=src):
                run(src)

    def test_registry_and_help(self):
        self.assertIn("copulaparam", mr.BUILTINS)
        env = run("h=help('copulaparam')")
        self.assertTrue(str(env["h"]))


if __name__ == "__main__":
    unittest.main()
