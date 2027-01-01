#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1218 guard: polynomial family (Lane 2).

Witness: fuzz/fuzz1218.py (seed 12181218) -- 1,270 cases, 6,842
compared elements, 130 mismatches in 4 defect classes (D01-D04),
every case in each defect class failing.
Green with 0 mismatches (1,140 cases): S01 polyval finite
(scalar/matrix/complex/column-p/empty-x), S02 roots as sets vs
numpy.roots, poly of root vectors vs numpy.poly, poly of matrices
vs Faddeeva-LeVerrier, leading/trailing zeros, poly(roots(p))
roundtrip; S03 conv full/same (odd kernel)/valid and orientation,
deconv vs long division, convmtx layout; S04 polyder single/
product/quotient, polyint with k, derivative-of-integral
roundtrip; S05 polyfit vs lstsq, S.df/S.normr, mu centering,
polyval delta vs the documented prediction-error formula,
polyval(p,x,[],mu); S06 residue forward from constructed partial
fractions (distinct, conjugate-pair and repeated poles, direct
term), residue inverse, residuez vs scipy, tf2zp, cplxpair
pairing; S07 polyarea shoelace/dim/NaN-separated, inpolygon in/on
vs ray casting, compan layout, polyvalm, polyeig two-output
residuals and diagonal eigenvalue sets; S08 conv2 full/same/
valid/separable and convn (incl. 3-D) vs scipy.signal.
Doc-proven defects (documented MATLAB semantics, no live MATLAB):
  D01 polyval(p, +/-Inf) returns NaN for every p, including a
      constant polynomial and zero-leading coefficients; the
      Horner limit is the constant, 0 for the zero polynomial, or
      signed Inf by leading coefficient and degree parity (40).
  D02 e = polyeig(A0,A1,...) returns the eigenvector matrix X
      instead of the eigenvalue column vector (35).
  D03 mpoles (Signal Processing) is undefined; single/repeated
      poles and the tol form should return the poles (30).
  D04 compan of a degree-0 polynomial errors instead of returning
      the 0x0 empty companion matrix (25).
