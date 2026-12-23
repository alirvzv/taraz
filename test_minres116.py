#!/usr/bin/env python3
"""Guard for Plan-2 step 116: MINRES and SYMMLQ for symmetric
(indefinite) systems, completing the documented iterative-solver
family beside pcg/gmres/bicgstab.

Both were undefined, so the documented MathWorks workflow for a
symmetric indefinite system died at the first call although pcg
(which cannot handle indefinite A) existed.  Witnesses are
documented or closed-form, not the implementation:

- MathWorks symmlq example: A = diag([20:-1:1, -1:-1:-20]),
  b = sum(A,2) (true solution ones); pcg fails on this indefinite
  matrix, symmlq(A,b,1e-6,40) converges at iteration 39 with
  relative residual 1.3e-7.
- MathWorks minres example: n = 400 tridiagonal spdiags([-2 4 -2]),
  b = sum(A,2); default minres stops at iteration 20 (flag 1)
  with relative residual 0.017, and minres(A,b,1e-4,250)
  converges (documented iteration 200, relres 7e-13).
- Small systems with known exact solutions, a diagonal
  preconditioner and its M1*M2 split, a function-handle operator,
  an exact initial guess, a singular preconditioner (flag 2), a
  non-SPD preconditioner (flag 5), maxit = 0 (flag 1), and an
  inconsistent singular system (least-squares stationary point
  A'*r = 0, x = 0).
"""
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


def scal(e, name):
    return float(arr(e, name).ravel()[0])


INDEF = ("A = diag([20:-1:1, -1:-1:-20]); b = sum(A, 2); ")


class TestSymmlqDocumented(unittest.TestCase):
    def test_indefinite_example(self):
        e = env(INDEF + "[x, flag, relres, iter, resvec, resveccg] "
                "= symmlq(A, b, 1e-6, 40);")
        self.assertEqual(scal(e, "flag"), 0)
        self.assertEqual(scal(e, "iter"), 39)
        self.assertLessEqual(scal(e, "relres"), 1e-6)
        # Documented relres is the recurrence estimate 1.3e-7; the
        # true residual with full reorthogonalization is smaller.
        self.assertLessEqual(scal(e, "relres"), 1.3e-7)
        np.testing.assert_allclose(arr(e, "x").ravel(), np.ones(40),
                                   atol=1e-5)
        self.assertEqual(arr(e, "resvec").size, 40)
        self.assertEqual(arr(e, "resveccg").size, 40)

    def test_minres_same_indefinite(self):
        e = env(INDEF + "[x, flag, relres, iter, resvec] "
                "= minres(A, b, 1e-10, 40);")
        self.assertEqual(scal(e, "flag"), 0)
        self.assertLessEqual(scal(e, "iter"), 40)
        np.testing.assert_allclose(arr(e, "x").ravel(), np.ones(40),
                                   atol=1e-8)
        rv = arr(e, "resvec").ravel()
        self.assertEqual(rv.size, int(scal(e, "iter")) + 1)
        # MINRES residual norm is nonincreasing in exact arithmetic.
        self.assertTrue(np.all(np.diff(rv) <= 1e-9 * rv[0]))


class TestMinresDocumented(unittest.TestCase):
    SRC = ("n = 400; on = ones(n, 1); "
           "A = spdiags([-2*on 4*on -2*on], -1:1, n, n); "
           "b = sum(A, 2); ")

    def test_default_stops_at_20(self):
        e = env(self.SRC + "[x, flag, relres, iter] = minres(A, b);")
        self.assertEqual(scal(e, "flag"), 1)
        self.assertEqual(scal(e, "iter"), 20)
        self.assertAlmostEqual(scal(e, "relres"), 0.017, delta=0.002)

    def test_more_iterations_converge(self):
        e = env(self.SRC + "[x, flag, relres, iter] "
                "= minres(A, b, 1e-4, 250);")
        self.assertEqual(scal(e, "flag"), 0)
        self.assertLessEqual(scal(e, "relres"), 1e-4)
        self.assertLessEqual(scal(e, "iter"), 250)
        self.assertEqual(scal(e, "iter"), 200)
        np.testing.assert_allclose(arr(e, "x").ravel(), np.ones(400),
                                   atol=1e-6)


