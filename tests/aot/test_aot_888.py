#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(60, x) polygamma (step 888). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 60 form is psi(60,
x) = -832098711274139014427634118322336438075417260636124595244927769640
9600000000000000 sum_{k>=0} 1 / (x + k)^61 for x > 0. The digamma psi
(step 551), the order-1 psi(1, x) (step 651), the order-2 psi(2, x)
(step 655), the order-3 psi(3, x) (step 659), the order-4 psi(4, x)
(step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6, x)
(step 671), the order-7 psi(7, x) (step 675), the order-8 psi(8, x)
(step 679), the order-9 psi(9, x) (step 683), the order-10 psi(10, x)
(step 687), the order-11 psi(11, x) (step 691), the order-12 psi(12, x)
(step 695), the order-13 psi(13, x) (step 699), the order-14 psi(14, x)
(step 703), the order-15 psi(15, x) (step 707), the order-16 psi(16, x)
(step 711), the order-17 psi(17, x) (step 715), the order-18 psi(18, x)
(step 719), the order-19 psi(19, x) (step 723), the order-20 psi(20, x)
(step 727), the order-21 psi(21, x) (step 731), the order-22 psi(22, x)
(step 735), the order-23 psi(23, x) (step 739), the order-24 psi(24, x)
(step 743), the order-25 psi(25, x) (step 747), the order-26 psi(26, x)
(step 751), the order-27 psi(27, x) (step 755), the order-28 psi(28, x)
(step 759), the order-29 psi(29, x) (step 763), the order-30 psi(30, x)
(step 767), the order-31 psi(31, x) (step 771), the order-32 psi(32, x)
(step 775), the order-33 psi(33, x) (step 779), the order-34 psi(34, x)
(step 783), the order-35 psi(35, x) (step 787), the order-36 psi(36, x)
(step 791), the order-37 psi(37, x) (step 795), the order-38 psi(38, x)
(step 799), the order-39 psi(39, x) (step 803), the order-40 psi(40, x)
(step 807), the order-41 psi(41, x) (step 811), the order-42 psi(42, x)
(step 815), the order-43 psi(43, x) (step 819), the order-44 psi(44, x)
(step 823), the order-45 psi(45, x) (step 827), the order-46 psi(46, x)
(step 831), the order-47 psi(47, x) (step 835), the order-48 psi(48, x)
(step 839), the order-49 psi(49, x) (step 843), the order-50 psi(50, x)
(step 848), the order-51 psi(51, x) (step 852), the order-52 psi(52, x)
(step 856), the order-53 psi(53, x) (step 860), the order-54 psi(54, x)
(step 864), the order-55 psi(55, x) (step 868), the order-56 psi(56, x)
(step 872), the order-57 psi(57, x) (step 876), the order-58 psi(58, x)
(step 880), the order-59 psi(59, x) (step 884) were already compiled, so
this order is the next real scalar special in the family; it was present
in the interpreter as scipy.special.polygamma(60, x) and absent from
aot.py by grep. This step adds no builtin and no ext file; the literal-
order call psi(60, x) compiles scalar, as taraz_psi60, and so does the
assignment array form b = psi(60, a) with an array variable as the
second operand. psi(0, x) through psi(59, x) keep their existing routes;
psi(61, x) and higher orders, a non-literal order (a variable or an
expression holding 60 included), a complex or logical operand, a string,
a nested array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and
errors; the one-argument psi(60) is the digamma and still compiles
through _CALL1. The value is the recurrence psi60(x) = psi60(x + 1) - 83
209871127413901442763411832233643807541726063612459524492776964096000000
00000000 / x^61 up to x >= 32 and the Bernoulli asymptotic series
through x^-318 in long double for x > 0 (the derivative of the order-59
series, extended three Bernoulli terms past it; coefficients verified
with exact integer and rational arithmetic against the Bernoulli form
and that derivative, the same derivative reconstructing the order-59
series and reflection coefficients from the order-58 ones, and the
order-58 ones from the order-57 ones; the shift rises from the 31 of the
order-58 and order-59 forms to 32, because at x = 31 this series'
remainder is about 5.99e-15 relative, some 27.0 double ulps, where the
order-59 remainder at 31 was about 6.40e-17 relative, so truncation
alone would break the 1 ulp bound, and at x = 32 the remainder is about
1.67e-18 relative, some 0.0075 double ulp, far under double resolution;
at x = 24 the remainder is about 2.65e14 relative, at x = 27 about 17.55
relative, some 7.90e16 double ulps, at x = 28 about 1.49e-3 relative,
some 6.72e12 double ulps, at x = 29 about 1.76e-7 relative, some 7.92e8
double ulps, and at x = 30 about 2.81e-11 relative, some 126,700 double
ulps; at 33 it would be about 5.95e-22 relative, some 2.7e-6 double ulp,
which the bound does not need), and the reflection psi60(x) = psi60(1 -
x) - 256 pi^61 cos(pi x)
(2747023273442944285155846983260291638324277696377672764964848288137216
+
641449242822013698050628252215510919772712128232363466949310087566458880
cos^2(pi x) + 4057681315283873068998250943826188956476659055336572983225
4011091005210624 cos^4(pi x) + 10982089000040434603523454420825413922839
76597582686076438146325813739388928 cos^6(pi x) + 1549245131712905724407
6737707133271440649673778535428412931090778847289802752 cos^8(pi x) + 12
704547234863874734430533595392246403731866289718496113142812399802874068
9920 cos^10(pi x) + 6480313782749831563719324248771259990898008127840669
39958053902907308874137600 cos^12(pi x) + 214980471252248562731367315863
8914405569660272680944025052401504583475401850880 cos^14(pi x) + 4780261
041161255937876448062657565700064964103297989129070423874854974767759360
cos^16(pi x) + 726975701431250112861495459928622046875937760762454761593
0198242432926340874240 cos^18(pi x) + 7658727268613893213153626231753589
376624479233181690616633386633755462111068160 cos^20(pi x) + 56277317706
64849572619898043049276365183351559911766397395037457965395004620800
cos^22(pi x) + 288924954507096761723737653370264490214182759210862575834
1388085154652870410240 cos^24(pi x) + 1033130208116093494803867659176915
261767570786412523515369720027124090567393280 cos^26(pi x) + 25525941523
3678782319391563904826099290278108266584444007968630978056311275520
cos^28(pi x) + 430064262461273595300336234819828237666220524049362239884
79841083437445283840 cos^30(pi x) + 484700308465164492939035961452194058
3275508593867535679855638073136329523200 cos^32(pi x) + 3558846622509752
07361751063455249788731164767533331176355730281165760757760 cos^34(pi x)
+ 1642621114580170011336071550325551777290305093250246544413576276289257
4720 cos^36(pi x) +
454284698481917798641329460710314766870747521751600400420124580359700480
cos^38(pi x) +
7054817447365191362843303829359289262744248481501510943641327191982080
cos^40(pi x) +
56260828535914613459015904894205295578077879693276057527770310246400
cos^42(pi x) +
203122903842500745449453649693720835038133125626260609085598597120
cos^44(pi x) +
276335308141428870426346922053419139956382315622283032018288640
cos^46(pi x) +
107260749732537138889691391236537230443039606777650620661760 cos^48(pi
x) + 7628061644177841792840967964017032711724948170718838784 cos^50(pi
x) + 46767879379859986454270078231356060472976731013120 cos^52(pi x) +
5966025124980511961267417882605727699173376 cos^54(pi x) +
649037107316853386012317630595072 cos^56(pi x) + 2251799813685248
cos^58(pi x)) / sin^61(pi x) for a negative non-integer, the sine formed
on d = x - round(x), exact in long double, and the cosine as sin(pi (1/2
- |d|)), exact at d = +-1/2 (the (-1)^round(x) signs of cos(pi x) and
sin^61(pi x) cancel in the quotient, so cos(pi d) and sin(pi d) stand in
for cos(pi x) and sin(pi x) exactly), so the pole distance beside a
negative integer and the phase at a large negative half-integer stay
exact, rounded once at the end, with the overflow beside a pole clamped
at the exact midpoint past DBL_MAX on both sides. The reflection's two
terms cancel at the one root in each negative interval; there psi60(1 -
x) is at most |psi60(1)|, about 8.321e81, in magnitude (and under
|psi60(2)|, about 3.609e63, past the first interval), so the
cancellation's absolute floor is a few long-double ulps of that and no
relative claim stands at the root itself. At a negative half-integer the
cosine is exactly zero and the value is psi60(1 - x), falling away at
once (at -9.5, -4.259163840868976e19). Specials as the interpreter:
psi(60, +-0) is -Inf, psi(60, x) at a negative integer is -Inf, psi(60,
Inf) is -0, psi(60, -Inf) is -Inf, and a NaN input keeps its sign.
Sweep: 200,000 seeded points (seed 88860, 20,000 in each regime) across
central positive, (0, 2), tiny positive with subnormal-adjacent inputs,
large positive, negative central, near-pole, large negative, negative
half-integer, near-zero and positive integer/half regimes, the shipped
helper extracted from aot.py and built with cc -O2 -lm; 20,000 of them
(every tenth) checked against mpmath polygamma(60, x) at 60 digits (the
exact reflection identity with sin(pi d) and the cosine formed as sin(pi
(1/2 - |d|)) directly at 60 digits for x < -100 and at negative half-
integers, where mpmath's direct polygamma is O(|x|) or worse -- cross-
checked against the direct form on 200 points in (-100, 0), half-
integers excluded, to 8.38e-60 relative, the asymptotic series at 60
digits for x > 1000, cross-checked against the direct form on 200 points
in (1000, 1e6) to 3.09e-61 relative, and the exact recurrence shift for
|x| < 0.01, cross-checked on 200 points to 1.48e-61 relative), 19,893
exact and the rest 1 ulp, none over; the remaining 180,000 were not
individually mpmath-checked. On the 16,564 checked points with x >= -2e6
the interpreter (scipy) differs on 6,809, is over 1 ulp on 3,448 and at
worst 5,512,182,475,906,970,467 ulp off (at x = -1950490.5, its
-1.5087179138556405e+71 against the true -5.412358504504476e-298); the
other 3,436 checked points sit at x < -2e6, where scipy's polygamma is
O(|x|) and was not called: measured on this machine scipy psi(60,
-1000000.5) answers -1.5087179138556405e+71 in 0.129 s, at -10000000.5
in 1.219 s, at -100000000.5 in 10.406 s, and gives no answer within a 12
s timeout at -1000000000.5, so a large negative argument effectively
hangs the interpreter where the compiled form answers at once; that
constant is its answer at every negative half-integer, where the true
value is psi60(1 - x) and falls away at once -- even at -9.5 it answers
that constant against the true -4.259163840868976e19, and at -0.5 the
constant itself sits 1 ulp from the true -1.5087179138556403e+71. One
more interpreter defect catalogued, not hidden: psi(60, 1+0i) answers
-8.32098711274139e+81+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the compiled
form never sees a complex operand). The interpreter's behaviour is
unchanged. The step-707, step-711, step-715, step-719, step-723,
step-727, step-731, step-735, step-739, step-743, step-747, step-751,
step-755, step-759, step-763, step-767, step-771, step-775, step-779,
step-783, step-787, step-791, step-795, step-799, step-803, step-807,
step-811, step-815, step-819, step-823, step-827, step-831, step-835,
step-839, step-843, step-848, step-852, step-856, step-860, step-864,
step-868, step-872, step-876, step-880, step-884 guards' pins that
psi(60, 2) stays with the interpreter are superseded by this step and
moved to psi(61, 2) in those files.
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
class TestAotPsi60_888(unittest.TestCase):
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
        # (mpmath polygamma(60, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer psi60(1 - x)),
        # ulp=1 where the compiled form may sit
        # 1 ulp off.
        for src, want, ulp in (
                ("r=psi(60,1);",
                 -8.32098711274139e+81, 1),
                ("r=psi(60,2);",
                 -3.60865292200867e+63, 1),
                ("r=psi(60,0.5);",
                 -1.9186889963671973e+100, 1),
                ("r=psi(60,-0.5);",
                 -1.5087179138556403e+71, 1),
                ("r=psi(60,0.1);",
                 -8.320987112741362e+142, 1),
                ("r=psi(60,-0.1);",
                 8.320987112741362e+142, 1),
                ("r=psi(60,3);",
                 -6.543021115980707e+52, 1),
                ("r=psi(60,-1.5);",
                 -4.424195614523948e+57, 1),
                ("r=psi(60,-2.5);",
                 -5.395407353586721e+48, 1),
                ("r=psi(60,10);",
                 -8.345955089401754e+20, 1),
                ("r=psi(60,16);",
                 -301867300.1366566, 1),
                ("r=psi(60,15.5);",
                 -2087795427.9523077, 1),
                ("r=psi(60,20);",
                 -380.41928433280077, 1),
                ("r=psi(60,22);",
                 -1.1548374531864671, 1),
                ("r=psi(60,24);",
                 -0.005824304101134685, 1),
                ("r=psi(60,26);",
                 -4.498405258386058e-05, 1),
                ("r=psi(60,27);",
                 -4.545032507064067e-06, 1),
                ("r=psi(60,28);",
                 -4.994111276777342e-07, 1),
                ("r=psi(60,29);",
                 -5.932777805619897e-08, 1),
                ("r=psi(60,30);",
                 -7.579371968000818e-09, 1),
                ("r=psi(60,31);",
                 -1.036351008520677e-09, 1),
                ("r=psi(60,32);",
                 -1.5100807451156263e-10, 1),
                ("r=psi(60,33);",
                 -2.3356501199108403e-11, 1),
                ("r=psi(60,100);",
                 -1.844906227583489e-40, 1),
                ("r=psi(60,0.001);",
                 -8.32098711274138e+264, 1),
                ("r=psi(60,1e6);",
                 -1.3868727908154455e-280, 1),
                ("r=psi(60,-1000000.5);",
                 -1.3867479779121408e-280, 1),
                ("r=psi(60,-1000000000.5);",
                 -0.0, 0),
                ("r=psi(60,1e-7);",
                 -math.inf, 0),
                ("r=psi(60,-1e-7);",
                 math.inf, 0),
                ("r=psi(60,123.456);",
                 -5.658092881264685e-46, 1),
                ("r=psi(60,-3.7);",
                 -6.543020959480378e+113, 1),
                ("r=psi(60,0.25);",
                 -4.424195609128541e+118, 1),
                ("r=psi(60,-0.25);",
                 4.424195609128541e+118, 1),
                ("r=psi(60,0);",
                 -math.inf, 0),
                ("r=psi(60,-0);",
                 -math.inf, 0),
                ("r=psi(60,-1);",
                 -math.inf, 0),
                ("r=psi(60,-2);",
                 -math.inf, 0),
                ("r=psi(60,5e-324);",
                 -math.inf, 0),
                ("r=psi(60,-5e-324);",
                 math.inf, 0),
                ("r=psi(60,1e-60);",
                 -math.inf, 0),
                ("r=psi(60,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(60,0/0);")
        self.check("r=psi(60,1/0);", -0.0)
        self.check("r=psi(60,-1/0);", -math.inf)
        # The one-argument psi(60) is the
        # digamma, still compiled.
        self.check("r=psi(60);", 4.0859880813835385,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi60(1 - x), falling
        # away at once; the interpreter answers
        # the constant -1.5087179138556405e+71 at
        # every negative half-integer, in
        # O(|x|) time, catalogued in the header.
        for src, want in (
                ("r=psi(60,-9.5);",
                 -4.259163840868976e+19),
                ("r=psi(60,-100.5);",
                 -7.520946187915982e-41),
                ("r=psi(60,-1000.5);",
                 -1.305908820028482e-100)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(60,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -1.5087179138556405e+71)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(60,a); r=b(2);",
                   -3.60865292200867e+63, ulp=1)
        self.check("a=[0.5;1]; b=psi(60,a); r=b(2);",
                   -8.32098711274139e+81, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(60,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(60,a);"
                   " b=psi(60,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(60,a);"
                   " r=size(b,2);", 3.0)
        # The order-59 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(59, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(60,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(60,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(60,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(87,2);", path="interpreter")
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
        self.check("k=60; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(30+30,2);",
                   path="interpreter")
        self.check("r=psi(+60,2);",
                   path="interpreter")
        self.check("r=psi(60,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(60, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(60,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-8.32098711274139e+81, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(60,1+0i);", "r")
        self.check("r=psi(60,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(60,'a');",
                    "r=psi();",
                    "r=psi(60,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(60+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(60,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi60-888-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(60,1)), disp(psi(60,2)),"
                " disp(psi(60,0.5)), disp(psi(60,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-8320987112741389895059729406044653910769502602349791711277558941745407315941523456',
                 '-3608652922008669941632638409198176694571663618403772964873961472',
                 '-19186889963671973335129497849007966414800662168700164562225917221568830256495729981020375852213338112',
                 "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(60,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-3608652922008669941632638409198176694571663618403772964873961472')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=21.11+mod(s,1793)/1000;"
                     " y=psi(60,x);",
                     "x=22.11+mod(s,179)/1000;"
                     " y=psi(60,x);",
                     "x=21.11+mod(s,179)/100;"
                     " y=psi(60,x);"):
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
               " s=s+psi(60,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi60-888-") as td:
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
        print(f"psi(60,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
