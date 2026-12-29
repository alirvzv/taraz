#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for rref (issue #10).

MathWorks contract (rref page), the scope implemented here:
- R = rref(A): reduced row echelon form by Gauss-Jordan
  elimination with partial pivoting.
- [R, p] = rref(A): p is the row vector of 1-based pivot
  column indices; length(p) estimates the rank.
- rref(A, tol): a column whose largest candidate pivot has
  magnitude at most tol is treated as zero and skipped; the
  default tol is max(size(A)) * eps * norm(A, inf).

Witness: the acceptance cases from the issue (rref([1 2; 3 4])
is eye(2); a rank-deficient textbook matrix with its pivot
indices) and agreement with an independent exact rational
reference -- Gauss-Jordan over fractions.Fraction, sharing no
code with the builtin -- on seeded random small integer
matrices, rectangular and rank-deficient ones included.  The
exact RREF is unique, so the reference needs no pivoting rule
in common with the implementation.
"""
import random
import unittest
from fractions import Fraction

import numpy as np

import mr
from mr import run_source


def env(src):
    return run_source(src).env


def literal(mat):
    rows = [" ".join(str(int(x)) for x in row) for row in mat]
    return "[" + "; ".join(rows) + "]"


def rational_rref(mat):
    """Exact RREF over the rationals; returns (rows, pivots)
    with rows as floats and pivots 1-based."""
    a = [[Fraction(x) for x in row] for row in mat]
    m = len(a)
    n = len(a[0]) if m else 0
    pivots = []
    i = 0
    for j in range(n):
        if i >= m:
            break
        k = next((r for r in range(i, m) if a[r][j] != 0), None)
        if k is None:
            continue
        a[i], a[k] = a[k], a[i]
        piv = a[i][j]
        a[i] = [x / piv for x in a[i]]
        for r in range(m):
            if r != i and a[r][j] != 0:
                factor = a[r][j]
                a[r] = [x - factor * y for x, y in zip(a[r], a[i])]
        pivots.append(j + 1)
        i += 1
    return [[float(x) for x in row] for row in a], pivots


class TestRref986(unittest.TestCase):
    def test_registered(self):
        self.assertIn("rref", mr.BUILTINS)
        self.assertIn("rref", mr.BUILTIN_HELP)

    def test_acceptance_full_rank_is_eye(self):
        e = env("[R, p] = rref([1 2; 3 4]);")
        np.testing.assert_allclose(e["R"], np.eye(2),
                                   rtol=0, atol=1e-12)
        np.testing.assert_array_equal(e["p"], [[1.0, 2.0]])

    def test_single_output(self):
        e = env("R = rref([1 2; 3 4]);")
        np.testing.assert_allclose(e["R"], np.eye(2),
                                   rtol=0, atol=1e-12)

    def test_rank_deficient_textbook(self):
        # second row is twice the first: rank 2, pivots 1 and 2
        e = env("[R, p] = rref([1 2 3; 2 4 6; 1 1 1]);")
        np.testing.assert_allclose(
            e["R"],
            [[1, 0, -1], [0, 1, 2], [0, 0, 0]],
            rtol=0, atol=1e-12)
        np.testing.assert_array_equal(e["p"], [[1.0, 2.0]])

    def test_rectangular_wide_and_tall(self):
        e = env("[R, p] = rref([1 2 3 4; 2 4 6 8]);")
        np.testing.assert_allclose(
            e["R"], [[1, 2, 3, 4], [0, 0, 0, 0]],
            rtol=0, atol=1e-12)
        np.testing.assert_array_equal(e["p"], [[1.0]])
        e = env("[R, p] = rref([1 2; 3 4; 5 6]);")
        np.testing.assert_allclose(
            e["R"], [[1, 0], [0, 1], [0, 0]],
            rtol=0, atol=1e-12)
        np.testing.assert_array_equal(e["p"], [[1.0, 2.0]])

    def test_skipped_column_pivots(self):
        # first column is zero: the pivot lands in column 2
        e = env("[R, p] = rref([0 2 4; 0 1 1]);")
        np.testing.assert_allclose(
            e["R"], [[0, 1, 0], [0, 0, 1]],
            rtol=0, atol=1e-12)
        np.testing.assert_array_equal(e["p"], [[2.0, 3.0]])

    def test_zero_and_scalar_and_empty(self):
        e = env("[R, p] = rref(zeros(2, 3));")
        np.testing.assert_array_equal(e["R"], np.zeros((2, 3)))
        self.assertEqual(e["p"].shape, (1, 0))
        e = env("[R, p] = rref(5);")
        np.testing.assert_array_equal(e["R"], [[1.0]])
        np.testing.assert_array_equal(e["p"], [[1.0]])
        e = env("[R, p] = rref(0);")
        np.testing.assert_array_equal(e["R"], [[0.0]])
        self.assertEqual(e["p"].shape, (1, 0))
        e = env("[R, p] = rref(zeros(0, 3));")
        self.assertEqual(e["R"].shape, (0, 3))
        self.assertEqual(e["p"].shape, (1, 0))
        e = env("[R, p] = rref(zeros(3, 0));")
        self.assertEqual(e["R"].shape, (3, 0))
        self.assertEqual(e["p"].shape, (1, 0))

    def test_partial_pivoting(self):
        # without the row swap the 1e-20 pivot wrecks the result
        e = env("[R, p] = rref([1e-20 1; 1 1]);")
        np.testing.assert_allclose(e["R"], np.eye(2),
                                   rtol=0, atol=1e-12)
        np.testing.assert_array_equal(e["p"], [[1.0, 2.0]])

    def test_explicit_tol(self):
        # 1e-12 pivot: kept at the default tol, dropped at 1e-9
        e = env("[R, p] = rref([1 0; 0 1e-12]);")
        np.testing.assert_allclose(e["R"], np.eye(2),
                                   rtol=0, atol=1e-12)
        e = env("[R, p] = rref([1 0; 0 1e-12], 1e-9);")
        np.testing.assert_allclose(
            e["R"], [[1, 0], [0, 0]], rtol=0, atol=1e-12)
        np.testing.assert_array_equal(e["p"], [[1.0]])
        # a pivot exactly at tol is treated as zero (<= tol)
        e = env("[R, p] = rref(2, 2);")
        np.testing.assert_array_equal(e["R"], [[0.0]])
        self.assertEqual(e["p"].shape, (1, 0))
        e = env("[R, p] = rref(2, 1.5);")
        np.testing.assert_array_equal(e["R"], [[1.0]])
        np.testing.assert_array_equal(e["p"], [[1.0]])

    def test_complex_logical_sparse(self):
        e = env("[R, p] = rref([2i 4]);")
        np.testing.assert_allclose(e["R"], [[1, -2j]],
                                   rtol=0, atol=1e-12)
        np.testing.assert_array_equal(e["p"], [[1.0]])
        e = env("R = rref([true false; false true]);")
        np.testing.assert_allclose(e["R"], np.eye(2),
                                   rtol=0, atol=1e-12)
        e = env("R = rref(sparse([1 2; 3 4]));"
                " s = issparse(R); F = full(R);")
        self.assertEqual(float(np.asarray(e["s"]).ravel()[0]), 1.0)
        np.testing.assert_allclose(e["F"], np.eye(2),
                                   rtol=0, atol=1e-12)

    def test_random_integer_matrices_match_rational(self):
        rng = random.Random(986)
        shapes = [(1, 1), (1, 4), (4, 1), (2, 3), (3, 2),
                  (4, 4), (5, 3), (3, 5), (4, 6), (6, 4)]
        cases = 0
        for m, n in shapes:
            for trial in range(12):
                mat = [[rng.randint(-3, 3) for _ in range(n)]
                       for _ in range(m)]
                if trial % 3 == 2 and m >= 3:
                    # rank-deficient by construction
                    mat[-1] = [x + 2 * y for x, y
                               in zip(mat[0], mat[1])]
                if trial % 4 == 3 and n >= 2:
                    mat = [row[:1] + [0] + row[2:] for row in mat]
                want_r, want_p = rational_rref(mat)
                e = env(f"[R, p] = rref({literal(mat)});")
                np.testing.assert_allclose(
                    e["R"], want_r, rtol=0, atol=1e-9,
                    err_msg=f"mat={mat}")
                self.assertEqual(
                    [int(x) for x in np.asarray(e["p"]).ravel()],
                    want_p, f"mat={mat}")
                cases += 1
        self.assertEqual(cases, 120)

    def test_errors(self):
        for src in (
                "R = rref();",
                "R = rref([1 2], 1, 2);",
                "R = rref('abc');",
                "R = rref([1 2], -1);",
                "R = rref([1 2], NaN);",
                "R = rref([1 2], Inf);",
                "R = rref([1 2], [1 2]);",
                "R = rref(zeros(2, 2, 2));",
                "[a, b, c] = rref([1 2; 3 4]);",
                ):
            with self.assertRaises(Exception, msg=src):
                env(src)


if __name__ == "__main__":
    unittest.main()
