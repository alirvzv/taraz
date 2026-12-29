#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1073 guard: dense linear algebra.

Witness: fuzz/fuzz1073.py (seed 10731073) -- 982 runs, 3,707
cases, 29 mismatches, all in the three defect classes D1-D3 below;
the rest of the family (det/inv/trace/rank/cond/rcond/norm values
real and complex, lu/qr/chol/eig/svd/schur/hess/balance invariants
and shapes incl. rectangular/econ/pivot/vector forms, mldivide
square/overdetermined/basic-underdetermined, mrdivide, linsolve,
pinv and rank tolerance boundaries, lsqminnorm, null/orth,
dot/cross/kron, expm/logm/sqrtm/funm, special matrices,
eigs/svds/normest/condest, empty shapes, 21 documented errors)
had 0 mismatches.
Oracle: documented MATLAB semantics computed independently with
NumPy/SciPy, plus Octave 8.4.0 on this machine for class/empty/
error semantics where MATLAB and Octave agree; where they differ
(underdetermined mldivide basic vs minimum-norm, norm p=0/negative,
matrix norm p=3) MATLAB documented semantics govern.  See
fuzz/fuzz1073.py header for the full contract list.

TestLinAlgGreen pins correct behaviour.
TestLinAlgDefects1073 pins D1-D3 as expectedFailure:
  D1 single class dropped (20/20 fuzz cases): class(det(single(
     [2 0;0 3]))) is 'double', MATLAB/Octave 'single'; same for
     norm (vector and matrix), trace, cond, rcond, dot (also
     mixed single/double), cross, logm, schur, hess, null, orth,
     balance, normest, condest, and mixed single/double
     mldivide/mrdivide in either order.  eig/chol/svd/pinv/expm/
     sqrtm/funm/lu/qr/kron/eigs/svds/lsqminnorm/single\\single
     already preserve single.
  D2 polyeig one output returns eigenvectors, not eigenvalues
     (5/5 cases): polyeig([-2],[1]) gives 1, MATLAB 2;
     sort(polyeig([2],[-3],[1])) gives [-1 -1], MATLAB [1;2];
     polyeig([0 -2;1 0],eye(2)) gives a 2x2 eigenvector matrix,
     MATLAB eigenvalues [i*sqrt(2);-i*sqrt(2)].  The two-output
     form [X,e] is correct.
  D3 decomposition object missing (4/4 cases):
     d=decomposition([2 0;0 4]); d\\[2;8] errors
     'undefined function: decomposition', MATLAB [1;2]
     (also the 'chol' type form).
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


