#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1476 guard: distribution diagnostic plots (probplot,
normplot, wblplot/weibplot, cdfplot, histfit).

Oracles independent of the implementation path: plotting
positions from the documented (i-0.5)/N midpoint, Kaplan-Meier
positions computed by hand for a small censored sample, the
quartile reference line from numpy percentiles, cdfplot stats
from plain numpy, and the histfit curve from the closed-form
normal density with MLE parameters (mean and population std)
scaled by n*binwidth.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def col(env, name):
    return np.asarray(env[name], dtype=float).ravel()


class Test1476(unittest.TestCase):
    def test_probplot_positions_and_reference(self):
        env = run("[p,y,ref]=probplot([5 1 4 2 3]')")
        self.assertTrue(np.allclose(col(env, "y"), [1, 2, 3, 4, 5]))
        self.assertTrue(np.allclose(
            col(env, "p"), (np.arange(1, 6) - 0.5) / 5))
        # Gholam: خط مرجع از چارک‌ها می‌گذرد و تا دو سر داده می‌رود
        q1, q3 = np.percentile([1, 2, 3, 4, 5], [25, 75])
        ref = np.asarray(env["ref"], dtype=float)
        self.assertEqual(ref.shape, (2, 2))
        self.assertTrue(np.allclose(ref[:, 0], [1, 5]))
        slope = 0.5 / (q3 - q1)
        self.assertTrue(np.allclose(
            ref[:, 1], [0.25 + slope * (1 - q1),
                        0.25 + slope * (5 - q1)]))
        # Gholam: دادهٔ دقیقاً نرمال‌چندکی روی خط مرجع می‌نشیند
        from scipy.stats import norm
        z = norm.ppf((np.arange(1, 41) - 0.5) / 40)
        src = "[p,y,ref]=probplot([" + " ".join(
            repr(float(v)) for v in 10 + 2 * z) + "]')"
        env = run(src)
        p, y = col(env, "p"), col(env, "y")
        self.assertTrue(np.allclose(norm.ppf(p), (y - 10) / 2,
                                    atol=1e-10))

    def test_probplot_distributions_and_matrix(self):
        for dist in ("normal", "exponential", "extreme value",
                     "half normal", "lognormal", "logistic",
                     "loglogistic", "rayleigh", "weibull"):
            env = run(f"[p,y]=probplot('{dist}',[1 2 3 4]')")
            self.assertTrue(np.allclose(
                col(env, "p"), (np.arange(1, 5) - 0.5) / 4), dist)
        # Gholam: ماتریس هر ستون یک سری، ref دو ستون به ازای سری
        env = run("[p,y,ref]=probplot('weibull',"
                  "[1 10; 2 20; 3 30; 4 40])")
        self.assertEqual(np.asarray(env["p"]).shape, (4, 2))
        self.assertEqual(np.asarray(env["ref"]).shape, (2, 4))
        self.assertTrue(np.allclose(
            np.asarray(env["y"], dtype=float)[:, 1],
            [10, 20, 30, 40]))
        # Gholam: شیء توزیع و noref
        env = run("pd=makedist('Weibull','A',2,'B',1.5);"
                  "[p,y,ref]=probplot(pd,[1 2 3]','noref')")
        self.assertEqual(np.asarray(env["ref"]).size, 0)
        env = run("[p,y]=normplot([3 1 2]')")
        self.assertTrue(np.allclose(col(env, "y"), [1, 2, 3]))
        env = run("[p,y]=wblplot([3 1 2]'); [p2,y2]=weibplot("
                  "[3 1 2]')")
        self.assertTrue(np.allclose(col(env, "p"), col(env, "p2")))

    def test_probplot_censoring_and_frequency(self):
        # Gholam: KM دستی: رویداد در ۱ و ۳، سانسور در ۲ و ۴
        # S: پیش از ۱ برابر ۱، پس از ۱ برابر ۳/۴، پس از ۳ برابر
        # (۳/۴)(۱/۲)=۳/۸؛ موقعیت‌ها میان‌نقطهٔ KM و سانسور 1-S
        env = run("[p,y]=probplot([1 2 3 4]',[0 1 0 1]')")
        self.assertTrue(np.allclose(
            col(env, "p"),
            [1 - 0.5 * (1 + 0.75), 1 - 0.75,
             1 - 0.5 * (0.75 + 0.375), 1 - 0.375]))
        # Gholam: فرکانس میان‌نقطهٔ وزن‌دار است
        env = run("[p,y]=probplot([10 20 30]',[],[1 3 1]')")
        self.assertTrue(np.allclose(
            col(env, "p"), [0.5 / 5, (1 + 1.5) / 5, 4.5 / 5]))
        # Gholam: NaN با ردیفش حذف می‌شود
        env = run("[p,y]=probplot([1 nan 3]')")
        self.assertTrue(np.allclose(col(env, "y"), [1, 3]))
        self.assertTrue(np.allclose(col(env, "p"), [0.25, 0.75]))

    def test_cdfplot(self):
        env = run("[f,x,stats]=cdfplot([4 1 2 2])")
        self.assertTrue(np.allclose(col(env, "x"), [1, 2, 2, 4]))
        self.assertTrue(np.allclose(
            col(env, "f"), [0.25, 0.5, 0.75, 1.0]))
        stats = env["stats"].data[0][0]
        vals = np.array([1.0, 2.0, 2.0, 4.0])
        for field, want in (("min", 1.0), ("max", 4.0),
                            ("mean", vals.mean()),
                            ("median", 2.0),
                            ("std", vals.std(ddof=1))):
            got = float(np.asarray(stats[field]).ravel()[0])
            self.assertAlmostEqual(got, want, places=12, msg=field)

    def test_histfit_normal_curve(self):
        rng = np.random.default_rng(7)
        data = 5 + 2 * rng.standard_normal(400)
        src = ("[counts,edges,xc,yc]=histfit([" + " ".join(
            repr(float(v)) for v in data) + "]',10)")
        env = run(src)
        counts = col(env, "counts")
        edges = col(env, "edges")
        xc, yc = col(env, "xc"), col(env, "yc")
        self.assertEqual(counts.size, 10)
        self.assertEqual(counts.sum(), 400)
        self.assertTrue(np.allclose(
            [edges[0], edges[-1]], [data.min(), data.max()]))
        # Gholam: اوراکل بستهٔ نرمال با پارامتر MLE
        mu, sigma = data.mean(), data.std(ddof=0)
        binwidth = (data.max() - data.min()) / 10
        want = np.exp(-0.5 * ((xc - mu) / sigma) ** 2) \
            / (sigma * math.sqrt(2 * math.pi)) * 400 * binwidth
        self.assertTrue(np.allclose(yc, want, rtol=1e-9),
                        f"max err {np.max(np.abs(yc - want))}")
        # Gholam: پیش‌فرض nbins سقف sqrt(n) و dist از fitdist
        env = run("[counts,edges]=histfit([1 2 3 4 5 6 7 8 9]')")
        self.assertEqual(col(env, "counts").size, 3)
        env = run("rng(3); x=wblrnd(2,1.5,200,1);"
                  "[counts,edges,xc,yc]=histfit(x,[],'weibull')")
        self.assertEqual(col(env, "counts").sum(), 200)
        self.assertTrue(np.all(col(env, "yc") >= 0))
        env = run("[counts,edges,xc,yc]=histfit("
                  "[0.2 0.5 0.7 0.9]',2,'beta')")
        self.assertEqual(col(env, "counts").sum(), 4)

    def test_errors(self):
        for src in ("[p,y]=probplot('weibull',[-1 2 3]')",
                    "[p,y]=probplot('lognormal',[0 1 2]')",
                    "[p,y]=probplot('exponential',[-1 2]')",
                    "[p,y]=probplot('gamma',[1 2 3]')",
                    "[p,y]=probplot([1 2 3]',[0 2 0]')",
                    "[p,y]=probplot([1 2 3]',[],[1 -1 1]')",
                    "[p,y]=probplot([1 2; 3 4],[0 1]')",
                    "[p,y]=wblplot([0 1 2]')",
                    "[f,x]=cdfplot([1 2; 3 4])",
                    "[c,e]=histfit([1 2 3]',0)",
                    "[c,e]=histfit([1 2 3]',2,'nosuchdist')",
                    "[c,e]=histfit([1 2 3]',2.5)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
