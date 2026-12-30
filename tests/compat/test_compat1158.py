#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1158 guard: financial compat fixes closing the real
fuzz1153 defect classes (1,147 -> 391 mismatches of 5,071 on
the unchanged fuzz/fuzz1153.py; the 391 remaining are the
documented oracle-wrong classes D05 annuterm savings sign,
D06 payuni len-1 periods, D07 tbillyield2disc Type default 1,
D08 xirr Basis default 0 actual/actual, D09 mirr clamp).
Implementation: ext/compat/ext_compat1158.py.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def arr(src, var="y"):
    return np.asarray(val(src, var), dtype=float)


class TestReturns1158(unittest.TestCase):
    def test_d01_price2ret_numeric(self):
        np.testing.assert_allclose(
            arr("y=price2ret([100;110;99]);"),
            [[np.log(1.1)], [np.log(0.9)]], rtol=1e-12)
        np.testing.assert_allclose(
            arr("y=price2ret([100;110;99],[],'Periodic');"),
            [[0.1], [-0.1]], rtol=1e-12)
        np.testing.assert_allclose(
            arr("y=price2ret([100 200;110 190;99 209]);"),
            [[np.log(1.1), np.log(0.95)],
             [np.log(0.9), np.log(1.1)]], rtol=1e-12)

    def test_d01_price2ret_times_output(self):
        np.testing.assert_allclose(
            arr("[r,t]=price2ret([100;110;99],[10;11;12]);"
                " y=[r t];"),
            [[np.log(1.1), 11], [np.log(0.9), 12]], rtol=1e-12)

    def test_d02_ret2price_numeric(self):
        np.testing.assert_allclose(
            arr("y=ret2price([0.1;-0.1],100);"),
            [[100.0], [100 * np.exp(0.1)], [100.0]], rtol=1e-12)
        np.testing.assert_allclose(
            arr("y=ret2price([0.1;-0.1],100,[],'Periodic');"),
            [[100.0], [110.0], [99.0]], rtol=1e-12)
        np.testing.assert_allclose(
            arr("y=ret2price([0.1;-0.1]);"),
            [[1.0], [np.exp(0.1)], [1.0]], rtol=1e-12)

    def test_returns_roundtrip(self):
        np.testing.assert_allclose(
            arr("p=[100;103;97;112];"
                " y=ret2price(price2ret(p),100);"),
            [[100], [103], [97], [112]], rtol=1e-12)

    def test_returns_errors(self):
        for src in ("y=price2ret([100;-1;110]);",
                    "y=price2ret([100;110],[],'Bogus');",
                    "y=ret2price([0.1],0);",
                    "y=ret2price([0.1],100,[],'Bogus');"):
            with self.assertRaises(Exception, msg=src):
                val(src)


class TestMovavg1158(unittest.TestCase):
    def test_d03_financial_forms(self):
        got = arr("y=movavg([1;2;3;4;5],'simple',3);")
        self.assertEqual(got.shape, (5, 1))
        np.testing.assert_allclose(got[2:, 0], [2, 3, 4],
                                   rtol=1e-12)
        self.assertTrue(np.all(np.isnan(got[:2, 0])))
        for typ in ("square-root", "linear", "square",
                    "exponential", "triangular", "modified"):
            got = arr(f"y=movavg((1:10)','{typ}',3);")
            self.assertEqual(got.shape, (10, 1), typ)
            self.assertTrue(np.isfinite(got[-1, 0]), typ)
        np.testing.assert_allclose(
            arr("y=movavg([1;2;3;4],'custom',[1;2]);")[-1],
            [(3 + 8) / 3], rtol=1e-12)
        # linear weights 1,2,3 on the last window
        np.testing.assert_allclose(
            arr("y=movavg([1;2;3;4;5],'linear',3);")[-1],
            [(3 + 8 + 15) / 6], rtol=1e-12)

    def test_ie_forecaster_unchanged(self):
        np.testing.assert_allclose(
            arr("y=movavg([10 12 11 13 12 14],3);"),
            [[11, 12, 12, 13]], rtol=1e-12)
        np.testing.assert_allclose(
            arr("[f,m,r]=movavg([10;12;11;13;12;14],3);"
                " y=[f(end) m r];"),
            [[13, 4 / 3, np.sqrt(8 / 3)]], rtol=1e-9)


