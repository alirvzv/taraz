#!/usr/bin/env python3
"""Guard: rectangle intersection area (rectint) and polyline
intersection points (polyxpoly).

Both were undefined although polyarea/inpolygon/convhull exist, so
the documented overlap workflow died at the first call.  Witnesses:
the documented rectint example (rectint([0 0 3 3],[2 2 3 3]) = 1,
matrix form giving one area per pair), analytic geometry
(containment, edge-touch, collinear overlap endpoints), and
independent NumPy recomputation inside this file (interval overlap
for rectint; parametric linear solve for polyxpoly, a different
method from the module's orientation predicates).
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def val(src, name="x"):
    return np.asarray(run_source(src).env[name], dtype=float)


def env(src):
    return run_source(src).env


class TestRectint(unittest.TestCase):
    def test_documented_example(self):
        x = val("x = rectint([0 0 3 3], [2 2 3 3]);")
        self.assertEqual(x.shape, (1, 1))
        self.assertAlmostEqual(x[0, 0], 1.0)

    def test_matrix_form(self):
        # Documented m-by-n form: one area per pair of rectangles.
        x = val("x = rectint([0 0 3 3; 1 1 3 3], [2 2 3 3]);")
        self.assertEqual(x.shape, (2, 1))
        np.testing.assert_allclose(x.ravel(), [1.0, 4.0])
        y = val("x = rectint([0 0 2 2], [0 0 1 1; 1 1 2 2; 5 5 1 1]);")
        self.assertEqual(y.shape, (1, 3))
        np.testing.assert_allclose(y.ravel(), [1.0, 1.0, 0.0])

    def test_disjoint_touching_contained_identity(self):
        self.assertEqual(val("x = rectint([0 0 1 1], [2 2 1 1]);")[0, 0], 0.0)
        # Sharing an edge or a corner is zero area.
        self.assertEqual(val("x = rectint([0 0 1 1], [1 0 1 1]);")[0, 0], 0.0)
        self.assertEqual(val("x = rectint([0 0 1 1], [1 1 1 1]);")[0, 0], 0.0)
        self.assertAlmostEqual(
            val("x = rectint([0 0 10 10], [2 3 4 5]);")[0, 0], 20.0)
        self.assertAlmostEqual(
            val("x = rectint([1.5 -2 3.25 4], [1.5 -2 3.25 4]);")[0, 0],
            13.0)
        # Zero width/height rectangles have zero overlap.
        self.assertEqual(val("x = rectint([0 0 0 5], [0 0 5 5]);")[0, 0], 0.0)

    def test_independent_numpy_recomputation(self):
        rng = np.random.default_rng(20261223)
        A = np.column_stack([rng.uniform(-5, 5, 7), rng.uniform(-5, 5, 7),
                             rng.uniform(0, 4, 7), rng.uniform(0, 4, 7)])
        B = np.column_stack([rng.uniform(-5, 5, 5), rng.uniform(-5, 5, 5),
                             rng.uniform(0, 4, 5), rng.uniform(0, 4, 5)])
        want = np.zeros((7, 5))
        for i, a in enumerate(A):
            for j, b in enumerate(B):
                w = max(0.0, min(a[0] + a[2], b[0] + b[2])
                        - max(a[0], b[0]))
                h = max(0.0, min(a[1] + a[3], b[1] + b[3])
                        - max(a[1], b[1]))
                want[i, j] = w * h
        fmt = lambda M: "[" + "; ".join(
            " ".join(repr(v) for v in row) for row in M) + "]"
        got = val(f"x = rectint({fmt(A)}, {fmt(B)});")
        np.testing.assert_allclose(got, want, rtol=1e-12, atol=1e-12)

    def test_nan_propagates(self):
        x = val("x = rectint([0 0 NaN 3; 0 0 3 3], [2 2 3 3]);")
        self.assertTrue(np.isnan(x[0, 0]))
        self.assertAlmostEqual(x[1, 0], 1.0)

    def test_errors(self):
        for src in ("x = rectint([0 0 3], [2 2 3 3]);",
                    "x = rectint([0 0 -1 3], [2 2 3 3]);",
                    "x = rectint([0 0 3 -1], [2 2 3 3]);",
                    "x = rectint([0 0 3 3]);",
                    "x = rectint('a', [2 2 3 3]);"):
            with self.assertRaises(EvalError, msg=src):
                run_source(src)


def points(src):
    e = env(src)
    xi = np.asarray(e["xi"], dtype=float).ravel()
    yi = np.asarray(e["yi"], dtype=float).ravel()
    return sorted(zip(np.round(xi, 10), np.round(yi, 10)))


class TestPolyxpoly(unittest.TestCase):
    def test_crossing_diagonals_and_index(self):
        e = env("[xi, yi, ii] = polyxpoly([0 1], [0 1], [0 1], [1 0]);")
        np.testing.assert_allclose(np.asarray(e["xi"], float).ravel(), [0.5])
        np.testing.assert_allclose(np.asarray(e["yi"], float).ravel(), [0.5])
        np.testing.assert_allclose(np.asarray(e["ii"], float), [[1, 1]])

    def test_two_squares(self):
        got = points("[xi, yi] = polyxpoly([0 1 1 0 0], [0 0 1 1 0], "
                     "[0.5 1.5 1.5 0.5 0.5], [0.5 0.5 1.5 1.5 0.5]);")
        self.assertEqual(got, [(0.5, 1.0), (1.0, 0.5)])

    def test_no_intersection_empty(self):
        e = env("[xi, yi, ii] = polyxpoly([0 1], [0 0], [0 1], [1 1]);")
        self.assertEqual(np.asarray(e["xi"]).size, 0)
        self.assertEqual(np.asarray(e["yi"]).size, 0)
        self.assertEqual(np.asarray(e["ii"]).size, 0)

    def test_nan_separated_parts(self):
        # Two disjoint segments in the first polyline, one crossing.
        got = points("[xi, yi] = polyxpoly([0 2 NaN 0 2], "
                     "[0 2 NaN 3 3], [0 2], [2 0]);")
        self.assertEqual(got, [(1.0, 1.0)])

    def test_endpoint_touch_once(self):
        # Shared vertex of two segments of the first polyline counts once.
        got = points("[xi, yi] = polyxpoly([0 1 2], [0 1 0], "
                     "[1 1], [0 2]);")
        self.assertEqual(got, [(1.0, 1.0)])

    def test_collinear_overlap_endpoints(self):
        got = points("[xi, yi] = polyxpoly([0 3], [0 0], [1 2], [0 0]);")
        self.assertEqual(got, [(1.0, 0.0), (2.0, 0.0)])

    def test_independent_parametric_recomputation(self):
        rng = np.random.default_rng(7)
        P = rng.uniform(-3, 3, (9, 2))
        Q = rng.uniform(-3, 3, (8, 2))
        want = []
        for i in range(len(P) - 1):
            for j in range(len(Q) - 1):
                d1, d2 = P[i + 1] - P[i], Q[j + 1] - Q[j]
                M = np.column_stack([d1, -d2])
                if abs(np.linalg.det(M)) < 1e-9:
                    continue
                t, s = np.linalg.solve(M, Q[j] - P[i])
                if -1e-12 <= t <= 1 + 1e-12 and -1e-12 <= s <= 1 + 1e-12:
                    p = P[i] + t * d1
                    want.append((round(p[0], 8), round(p[1], 8)))
        fmt = lambda v: "[" + " ".join(repr(x) for x in v) + "]"
        got = points(f"[xi, yi] = polyxpoly({fmt(P[:,0])}, {fmt(P[:,1])}, "
                     f"{fmt(Q[:,0])}, {fmt(Q[:,1])});")
        got = [(round(a, 8), round(b, 8)) for a, b in got]
        self.assertEqual(got, sorted(set(want)))

    def test_errors(self):
        for src in ("[xi, yi] = polyxpoly([0 1], [0], [0 1], [1 0]);",
                    "[xi, yi] = polyxpoly([0 1], [0 1], [0 1]);",
                    "[xi, yi] = polyxpoly([0 1+1i], [0 1], [0 1], [1 0]);"):
            with self.assertRaises(EvalError, msg=src):
                run_source(src)


if __name__ == "__main__":
    unittest.main()
