#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(86, x) polygamma (step 992). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 86 form is psi(86, x) = -24
2270953836727323817655232034412597152848705524293817508387644967201622497424502
76789464634901319465571660595200000000000000000000 sum_{k>=0} 1 / (x + k)^87
for x > 0. The digamma psi (step 551), the order-1 psi(1, x) (step 651), the
order-2 psi(2, x) (step 655), the order-3 psi(3, x) (step 659), the order-4
psi(4, x) (step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6, x)
(step 671), the order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679),
the order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the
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
order-67 psi(67, x) (step 916), the order-68 psi(68, x) (step 920), the
order-69 psi(69, x) (step 924), the order-70 psi(70, x) (step 928), the
order-71 psi(71, x) (step 932), the order-72 psi(72, x) (step 936), the
order-73 psi(73, x) (step 940), the order-74 psi(74, x) (step 944), the
order-75 psi(75, x) (step 948), the order-76 psi(76, x) (step 952), the
order-77 psi(77, x) (step 956), the order-78 psi(78, x) (step 960), the
order-79 psi(79, x) (step 964), the order-80 psi(80, x) (step 968), the
order-81 psi(81, x) (step 972), the order-82 psi(82, x) (step 976), the
order-83 psi(83, x) (step 980), the order-84 psi(84, x) (step 984), the
order-85 psi(85, x) (step 988) were already compiled, so this order is the next
real scalar special in the family; it was present in the interpreter as
scipy.special.polygamma(86, x) and absent from aot.py by grep. This step adds
no builtin and no ext file; the literal-order call psi(86, x) compiles scalar,
as taraz_psi86, and so does the assignment array form b = psi(86, a) with an
array variable as the second operand. psi(0, x) through psi(85, x) keep their
existing routes; psi(87, x) and higher orders, a non-literal order (a variable
or an expression holding 86 included), a complex or logical operand, a string,
a nested array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and errors;
the one-argument psi(86) is the digamma and still compiles through _CALL1. The
value is the recurrence psi86(x) = psi86(x + 1) - 24227095383672732381765523203
4412597152848705524293817508387644967201622497424502767894646349013194655716605
95200000000000000000000 / x^87 up to x >= 46 and the Bernoulli asymptotic
series through x^-500 in long double for x > 0 (the derivative of the order-85
series, extended three Bernoulli terms past it; coefficients verified with
exact integer and rational arithmetic against the Bernoulli form and that
derivative, the same derivative reconstructing the order-85 series and
reflection coefficients from the order-84 ones, both in the series and in the
reflection; the shift stays at the 46 of the order-85 form, because at x = 45
this series' remainder is about 7.763e-13 relative, some 3496 double ulps, so
truncation alone would break the 1 ulp bound, where the order-85 remainder at
45 was about 4.569e-15 relative, and at x = 46 the remainder is about 8.707e-17
relative, some 0.3921 double ulp, under the half ulp the family keeps as its
truncation margin; at x = 24 about 6.022e100 relative, at x = 27 about 4.346e79
relative, some 1.957e95 double ulps, at x = 28 about 1.286e73 relative, some
5.793e88 double ulps, at x = 29 about 6.448e66 relative, some 2.904e82 double
ulps, at x = 30 about 5.281e60 relative, some 2.378e76 double ulps, at x = 31
about 6.842e54 relative, some 3.081e70 double ulps, at x = 32 about 1.362e49
relative, some 6.135e64 double ulps, at x = 33 about 4.059e43 relative, some
1.828e59 double ulps, at x = 34 about 1.767e38 relative, some 7.957e53 double
ulps, at x = 35 about 1.099e33 relative, some 4.950e48 double ulps, at x = 36
about 9.578e27 relative, some 4.313e43 double ulps, at x = 37 about 1.148e23
relative, some 5.168e38 double ulps, at x = 38 about 1.859e18 relative, some
8.372e33 double ulps, at x = 39 about 4.008e13 relative, some 1.805e29 double
ulps, at x = 40 about 1.134e9 relative, some 5.105e24 double ulps, at x = 41
about 41490 relative, some 1.869e20 double ulps, at x = 42 about 1.941
relative, some 8.743e15 double ulps, at x = 43 about 1.148e-4 relative, some
5.170e11 double ulps, at x = 44 about 8.485e-9 relative, some 3.821e7 double
ulps; at 47 it would be about 1.187e-20 relative, some 5.346e-5 double ulp,
which the bound does not need), and the reflection psi86(x) = psi86(1 - x) -
256 pi^87 cos(pi x) (9079489975567821169375172218003992854737166380655697601432
0966430043718436674837766466457354691256790550275162112 + 440989321091586577804
7665624214239540889845421804213336185369417121191751538316365977811592313996852
3108921854918656 cos^2(pi x) + ...) / sin^87(pi x) for a negative non-integer
(the derivative of the order-85 reflection, S of degree 42 in cos^2), the sine
formed on d = x - round(x), exact in long double, and the cosine as sin(pi (1/2
- |d|)), exact at d = +-1/2 (the (-1)^round(x) signs of cos(pi x) and sin^87(pi
x) cancel in the quotient, so cos(pi d) and sin(pi d) stand in for cos(pi x)
and sin(pi x) exactly), so the pole distance beside a negative integer and the
phase at a large negative half-integer stay exact, rounded once at the end,
with the overflow beside a pole clamped at the exact midpoint past DBL_MAX on
both sides. As in the other even orders the reflection's two terms cancel at
the one root in each negative interval; there psi86(1 - x) is at most
|psi86(1)|, about 2.423e130, in magnitude (and under |psi86(2)|, about
1.566e104, past the first interval), so the cancellation's absolute floor is a
few long-double ulps of that and no relative claim stands at the root itself.
At a negative half-integer the cosine is exactly zero and the value is psi86(1
- x), falling away at once (at -9.5, -3.475290397450526e41). Specials as the
interpreter: psi(86, +-0) is -Inf, psi(86, x) at a negative integer is -Inf,
psi(86, Inf) is -0, psi(86, -Inf) is -Inf, and a NaN input keeps its sign.
Sweep: 200,000 seeded points (seed 99286, 20,000 in each regime) across central
positive, (0, 2), tiny positive with subnormal-adjacent inputs, large positive,
negative central, near-pole, large negative, negative half-integer, near-zero
and positive integer/half regimes, the shipped helper extracted from aot.py and
built with cc -O2 -lm; 20,000 of them (every tenth) checked against mpmath
polygamma(86, x) at 60 digits (the exact reflection identity with sin(pi d) and
the cosine formed as sin(pi (1/2 - |d|)) directly at 60 digits for x < -100 and
at negative half-integers, where mpmath's direct polygamma is O(|x|) or worse
and inaccurate at -1.5 and -2.5 -- cross-checked against the direct form on 200
points in (-100, 0), half-integers excluded, to 1.119e-59 relative, the
asymptotic series at 60 digits for x > 1000, cross-checked against the direct
form on 200 points in (1000, 1e6) to 6.283e-60 relative, and the exact
recurrence shift for |x| < 0.01, cross-checked on 200 points to 1.488e-61
relative; a negative integer-valued float is a pole and answers -Inf), 19,875
exact and the rest 125 at 1 ulp, none over; the remaining 180,000 were not
individually mpmath-checked. On the 17,957 checked points with x >= -2e6 the
interpreter (scipy) differs on 8,575, is over 1 ulp on 6,252 and at worst
6,328,356,163,960,694,203 ulp off (at x = -1730120.5, its
-1.1597431373607238e+115 against the true -0.0); the other 2,043 checked points
sit at x < -2e6, where scipy's polygamma is O(|x|) and was not called: measured
on this machine scipy psi(86, -1000000.5) answers -1.1597431373607238e+115 in
0.290 s, at -10000000.5 in 2.814 s, at -100000000.5 in 28.404 s, and gives no
answer within a 12 s timeout at -1000000000.5, so a large negative argument
effectively hangs the interpreter where the compiled form answers at once; that
constant is its answer at every negative half-integer, where the true value is
psi86(1 - x) and falls away at once, so the defect there is the time and the
value. One more interpreter defect catalogued, not hidden: psi(86, 1+0i)
answers -2.4227095383672734e+130+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the compiled form
never sees a complex operand). The interpreter's behaviour is unchanged. The
step-707 through step-988 guards' pins that psi(86, 2) stays with the
interpreter are superseded by this step; this guard pins psi(87, 2) with the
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
class TestAotPsi86_992(unittest.TestCase):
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
        # (mpmath polygamma(86, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # value psi86(1 - x), where mpmath's
        # direct form is inaccurate at -1.5
        # and -2.5 and slow at large |x|),
        # ulp=1 where the compiled form may
        # sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(86,1);",
                 -2.4227095383672734e+130, 1),
                ("r=psi(86,0.5);",
                 -3.74896142637931e+156, 1),
                ("r=psi(86,-0.5);",
                 -1.1597431373607233e+115, 1),
                ("r=psi(86,0.1);",
                 -2.4227095383672615e+217, 1),
                ("r=psi(86,-0.1);",
                 2.4227095383672615e+217, 1),
                ("r=psi(86,3);",
                 -7.494664365462218e+88, 1),
                ("r=psi(86,-1.5);",
                 -5.801236819315345e+95, 1),
                ("r=psi(86,-2.5);",
                 -1.1230044852423082e+83, 1),
                ("r=psi(86,10);",
                 -2.4233167804474684e+43, 1),
                ("r=psi(86,16);",
                 -4.247142246815923e+25, 1),
                ("r=psi(86,15.5);",
                 -6.719498090692319e+26, 1),
                ("r=psi(86,20);",
                 -1.5884903025454653e+17, 1),
                ("r=psi(86,22);",
                 -40062993559783.67, 1),
                ("r=psi(86,24);",
                 -20826618769.20796, 1),
                ("r=psi(86,26);",
                 -19874861.30219677, 1),
                ("r=psi(86,27);",
                 -749040.7940147695, 1),
                ("r=psi(86,28);",
                 -31818.356833239126, 1),
                ("r=psi(86,29);",
                 -1510.6817720476533, 1),
                ("r=psi(86,30);",
                 -79.56348265301656, 1),
                ("r=psi(86,31);",
                 -4.616838999406153, 1),
                ("r=psi(86,32);",
                 -0.2933537105738451, 1),
                ("r=psi(86,33);",
                 -0.02029676031932131, 1),
                ("r=psi(86,34);",
                 -0.0015213870542989335, 1),
                ("r=psi(86,35);",
                 -0.00012297368766907367, 1),
                ("r=psi(86,36);",
                 -1.0673239180719575e-05, 1),
                ("r=psi(86,37);",
                 -9.908221895006933e-07, 1),
                ("r=psi(86,38);",
                 -9.802799956887431e-08, 1),
                ("r=psi(86,39);",
                 -1.0301976137114022e-08, 1),
                ("r=psi(86,40);",
                 -1.146508372825022e-09, 1),
                ("r=psi(86,41);",
                 -1.3473766080130292e-10, 1),
                ("r=psi(86,42);",
                 -1.667683557609529e-11, 1),
                ("r=psi(86,43);",
                 -2.168650585308714e-12, 1),
                ("r=psi(86,44);",
                 -2.9561635753025927e-13, 1),
                ("r=psi(86,45);",
                 -4.215106741452671e-14, 1),
                ("r=psi(86,46);",
                 -6.2743540615627626e-15, 1),
                ("r=psi(86,47);",
                 -9.7320528495989e-16, 1),
                ("r=psi(86,100);",
                 -4.2018563273339607e-44, 1),
                ("r=psi(86,123.456);",
                 -5.2773206528777636e-52, 1),
                ("r=psi(86,-3.7);",
                 -7.494664365361427e+175, 1),
                ("r=psi(86,0.25);",
                 -5.801236819314223e+182, 1),
                ("r=psi(86,-0.25);",
                 5.801236819314223e+182, 1),
                ("r=psi(86,0.001);",
                 -math.inf, 0),
                ("r=psi(86,350000);",
                 -0.0, 1),
                ("r=psi(86,-1000000.5);",
                 -0.0, 1),
                ("r=psi(86,-1000000000.5);",
                 -0.0, 1),
                ("r=psi(86,1e-7);",
                 -math.inf, 0),
                ("r=psi(86,-1e-7);",
                 math.inf, 0),
                ("r=psi(86,0);",
                 -math.inf, 0),
                ("r=psi(86,-0);",
                 -math.inf, 0),
                ("r=psi(86,-1);",
                 -math.inf, 0),
                ("r=psi(86,-2);",
                 -math.inf, 0),
                ("r=psi(86,5e-324);",
                 -math.inf, 0),
                ("r=psi(86,-5e-324);",
                 math.inf, 0),
                ("r=psi(86,1e-60);",
                 -math.inf, 0),
                ("r=psi(86,-1e-60);",
                 math.inf, 0),):
            self.check(src, want, ulp=ulp)
        # The psi(87, 2) pin stays with the
        # interpreter.
        self.check("r=psi(87,2);",
                   6.81053114526052e+105,
                   path="interpreter", ulp=1)
        self.check("r=psi(86,0/0);")
        self.check("r=psi(86,1/0);", -0.0)
        self.check("r=psi(86,-1/0);", -math.inf)
        # The one-argument psi(86) is the
        # digamma, still compiled.
        self.check("r=psi(86);", 4.448522075565748,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi86(1 - x), falling
        # away at once; the interpreter answers
        # -1.1597431373607238e+115 at every
        # negative half-integer, in O(|x|)
        # time, catalogued in the header.
        for src, want in (
                ("r=psi(86,-0.5);",
                 -1.1597431373607233e+115),
                ("r=psi(86,-9.5);",
                 -3.4752903974505264e+41),
                ("r=psi(86,-100.5);",
                 -1.1614097976390971e-44),):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(86,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -1.1597431373607238e+115)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(86,a); r=b(2);",
                   -1.5656393437380507e+104, ulp=1)
        self.check("a=[0.5;1]; b=psi(86,a); r=b(2);",
                   -2.4227095383672734e+130, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(86,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(86,a);"
                   " b=psi(86,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(86,a);"
                   " r=size(b,2);", 3.0)
        # The order-85 through order-1 and
        # digamma array forms still compile.
        for order in range(85, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(86,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(86,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(86,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(87,2);", path="interpreter")
        self.check("r=psi(86,2);")  # compiled since step 992
        self.check("r=psi(85,2);")  # compiled since step 988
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
        self.check("k=86; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(85+1,2);",
                   path="interpreter")
        self.check("r=psi(+86,2);",
                   path="interpreter")
        self.check("r=psi(86,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(86, 1+0i) stays with the
        # interpreter, whose answer comes
        # back as an object-array complex
        # with zero imaginary part, so
        # run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(86,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-2.4227095383672734e+130, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(86,1+0i);", "r")
        self.check("r=psi(86,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(86,'a');",
                    "r=psi();",
                    "r=psi(86,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(86+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(86,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi86-992-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(86,1)), disp(psi(86,2)),"
                " disp(psi(86,0.5)), disp(psi(86,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-24227095383672734128129665067101833592585732442268770293833105257638970077993929412702216231461215695957793737192418422636547145728',
                 '-156563934373805073444405151066758747054597260428812968322323027457911362736159712891617182431569923538944',
                 '-3748961426379309948801662112332313220233467882727266437100740683232047080605553830393062080828832399261213548656530503812891655910964722898770506989262864384',
                 '-Inf'])
            build_standalone(
                "a=[1 2]; b=psi(86,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-156563934373805073444405151066758747054597260428812968322323027457911362736159712891617182431569923538944')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=32.81+mod(s,1793)/1000;"
                     " y=psi(86,x);",
                     "x=33.11+mod(s,179)/1000;"
                     " y=psi(86,x);",
                     "x=32.81+mod(s,179)/100;"
                     " y=psi(86,x);"):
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
               " s=s+psi(86,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi86-992-") as td:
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
        print(f"psi(86,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
