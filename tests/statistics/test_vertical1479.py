#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1479 guard: controlchart chart-type depth + controlrules.

Oracles independent of the implementation path: Shewhart
formulas worked by hand in the test (c4 from its gamma
definition, Montgomery d2/d3 constants, EWMA variance from the
closed-form equal-n expression, attribute limits from the
binomial/Poisson standard errors), and rule violations marked
by hand on constructed point sets.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def rec(env, name, idx=0):
    return env[name].data[0][idx]


def col(env, name, field, idx=0):
    return np.asarray(rec(env, name, idx)[field],
                      dtype=float).ravel()


def one(env, name, field, idx=0):
    return float(col(env, name, field, idx)[0])


def c4(n):
    return math.sqrt(2.0 / (n - 1)) * math.gamma(n / 2.0) \
        / math.gamma((n - 1) / 2.0)


X = "[1 2 3; 4 5 6]"  # means 2,5 stds 1,1 ranges 2,2 mu 3.5


class Test1479(unittest.TestCase):
    def test_xbar_r_multi(self):
        env = run(f"[s,p]=controlchart({X},'chart',"
                  "{'xbar','r'})")
        sigma = 1.0 / c4(3)
        self.assertAlmostEqual(one(env, "s", "sigma"), sigma,
                               places=12)
        self.assertAlmostEqual(one(env, "s", "mu"), 3.5)
        np.testing.assert_allclose(col(env, "p", "pts"),
                                   [2.0, 5.0])
        se = sigma / math.sqrt(3)
        self.assertAlmostEqual(one(env, "p", "ucl"),
                               3.5 + 3 * se, places=12)
        self.assertAlmostEqual(one(env, "p", "se"), se,
                               places=12)
        # Gholam: رکورد دوم r است؛ مرکز d2(3)sigma و se برابر
        # d3(3)sigma و حد پایین روی صفر بریده می‌شود.
        np.testing.assert_allclose(col(env, "p", "pts", 1),
                                   [2.0, 2.0])
        self.assertAlmostEqual(one(env, "p", "cl", 1),
                               1.693 * sigma, places=12)
        self.assertAlmostEqual(one(env, "p", "se", 1),
                               0.888 * sigma, places=12)
        self.assertEqual(one(env, "p", "lcl", 1), 0.0)
        self.assertFalse(np.asarray(
            rec(env, "p")["ooc"]).any())

    def test_s_and_ewma(self):
        env = run(f"[s,p]=controlchart({X},'charttype','s')")
        sigma = 1.0 / c4(3)
        np.testing.assert_allclose(col(env, "p", "pts"),
                                   [1.0, 1.0])
        self.assertAlmostEqual(one(env, "p", "cl"),
                               c4(3) * sigma, places=12)
        self.assertAlmostEqual(
            one(env, "p", "se"),
            sigma * math.sqrt(1 - c4(3) ** 2), places=12)
        env = run(f"[s,p]=controlchart({X},'charttype',"
                  "'ewma','lambda',0.5)")
        # z1=.5*2+.5*3.5, z2=.5*5+.5*z1
        np.testing.assert_allclose(col(env, "p", "pts"),
                                   [2.75, 3.875], rtol=0,
                                   atol=1e-12)
        # Gholam: واریانس بستهٔ ewma با n برابر، مستقل از
        # بازگشت پیاده‌سازی.
        lam = 0.5
        for i in (1, 2):
            var = sigma ** 2 / 3 * lam / (2 - lam) \
                * (1 - (1 - lam) ** (2 * i))
            self.assertAlmostEqual(
                col(env, "p", "se")[i - 1], math.sqrt(var),
                places=12)

    def test_p_np(self):
        env = run("[s,p]=controlchart([3 5 2 4],'charttype',"
                  "{'p','np'},'unit',100)")
        pbar = 14 / 400
        self.assertAlmostEqual(one(env, "s", "p"), pbar)
        np.testing.assert_allclose(
            col(env, "p", "pts"), [0.03, 0.05, 0.02, 0.04])
        se = math.sqrt(pbar * (1 - pbar) / 100)
        self.assertAlmostEqual(one(env, "p", "ucl"),
                               pbar + 3 * se, places=12)
        self.assertEqual(one(env, "p", "lcl"), 0.0)
        np.testing.assert_allclose(col(env, "p", "pts", 1),
                                   [3.0, 5.0, 2.0, 4.0])
        self.assertAlmostEqual(one(env, "p", "cl", 1),
                               100 * pbar, places=12)
        self.assertAlmostEqual(
            one(env, "p", "se", 1),
            math.sqrt(100 * pbar * (1 - pbar)), places=12)
        # Gholam: unit برداری و mean داده‌شده
        env = run("[s,p]=controlchart([3 5],'charttype','p',"
                  "'unit',[100 50],'mean',0.04)")
        self.assertAlmostEqual(one(env, "s", "p"), 0.04)
        np.testing.assert_allclose(
            col(env, "p", "se"),
            [math.sqrt(0.04 * 0.96 / 100),
             math.sqrt(0.04 * 0.96 / 50)], rtol=0, atol=1e-15)

    def test_u_c(self):
        env = run("[s,p]=controlchart([3 5 2 4],'charttype',"
                  "{'u','c'},'unit',[2 2 1 1])")
        mbar = 14 / 6
        self.assertAlmostEqual(one(env, "s", "m"), mbar)
        np.testing.assert_allclose(col(env, "p", "pts"),
                                   [1.5, 2.5, 2.0, 4.0])
        np.testing.assert_allclose(
            col(env, "p", "se"),
            [math.sqrt(mbar / 2), math.sqrt(mbar / 2),
             math.sqrt(mbar), math.sqrt(mbar)],
            rtol=0, atol=1e-12)
        np.testing.assert_allclose(
            col(env, "p", "cl", 1),
            [2 * mbar, 2 * mbar, mbar, mbar],
            rtol=0, atol=1e-12)
        env = run("[s,p]=controlchart([3 5 2 4],'charttype',"
                  "'c')")
        cbar = 3.5
        self.assertAlmostEqual(one(env, "p", "ucl"),
                               cbar + 3 * math.sqrt(cbar),
                               places=12)

    def test_individuals(self):
        env = run("[s,p]=controlchart([1 2 3 4 5 6 7 8],"
                  "'charttype',{'i','mr','ma'},'width',3)")
        # Gholam: دامنهٔ پنجرهٔ سه‌تایی همه ۲ است؛ sigma از
        # میانگین دامنه بر d2(3).
        sigma = 2.0 / 1.693
        self.assertAlmostEqual(one(env, "s", "sigma"), sigma,
                               places=12)
        self.assertAlmostEqual(one(env, "s", "mu"), 4.5)
        self.assertAlmostEqual(one(env, "p", "ucl"),
                               4.5 + 3 * sigma, places=12)
        mr_pts = col(env, "p", "pts", 1)
        self.assertTrue(np.isnan(mr_pts[:2]).all())
        np.testing.assert_allclose(mr_pts[2:], [2.0] * 6)
        self.assertAlmostEqual(one(env, "p", "cl", 1),
                               1.693 * sigma, places=12)
        ma_pts = col(env, "p", "pts", 2)
        np.testing.assert_allclose(ma_pts[2:],
                                   [2, 3, 4, 5, 6, 7])
        self.assertAlmostEqual(
            col(env, "p", "se", 2)[2], sigma / math.sqrt(3),
            places=12)

    def test_group_and_given_params(self):
        # Gholam: گروه‌های نابرابر و mean و sigma و nsigma
        # داده‌شده و limits و label و specs و display.
        env = run("[s,p]=controlchart([1 2 3 10 20],"
                  "[1 1 1 2 2],'mean',5,'sigma',2,"
                  "'nsigma',2,'label',{'a','b'},"
                  "'specs',[0 30],'display','off')")
        np.testing.assert_allclose(col(env, "s", "mean"),
                                   [2.0, 15.0])
        np.testing.assert_allclose(col(env, "s", "n"),
                                   [3.0, 2.0])
        self.assertAlmostEqual(one(env, "s", "mu"), 5.0)
        self.assertAlmostEqual(one(env, "s", "sigma"), 2.0)
        np.testing.assert_allclose(
            col(env, "p", "ucl"),
            [5 + 2 * 2 / math.sqrt(3), 5 + 2 * 2 / math.sqrt(2)],
            rtol=0, atol=1e-12)
        env = run(f"[s,p]=controlchart({X},'limits',"
                  "[1 3.5 6])")
        self.assertEqual(one(env, "p", "lcl"), 1.0)
        self.assertEqual(one(env, "p", "cl"), 3.5)
        self.assertEqual(one(env, "p", "ucl"), 6.0)

    def test_rules_and_controlrules(self):
        # Gholam: هشت نقطه بالای خط مرکزی ولی داخل حدود؛
        # we4 هر هشت را ooc می‌کند.
        env = run("[s,p]=controlchart(11*ones(1,8),"
                  "'charttype','i','mean',10,'sigma',1,"
                  "'width',2,'rules','we4')")
        ooc = np.asarray(rec(env, "p")["ooc"]).ravel()
        self.assertTrue(ooc.all())
        env = run("r=controlrules({'we1','we2','n3'},"
                  "[4 2.5 2.5 1 2 3 4 5 6],0,1)")
        r = np.asarray(env["r"])
        self.assertEqual(r.shape, (9, 3))
        # we1: نقطه‌های بالای 3 یعنی 4 و 4 و 5 و 6
        np.testing.assert_array_equal(
            r[:, 0], [True] + [False] * 5 + [True] * 3)
        # we2: نقطه‌های بالای 2 در شاخص‌های ۱،۲،۳ و ۶ تا ۹
        # هستند و هر پنجرهٔ سه‌تاییِ دارای دست‌کم دوتای آن‌ها
        # همان‌ها را علامت می‌زند؛ فقط ۱ و ۲ میانی نمی‌خورند.
        np.testing.assert_array_equal(
            r[:, 1], [True] * 3 + [False] * 2 + [True] * 4)
        # n3: شش نقطهٔ صعودی پایانی (1..6 در شاخص ۴ تا ۹)
        np.testing.assert_array_equal(
            r[:, 2], [False] * 3 + [True] * 6)
        env = run("r=controlrules('we',[0 0],0,1)")
        self.assertEqual(np.asarray(env["r"]).shape, (2, 8))

    def test_errors(self):
        bad = [
            (f"s=controlchart({X},'charttype','bogus')",
             "نوع نمودار ناشناخته"),
            (f"s=controlchart({X},'charttype','cusum')",
             "نیست"),
            ("s=controlchart([3 5],'charttype','p')", "unit"),
            (f"s=controlchart({X},'chart',{{'xbar','p'}})",
             "سازگار"),
            (f"s=controlchart({X},'lambda',0.2)", "ewma"),
            (f"s=controlchart({X},'charttype','r',"
             "'rules','we1')", "سطح"),
            ("r=controlrules('xx',[1 2],0,1)", "قانون ناشناخته"),
            (f"s=controlchart({X},'parent',1)", "parent"),
            ("s=controlchart([3 5],'charttype','np',"
             "'unit',4)", "بیشتر"),
        ]
        for src, needle in bad:
            with self.assertRaises(Exception) as cm:
                run(src)
            self.assertIn(needle, str(cm.exception), src)


if __name__ == "__main__":
    unittest.main()
