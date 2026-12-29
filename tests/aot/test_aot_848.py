#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(50, x) polygamma (step 848). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 50 form is psi(50,
x) = -30414093201713378043612608166064768844377641568960512000000000000
sum_{k>=0} 1 / (x + k)^51 for x > 0. The digamma psi (step 551), the
trigamma psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the order-11 psi(11, x) (step 691), the order-12 psi(12, x) (step 695), the order-13 psi(13, x) (step 699), the order-14 psi(14, x) (step 703), the order-15 psi(15, x) (step 707), the order-16 psi(16, x) (step 711), the order-17 psi(17, x) (step 715), the order-18 psi(18, x) (step 719), the order-19 psi(19, x) (step 723), the order-20 psi(20, x) (step 727), the order-21 psi(21, x) (step 731), the order-22 psi(22, x) (step 735), the order-23 psi(23, x) (step 739), the order-24 psi(24, x) (step 743), the order-25 psi(25, x) (step 747), the order-26 psi(26, x) (step 751), the order-27 psi(27, x) (step 755), the order-28 psi(28, x) (step 759), the order-29 psi(29, x) (step 763), the order-30 psi(30, x) (step 767), the order-31 psi(31, x) (step 771), the order-32 psi(32, x) (step 775), the order-33 psi(33, x) (step 779), the order-34 psi(34, x) (step 783), the order-35 psi(35, x) (step 787), the order-36 psi(36, x) (step 791), the order-37 psi(37, x) (step 795), the order-38 psi(38, x) (step 799), the order-39 psi(39, x) (step 803), the order-40 psi(40, x) (step 807), the order-41 psi(41, x) (step 811), the order-42 psi(42, x) (step 815), the order-43 psi(43, x) (step 819), the order-44 psi(44, x) (step 823), the order-45 psi(45, x) (step 827), the order-46 psi(46, x) (step 831), the order-47 psi(47, x) (step 835), the order-48 psi(48, x) (step 839), the order-49 psi(49, x) (step 843)
were already compiled, so this order is the next real scalar special
in the family; it was present in the interpreter as
scipy.special.polygamma(50, x) and absent from aot.py by grep. This
step adds no builtin and no ext file; the literal-order call psi(50,
x) compiles scalar, as taraz_psi50, and so does the assignment array
form b = psi(50, a) with an array variable as the second operand.
psi(0, x) through psi(49, x) keep their existing routes; psi(51, x)
and higher orders, a non-literal order (a variable or an expression
holding 50 included), a complex or logical operand, a string, a nested
array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and
errors; the one-argument psi(50) is the digamma and still compiles
through _CALL1. The value is the recurrence psi50(x) = psi50(x + 1) -
30414093201713378043612608166064768844377641568960512000000000000 / x^51
up to x >= 27 and the Bernoulli asymptotic series through x^-248 in
long double for x > 0 (the derivative of the order-49 series, extended
three Bernoulli terms past it; coefficients verified with exact
integer and rational arithmetic against the Bernoulli form and that
derivative, the same derivative reconstructing the order-49 series and
reflection coefficients from the order-48 ones, and the order-48 ones
from the order-47 ones; the shift rises from the 26 of the order-47,
order-48 and order-49 forms to 27 because at x = 26 this series'
remainder is about 1.33e-16 relative, some 0.60 double ulp, where the
order-49 remainder there was 2.39e-18 relative, so truncation alone
would eat most of the 1 ulp bound, and at 27 the remainder is about
7.55e-20 relative), and the reflection psi50(x) = psi50(1 - x)
- 256 pi^51 cos(pi x) (767717558264343003573800315339804628779292208589176832 + 123470060859101221565881927172826672052534429706304356352 cos^2(pi x) + 5265181245940146282908787920004476663375412850412394381312 cos^4(pi x) + 93796359706748339148967078370417891565383800950457119014912 cos^6(pi x) + 847993020281486518766290622771291552154562920723379075940352 cos^8(pi x) + 4324784299793317561843646381205973345925502184422929357340672 cos^10(pi x) + 13261106545886593010331641722595896298756177251896961418657792 cos^12(pi x) + 25441676110792044675774720464694183493235074680421895374897152 cos^14(pi x) + 31292903061975352589668228412810973772240585544628069520637952 cos^16(pi x) + 25002192390062638913950990924869149086274498503987893886779392 cos^18(pi x) + 13028076520349552385178728430080408218239505301114398013652992 cos^20(pi x) + 4408698475606550823792973260514493785427372976860712520384512 cos^22(pi x) + 956812104721806254713861672968023068551516517448961776156672 cos^24(pi x) + 130315004915174419602716502193680990614352899495837325852672 cos^26(pi x) + 10778330989033429824237048514802884205288692572535193075712 cos^28(pi x) + 516359033862265517613170745384153096612887835602868764672 cos^30(pi x) + 13394388136584855968305720796742302094772603438541832192 cos^32(pi x) + 170737827274323827261687787243854101537400848700669952 cos^34(pi x) + 926681427037411051963911142620428492574076700721152 cos^36(pi x) + 1718234722985240780924659023756180562318555348992 cos^38(pi x) + 761915910978933275585500290274477977561464832 cos^40(pi x) + 43553774954503159395505213335814277169152 cos^42(pi x) + 98667132963257475376228204032294912 cos^44(pi x) + 618970019642635161868173312 cos^46(pi x) + 2199023255552 cos^48(pi x)) /
sin^51(pi x) for a negative non-integer, the sine formed on d = x -
round(x), exact in long double, and the cosine as sin(pi (1/2 - |d|)),
exact at d = +-1/2 (the (-1)^round(x) signs of cos(pi x) and
sin^51(pi x) cancel in the quotient, so cos(pi d) and sin(pi d) stand
in for cos(pi x) and sin(pi x) exactly), so the pole distance beside a
negative integer and the phase at a large negative half-integer stay
exact, rounded once at the end, with the overflow beside a pole
clamped at the exact midpoint past DBL_MAX on both sides. The
reflection's two terms cancel at the one root in each negative
interval; there psi50(1 - x) is at most |psi50(1)|, about 3.041e64, in
magnitude (and under |psi50(2)| past the first interval), so the
cancellation's absolute floor is a few long-double ulps of that and no
relative claim stands at the root itself. At a negative half-integer
the cosine is exactly zero and the value is psi50(1 - x), falling away
at once (at -9.5, -2550685637876.4795). Specials as the interpreter:
psi(50, +-0) is -Inf, psi(50, x) at a negative integer is -Inf,
psi(50, Inf) is -0, psi(50, -Inf) is -Inf, and a NaN input keeps its
sign. Sweep: 200,000 seeded points (seed 84850, 20,000 in each regime)
across central positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole, large negative,
negative half-integer, near-zero and positive integer/half regimes,
the shipped helper extracted from aot.py and built with cc -O2 -lm;
20,000 of them (every tenth) checked against mpmath polygamma(50, x)
at 60 digits (the exact reflection identity with sin(pi d) and the
cosine formed as sin(pi (1/2 - |d|)) directly at 60 digits for x <
-100 and at negative half-integers, where mpmath's direct polygamma is
O(|x|) or worse and inaccurate at negative half-integers --
cross-checked against the direct form on 200 points in (-100, 0) to
7.29e-60 relative, the asymptotic series at 60 digits for x > 1000,
cross-checked against the direct form on 200 points in (1000, 1e6) to
2.82e-61 relative, and the exact recurrence shift for |x| < 0.01,
cross-checked on 200 points to 1.525e-61 relative), 19,889 exact and
the rest 1 ulp, none over; the remaining 180,000 were not individually
mpmath-checked. On the 18,340 checked points with x >= -2e6 the
interpreter (scipy) differs on 9,683, is over 1 ulp on 3,367 and at
worst 4,602,980,183,685,753,923 ulp off (at x = -1991346.5, its
constant -3.1799527035658687e+55 against the true
-6.710542967223835e-253); the other 1,660 checked points sit at x <
-2e6, where scipy's polygamma is O(|x|) and was not called: measured
on this machine scipy psi(50, -1000000.5) answers
-3.1799527035658687e+55 in 0.027 s, at -10000000.5 in 0.916 s, at
-100000000.5 in 10.364 s, and gives no answer within a 12 s timeout at
-1000000000.5, so a large negative argument effectively hangs the
interpreter where the compiled form answers at once; that constant is
its answer at every negative half-integer, where the true value is
psi50(1 - x) and falls away at once, and even at -0.5 it sits 1 ulp
off the true -3.179952703565868e+55. One more interpreter defect
catalogued, not hidden: psi(50, 1+0i) answers
-3.041409320171339e+64+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707, step-711, step-715, step-719,
step-723, step-727, step-731, step-735, step-739, step-743, step-747,
step-751, step-755, step-759, step-763, step-767, step-771, step-775,
step-779, step-783, step-787, step-791, step-795, step-799, step-803,
step-807, step-811, step-815, step-819, step-823, step-827, step-831,
step-835, step-839, step-843 guards' pins that psi(50, 2) stays with
the interpreter are superseded by this step (moved to psi(51, 2)).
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
class TestAotPsi50_848(unittest.TestCase):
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
        # (mpmath polygamma(50, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer psi50(1 - x),
        # where mpmath's direct form is
        # inaccurate), ulp=1 where the
        # compiled form may sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(50,1);",
                 -3.0414093201713393e+64, 1),
                ("r=psi(50,2);",
                 -1.350657063237689e+49, 1),
                ("r=psi(50,0.5);",
                 -6.848644940502395e+79, 1),
                ("r=psi(50,-0.5);",
                 -3.179952703565868e+55, 1),
                ("r=psi(50,0.1);",
                 -3.041409320171329e+115, 1),
                ("r=psi(50,-0.1);",
                 3.041409320171329e+115, 1),
                ("r=psi(50,3);",
                 -1.4121832832993648e+40, 1),
                ("r=psi(50,-1.5);",
                 -1.542177794502834e+44, 1),
                ("r=psi(50,-2.5);",
                 -5.440086301325622e+36, 1),
                ("r=psi(50,10);",
                 -30652457252905.85, 1),
                ("r=psi(50,16);",
                 -1239.7578930928958, 1),
                ("r=psi(50,15.5);",
                 -6231.812152329636, 1),
                ("r=psi(50,20);",
                 -0.01474515749090625, 1),
                ("r=psi(50,22);",
                 -0.00011685039976786816, 1),
                ("r=psi(50,24);",
                 -1.4155074323455281e-06, 1),
                ("r=psi(50,26);",
                 -2.4483767268439142e-08, 1),
                ("r=psi(50,27);",
                 -3.6180111993570664e-09, 1),
                ("r=psi(50,100);",
                 -7.732193628074728e-38, 1),
                ("r=psi(50,0.001);",
                 -3.0414093201713347e+217, 1),
                ("r=psi(50,1e6);",
                 -6.082970712101283e-238, 1),
                ("r=psi(50,-1000000.5);",
                 -6.082514506519852e-238, 1),
                ("r=psi(50,-1000000000.5);",
                 -0.0, 0),
                ("r=psi(50,1e-7);",
                 -math.inf, 0),
                ("r=psi(50,-1e-7);",
                 math.inf, 0),
                ("r=psi(50,123.456);",
                 -1.965947119963069e-42, 1),
                ("r=psi(50,-3.7);",
                 -1.4121826834803307e+91, 1),
                ("r=psi(50,0.25);",
                 -1.542177740101971e+95, 1),
                ("r=psi(50,-0.25);",
                 1.542177740101971e+95, 1),
                ("r=psi(50,0);",
                 -math.inf, 0),
                ("r=psi(50,-0);",
                 -math.inf, 0),
                ("r=psi(50,-1);",
                 -math.inf, 0),
                ("r=psi(50,-2);",
                 -math.inf, 0),
                ("r=psi(50,5e-324);",
                 -math.inf, 0),
                ("r=psi(50,-5e-324);",
                 math.inf, 0),
                ("r=psi(50,1e-60);",
                 -math.inf, 0),
                ("r=psi(50,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(50,0/0);")
        self.check("r=psi(50,1/0);", -0.0)
        self.check("r=psi(50,-1/0);", -math.inf)
        # The one-argument psi(50) is the
        # digamma, still compiled.
        self.check("r=psi(50);", 3.9019896734278925,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi50(1 - x), falling
        # away at once; the interpreter answers
        # the constant -3.1799527035658687e+55
        # at each of these but in O(|x|) time,
        # catalogued in the header.
        for src, want in (
                ("r=psi(50,-9.5);",
                 -2550685637876.4795),
                ("r=psi(50,-100.5);",
                 -3.660367945058945e-38),
                ("r=psi(50,-1000.5);",
                 -5.785687116462158e-88)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(50,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -3.1799527035658687e+55)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(50,a); r=b(2);",
                   -1.350657063237689e+49, ulp=1)
        self.check("a=[0.5;1]; b=psi(50,a); r=b(2);",
                   -3.0414093201713393e+64, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(50,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # positive results feed the second,
        # so agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(50,a);"
                   " b=psi(50,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(50,a);"
                   " r=size(b,2);", 3.0)
        # The order-49, order-48, order-47, order-46, order-45, order-44, order-43, order-42, order-41, order-40, order-39, order-38, order-37, order-36, order-35, order-34, order-33, order-32, order-31, order-30, order-29, order-28, order-27, order-26, order-25, order-24, order-23, order-22, order-21, order-20, order-19, order-18, order-17, order-16, order-15, order-14, order-13, order-12, order-11, order-10, order-9, order-8, order-7, order-6, order-5, order-4, order-3, order-2, trigamma
        # and digamma array forms still
        # compile.
        for order in (49, 48, 47, 46, 45, 44, 43, 42, 41, 40, 39, 38, 37, 36, 35, 34, 33, 32, 31, 30, 29, 28, 27, 26, 25, 24, 23, 22, 21, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(50,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(50,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(50,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(82,2);", path="interpreter")
        self.check("r=psi(50,2);")  # compiled since step 847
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
        self.check("k=50; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(25+25,2);",
                   path="interpreter")
        self.check("r=psi(+50,2);",
                   path="interpreter")
        self.check("r=psi(50,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(50, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(50,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-3.041409320171339e+64, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(50,1+0i);", "r")
        self.check("r=psi(50,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(50,'a');",
                    "r=psi();",
                    "r=psi(50,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(50+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(50,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi50-848-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(50,1)), disp(psi(50,2)),"
                " disp(psi(50,0.5)), disp(psi(50,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-30414093201713393114386614377583005276275057431911023050747805696',
                 '-13506570632376889093797025411895591199804953198592',
                 '-68486449405023946940749589361046709682843805484886312907753987893975246838956032',
                 "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(50,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-13506570632376889093797025411895591199804953198592')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=18.11+mod(s,1793)/1000;"
                     " y=psi(50,x);",
                     "x=19.11+mod(s,179)/1000;"
                     " y=psi(50,x);",
                     "x=18.11+mod(s,179)/100;"
                     " y=psi(50,x);"):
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
               " s=s+psi(50,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi50-848-") as td:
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
        print(f"psi(50,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
