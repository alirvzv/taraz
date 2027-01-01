#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1475 guard: johnsrnd (Johnson system, quantile-based).

Oracles independent of the implementation path: quantiles are
built here from known Johnson parameters through the transform
definitions (z = gamma + delta*log(f((x-xi)/lambda))) and the
fit must return the same type and, where identifiable, the
same coefs; the documented MathWorks example quantiles
[13 18 27.2 36] must classify SB with samples inside the
fitted bounds; empirical quantiles of a large seeded sample
must land back on the input quantiles.
"""
import math
import unittest

import numpy as np

import mr

Z = np.array([-1.5, -0.5, 0.5, 1.5])


def run(src):
    return mr.run_source(src).env


def fmt(v):
    return "[" + " ".join(repr(float(t)) for t in v) + "]"


def quantiles_of(typ, gamma, delta, xi, lam, z=Z):
    w = (z - gamma) / delta
    if typ == "SL":
        u = np.exp(w)
    elif typ == "SU":
        u = np.sinh(w)
    elif typ == "SB":
        u = 1.0 / (1.0 + np.exp(-w))
    else:
        u = w
    return xi + lam * u


class Test1475(unittest.TestCase):
    def fit(self, x, extra=""):
        env = run(f"[r,t,c]=johnsrnd({fmt(x)},2,1{extra})")
        return env["t"], np.asarray(env["c"], dtype=float).ravel()

    def test_documented_example_is_sb_bounded(self):
        env = run("rng(7); [r,t,c]=johnsrnd([13 18 27.2 36],"
                  "20000,1)")
        self.assertEqual(env["t"], "SB")
        gamma, delta, xi, lam = np.asarray(
            env["c"], dtype=float).ravel()
        r = np.asarray(env["r"], dtype=float).ravel()
        self.assertTrue(np.all(r > xi))
        self.assertTrue(np.all(r < xi + lam))
        # Gholam: کوانتایل تجربی نمونه باید روی ورودی برگردد
        from scipy.stats import norm
        emp = np.quantile(r, norm.cdf(Z))
        self.assertTrue(np.allclose(
            emp, [13, 18, 27.2, 36], atol=0.6),
            f"empirical {emp}")

    def test_recovers_su_and_sb_parameters(self):
        for typ, par in (("SU", (0.4, 0.8, 5.0, 3.0)),
                         ("SU", (-1.2, 1.7, -2.0, 0.5)),
                         ("SB", (-0.5, 0.7, -2.0, 10.0)),
                         ("SB", (1.1, 2.3, 0.0, 1.0))):
            x = quantiles_of(typ, *par)
            got_typ, coefs = self.fit(x)
            self.assertEqual(got_typ, typ)
            self.assertTrue(np.allclose(coefs, par, atol=1e-7),
                            f"{typ} {par}: got {coefs}")

    def test_sl_and_sn_boundaries(self):
        # Gholam: SL مثبت و بازتابی؛ lambda روی ±۱ و بقیه دقیق
        x = quantiles_of("SL", -0.42857142857142855,
                         1.4285714285714286, 2.0, 1.0)
        typ, coefs = self.fit(x)
        self.assertEqual(typ, "SL")
        self.assertTrue(np.allclose(
            quantiles_of("SL", *coefs), x, atol=1e-10))
        self.assertEqual(coefs[3], 1.0)
        x = quantiles_of("SL", 0.0, -1.4285714285714286,
                         10.0, -1.0)
        typ, coefs = self.fit(x)
        self.assertEqual(typ, "SL")
        self.assertEqual(coefs[3], -1.0)
        self.assertTrue(np.allclose(
            quantiles_of("SL", *coefs), x, atol=1e-10))
        typ, coefs = self.fit(3.0 + 2.0 * Z)
        self.assertEqual(typ, "SN")
        self.assertTrue(np.allclose(coefs, [0, 1, 3, 2],
                                    atol=1e-12))

    def test_two_row_form_and_sizes(self):
        # Gholam: صورت ۲×۴ با zهای غیرپیش‌فرض هم‌فاصله
        z = np.array([-0.5, 0.25, 1.0, 1.75])
        x = quantiles_of("SU", 0.4, 0.8, 5.0, 3.0, z)
        env = run("[r,t,c]=johnsrnd(["
                  + " ".join(repr(float(v)) for v in z)
                  + "; " + " ".join(repr(float(v)) for v in x)
                  + "],3,2)")
        self.assertEqual(env["t"], "SU")
        self.assertEqual(np.asarray(env["r"]).shape, (3, 2))
        self.assertTrue(np.allclose(
            np.asarray(env["c"], dtype=float).ravel(),
            [0.4, 0.8, 5.0, 3.0], atol=1e-7))
        env = run("r=johnsrnd([13 18 27.2 36])")
        self.assertEqual(np.asarray(env["r"]).shape, (1, 1))
        env = run("r=johnsrnd([13 18 27.2 36],[2 3])")
        self.assertEqual(np.asarray(env["r"]).shape, (2, 3))
        env = run("r=johnsrnd([13 18 27.2 36],4)")
        self.assertEqual(np.asarray(env["r"]).shape, (4, 4))

    def test_errors(self):
        for src in ("r=johnsrnd([1 2 3],2,1)",
                    "r=johnsrnd([1 3 2 4],2,1)",
                    "r=johnsrnd([0 1 2; 1 2 3 4],2,1)",
                    "r=johnsrnd([-2 -0.5 0.5 1.5; 1 2 3 4],2,1)",
                    "r=johnsrnd([1 2 3 nan],2,1)",
                    "r=johnsrnd([1 2 3 4],-1,2)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
