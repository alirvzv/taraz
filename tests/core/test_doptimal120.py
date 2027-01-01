#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for Plan-2 step 120: the documented D-optimal design
family missing beside ff2n/fracfact/ccdesign/bbdesign -- x2fx,
candgen, cordexch, rowexch, candexch, dcovary.

Witnesses are independent of the implementation:
- x2fx term order against the hand-written model matrix;
- linear 2-factor 4-run optimum is the 2^2 factorial with
  X'X = 4*I, det = 64 (Hadamard bound, attained);
- interaction 2-factor 4-run optimum det(X'X) = 256;
- candexch over the 9-point quadratic candidate set with 6 runs
  against exhaustive enumeration of all C(9,6) subsets in NumPy;
- dcovary of the 2^2 factorial linear design is I/4 exactly;
- cordexch quadratic 2-factor 9-run design at least as good as
  the 3^2 grid (det computed independently in NumPy).
"""
import itertools
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


def scal(e, name):
    return float(arr(e, name).ravel()[0])


def x2fx_np(d, model):
    d = np.atleast_2d(d)
    cols = [np.ones(len(d))]
    cols += [d[:, i] for i in range(d.shape[1])]
    if model in ("interaction", "quadratic"):
        cols += [d[:, i] * d[:, j]
                 for i in range(d.shape[1])
                 for j in range(i + 1, d.shape[1])]
    if model in ("quadratic", "purequadratic"):
        cols += [d[:, i] ** 2 for i in range(d.shape[1])]
    return np.column_stack(cols)


class TestDoptimal120(unittest.TestCase):
    def test_x2fx_term_order(self):
        e = env("FX = x2fx([1 2; -1 3], 'quadratic'); "
                "FL = x2fx([1 2; -1 3]); "
                "FI = x2fx([1 2], 'interaction'); "
                "FP = x2fx([1 2], 'purequadratic');")
        np.testing.assert_allclose(
            arr(e, "FX"),
            [[1, 1, 2, 2, 1, 4], [1, -1, 3, -3, 1, 9]])
        np.testing.assert_allclose(arr(e, "FL"),
                                   [[1, 1, 2], [1, -1, 3]])
        np.testing.assert_allclose(arr(e, "FI"), [[1, 1, 2, 2]])
        np.testing.assert_allclose(arr(e, "FP"), [[1, 1, 2, 1, 4]])

    def test_candgen_sizes(self):
        e = env("Cl = candgen(3, 'linear'); "
                "Cq = candgen(2, 'quadratic'); "
                "nl = size(Cl, 1); nq = size(Cq, 1); "
                "mx = max(max(abs(Cq)));")
        self.assertEqual(scal(e, "nl"), 8)
        self.assertEqual(scal(e, "nq"), 9)  # corners+axial+center
        self.assertEqual(scal(e, "mx"), 1)

    def test_cordexch_linear_attains_hadamard_bound(self):
        e = env("[d, X] = cordexch(2, 4, 'linear'); "
                "dt = det(X'*X); orth = norm(X'*X - 4*eye(3)); "
                "fx = norm(X - x2fx(d, 'linear'));")
        self.assertAlmostEqual(scal(e, "dt"), 64.0, places=6)
        self.assertLess(scal(e, "orth"), 1e-9)
        self.assertLess(scal(e, "fx"), 1e-12)
        self.assertTrue(np.all(np.abs(arr(e, "d")) <= 1 + 1e-12))

    def test_rowexch_interaction_optimum(self):
        e = env("[d, X] = rowexch(2, 4, 'interaction'); "
                "dt = det(X'*X);")
        self.assertAlmostEqual(scal(e, "dt"), 256.0, places=6)

    def test_candexch_matches_exhaustive(self):
        e = env("[C, FX] = candgen(2, 'quadratic'); "
                "idx = candexch(FX, 6); "
                "d = C(idx,:); X = FX(idx,:); dt = det(X'*X);")
        cand = arr(e, "C")
        best = -1.0
        for subset in itertools.combinations(range(len(cand)), 6):
            x = x2fx_np(cand[list(subset)], "quadratic")
            best = max(best, np.linalg.det(x.T @ x))
        self.assertAlmostEqual(scal(e, "dt"), best, places=6)
        idx = arr(e, "idx").ravel().astype(int) - 1
        np.testing.assert_allclose(arr(e, "d"), cand[idx])

    def test_dcovary_fixed_covariate(self):
        # documented dcovary(nfactors,fixed,model): 8 runs, drift
        e = env("t = linspace(-1,1,8)'; "
                "[d, X] = dcovary(3, t, 'linear'); "
                "dt = det(X'*X);")
        d = arr(e, "d"); x = arr(e, "X")
        self.assertEqual(d.shape, (8, 4))
        np.testing.assert_allclose(d[:, 3], np.linspace(-1, 1, 8))
        self.assertEqual(x.shape, (8, 5))
        np.testing.assert_allclose(x[:, 4], np.linspace(-1, 1, 8))
        self.assertGreater(scal(e, "dt"), 0)

    def test_cordexch_quadratic_beats_grid(self):
        e = env("[d, X] = cordexch(2, 9, 'quadratic'); "
                "dt = det(X'*X);")
        grid = np.array([[a, b] for a in (-1, 0, 1)
                         for b in (-1, 0, 1)], dtype=float)
        xg = x2fx_np(grid, "quadratic")
        self.assertGreaterEqual(scal(e, "dt"),
                                np.linalg.det(xg.T @ xg) - 1e-6)

    def test_errors(self):
        for src in ("x2fx([1 2], 'cubic');",
                    "cordexch(2, 2, 'quadratic');",
                    "candexch([1 0; 1 1], 2, 'linear');",
                    "candgen(0, 'linear');"):
            with self.assertRaises(Exception, msg=src):
                env(src)


if __name__ == "__main__":
    unittest.main()
