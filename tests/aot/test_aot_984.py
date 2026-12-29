#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(84, x) polygamma (step 984). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 84 form is psi(84, x) = -33
1424013456535326699938757913013128800066628624204948711884603238305913129171686
4129885722968716753156177920000000000000000000 sum_{k>=0} 1 / (x + k)^85 for x
> 0. The digamma psi (step 551), the order-1 psi(1, x) (step 651), the order-2
psi(2, x) (step 655), the order-3 psi(3, x) (step 659), the order-4 psi(4, x)
(step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671),
the order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the order-9
psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the order-11 psi(11,
x) (step 691), the order-12 psi(12, x) (step 695), the order-13 psi(13, x)
(step 699), the order-14 psi(14, x) (step 703), the order-15 psi(15, x) (step
707), the order-16 psi(16, x) (step 711), the order-17 psi(17, x) (step 715),
the order-18 psi(18, x) (step 719), the order-19 psi(19, x) (step 723), the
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
order-72 psi(72, x) (step 936), the order-73 psi(73, x) (step 940), the
order-74 psi(74, x) (step 944), the order-75 psi(75, x) (step 948), the
order-76 psi(76, x) (step 952), the order-77 psi(77, x) (step 956), the
order-78 psi(78, x) (step 960), the order-79 psi(79, x) (step 964), the
order-80 psi(80, x) (step 968), the order-81 psi(81, x) (step 972), the
order-82 psi(82, x) (step 976), the order-83 psi(83, x) (step 980) were already
compiled, so this order is the next real scalar special in the family; it was
present in the interpreter as scipy.special.polygamma(84, x) and absent from
aot.py by grep. This step adds no builtin and no ext file; the literal-order
call psi(84, x) compiles scalar, as taraz_psi84, and so does the assignment
array form b = psi(84, a) with an array variable as the second operand. psi(0,
x) through psi(83, x) keep their existing routes; psi(85, x) and higher orders,
a non-literal order (a variable or an expression holding 84 included), a
complex or logical operand, a string, a nested array expression, a literal
array, a wrong arity and a second requested output stay with the interpreter
and its exact answers and errors; the one-argument psi(84) is the digamma and
still compiles through _CALL1. The value is the recurrence psi84(x) = psi84(x +
1) - 33142401345653532669993875791301312880006662862420494871188460323830591312
91716864129885722968716753156177920000000000000000000 / x^85 up to x >= 45 and
the Bernoulli asymptotic series through x^-486 in long double for x > 0 (the
derivative of the order-83 series, extended three Bernoulli terms past it;
coefficients verified with exact integer and rational arithmetic against the
Bernoulli form and that derivative, the same derivative reconstructing the
order-83 series and reflection coefficients from the order-82 ones, both in the
series and in the reflection; the shift stays at the 45 of the order-83 form,
because at x = 44 this series' remainder is about 2.451e-13 relative, some 1104
double ulps, so truncation alone would break the 1 ulp bound, where the
order-83 remainder at 44 was about 1.504e-15 relative, and at x = 45 the
remainder is about 2.935e-17 relative, some 0.1322 double ulp, under the half
ulp the family keeps as its truncation margin; at x = 24 about 1.224e93
relative, at x = 27 about 3.622e72 relative, some 1.631e88 double ulps, at x =
28 about 1.658e66 relative, some 7.465e81 double ulps, at x = 29 about 1.265e60
relative, some 5.697e75 double ulps, at x = 30 about 1.555e54 relative, some
7.003e69 double ulps, at x = 31 about 2.984e48 relative, some 1.344e64 double
ulps, at x = 32 about 8.690e42 relative, some 3.914e58 double ulps, at x = 33
about 3.743e37 relative, some 1.686e53 double ulps, at x = 34 about 2.330e32
relative, some 1.049e48 double ulps, at x = 35 about 2.051e27 relative, some
9.236e42 double ulps, at x = 36 about 2.505e22 relative, some 1.128e38 double
ulps, at x = 37 about 4.166e17 relative, some 1.876e33 double ulps, at x = 38
about 9.286e12 relative, some 4.182e28 double ulps, at x = 39 about 2.732e8
relative, some 1.231e24 double ulps, at x = 40 about 10463 relative, some
4.712e19 double ulps, at x = 41 about 0.5147 relative, some 2.318e15 double
ulps, at x = 42 about 3.214e-5 relative, some 1.447e11 double ulps, at x = 43
about 2.519e-9 relative, some 1.134e7 double ulps; at 46 it would be about
4.283e-21 relative, some 1.929e-5 double ulp, which the bound does not need),
and the reflection psi84(x) = psi84(1 - x) - 256 pi^85 cos(pi x) (2994218598720
6255336535857082327162108275994667601942815348010901411395363101556850273653437
358237459977076736 + 1386493075248797047304526908018813822864492686016434708987
0428610180870669074507054416158230267044079286016278528 cos^2(pi x) + ...) /
sin^85(pi x) for a negative non-integer (the derivative of the order-83
reflection, S of degree 41 in cos^2), the sine formed on d = x - round(x),
exact in long double, and the cosine as sin(pi (1/2 - |d|)), exact at d = +-1/2
(the (-1)^round(x) signs of cos(pi x) and sin^85(pi x) cancel in the quotient,
so cos(pi d) and sin(pi d) stand in for cos(pi x) and sin(pi x) exactly), so
the pole distance beside a negative integer and the phase at a large negative
half-integer stay exact, rounded once at the end, with the overflow beside a
pole clamped at the exact midpoint past DBL_MAX on both sides. As in the other
even orders the reflection's two terms cancel at the one root in each negative
interval; there psi84(1 - x) is at most |psi84(1)|, about 3.314e126, in
magnitude (and under |psi84(2)|, about 8.567e100, past the first interval), so
the cancellation's absolute floor is a few long-double ulps of that and no
relative claim stands at the root itself. At a negative half-integer the cosine
is exactly zero and the value is psi84(1 - x), falling away at once (at -9.5,
-5.241843144979382e+39). Specials as the interpreter: psi(84, +-0) is -Inf,
psi(84, x) at a negative integer is -Inf, psi(84, Inf) is -0, psi(84, -Inf) is
-Inf, and a NaN input keeps its sign. Sweep: 200,000 seeded points (seed 98484,
20,000 in each regime) across central positive, (0, 2), tiny positive with
subnormal-adjacent inputs, large positive, negative central, near-pole, large
negative, negative half-integer, near-zero and positive integer/half regimes,
the shipped helper extracted from aot.py and built with cc -O2 -lm; 20,000 of
them (every tenth) checked against mpmath polygamma(84, x) at 60 digits (the
exact reflection identity with sin(pi d) and the cosine formed as sin(pi (1/2 -
|d|)) directly at 60 digits for x < -100 and at negative half-integers, where
mpmath's direct polygamma is O(|x|) or worse -- cross-checked against the
direct form on 200 points in (-100, 0), half-integers excluded, to 1.082e-59
relative, the asymptotic series at 60 digits for x > 1000, cross-checked
against the direct form on 200 points in (1000, 1e6) to 6.056e-60 relative, and
the exact recurrence shift for |x| < 0.01, cross-checked on 200 points to
1.545e-61 relative), 19,877 exact and the rest 123 at 1 ulp, none over; the
remaining 180,000 were not individually mpmath-checked. On the 17,937 checked
points with x >= -2e6 the interpreter (scipy) differs on 5,139, is over 1 ulp
on 2,322 and at worst 6,275,695,479,960,918,421 ulp off (at x = -658585.5, its
-3.56966081950975e+111 against the true -0.0); the other 2,063 checked points
sit at x < -2e6, where scipy's polygamma is O(|x|) and was not called: measured
on this machine scipy psi(84, -1000000.5) answers -3.56966081950975e+111 in
0.319 s, at -10000000.5 in 2.133 s, at -100000000.5 in 23.013 s, and gives no
answer within a 12 s timeout at -1000000000.5, so a large negative argument
effectively hangs the interpreter where the compiled form answers at once; that
constant is its answer at every negative half-integer, where the true value is
psi84(1 - x) and falls away at once, so the defect there is the value as well
as the time. One more interpreter defect catalogued, not hidden: psi(84, 1+0i)
answers -3.314240134565353e+126+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the compiled form
never sees a complex operand). The interpreter's behaviour is unchanged. The
step-707 through step-980 guards' pins that psi(84, 2) stays with the
interpreter are superseded by this step; this guard pins psi(85, 2) with the
interpreter instead.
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
class TestAotPsi84_984(unittest.TestCase):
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
        # (mpmath polygamma(84, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # value is psi84(1 - x), where mpmath's
        # direct form is slow), ulp=1 where the
        # compiled form may sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(84,1);",
                 -3.314240134565353e+126, 1),
                ("r=psi(84,0.5);",
                 -1.282134550745318e+152, 1),
                ("r=psi(84,-0.5);",
                 -3.56966081950975e+111, 1),
                ("r=psi(84,0.1);",
                 -3.314240134565338e+211, 1),
                ("r=psi(84,-0.1);",
                 3.314240134565338e+211, 1),
                ("r=psi(84,3);",
                 -9.227356947998386e+85, 1),
                ("r=psi(84,-1.5);",
                 -4.9600178003731393e+92, 1),
                ("r=psi(84,-2.5);",
                 -1.8819158614348033e+80, 1),
                ("r=psi(84,10);",
                 -3.3152453808684446e+41, 1),
                ("r=psi(84,16);",
                 -1.4883623098366898e+24, 1),
                ("r=psi(84,15.5);",
                 -2.209713734508286e+25, 1),
                ("r=psi(84,20);",
                 -8705206922331453.0, 1),
                ("r=psi(84,22);",
                 -2657913744702.557, 1),
                ("r=psi(84,24);",
                 -1645224007.9186041, 1),
                ("r=psi(84,26);",
                 -1843631.5344239562, 1),
                ("r=psi(84,27);",
                 -74951.00589713913, 1),
                ("r=psi(84,28);",
                 -3424.992667955043, 1),
                ("r=psi(84,29);",
                 -174.48415250030789, 1),
                ("r=psi(84,30);",
                 -9.837027824399605, 1),
                ("r=psi(84,31);",
                 -0.6096708766226742, 1),
                ("r=psi(84,32);",
                 -0.041289294876046614, 1),
                ("r=psi(84,33);",
                 -0.003038909505235085, 1),
                ("r=psi(84,34);",
                 -0.00024186689434461045, 1),
                ("r=psi(84,35);",
                 -2.072245497058609e-05, 1),
                ("r=psi(84,36);",
                 -1.9032963661765445e-06, 1),
                ("r=psi(84,37);",
                 -1.8668727990846374e-07, 1),
                ("r=psi(84,38);",
                 -1.9486835856937047e-08, 1),
                ("r=psi(84,39);",
                 -2.1576460025647006e-09, 1),
                ("r=psi(84,40);",
                 -2.5265742944793316e-10, 1),
                ("r=psi(84,41);",
                 -3.1202827636996e-11, 1),
                ("r=psi(84,42);",
                 -4.053683012704068e-12, 1),
                ("r=psi(84,43);",
                 -5.526654581558435e-13, 1),
                ("r=psi(84,44);",
                 -7.889797701188147e-14, 1),
                ("r=psi(84,45);",
                 -1.176954997165462e-14, 1),
                ("r=psi(84,100);",
                 -5.83452876819857e-44, 1),
                ("r=psi(84,123.456);",
                 -1.1184599079193398e-51, 1),
                ("r=psi(84,-3.7);",
                 -9.227356947777396e+170, 1),
                ("r=psi(84,0.25);",
                 -4.960017800371257e+177, 1),
                ("r=psi(84,-0.25);",
                 4.960017800371257e+177, 1),
                ("r=psi(84,0.001);",
                 -math.inf, 0),
                ("r=psi(84,350000);",
                 -0.0, 1),
                ("r=psi(84,-1000000.5);",
                 -0.0, 1),
                ("r=psi(84,-1000000000.5);",
                 -0.0, 1),
                ("r=psi(84,1e-7);",
                 -math.inf, 0),
                ("r=psi(84,-1e-7);",
                 math.inf, 0),
                ("r=psi(84,0);",
                 -math.inf, 0),
                ("r=psi(84,-0);",
                 -math.inf, 0),
                ("r=psi(84,-1);",
                 -math.inf, 0),
                ("r=psi(84,-2);",
                 -math.inf, 0),
                ("r=psi(84,5e-324);",
                 -math.inf, 0),
                ("r=psi(84,-5e-324);",
                 math.inf, 0),
                ("r=psi(84,1e-60);",
                 -math.inf, 0),
                ("r=psi(84,-1e-60);",
                 math.inf, 0),):
            self.check(src, want, ulp=ulp)
        # The psi(85, 2) pin stays with the
        # interpreter.
        self.check("r=psi(85,2);",
                   3.641021729623376e+102,
                   path="interpreter", ulp=1)
        self.check("r=psi(84,0/0);")
        self.check("r=psi(84,1/0);", -0.0)
        self.check("r=psi(84,-1/0);", -math.inf)
        # The one-argument psi(84) is the
        # digamma, still compiled.
        self.check("r=psi(84);", 4.424852607778633,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi84(1 - x), falling
        # away at once; the interpreter answers
        # -3.56966081950975e+111 at every
        # negative half-integer, in O(|x|)
        # time, catalogued in the header.
        for src, want in (
                ("r=psi(84,-0.5);",
                 -3.56966081950975e+111),
                ("r=psi(84,-9.5);",
                 -5.241843144979382e+39),
                ("r=psi(84,-100.5);",
                 -1.6616085410967473e-44),):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(84,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -3.56966081950975e+111)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(84,a); r=b(2);",
                   -8.567109952055002e+100, ulp=1)
        self.check("a=[0.5;1]; b=psi(84,a); r=b(2);",
                   -3.314240134565353e+126, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(84,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(84,a);"
                   " b=psi(84,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(84,a);"
                   " r=size(b,2);", 3.0)
        # The order-83 through order-1 and
        # digamma array forms still compile.
        for order in range(83, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(84,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(84,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(84,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
        self.check("r=psi(84,2);")  # compiled since step 984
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
        self.check("k=84; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(83+1,2);",
                   path="interpreter")
        self.check("r=psi(+84,2);",
                   path="interpreter")
        self.check("r=psi(84,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(84, 1+0i) stays with the
        # interpreter, whose answer comes
        # back as an object-array complex
        # with zero imaginary part, so
        # run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(84,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-3.314240134565353e+126, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(84,1+0i);", "r")
        self.check("r=psi(84,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(84,'a');",
                    "r=psi();",
                    "r=psi(84,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(84+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(84,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi84-984-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(84,1)), disp(psi(84,2)),"
                " disp(psi(84,0.5)), disp(psi(84,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-3314240134565353194347765165389614935400204142125657101349824688080951914740638874242985324914117514745812781330702266605240320',
                 '-85671099520550022150635616499534451948029853953403386819693260953254895519575615147439999077169758208',
                 '-128213455074531791941988060720491581427022198868599038722871955367177260611528382177550420280925502860154443754386903274942967845770199224810171782922240',
                 '-Inf'])
            build_standalone(
                "a=[1 2]; b=psi(84,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-85671099520550022150635616499534451948029853953403386819693260953254895519575615147439999077169758208')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=31.81+mod(s,1793)/1000;"
                     " y=psi(84,x);",
                     "x=32.11+mod(s,179)/1000;"
                     " y=psi(84,x);",
                     "x=31.81+mod(s,179)/100;"
                     " y=psi(84,x);"):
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
               " s=s+psi(84,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi84-984-") as td:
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
        print(f"psi(84,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