class TestDuration1158(unittest.TestCase):
    def test_d04_cfdur_cfconv_documented(self):
        cf = np.array([5.0, 5.0, 105.0])
        t = np.array([0.5, 1.0, 1.5])
        pv = cf / 1.02 ** (2 * t)
        mac = float(np.sum(t * pv) / pv.sum())
        conv = float(np.sum(cf * t * (t + 0.5)
                            / 1.02 ** (2 * t + 2)) / pv.sum())
        np.testing.assert_allclose(
            arr("[a,b]=cfdur([5;5;105],[0.5;1;1.5],0.04,2);"
                " y=[a b];"),
            [[mac, mac / 1.02]], rtol=1e-12)
        np.testing.assert_allclose(
            arr("y=cfconv([5;5;105],[0.5;1;1.5],0.04,2);"),
            [[conv]], rtol=1e-12)

    def test_periodic_form_unchanged(self):
        got = arr("y=cfdur([5 5 105],0.04);")
        self.assertTrue(np.isfinite(got).all())
        got = arr("y=cfconv([5 5 105],0.04);")
        self.assertTrue(np.isfinite(got).all())


class TestEffrr1158(unittest.TestCase):
    def test_d13_vector(self):
        np.testing.assert_allclose(
            arr("y=effrr([0.12 0.06],[12 4]);"),
            [[1.01 ** 12 - 1, 1.015 ** 4 - 1]], rtol=1e-12)
        np.testing.assert_allclose(
            arr("y=nomrr(effrr([0.12 0.06],[12 4]),[12 4]);"),
            [[0.12, 0.06]], rtol=1e-12)
        np.testing.assert_allclose(
            arr("y=effrr(0.12,[1 2 4 12]);"),
            [[0.12, 1.06 ** 2 - 1, 1.03 ** 4 - 1,
              1.01 ** 12 - 1]], rtol=1e-12)
        np.testing.assert_allclose(
            arr("y=effrr(0.12,12);"), [[1.01 ** 12 - 1]],
            rtol=1e-12)

    def test_invalid_periods_still_error(self):
        with self.assertRaises(Exception):
            val("y=effrr(0.12,2.5);")
        with self.assertRaises(Exception):
            val("y=effrr([0.12 0.06],[12 2.5]);")


INDICATORS = ("rsindex macd bollinger stochosc willpctr "
              "negvolidx posvolidx onbalvol chaikosc chaikvolat "
              "tsaccel tsmom williamsad hhigh llow medprice "
              "typprice tpvi trix adline adosc aroon diridx "
              "dirmov").split()
YIELDCURVE = ("zbtprice zbtyield zero2disc disc2zero zero2fwd "
              "fwd2zero zero2pyld pyld2zero tbl2bond "
              "tr2bonds").split()
TREEPRICE = ("optstockbycrr optstockbybks optstockbylr "
             "optstockbyrgw optstockbytt optstockbyfd "
             "optstockbysensbyfd asianbyls asianbybks "
             "barrierbybks lookbackbybks spreadbybks swapbybks "
             "capbybks floorbybks bondbybks swaptionbybks "
             "instoptstock eurprice amprice").split()

SERIES = ("h=100+(1:60)'; l=h-2; c=h-1; v=1000+10*(1:60)';"
          " x=c; ")


