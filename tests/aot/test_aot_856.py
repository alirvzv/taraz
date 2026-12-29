#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(52, x) polygamma (step 856). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 52 form is psi(52,
x) = -80658175170943878571660636856403766975289505440883277824000000000000
sum_{k>=0} 1 / (x + k)^53 for x > 0. The digamma psi (step 551), the
trigamma psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the order-11 psi(11, x) (step 691), the order-12 psi(12, x) (step 695), the order-13 psi(13, x) (step 699), the order-14 psi(14, x) (step 703), the order-15 psi(15, x) (step 707), the order-16 psi(16, x) (step 711), the order-17 psi(17, x) (step 715), the order-18 psi(18, x) (step 719), the order-19 psi(19, x) (step 723), the order-20 psi(20, x) (step 727), the order-21 psi(21, x) (step 731), the order-22 psi(22, x) (step 735), the order-23 psi(23, x) (step 739), the order-24 psi(24, x) (step 743), the order-25 psi(25, x) (step 747), the order-26 psi(26, x) (step 751), the order-27 psi(27, x) (step 755), the order-28 psi(28, x) (step 759), the order-29 psi(29, x) (step 763), the order-30 psi(30, x) (step 767), the order-31 psi(31, x) (step 771), the order-32 psi(32, x) (step 775), the order-33 psi(33, x) (step 779), the order-34 psi(34, x) (step 783), the order-35 psi(35, x) (step 787), the order-36 psi(36, x) (step 791), the order-37 psi(37, x) (step 795), the order-38 psi(38, x) (step 799), the order-39 psi(39, x) (step 803), the order-40 psi(40, x) (step 807), the order-41 psi(41, x) (step 811), the order-42 psi(42, x) (step 815), the order-43 psi(43, x) (step 819), the order-44 psi(44, x) (step 823), the order-45 psi(45, x) (step 827), the order-46 psi(46, x) (step 831), the order-47 psi(47, x) (step 835), the order-48 psi(48, x) (step 839), the order-49 psi(49, x) (step 843), the order-50 psi(50, x) (step 848), the order-51 psi(51, x) (step 852)
were already compiled, so this order is the next real scalar special
in the family; it was present in the interpreter as
scipy.special.polygamma(52, x) and absent from aot.py by grep. This
step adds no builtin and no ext file; the literal-order call psi(52,
x) compiles scalar, as taraz_psi52, and so does the assignment array
form b = psi(52, a) with an array variable as the second operand.
psi(0, x) through psi(51, x) keep their existing routes; psi(53, x)
and higher orders, a non-literal order (a variable or an expression
holding 52 included), a complex or logical operand, a string, a nested
array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and
errors; the one-argument psi(52) is the digamma and still compiles
through _CALL1. The value is the recurrence psi52(x) = psi52(x + 1) -
80658175170943878571660636856403766975289505440883277824000000000000 / x^53
up to x >= 28 and the Bernoulli asymptotic series through x^-262 in
long double for x > 0 (the derivative of the order-51 series, extended
three Bernoulli terms past it; coefficients verified with exact
integer and rational arithmetic against the Bernoulli form and that
derivative, the same derivative reconstructing the order-51 series and
reflection coefficients from the order-50 ones, and the order-50 ones
from the order-49 ones; the shift rises from the 27 of the order-50
and order-51 forms to 28 because at x = 27 this series' remainder is
about 2.51e-16 relative, some 1.13 double ulps, the first omitted
term alone about 8.54e-16 relative, some 3.85 ulps, where the
order-51 remainder there was about 3.99e-18 relative, and at 28 the
remainder is about 1.21e-19 relative), and the reflection psi52(x) =
psi52(1 - x) - 256 pi^53 cos(pi x) (857513434010787465938509210968610335889658993943381016576 + 149449679628276400942641878281545766681423262489276919578624 cos^2(pi x) + 6940755650807914940725343818486054056456871996775319736418304 cos^4(pi x) + 135415367419024759472211730899924123289899585724164018194612224 cos^6(pi x) + 1349278329919222715708494513839160012680511622236884537687670784 cos^8(pi x) + 7638539119340155871972187658389545012468435701178366125884309504 cos^10(pi x) + 26213090949208333327731412599686218793351667646960888412901474304 cos^12(pi x) + 56816868308085219409746478428252593404700754803641539297787510784 cos^14(pi x) + 79825675384845743978129188195829542691961011980815393208406114304 cos^16(pi x) + 73799207491810873238772512315224982857319714192186527069990027264 cos^18(pi x) + 45186444361186660741783125445753446266466358255459502029562445824 cos^20(pi x) + 18304003454923803121495202171673921773298546675956625730745401344 cos^22(pi x) + 4864474194423193694901071682787326925513222877314647822721613824 cos^24(pi x) + 834609804308485825737983448334521217419640468071677223180959744 cos^26(pi x) + 90157073553761703464210391842840223956088722925070689452949504 cos^28(pi x) + 5913483315330328657117874047723806220094044793005126130335744 cos^30(pi x) + 223784453269098589191394583473937633290535392824926513659904 cos^32(pi x) + 4546925915607141700929864939202564335912537607785922166784 cos^34(pi x) + 44753020130076413928236840003405218278821235578009288704 cos^36(pi x) + 183393718067209428676727244332453875945341071931736064 cos^38(pi x) + 248120746078805027433190743968035609369992593670144 cos^40(pi x) + 76225650345268672296447115349208248504836685824 cos^42(pi x) + 2787504349386105046249140311849837269090304 cos^44(pi x) + 3552017080069058424158454173373825024 cos^46(pi x) + 9903520314282813500774416384 cos^48(pi x) + 8796093022208 cos^50(pi x)) /
sin^53(pi x) for a negative non-integer, the sine formed on d = x -
round(x), exact in long double, and the cosine as sin(pi (1/2 - |d|)),
exact at d = +-1/2 (the (-1)^round(x) signs of cos(pi x) and
sin^53(pi x) cancel in the quotient, so cos(pi d) and sin(pi d) stand
in for cos(pi x) and sin(pi x) exactly), so the pole distance beside
a negative integer and the phase at a large negative half-integer
stay exact, rounded once at the end, with the overflow beside a pole
clamped at the exact midpoint past DBL_MAX on both sides. As in the
even orders the reflection's two terms cancel at the one root in
each negative interval; there psi52(1 - x) is at most |psi52(1)|,
about 8.066e67, in magnitude (and under |psi52(2)| past the first
interval), so the cancellation's absolute floor is a few long-double
ulps of that and no relative claim stands at the root itself. At a
negative half-integer the cosine is exactly zero and the value is
psi52(1 - x), falling away at once (at -9.5, -61255083834212.586).
Specials as the interpreter: psi(52, +-0) is -Inf, psi(52, x) at a
negative integer is -Inf, psi(52, Inf) is -0, psi(52, -Inf) is -Inf,
and a NaN input keeps its sign. Sweep: 200,000 seeded points (seed
85652, 20,000 in each regime) across central positive, (0, 2), tiny
positive with subnormal-adjacent inputs, large positive, negative
central, near-pole, large negative, negative half-integer, near-zero
and positive integer/half regimes, the shipped helper extracted from
aot.py and built with cc -O2 -lm; 20,000 of them (every tenth) checked
against mpmath polygamma(52, x) at 60 digits (the exact reflection
identity with sin(pi d) and the cosine formed as sin(pi (1/2 - |d|))
directly at 60 digits for x < -100 and at negative half-integers,
where mpmath's direct polygamma is O(|x|) or worse and inaccurate at
negative half-integers -- cross-checked against the direct form on
200 points in (-100, 0) to 7.66e-60 relative, the asymptotic series
at 60 digits for x > 1000, cross-checked against the direct form on
200 points in (1000, 1e6) to 3.07e-61 relative, and the exact
recurrence shift for |x| < 0.01, cross-checked on 200 points to
1.55e-61 relative), 19,921 exact and the rest 1 ulp, none over; the
remaining 180,000 were not individually mpmath-checked. On the
17,902 checked points with x >= -2e6 the interpreter (scipy) differs
on 5,917, is over 1 ulp on 1,937 and at worst
4,787,869,284,223,324,420 ulp off (at x = -1999532.5, its constant
-3.748104253258003e+58 against the true -3.486254544290939e-262); the
other 2,098 checked points sit at x < -2e6, where scipy's polygamma
is O(|x|) and was not called: measured on this machine scipy psi(52,
-1000000.5) answers -3.748104253258003e+58 in 0.052 s, at -10000000.5
in 0.907 s, at -100000000.5 in 9.269 s, and gives no answer within a
12 s timeout at -1000000000.5, so a large negative argument
effectively hangs the interpreter where the compiled form answers at
once; that constant is its answer at every negative half-integer,
where the true value is psi52(1 - x) and falls away at once, and
even at -0.5 it sits 1 ulp off the true -3.7481042532580034e+58. One
more interpreter defect catalogued, not hidden: psi(52, 1+0i) answers
-8.065817517094388e+67+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707, step-711, step-715, step-719, step-723, step-727, step-731, step-735, step-739, step-743, step-747, step-751, step-755, step-759, step-763, step-767, step-771, step-775, step-779, step-783, step-787, step-791, step-795, step-799, step-803, step-807, step-811, step-815, step-819, step-823, step-827, step-831, step-835, step-839, step-843, step-848, step-852
guards' pins that psi(52, 2) stays with the interpreter are superseded
by this step (moved to psi(53, 2)).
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
class TestAotPsi52_856(unittest.TestCase):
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
        # (mpmath polygamma(52, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer psi52(1 - x),
        # where mpmath's direct form is
        # inaccurate), ulp=1 where the compiled
        # form may sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(52,1);",
                 -8.065817517094389e+67, 1),
                ("r=psi(52,2);",
                 -8.954856324064335e+51, 1),
                ("r=psi(52,0.5);",
                 -7.265042552884941e+83, 1),
                ("r=psi(52,-0.5);",
                 -3.7481042532580034e+58, 1),
                ("r=psi(52,0.1);",
                 -8.065817517094365e+120, 1),
                ("r=psi(52,-0.1);",
                 8.065817517094365e+120, 1),
                ("r=psi(52,3);",
                 -4.1612326348512816e+42, 1),
                ("r=psi(52,-1.5);",
                 -6.543768704572875e+46, 1),
                ("r=psi(52,-2.5);",
                 -1.1777219102709037e+39, 1),
                ("r=psi(52,10);",
                 -811796009950370.1, 1),
                ("r=psi(52,16);",
                 -12772.621277153887, 1),
                ("r=psi(52,15.5);",
                 -68438.62720930076, 1),
                ("r=psi(52,20);",
                 -0.09692814259938207, 1),
                ("r=psi(52,22);",
                 -0.0006338988423315954, 1),
                ("r=psi(52,24);",
                 -6.443684140232246e-06, 1),
                ("r=psi(52,26);",
                 -9.484682476502932e-08, 1),
                ("r=psi(52,27);",
                 -1.2988858647861179e-08, 1),
                ("r=psi(52,28);",
                 -1.913217100330302e-09, 1),
                ("r=psi(52,100);",
                 -1.9898586463894353e-38, 1),
                ("r=psi(52,0.001);",
                 -8.065817517094379e+226, 1),
                ("r=psi(52,1e6);",
                 -1.551159082731208e-246, 1),
                ("r=psi(52,-1000000.5);",
                 -1.551038097071504e-246, 1),
                ("r=psi(52,-1000000000.5);",
                 -0.0, 0),
                ("r=psi(52,1e-7);",
                 -math.inf, 0),
                ("r=psi(52,-1e-7);",
                 math.inf, 0),
                ("r=psi(52,123.456);",
                 -3.3141095088931345e-43, 1),
                ("r=psi(52,-3.7);",
                 -4.1612316406553796e+95, 1),
                ("r=psi(52,0.25);",
                 -6.543768586800683e+99, 1),
                ("r=psi(52,-0.25);",
                 6.543768586800683e+99, 1),
                ("r=psi(52,0);",
                 -math.inf, 0),
                ("r=psi(52,-0);",
                 -math.inf, 0),
                ("r=psi(52,-1);",
                 -math.inf, 0),
                ("r=psi(52,-2);",
                 -math.inf, 0),
                ("r=psi(52,5e-324);",
                 -math.inf, 0),
                ("r=psi(52,-5e-324);",
                 math.inf, 0),
                ("r=psi(52,1e-60);",
                 -math.inf, 0),
                ("r=psi(52,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(52,0/0);")
        self.check("r=psi(52,1/0);", -0.0)
        self.check("r=psi(52,-1/0);", -math.inf)
        # The one-argument psi(52) is the
        # digamma, still compiled.
        self.check("r=psi(52);", 3.941597516565147,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi52(1 - x), falling
        # away at once; the interpreter answers
        # the constant -3.748104253258003e+58
        # at each of these but in O(|x|) time,
        # catalogued in the header.
        for src, want in (
                ("r=psi(52,-9.5);",
                 -61255083834212.586),
                ("r=psi(52,-100.5);",
                 -9.142366921221993e-39),
                ("r=psi(52,-1000.5);",
                 -1.4723913222551714e-90)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(52,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -3.748104253258003e+58)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(52,a); r=b(2);",
                   -8.954856324064335e+51, ulp=1)
        self.check("a=[0.5;1]; b=psi(52,a); r=b(2);",
                   -8.065817517094389e+67, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(52,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(52,a);"
                   " b=psi(52,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(52,a);"
                   " r=size(b,2);", 3.0)
        # The order-51 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(51, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(52,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(52,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(52,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(87,2);", path="interpreter")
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
        self.check("k=52; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(26+26,2);",
                   path="interpreter")
        self.check("r=psi(+52,2);",
                   path="interpreter")
        self.check("r=psi(52,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(52, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(52,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-8.065817517094388e+67, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(52,1+0i);", "r")
        self.check("r=psi(52,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(52,'a');",
                    "r=psi();",
                    "r=psi(52,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(52+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(52,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi52-856-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(52,1)), disp(psi(52,2)),"
                " disp(psi(52,0.5)), disp(psi(52,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-80658175170943888818256004568108385402546694191096545407538986745856',
                 '-8954856324064334674655865105661087310110904922669056',
                 '-726504255288494072536135811387544415857834494255892122710233608605523255243768332288',
                 "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(52,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-8954856324064334674655865105661087310110904922669056')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=18.11+mod(s,1793)/1000;"
                     " y=psi(52,x);",
                     "x=19.11+mod(s,179)/1000;"
                     " y=psi(52,x);",
                     "x=18.11+mod(s,179)/100;"
                     " y=psi(52,x);"):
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
               " s=s+psi(52,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi52-856-") as td:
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
        print(f"psi(52,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