Not asserted: 'same' centering for even-length kernels, pole/root
ordering, S.R entries, polyfit degree >= points, delta at df=0,
deconv column orientation, self-intersecting polyarea, error text.
Fixes belong in mr.py / ext registrations owned by other lanes, so
the defects are pinned here as expectedFailure, unfixed.
"""
import unittest

import numpy as np

import mr


def arr(src, var="y"):
    return np.asarray(mr.run_source(src).env[var], dtype=complex)


def scalar(src, var="y"):
    return complex(arr(src, var).ravel()[0])


class TestPolyGreen1218(unittest.TestCase):
    def test_polyval_roots_poly(self):
        self.assertEqual(scalar("y=polyval([1,2,3],2);"), 11)
        self.assertEqual(scalar("y=polyval([1,2,3],1+1i);"), 5 + 4j)
        np.testing.assert_allclose(
            arr("y=polyval([1,2,3],[0,1;2,3]);"), [[3, 6], [11, 18]])
        np.testing.assert_allclose(
            np.sort(arr("y=roots([1,-3,2]);").ravel().real), [1, 2])
        np.testing.assert_allclose(
            arr("y=poly([1,2,3]);"), [[1, -6, 11, -6]])
        np.testing.assert_allclose(
            arr("y=poly([0,1;-2,-3]);"), [[1, 3, 2]])
        np.testing.assert_allclose(
            arr("y=poly(roots([2,-6,4]));"), [[1, -3, 2]], atol=1e-9)

    def test_conv_deconv_convmtx(self):
        np.testing.assert_allclose(
            arr("y=conv([1,2],[3,4]);"), [[3, 10, 8]])
        np.testing.assert_allclose(
            arr("y=conv([1;2],[3;4]);"), [[3], [10], [8]])
        np.testing.assert_allclose(
            arr("y=conv([1,2,3],[1,1,1],'same');"), [[3, 6, 5]])
        np.testing.assert_allclose(
            arr("y=conv([1,2,3,4],[1,1],'valid');"), [[3, 5, 7]])
        env = mr.run_source("[q,r]=deconv([1,2,3],[1,1]);").env
        np.testing.assert_allclose(env["q"], [[1, 1]])
        np.testing.assert_allclose(env["r"], [[0, 0, 2]])
        np.testing.assert_allclose(
            arr("y=convmtx([1,2,3],2);"),
            [[1, 0], [2, 1], [3, 2], [0, 3]])

    def test_polyder_polyint(self):
        np.testing.assert_allclose(arr("y=polyder([1,2,3]);"), [[2, 2]])
        np.testing.assert_allclose(
            arr("y=polyder([1,2],[3,4]);"), [[6, 10]])
        env = mr.run_source("[num,den]=polyder([1,0],[1,1]);").env
        np.testing.assert_allclose(env["num"], [[1]])
        np.testing.assert_allclose(env["den"], [[1, 2, 1]])
        np.testing.assert_allclose(
            arr("y=polyint([1,2,3],5);"), [[1 / 3, 1, 3, 5]])
        np.testing.assert_allclose(
            arr("y=polyder(polyint([1,2,3]));"), [[1, 2, 3]])

    def test_polyfit_delta_mu(self):
        np.testing.assert_allclose(
            arr("y=polyfit([0,1,2,3],[1,2,4,8],2);"),
            [[0.75, 0.05, 1.05]], atol=1e-12)
        env = mr.run_source(
            "[p,S]=polyfit([0,1,2,3],[1,2,4,8],2);"
            "[y,d]=polyval(p,1.5,S);").env
        self.assertAlmostEqual(float(env["y"][0, 0]), 2.8125, places=12)
        self.assertAlmostEqual(float(env["d"][0, 0]), 0.28641098,
                               places=7)
        env = mr.run_source(
            "[p,S,mu]=polyfit([10,11,12,13],[1,2,4,8],2);"
            "y=polyval(p,11,[],mu);").env
        self.assertAlmostEqual(float(env["y"][0, 0]), 1.85, places=12)
        np.testing.assert_allclose(env["mu"], [[11.5], [1.29099445]],
                                   atol=1e-8)

    def test_residue_family(self):
        env = mr.run_source("[r,p,k]=residue([1],[1,2,1]);").env
        np.testing.assert_allclose(env["r"], [[0], [1]])
        np.testing.assert_allclose(env["p"], [[-1], [-1]])
        self.assertEqual(np.asarray(env["k"]).size, 0)
        env = mr.run_source(
            "[b,a]=residue([1;-1],[-1;-2],[]);").env
        np.testing.assert_allclose(
            np.trim_zeros(np.asarray(env["b"], dtype=float).ravel(), "f"),
            [1])
        np.testing.assert_allclose(env["a"], [[1, 3, 2]])
        env = mr.run_source("[z,p,k]=tf2zp([0,1,2],[1,3,2]);").env
        np.testing.assert_allclose(env["z"], [[-2]])
        np.testing.assert_allclose(
            np.sort(np.asarray(env["p"]).ravel().real), [-2, -1])
        self.assertEqual(complex(np.asarray(env["k"]).ravel()[0]), 1)
        np.testing.assert_allclose(
            arr("y=cplxpair([1+1i,2,1-1i]);"), [[1 - 1j, 1 + 1j, 2]])

    def test_area_polygon_compan_polyeig_conv2(self):
        self.assertEqual(
            scalar("y=polyarea([0,1,1,0,nan,0,2,2,0],"
                   "[0,0,1,1,nan,0,0,1,1]);"), 3)
        env = mr.run_source(
            "[y,on]=inpolygon([0.5,2,0],[0.5,2,0.5],"
            "[0,1,1,0],[0,0,1,1]);").env
        np.testing.assert_array_equal(env["y"], [[True, False, True]])
        np.testing.assert_array_equal(env["on"], [[False, False, True]])
        np.testing.assert_allclose(
            arr("y=compan([1,-3,2]);"), [[3, -2], [1, 0]])
        np.testing.assert_allclose(
            arr("y=polyvalm([1,2,3],[0,1;0,0]);"), [[3, 2], [0, 3]])
        env = mr.run_source(
            "[X,e]=polyeig([1,0;0,1],[0,0;0,0],[-1,0;0,-4]);").env
        np.testing.assert_allclose(
            np.sort(np.asarray(env["e"]).ravel().real),
            [-1, -0.5, 0.5, 1])
        np.testing.assert_allclose(
            arr("y=conv2([1,2;3,4],[1,0;0,-1]);"),
            [[1, 2, 0], [3, 3, -2], [0, -3, -4]])
        np.testing.assert_allclose(
            arr("y=convn([1,2],[3,4]);"), [[3, 10, 8]])


class TestPolyDefects1218(unittest.TestCase):
    def test_d01_polyval_inf(self):
        self.assertEqual(scalar("y=polyval([2],inf);"), 2)
        self.assertEqual(scalar("y=polyval([1,2,3],inf);"), np.inf)
        self.assertEqual(scalar("y=polyval([0,0,5],-inf);"), 5)

    def test_d02_polyeig_single_output(self):
        e = arr("y=polyeig([1,0;0,1],[-1,0;0,-4]);")
        self.assertEqual(e.shape, (2, 1))
        np.testing.assert_allclose(
            np.sort(e.ravel().real), [0.25, 1])

    # Step 1223: mpoles now exists with its documented GNU
    # Octave semantics ([multp, idxp] = mpoles(p)); this pin
    # asserts the fuzzer oracle's poles-unchanged expectation,
    # which matches no reference, so it stays pinned until
    # the fuzz lane fixes the oracle.
    def test_d03_mpoles_exists(self):
        np.testing.assert_allclose(
            arr("y=mpoles([-1;-1]);"), [[-1], [-1]])

    def test_d04_compan_constant(self):
        self.assertEqual(arr("y=compan([5]);").size, 0)


if __name__ == "__main__":
    unittest.main()