class TestContracts(unittest.TestCase):
    def test_spd_exact_and_resvec(self):
        e = env("A = [4 1; 1 3]; b = [1; 2]; "
                "[x, flag, relres, iter, resvec, resveccg] "
                "= minres(A, b, 1e-12, 10);")
        self.assertEqual(scal(e, "flag"), 0)
        np.testing.assert_allclose(arr(e, "x").ravel(),
                                   [1 / 11, 7 / 11], atol=1e-10)
        rv = arr(e, "resvec").ravel()
        self.assertAlmostEqual(rv[0], np.sqrt(5.0), places=12)
        self.assertEqual(arr(e, "resveccg").size, rv.size)
        # resveccg tracks norm(A'*(b-A*x)); at the exact solution 0.
        self.assertLess(arr(e, "resveccg").ravel()[-1], 1e-9)

    def test_symmlq_spd(self):
        e = env("[x, flag] = symmlq([4 1; 1 3], [1; 2], 1e-12, 10);")
        self.assertEqual(scal(e, "flag"), 0)
        np.testing.assert_allclose(arr(e, "x").ravel(),
                                   [1 / 11, 7 / 11], atol=1e-10)

    def test_preconditioner_and_split(self):
        e = env("A = diag([1 10 100]); b = [1; 1; 1]; "
                "[x, flag, relres, iter] = minres(A, b, 1e-12, 10, "
                "diag([1 10 100])); "
                "[x2, flag2] = symmlq(A, b, 1e-12, 10, "
                "diag([1 sqrt(10) 10]), diag([1 sqrt(10) 10]));")
        self.assertEqual(scal(e, "flag"), 0)
        self.assertEqual(scal(e, "iter"), 1)
        np.testing.assert_allclose(arr(e, "x").ravel(),
                                   [1, 0.1, 0.01], atol=1e-12)
        self.assertEqual(scal(e, "flag2"), 0)
        np.testing.assert_allclose(arr(e, "x2").ravel(),
                                   [1, 0.1, 0.01], atol=1e-12)

    def test_handle_and_x0(self):
        e = env("[x, flag, relres, iter] = minres("
                "@(v) [4*v(1)+v(2); v(1)+3*v(2)], [1; 2], "
                "1e-12, 10, [], [], [1/11; 7/11]);")
        self.assertEqual(scal(e, "flag"), 0)
        self.assertEqual(scal(e, "iter"), 0)
        np.testing.assert_allclose(arr(e, "x").ravel(),
                                   [1 / 11, 7 / 11], atol=1e-12)

    def test_flags(self):
        e = env("[x, f2] = minres(eye(2), [1; 2], 1e-6, 10, "
                "diag([1 0])); "
                "[y, f5] = symmlq(eye(2), [1; 2], 1e-6, 10, -eye(2)); "
                "[z, f1, rr1, it1] = minres(eye(2), [1; 2], "
                "1e-12, 0); "
                "[w, f4, rr4] = minres(diag([1 0]), [0; 1], "
                "1e-12, 10);")
        self.assertEqual(scal(e, "f2"), 2)
        self.assertEqual(scal(e, "f5"), 5)
        self.assertEqual(scal(e, "f1"), 1)
        self.assertEqual(scal(e, "it1"), 0)
        # Singular inconsistent: x = 0 is the least-squares point
        # (A'*r = 0 exactly), so this converges with CG residual 0.
        self.assertEqual(scal(e, "f4"), 0)
        self.assertAlmostEqual(scal(e, "rr4"), 0.0, places=12)
        np.testing.assert_allclose(arr(e, "w").ravel(), [0, 0],
                                   atol=1e-12)

    def test_help(self):
        e = env("h1 = help('minres'); h2 = help('symmlq');")
        self.assertIn("minres", str(e["h1"]))
        self.assertIn("symmlq", str(e["h2"]))


if __name__ == "__main__":
    unittest.main()
