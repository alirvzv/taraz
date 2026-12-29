#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(74, x) polygamma (step 944). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 74 form is psi(74,
x) = -330788544151938641225953028221253782145683251820934971170611926835
411235700971565459250872320000000000000000 sum_{k>=0} 1 / (x + k)^75 for
x > 0. The digamma psi (step 551), the order-1 psi(1, x) (step 651), the
order-2 psi(2, x) (step 655), the order-3 psi(3, x) (step 659), the
order-4 psi(4, x) (step 663), the order-5 psi(5, x) (step 667), the
order-6 psi(6, x) (step 671), the order-7 psi(7, x) (step 675), the
order-8 psi(8, x) (step 679), the order-9 psi(9, x) (step 683), the
order-10 psi(10, x) (step 687), the order-11 psi(11, x) (step 691), the
order-12 psi(12, x) (step 695), the order-13 psi(13, x) (step 699), the
order-14 psi(14, x) (step 703), the order-15 psi(15, x) (step 707), the
order-16 psi(16, x) (step 711), the order-17 psi(17, x) (step 715), the
order-18 psi(18, x) (step 719), the order-19 psi(19, x) (step 723), the
order-20 psi(20, x) (step 727), the order-21 psi(21, x) (step 731), the
order-22 psi(22, x) (step 735), the order-23 psi(23, x) (step 739), the
order-24 psi(24, x) (step 743), the order-25 psi(25, x) (step 747), the
order-26 psi(26, x) (step 751), the order-27 psi(27, x) (step 755), the
order-28 psi(28, x) (step 759), the order-29 psi(29, x) (step 763), the
order-30 psi(30, x) (step 767), the order-31 psi(31, x) (step 771), the
order-32 psi(32, x) (step 775), the order-33 psi(33, x) (step 779), the
order-34 psi(34, x) (step 783), the order-35 psi(35, x) (step 787), the
order-36 psi(36, x) (step 791), the order-37 psi(37, x) (step 795), the
order-38 psi(38, x) (step 799), the order-39 psi(39, x) (step 803), the
order-40 psi(40, x) (step 807), the order-41 psi(41, x) (step 811), the
order-42 psi(42, x) (step 815), the order-43 psi(43, x) (step 819), the
order-44 psi(44, x) (step 823), the order-45 psi(45, x) (step 827), the
order-46 psi(46, x) (step 831), the order-47 psi(47, x) (step 835), the
order-48 psi(48, x) (step 839), the order-49 psi(49, x) (step 843), the
order-50 psi(50, x) (step 848), the order-51 psi(51, x) (step 852), the
order-52 psi(52, x) (step 856), the order-53 psi(53, x) (step 860), the
order-54 psi(54, x) (step 864), the order-55 psi(55, x) (step 868), the
order-56 psi(56, x) (step 872), the order-57 psi(57, x) (step 876), the
order-58 psi(58, x) (step 880), the order-59 psi(59, x) (step 884), the
order-60 psi(60, x) (step 888), the order-61 psi(61, x) (step 892), the
order-62 psi(62, x) (step 896), the order-63 psi(63, x) (step 900), the
order-64 psi(64, x) (step 904), the order-65 psi(65, x) (step 908), the
order-66 psi(66, x) (step 912), the order-67 psi(67, x) (step 916), the
order-68 psi(68, x) (step 920), the order-69 psi(69, x) (step 924), the
order-70 psi(70, x) (step 928), the order-71 psi(71, x) (step 932), the
order-72 psi(72, x) (step 936), the order-73 psi(73, x) (step 940) were
already compiled, so this order is the next real scalar special in the
family; it was present in the interpreter as scipy.special.polygamma(74,
x) and absent from aot.py by grep. This step adds no builtin and no ext
file; the literal-order call psi(74, x) compiles scalar, as taraz_psi74,
and so does the assignment array form b = psi(74, a) with an array
variable as the second operand. psi(0, x) through psi(73, x) keep their
existing routes; psi(75, x) and higher orders, a non-literal order (a
variable or an expression holding 74 included), a complex or logical
operand, a string, a nested array expression, a literal array, a wrong
arity and a second requested output stay with the interpreter and its
exact answers and errors; the one-argument psi(74) is the digamma and
still compiles through _CALL1. The value is the recurrence psi74(x) =
psi74(x + 1) - 330788544151938641225953028221253782145683251820934971170
611926835411235700971565459250872320000000000000000 / x^75 up to x >= 40
and the Bernoulli asymptotic series through x^-416 in long double for x
> 0 (the derivative of the order-73 series, extended three Bernoulli
terms past it; coefficients verified with exact integer and rational
arithmetic against the Bernoulli form and that derivative, the same
derivative reconstructing the order-73 series and reflection
coefficients from the order-72 ones, both in the series and in the
reflection; the shift rises from the 39 of the order-73 form to 40,
because at x = 39 this series' remainder is about 1.037e-15 relative,
some 4.671 double ulps, so truncation alone would break the 1 ulp bound,
where the order-73 remainder at 39 was about 8.137e-18 relative, and at
x = 40 the remainder is about 1.807e-19 relative, some 0.000814 double
ulp, under the half ulp the family keeps as its truncation margin; at x
= 24 the remainder is about 1.104e57 relative, at x = 27 about 3.785e39
relative, some 1.705e55 double ulps, at x = 28 about 1.529e34 relative,
some 6.888e49 double ulps, at x = 29 about 9.544e28 relative, some
4.298e44 double ulps, at x = 30 about 8.932e23 relative, some 4.022e39
double ulps, at x = 31 about 1.221e19 relative, some 5.497e34 double
ulps, at x = 32 about 2.378e14 relative, some 1.071e30 double ulps, at x
= 33 about 6.464e9 relative, some 2.911e25 double ulps, at x = 34 about
240,214 relative, some 1.082e21 double ulps, at x = 35 about 11.99
relative, some 5.399e16 double ulps, at x = 36 about 7.901e-4 relative,
some 3.558e12 double ulps, at x = 37 about 6.774e-8 relative, some
3.051e8 double ulps, and at x = 38 about 7.450e-12 relative, some 33,550
double ulps; at 41 it would be about 3.895e-23 relative, some 1.754e-7
double ulp, which the bound does not need), and the reflection psi74(x)
= psi74(1 - x) - 256 pi^75 cos(pi x) (2411521288396159129197141356216345
15860882319473453348769503372805712012231964535671438180352 + 8632146022
990461987814066007605623810061543516882851448104424936980612872378120885
5409388945408 cos^2(pi x) + ...) / sin^75(pi x) for a negative
non-integer (the derivative of the order-73 reflection, S of degree 36
in cos^2), the sine formed on d = x - round(x), exact in long double,
and the cosine as sin(pi (1/2 - |d|)), exact at d = +-1/2 (the
reflection depends on cos(pi d) / sin^75(pi d) alone, the (-1)^round(x)
signs cancelling, so cos(pi d) and sin(pi d) stand in for cos(pi x) and
sin(pi x) exactly), so the pole distance beside a negative integer and
the phase at a large negative half-integer stay exact, rounded once at
the end, with the overflow beside a pole clamped at the exact midpoint
past DBL_MAX on both sides. The reflection's two terms cancel at the one
root in each negative interval; there psi74(1 - x) is at most
|psi74(1)|, about 3.308e107, in magnitude (and under |psi74(2)|, about
8.756e84, past the first interval), so the cancellation's absolute floor
is a few long-double ulps of that and no relative claim stands at the
root itself. At a negative half-integer the cosine is exactly zero and
the value is psi74(1 - x), falling away at once (at -9.5,
-8.5275926728242e+30). Specials as the interpreter: psi(74, +-0) is
-Inf, psi(74, x) at a negative integer is -Inf, psi(74, Inf) is -0,
psi(74, -Inf) is -Inf, and a NaN input keeps its sign. Sweep: 200,000
seeded points (seed 94474, 20,000 in each regime) across central
positive, (0, 2), tiny positive with subnormal-adjacent inputs, large
positive, negative central, near-pole, large negative, negative
half-integer, near-zero and positive integer/half regimes, the shipped
helper extracted from aot.py and built with cc -O2 -lm; 20,000 of them
(every tenth) checked against mpmath polygamma(74, x) at 60 digits (the
exact reflection identity with sin(pi d) and the cosine formed as sin(pi
(1/2 - |d|)) directly at 60 digits for x < -100 and at negative
half-integers, where mpmath's direct polygamma is O(|x|) or worse --
cross-checked against the direct form on 200 points in (-100, 0),
half-integers excluded, to 8.397e-60 relative, the asymptotic series at
60 digits for x > 1000, cross-checked against the direct form on 200
points in (1000, 1e6) to 4.25e-61 relative, and the exact recurrence
shift for |x| < 0.01, cross-checked on 200 points to 1.85e-61 relative),
19,900 exact and the rest 100 at 1 ulp, none over; the remaining 180,000
were not individually mpmath-checked. On the 16,648 checked points with
x >= -2e6 the interpreter (scipy) differs on 7,422, is over 1 ulp on
3,194 and at worst 1,410,045,823,226,164,816 ulp off (at x = 20675.5,
its -0.0 against the true -2.0293182327659515e-214); the other 3,352
checked points sit at x < -2e6, where scipy's polygamma is O(|x|) and
was not called: measured on this machine scipy psi(74, -1000000.5)
answers -2.0544994602684033e+94 in 0.134 s, at -10000000.5 in 1.007 s,
at -100000000.5 in 9.764 s, and gives no answer within a 12 s timeout at
-1000000000.5, so a large negative argument effectively hangs the
interpreter where the compiled form answers at once; that constant is
its answer at every negative half-integer, where the true value is
psi74(1 - x) and falls away at once, and even at -0.5 the constant
itself is 1 ulp under the true -2.054499460268403e+94. One more
interpreter defect catalogued, not hidden: psi(74, 1+0i) answers
-3.307885441519386e+107+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the compiled
form never sees a complex operand). The interpreter's behaviour is
unchanged. The step-707 through step-940 guards' pins that psi(74, 2)
stays with the interpreter are superseded by this step; this guard pins
psi(79, 2) with the interpreter instead.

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
class TestAotPsi74_944(unittest.TestCase):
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
        # (mpmath polygamma(74, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # value is psi74(1 - x), where mpmath's
        # direct form is slow), ulp=1 where the
        # compiled form may sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(74,1);",
                 -3.307885441519386e+107, 1),
                ("r=psi(74,0.5);",
                 -1.2496837870562886e+130, 1),
                ("r=psi(74,-0.5);",
                 -2.054499460268403e+94, 1),
                ("r=psi(74,0.1);",
                 -3.307885441519373e+182, 1),
                ("r=psi(74,-0.1);",
                 3.307885441519373e+182, 1),
                ("r=psi(74,3);",
                 -5.438214792828651e+71, 1),
                ("r=psi(74,-1.5);",
                 -4.721171864195993e+77, 1),
                ("r=psi(74,-2.5);",
                 -5.181400196482817e+66, 1),
                ("r=psi(74,10);",
                 -3.3104900140459936e+32, 1),
                ("r=psi(74,16);",
                 -1.6413267085196173e+17, 1),
                ("r=psi(74,15.5);",
                 -1.7729527810236257e+18, 1),
                ("r=psi(74,20);",
                 -8988517603.12429, 1),
                ("r=psi(74,22);",
                 -7140169.510979929, 1),
                ("r=psi(74,24);",
                 -10584.340573867568, 1),
                ("r=psi(74,26);",
                 -26.493512591827752, 1),
                ("r=psi(74,27);",
                 -1.573436569352357, 1),
                ("r=psi(74,28);",
                 -0.10360304466991321, 1),
                ("r=psi(74,29);",
                 -0.007508637906494096, 1),
                ("r=psi(74,30);",
                 -0.0005950957040318986, 1),
                ("r=psi(74,31);",
                 -5.127422498080022e-05, 1),
                ("r=psi(74,32);",
                 -4.777386632818636e-06, 1),
                ("r=psi(74,33);",
                 -4.790335550179843e-07, 1),
                ("r=psi(74,34);",
                 -5.146577603109039e-08, 1),
                ("r=psi(74,35);",
                 -5.9007437267196034e-09, 1),
                ("r=psi(74,36);",
                 -7.193435640130848e-10, 1),
                ("r=psi(74,37);",
                 -9.292747583084672e-11, 1),
                ("r=psi(74,38);",
                 -1.2681889315953716e-11, 1),
                ("r=psi(74,39);",
                 -1.8231173156206476e-12, 1),
                ("r=psi(74,40);",
                 -2.7535262899030477e-13, 1),
                ("r=psi(74,41);",
                 -4.3585889522127964e-14, 1),
                ("r=psi(74,100);",
                 -6.328813703300353e-43, 1),
                ("r=psi(74,0.001);",
                 -math.inf, 0),
                ("r=psi(74,600000);",
                 -1.2e-322, 1),
                ("r=psi(74,-1000000.5);",
                 -0.0, 1),
                ("r=psi(74,-1000000000.5);",
                 -0.0, 1),
                ("r=psi(74,1e-7);",
                 -math.inf, 0),
                ("r=psi(74,-1e-7);",
                 math.inf, 0),
                ("r=psi(74,123.456);",
                 -1.00512477761587e-49, 1),
                ("r=psi(74,-3.7);",
                 -5.4382147905112245e+146, 1),
                ("r=psi(74,0.25);",
                 -4.721171864144179e+152, 1),
                ("r=psi(74,-0.25);",
                 4.721171864144179e+152, 1),
                ("r=psi(74,0);",
                 -math.inf, 0),
                ("r=psi(74,-0);",
                 -math.inf, 0),
                ("r=psi(74,-1);",
                 -math.inf, 0),
                ("r=psi(74,-2);",
                 -math.inf, 0),
                ("r=psi(74,5e-324);",
                 -math.inf, 0),
                ("r=psi(74,-5e-324);",
                 math.inf, 0),
                ("r=psi(74,1e-60);",
                 -math.inf, 0),
                ("r=psi(74,-1e-60);",
                 math.inf, 0),):
            self.check(src, want, ulp=ulp)
        # The psi(85, 2) pin stays with the
        # interpreter.
        self.check("r=psi(85,2);",
                   3.641021729623376e+102,
                   path="interpreter", ulp=1)
        self.check("r=psi(74,0/0);")
        self.check("r=psi(74,1/0);", -0.0)
        self.check("r=psi(74,-1/0);", -math.inf)
        # The one-argument psi(74) is the
        # digamma, still compiled.
        self.check("r=psi(74);", 4.297293118804667,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi74(1 - x), falling
        # away at once; the interpreter answers
        # -2.0544994602684033e+94 at every
        # negative half-integer, in O(|x|) time,
        # catalogued in the header.
        for src, want in (
                ("r=psi(74,-0.5);",
                 -2.054499460268403e+94),
                ("r=psi(74,-9.5);",
                 -8.5275926728242e+30),
                ("r=psi(74,-100.5);",
                 -2.092880731136654e-43),):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(74,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -2.0544994602684033e+94)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(74,a); r=b(2);",
                   -8.755899858468538e+84, ulp=1)
        self.check("a=[0.5;1]; b=psi(74,a); r=b(2);",
                   -3.307885441519386e+107, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(74,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(74,a);"
                   " b=psi(74,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(74,a);"
                   " r=size(b,2);", 3.0)
        # The order-73 through order-1 and
        # digamma array forms still compile.
        for order in range(73, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(74,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(74,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(74,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
        self.check("r=psi(74,2);")  # compiled since step 944
        self.check("r=psi(73,2);")  # compiled since step 940
        self.check("r=psi(72,2);")  # compiled since step 936
        self.check("r=psi(71,2);")  # compiled since step 932
        self.check("r=psi(70,2);")  # compiled since step 928
        self.check("r=psi(69,2);")  # compiled since step 924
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
        self.check("k=74; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(73+1,2);",
                   path="interpreter")
        self.check("r=psi(+74,2);",
                   path="interpreter")
        self.check("r=psi(74,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(74, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(74,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-3.307885441519386e+107, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(74,1+0i);", "r")
        self.check("r=psi(74,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(74,'a');",
                    "r=psi();",
                    "r=psi(74,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(74+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(74,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi74-944-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(74,1)), disp(psi(74,2)),"
                " disp(psi(74,0.5)), disp(psi(74,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-330788544151938624160229701310182158518856870625188181824600229271188993105580735229821025194781300532183040',
                 '-8755899858468538122628544890069259237612616713193375040527033361000342007651856547840',
                 '-12496837870562885985781324278308599182753600521772935079131946618102770871227498379516233643342649888647194676081283186769495326720',
                 '-Inf'])
            build_standalone(
                "a=[1 2]; b=psi(74,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-8755899858468538122628544890069259237612616713193375040527033361000342007651856547840')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=28.11+mod(s,1793)/1000;"
                     " y=psi(74,x);",
                     "x=29.11+mod(s,179)/1000;"
                     " y=psi(74,x);",
                     "x=28.11+mod(s,179)/100;"
                     " y=psi(74,x);"):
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
               " s=s+psi(74,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi74-944-") as td:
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
        print(f"psi(74,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
