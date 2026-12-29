#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(58, x) polygamma (step 880). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 58 form is psi(58,
x) = -2350561331282878571829474910515074683828862318181142924420699914240000
000000000
sum_{k>=0} 1 / (x + k)^59 for x > 0. The digamma psi (step 551),
the order-1 psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the
order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the order-5
psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the order-7 psi(7,
x) (step 675), the order-8 psi(8, x) (step 679), the order-9 psi(9, x) (step
683), the order-10 psi(10, x) (step 687), the order-11 psi(11, x) (step
691), the order-12 psi(12, x) (step 695), the order-13 psi(13, x) (step
699), the order-14 psi(14, x) (step 703), the order-15 psi(15, x) (step
707), the order-16 psi(16, x) (step 711), the order-17 psi(17, x) (step
715), the order-18 psi(18, x) (step 719), the order-19 psi(19, x) (step
723), the order-20 psi(20, x) (step 727), the order-21 psi(21, x) (step
731), the order-22 psi(22, x) (step 735), the order-23 psi(23, x) (step
739), the order-24 psi(24, x) (step 743), the order-25 psi(25, x) (step
747), the order-26 psi(26, x) (step 751), the order-27 psi(27, x) (step
755), the order-28 psi(28, x) (step 759), the order-29 psi(29, x) (step
763), the order-30 psi(30, x) (step 767), the order-31 psi(31, x) (step
771), the order-32 psi(32, x) (step 775), the order-33 psi(33, x) (step
779), the order-34 psi(34, x) (step 783), the order-35 psi(35, x) (step
787), the order-36 psi(36, x) (step 791), the order-37 psi(37, x) (step
795), the order-38 psi(38, x) (step 799), the order-39 psi(39, x) (step
803), the order-40 psi(40, x) (step 807), the order-41 psi(41, x) (step
811), the order-42 psi(42, x) (step 815), the order-43 psi(43, x) (step
819), the order-44 psi(44, x) (step 823), the order-45 psi(45, x) (step
827), the order-46 psi(46, x) (step 831), the order-47 psi(47, x) (step
835), the order-48 psi(48, x) (step 839), the order-49 psi(49, x) (step
843), the order-50 psi(50, x) (step 848), the order-51 psi(51, x) (step
852), the order-52 psi(52, x) (step 856), the order-53 psi(53, x) (step
860), the order-54 psi(54, x) (step 864), the order-55 psi(55, x) (step
868), the order-56 psi(56, x) (step 872), the order-57 psi(57, x) (step 876)
were already compiled, so this order is the next real scalar special
in the family; it was present in the interpreter as
scipy.special.polygamma(58, x) and absent from aot.py by grep. This
step adds no builtin and no ext file; the literal-order call psi(58,
x) compiles scalar, as taraz_psi58, and so does the assignment array
form b = psi(58, a) with an array variable as the second operand.
psi(0, x) through psi(57, x) keep their existing routes; psi(59, x)
and higher orders, a non-literal order (a variable or an expression
holding 58 included), a complex or logical operand, a string, a nested
array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and
errors; the one-argument psi(58) is the digamma and still compiles
through _CALL1. The value is the recurrence psi58(x) = psi58(x + 1) -
2350561331282878571829474910515074683828862318181142924420699914240000000000
000
/ x^59 up to x >= 31 and the Bernoulli asymptotic series through
x^-304 in long double for x > 0 (the derivative of the order-57
series, extended three Bernoulli terms past it; coefficients verified
with exact integer and rational arithmetic against the Bernoulli form
and that derivative, the same derivative reconstructing the order-57
series and reflection coefficients from the order-56 ones, and the
order-56 ones from the order-55 ones; the shift rises from the 30 of
the order-56 and order-57 forms to 31, because at x = 30 this series'
remainder is about 2.50e-15 relative, some 11.3 double ulps, where
the order-57 remainder at 30 was about 2.92e-17 relative, so
truncation alone would break the 1 ulp bound, and at 31 the remainder
is about 7.88e-19 relative, some 0.0035 double ulp, far under double
resolution; at x = 24 the remainder is about 1.64e9 relative, at
x = 27 about 4.43e-4 relative, some 1.99e12 double ulps, at x = 28
about 5.81e-8 relative, some 2.62e8 double ulps, and at x = 29 about
1.04e-11 relative, some 46,940 double ulps), and the reflection
psi58(x) = psi58(1 - x) - 256 pi^59 cos(pi x)
(1851914821684930296775478835980043536602746147105365066571340316672 +
403514377471066092153893784687967329313699062414521418874715398733824
cos^2(pi x) +
23731033956419064392751290755273152812436413167626074707661368502255616
cos^4(pi x) +
594710656081246488851574259840367612412553255723515274743700881552703488
cos^6(pi x) +
7733457556369663283818509943429347144824232385297462700612601045948825600
cos^8(pi x) +
58166970804723024358961484393502812549966116600828174689373870751366512640
cos^10(pi x) +
270614226484592716067746344027339290025616888726979356920907967417422970880
cos^12(pi x) +
813694468373513067976108574322996662962841262999757147133453342908895723520
cos^14(pi x) +
1628290148413272879983921110554437940092846380562478833469581932033852047360
cos^16(pi x) +
2210526804609860312218960562849033621839948718609623177432184143872629145600
cos^18(pi x) +
2059598473202216641422425668655800511274663190414659800364822505754166558720
cos^20(pi x) +
1324105415318580281777280455588960325660525249548070567846738110504490762240
cos^22(pi x) +
587293939228593687795003242827812301507908382064084997917671539332622581760
cos^24(pi x) +
178741508880735659583668487257172612814356574205126305024059070899478855680
cos^26(pi x) +
36922804505153577867080387418045716230524471845248941457202676162468249600
cos^28(pi x) +
5089487639123361897518370702466424192449722309053809332866290701073121280
cos^30(pi x) +
456910759895720288629479074846580098235639022613561396954153141151989760
cos^32(pi x) +
25840438392829344448620854172812772088143656037000132096938894363197440
cos^34(pi x) +
879918057499275672950310477771610089719176003697776032096966326353920
cos^36(pi x) +
16963495548749292030207986529760631212176534963173736142908004761600
cos^38(pi x) +
170050629537833382496553538117290790779049385935820951372808847360 cos^40(pi
x) + 785955544766965639834352924798721819409005535527501170862981120
cos^42(pi x) + 1405187116677936594638849166953796252206297252738662850887680
cos^44(pi x) + 744290013337713585527604774778529795707251843095844618240
cos^46(pi x) + 76273849727598890910305441483314645112802348997017600
cos^48(pi x) + 730746178423688584842390232755808867614172643328 cos^50(pi x)
+ 165722919514100058900593730563607600562176 cos^52(pi x) +
40564819207303324522345853353984 cos^54(pi x) + 562949953421312 cos^56(pi
x))
/ sin^59(pi x)
for a negative non-integer, the sine formed on d = x - round(x),
exact in long double, and the cosine as sin(pi (1/2 - |d|)), exact
at d = +-1/2 (the (-1)^round(x) signs of cos(pi x) and sin^59(pi x)
cancel in the quotient, so cos(pi d) and sin(pi d) stand in for
cos(pi x) and sin(pi x) exactly), so the pole distance beside a
negative integer and the phase at a large negative half-integer stay
exact, rounded once at the end, with the overflow beside a pole
clamped at the exact midpoint past DBL_MAX on both sides. The
reflection's two terms cancel at the one root in each negative
interval; there psi58(1 - x) is at most |psi58(1)|, about 2.351e78,
in magnitude (and under |psi58(2)|, about 4.078e60, past the first
interval), so the cancellation's absolute floor is a few long-double
ulps of that and no relative claim stands at the root itself. At a
negative half-integer the cosine is exactly zero and the value is
psi58(1 - x), falling away at once (at -9.5, -1.327516036884099e18).
Specials as the interpreter: psi(58, +-0) is -Inf, psi(58, x) at a
negative integer is -Inf, psi(58, Inf) is -0, psi(58, -Inf) is -Inf,
and a NaN input keeps its sign. Sweep: 200,000 seeded points (seed
88058, 20,000 in each regime) across central positive, (0, 2), tiny
positive with subnormal-adjacent inputs, large positive, negative
central, near-pole, large negative, negative half-integer, near-zero
and positive integer/half regimes, the shipped helper extracted from
aot.py and built with cc -O2 -lm; 20,000 of them (every tenth) checked
against mpmath polygamma(58, x) at 60 digits (the exact reflection
identity with sin(pi d) and the cosine formed as sin(pi (1/2 - |d|))
directly at 60 digits for x < -100 and at negative half-integers,
where mpmath's direct polygamma is O(|x|) or worse -- cross-checked
against the direct form on 200 points in (-100, 0), half-integers
excluded, to 7.54e-60 relative, the asymptotic series at 60 digits
for x > 1000, cross-checked against the direct form on 200 points in
(1000, 1e6) to 3.68e-61 relative, and the exact recurrence shift for
|x| < 0.01, cross-checked on 200 points to 1.56e-61 relative), 19,873
exact and the rest 1 ulp, none over; the remaining 180,000 were not
individually mpmath-checked. On the 18,408 checked points with
x >= -2e6 the interpreter (scipy) differs on 7,840, is over 1 ulp on
3,198 and at worst 5,335,917,976,072,880,701 ulp off (at
x = -1987578.5, its -9.589308774506688e+67 against the true
-2.0180337366102717e-289); the other 1,592 checked points sit at
x < -2e6, where scipy's polygamma is O(|x|) and was not called:
measured on this machine scipy psi(58, -1000000.5) answers
-9.589308774506688e+67 in 0.079 s, at -10000000.5 in 0.841 s, at
-100000000.5 in 7.099 s, and gives no answer within a 12 s timeout at
-1000000000.5, so a large negative argument effectively hangs the
interpreter where the compiled form answers at once; that constant is
its answer at every negative half-integer, where the true value is
psi58(1 - x) and falls away at once -- even at -9.5 it answers that
constant against the true -1.327516036884099e18, and at -0.5 the
constant itself sits 1 ulp from the true -9.589308774506689e+67. One
more interpreter defect catalogued, not hidden: psi(58, 1+0i) answers
-2.3505613312828785e+78+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707, step-711, step-715, step-719,
step-723, step-727, step-731, step-735, step-739, step-743, step-747,
step-751, step-755, step-759, step-763, step-767, step-771, step-775,
step-779, step-783, step-787, step-791, step-795, step-799, step-803,
step-807, step-811, step-815, step-819, step-823, step-827, step-831,
step-835, step-839, step-843, step-848, step-852, step-856, step-860,
step-864, step-868, step-872, step-876
guards' pins that psi(58, 2) stays with the interpreter are superseded
by this step and moved to psi(59, 2) in those files.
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
class TestAotPsi58_880(unittest.TestCase):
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
        # (mpmath polygamma(58, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer psi58(1 - x)),
        # ulp=1 where the compiled form may sit
        # 1 ulp off.
        for src, want, ulp in (
                ("r=psi(58,1);",
                 -2.3505613312828785e+78, 1),
                ("r=psi(58,2);",
                 -4.077573923266054e+60, 1),
                ("r=psi(58,0.5);",
                 -1.3550063533666648e+96, 1),
                ("r=psi(58,-0.5);",
                 -9.589308774506689e+67, 1),
                ("r=psi(58,0.1);",
                 -2.350561331282871e+137, 1),
                ("r=psi(58,-0.1);",
                 2.350561331282871e+137, 1),
                ("r=psi(58,3);",
                 -1.663479975687346e+50, 1),
                ("r=psi(58,-1.5);",
                 -7.811079837047212e+54, 1),
                ("r=psi(58,-2.5);",
                 -1.8670550726641663e+46, 1),
                ("r=psi(58,10);",
                 -2.3591037072821694e+19, 1),
                ("r=psi(58,16);",
                 -21902465.486588776, 1),
                ("r=psi(58,15.5);",
                 -142124564.42292467, 1),
                ("r=psi(58,20);",
                 -43.22679906678151, 1),
                ("r=psi(58,22);",
                 -0.15896175210844704, 1),
                ("r=psi(58,24);",
                 -0.0009551549106663922, 1),
                ("r=psi(58,26);",
                 -8.66708398559995e-06, 1),
                ("r=psi(58,27);",
                 -9.448304342116897e-07, 1),
                ("r=psi(58,28);",
                 -1.1170670947365685e-07, 1),
                ("r=psi(58,29);",
                 -1.424192243883098e-08, 1),
                ("r=psi(58,30);",
                 -1.948021444431361e-09, 1),
                ("r=psi(58,31);",
                 -2.8454153947878286e-10, 1),
                ("r=psi(58,100);",
                 -5.342843397876584e-40, 1),
                ("r=psi(58,0.001);",
                 -2.3505613312828756e+255, 1),
                ("r=psi(58,1e6);",
                 -4.052809479709978e-272, 1),
                ("r=psi(58,-1000000.5);",
                 -4.052456900710799e-272, 1),
                ("r=psi(58,-1000000000.5);",
                 -0.0, 0),
                ("r=psi(58,1e-7);",
                 -math.inf, 0),
                ("r=psi(58,-1e-7);",
                 math.inf, 0),
                ("r=psi(58,123.456);",
                 -2.5013420904961587e-45, 1),
                ("r=psi(58,-3.7);",
                 -1.6634799049526365e+109, 1),
                ("r=psi(58,0.25);",
                 -7.81107981837666e+113, 1),
                ("r=psi(58,-0.25);",
                 7.81107981837666e+113, 1),
                ("r=psi(58,0);",
                 -math.inf, 0),
                ("r=psi(58,-0);",
                 -math.inf, 0),
                ("r=psi(58,-1);",
                 -math.inf, 0),
                ("r=psi(58,-2);",
                 -math.inf, 0),
                ("r=psi(58,5e-324);",
                 -math.inf, 0),
                ("r=psi(58,-5e-324);",
                 math.inf, 0),
                ("r=psi(58,1e-60);",
                 -math.inf, 0),
                ("r=psi(58,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(58,0/0);")
        self.check("r=psi(58,1/0);", -0.0)
        self.check("r=psi(58,-1/0);", -math.inf)
        # The one-argument psi(58) is the
        # digamma, still compiled.
        self.check("r=psi(58);", 4.0517975495308205,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi58(1 - x), falling
        # away at once; the interpreter answers
        # the constant -9.589308774506688e+67 at
        # every negative half-integer, in
        # O(|x|) time, catalogued in the header.
        for src, want in (
                ("r=psi(58,-9.5);",
                 -1.327516036884099e+18),
                ("r=psi(58,-100.5);",
                 -2.244163863591077e-40),
                ("r=psi(58,-1000.5);",
                 -3.82388922561411e-98)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(58,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -9.589308774506688e+67)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(58,a); r=b(2);",
                   -4.077573923266054e+60, ulp=1)
        self.check("a=[0.5;1]; b=psi(58,a); r=b(2);",
                   -2.3505613312828785e+78, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(58,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(58,a);"
                   " b=psi(58,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(58,a);"
                   " r=size(b,2);", 3.0)
        # The order-57 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(57, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(58,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(58,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(58,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(82,2);", path="interpreter")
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
        self.check("k=58; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(29+29,2);",
                   path="interpreter")
        self.check("r=psi(+58,2);",
                   path="interpreter")
        self.check("r=psi(58,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(58, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(58,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-2.3505613312828785e+78, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(58,1+0i);", "r")
        self.check("r=psi(58,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(58,'a');",
                    "r=psi();",
                    "r=psi(58,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(58+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(58,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi58-880-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(58,1)), disp(psi(58,2)),"
                " disp(psi(58,0.5)), disp(psi(58,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-2350561331282878494921656950154737096214670634617764023028038650529742720073728',
                 '-4077573923266054034417138872355579236250537530411086084308992',
                 '-1355006353366664779802941054181545701401597856920520442000183984197520495922774322190834166923264',
                 "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(58,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-4077573923266054034417138872355579236250537530411086084308992')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=21.11+mod(s,1793)/1000;"
                     " y=psi(58,x);",
                     "x=22.11+mod(s,179)/1000;"
                     " y=psi(58,x);",
                     "x=21.11+mod(s,179)/100;"
                     " y=psi(58,x);"):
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
               " s=s+psi(58,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi58-880-") as td:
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
        print(f"psi(58,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
