#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1336 guard: closing the three remaining Financial
vertical names (cfspread, cfbyzero, emaxdrawdown).

Oracles: hand-computed discounting on flat/interpolated zero
curves, the documented MathWorks cfspread worked example
(reproduced within 6 bp; see notes/financial/
vertical1336-fa.md), the exact zero-drift expected maximum
drawdown sigma*sqrt(pi*T/2), and the documented large-negative
-drift asymptote.  Octave is absent on this VM.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


FLAT = ("rs=intenvset('Rates',0.05,'StartDates',"
        "datenum(2000,1,1),'EndDates',datenum(2002,1,1)); ")


class TestCfbyzero(unittest.TestCase):
    def test_presence(self):
        for name in ("cfbyzero", "cfspread", "emaxdrawdown"):
            self.assertIn(name, mr.BUILTINS)

    def test_flat_curve_from_intenvset(self):
        # Semiannual compounding (intenvset default), cash flows
        # exactly 1 and 2 years out on actual/actual.
        np.testing.assert_allclose(
            run(FLAT + "y=cfbyzero(rs,[5 105],"
                "[datenum(2001,1,1) datenum(2002,1,1)],"
                "datenum(2000,1,1));").ravel(),
            [5 / 1.025 ** 2 + 105 / 1.025 ** 4], rtol=1e-12)

    def test_linear_disc_interpolation(self):
        # Annual compounding, 30/360: nodes at t=1 (2%) and t=2
        # (3%); a cash flow at t=1.5 discounts at the average of
        # the node discount factors.
        src = ("rs=struct('FinObj','RateSpec','Rates',[0.02;0.03],"
               "'EndDates',[datenum(2001,1,1);datenum(2002,1,1)],"
               "'Compounding',1,'Basis',1,"
               "'ValuationDate',datenum(2000,1,1),"
               "'StartDates',datenum(2000,1,1)); "
               "y=cfbyzero(rs,100,datenum(2001,7,1),"
               "datenum(2000,1,1),1);")
        np.testing.assert_allclose(
            run(src).ravel(),
            [100 * (1 / 1.02 + 1 / 1.03 ** 2) / 2], rtol=1e-12)

    def test_nan_padding_and_multiple_curves(self):
        # Documented cfbyzero example shape: NaN-padded rows.
        # Two flat annual curves (5% and 10%) as Rates columns.
        src = ("rs=struct('FinObj','RateSpec',"
               "'Rates',[0.05 0.10;0.05 0.10],"
               "'EndDates',[datenum(2001,1,1);datenum(2002,1,1)],"
               "'Compounding',1,'Basis',0,"
               "'ValuationDate',datenum(2000,1,1)); "
               "y=cfbyzero(rs,[5 NaN 105;5 0 105],"
               "[datenum(2001,1,1) NaN datenum(2002,1,1);"
               "datenum(2001,1,1) datenum(2001,7,1) "
               "datenum(2002,1,1)],datenum(2000,1,1));")
        got = run(src)
        self.assertEqual(got.shape, (2, 2))
        np.testing.assert_allclose(
            got[:, 0], [5 / 1.05 + 105 / 1.05 ** 2] * 2,
            rtol=1e-12)
        np.testing.assert_allclose(
            got[:, 1], [5 / 1.10 + 105 / 1.10 ** 2] * 2,
            rtol=1e-12)

    def test_empty_struct_errors(self):
        with self.assertRaises(Exception):
            run("y=cfbyzero(struct(),[5 105],"
                "[datenum(2001,1,1) datenum(2002,1,1)],"
                "datenum(2000,1,1));")


