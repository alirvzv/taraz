#!/usr/bin/env python3
"""Guard for Plan-2 step 109: cash-flow price/yield and discount
security price (cfprice/cfyield/prdisc/discrate).

All four were undefined (wave-2 external campaign backlog), so the
documented MathWorks cash-flow workflow died at the first call
although bndprice/bndyield existed.  Witnesses are documented or
closed-form, not the implementation:

- cfprice documented example: amounts [30 40 30] on 15-Jul-2004/05/06,
  yield 0.05, settle 01-Jul-2003, Basis 0 (actual/actual) and
  semiannual compounding by default.  Expected price is recomputed
  here from calendar day counts, independently of the module.
- cfyield of that price returns 0.05; a par cash flow (5, 5, 105
  annual, CompoundingFrequency 1, Basis 3) prices to 100 at 5%.
- discrate documented example: settle 12-Jan-2000, maturity
  25-Jun-2000, face 100, price 97.74, Basis 0 gives 0.0501
  (165 actual days in leap year 2000: 0.0226/(165/366)=0.050129...).
  prdisc with that exact rate returns 97.74.
"""
import datetime
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


def act_act(d1, d2):
    """ISDA actual/actual year fraction, independent recomputation."""
    total, cur = 0.0, d1
    while cur < d2:
        nxt = min(datetime.date(cur.year + 1, 1, 1), d2)
        leap = cur.year % 4 == 0 and (cur.year % 100 != 0
                                      or cur.year % 400 == 0)
        total += (nxt - cur).days / (366 if leap else 365)
        cur = nxt
    return total


class TestCfprice(unittest.TestCase):
    def test_documented_example(self):
        e = env("p = cfprice([30 40 30], [datenum('15-Jul-2004') "
                "datenum('15-Jul-2005') datenum('15-Jul-2006')], "
                "0.05, datenum('01-Jul-2003'));")
        settle = datetime.date(2003, 7, 1)
        want = sum(cf / (1 + 0.05 / 2) ** (2 * act_act(
            settle, datetime.date(y, 7, 15)))
            for cf, y in ((30, 2004), (40, 2005), (30, 2006)))
        self.assertAlmostEqual(arr(e, "p")[0, 0], want, places=10)

    def test_par_and_basis_and_frequency(self):
        # annual compounding, actual/365: exactly 1, 2, 3 years
        e = env("p = cfprice([5 5 105], datenum('2024-01-01') + "
                "[365 730 1095], 0.05, datenum('2024-01-01'), "
                "'Basis', 3, 'CompoundingFrequency', 1);")
        self.assertAlmostEqual(arr(e, "p")[0, 0], 100.0, places=9)

    def test_multi_instrument_nan_padding(self):
        e = env("p = cfprice([5 nan 105; 5 5 105], "
                "datenum('2024-01-01') + [365 nan 1095; "
                "365 730 1095], [0.05; 0.05], "
                "datenum('2024-01-01'), 'Basis', 3, "
                "'CompoundingFrequency', 1);")
        p = arr(e, "p")
        self.assertEqual(p.shape, (2, 1))
        self.assertAlmostEqual(p[1, 0], 100.0, places=9)
        self.assertAlmostEqual(p[0, 0],
                               5 / 1.05 + 105 / 1.05 ** 3, places=9)

    def test_datetime_and_char_settle(self):
        e = env("a = cfprice([105], datetime(2024,1,1), 0.05, "
                "datetime(2023,1,1), 'Basis', 3, "
                "'CompoundingFrequency', 1);"
                "b = cfprice([105], datenum('2024-01-01'), 0.05, "
                "'01-Jan-2023', 'Basis', 3, "
                "'CompoundingFrequency', 1);")
        self.assertAlmostEqual(arr(e, "a")[0, 0], 100.0, places=9)
        self.assertAlmostEqual(arr(e, "a")[0, 0],
                               arr(e, "b")[0, 0], places=12)