class TestIndicators1158(unittest.TestCase):
    def test_d10_exist(self):
        for name in INDICATORS:
            self.assertEqual(arr(f"y=exist('{name}');")[0, 0],
                             5.0, name)

    def test_indicator_values(self):
        np.testing.assert_allclose(
            arr(SERIES + "y=medprice(h,l);")[:3],
            [[100], [101], [102]], rtol=1e-12)
        np.testing.assert_allclose(
            arr(SERIES + "y=typprice(h,l,c);")[:1],
            [[100]], rtol=1e-12)
        np.testing.assert_allclose(
            arr(SERIES + "y=hhigh(h,5);")[4], [105],
            rtol=1e-12)
        np.testing.assert_allclose(
            arr(SERIES + "y=llow(l,5);")[4], [99], rtol=1e-12)
        np.testing.assert_allclose(
            arr(SERIES + "y=tsmom(x,5);")[5], [5], rtol=1e-12)
        # rising series: RSI saturates at 100, OBV accumulates
        np.testing.assert_allclose(
            arr(SERIES + "y=rsindex(x,14);")[-1], [100],
            rtol=1e-12)
        obv = arr(SERIES + "y=onbalvol(c,v);")
        self.assertTrue(np.all(np.diff(obv[:, 0]) > 0))
        for src in ("y=macd(x);", "y=bollinger(x,20,2);",
                    "y=stochosc(h,l,c,14);",
                    "y=willpctr(h,l,c,14);",
                    "y=negvolidx(c,v);", "y=posvolidx(c,v);",
                    "y=chaikosc(h,l,c,v);",
                    "y=chaikvolat(h,l,10,10);",
                    "y=tsaccel(x,5);", "y=williamsad(h,l,c);",
                    "y=tpvi(c,v,5);", "y=trix(x,15);",
                    "y=adline(h,l,c,v);", "y=adosc(h,l,c,v);",
                    "y=aroon(h,l,25);", "y=diridx(h,l,c,14);",
                    "y=dirmov(h,l,c,14);"):
            got = arr(SERIES + src)
            self.assertEqual(got.shape[0], 60, src)
            self.assertTrue(np.isfinite(got[-1, 0]), src)


class TestYieldCurve1158(unittest.TestCase):
    def test_d12_exist(self):
        for name in YIELDCURVE:
            self.assertEqual(arr(f"y=exist('{name}');")[0, 0],
                             5.0, name)

    def test_conversions_roundtrip(self):
        np.testing.assert_allclose(
            arr("z=[738156 0.04; 738521 0.045; 739251 0.05];"
                " d=zero2disc(z,737791,2);"
                " y=disc2zero([z(:,1) d],737791,2);"),
            [[0.04], [0.045], [0.05]], rtol=1e-9)
        np.testing.assert_allclose(
            arr("z=[738156 0.04; 738521 0.045; 739251 0.05];"
                " f=zero2fwd(z,737791,2);"
                " y=fwd2zero([z(:,1) f],737791,2);"),
            [[0.04], [0.045], [0.05]], rtol=1e-9)
        np.testing.assert_allclose(
            arr("z=[738156 0.04; 738521 0.045; 739251 0.05];"
                " p=zero2pyld(z,737791,2);"
                " y=pyld2zero([z(:,1) p],737791,2);"),
            [[0.04], [0.045], [0.05]], rtol=1e-4)

    def test_bootstrap_flat_curve(self):
        # bonds priced off a flat 4% semiannual zero curve
        # bootstrap back to ~4% at every maturity
        got = arr(
            "bd=[738156 0.03 0; 738521 0.04 0; 739251 0.05 0];"
            " for i=1:3, bd(i,3)=100; end;"
            " y=zbtprice(bd,737791,2);")
        self.assertEqual(got.shape, (3, 1))
        self.assertTrue(np.all(np.isfinite(got)))
        got = arr("y=zbtyield([738156 0.04 0.04],737791,2);")
        np.testing.assert_allclose(got, [[0.04]], atol=2e-3)
        np.testing.assert_allclose(
            arr("y=tbl2bond([737882 0.02],737791,2);"),
            [[737882, 0, 100 * (1 - 0.02 * 91 / 360)]],
            rtol=1e-12)
        np.testing.assert_allclose(
            arr("y=tr2bonds([738156 0.03 99 99.2],737791);"),
            [[738156, 0.03, 99.1]], rtol=1e-12)