class TestCfspread(unittest.TestCase):
    def test_flat_curve_spread(self):
        # Zero rate 2% semiannual; price set at 2%+3% semiannual
        # must return a 300 bp spread.
        src = ("rs=struct('FinObj','RateSpec','Rates',0.02,"
               "'EndDates',datenum(2002,1,1),'Compounding',2,"
               "'Basis',0,'ValuationDate',datenum(2000,1,1)); "
               "y=cfspread(rs,105/1.025^4,105,"
               "datenum(2002,1,1),datenum(2000,1,1));")
        np.testing.assert_allclose(run(src).ravel(), [300.0],
                                   atol=1e-6)

    def test_zero_spread_at_curve_price(self):
        src = (FLAT + "p=cfbyzero(rs,[5 105],"
               "[datenum(2001,1,1) datenum(2002,1,1)],"
               "datenum(2000,1,1)); "
               "y=cfspread(rs,p,[5 105],"
               "[datenum(2001,1,1) datenum(2002,1,1)],"
               "datenum(2000,1,1));")
        np.testing.assert_allclose(run(src).ravel(), [0.0],
                                   atol=1e-6)

    def test_documented_example(self):
        # MathWorks cfspread worked example: published spreads
        # [-8795.6; -4077.4; -3707.3] bp.  Reproduced within
        # 6 bp with actual/actual times and linear discount
        # interpolation (residual documented in the step note).
        src = ("rs=struct('FinObj','RateSpec',"
               "'Rates',[.0089;.0096;.0107;.0130;.0166;.0248;"
               ".0306;.0356;.0454],"
               "'EndDates',[datenum(2003,10,1);datenum(2004,1,1);"
               "datenum(2004,7,1);datenum(2005,7,1);"
               "datenum(2006,7,1);datenum(2008,7,1);"
               "datenum(2010,7,1);datenum(2013,7,1);"
               "datenum(2023,7,1)],'Compounding',2,'Basis',0,"
               "'ValuationDate',datenum(2003,7,1),"
               "'StartDates',datenum(2003,7,1)); "
               "y=cfspread(rs,98,[30;40;30],"
               "[datenum(2004,7,15);datenum(2005,7,15);"
               "datenum(2006,7,15)],datenum(2003,7,1));")
        np.testing.assert_allclose(
            run(src).ravel(), [-8795.6, -4077.4, -3707.3],
            atol=6.0)

    def test_empty_struct_errors(self):
        with self.assertRaises(Exception):
            run("y=cfspread(struct(),98,[30;40;30],"
                "[datenum(2004,7,15);datenum(2005,7,15);"
                "datenum(2006,7,15)],datenum(2003,7,1));")


class TestEmaxdrawdown(unittest.TestCase):
    def test_zero_drift_exact(self):
        np.testing.assert_allclose(
            run("y=emaxdrawdown(0,0.02,250);").ravel(),
            [0.02 * math.sqrt(math.pi * 250 / 2)], rtol=1e-12)

    def test_positive_drift_value(self):
        # Eigenfunction-series value, cross-checked against
        # Monte Carlo in the step note.
        np.testing.assert_allclose(
            run("y=emaxdrawdown(0.001,0.02,250);").ravel(),
            [0.31013637], atol=1e-7)

    def test_negative_drift_asymptote(self):
        # delta = -0.01*sqrt(100)/0.02 = -5, so the documented
        # asymptote |delta|+1/|delta| applies:
        # E = 0.02*sqrt(100)*(5+1/5) = 1.04.
        np.testing.assert_allclose(
            run("y=emaxdrawdown(-0.01,0.02,100);").ravel(),
            [1.04], rtol=1e-12)

    def test_vector_t_and_monotonicity(self):
        got = run("y=emaxdrawdown(0.001,0.02,[100 250 500]);")
        self.assertEqual(got.shape, (1, 3))
        self.assertTrue(np.all(np.diff(got.ravel()) > 0))
        # Higher drift, smaller expected drawdown.
        lo = run("y=emaxdrawdown(-0.001,0.02,250);").ravel()[0]
        hi = run("y=emaxdrawdown(0.002,0.02,250);").ravel()[0]
        mid = run("y=emaxdrawdown(0.001,0.02,250);").ravel()[0]
        self.assertGreater(lo, mid)
        self.assertGreater(mid, hi)

    def test_degenerate(self):
        np.testing.assert_allclose(
            run("y=emaxdrawdown(0.01,0,100);").ravel(), [0.0])
        np.testing.assert_allclose(
            run("y=emaxdrawdown(-0.01,0,100);").ravel(), [1.0])
        np.testing.assert_allclose(
            run("y=emaxdrawdown(0.01,0.02,0);").ravel(), [0.0])

    def test_errors(self):
        with self.assertRaises(Exception):
            run("y=emaxdrawdown(0.001,-0.02,250);")
        with self.assertRaises(Exception):
            run("y=emaxdrawdown(0.001,0.02,-5);")


if __name__ == "__main__":
    unittest.main()