class TestCfyield(unittest.TestCase):
    def test_inverse_of_documented_price(self):
        e = env("amt = [30 40 30]; dt = [datenum('15-Jul-2004') "
                "datenum('15-Jul-2005') datenum('15-Jul-2006')]; "
                "st = datenum('01-Jul-2003'); "
                "p = cfprice(amt, dt, 0.05, st); "
                "y = cfyield(amt, dt, p, st);")
        self.assertAlmostEqual(arr(e, "y")[0, 0], 0.05, places=10)

    def test_zero_yield_and_negative(self):
        e = env("y = cfyield([50 50], datenum('2024-01-01') + "
                "[365 730], 100, datenum('2024-01-01'), 'Basis', 3, "
                "'CompoundingFrequency', 1);"
                "z = cfyield([105], datenum('2024-01-01') + 365, 110, "
                "datenum('2024-01-01'), 'Basis', 3, "
                "'CompoundingFrequency', 1);")
        self.assertAlmostEqual(arr(e, "y")[0, 0], 0.0, places=10)
        self.assertAlmostEqual(arr(e, "z")[0, 0],
                               105 / 110 - 1, places=10)


class TestPrdiscDiscrate(unittest.TestCase):
    def test_documented_discrate(self):
        e = env("r = discrate(datetime(2000,1,12), "
                "datetime(2000,6,25), 100, 97.74, 0);")
        self.assertAlmostEqual(arr(e, "r")[0, 0],
                               0.0226 / (165 / 366), places=12)
        self.assertEqual(round(arr(e, "r")[0, 0], 4), 0.0501)

    def test_prdisc_inverse_and_basis(self):
        e = env("p = prdisc(datetime(2000,1,12), "
                "datetime(2000,6,25), 100, 0.0226/(165/366), 0);"
                # actual/360: 90 days at 4% on 100 -> 99 exactly
                "q = prdisc(datenum('2024-01-01'), "
                "datenum('2024-01-01') + 90, 100, 0.04, 2);"
                "r = discrate(datenum('2024-01-01'), "
                "datenum('2024-01-01') + 90, 100, 99, 2);")
        self.assertAlmostEqual(arr(e, "p")[0, 0], 97.74, places=10)
        self.assertAlmostEqual(arr(e, "q")[0, 0], 99.0, places=12)
        self.assertAlmostEqual(arr(e, "r")[0, 0], 0.04, places=12)

    def test_vector_broadcast(self):
        e = env("p = prdisc(datenum('2024-01-01'), "
                "datenum('2024-01-01') + 180, [100; 200], 0.05, 2);")
        self.assertTrue(np.allclose(arr(e, "p"),
                                    [[97.5], [195.0]]))


class TestErrors(unittest.TestCase):
    def test_named_errors(self):
        for src in (
                # shape mismatch amounts vs dates
                "p = cfprice([1 2], datenum('2025-01-01'), 0.05, "
                "datenum('2024-01-01'));",
                # yield at/below -CompoundingFrequency
                "p = cfprice([1], datenum('2025-01-01'), -2, "
                "datenum('2024-01-01'));",
                # unsupported basis named, not silently approximated
                "p = cfprice([1], datenum('2025-01-01'), 0.05, "
                "datenum('2024-01-01'), 'Basis', 9);",
                # cash flow before settle
                "p = cfprice([1], datenum('2023-01-01'), 0.05, "
                "datenum('2024-01-01'));",
                # maturity not after settle
                "p = prdisc(datenum('2024-06-01'), "
                "datenum('2024-01-01'), 100, 0.05);",
                # no yield solves a negative price for positive CFs
                "y = cfyield([105], datenum('2025-01-01'), -5, "
                "datenum('2024-01-01'));",
        ):
            with self.assertRaises(EvalError, msg=src):
                env(src)


if __name__ == "__main__":
    unittest.main()