class TestLinAlgGreen(unittest.TestCase):
    def assertMat(self, src, expected, tol=1e-9):
        got = np.asarray(val(src), dtype=complex)
        exp = np.asarray(expected, dtype=complex)
        self.assertEqual(got.shape, exp.shape, src)
        np.testing.assert_allclose(got, exp, rtol=tol, atol=tol,
                                   equal_nan=True)

    def test_values(self):
        self.assertMat("y=det([1 2;3 4]);", [[-2.0]])
        self.assertMat("y=inv([1 2;3 4]);", [[-2, 1], [1.5, -0.5]])
        self.assertMat("y=norm([3 4]);", [[5.0]])
        self.assertMat("y=norm([3 -4],-Inf);", [[3.0]])
        self.assertMat("y=norm([1 2;3 4],'fro');", [[np.sqrt(30)]])
        self.assertMat("y=cond(diag([1 0.01]));", [[100.0]])
        self.assertMat("y=rcond(diag([1 0.01]));", [[0.01]])
        self.assertMat("y=rank(diag([1 1e-6]),1e-6);", [[1.0]])
        self.assertMat("y=pinv(diag([1 1e-6]),1e-6);",
                       [[1, 0], [0, 1e6]])
        self.assertMat("y=trace([1 2;3 4]);", [[5.0]])
        self.assertMat("y=dot([1+1i 2],[3 4]);", [[11 - 3j]])
        self.assertMat("y=cross([1 0 0],[0 1 0]);", [[0, 0, 1]])
        self.assertMat("y=kron([1 2],[3;4]);", [[3, 6], [4, 8]])
        self.assertMat("y=expm([0 1;0 0]);", [[1, 1], [0, 1]])
        self.assertMat("y=sqrtm([4 0;0 9]);", [[2, 0], [0, 3]])

    def test_decomposition_invariants(self):
        env = mr.run_source("[L,U,P]=lu([2 1 3;4 3 1]);").env
        L, U, P = (np.asarray(env[k], float) for k in ("L", "U", "P"))
        A = np.array([[2., 1, 3], [4, 3, 1]])
        self.assertEqual(L.shape, (2, 2))
        np.testing.assert_allclose(P @ A, L @ U, atol=1e-12)
        env = mr.run_source("[Q,R]=qr([1 2;3 4;5 6],0);").env
        Q, R = (np.asarray(env[k], float) for k in ("Q", "R"))
        self.assertEqual(Q.shape, (3, 2))
        np.testing.assert_allclose(
            Q @ R, [[1, 2], [3, 4], [5, 6]], atol=1e-12)
        env = mr.run_source("[R,p]=chol([1 2;2 1]);").env
        self.assertEqual(float(np.asarray(env["p"])[0, 0]), 2.0)
        self.assertEqual(np.asarray(env["R"]).shape, (1, 1))
        self.assertMat("y=sort(eig([2 1;1 2]));", [[1.0], [3.0]])
        self.assertMat("y=svd([1 2;3 4]);",
                       np.linalg.svd([[1., 2], [3, 4]],
                                     compute_uv=False).reshape(-1, 1))

    def test_solvers(self):
        self.assertMat("y=[1 2;3 4]\\[5;6];", [[-4.0], [4.5]])
        self.assertMat("y=[1;1;1]\\[2;4;6];", [[4.0]])
        # MATLAB basic solution: at most m nonzeros (Octave differs)
        x = np.asarray(val("y=[1 1]\\2;"), float)
        self.assertAlmostEqual(float((np.array([[1., 1]]) @ x)[0, 0]), 2.0)
        self.assertLessEqual(int(np.sum(np.abs(x) > 1e-9)), 1)
        self.assertMat("y=lsqminnorm([1 1],2);", [[1.0], [1.0]])
        self.assertMat("y=pinv([1 2;2 4]);",
                       [[0.04, 0.08], [0.08, 0.16]])
        self.assertMat("y=size(null(eye(2)));", [[2.0, 0.0]])
        self.assertMat("y=size(orth(zeros(2)));", [[2.0, 0.0]])

    def test_special_and_empty(self):
        self.assertMat("y=magic(3);", [[8, 1, 6], [3, 5, 7], [4, 9, 2]])
        self.assertMat("y=pascal(3);", [[1, 1, 1], [1, 2, 3], [1, 3, 6]])
        self.assertMat("y=hankel([1 2 3],[3 4 5]);",
                       [[1, 2, 3], [2, 3, 4], [3, 4, 5]])
        self.assertMat("y=toeplitz([1 2 3],[1 4 5]);",
                       [[1, 4, 5], [2, 1, 4], [3, 2, 1]])
        self.assertMat("y=det(zeros(0,0));", [[1.0]])
        self.assertMat("y=size(eig(zeros(0,0)));", [[0.0, 1.0]])
        self.assertMat("y=cond([]);", [[0.0]])

    def test_single_regression(self):
        for expr in ("eig(single([2 1;1 2]))",
                     "chol(single([4 2;2 3]))",
                     "svd(single([1 2;3 4]))",
                     "pinv(single([2 0;0 4]))",
                     "expm(single([0 1;0 0]))",
                     "sqrtm(single([4 0;0 9]))",
                     "kron(single([1 2]),single([3 4]))",
                     "single([2 0;0 4])\\single([2;8])"):
            self.assertEqual(val(f"y=class({expr});"), "single", expr)

    def test_polyeig_two_output(self):
        env = mr.run_source("[X,e]=polyeig([0 -2;1 0],eye(2));").env
        e = np.asarray(env["e"], complex).ravel()
        np.testing.assert_allclose(
            np.sort_complex(e),
            np.sort_complex([1.4142135623730951j,
                             -1.4142135623730951j]),
            rtol=1e-9, atol=1e-9)

    def test_errors(self):
        for src in ("y=det([1 2 3;4 5 6]);", "y=eig([1 2 3;4 5 6]);",
                    "y=chol([1 2;2 1]);", "y=norm([1 2;3 4],3);",
                    "y=norm([1 -2],-1);", "y=hadamard(3);",
                    "y=pinv([1 0;0 1],-1);",
                    "y=svd([1 2;3 4],'bogus');"):
            with self.assertRaises(mr.EvalError, msg=src):
                val(src)


class TestLinAlgDefects1073(unittest.TestCase):
    @unittest.expectedFailure
    def test_d1_single_scalar_summaries(self):
        for expr in ("det(single([2 0;0 3]))", "norm(single([3 4]))",
                     "norm(single([1 2;3 4]))",
                     "trace(single([1 2;3 4]))",
                     "cond(single([1 0;0 2]))",
                     "rcond(single([1 0;0 2]))",
                     "dot(single([1 2]),single([3 4]))",
                     "dot(single([1 2]),[3 4])",
                     "cross(single([1 0 0]),single([0 1 0]))",
                     "normest(single([1 2;3 4]))",
                     "condest(single([1 2;3 4]))"):
            self.assertEqual(val(f"y=class({expr});"), "single", expr)

    @unittest.expectedFailure
    def test_d1_single_factors_subspaces(self):
        for expr in ("logm(single([2.718281828459045 0;"
                     "0 2.718281828459045]))",
                     "schur(single([2 1;1 2]))",
                     "hess(single([1 2 3;4 5 6;7 8 9]))",
                     "null(single([1 2;2 4]))",
                     "orth(single([1 2;2 4]))",
                     "balance(single([1 100;0.01 1]))"):
            self.assertEqual(val(f"y=class({expr});"), "single", expr)

    @unittest.expectedFailure
    def test_d1_single_mixed_divide(self):
        for expr in ("single([2 0;0 4])\\[2;8]",
                     "[2 0;0 4]\\single([2;8])",
                     "[2 8]/single([2 0;0 4])"):
            self.assertEqual(val(f"y=class({expr});"), "single", expr)

    @unittest.expectedFailure
    def test_d2_polyeig_one_output(self):
        got = np.asarray(val("y=polyeig([-2],[1]);"), complex)
        self.assertEqual(got.shape, (1, 1))
        self.assertAlmostEqual(got[0, 0], 2.0)
        got = np.asarray(val("y=sort(polyeig([2],[-3],[1]));"), complex)
        np.testing.assert_allclose(got, [[1.0], [2.0]], atol=1e-9)

    @unittest.expectedFailure
    def test_d3_decomposition_object(self):
        got = np.asarray(
            val("d=decomposition([2 0;0 4]); y=d\\[2;8];"), float)
        np.testing.assert_allclose(got, [[1.0], [2.0]], atol=1e-12)


if __name__ == "__main__":
    unittest.main()
