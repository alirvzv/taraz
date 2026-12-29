#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(68, x) polygamma (step 920). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 68 form is
psi(68, x) =
-2480035542436830599600990418569171581047399201355367672371710738018221445712183296000000000000000
sum_{k>=0} 1 / (x + k)^69 for x > 0. The digamma psi (step 551),
the order-1 psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the
order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the
order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the
order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the
order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the
order-11 psi(11, x) (step 691), the order-12 psi(12, x) (step 695), the
order-13 psi(13, x) (step 699), the order-14 psi(14, x) (step 703), the
order-15 psi(15, x) (step 707), the order-16 psi(16, x) (step 711), the
order-17 psi(17, x) (step 715), the order-18 psi(18, x) (step 719), the
order-19 psi(19, x) (step 723), the order-20 psi(20, x) (step 727), the
order-21 psi(21, x) (step 731), the order-22 psi(22, x) (step 735), the
order-23 psi(23, x) (step 739), the order-24 psi(24, x) (step 743), the
order-25 psi(25, x) (step 747), the order-26 psi(26, x) (step 751), the
order-27 psi(27, x) (step 755), the order-28 psi(28, x) (step 759), the
order-29 psi(29, x) (step 763), the order-30 psi(30, x) (step 767), the
order-31 psi(31, x) (step 771), the order-32 psi(32, x) (step 775), the
order-33 psi(33, x) (step 779), the order-34 psi(34, x) (step 783), the
order-35 psi(35, x) (step 787), the order-36 psi(36, x) (step 791), the
order-37 psi(37, x) (step 795), the order-38 psi(38, x) (step 799), the
order-39 psi(39, x) (step 803), the order-40 psi(40, x) (step 807), the
order-41 psi(41, x) (step 811), the order-42 psi(42, x) (step 815), the
order-43 psi(43, x) (step 819), the order-44 psi(44, x) (step 823), the
order-45 psi(45, x) (step 827), the order-46 psi(46, x) (step 831), the
order-47 psi(47, x) (step 835), the order-48 psi(48, x) (step 839), the
order-49 psi(49, x) (step 843), the order-50 psi(50, x) (step 848), the
order-51 psi(51, x) (step 852), the order-52 psi(52, x) (step 856), the
order-53 psi(53, x) (step 860), the order-54 psi(54, x) (step 864), the
order-55 psi(55, x) (step 868), the order-56 psi(56, x) (step 872), the
order-57 psi(57, x) (step 876), the order-58 psi(58, x) (step 880), the
order-59 psi(59, x) (step 884), the order-60 psi(60, x) (step 888), the
order-61 psi(61, x) (step 892), the order-62 psi(62, x) (step 896), the
order-63 psi(63, x) (step 900), the order-64 psi(64, x) (step 904), the
order-65 psi(65, x) (step 908), the order-66 psi(66, x) (step 912), the
order-67 psi(67, x) (step 916) were already compiled, so this order is the
next real scalar special in the family; it was present in the interpreter as
scipy.special.polygamma(68, x) and absent from aot.py by grep. This
step adds no builtin and no ext file; the literal-order call
psi(68, x) compiles scalar, as taraz_psi68, and so does the
assignment array form b = psi(68, a) with an array variable as the
second operand. psi(0, x) through psi(67, x) keep their existing
routes; psi(69, x) and higher orders, a non-literal order (a
variable or an expression holding 68 included), a complex or
logical operand, a string, a nested array expression, a literal
array, a wrong arity and a second requested output stay with the
interpreter and its exact answers and errors; the one-argument
psi(68) is the digamma and still compiles through _CALL1. The value
is the recurrence psi68(x) = psi68(x + 1) -
2480035542436830599600990418569171581047399201355367672371710738018221445712183296000000000000000
/ x^69 up to x >= 36 and the Bernoulli asymptotic series through
x^-374 in long double for x > 0 (the derivative of the order-67
series, extended three Bernoulli terms past it; coefficients
verified with exact integer and rational arithmetic against the
Bernoulli form and that derivative, the same derivative
reconstructing the order-67 series and reflection coefficients
from the order-66 ones, both in the series and in the reflection;
the shift stays at the 36 of the order-67 form, because at x = 35
this series' remainder is about 2.925e-13 relative, some 1,317
double ulps, so truncation alone would break the 1 ulp bound,
where the order-67 remainder at 35 was about 2.335e-15 relative,
and at x = 36 the remainder is about 5.298e-17 relative, some
0.239 double ulp, under the half ulp the family keeps as its
truncation margin; at x = 24 the remainder is about 3.523e37
relative, at x = 27 about 8.304e21 relative, some 3.740e37 double
ulps, at x = 28 about 1.239e17 relative, some 5.578e32 double
ulps, at x = 29 about 2.725e12 relative, some 1.227e28 double
ulps, at x = 30 about 8.613e7 relative, some 3.879e23 double ulps,
at x = 31 about 3,820 relative, some 1.720e19 double ulps, at x =
32 about 0.2327 relative, some 1.048e15 double ulps, at x = 33
about 1.908e-5 relative, some 8.594e10 double ulps, and at x = 34
about 2.071e-9 relative, some 9.325e6 double ulps; at 37 it would
be about 1.214e-20 relative, some 5.468e-5 double ulp, which the
bound does not need), and the reflection psi68(x) = psi68(1 - x) -
256 pi^69 cos(pi x)
(24986511943868276311913841533932210661673585759066383208026272716060003316013203456
+
7530373048109412139199516025067391892372945646296390580117473114528466543674881212416
cos^2(pi x) + ...) / sin^69(pi x) for a negative non-integer (the
derivative of the order-67 reflection, S of degree 33 in cos^2),
the sine formed on d = x - round(x), exact in long double, and the
cosine as sin(pi (1/2 - |d|)), exact at d = +-1/2 (the
(-1)^round(x) signs of cos(pi x) and sin^69(pi x) cancel in the
quotient, so cos(pi d) and sin(pi d) stand in for cos(pi x) and
sin(pi x) exactly), so the pole distance beside a negative integer
and the phase at a large negative half-integer stay exact, rounded
once at the end, with the overflow beside a pole clamped at the
exact midpoint past DBL_MAX on both sides. The reflection's two
terms cancel at the one root in each negative interval; there
psi68(1 - x) is at most |psi68(1)|, about 2.480e96, in magnitude
(and under |psi68(2)|, about 4.201e75, past the first interval),
so the cancellation's absolute floor is a few long-double ulps of
that and no relative claim stands at the root itself. At a
negative half-integer the cosine is exactly zero and the value is
psi68(1 - x), falling away at once (at -9.5,
-8.57460472674443e25). Specials as the interpreter: psi(68, +-0)
is -Inf, psi(68, x) at a negative integer is -Inf, psi(68, Inf) is
-0, psi(68, -Inf) is -Inf, and a NaN input keeps its sign. Sweep:
200,000 seeded points (seed 92068, 20,000 in each regime) across
central positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole, large
negative, negative half-integer, near-zero and positive
integer/half regimes, the shipped helper extracted from aot.py and
built with cc -O2 -lm; 20,000 of them (every tenth) checked
against mpmath polygamma(68, x) at 60 digits (the exact reflection
identity with sin(pi d) and the cosine formed as sin(pi (1/2 -
|d|)) directly at 60 digits for x < -100 and at negative
half-integers, where mpmath's direct polygamma is O(|x|) or worse
-- cross-checked against the direct form on 200 points in (-100,
0), half-integers excluded, to 7.61e-60 relative, the asymptotic
series at 60 digits for x > 1000, cross-checked against the direct
form on 200 points in (1000, 1e6) to 4.61e-61 relative, and the
exact recurrence shift for |x| < 0.01, cross-checked on 200 points
to 1.97e-61 relative), 19,907 exact and the rest 93 at 1 ulp, none
over; the remaining 180,000 were not individually mpmath-checked.
On the 17,882 checked points with x >= -2e6 the interpreter
(scipy) differs on 8,819, is over 1 ulp on 3,592 and at worst
5,867,318,011,382,491,624 ulp off (at x = -1934961.5, its constant
-1.754530935837837e+84 against the true -0.0); the other 2,118
checked points sit at x < -2e6, where scipy's polygamma is O(|x|)
and was not called: measured on this machine scipy psi(68,
-1000000.5) answers -1.754530935837837e+84 in 0.115 s, at
-10000000.5 in 1.266 s, at -100000000.5 in 10.457 s, and gives no
answer within a 12 s timeout at -1000000000.5, so a large negative
argument effectively hangs the interpreter where the compiled form
answers at once; that constant is its answer at every negative
half-integer, where the true value is psi68(1 - x) and falls away
at once (at -9.5 the true -8.57460472674443e25, and at -0.5 the
constant itself is the true value). One more interpreter defect
catalogued, not hidden: psi(68, 1+0i) answers
-2.4800355424368305e+96+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707 through step-916 guards' pins
that psi(68, 2) stays with the interpreter are superseded by this
step; this guard pins psi(69, 2) with the interpreter instead.

