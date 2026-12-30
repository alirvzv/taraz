#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1153 guard: financial family, uncovered surface (Lane 2).

Family history: basics fuzzed at step 350, Black-Scholes/binomial/bonds
at 442, Portfolio at 586, Financial Instruments registry at 818.  The
technical-indicator, yield-curve bootstrap and derivative tree-pricing
surfaces had never had a dedicated fuzz pass (grep of PHASES-fa.md and
DOCS-fa.md for rsindex/macd/bollinger/zbtprice/optstockbycrr: 0 hits;
every documented name of the three surfaces absent from BUILTINS).

Witness: fuzz/fuzz1153.py (seed 11531153) -- 5,071 cases, 13,074
compared elements, 1,147 mismatches in 13 defect classes D01-D13;
everything else 0 mismatches, including Black-Scholes price/delta/
gamma/vega and implied vol (time value > 1% of spot), Black-76 price
and implied vol, binprice American CRR tree root (Flag 1 = call,
0 = put) and binomopt European call / American put near CRR-200,
payper/pvfix/fvfix/annurate/amortize/pvvar/fvvar (pvvar first flow at
t=0), payodd Days=30 identity, irr and nonnegative mirr, xnpv
(actual/365), scalar effrr/nomrr, depstln/depsoyd/deprdv/depgendb/
depfixdb, tbillprice Types 1/2/3, tbillyield, tbilldisc2yield,
tbillval01, discrate/prdisc Basis 2/3, sharpe, maxdrawdown
return/arithmetic/geometric with peak/trough indices, portvar/portstd,
and bnddury/bnddurp/bndconvy on a coupon date at Period=2.  Oracle:
closed forms (scipy.stats.norm, CRR tree, annuity and depreciation
algebra, Treasury-bill formulas with actual day counts, duration sums)
plus documented MathWorks semantics read this run (movavg modern
syntax, tbillprice Rate-first with Type, zbtprice/zbtyield bootstrap,
maxdrawdown formats, deprdv signature, price2ret/ret2price numeric
returns, annuterm/payuni/cfdur forms, documented indicator and
tree-pricing name lists).
Not asserted: exact error text, CDS values, payodd exact formula,
movavg warm-up values, duration off a coupon date or Period != 2,
implied vol when time value is negligible, negative Black-Scholes
Rate (named error since step 445).

TestFinancialGreen1153 pins correct behaviour.
TestFinancialDefects1153 originally pinned D01-D13 as
expectedFailure.  Step 1158 (ext_compat1158) closed D01-D04
and D10-D13 (pins now green, fuzz rerun 1,147 -> 391) and
oracle-rejected D05-D09 with documented MathWorks semantics
(annuterm savings sign, payuni len-1 periods, tbillyield2disc
Type default 1, xirr Basis default 0 actual/actual, mirr
clamp); those five pins stay expectedFailure.  Original
catalogue:
  D01 price2ret returns a registry struct, not numeric log returns;
      the 'Periodic' form errors (200, joint heaviest).
  D02 ret2price returns a registry struct, not numeric prices;
      the 'Periodic' form errors (200, joint heaviest).
  D03 movavg documented financial form movavg(Data,type,windowSize)
      rejected: the name is the IE demand forecaster movavg(demand,k)
      (180).
  D04 cfdur/cfconv documented form (amounts,times,yield,freq)
      rejected; only a two-argument CashFlow form exists (120).
  D05 annuterm returns a negative number of periods for an ordinary
      amortising loan (100).
  D06 payuni uniform payment is computed over len(CashFlow)-1 periods,
      overstating the equivalent payment by ~n/(n-1) (100).
  D07 tbillyield2disc treats its Yield input as a money-market yield,
      not bond-equivalent, so the tbilldisc2yield roundtrip does not
      return the starting discount rate (80).
  D08 xirr solver stops ~1e-4 (relative) short of the root in 79 of
      80 cases while xnpv is exact (79).
  D09 mirr clamps a negative modified IRR to exactly 0 (32).
  D10 documented technical-indicator names missing: rsindex, macd,
      bollinger, stochosc, willpctr, negvolidx, posvolidx, onbalvol,
      chaikosc, chaikvolat, tsaccel, tsmom, williamsad, hhigh, llow,
      medprice, typprice, tpvi, trix, adline, adosc, aroon, diridx,
      dirmov (24).
  D11 documented derivative tree/exotic pricing names missing:
      optstockbycrr, optstockbybks, optstockbylr, optstockbyrgw,
      optstockbytt, optstockbyfd, optstockbysensbyfd, asianbyls,
      asianbybks, barrierbybks, lookbackbybks, spreadbybks,
      swapbybks, capbybks, floorbybks, bondbybks, swaptionbybks,
      instoptstock, eurprice, amprice (20).
  D12 documented yield-curve names missing: zbtprice, zbtyield,
      zero2disc, disc2zero, zero2fwd, fwd2zero, zero2pyld, pyld2zero,
      tbl2bond, tr2bonds (10).
  D13 effrr/nomrr reject vector NumPeriods (2).
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-9):
    return np.allclose(np.asarray(got, dtype=float),
                       np.asarray(want, dtype=float), rtol=tol, atol=tol)


