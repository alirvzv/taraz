#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1072 guard (Lane 1 compat): fuzz1067 defect classes D1-D7.

Witness: fuzz/fuzz1067.py (seed 10671067), same script before and
after -- 88/8102 mismatches before, 57/8102 after.  The remaining
57 are all val-acotd, the D1 oracle error: the MathWorks acotd
page gives the real range [-90, 90] with acotd([0 20 Inf]) =
[90, 2.8624, 0] and acotd(1+i) = 31.7175 - 23.0535i, so
acotd(-1) = -45 is MATLAB's answer and the fuzz oracle's
(0,180) / 135 was wrong (adjudicated before at step 497,
notes/compat/compat497-fa.md).  D1 is therefore closed by
rejection with the official witness, not by a code change.
Catalogued remainder, untouched here: radian acot still returns
(0,pi) (acot(-1) = 3*pi/4) against its documented [-pi/2, pi/2];
the AOT subset compiles the same form (tests/aot/test_aot_483.py
pins it), so interpreter and AOT must move together in that lane.

D2-D7 were real single-class drops, all fixed in mr.py:
  D2 real/imag widened single to double (astype(float)).
  D3 sign widened single, real and complex.
  D4 a real single input promoting to a complex result
     (asin/acos/log/log2/log10/sqrt/acosh/atanh/asec/acsc/
     asecd/acscd out of real domain) became complex double.
  D5 complex() always returned double.
  D6 pow2(X, E) always returned double.
  D7 mixed single/double atan2/hypot/nthroot/cart2pol returned
     double; MATLAB single dominates either order.
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


def cls(expr):
    return val(f"y=class({expr});")


class TestAcotdDocumentedRange(unittest.TestCase):
    def test_d1_acotd_range_is_documented(self):
        self.assertEqual(float(np.asarray(val("y=acotd(-1);"))[0, 0]),
                         -45.0)
        self.assertEqual(float(np.asarray(val("y=acotd(0);"))[0, 0]),
                         90.0)
        self.assertEqual(float(np.asarray(val("y=acotd(Inf);"))[0, 0]),
                         0.0)
        self.assertEqual(float(np.asarray(val("y=acotd(1);"))[0, 0]),
                         45.0)
        got = complex(np.asarray(val("y=acotd(1+1i);"))[0, 0])
        self.assertAlmostEqual(got.real, 31.7175, places=4)
        self.assertAlmostEqual(got.imag, -23.0535, places=4)


class TestSinglePreservation1072(unittest.TestCase):
    def test_d2_real_imag_single(self):
        self.assertEqual(cls("real(single(1+2i))"), "single")
        self.assertEqual(cls("imag(single(1+2i))"), "single")
        self.assertEqual(cls("real(single([1+2i 3+4i]))"), "single")
        self.assertEqual(cls("imag(single([1+2i 3+4i]))"), "single")
        self.assertEqual(float(np.asarray(
            val("y=imag(single(1+2i));"))[0, 0]), 2.0)
        self.assertEqual(cls("real(1+2i)"), "double")

    def test_d3_sign_single(self):
        self.assertEqual(cls("sign(single(-2))"), "single")
        self.assertEqual(cls("sign(single(3+4i))"), "single")
        got = complex(np.asarray(val("y=sign(single(3+4i));"))[0, 0])
        self.assertAlmostEqual(got.real, 0.6, places=6)
        self.assertAlmostEqual(got.imag, 0.8, places=6)
        self.assertEqual(cls("sign(-2)"), "double")

    def test_d4_single_complex_result(self):
        for expr in ("asin(single(2))", "acos(single(2))",
                     "log(single(-1))", "log2(single(-1))",
                     "log10(single(-1))", "sqrt(single(-4))",
                     "acosh(single(0.5))", "atanh(single(2))",
                     "asec(single(0.5))", "acsc(single(0.5))",
                     "asecd(single(0.5))", "acscd(single(0.5))"):
            self.assertEqual(cls(expr), "single", expr)
            self.assertEqual(val(f"y=isreal({expr});")
                             .ravel()[0], False, expr)
        got = complex(np.asarray(val("y=asin(single(2));"))[0, 0])
        self.assertAlmostEqual(got.real, np.pi / 2, places=6)
        self.assertAlmostEqual(got.imag, 1.3169579, places=6)
        self.assertEqual(cls("asin(2)"), "double")
        self.assertEqual(cls("asin(single(0.5))"), "single")

    def test_d5_complex_single(self):
        self.assertEqual(cls("complex(single(1),single(2))"),
                         "single")
        self.assertEqual(cls("complex(single(1),2)"), "single")
        self.assertEqual(cls("complex(1,single(2))"), "single")
        self.assertEqual(cls("complex(single(1))"), "single")
        self.assertEqual(cls("complex(1,2)"), "double")
        got = complex(np.asarray(
            val("y=complex(single(1),2);"))[0, 0])
        self.assertEqual(got, 1 + 2j)
        # step 186 placement survives: complex(1, NaN) = 1 + NaNi
        got = complex(np.asarray(val("y=complex(1,0/0);"))[0, 0])
        self.assertEqual(got.real, 1.0)
        self.assertTrue(np.isnan(got.imag))

    def test_d6_pow2_single(self):
        self.assertEqual(cls("pow2(single(1.5),3)"), "single")
        self.assertEqual(cls("pow2(single(1.5),single(3))"),
                         "single")
        self.assertEqual(cls("pow2(1.5,3)"), "double")
        self.assertEqual(float(np.asarray(
            val("y=pow2(single(1.5),3);"))[0, 0]), 12.0)

    def test_d7_mixed_single_binary(self):
        for expr in ("atan2(single(1),1)", "atan2(1,single(1))",
                     "hypot(single(3),4)", "hypot(3,single(4))",
                     "nthroot(single(8),3)", "nthroot(8,single(3))",
                     "cart2pol(single(1),1)",
                     "cart2pol(1,single(1))",
                     "atan2d(single(1),1)"):
            self.assertEqual(cls(expr), "single", expr)
        self.assertEqual(float(np.asarray(
            val("y=hypot(single(3),4);"))[0, 0]), 5.0)
        self.assertEqual(float(np.asarray(
            val("y=nthroot(single(27),3);"))[0, 0]), 3.0)
        self.assertEqual(cls("atan2(1,1)"), "double")
        self.assertEqual(cls("hypot(3,4)"), "double")


if __name__ == "__main__":
    unittest.main()
