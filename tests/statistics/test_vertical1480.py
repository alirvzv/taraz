#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1480 guard: ecdf reliability depth + kmfit Frequency.

Oracles independent of the implementation path: the MathWorks
life-table example worked by hand (hazard d/r at each time),
Turnbull masses solved by hand on constructed interval sets
where the NPMLE is unique, Greenwood sums written out in the
test, and frequency-weighted Kaplan-Meier by hand.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def col(env, name):
    return np.asarray(env[name], dtype=float).ravel()


class Test1480(unittest.TestCase):
    def test_life_table_documented(self):
        # Gholam: جدول عمر مستند MathWorks؛ خطرها 2/7 و 1/4 و
        # 1/3 و 1/1 و بقا حاصل‌ضرب (1-h)هاست.
        env = run("[f,x]=ecdf([4 4 4 7 11 11 12],"
                  "'Censoring',[0 1 0 0 1 0 0])")
        surv = [5 / 7, 5 / 7 * 3 / 4, 5 / 7 * 3 / 4 * 2 / 3, 0.0]
        np.testing.assert_allclose(col(env, "x"),
                                   [4, 4, 7, 11, 12])
        np.testing.assert_allclose(
            col(env, "f"), [0.0] + [1 - s for s in surv],
            rtol=0, atol=1e-12)
        env = run("[f,x]=ecdf([4 7 11 12],'Frequency',"
                  "[3 1 2 1],'Bounds','on')")
        np.testing.assert_allclose(
            col(env, "f"), [0, 3 / 7, 4 / 7, 6 / 7, 1.0],
            rtol=0, atol=1e-12)

    def test_greenwood_bounds_hand(self):
        env = run("[f,x,lo,hi]=ecdf([1 2 2 4])")
        # Greenwood: at t=1, d=1 r=4; t=2, d=2 r=3; t=4 d=r.
        g1 = 1 / (4 * 3)
        g2 = g1 + 2 / (3 * 1)
        z = 1.959963984540054
        se1 = 0.75 * math.sqrt(g1)
        se2 = 0.25 * math.sqrt(g2)
        np.testing.assert_allclose(
            col(env, "lo"),
            [0, max(0.0, 0.25 - z * se1),
             max(0.0, 0.75 - z * se2), 1.0], atol=1e-12)
        np.testing.assert_allclose(
            col(env, "hi"),
            [0, 0.25 + z * se1, min(1.0, 0.75 + z * se2), 1.0],
            atol=1e-12)

    def test_left_and_double_censoring(self):
        # Masses by hand: <=1, {2}, {3}, >4 each 1/4.
        env = run("[f,x]=ecdf([1 2 3 4],'Censoring',"
                  "[-1 0 0 1])")
        np.testing.assert_allclose(col(env, "x"), [1, 1, 2, 3])
        np.testing.assert_allclose(col(env, "f"),
                                   [0, 0.25, 0.5, 0.75],
                                   atol=1e-9)
        env = run("[f,x]=ecdf([1 2 3 4],'Censoring',"
                  "[-1 0 0 1],'Function','survivor',"
                  "'IterationLimit',500,'Tolerance',1e-10)")
        np.testing.assert_allclose(col(env, "f"),
                                   [1, 0.75, 0.5, 0.25],
                                   atol=1e-9)
        env = run("[f,x]=ecdf([1 2],'Censoring',[-1 -1])")
        np.testing.assert_allclose(col(env, "x"), [1, 1])
        np.testing.assert_allclose(col(env, "f"), [0, 1.0],
                                   atol=1e-9)
        # Bounds bracket the estimate and stay in [0, 1].
        env = run("[f,x,lo,hi]=ecdf([1 2 3 4],'Censoring',"
                  "[-1 0 0 1])")
        self.assertTrue(np.all(col(env, "lo") <= col(env, "f")))
        self.assertTrue(np.all(col(env, "f") <= col(env, "hi")))
        self.assertTrue(np.all(col(env, "lo") >= 0))
        self.assertTrue(np.all(col(env, "hi") <= 1))

    def test_interval_censored_turnbull(self):
        # Unique NPMLE: all mass in the intersection (1, 2].
        env = run("[f,x]=ecdf([0 2; 1 3])")
        np.testing.assert_allclose(
            np.asarray(env["x"], dtype=float), [[1.0, 2.0]])
        np.testing.assert_allclose(col(env, "f"), [1.0],
                                   atol=1e-9)
        # Left / exact / right rows: thirds by hand.
        env = run("[f,x]=ecdf([-Inf 2; 3 3; 4 Inf],"
                  "'Censoring',[9 9 9])")
        np.testing.assert_allclose(
            np.asarray(env["x"], dtype=float),
            [[-np.inf, 2.0], [3.0, 3.0], [4.0, np.inf]])
        np.testing.assert_allclose(col(env, "f"),
                                   [1 / 3, 2 / 3, 1.0],
                                   atol=1e-12)
        # Frequency weights the rows: 2:1:1 by hand.
        env = run("[f,x]=ecdf([-Inf 2; 3 3; 4 Inf],"
                  "'Frequency',[2 1 1],'ICMFrequency',5)")
        np.testing.assert_allclose(col(env, "f"),
                                   [0.5, 0.75, 1.0], atol=1e-12)
        env = run("[f,x]=ecdf([0 2; 1 3],'Function',"
                  "'cumulative hazard')")
        self.assertTrue(np.isinf(col(env, "f")[0]))

    def test_nan_rows_drop(self):
        env = run("[f,x]=ecdf([1 2 3],'Censoring',[0 NaN 0])")
        np.testing.assert_allclose(col(env, "f"), [0, 0.5, 1.0])
        np.testing.assert_allclose(col(env, "x"), [1, 1, 3])
        env = run("[f,x]=ecdf([1 NaN 3],'Frequency',[1 5 1])")
        np.testing.assert_allclose(col(env, "f"), [0, 0.5, 1.0])
        env = run("[f,x]=ecdf([0 2; NaN 3; 1 3])")
        np.testing.assert_allclose(
            np.asarray(env["x"], dtype=float), [[1.0, 2.0]])

    def test_named_errors(self):
        bad = [
            "[f,x]=ecdf([1 2 3],'Censoring',[0 2 0])",
            "[f,x]=ecdf([1 2 3],'Frequency',[1.5 1 1])",
            "[f,x]=ecdf([1 2 3],'Frequency',[-1 1 1])",
            "[f,x]=ecdf([1 2 3],'Bounds','yes')",
            "[f,x]=ecdf([1 2 3],'IterationLimit',100)",
            "[f,x]=ecdf([1 2 3],'Tolerance',1e-6)",
            "[f,x]=ecdf([1 2 3],'ICMFrequency',5)",
            "[f,x]=ecdf([1 2 3 4],'Censoring',[-1 0 0 1],"
            "'ICMFrequency',5)",
            "[f,x,lo,hi]=ecdf([1 3; 2 5])",
            "[f,x]=ecdf([1 3; 2 5],'Alpha',0.01)",
            "[f,x]=ecdf([3 1; 2 5])",
            "[f,x]=ecdf([1 2 3],'Alpha',1.5)",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                run(src)

    def test_kmfit_frequency(self):
        # Weighted by hand: risk 4, events 2 at t=1 -> S=1/2;
        # risk 2, event 1 at t=2 -> S=1/4; t=3 -> 0.
        env = run("[S,x,se,st]=kmfit([1 2 3],"
                  "'Frequency',[2 1 1])")
        np.testing.assert_allclose(col(env, "S"),
                                   [1, 0.5, 0.25, 0.0])
        np.testing.assert_allclose(col(env, "x"), [0, 1, 2, 3])
        g = 2 / (4 * 2) + 1 / (2 * 1)
        np.testing.assert_allclose(
            col(env, "se"),
            [0, 0.5 * math.sqrt(2 / (4 * 2)),
             0.25 * math.sqrt(g), 0.0], atol=1e-12)
        st = env["st"].data[0][0]
        self.assertEqual(float(np.asarray(
            st["NumObservations"]).ravel()[0]), 4.0)
        self.assertEqual(float(np.asarray(
            st["NumEvents"]).ravel()[0]), 4.0)
        self.assertEqual(float(np.asarray(
            st["Median"]).ravel()[0]), 1.0)
        # Unweighted core form unchanged.
        env = run("[S,x]=kmfit([1 2 3 4],[0 0 1 0])")
        np.testing.assert_allclose(col(env, "S"),
                                   [1, 0.75, 0.5, 0.0])
        with self.assertRaises(Exception):
            run("[S,x]=kmfit([1 2 3],'Frequency',[1.5 1 1])")

    def test_exact_regression(self):
        env = run("[f,x]=ecdf([3 1 2 2])")
        np.testing.assert_allclose(col(env, "x"), [1, 1, 2, 3])
        np.testing.assert_allclose(col(env, "f"),
                                   [0, 0.25, 0.75, 1.0])
        env = run("[f,x]=ecdf([1 2 3],'Function',"
                  "'cumulative hazard','Censoring',[0 0 1])")
        np.testing.assert_allclose(
            col(env, "f"),
            [0, -math.log(2 / 3), -math.log(1 / 3)],
            atol=1e-12)


if __name__ == "__main__":
    unittest.main()
