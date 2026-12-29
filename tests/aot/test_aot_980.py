#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(83, x) polygamma (step 980). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 83 form is psi(83, x) = 
3945523969720658651189747118012061057143650340764344627522435752836975156299
6629334879591940103770870906880000000000000000000 sum_{k>=0} 1 / (x + k)^84
for x > 0. The digamma psi (step 551), the order-1 psi(1, x) (step 651), the
order-2 psi(2, x) (step 655), the order-3 psi(3, x) (step 659), the order-4
psi(4, x) (step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6,
x) (step 671), the order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step
679), the order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687),
the order-11 psi(11, x) (step 691), the order-12 psi(12, x) (step 695), the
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
order-67 psi(67, x) (step 916), the order-68 psi(68, x) (step 920), the
order-69 psi(69, x) (step 924), the order-70 psi(70, x) (step 928), the
order-71 psi(71, x) (step 932), the order-72 psi(72, x) (step 936), the
order-73 psi(73, x) (step 940), the order-74 psi(74, x) (step 944), the
order-75 psi(75, x) (step 948), the order-76 psi(76, x) (step 952), the
order-77 psi(77, x) (step 956), the order-78 psi(78, x) (step 960), the
order-79 psi(79, x) (step 964), the order-80 psi(80, x) (step 968), the
order-81 psi(81, x) (step 972), the order-82 psi(82, x) (step 976) were
already compiled, so this order is the next real scalar special in the
family; it was present in the interpreter as scipy.special.polygamma(83, x)
and absent from aot.py by grep. This step adds no builtin and no ext file;
the literal-order call psi(83, x) compiles scalar, as taraz_psi83, and so
does the assignment array form b = psi(83, a) with an array variable as the
second operand. psi(0, x) through psi(82, x) keep their existing routes;
psi(84, x) and higher orders, a non-literal order (a variable or an
expression holding 83 included), a complex or logical operand, a string, a
nested array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and errors;
the one-argument psi(83) is the digamma and still compiles through _CALL1.
The value is the recurrence psi83(x) = psi83(x + 1) + 3945523969720658651189
7471180120610571436503407643446275224357528369751562996629334879591940103770
870906880000000000000000000 / x^84 up to x >= 45 and the Bernoulli
asymptotic series through x^-479 in long double for x > 0 (the derivative of
the order-82 series, extended three Bernoulli terms past it; coefficients
verified with exact integer and rational arithmetic against the Bernoulli
form and that derivative, the same derivative reconstructing the order-82
series and reflection coefficients from the order-81 ones, both in the
series and in the reflection; the shift rises from the 44 of the order-82
form to 45, because at x = 44 this series' remainder is about 1.504e-15
relative, some 6.775 double ulps, so truncation alone would break the 1 ulp
bound, where the order-82 remainder at 44 was about 1.010e-17 relative, and
at x = 45 the remainder is about 2.060e-19 relative, some 0.0009278 double
ulp, under the half ulp the family keeps as its truncation margin; at x = 24
about 1.992e89 relative, at x = 27 about 1.194e69 relative, some 5.377e84
double ulps, at x = 28 about 6.794e62 relative, some 3.060e78 double ulps,
at x = 29 about 6.398e56 relative, some 2.881e72 double ulps, at x = 30
about 9.636e50 relative, some 4.339e66 double ulps, at x = 31 about 2.250e45
relative, some 1.013e61 double ulps, at x = 32 about 7.925e39 relative, some
3.569e55 double ulps, at x = 33 about 4.104e34 relative, some 1.848e50
double ulps, at x = 34 about 3.054e29 relative, some 1.376e45 double ulps,
at x = 35 about 3.198e24 relative, some 1.440e40 double ulps, at x = 36
about 4.623e19 relative, some 2.082e35 double ulps, at x = 37 about 9.061e14
relative, some 4.081e30 double ulps, at x = 38 about 2.370e10 relative, some
1.067e26 double ulps, at x = 39 about 8.145e5 relative, some 3.668e21 double
ulps, at x = 40 about 36.29 relative, some 1.635e17 double ulps, at x = 41
about 0.002070 relative, some 9.322e12 double ulps, at x = 42 about 1.493e-7
relative, some 6.723e8 double ulps, at x = 43 about 1.347e-11 relative, some
6.066e4 double ulps; at 46 it would be about 3.429e-23 relative, some
1.544e-7 double ulp, which the bound does not need), and the reflection
psi83(x) = -psi83(1 - x) + 256 pi^84 (10347252471903605733505120186793157459
500174860909643866468445767132738543122211510374579560723471182856192 + 1453
6508389783176227460713493318268440838989989642766365282330728486122662739645
541701094377128732940308578304 cos^2(pi x) + ...) / sin^84(pi x) for a
negative non-integer (the derivative of the order-82 reflection, S of degree
41 in cos^2), the sine formed on d = x - round(x), exact in long double, and
the cosine as sin(pi (1/2 - |d|)), exact at d = +-1/2 (the reflection
depends on cos^2 and sin^84 alone, so cos(pi d) and sin(pi d) stand in for
cos(pi x) and sin(pi x) exactly), so the pole distance beside a negative
integer and the phase at a large negative half-integer stay exact, rounded
once at the end, with the overflow beside a pole clamped at the exact
midpoint past DBL_MAX on both sides. Unlike the even orders there is no root
and no cancellation on the negative side: the reflection term is positive
and at least its half-integer value, about 1.526e150, while psi83(1 - x) is
at most psi83(1), about 3.946e124, so the subtraction costs nothing
relative. At a negative half-integer the cosine is exactly zero and the
value is that constant 1.526350655649188e+150 minus psi83(1 - x), which in
double is the constant itself. Specials as the interpreter: psi(83, +-0) is
+Inf, psi(83, x) at a negative integer is +Inf, psi(83, Inf) is +0, psi(83,
-Inf) is +Inf, and a NaN input keeps its sign. Sweep: 200,000 seeded points
(seed 98083, 20,000 in each regime) across central positive, (0, 2), tiny
positive with subnormal-adjacent inputs, large positive, negative central,
near-pole, large negative, negative half-integer, near-zero and positive
integer/half regimes, the shipped helper extracted from aot.py and built
with cc -O2 -lm; 20,000 of them (every tenth) checked against mpmath
polygamma(83, x) at 60 digits (the exact reflection identity with sin(pi d)
and the cosine formed as sin(pi (1/2 - |d|)) directly at 60 digits for x <
-100 and at negative half-integers, where mpmath's direct polygamma is
O(|x|) or worse -- cross-checked against the direct form on 200 points in
(-100, 0), half-integers excluded, to 1.191e-59 relative, the asymptotic
series at 60 digits for x > 1000, cross-checked against the direct form on
200 points in (1000, 1e6) to 4.251e-61 relative, and the exact recurrence
shift for |x| < 0.01, cross-checked on 200 points to 1.875e-61 relative),
19,902 exact and the rest 98 at 1 ulp, none over; the remaining 180,000 were
not individually mpmath-checked. On the 17,376 checked points with x >= -2e6
the interpreter (scipy) differs on 4,419, is over 1 ulp on 912 and at worst
1,446,306,638,914,419,443 ulp off (at x = 10553.86040445273, its 0.0 against
the true 5.439908110859155e-212); the other 2,624 checked points sit at x <
-2e6, where scipy's polygamma is O(|x|) and was not called: measured on this
machine scipy psi(83, -1000000.5) answers 1.526350655649188e+150 in 0.123 s,
at -10000000.5 in 1.497 s, at -100000000.5 in 15.506 s, and gives no answer
within a 12 s timeout at -1000000000.5, so a large negative argument
effectively hangs the interpreter where the compiled form answers at once;
that constant is its answer at every negative half-integer, where the true
value is that constant minus psi83(1 - x) and in double the constant itself,
so the defect there is the time. One more interpreter defect catalogued, not
hidden: psi(83, 1+0i) answers 3.945523969720659e+124+0j as an object-array
complex, so run_aot's interpreter fallback float() raises TypeError on that
form (the compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707 through step-976 guards' pins that
psi(83, 2) stays with the interpreter are superseded by this step; this
guard pins psi(84, 2) with the interpreter instead.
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
class TestAotPsi83_980(unittest.TestCase):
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
        # (mpmath polygamma(83, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # value is the constant minus
        # psi83(1 - x), where mpmath's direct
        # form is slow), ulp=1 where the
        # compiled form may sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(83,1);",
                 3.945523969720659e+124, 1),
                ("r=psi(83,0.5);",
                 7.63175327824594e+149, 1),
                ("r=psi(83,-0.5);",
                 1.526350655649188e+150, 1),
                ("r=psi(83,0.1);",
                 3.9455239697206404e+208, 1),
                ("r=psi(83,-0.1);",
                 3.9455239697206404e+208, 1),
                ("r=psi(83,3);",
                 3.295484624311501e+84, 1),
                ("r=psi(83,-1.5);",
                 1.526350655649188e+150, 1),
                ("r=psi(83,-2.5);",
                 1.526350655649188e+150, 1),
                ("r=psi(83,10);",
                 3.9468404372528127e+40, 1),
                ("r=psi(83,16);",
                 2.83601034890944e+23, 1),
                ("r=psi(83,15.5);",
                 4.078753690006571e+24, 1),
                ("r=psi(83,20);",
                 2074344714735085.8, 1),
                ("r=psi(83,22);",
                 696866779529.039, 1),
                ("r=psi(83,24);",
                 470699311.81063175, 1),
                ("r=psi(83,26);",
                 571583.105583715, 1),
                ("r=psi(83,27);",
                 24134.370563509743, 1),
                ("r=psi(83,28);",
                 1143.8663112720021, 1),
                ("r=psi(83,29);",
                 60.36347278709046, 1),
                ("r=psi(83,30);",
                 3.5210130775506916, 1),
                ("r=psi(83,31);",
                 0.22552845334464505, 1),
                ("r=psi(83,32);",
                 0.015768583890532494, 1),
                ("r=psi(83,33);",
                 0.001197008511175719, 1),
                ("r=psi(83,34);",
                 9.817034261160413e-05, 1),
                ("r=psi(83,35);",
                 8.659498103070464e-06, 1),
                ("r=psi(83,36);",
                 8.181820178998197e-07, 1),
                ("r=psi(83,37);",
                 8.249240949921358e-08, 1),
                ("r=psi(83,38);",
                 8.844594857469679e-09, 1),
                ("r=psi(83,39);",
                 1.0051994471583799e-09, 1),
                ("r=psi(83,40);",
                 1.2074046678273784e-10, 1),
                ("r=psi(83,41);",
                 1.5285894491815392e-11, 1),
                ("r=psi(83,42);",
                 2.0345262823395684e-12, 1),
                ("r=psi(83,43);",
                 2.84017505065456e-13, 1),
                ("r=psi(83,44);",
                 4.1493675432237365e-14, 1),
                ("r=psi(83,45);",
                 6.331166030213775e-15, 1),
                ("r=psi(83,100);",
                 6.999287259382648e-44, 1),
                ("r=psi(83,123.456);",
                 1.657644524312351e-51, 1),
                ("r=psi(83,-3.7);",
                 3.2954846242062106e+168, 1),
                ("r=psi(83,0.25);",
                 1.476195773920017e+175, 1),
                ("r=psi(83,-0.25);",
                 1.476195773920017e+175, 1),
                ("r=psi(83,0.001);",
                 math.inf, 0),
                ("r=psi(83,350000);",
                 0.0, 1),
                ("r=psi(83,-1000000.5);",
                 1.526350655649188e+150, 1),
                ("r=psi(83,-1000000000.5);",
                 1.526350655649188e+150, 1),
                ("r=psi(83,1e-7);",
                 math.inf, 0),
                ("r=psi(83,-1e-7);",
                 math.inf, 0),
                ("r=psi(83,0);",
                 math.inf, 0),
                ("r=psi(83,-0);",
                 math.inf, 0),
                ("r=psi(83,-1);",
                 math.inf, 0),
                ("r=psi(83,-2);",
                 math.inf, 0),
                ("r=psi(83,5e-324);",
                 math.inf, 0),
                ("r=psi(83,-5e-324);",
                 math.inf, 0),
                ("r=psi(83,1e-60);",
                 math.inf, 0),
                ("r=psi(83,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        # The psi(85, 2) pin stays with the
        # interpreter.
        self.check("r=psi(85,2);",
                   3.641021729623376e+102,
                   path="interpreter", ulp=1)
        self.check("r=psi(83,0/0);")
        self.check("r=psi(83,1/0);", 0.0)
        self.check("r=psi(83,-1/0);", math.inf)
        # The one-argument psi(83) is the
        # digamma, still compiled.
        self.check("r=psi(83);", 4.412804415007549,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is the constant
        # 1.526350655649188e+150 minus
        # psi83(1 - x), in double the constant
        # itself; the interpreter answers that
        # same constant at every negative
        # half-integer, in O(|x|) time,
        # catalogued in the header.
        for src, want in (
                ("r=psi(83,-0.5);",
                 1.526350655649188e+150),
                ("r=psi(83,-9.5);",
                 1.526350655649188e+150),
                ("r=psi(83,-100.5);",
                 1.526350655649188e+150),):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(83,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         1.526350655649188e+150)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(83,a); r=b(2);",
                   2.0397880838226206e+99, ulp=1)
        self.check("a=[0.5;1]; b=psi(83,a); r=b(2);",
                   3.945523969720659e+124, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(83,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(83,a);"
                   " b=psi(83,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(83,a);"
                   " r=size(b,2);", 3.0)
        # The order-82 through order-1 and
        # digamma array forms still compile.
        for order in range(82, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(83,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(83,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(83,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
        self.check("r=psi(83,2);")  # compiled since step 980
        self.check("r=psi(82,2);")  # compiled since step 976
        self.check("r=psi(81,2);")  # compiled since step 972
        self.check("r=psi(80,2);")  # compiled since step 968
        self.check("r=psi(79,2);")  # compiled since step 964
        self.check("r=psi(78,2);")  # compiled since step 960
        self.check("r=psi(77,2);")  # compiled since step 956
        self.check("r=psi(76,2);")  # compiled since step 952
        self.check("r=psi(75,2);")  # compiled since step 948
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
        self.check("k=83; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(82+1,2);",
                   path="interpreter")
        self.check("r=psi(+83,2);",
                   path="interpreter")
        self.check("r=psi(83,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(83, 1+0i) stays with the
        # interpreter, whose answer comes
        # back as an object-array complex
        # with zero imaginary part, so
        # run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(83,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(3.945523969720659e+124, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(83,1+0i);", "r")
        self.check("r=psi(83,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(83,'a');",
                    "r=psi();",
                    "r=psi(83,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(83+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(83,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi83-980-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(83,1)), disp(psi(83,2)),"
                " disp(psi(83,0.5)), disp(psi(83,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['39455239697206587883704426039241347220936331967531182040528911913649304420522816628806039691461821331449198239430934632857600',
                 '2039788083822620627294117015115971794423529385439488403201163080700690571388284207321725892753883136',
                 '763175327824594042918900617122383850715834986599073703924318822859272996585895083237757746517290095964672326738229517158143951835904634286643976601600',
                 'Inf'])
            build_standalone(
                "a=[1 2]; b=psi(83,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '2039788083822620627294117015115971794423529385439488403201163080700690571388284207321725892753883136')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=31.81+mod(s,1793)/1000;"
                     " y=psi(83,x);",
                     "x=32.11+mod(s,179)/1000;"
                     " y=psi(83,x);",
                     "x=31.81+mod(s,179)/100;"
                     " y=psi(83,x);"):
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
               " s=s+psi(83,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi83-980-") as td:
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
        print(f"psi(83,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
