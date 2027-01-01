#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1516 guard: documented S = capability(x, specs) struct
form (MathWorks R2026b, replacing capafit), beside the older
Taraz IE form capability(data, LSL, USL) which must not break.

Oracles are hand-computed from x = [1 2 3 4 5] (mu = 3,
sigma = sqrt(2.5)), independent of the implementation:
asymmetric specs [0 5] separates Cpl from Cpu; symmetric
specs [0 6] is the step-1478 capafit data.  CpCI is the
chi-square interval on df = 4, CpkCI the Bissell interval.
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def fields(env, name="S"):
    s = env[name]
    return s.fields, s.data[0][0]


class Test1516(unittest.TestCase):
    def test_asymmetric_oracle(self):
        # غلام: اوراکل دستی نامتقارن؛ Cpl و Cpu جدا می‌شوند.
        env = run("S = capability([1 2 3 4 5], [0 5]);")
        names, d = fields(env)
        self.assertEqual(names, ["P", "Pl", "Pu", "Cp", "CpCI",
                                 "Cpl", "CplCI", "Cpu", "CpuCI",
                                 "Cpk", "CpkCI", "Distribution",
                                 "mu", "sigma"])
        self.assertAlmostEqual(float(d["mu"][0, 0]), 3.0, places=12)
        self.assertAlmostEqual(float(d["sigma"][0, 0]),
                               1.5811388300841898, places=12)
        self.assertAlmostEqual(float(d["Cp"][0, 0]),
                               0.5270462766947299, places=12)
        self.assertAlmostEqual(float(d["Cpl"][0, 0]),
                               0.6324555320336759, places=12)
        self.assertAlmostEqual(float(d["Cpu"][0, 0]),
                               0.4216370213557839, places=12)
        self.assertAlmostEqual(float(d["Cpk"][0, 0]),
                               0.4216370213557839, places=12)
        self.assertAlmostEqual(float(d["Pl"][0, 0]),
                               0.0288897855617987, places=12)
        self.assertAlmostEqual(float(d["Pu"][0, 0]),
                               0.102951605366034, places=12)
        self.assertAlmostEqual(float(d["P"][0, 0]),
                               0.868158609072167, places=12)
        total = float(d["P"][0, 0]) + float(d["Pl"][0, 0]) \
            + float(d["Pu"][0, 0])
        self.assertAlmostEqual(total, 1.0, places=12)
        self.assertEqual(d["CpCI"].shape, (2, 1))
        np.testing.assert_allclose(
            d["CpCI"].ravel(),
            [0.18341258837809005, 0.8796813967867143],
            rtol=1e-9, atol=1e-12)
        self.assertEqual(d["Distribution"], "Normal")

    def test_symmetric_oracle(self):
        # غلام: همان دادهٔ گارد ۱۴۷۸؛ Cp=Cpl=Cpu=Cpk و CIها.
        env = run("S = capability([1 2 3 4 5], [0 6]);")
        _, d = fields(env)
        for key in ("Cp", "Cpl", "Cpu", "Cpk"):
            self.assertAlmostEqual(float(d[key][0, 0]),
                                   0.6324555320336759, places=12)
        self.assertAlmostEqual(float(d["P"][0, 0]),
                               0.942220428876403, places=12)
        np.testing.assert_allclose(
            d["CpCI"].ravel(),
            [0.220095106053708, 1.05561767614406],
            rtol=1e-9, atol=1e-12)
        np.testing.assert_allclose(
            d["CpkCI"].ravel(),
            [0.105731038008871, 1.15918002605848],
            rtol=1e-9, atol=1e-12)

    def test_one_sided_and_nan(self):
        # غلام: سمت باز با -Inf و NaN کنار گذاشته می‌شود.
        env = run("S = capability([1 2 NaN 3 4 5], [-Inf 6]);")
        _, d = fields(env)
        self.assertEqual(float(d["Pl"][0, 0]), 0.0)
        self.assertAlmostEqual(float(d["P"][0, 0]),
                               0.971110214438201, places=12)
        self.assertAlmostEqual(float(d["Cpk"][0, 0]),
                               0.6324555320336759, places=12)
        self.assertTrue(np.isinf(float(d["Cp"][0, 0])))
        self.assertTrue(np.isinf(float(d["Cpl"][0, 0])))

    def test_column_data_and_dot_access(self):
        env = run("S = capability([1;2;3;4;5], [0 6]); "
                  "c = S.Cpk; t = S.Distribution;")
        self.assertAlmostEqual(float(env["c"][0, 0]),
                               0.6324555320336759, places=12)
        self.assertEqual(env["t"], "Normal")

    def test_errors(self):
        for src in ("S = capability([1 2 3], [6 0]);",
                    "S = capability([1 2 3], [0 1 2]);",
                    "S = capability([1], [0 6]);",
                    "S = capability([2 2 2], [0 6]);",
                    "S = capability([1 2 3], [-Inf Inf]);",
                    "S = capability([1 2; 3 4], [0 6]);"):
            with self.assertRaises(Exception, msg=src):
                run(src)

    def test_legacy_three_input_form_unchanged(self):
        # غلام: فرم سه‌ورودی زیرگروهی نباید بشکند.
        env = run("[idx, mu, sw, so] = "
                  "capability([8 9 10 11 12], 4, 16);")
        self.assertEqual(env["idx"].shape[1], 4)
        self.assertAlmostEqual(float(env["mu"][0, 0]), 10.0,
                               places=12)
        env = run("idx = capability([8 9 10 11 12], [], 16);")
        self.assertTrue(np.isnan(float(env["idx"][0, 0])))


if __name__ == "__main__":
    unittest.main()
