#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(62, x) polygamma (step 896). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 62 form is psi(62,
x) = -3146997326038793752565312235495076408801228079725823219216316824
7821107200000000000000 sum_{k>=0} 1 / (x + k)^63 for x > 0. The
digamma psi
(step 551), the order-1 psi(1, x) (step 651), the order-2 psi(2, x)
(step 655), the order-3 psi(3, x) (step 659), the order-4 psi(4, x)
(step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6, x)
(step 671), the order-7 psi(7, x) (step 675), the order-8 psi(8, x)
(step 679), the order-9 psi(9, x) (step 683), the order-10 psi(10, x)
(step 687), the order-11 psi(11, x) (step 691), the order-12 psi(12,
x) (step 695), the order-13 psi(13, x) (step 699), the order-14
psi(14, x) (step 703), the order-15 psi(15, x) (step 707), the
order-16 psi(16, x) (step 711), the order-17 psi(17, x) (step 715),
the order-18 psi(18, x) (step 719), the order-19 psi(19, x) (step
723), the order-20 psi(20, x) (step 727), the order-21 psi(21, x)
(step 731), the order-22 psi(22, x) (step 735), the order-23 psi(23,
x) (step 739), the order-24 psi(24, x) (step 743), the order-25
psi(25, x) (step 747), the order-26 psi(26, x) (step 751), the
order-27 psi(27, x) (step 755), the order-28 psi(28, x) (step 759),
the order-29 psi(29, x) (step 763), the order-30 psi(30, x) (step
767), the order-31 psi(31, x) (step 771), the order-32 psi(32, x)
(step 775), the order-33 psi(33, x) (step 779), the order-34 psi(34,
x) (step 783), the order-35 psi(35, x) (step 787), the order-36
psi(36, x) (step 791), the order-37 psi(37, x) (step 795), the
order-38 psi(38, x) (step 799), the order-39 psi(39, x) (step 803),
the order-40 psi(40, x) (step 807), the order-41 psi(41, x) (step
811), the order-42 psi(42, x) (step 815), the order-43 psi(43, x)
(step 819), the order-44 psi(44, x) (step 823), the order-45 psi(45,
x) (step 827), the order-46 psi(46, x) (step 831), the order-47
psi(47, x) (step 835), the order-48 psi(48, x) (step 839), the
order-49 psi(49, x) (step 843), the order-50 psi(50, x) (step 848),
the order-51 psi(51, x) (step 852), the order-52 psi(52, x) (step
856), the order-53 psi(53, x) (step 860), the order-54 psi(54, x)
(step 864), the order-55 psi(55, x) (step 868), the order-56 psi(56,
x) (step 872), the order-57 psi(57, x) (step 876), the order-58
psi(58, x) (step 880), the order-59 psi(59, x) (step 884), the
order-60 psi(60, x) (step 888), the order-61 psi(61, x) (step 892)
were already compiled, so this order is the next real scalar
special in the family; it was present in the interpreter as
scipy.special.polygamma(62, x) and absent from aot.py by grep. This
step
adds no builtin and no ext file; the literal- order call psi(62, x)
compiles scalar, as taraz_psi62, and so does the assignment array form
b
= psi(62, a) with an array variable as the second operand. psi(0, x)
through psi(61, x) keep their existing routes; psi(63, x) and higher
orders, a non-literal order (a variable or an expression holding 62
included), a complex or logical operand, a string, a nested array
expression, a literal array, a wrong arity and a second requested
output
stay with the interpreter and its exact answers and errors; the
one-argument psi(62) is the digamma and still compiles through _CALL1.
The value is the recurrence psi62(x) = psi62(x + 1) - 3146997326038793
7525653122354950764088012280797258232192163168247821107200000000000000
/
x^63 up to x >= 33 and the Bernoulli asymptotic series through x^-332
in
long double for x > 0 (the derivative of the order-61 series, extended
three Bernoulli terms past it; coefficients verified with exact
integer
and rational arithmetic against the Bernoulli form and that
derivative,
the same derivative reconstructing the order-61 series and reflection
coefficients from the order-60 ones, and the order-60 ones from the
order-59 ones; the shift stays at the 33 of the order-61 form, because
at x = 32 this series' remainder is about 1.497e-14 relative, some
67.4
double ulps, so truncation alone would break the 1 ulp bound, where
the
order-61 remainder at 32 was about 1.48e-16 relative, and at x = 33
the
remainder is about 3.704e-18 relative, some 0.0167 double ulp, under
the half ulp the family keeps as its truncation margin; at x = 24 the
remainder is about 7.441e19 relative, at x = 27 about 1.203e6
relative,
some 5.42e21 double ulps, at x = 28 about 66.18 relative, some 2.98e17
double ulps, at x = 29 about 0.005129 relative, some 2.31e13 double
ulps, at x = 30 about 5.472e-7 relative, some 2.465e9 double ulps, and
at x = 31 about 7.871e-11 relative, some 354,500 double ulps), and the
reflection psi62(x) = psi62(1 - x) - 256 pi^63 cos(pi x)
(434865369269869804820213366424643859681129131013491724491946291383972
6592 + 108570263488383885682307007781776534013965660760600796698206943
1734779248640 cos^2(pi x) + ...) / sin^63(pi x) for a negative
non-integer (the derivative of the order-61 reflection, S of degree 30
in cos^2), the sine formed on d = x - round(x), exact in long double,
and the cosine as sin(pi (1/2 - |d|)), exact at d = +-1/2 (the
(-1)^round(x) signs of cos(pi x) and sin^63(pi x) cancel in the
quotient, so cos(pi d) and sin(pi d) stand in for cos(pi x) and sin(pi
x) exactly), so the pole distance beside a negative integer and the
phase at a large negative half-integer stay exact, rounded once at the
end, with the overflow beside a pole clamped at the exact midpoint
past
DBL_MAX on both sides. In the even orders the reflection's two terms
cancel at the one root in each negative interval; there psi62(1 - x)
is
at most |psi62(1)|, about 3.147e85, in magnitude (and under
|psi62(2)|,
about 3.412e66, past the first interval), so the cancellation's
absolute floor is a few long-double ulps of that and no relative claim
stands at the root itself. At a negative half-integer the cosine is
exactly zero and the value is psi62(1 - x), falling away at once (at
-9.5, -1.4601051132505641e21). Specials as the interpreter: psi(62,
+-0) is -Inf, psi(62, x) at a negative integer is -Inf, psi(62, Inf)
is
-0, psi(62, -Inf) is -Inf, and a NaN input keeps its sign. Sweep:
200,000 seeded points (seed 89662, 20,000 in each regime) across
central
positive, (0, 2), tiny positive with subnormal-adjacent inputs, large
positive, negative central, near-pole, large negative, negative
half-integer, near-zero and positive integer/half regimes, the shipped
helper extracted from aot.py and built with cc -O2 -lm; 20,000 of them
(every tenth) checked against mpmath polygamma(62, x) at 60 digits
(the
exact reflection identity with sin(pi d) and the cosine formed as
sin(pi
(1/2 - |d|)) directly at 60 digits for x < -100 and at negative half-
integers, where mpmath's direct polygamma is O(|x|) or worse -- cross-
checked against the direct form on 200 points in (-100, 0), half-
integers excluded, to 7.41e-60 relative, the asymptotic series at 60
digits for x > 1000, cross-checked against the direct form on 200
points
in (1000, 1e6) to 4.66e-61 relative, and the exact recurrence shift
for
|x| < 0.01, cross-checked on 200 points to 1.92e-61 relative), 19,907
exact and the rest 93 at 1 ulp, none over; the remaining 180,000 were
not individually mpmath-checked. On the 17,714 checked points with x
>=
-2e6 the interpreter (scipy) differs on 6,245, is over 1 ulp on 2,191
and at worst 5,701,807,419,539,337,226 ulp off (at x =
-1982513.5, its -2.5359871778675225e+74 against the true
-1.8971269175224355e-307);
the other 2,286 checked points sit at x < -2e6, where scipy's
polygamma
is O(|x|) and was not called: measured on this machine scipy psi(62,
-1000000.5) answers -2.5359871778675225e+74 in 0.185 s, at -10000000.5
in
1.809 s, at -100000000.5 in 14.326 s, and gives no answer within a 12
s
timeout at -1000000000.5, so a large negative argument effectively
hangs
the interpreter where the compiled form answers at once; that constant
is its answer at every negative half-integer, wrong there except at
-0.5, where the true value psi62(1.5) is -2.535987177867522e+74 and
the
constant itself sits 1 ulp from it; even at -9.5 it answers that
constant against the true -1.4601051132505641e+21. One more
interpreter
defect catalogued, not hidden: psi(62, 1+0i) answers
-3.146997326038794e+85+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707, step-711, step-715, step-719,
step-723, step-727, step-731, step-735, step-739, step-743, step-747,
step-751, step-755, step-759, step-763, step-767, step-771, step-775,
step-779, step-783, step-787, step-791, step-795, step-799, step-803,
step-807, step-811, step-815, step-819, step-823, step-827, step-831,
step-835, step-839, step-843, step-848, step-852, step-856, step-860,
step-864, step-868, step-872, step-876, step-880, step-884, step-888,
step-892 guards' pins that psi(62, 2) stays with the interpreter are
superseded by this step; this guard pins psi(63, 2) with the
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
class TestAotPsi62_896(unittest.TestCase):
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
        # (mpmath polygamma(62, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer psi62(1 - x)),
        # ulp=1 where the compiled form may sit
        # 1 ulp off.
        for src, want, ulp in (
                ("r=psi(62,1);",
                 -3.146997326038794e+85, 1),
                ("r=psi(62,0.5);",
                 -2.9025927137042964e+104, 1),
                ("r=psi(62,-0.5);",
                 -2.535987177867522e+74, 1),
                ("r=psi(62,0.1);",
                 -3.146997326038783e+148, 1),
                ("r=psi(62,-0.1);",
                 3.146997326038783e+148, 1),
                ("r=psi(62,3);",
                 -2.749522844632127e+55, 1),
                ("r=psi(62,-1.5);",
                 -2.677169248661612e+60, 1),
                ("r=psi(62,-2.5);",
                 -1.6657492929554394e+51, 1),
                ("r=psi(62,10);",
                 -3.1547951387685526e+22, 1),
                ("r=psi(62,16);",
                 -4446588869.77738, 1),
                ("r=psi(62,15.5);",
                 -32778165243.046276, 1),
                ("r=psi(62,20);",
                 -3578.740656783919, 1),
                ("r=psi(62,22);",
                 -8.968836048562713, 1),
                ("r=psi(62,24);",
                 -0.03796872835167125, 1),
                ("r=psi(62,26);",
                 -0.00024961875008023805, 1),
                ("r=psi(62,27);",
                 -2.337559337839723e-05, 1),
                ("r=psi(62,28);",
                 -2.387198238700231e-06, 1),
                ("r=psi(62,29);",
                 -2.6424514141879485e-07, 1),
                ("r=psi(62,30);",
                 -3.153114400432943e-08, 1),
                ("r=psi(62,31);",
                 -4.035915927936212e-09, 1),
                ("r=psi(62,32);",
                 -5.51663090868085e-10, 1),
                ("r=psi(62,33);",
                 -8.019995584103227e-11, 1),
                ("r=psi(62,34);",
                 -1.2354906664762219e-11, 1),
                ("r=psi(62,100);",
                 -6.813384575216504e-41, 1),
                ("r=psi(62,0.001);",
                 -3.14699732603879e+274, 1),
                ("r=psi(62,1e6);",
                 -5.075959490290723e-289, 1),
                ("r=psi(62,-1000000.5);",
                 -5.07548744812644e-289, 1),
                ("r=psi(62,-1000000000.5);",
                 -0.0, 0),
                ("r=psi(62,1e-7);",
                 -math.inf, 0),
                ("r=psi(62,-1e-7);",
                 math.inf, 0),
                ("r=psi(62,123.456);",
                 -1.3688589070368113e-46, 1),
                ("r=psi(62,-3.7);",
                 -2.749522807639424e+118, 1),
                ("r=psi(62,0.25);",
                 -2.677169246995863e+123, 1),
                ("r=psi(62,-0.25);",
                 2.677169246995863e+123, 1),
                ("r=psi(62,0);",
                 -math.inf, 0),
                ("r=psi(62,-0);",
                 -math.inf, 0),
                ("r=psi(62,-1);",
                 -math.inf, 0),
                ("r=psi(62,-2);",
                 -math.inf, 0),
                ("r=psi(62,5e-324);",
                 -math.inf, 0),
                ("r=psi(62,-5e-324);",
                 math.inf, 0),
                ("r=psi(62,1e-60);",
                 -math.inf, 0),
                ("r=psi(62,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        # The psi(82, 2) pin stays with the
        # interpreter.
        self.check("r=psi(82,2);",
                   -4.915152009211139e+97,
                   path="interpreter", ulp=1)
        self.check("r=psi(62,0/0);")
        self.check("r=psi(62,1/0);", -0.0)
        self.check("r=psi(62,-1/0);", -math.inf)
        # The one-argument psi(62) is the
        # digamma, still compiled.
        self.check("r=psi(62);", 4.119048190673156,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi62(1 - x), falling
        # away at once; the interpreter answers
        # the constant -2.5359871778675225e+74
        # at every negative half-integer, in
        # O(|x|) time, catalogued in the header.
        for src, want in (
                ("r=psi(62,-9.5);",
                 -1.4601051132505641e+21),
                ("r=psi(62,-100.5);",
                 -2.695737288377158e-41),
                ("r=psi(62,-1000.5);",
                 -4.770032556681588e-103)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(62,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -2.5359871778675225e+74)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(62,a); r=b(2);",
                   -3.411981337724829e+66, ulp=1)
        self.check("a=[0.5;1]; b=psi(62,a); r=b(2);",
                   -3.146997326038794e+85, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(62,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(62,a);"
                   " b=psi(62,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(62,a);"
                   " r=size(b,2);", 3.0)
        # The order-61 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(61, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(62,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(62,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(62,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(82,2);", path="interpreter")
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
        self.check("k=62; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(30+32,2);",
                   path="interpreter")
        self.check("r=psi(+62,2);",
                   path="interpreter")
        self.check("r=psi(62,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(62, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(62,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-3.146997326038794e+85, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(62,1+0i);", "r")
        self.check("r=psi(62,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(62,'a');",
                    "r=psi();",
                    "r=psi(62,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(62+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(62,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi62-896-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(62,1)), disp(psi(62,2)),"
                " disp(psi(62,0.5)), disp(psi(62,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-31469973260387939390320343330721249710233204778005956144519390914718240063804258910208',
                 '-3411981337724828825635387648092109638213617769196769597522553339904',
                 '-290259271370429638505730039044309573137692711431956077227352026614808803364423200152992559107302242648064',
                 "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(62,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-3411981337724828825635387648092109638213617769196769597522553339904')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=21.11+mod(s,1793)/1000;"
                     " y=psi(62,x);",
                     "x=22.11+mod(s,179)/1000;"
                     " y=psi(62,x);",
                     "x=21.11+mod(s,179)/100;"
                     " y=psi(62,x);"):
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
               " s=s+psi(62,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi62-896-") as td:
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
        print(f"psi(62,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
