#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(57, x) polygamma (step 876). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 57 form is psi(57,
x) =
40526919504877216755680601905432322134980384796226602145184481280000000000000
sum_{k>=0} 1 / (x + k)^58 for x > 0. The digamma psi (step 551),
the order-1 psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the order-11 psi(11, x) (step 691), the order-12 psi(12, x) (step 695), the order-13 psi(13, x) (step 699), the order-14 psi(14, x) (step 703), the order-15 psi(15, x) (step 707), the order-16 psi(16, x) (step 711), the order-17 psi(17, x) (step 715), the order-18 psi(18, x) (step 719), the order-19 psi(19, x) (step 723), the order-20 psi(20, x) (step 727), the order-21 psi(21, x) (step 731), the order-22 psi(22, x) (step 735), the order-23 psi(23, x) (step 739), the order-24 psi(24, x) (step 743), the order-25 psi(25, x) (step 747), the order-26 psi(26, x) (step 751), the order-27 psi(27, x) (step 755), the order-28 psi(28, x) (step 759), the order-29 psi(29, x) (step 763), the order-30 psi(30, x) (step 767), the order-31 psi(31, x) (step 771), the order-32 psi(32, x) (step 775), the order-33 psi(33, x) (step 779), the order-34 psi(34, x) (step 783), the order-35 psi(35, x) (step 787), the order-36 psi(36, x) (step 791), the order-37 psi(37, x) (step 795), the order-38 psi(38, x) (step 799), the order-39 psi(39, x) (step 803), the order-40 psi(40, x) (step 807), the order-41 psi(41, x) (step 811), the order-42 psi(42, x) (step 815), the order-43 psi(43, x) (step 819), the order-44 psi(44, x) (step 823), the order-45 psi(45, x) (step 827), the order-46 psi(46, x) (step 831), the order-47 psi(47, x) (step 835), the order-48 psi(48, x) (step 839), the order-49 psi(49, x) (step 843), the order-50 psi(50, x) (step 848), the order-51 psi(51, x) (step 852), the order-52 psi(52, x) (step 856), the order-53 psi(53, x) (step 860), the order-54 psi(54, x) (step 864), the order-55 psi(55, x) (step 868), the order-56 psi(56, x) (step 872)
were already compiled, so this order is the next real scalar special
in the family; it was present in the interpreter as
scipy.special.polygamma(57, x) and absent from aot.py by grep. This
step adds no builtin and no ext file; the literal-order call psi(57,
x) compiles scalar, as taraz_psi57, and so does the assignment array
form b = psi(57, a) with an array variable as the second operand.
psi(0, x) through psi(56, x) keep their existing routes; psi(58, x)
and higher orders, a non-literal order (a variable or an expression
holding 57 included), a complex or logical operand, a string, a nested
array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and
errors; the one-argument psi(57) is the digamma and still compiles
through _CALL1. The value is the recurrence psi57(x) = psi57(x + 1) +
40526919504877216755680601905432322134980384796226602145184481280000000000000
/ x^58 up to x >= 30 and the Bernoulli asymptotic series through
x^-297 in long double for x > 0 (the derivative of the order-56
series, extended three Bernoulli terms past it; coefficients verified
with exact integer and rational arithmetic against the Bernoulli form
and that derivative, the same derivative reconstructing the order-56
series and reflection coefficients from the order-55 ones, and the
order-55 ones from the order-54 ones; the shift stays at the 30 of
the order-56 form, no rise to 31, because at x = 30 this series'
remainder is about 2.92e-17 relative, some 0.13 double ulp, under
half an ulp, where the order-56 remainder at 30 was about 3.95e-19
relative, and at 31 it would be about 1.12e-20 relative, some 5.0e-5
double ulp, which the 1 ulp bound does not need; at x = 24 the
remainder is about 5.04e6 relative, at x = 27 about 2.75e-6
relative, some 1.24e10 double ulps, at x = 28 about 4.49e-10
relative, some 2.02e6 double ulps, and at x = 29 about 9.94e-14
relative, some 447 double ulps), and the reflection
psi57(x) = -psi57(1 - x) + 256 pi^58
(1335305864592650704492868942570122643933911889948380659969949696 +
887233540769278277957446218655488211627289628744179494146541617152
cos^2(pi x) +
88457324796996627147069199110814997365642710801211841800627267043328
cos^4(pi x) + 315905640289687442113492566721485715911528446406010587
5071249346985984 cos^6(pi x) + 5380496539132612736906976564314938001
7319807949048721154999489438679040 cos^8(pi x) + 5043209286803356915
36502166127187814395824198784502664286262657401487360 cos^10(pi x) +
28299638523389092637674483682831497882472129215976705669694385996745
93280 cos^12(pi x) + 10031134948357349281031694220451028554731792452
391893631450985130885120000 cos^14(pi x) + 2327028316536185622566962
6788946962909665149693407114209350624821871902720 cos^16(pi x) + 361
63236414893051028099821412148083215939449635521113148714204973068451
840 cos^18(pi x) + 3819986740070691355474838531815551466011853665943
8932574180797247494553600 cos^20(pi x) + 276365232716069966519085012
07540497917734490788908198297543282288607887360 cos^22(pi x) + 13716
27406419701676285726717156260002592014921447397621396583117144195072
0 cos^24(pi x) + 465156234791904299453292919210322694717781956815268
4870878203057830625280 cos^26(pi x) + 106755406240451013423624118249
5333946595226715151442469855591894603530240 cos^28(pi x) + 163206087
767275794666438398106189927755589013023522245384497310812078080
cos^30(pi x) + 16241161926238738964315486109159569227913435762349576
940636437447966720 cos^32(pi x) + 1018839700397443398743424588483273
479702638023308011661694287279554560 cos^34(pi x) +
38563488424741746632740668033728015980009541044662561563222212608000
cos^36(pi x) +
829508214604138079737257395515624688393844755663149413317832867840
cos^38(pi x) +
9333281416663260886570965486203436107490996247768696913783685120
cos^40(pi x) +
48846762807016346149432365848308115338367939904390641064345600
cos^42(pi x) +
100166814879638669168978891495272136252693114937520768942080
cos^44(pi x) +
61993660065113614633580130869268362360731382899393167360 cos^46(pi
x) + 7626928257296040096733423902280153718234339648471040 cos^48(pi
x) + 91343092769798859424049210262158609179050246144 cos^50(pi x) +
27620486494412499933666510384503495589888 cos^52(pi x) +
10141204801825827189936789389312 cos^54(pi x) + 281474976710656
cos^56(pi x))
/ sin^58(pi x)
for a negative non-integer, the sine formed on d = x - round(x),
exact in long double, and the cosine as sin(pi (1/2 - |d|)), exact
at d = +-1/2 (the reflection depends on cos^2 and sin^58 alone, so
cos(pi d) and sin(pi d) stand in for cos(pi x) and sin(pi x)
exactly), so the pole distance beside a negative integer and the
phase at a large negative half-integer stay exact, rounded once at
the end, with the overflow beside a pole clamped at the exact
midpoint past DBL_MAX on both sides. Unlike the even orders there is
no root and no cancellation on the negative side: the reflection term
is positive and at least its half-integer value, about 2.336e94,
while psi57(1 - x) is at most psi57(1), about 4.053e76, so the
subtraction costs nothing relative. At a negative half-integer the
cosine is exactly zero and the value is that constant
2.3362178506321806e+94 minus psi57(1 - x), which in double is the
constant itself. Specials as the interpreter: psi(57, +-0) is +Inf,
psi(57, x) at a negative integer is +Inf, psi(57, Inf) is +0,
psi(57, -Inf) is +Inf, and a NaN input keeps its sign. Sweep:
200,000 seeded points (seed 87657, 20,000 in each regime) across
central positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole, large negative,
negative half-integer, near-zero and positive integer/half regimes,
the shipped helper extracted from aot.py and built with cc -O2 -lm;
20,000 of them (every tenth) checked against mpmath polygamma(57, x)
at 60 digits (the exact reflection identity with sin(pi d) and the
cosine formed as sin(pi (1/2 - |d|)) directly at 60 digits for
x < -100 and at negative half-integers, where mpmath's direct
polygamma is O(|x|) or worse -- cross-checked against the direct form
on 200 points in (-100, 0), half-integers excluded, to 8.23e-60
relative, the asymptotic series at 60 digits for x > 1000,
cross-checked against the direct form on 200 points in (1000, 1e6)
to 3.77e-61 relative, and the exact recurrence shift for |x| < 0.01,
cross-checked on 200 points to 1.53e-61 relative), 19,897 exact and
the rest 1 ulp, none over; the remaining 180,000 were not
individually mpmath-checked. On the 17,962 checked points with
x >= -2e6 the interpreter (scipy) differs on 6,378, is over 1 ulp on
1,568 and at worst 964,068,689,227,583,564 ulp off (at
x = 384783.0451521974, its 0.0 against the true
3.12315147977277e-244); the other 2,038 checked points sit at
x < -2e6, where scipy's polygamma is O(|x|) and was not called:
measured on this machine scipy psi(57, -1000000.5) answers
2.3362178506321806e+94 in 0.106 s, at -10000000.5 in 1.456 s, at
-100000000.5 in 11.166 s, and gives no answer within a 12 s timeout
at -1000000000.5, so a large negative argument effectively hangs the
interpreter where the compiled form answers at once; that constant
is its answer at every negative half-integer, where here, unlike the
even orders, it is the correctly rounded value, since psi57(1 - x)
sits far under its ulp. One more interpreter defect catalogued, not
hidden: psi(57, 1+0i) answers 4.0526919504877214e+76+0j as an
object-array complex, so run_aot's interpreter fallback float()
raises TypeError on that form (the compiled form never sees a complex
operand). The interpreter's behaviour is unchanged. The step-707,
step-711, step-715, step-719, step-723, step-727, step-731, step-735,
step-739, step-743, step-747, step-751, step-755, step-759, step-763,
step-767, step-771, step-775, step-779, step-783, step-787, step-791,
step-795, step-799, step-803, step-807, step-811, step-815, step-819,
step-823, step-827, step-831, step-835, step-839, step-843, step-848,
step-852, step-856, step-860, step-864, step-868, step-872
guards' pins that psi(57, 2) stays with the interpreter are superseded
by this step and moved to psi(58, 2) in those files.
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
class TestAotPsi57_876(unittest.TestCase):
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
        # (mpmath polygamma(57, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # constant minus psi57(1 - x)), ulp=1 where the
        # compiled form may sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(57,1);",
                 4.0526919504877214e+76, 1),
                ("r=psi(57,2);",
                 1.4060599735686993e+59, 1),
                ("r=psi(57,0.5);",
                 1.1681089253160903e+94, 1),
                ("r=psi(57,-0.5);",
                 2.3362178506321806e+94, 1),
                ("r=psi(57,0.1);",
                 4.052691950487709e+134, 1),
                ("r=psi(57,-0.1);",
                 4.052691950487709e+134, 1),
                ("r=psi(57,3);",
                 8.604206892753347e+48, 1),
                ("r=psi(57,-1.5);",
                 2.3362178506321806e+94, 1),
                ("r=psi(57,-2.5);",
                 2.3362178506321806e+94, 1),
                ("r=psi(57,10);",
                 4.068901795674774e+18, 1),
                ("r=psi(57,16);",
                 6053072.757872732, 1),
                ("r=psi(57,15.5);",
                 38045228.90154446, 1),
                ("r=psi(57,20);",
                 14.951012171468196, 1),
                ("r=psi(57,22);",
                 0.06051485462100276, 1),
                ("r=psi(57,24);",
                 0.0003969006187379211, 1),
                ("r=psi(57,26);",
                 3.903745659942123e-06, 1),
                ("r=psi(57,27);",
                 4.4204579207841963e-07, 1),
                ("r=psi(57,28);",
                 5.4212334010714646e-08, 1),
                ("r=psi(57,29);",
                 7.160367855971118e-09, 1),
                ("r=psi(57,30);",
                 1.0134173587713088e-09, 1),
                ("r=psi(57,100);",
                 9.331066574538935e-40, 1),
                ("r=psi(57,0.001);",
                 4.052691950487717e+250, 1),
                ("r=psi(57,1e6);",
                 7.11018851460496e-268, 1),
                ("r=psi(57,-1000000.5);",
                 2.3362178506321806e+94, 1),
                ("r=psi(57,-1000000000.5);",
                 2.3362178506321806e+94, 0),
                ("r=psi(57,1e-7);",
                 math.inf, 0),
                ("r=psi(57,-1e-7);",
                 math.inf, 0),
                ("r=psi(57,123.456);",
                 5.397419851980636e-45, 1),
                ("r=psi(57,-3.7);",
                 8.604206404927424e+106, 1),
                ("r=psi(57,0.25);",
                 3.3668447493002847e+111, 1),
                ("r=psi(57,-0.25);",
                 3.3668447493002847e+111, 1),
                ("r=psi(57,0);",
                 math.inf, 0),
                ("r=psi(57,-0);",
                 math.inf, 0),
                ("r=psi(57,-1);",
                 math.inf, 0),
                ("r=psi(57,-2);",
                 math.inf, 0),
                ("r=psi(57,5e-324);",
                 math.inf, 0),
                ("r=psi(57,-5e-324);",
                 math.inf, 0),
                ("r=psi(57,1e-60);",
                 math.inf, 0),
                ("r=psi(57,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(57,0/0);")
        self.check("r=psi(57,1/0);", 0.0)
        self.check("r=psi(57,-1/0);", math.inf)
        # The one-argument psi(57) is the
        # digamma, still compiled.
        self.check("r=psi(57);", 4.034253689881698,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is the constant
        # 2.3362178506321806e+94 minus
        # psi57(1 - x), in double the constant
        # itself; the interpreter answers that
        # same constant at every negative
        # half-integer, correctly rounded here,
        # but in O(|x|) time, catalogued in the
        # header.
        for src, want in (
                ("r=psi(57,-9.5);",
                 2.3362178506321806e+94),
                ("r=psi(57,-100.5);",
                 2.3362178506321806e+94),
                ("r=psi(57,-1000.5);",
                 2.3362178506321806e+94)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(57,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         2.3362178506321806e+94)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(57,a); r=b(2);",
                   1.4060599735686993e+59, ulp=1)
        self.check("a=[0.5;1]; b=psi(57,a); r=b(2);",
                   4.0526919504877214e+76, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(57,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(57,a);"
                   " b=psi(57,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(57,a);"
                   " r=size(b,2);", 3.0)
        # The order-56 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(56, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(57,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(57,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(57,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=57; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(28+29,2);",
                   path="interpreter")
        self.check("r=psi(+57,2);",
                   path="interpreter")
        self.check("r=psi(57,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(57, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(57,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(4.0526919504877214e+76, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(57,1+0i);", "r")
        self.check("r=psi(57,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(57,'a');",
                    "r=psi();",
                    "r=psi(57,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(57+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(57,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi57-876-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(57,1)), disp(psi(57,2)),"
                " disp(psi(57,0.5)), disp(psi(57,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['40526919504877214099803979753848342589663624176585501757970602568201493544960',
                 '140605997356869932874080310621263938309570932317192722579456',
                 '11681089253160902890851541267690747058192582875727274365038878211996068144578121234070624010240',
                 "Inf"])
            build_standalone(
                "a=[1 2]; b=psi(57,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '140605997356869932874080310621263938309570932317192722579456')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=20.11+mod(s,1793)/1000;"
                     " y=psi(57,x);",
                     "x=21.11+mod(s,179)/1000;"
                     " y=psi(57,x);",
                     "x=20.11+mod(s,179)/100;"
                     " y=psi(57,x);"):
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
               " s=s+psi(57,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi57-876-") as td:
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
        print(f"psi(57,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
