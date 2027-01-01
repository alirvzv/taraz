#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1478 guard: capability indices (capafit/capaplot),
reference lines (refline/refcurve/polytool), manovacluster,
and explicit fitdist/makedist errors for makedist-only and
generic-only families.

Oracles independent of the implementation path: capability
indices from their textbook definitions with scipy norm.cdf,
histogram counts by hand, line/polynomial endpoints by hand,
polytool coefficients and mean-response bounds recomputed
with numpy polyfit and the t quantile from scipy, linkage
merges worked by hand on a known gmdist, and error texts
checked for the named family and route.
"""
import math
import unittest

import numpy as np
from scipy import stats as st

import mr


def run(src):
    return mr.run_source(src).env


def arr(env, name):
    return np.asarray(env[name], dtype=float)


def col(env, name):
    return arr(env, name).ravel()


def field(env, struct, name):
    return float(np.asarray(
        env[struct].data[0][0][name], dtype=float).ravel()[0])


class Test1478(unittest.TestCase):
    def test_capafit_indices(self):
        env = run("s=capafit([1 2 3 4 5],[0 6])")
        mu, sigma = 3.0, math.sqrt(2.5)
        self.assertAlmostEqual(field(env, "s", "mu"), mu)
        self.assertAlmostEqual(field(env, "s", "sigma"), sigma)
        p = st.norm.cdf((0 - mu) / sigma) \
            + 1 - st.norm.cdf((6 - mu) / sigma)
        self.assertAlmostEqual(field(env, "s", "p"), p, places=12)
        self.assertAlmostEqual(field(env, "s", "Cp"),
                               6 / (6 * sigma))
        self.assertAlmostEqual(field(env, "s", "Cpk"),
                               3 / (3 * sigma))
        # Gholam: حد یک‌طرفه و NaN
        env = run("s=capafit([1 2 nan 4 5],[-inf 6])")
        self.assertAlmostEqual(field(env, "s", "mu"), 3.0)
        self.assertTrue(math.isinf(field(env, "s", "Cp")))
        self.assertAlmostEqual(field(env, "s", "Cpk"),
                               field(env, "s", "Cpu"))
        with self.assertRaises(Exception):
            run("s=capafit([1 2 3],[6 0])")
        with self.assertRaises(Exception):
            run("s=capafit([2 2 2],[0 6])")

    def test_capaplot_data(self):
        # Gholam (step 1522): documented first output is the
        # scalar within-specs probability; curve data follows.
        env = run("[p,h,st,c,n]=capaplot([1 2 3 4 5],[0 6])")
        self.assertAlmostEqual(
            float(arr(env, "p")[0, 0]),
            st.norm.cdf(3 / math.sqrt(2.5))
            - st.norm.cdf(-3 / math.sqrt(2.5)), places=12)
        h = arr(env, "h")
        self.assertEqual(h.shape, (101, 2))
        # Gholam: اوج چگالی در میانگین ۳ با ارتفاع نرمال دقیق
        peak = h[np.argmax(h[:, 1])]
        self.assertAlmostEqual(peak[0], 3.0, places=9)
        self.assertAlmostEqual(
            peak[1], 1 / (math.sqrt(2.5) * math.sqrt(2 * math.pi)),
            places=9)
        self.assertEqual(col(env, "n").sum(), 5)
        self.assertAlmostEqual(field(env, "st", "Cpk"),
                               1 / math.sqrt(2.5))

    def test_refline_refcurve(self):
        env = run("pts=refline(2,1)")
        self.assertTrue(np.allclose(arr(env, "pts"),
                                    [[0, 1], [1, 3]]))
        env = run("pts=refline")
        self.assertTrue(np.allclose(arr(env, "pts"),
                                    [[0, 0], [1, 1]]))
        env = run("pts=refline([3 -1])")
        self.assertTrue(np.allclose(arr(env, "pts"),
                                    [[0, -1], [1, 2]]))
        env = run("c=refcurve([1 0 0])")
        c = arr(env, "c")
        self.assertEqual(c.shape, (101, 2))
        self.assertTrue(np.allclose(c[:, 1], c[:, 0] ** 2))
        env = run("c=refcurve([2 1],[-1 2])")
        c = arr(env, "c")
        self.assertAlmostEqual(c[0, 1], -1.0)
        self.assertAlmostEqual(c[-1, 1], 5.0)
        with self.assertRaises(Exception):
            run("pts=refline(1,2,3)")

    def test_polytool_fit_and_bounds(self):
        x = np.array([1., 2, 3, 4, 5, 6])
        y = np.array([1.1, 3.9, 9.2, 15.8, 25.1, 35.9])
        env = run("[p,xg,yg,lo,hi]=polytool([1 2 3 4 5 6],"
                  "[1.1 3.9 9.2 15.8 25.1 35.9],2)")
        p_ref = np.polyfit(x, y, 2)
        self.assertTrue(np.allclose(col(env, "p"), p_ref,
                                    atol=1e-9))
        xg = col(env, "xg")
        self.assertTrue(np.allclose(col(env, "yg"),
                                    np.polyval(p_ref, xg),
                                    atol=1e-9))
        # Gholam: کران پاسخ میانگین از فرمول رگرسیون، مستقل
        V = np.vander(x, 3)
        resid = y - V @ p_ref
        s2 = resid @ resid / 3
        cov = s2 * np.linalg.inv(V.T @ V)
        Vg = np.vander(xg, 3)
        half = st.t.ppf(0.975, 3) * np.sqrt(
            np.einsum("ij,jk,ik->i", Vg, cov, Vg))
        self.assertTrue(np.allclose(col(env, "hi")
                                    - col(env, "yg"), half,
                                    atol=1e-9))
        self.assertTrue(np.all(col(env, "lo") < col(env, "yg")))
        with self.assertRaises(Exception):
            run("[p]=polytool([1 2],[1 2],1)")
        with self.assertRaises(Exception):
            run("[p]=polytool([1 2 3],[1 2 3],1,2)")

    def test_manovacluster_linkage(self):
        env = run("[d,p,st]=manova1("
                  "[1 2;2 3;3 5;4 6;5 8;6 9;10 1;11 2;12 3],"
                  "[1 1 1 2 2 2 3 3 3]);"
                  "[Z,lab]=manovacluster(st)")
        Z = arr(env, "Z")
        self.assertEqual(Z.shape, (2, 3))
        # Gholam: دو گروه نزدیک اول ادغام می‌شوند، بعد خوشهٔ
        # ساخته‌شده (شمارهٔ ۴) با گروه سوم
        self.assertEqual(sorted(Z[0, :2].tolist()), [1.0, 2.0])
        self.assertEqual(sorted(Z[1, :2].tolist()), [3.0, 4.0])
        self.assertLess(Z[0, 2], Z[1, 2])
        self.assertEqual(len(env["lab"].data), 3)
        with self.assertRaises(Exception):
            run("Z=manovacluster(struct('a',1))")

    def test_fitdist_makedist_explicit_errors(self):
        for src, needle in [
                ("pd=fitdist([1 2 3],'Triangular')", "makedist"),
                ("pd=fitdist([1 2 3],'triangular')", "Triangular"),
                ("pd=fitdist([1 2 3],'F')", "pdf('F'"),
                ("pd=fitdist([1 2 3],'Hypergeometric')",
                 "pdf('Hypergeometric'"),
                ("pd=makedist('F','nu1',5,'nu2',10)", "pdf('F'"),
                ("pd=makedist('Hypergeometric')",
                 "pdf('Hypergeometric'")]:
            with self.assertRaises(Exception) as cm:
                run(src)
            self.assertIn(needle, str(cm.exception))
            self.assertNotIn("شناخته نیست", str(cm.exception))
        # Gholam: مسیرهای سالم دست نخورده‌اند
        env = run("pd=fitdist([1 2 3 4],'Normal')")
        self.assertAlmostEqual(field(env, "pd", "mu"), 2.5)
        env = run("pd=makedist('Triangular')")
        self.assertAlmostEqual(field(env, "pd", "Mean"), 0.5)
        env = run("y=pdf('F',1,5,10)")
        self.assertAlmostEqual(float(col(env, "y")[0]),
                               st.f.pdf(1, 5, 10), places=9)


if __name__ == "__main__":
    unittest.main()
