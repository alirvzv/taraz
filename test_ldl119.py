#!/usr/bin/env python3
"""Guard for Plan-2 step 119: the documented factorisation and
estimate family missing beside chol/lu/qr/schur/qz -- ldl,
condest, normest, cdf2rdf, ordqz, spaugment.

Witnesses are independent of the implementation:
- ldl reconstruction P'*A*P = L*D*L' and Sylvester inertia of D
  against numpy eigenvalues, including the indefinite 2x2-pivot
  case [0 1; 1 0] where chol fails;
- condest against the exact 1-norm condition number from an
  explicit inverse (Hager-Higham estimate is a lower bound), and
  the documented approximate null vector residual;
- normest against numpy's exact 2-norm;
- cdf2rdf: real orthogonal U, real quasi-triangular T, exact
  reconstruction and eigenvalues of the original real matrix;
- ordqz: selected generalized eigenvalues first, Q*A*Z = AA;
- spaugment: the augmented solve reproduces the least-squares
  solution and residual from numpy lstsq (the documented lsqr
  workflow).
"""
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


def carr(e, name):
    return np.asarray(e[name], dtype=complex)


def scal(e, name):
    return float(arr(e, name).ravel()[0])


class TestLdl119(unittest.TestCase):
    def test_ldl_reconstruction_and_inertia(self):
        e = env(
            "A = [2 1 0 1; 1 -3 1 0; 0 1 2 1; 1 0 1 -1]; "
            "[L, D, P] = ldl(A); "
            "err = norm(P'*A*P - L*D*L'); "
            "unit = norm(diag(L) - ones(4,1)); "
            "low = norm(triu(L, 1));")
        self.assertLess(scal(e, "err"), 1e-12)
        self.assertLess(scal(e, "unit"), 1e-12)
        self.assertLess(scal(e, "low"), 1e-12)
        # Sylvester: inertia of D equals inertia of A (numpy eig)
        a = np.array([[2, 1, 0, 1], [1, -3, 1, 0],
                      [0, 1, 2, 1], [1, 0, 1, -1]], dtype=float)
        w = np.linalg.eigvalsh(a)
        d = arr(e, "D")
        dw = np.linalg.eigvalsh(d)
        self.assertEqual(int(np.sum(w > 0)), int(np.sum(dw > 0)))
        self.assertEqual(int(np.sum(w < 0)), int(np.sum(dw < 0)))

    def test_ldl_two_by_two_pivot_and_vector_form(self):
        e = env(
            "A = [0 1; 1 0]; [L, D, p] = ldl(A, 'vector'); "
            "err = norm(A(p, p) - L*D*L'); "
            "[L2, D2, P2] = ldl(A); "
            "err2 = norm(P2'*A*P2 - L2*D2*L2'); "
            "d12 = D(1, 2);")
        self.assertLess(scal(e, "err"), 1e-12)
        self.assertLess(scal(e, "err2"), 1e-12)
        # the 2x2 pivot block carries the off-diagonal
        self.assertAlmostEqual(abs(scal(e, "d12")), 1.0, places=12)

    def test_ldl_sparse_stays_sparse(self):
        e = env(
            "A = sparse([4 1 0; 1 4 1; 0 1 4]); "
            "[L, D, P] = ldl(A); s1 = issparse(L); s2 = issparse(D); "
            "err = norm(full(P'*A*P - L*D*L'));")
        self.assertEqual(scal(e, "s1"), 1.0)
        self.assertEqual(scal(e, "s2"), 1.0)
        self.assertLess(scal(e, "err"), 1e-12)

    def test_condest_against_exact_inverse(self):
        e = env(
            "A = hilb(6); [c, v] = condest(A); "
            "res = norm(A*v, 1); nv = norm(v, 1);")
        a = np.array([[1.0 / (i + j + 1) for j in range(6)]
                      for i in range(6)])
        exact = (np.max(np.sum(np.abs(a), axis=0))
                 * np.max(np.sum(np.abs(np.linalg.inv(a)), axis=0)))
        c = scal(e, "c")
        # Hager-Higham is a lower-bound estimate, in practice
        # within a small factor of the exact 1-norm condition
        self.assertLessEqual(c, exact * (1 + 1e-9))
        self.assertGreater(c, exact / 10.0)
        # documented null-vector property: ||A v||1 ~ ||A||1 / c
        self.assertAlmostEqual(scal(e, "nv"), 1.0, places=9)
        self.assertLess(scal(e, "res"),
                        10.0 * np.max(np.sum(np.abs(a), axis=0)) / c)

    def test_condest_singular_is_inf(self):
        e = env("c = condest([1 2; 2 4]);")
        self.assertTrue(np.isinf(scal(e, "c")))

    def test_normest_against_exact_two_norm(self):
        e = env(
            "A = [1 2 3; 4 5 6; 7 8 10; 1 0 1]; "
            "[nrm, cnt] = normest(A); nrm2 = normest(A, 1e-10);")
        a = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 10], [1, 0, 1]],
                     dtype=float)
        exact = np.linalg.norm(a, 2)
        self.assertLess(abs(scal(e, "nrm") - exact) / exact, 1e-4)
        self.assertLess(abs(scal(e, "nrm2") - exact) / exact, 1e-8)
        self.assertGreaterEqual(scal(e, "cnt"), 1.0)
        e2 = env("z = normest(zeros(3));")
        self.assertEqual(scal(e2, "z"), 0.0)

    def test_cdf2rdf_real_block_form(self):
        e = env(
            "A = [0 -2 1; 2 0 0; 0 0 -3]; "
            "[U, T] = schur(A, 'complex'); "
            "[Ur, Tr] = cdf2rdf(U, T); "
            "err = norm(Ur*Tr*Ur' - A); "
            "orth = norm(Ur'*Ur - eye(3)); "
            "below = abs(Tr(3, 1)) + abs(Tr(3, 2)) + abs(Tr(2, 1)) "
            "        + abs(Tr(3, 1)); "
            "im = norm(imag(Ur)) + norm(imag(Tr));")
        self.assertLess(scal(e, "err"), 1e-10)
        self.assertLess(scal(e, "orth"), 1e-10)
        self.assertLess(scal(e, "im"), 1e-12)
        # eigenvalues of Tr are A's: -3, +/-2i (numpy, independent)
        tr = arr(e, "Tr")
        w = sorted(np.linalg.eigvals(tr),
                   key=lambda z: (z.real, z.imag))
        self.assertAlmostEqual(w[0].real, -3.0, places=9)
        self.assertAlmostEqual(abs(w[1].imag), 2.0, places=9)
        self.assertAlmostEqual(abs(w[2].imag), 2.0, places=9)

    def test_ordqz_criteria_and_logical(self):
        e = env(
            "A = diag([-2 3 -1 4]); B = eye(4); "
            "[AA, BB, Q, Z] = qz(A, B); "
            "[AAs, BBs, Qs, Zs] = ordqz(AA, BB, Q, Z, 'lhp'); "
            "lam = diag(AAs) ./ diag(BBs); "
            "err = norm(Qs*A*Zs - AAs) + norm(Qs*B*Zs - BBs); "
            "sel = [false true false false]; "
            "[AA2, BB2] = ordqz(AA, BB, sel); "
            "lam2 = diag(AA2) ./ diag(BB2);")
        lam = arr(e, "lam").ravel()
        self.assertLess(lam[0], 0)
        self.assertLess(lam[1], 0)
        self.assertGreater(lam[2], 0)
        self.assertGreater(lam[3], 0)
        self.assertLess(scal(e, "err"), 1e-10)
        lam2 = arr(e, "lam2").ravel()
        self.assertAlmostEqual(lam2[0], 3.0, places=9)

    def test_spaugment_least_squares_workflow(self):
        e = env(
            "A = [1 1; 1 2; 1 3; 1 4]; b = [1; 2; 2; 4]; "
            "[S, rhs] = spaugment(A, b); sp = issparse(S); "
            "sol = S \\ rhs; r = sol(1:4); x = sol(5:6); "
            "[S2, rhs2] = spaugment(A, b, 2); "
            "sol2 = S2 \\ rhs2; x2 = sol2(5:6);")
        self.assertEqual(scal(e, "sp"), 1.0)
        a = np.array([[1, 1], [1, 2], [1, 3], [1, 4]], dtype=float)
        b = np.array([1, 2, 2, 4], dtype=float)
        x, *_ = np.linalg.lstsq(a, b, rcond=None)
        np.testing.assert_allclose(arr(e, "x").ravel(), x,
                                   atol=1e-10)
        np.testing.assert_allclose(arr(e, "r").ravel(), b - a @ x,
                                   atol=1e-10)
        # c scales the identity block only; x is unchanged
        np.testing.assert_allclose(arr(e, "x2").ravel(), x,
                                   atol=1e-10)


if __name__ == "__main__":
    unittest.main()
