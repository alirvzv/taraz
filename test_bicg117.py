#!/usr/bin/env python3
"""Guard for Plan-2 step 117: bicg, cgs, qmr, tfqmr -- the four
documented MATLAB iterative solvers still missing beside pcg,
gmres, bicgstab, minres, symmlq and lsqr.

Witnesses are independent of the implementation:
- a nonsymmetric tridiagonal system with known exact solution
  ones (b = sum(A,2)), cross-checked against SciPy's own
  bicg/cgs/qmr/tfqmr on the identical matrix;
- small systems with closed-form solutions, a diagonal
  preconditioner and its M1*M2 split, function-handle operators
  (bicg/qmr handles receive 'transp' as documented), an exact
  initial guess, a singular preconditioner (flag 2) and
  maxit = 0 (flag 1).
"""
import unittest

import numpy as np
from scipy.sparse.linalg import bicg as sp_bicg
from scipy.sparse.linalg import cgs as sp_cgs
from scipy.sparse.linalg import qmr as sp_qmr
from scipy.sparse.linalg import tfqmr as sp_tfqmr

from mr import run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


def scal(e, name):
    return float(arr(e, name).ravel()[0])


NAMES = ("bicg", "cgs", "qmr", "tfqmr")
SP = {"bicg": sp_bicg, "cgs": sp_cgs, "qmr": sp_qmr,
      "tfqmr": sp_tfqmr}


def nonsym(n=60):
    a = (np.diag(4.0 * np.ones(n)) + np.diag(-np.ones(n - 1), 1)
         + np.diag(-2.0 * np.ones(n - 1), -1))
    return a, a @ np.ones(n)


SRC = ("n = 60; on = ones(n, 1); "
       "A = spdiags([-2*on 4*on -on], -1:1, n, n); "
       "b = sum(A, 2); ")


class TestNonsymmetricKnownSolution(unittest.TestCase):
    def test_all_four_converge_to_ones(self):
        a, b = nonsym()
        for name in NAMES:
            with self.subTest(name=name):
                e = env(SRC + f"[x, flag, relres, iter, resvec] "
                        f"= {name}(A, b, 1e-10, 200);")
                self.assertEqual(scal(e, "flag"), 0)
                self.assertLessEqual(scal(e, "relres"), 1e-10)
                np.testing.assert_allclose(
                    arr(e, "x").ravel(), np.ones(60), atol=1e-7)
                rv = arr(e, "resvec").ravel()
                self.assertAlmostEqual(rv[0], np.linalg.norm(b),
                                       places=9)
                self.assertEqual(rv.size, int(scal(e, "iter")) + 1)
                # Independent implementation, same matrix: SciPy
                # must also converge to the known solution.
                xs, info = SP[name](a, b, tol=1e-10, atol=0, maxiter=500)
                self.assertEqual(info, 0)
                np.testing.assert_allclose(xs, np.ones(60),
                                           atol=1e-6)


class TestContracts(unittest.TestCase):
    def test_small_exact(self):
        # A = [3 2; 1 -1], b = [2; 4] -> x = [2; -2]
        for name in NAMES:
            with self.subTest(name=name):
                e = env(f"[x, flag] = {name}([3 2; 1 -1], "
                        "[2; 4], 1e-12, 10);")
                self.assertEqual(scal(e, "flag"), 0)
                np.testing.assert_allclose(
                    arr(e, "x").ravel(),  [2, -2], atol=1e-9)

    def test_preconditioner_and_split(self):
        for name in NAMES:
            with self.subTest(name=name):
                e = env("A = diag([1 10 100]); b = [1; 1; 1]; "
                        f"[x, flag, relres, iter] = {name}(A, b, "
                        "1e-12, 10, diag([1 10 100])); "
                        f"[x2, flag2] = {name}(A, b, 1e-12, 10, "
                        "diag([1 sqrt(10) 10]), "
                        "diag([1 sqrt(10) 10]));")
                self.assertEqual(scal(e, "flag"), 0)
                self.assertEqual(scal(e, "iter"), 1)
                np.testing.assert_allclose(
                    arr(e, "x").ravel(), [1, 0.1, 0.01], atol=1e-12)
                self.assertEqual(scal(e, "flag2"), 0)
                np.testing.assert_allclose(
                    arr(e, "x2").ravel(), [1, 0.1, 0.01],
                    atol=1e-12)

    def test_handle_and_x0(self):
        # bicg/qmr handles are called with 'transp' for A' as
        # documented; cgs/tfqmr are transpose-free.
        e = env("[x1, f1] = bicg(@(v) [3*v(1)+2*v(2); "
                "v(1)-v(2)], [2; 4], 1e-12, 10, [], [], "
                "[2; -2]); "
                "[x2, f2, rr2, it2] = qmr(@afun, [2; 4], "
                "1e-12, 10); "
                "[x3, f3] = bicg(@afun, [2; 4], 1e-12, 10); "
                "function y = afun(v, t); "
                "if nargin < 2; "
                "y = [3*v(1)+2*v(2); v(1)-v(2)]; else; "
                "y = [3*v(1)+v(2); 2*v(1)-v(2)]; end; end")
        self.assertEqual(scal(e, "f1"), 0)
        np.testing.assert_allclose(arr(e, "x1").ravel(),
                                   [2, -2], atol=1e-12)
        self.assertEqual(scal(e, "f2"), 0)
        np.testing.assert_allclose(arr(e, "x2").ravel(),
                                   [2, -2], atol=1e-9)
        self.assertEqual(scal(e, "f3"), 0)
        np.testing.assert_allclose(arr(e, "x3").ravel(),
                                   [2, -2], atol=1e-9)

    def test_flags(self):
        for name in NAMES:
            with self.subTest(name=name):
                e = env(f"[x, f2] = {name}(eye(2), [1; 2], "
                        "1e-6, 10, diag([1 0])); "
                        f"[z, f1, rr1, it1] = {name}(eye(2), "
                        "[1; 2], 1e-12, 0);")
                self.assertEqual(scal(e, "f2"), 2)
                self.assertEqual(scal(e, "f1"), 1)
                self.assertEqual(scal(e, "it1"), 0)

    def test_help(self):
        e = env("h1 = help('bicg'); h2 = help('cgs'); "
                "h3 = help('qmr'); h4 = help('tfqmr');")
        for name, key in zip(NAMES, ("h1", "h2", "h3", "h4")):
            self.assertIn(name, str(e[key]))


if __name__ == "__main__":
    unittest.main()