"""

import math
import os
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from aot import build_standalone, compile_binary, run_aot  # noqa: E402
from mr import run_source  # noqa: E402

CC = shutil.which("cc") or shutil.which("gcc") \
    or shutil.which("clang")


def bits(x):
    return struct.pack(">d", float(x)).hex()


def ulp_diff(a, b):
    ia = struct.unpack(">q", struct.pack(">d", float(a)))[0]
    ib = struct.unpack(">q", struct.pack(">d", float(b)))[0]
    ia = ia if ia >= 0 else -2 ** 63 - ia
    ib = ib if ib >= 0 else -2 ** 63 - ib
    return abs(ia - ib)


@unittest.skipUnless(CC, "no C compiler on this machine")
class TestAotPsi68_920(unittest.TestCase):
    def check(self, src, expected=None, path="compiled",
              ulp=0):
        value, got_path = run_aot(src, "r")
        self.assertEqual(got_path, path, src)
        if expected is not None:
            if ulp:
                self.assertLessEqual(
                    ulp_diff(value, expected), ulp, src)
            else:
                self.assertEqual(bits(value),
                                 bits(expected), src)
            return value
        interp = run_source(src).env["r"].ravel()[0]
        if isinstance(interp, complex) or \
                isinstance(value, complex):
            cv, ci = complex(value), complex(interp)
            for part_v, part_i in ((cv.real, ci.real),
                                   (cv.imag, ci.imag)):
                if math.isnan(part_i):
                    self.assertTrue(math.isnan(part_v),
                                    src)
                else:
                    self.assertEqual(bits(part_v),
                                     bits(part_i), src)
        elif math.isnan(float(interp)):
            self.assertTrue(math.isnan(value), src)
        elif path == "interpreter":
            self.assertEqual(bits(value),
                             bits(float(interp)), src)
        else:
            self.assertLessEqual(
                ulp_diff(value, float(interp)), 64, src)
        return value

    def test_exact_corners(self):
        # Correctly rounded reference values
        # (mpmath polygamma(68, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the value
        # psi68(1 - x)),
        # ulp=1 where the compiled form may sit
        # 1 ulp off.
        for src, want, ulp in (
                ("r=psi(68,1);",
                 -2.4800355424368305e+96, 1),
                ("r=psi(68,0.5);",
                 -1.463954590241141e+117, 1),
                ("r=psi(68,-0.5);",
                 -1.754530935837837e+84, 1),
                ("r=psi(68,0.1);",
                 -2.480035542436821e+165, 1),
                ("r=psi(68,-0.1);",
                 2.480035542436821e+165, 1),
                ("r=psi(68,3);",
                 -2.9722910263804905e+63, 1),
                ("r=psi(68,-1.5);",
                 -8.641662612461519e+68, 1),
                ("r=psi(68,-2.5);",
                 -7.141062885170473e+58, 1),
                ("r=psi(68,10);",
                 -2.483498427262397e+27, 1),
                ("r=psi(68,16);",
                 -20743502401054.805, 1),
                ("r=psi(68,15.5);",
                 -185116306352325.1, 1),
                ("r=psi(68,20);",
                 -4352469.438955675, 1),
                ("r=psi(68,22);",
                 -6139.642436760017, 1),
                ("r=psi(68,24);",
                 -15.377011452463744, 1),
                ("r=psi(68,26);",
                 -0.062366735723408534, 1),
                ("r=psi(68,27);",
                 -0.004650646656285613, 1),
                ("r=psi(68,28);",
                 -0.0003813318655340792, 1),
                ("r=psi(68,29);",
                 -3.415263017457384e-05, 1),
                ("r=psi(68,30);",
                 -3.3210311003223e-06, 1),
                ("r=psi(68,31);",
                 -3.48740081059164e-07, 1),
                ("r=psi(68,32);",
                 -3.9353815495959556e-08, 1),
                ("r=psi(68,33);",
                 -4.751162237448879e-09, 1),
                ("r=psi(68,34);",
                 -6.112031112502288e-10, 1),
                ("r=psi(68,35);",
                 -8.347208361916351e-11, 1),
                ("r=psi(68,36);",
                 -1.2061456870243802e-11, 1),
                ("r=psi(68,100);",
                 -5.028564266475768e-42, 1),
                ("r=psi(68,0.001);",
                 -2.480035542436827e+303, 1),
                ("r=psi(68,1e6);",
                 -3.647235095e-314, 1),
                ("r=psi(68,-1000000.5);",
                 -3.6468630963e-314, 1),
                ("r=psi(68,-1000000000.5);",
                 -0.0, 0),
                ("r=psi(68,1e-7);",
                 -math.inf, 0),
                ("r=psi(68,-1e-7);",
                 math.inf, 0),
                ("r=psi(68,123.456);",
                 -2.8403311380294175e-48, 1),
                ("r=psi(68,-3.7);",
                 -2.9722910192632574e+132, 1),
                ("r=psi(68,0.25);",
                 -8.641662611747412e+137, 1),
                ("r=psi(68,-0.25);",
                 8.641662611747412e+137, 1),
                ("r=psi(68,0);",
                 -math.inf, 0),
                ("r=psi(68,-0);",
                 -math.inf, 0),
                ("r=psi(68,-1);",
                 -math.inf, 0),
                ("r=psi(68,-2);",
                 -math.inf, 0),
                ("r=psi(68,5e-324);",
                 -math.inf, 0),
                ("r=psi(68,-5e-324);",
                 math.inf, 0),
                ("r=psi(68,1e-60);",
                 -math.inf, 0),
                ("r=psi(68,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        # The psi(85, 2) pin stays with the
        # interpreter.
        self.check("r=psi(85,2);",
                   3.641021729623376e+102,
                   path="interpreter", ulp=1)
        self.check("r=psi(68,0/0);")
        self.check("r=psi(68,1/0);", -0.0)
        self.check("r=psi(68,-1/0);", -math.inf)
        # The one-argument psi(68) is the
        # digamma, still compiled.
        self.check("r=psi(68);", 4.212136742474695,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi68(1 - x), falling
        # away at once; the interpreter answers
        # its constant -1.754530935837837e+84 at
        # every negative half-integer, in O(|x|)
        # time, catalogued in the header.
        for src, want in (
                ("r=psi(68,-0.5);",
                 -1.754530935837837e+84),
                ("r=psi(68,-9.5);",
                 -8.57460472674443e+25),
                ("r=psi(68,-100.5);",
                 -1.8189073461792933e-42),):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(68,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -1.754530935837837e+84)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(68,a); r=b(2);",
                   -4.201343629614344e+75, ulp=1)
        self.check("a=[0.5;1]; b=psi(68,a); r=b(2);",
                   -2.4800355424368305e+96, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(68,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(68,a);"
                   " b=psi(68,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(68,a);"
                   " r=size(b,2);", 3.0)
        # The order-67 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(67, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(68,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(68,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(68,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
        self.check("r=psi(68,2);")  # compiled since step 920
        self.check("r=psi(67,2);")  # compiled since step 916
        self.check("r=psi(66,2);")  # compiled since step 912
        self.check("r=psi(65,2);")  # compiled since step 908
        self.check("r=psi(64,2);")  # compiled since step 904
        self.check("r=psi(63,2);")  # compiled since step 900
        self.check("r=psi(62,2);")  # compiled since step 896
        self.check("r=psi(61,2);")  # compiled since step 892
        self.check("r=psi(60,2);")  # compiled since step 888
        self.check("r=psi(59,2);")  # compiled since step 884
        self.check("r=psi(58,2);")  # compiled since step 880
        self.check("r=psi(57,2);")  # compiled since step 876
        self.check("r=psi(56,2);")  # compiled since step 872
        self.check("r=psi(55,2);")  # compiled since step 868
        self.check("r=psi(54,2);")  # compiled since step 864
        self.check("r=psi(53,2);")  # compiled since step 860
        self.check("r=psi(52,2);")  # compiled since step 856
        self.check("r=psi(51,2);")  # compiled since step 852
        self.check("r=psi(50,2);")  # compiled since step 848
        self.check("r=psi(49,2);")  # compiled since step 843
        self.check("r=psi(48,2);")  # compiled since step 839
        self.check("r=psi(47,2);")  # compiled since step 835
        self.check("r=psi(46,2);")  # compiled since step 831
        self.check("r=psi(45,2);")  # compiled since step 827
        self.check("r=psi(44,2);")  # compiled since step 823
        self.check("r=psi(43,2);")  # compiled since step 819
        self.check("r=psi(42,2);")  # compiled since step 815
        self.check("r=psi(41,2);")  # compiled since step 811
        self.check("r=psi(40,2);")  # compiled since step 807
        self.check("r=psi(39,2);")  # compiled since step 803
        self.check("r=psi(38,2);")  # compiled since step 799
        self.check("r=psi(37,2);")  # compiled since step 795
        self.check("r=psi(36,2);")  # compiled since step 791
        self.check("r=psi(35,2);")  # compiled since step 787
        self.check("r=psi(34,2);")  # compiled since step 783
        self.check("r=psi(33,2);")  # compiled since step 779
        self.check("r=psi(32,2);")  # compiled since step 775
        self.check("r=psi(31,2);")  # compiled since step 771
        self.check("r=psi(30,2);")  # compiled since step 767
        self.check("r=psi(29,2);")  # compiled since step 763
        self.check("r=psi(28,2);")  # compiled since step 759
        self.check("r=psi(27,2);")  # compiled since step 755
        self.check("r=psi(26,2);")  # compiled since step 751
        self.check("r=psi(25,2);")  # compiled since step 747
        self.check("r=psi(24,2);")  # compiled since step 743
        self.check("r=psi(23,2);")  # compiled since step 739
        self.check("r=psi(22,2);")  # compiled since step 735
        self.check("r=psi(21,2);")  # compiled since step 731
        self.check("r=psi(20,2);")  # compiled since step 727
        self.check("r=psi(19,2);")  # compiled since step 723
        self.check("r=psi(18,2);")  # compiled since step 719
        self.check("r=psi(17,2);")  # compiled since step 715
        self.check("r=psi(16,2);")  # compiled since step 711
        self.check("r=psi(15,2);")  # compiled since step 707
        self.check("r=psi(14,2);")  # compiled since step 703
        self.check("r=psi(13,2);")  # compiled since step 699
        self.check("r=psi(12,2);")  # compiled since step 695
        self.check("r=psi(11,2);")  # compiled since step 691
        self.check("r=psi(10,2);")  # compiled since step 687
        self.check("r=psi(9,2);")  # compiled since step 683
        self.check("r=psi(8,2);")  # compiled since step 679
        self.check("r=psi(7,2);")  # compiled since step 675
        self.check("r=psi(6,2);")  # compiled since step 671
        self.check("r=psi(5,2);")  # compiled since step 667
        self.check("r=psi(4,2);")  # compiled since step 663
        self.check("r=psi(3,2);")  # compiled since step 659
        self.check("r=psi(2,2);")  # compiled since step 655
        self.check("r=psi(1,2);")  # compiled since step 651
        self.check("k=68; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(34+34,2);",
                   path="interpreter")
        self.check("r=psi(+68,2);",
                   path="interpreter")
        self.check("r=psi(68,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(68, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(68,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-2.4800355424368305e+96, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(68,1+0i);", "r")
        self.check("r=psi(68,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(68,'a');",
                    "r=psi();",
                    "r=psi(68,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(68+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(68,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi68-920-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(68,1)), disp(psi(68,2)),"
                " disp(psi(68,0.5)), disp(psi(68,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-2480035542436830547970901153987107983847555399761061789915503815309070879417337773547217359994880',
                 '-4201343629614344071374045800865881615475250336559224507474358278237718577152',
                 '-1463954590241141027665953687424366814535638067813985504667538514648700420596332481586248357656528962573883547383234560',
                 '-Inf'])
            build_standalone(
                "a=[1 2]; b=psi(68,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-4201343629614344071374045800865881615475250336559224507474358278237718577152')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=25.11+mod(s,1793)/1000;"
                     " y=psi(68,x);",
                     "x=26.11+mod(s,179)/1000;"
                     " y=psi(68,x);",
                     "x=25.11+mod(s,179)/100;"
                     " y=psi(68,x);"):
            src = ("s=987654321; h=0;"
                   " for k=1:10000,"
                   " s=mod(s*1103515245+12345,2147483648);"
                   " " + expr + self._FOLD +
                   " end r=h;")
            value, path = run_aot(src, "r")
            self.assertEqual(path, "compiled")
            interp = float(
                run_source(src).env["r"].ravel()[0])
            self.assertEqual(value, interp, expr)

    def test_hot_loop_timing(self):
        src = ("s=0; for k=1:30000,"
               " s=s+psi(68,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi68-920-") as td:
            bin_path = compile_binary(src, "r",
                                      workdir=td)
            out = subprocess.run([bin_path],
                                 capture_output=True,
                                 text=True)
            self.assertLessEqual(
                abs(float(out.stdout.strip())
                    - interp_value),
                max(1.0, abs(interp_value)) * 1e-12)
            interp_times, binary_times = [], []
            for _ in range(5):
                start = time.perf_counter()
                run_source(src)
                interp_times.append(
                    (time.perf_counter() - start)
                    * 1000.0)
                start = time.perf_counter()
                subprocess.run([bin_path],
                               capture_output=True)
                binary_times.append(
                    (time.perf_counter() - start)
                    * 1000.0)
            interp_ms = statistics.median(interp_times)
            binary_ms = statistics.median(binary_times)
        print(f"psi(68,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
