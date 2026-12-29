#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1067 guard: elementary math, second pass.

Witness: fuzz/fuzz1067.py (seed 10671067) -- 479 runs, 8,102
cases (elements), 88 mismatches, all in the seven defect classes
D1-D7 below; the rest of the family (trig/hyperbolic/inverse/
exp/log/sqrt values real and complex, degree variants, exact
90-degree multiples, signed-zero branch cuts, overflow extremes,
binary broadcasting, empty shapes, coordinate transforms, unwrap
dim/tol, single preservation in ordinary unary functions, 25
documented errors) had 0 mismatches.
Oracle: documented MATLAB semantics computed independently in
Python/NumPy (Octave/MATLAB not on this machine); see
fuzz/fuzz1067.py header for the contract list.  Elementary math
was last fuzzed at step 390; its five defects have since closed.

TestElemGreen pins correct behaviour.
TestElemDefects1067 pinned D1-D7 as expectedFailure; step 1072
closed D2-D7 and adjudicated D1: the MathWorks acotd page gives
the real range [-90, 90] (acotd(-1) = -45, acotd(0) = 90,
acotd(Inf) = 0; already adjudicated at step 497), so the fuzz
oracle's (0,180) was wrong and the 57 val-acotd mismatches are
oracle error, not a defect.  The radian acot still returns
(0,pi) against its documented [-pi/2, pi/2] -- catalogued since
step 497, AOT compiles the same form, left for that lane.
Original defect list:
  D2 real/imag drop single: class(real(single(1+2i))) is
     'double', MATLAB 'single' (6 cases).
  D3 sign drops single: class(sign(single(-2))) is 'double'
     (2 cases, real and complex).
  D4 single real input with complex result drops single:
     class(asin(single(2))) is 'double', MATLAB complex single;
     same for acos/log/log2/log10/sqrt/acosh/atanh/asec/acsc/
     asecd/acscd out of real domain (12/12 cases).
  D5 complex() always double: class(complex(single(1),
     single(2))) is 'double', MATLAB 'single' (3/3 cases).
  D6 pow2 always double: class(pow2(single(1.5),3)) is 'double'
     (2/2 cases).
  D7 mixed single/double binary drops single:
     class(atan2(single(1),1)) is 'double', MATLAB 'single';
     same hypot/nthroot/cart2pol either order (6/6 cases;
     both-single is correct).
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


class TestElemGreen(unittest.TestCase):
    def assertMat(self, src, expected):
        got = np.asarray(val(src), dtype=complex)
        exp = np.asarray(expected, dtype=complex)
        self.assertEqual(got.shape, exp.shape, src)
        np.testing.assert_allclose(got, exp, rtol=1e-12, atol=1e-12,
                                   equal_nan=True)

    def test_values(self):
        self.assertMat("y=sin(pi/6);", [[0.5]])
        self.assertMat("y=asin(2);", [[np.pi/2 + 1.3169578969248166j]])
        self.assertMat("y=log(-1);", [[1j*np.pi]])
        self.assertMat("y=sqrt(-4);", [[2j]])
        self.assertMat("y=acot(-1);", [[3*np.pi/4]])
        self.assertMat("y=asec(0.5);", [[-1.3169578969248166j]])
        self.assertMat("y=hypot(3,4);", [[5.0]])
        self.assertMat("y=atan2(1,-1);", [[3*np.pi/4]])

    def test_degree_exact_and_cuts(self):
        self.assertMat("y=sind([0 90 180 270]);", [[0, 1, 0, -1]])
        self.assertMat("y=tand(270);", [[-np.inf]])
        self.assertMat("y=cotd(180);", [[-np.inf]])
        self.assertMat("y=atan2(-0,-1);", [[-np.pi]])
        self.assertMat("y=angle(complex(-1,-0));", [[-np.pi]])
        self.assertMat("y=sqrt(complex(-4,-0));", [[-2j]])

    def test_extremes(self):
        self.assertMat("y=hypot(1e308,1e308);", [[np.hypot(1e308, 1e308)]])
        self.assertMat("y=exp(1000);", [[np.inf]])
        self.assertMat("y=log(0);", [[-np.inf]])
        self.assertMat("y=atanh(1);", [[np.inf]])
        self.assertMat("y=log1p(1e-16);", [[1e-16]])

    def test_single_preserved_unary(self):
        for expr in ("sin(single(1))", "exp(single(1))",
                     "abs(single(3+4i))", "angle(single(1+1i))",
                     "conj(single(1+2i))", "sind(single(30))",
                     "atan2(single(1),single(1))",
                     "hypot(single(3),single(4))",
                     "nthroot(single(8),single(3))"):
            self.assertEqual(val(f"y=class({expr});"), "single", expr)

    def test_transforms_unwrap(self):
        self.assertMat("[a,b]=cart2pol(1,1); y=a+1i*b;",
                       [[np.pi/4 + 1j*np.sqrt(2)]])
        self.assertMat("y=unwrap([0 3.1 -3.1]);",
                       [[0, 3.1, 3.1831853071795862]])
        self.assertMat("y=size(sin(zeros(0,3)));", [[0, 3]])

    def test_errors(self):
        for src in ("y=sin('a');", "y=hypot(3,4,5);", "y=complex(1,2,3);",
                    "y=nthroot(-16,4);", "y=realsqrt(-4);",
                    "y=unwrap([0 1],[],0);"):
            with self.assertRaises(mr.EvalError, msg=src):
                val(src)


class TestElemDefects1067(unittest.TestCase):
    def test_d1_acotd_range(self):
        # step 1072: documented MATLAB range is [-90, 90]
        self.assertEqual(float(np.asarray(val("y=acotd(-1);"))[0, 0]),
                         -45.0)
        self.assertEqual(float(np.asarray(val("y=acotd(0);"))[0, 0]),
                         90.0)
        self.assertEqual(
            float(np.asarray(val("y=acotd(Inf);"))[0, 0]), 0.0)

    def test_d2_real_imag_single(self):
        self.assertEqual(val("y=class(real(single(1+2i)));"), "single")
        self.assertEqual(val("y=class(imag(single(1+2i)));"), "single")

    def test_d3_sign_single(self):
        self.assertEqual(val("y=class(sign(single(-2)));"), "single")

    def test_d4_single_complex_result(self):
        self.assertEqual(val("y=class(asin(single(2)));"), "single")
        self.assertEqual(val("y=class(log(single(-1)));"), "single")
        self.assertEqual(val("y=class(sqrt(single(-4)));"), "single")

    def test_d5_complex_always_double(self):
        self.assertEqual(
            val("y=class(complex(single(1),single(2)));"), "single")

    def test_d6_pow2_always_double(self):
        self.assertEqual(val("y=class(pow2(single(1.5),3));"), "single")

    def test_d7_mixed_single_binary(self):
        self.assertEqual(val("y=class(atan2(single(1),1));"), "single")
        self.assertEqual(val("y=class(hypot(3,single(4)));"), "single")
        self.assertEqual(val("y=class(nthroot(single(8),3));"), "single")
        self.assertEqual(val("y=class(cart2pol(single(1),1));"), "single")


if __name__ == "__main__":
    unittest.main()