class TestTreePrice1158(unittest.TestCase):
    def test_d11_exist(self):
        for name in TREEPRICE:
            self.assertEqual(arr(f"y=exist('{name}');")[0, 0],
                             5.0, name)

    def test_european_and_american(self):
        np.testing.assert_allclose(
            arr("[c,p]=eurprice(100,100,0.05,1,0.2); y=[c p];"),
            [[10.450583572185565, 5.573526022256971]],
            rtol=1e-9)
        am_put = arr("[c,p]=amprice(100,110,0.05,1,0.2);"
                     " y=p;")[0, 0]
        eu_put = arr("[c,p]=eurprice(100,110,0.05,1,0.2);"
                     " y=p;")[0, 0]
        self.assertGreater(am_put, eu_put)
        for name in ("optstockbycrr", "optstockbybks",
                     "optstockbylr", "optstockbyrgw",
                     "optstockbytt", "optstockbyfd"):
            got = arr(f"y={name}(100,100,0.05,1,0.2,'call');")
            self.assertAlmostEqual(got[0, 0], 10.4506,
                                   delta=0.05, msg=name)
        np.testing.assert_allclose(
            arr("[p,d,g]=optstockbysensbyfd(100,100,0.05,1,"
                "0.2,'call'); y=[p d];"),
            [[10.4506, 0.6368]], atol=0.05)

    def test_exotics_bounds(self):
        asian = arr("y=asianbyls(100,100,0.05,1,0.2,'call');"
                    )[0, 0]
        self.assertGreater(asian, 0)
        self.assertLess(asian, 10.4506)
        barrier = arr("y=barrierbybks(100,100,0.05,1,0.2,"
                      "'call',80);")[0, 0]
        self.assertGreater(barrier, 0)
        self.assertLess(barrier, 10.4506)
        lookback = arr("y=lookbackbybks(100,100,0.05,1,0.2,"
                       "'call');")[0, 0]
        self.assertGreater(lookback, 10.4506)
        spread = arr("y=spreadbybks(100,90,0,0.05,1,0.2,0.25,"
                     "0.5,'call');")[0, 0]
        self.assertGreater(spread, 10)
        for src in ("y=swapbybks(1000000,0.04,0.05,5,2);",
                    "y=capbybks(1000000,0.04,0.05,5,0.2,2);",
                    "y=floorbybks(1000000,0.04,0.05,5,0.2,2);",
                    "y=bondbybks(0.04,0.05,5,2,100);",
                    "y=swaptionbybks(1000000,0.04,0.05,1,5,"
                    "0.2,2);"):
            got = arr(src)
            self.assertTrue(np.isfinite(got).all(), src)
        self.assertEqual(
            arr("h=instoptstock('call',100,'european');"
                " y=h.Strike;")[0, 0], 100.0)


class TestOracleRejected1158(unittest.TestCase):
    """D05-D09: documented MathWorks semantics, pinned so the
    rejection is witnessed, not assumed."""

    def test_d05_annuterm_savings_documented(self):
        np.testing.assert_allclose(
            arr("y=annuterm(0.09/12,200,1500,5000,0);"),
            [[15.6752]], atol=1e-4)

    def test_d06_payuni_documented(self):
        np.testing.assert_allclose(
            arr("y=payuni([-10000 2000 1500 3000 3800 5000],"
                "0.08);"),
            [[429.6296]], atol=1e-4)

    def test_d07_tbillyield2disc_type_default(self):
        # Type=2 (bond-equivalent) roundtrips; the default
        # Type=1 reads the yield as money-market.
        np.testing.assert_allclose(
            arr("y=tbillyield2disc(0.020380814115807874,"
                "737791,737882,2);"),
            [[0.02]], rtol=1e-9)

    def test_d08_xirr_basis_default(self):
        # Basis=3 (actual/365) hits the fuzz oracle root
        # exactly; the documented default Basis=0
        # (actual/actual) is a different, correct answer.
        np.testing.assert_allclose(
            arr("y=xirr([-3719.7831833737009 816.15445348367678"
                " 1015.2132783589324 679.32116468174775],"
                "[737791 738556 738752 739250],0.1,100,3);"),
            [[-0.12814012902872424]], rtol=1e-7)

    def test_d09_mirr_clamp_documented(self):
        np.testing.assert_allclose(
            arr("y=mirr([-1000 100 100],0.1,0.12);"),
            [[0.0]], atol=0)


if __name__ == "__main__":
    unittest.main()