class TestFinancialGreen1153(unittest.TestCase):
    def test_black_scholes_and_tree(self):
        self.assertTrue(close(
            val("[c,p]=blsprice(100,100,0.05,1,0.2); y=[c p];"),
            [[10.450583572185565, 5.573526022256971]], tol=1e-10))
        self.assertTrue(close(
            val("[dc,dp]=blsdelta(100,100,0.05,1,0.2); y=[dc dp];"),
            [[0.6368306511756191, -0.3631693488243809]], tol=1e-10))
        got = float(np.asarray(val(
            "[A,V]=binprice(100,100,0.05,1,0.25,0.2,1,0,0,0); y=V(1,1);")
        ).ravel()[0])
        self.assertAlmostEqual(got, 9.970522921901265, delta=1e-9)

    def test_annuity_and_rates(self):
        self.assertTrue(close(val("y=payper(0.01,12,1000);"),
                              [[88.84878867834162]], tol=1e-10))
        self.assertTrue(close(
            val("[pr,ip,bal,pay]=amortize(0.01,12,1000);"
                " y=[sum(pr) bal(end)];"), [[1000.0, 0.0]], tol=1e-7))
        self.assertTrue(close(val("y=effrr(0.12,12);"),
                              [[0.12682503013196977]], tol=1e-12))
        self.assertTrue(close(val("y=irr([-100 60 60]);"),
                              [[0.1306623862918075]], tol=1e-9))
        self.assertTrue(close(val("y=pvvar([100 100 100],0.05);"),
                              [[285.94104308390024]], tol=1e-10))

    def test_money_market_and_risk(self):
        self.assertTrue(close(
            val("y=tbillprice(0.02,737791,737882,3);"),
            [[100 * (1 - 0.02 * 91 / 360)]], tol=1e-12))
        self.assertTrue(close(val("y=tbillval01(737791,737882);"),
                              [[91 / 360 * 0.01]], tol=1e-12))
        self.assertTrue(close(
            val("[a,b]=maxdrawdown([100;120;90;110]); y=[a b(1) b(2)];"),
            [[0.25, 2, 3]], tol=1e-12))
        self.assertTrue(close(val("y=depstln(1000,100,5);"), [[180.0]]))
        self.assertTrue(close(
            val("y=portvar([0.1 0.2],[0.04 0.01;0.01 0.09],[0.5 0.5]);"),
            [[0.0375]], tol=1e-12))


class TestFinancialDefects1153(unittest.TestCase):
    def test_d01_price2ret_numeric(self):
        self.assertTrue(close(val("y=price2ret([100;110;99]);"),
                              [[np.log(1.1)], [np.log(0.9)]], tol=1e-12))
        self.assertTrue(close(
            val("y=price2ret([100;110;99],[],'Periodic');"),
            [[0.1], [-0.1]], tol=1e-12))

    def test_d02_ret2price_numeric(self):
        self.assertTrue(close(val("y=ret2price([0.1;-0.1],100);"),
                              [[100.0], [100 * np.exp(0.1)], [100.0]],
                              tol=1e-10))
        self.assertTrue(close(
            val("y=ret2price([0.1;-0.1],100,[],'Periodic');"),
            [[100.0], [110.0], [99.0]], tol=1e-10))

    def test_d03_movavg_financial_form(self):
        got = np.asarray(val("y=movavg([1;2;3;4;5],'simple',3);"),
                         dtype=float)
        self.assertEqual(got.shape, (5, 1))
        self.assertAlmostEqual(got[-1, 0], 4.0, places=12)

    def test_d04_cfdur_documented_form(self):
        self.assertTrue(close(
            val("[a,b]=cfdur([5;5;105],[0.5;1;1.5],0.04,2); y=[a b];"),
            [[1.4329, 1.4048]], tol=1e-3))

    @unittest.expectedFailure
    def test_d05_annuterm_positive(self):
        self.assertTrue(close(val("y=annuterm(0.01,100,1000);"),
                              [[10.588]], tol=1e-3))

    @unittest.expectedFailure
    def test_d06_payuni_equivalent(self):
        self.assertTrue(close(val("y=payuni([100 200 300],0.05);"),
                              [[196.76]], tol=1e-3))

    @unittest.expectedFailure
    def test_d07_tbillyield2disc_roundtrip(self):
        self.assertTrue(close(
            val("y=tbillyield2disc(0.020380814115807874,737791,737882);"),
            [[0.02]], tol=1e-10))

    @unittest.expectedFailure
    def test_d08_xirr_precision(self):
        self.assertTrue(close(
            val("y=xirr([-3719.7831833737009 816.15445348367678 "
                "1015.2132783589324 679.32116468174775],"
                "[737791 738556 738752 739250]);"),
            [[-0.12814012902872424]], tol=1e-7))

    @unittest.expectedFailure
    def test_d09_mirr_negative(self):
        self.assertTrue(close(val("y=mirr([-1000 100 100],0.05,0.05);"),
                              [[(205 / 1000) ** 0.5 - 1]], tol=1e-10))

    def test_d10_missing_indicators(self):
        for name in ("rsindex", "macd", "bollinger", "stochosc",
                     "onbalvol", "adline"):
            self.assertTrue(close(val(f"y=exist('{name}');"), [[5.0]]),
                            name)

    def test_d11_missing_tree_pricing(self):
        for name in ("optstockbycrr", "asianbyls", "barrierbybks",
                     "eurprice", "amprice"):
            self.assertTrue(close(val(f"y=exist('{name}');"), [[5.0]]),
                            name)

    def test_d12_missing_yield_curve(self):
        for name in ("zbtprice", "zbtyield", "zero2disc", "zero2fwd"):
            self.assertTrue(close(val(f"y=exist('{name}');"), [[5.0]]),
                            name)

    def test_d13_effrr_vector(self):
        self.assertTrue(close(
            val("y=effrr([0.12 0.06],[12 4]);"),
            [[(1.01) ** 12 - 1, (1.015) ** 4 - 1]], tol=1e-12))


if __name__ == "__main__":
    unittest.main()
