#!/usr/bin/env python3
"""Guard: Financial Toolbox cash-flow surface (wave 2).

Documented pvvar/irr, amortize/payper and bndprice workflows
died on undefined functions. Witnesses are the MathWorks
documented numbers plus annuity round-trips.
"""
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


def scalar(src, var="x"):
    return float(np.asarray(env(src)[var], dtype=float).ravel()[0])


class TestFinance(unittest.TestCase):
    def test_pvvar_irr_documented(self):
        self.assertAlmostEqual(
            scalar("x = pvvar([-10000 2000 1500 3000 3800 "
                   "5000], 0.08);"),
            1715.3862311603223, places=6)
        self.assertAlmostEqual(
            scalar("x = irr([-10000 2000 1500 3000 3800 "
                   "5000]);"),
            0.1323294155027609, places=9)

    def test_amortize_payper_documented(self):
        e = env("[P, I, B, Payment] = amortize(0.12/12, 360, "
                "100000);")
        self.assertAlmostEqual(
            float(np.asarray(e["Payment"]).ravel()[0]),
            1028.6125969255042, places=6)
        self.assertAlmostEqual(
            float(np.asarray(e["I"]).ravel()[0]), 1000.0,
            places=9)
        self.assertAlmostEqual(
            float(np.asarray(e["B"]).ravel()[-1]), 0.0, places=6)
        self.assertAlmostEqual(
            scalar("x = payper(0.1175/12, 36, 9000, 0, 0);"),
            297.8552832198899, places=6)

    def test_bndprice_coupon_date(self):
        e = env("[Price, Accrued] = bndprice(0.04, 0.05, "
                "'15-Jun-1997', '15-Jun-2002', 2, 0);")
        self.assertAlmostEqual(
            float(np.asarray(e["Price"]).ravel()[0]),
            104.49129250312109, places=6)
        self.assertEqual(
            float(np.asarray(e["Accrued"]).ravel()[0]), 0.0)
        self.assertAlmostEqual(
            scalar("x = bndyield(104.49129250312109, 0.05, "
                   "'15-Jun-1997', '15-Jun-2002', 2, 0);"),
            0.04, places=9)

    def test_annuity_roundtrips(self):
        self.assertAlmostEqual(
            scalar("x = pvfix(0.01, 360, "
                   "payper(0.01, 360, 100000));"),
            100000.0, places=6)
        self.assertAlmostEqual(
            scalar("x = annurate(36, payper(0.01, 36, 9000), "
                   "9000);"),
            0.01, places=9)
        self.assertAlmostEqual(
            scalar("x = annuterm(0.01, payper(0.01, 36, 9000), "
                   "9000);"),
            36.0, places=9)
        self.assertAlmostEqual(
            scalar("x = nomrr(effrr(0.12, 12), 12);"), 0.12,
            places=12)

    def test_depreciation(self):
        self.assertEqual(
            scalar("x = depstln(10000, 1000, 5);"), 1800.0)
        e = env("d = depsoyd(10000, 1000, 5);")
        self.assertAlmostEqual(
            float(np.sum(np.asarray(e["d"], dtype=float))),
            9000.0, places=9)
        e = env("d = depfixdb(10000, 1000, 5);")
        self.assertAlmostEqual(
            float(np.sum(np.asarray(e["d"], dtype=float))),
            9000.0, places=6)


if __name__ == "__main__":
    unittest.main()
