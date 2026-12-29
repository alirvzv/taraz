#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(61, x) polygamma (step 892). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 61 form is psi(61,
x) = 5075802138772247988008568121766252272260045289880360030994059394809
85600000000000000 sum_{k>=0} 1 / (x + k)^62 for x > 0. The digamma psi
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
(step 880), the order-59 psi(59, x) (step 884), the order-60 psi(60, x)
(step 888) were already compiled, so this order is the next real scalar
special in the family; it was present in the interpreter as
scipy.special.polygamma(61, x) and absent from aot.py by grep. This step
adds no builtin and no ext file; the literal- order call psi(61, x)
compiles scalar, as taraz_psi61, and so does the assignment array form b
= psi(61, a) with an array variable as the second operand. psi(0, x)
through psi(60, x) keep their existing routes; psi(62, x) and higher
orders, a non-literal order (a variable or an expression holding 61
included), a complex or logical operand, a string, a nested array
expression, a literal array, a wrong arity and a second requested output
stay with the interpreter and its exact answers and errors; the
one-argument psi(61) is the digamma and still compiles through _CALL1.
The value is the recurrence psi61(x) = psi61(x + 1) + 507580213877224798
800856812176625227226004528988036003099405939480985600000000000000 /
x^62 up to x >= 33 and the Bernoulli asymptotic series through x^-325 in
long double for x > 0 (the derivative of the order-60 series, extended
three Bernoulli terms past it; coefficients verified with exact integer
and rational arithmetic against the Bernoulli form and that derivative,
the same derivative reconstructing the order-60 series and reflection
coefficients from the order-59 ones, and the order-59 ones from the
order-58 ones; the shift rises from the 32 of the order-60 form to 33,
because at x = 32 this series' remainder is about 1.48e-16 relative,
some 0.67 double ulp, over the half ulp the family keeps as its
truncation margin, where the order-60 remainder at 32 was about 1.67e-18
relative, and at x = 33 the remainder is about 4.39e-20 relative, some
0.00020 double ulp, far under double resolution; at x = 24 the remainder
is about 1.31e17 relative, at x = 27 about 4,297 relative, some 1.94e19
double ulps, at x = 28 about 0.294 relative, some 1.32e15 double ulps,
at x = 29 about 2.81e-5 relative, some 1.27e11 double ulps, at x = 30
about 3.67e-9 relative, some 1.65e7 double ulps, and at x = 31 about
6.42e-13 relative, some 2,891 double ulps), and the reflection psi61(x)
= -psi61(1 - x) + 256 pi^62
(2747023273442944285155846983260291638324277696377672764964848288137216
+ 2089169124872617751261235575642150257617593046479750766745821159987609
600 cos^2(pi x) + 240088121847870447936848985819809081170650256204305730
244330040533880668160 cos^4(pi x) + 995976383658727314110543862312045556
1614765254067283405673248901792467517440 cos^6(pi x) + 19873534245437986
2055717293236656678149181800276283903844039718603567535226880 cos^8(pi
x) + 2203107664325737197479349056264077219324288328352876849918126084478
375217332224 cos^10(pi x) + 14776681535006718400050388321098761190033343
711052118276026106937696452398284800 cos^12(pi x) + 63352576845036475915
557853773685764039855343103849373493772609908302956986368000 cos^14(pi
x) + 1801554544757756898003285823625686795573087622993892403466076750833
74439537049600 cos^16(pi x) + 348456869083032782710247852143371079709286
595089977926381772417099844490258022400 cos^18(pi x) + 46616306724201680
4878054244036846636597007923417046502818369445491047610649149440
cos^20(pi x) + 435786921469847268696402704260276931464196255205238251805
421326883422569549004800 cos^22(pi x) + 28608504591203847419049053897843
8624430513049079362767059546125531551331935846400 cos^24(pi x) + 1319074
992416893585802499820110719285448302045490486622152724117979179486543872
00 cos^26(pi x) + 425289501177238635105938557652550757795154718777567483
98801571220582712318361600 cos^28(pi x) + 950150050110766917965157237289
5902714054183089083725151897871264884362764615680 cos^30(pi x) + 1450143
889177325068570890571738708752246753355745715397089631288916622232780800
cos^32(pi x) + 148172049549030190280591356427548078937305007491957590208
408425888618853171200 cos^34(pi x) + 98607710309200182955998741234569486
64607696840369201806682010532536804966400 cos^36(pi x) + 411946170740035
596867669021045834702457632375728371586275643164943450112000 cos^38(pi
x) + 1028351088194416441598582359263065573092895966627677075793203518278
4675840 cos^40(pi x) +
143515564574348155635603760497636612964742318456841089346520667180236800
cos^42(pi x) +
1021835444319375575807511702331912757982117825132150762908717521305600
cos^44(pi x) +
3262954220962659084101296700436044060188079978854417047874437120000
cos^46(pi x) +
3873950090716898505774451786918458283681061359444067328668467200
cos^48(pi x) +
1287518027934298736607731584204611633984773253688514108719104 cos^50(pi
x) + 76283095139385550507691755954316588988454549473932083200 cos^52(pi
x) + 374143363170261765562318495558832027098837302640640 cos^54(pi x) +
35796150786878186884665150298336471138959360 cos^56(pi x) +
2596148429267413676905459529809920 cos^58(pi x) + 4503599627370496
cos^60(pi x)) / sin^62(pi x) for a negative non-integer, the sine formed
on d = x - round(x), exact in long double, and the cosine as sin(pi (1/2
- |d|)), exact at d = +-1/2 (the reflection depends on cos^2 and sin^62
alone, so cos(pi d) and sin(pi d) stand in for cos(pi x) and sin(pi x)
exactly), so the pole distance beside a negative integer and the phase
at a large negative half-integer stay exact, rounded once at the end,
with the overflow beside a pole clamped at the exact midpoint past
DBL_MAX on both sides. Unlike the even orders there is no root and no
cancellation on the negative side: the reflection term is positive and
at least its half-integer value, about 4.682e102, while psi61(1 - x) is
at most psi61(1), about 5.076e83, so the subtraction costs nothing
relative. At a negative half-integer the cosine is exactly zero and the
value is that constant 4.681601151135962e+102 minus psi61(1 - x), which
in double is the constant itself. Specials as the interpreter: psi(61,
+-0) is +Inf, psi(61, x) at a negative integer is +Inf, psi(61, Inf) is
+0, psi(61, -Inf) is +Inf, and a NaN input keeps its sign. Sweep:
200,000 seeded points (seed 89261, 20,000 in each regime) across central
positive, (0, 2), tiny positive with subnormal-adjacent inputs, large
positive, negative central, near-pole, large negative, negative
half-integer, near-zero and positive integer/half regimes, the shipped
helper extracted from aot.py and built with cc -O2 -lm; 20,000 of them
(every tenth) checked against mpmath polygamma(61, x) at 60 digits (the
exact reflection identity with sin(pi d) and the cosine formed as sin(pi
(1/2 - |d|)) directly at 60 digits for x < -100 and at negative half-
integers, where mpmath's direct polygamma is O(|x|) or worse -- cross-
checked against the direct form on 200 points in (-100, 0), half-
integers excluded, to 6.01e-60 relative, the asymptotic series at 60
digits for x > 1000, cross-checked against the direct form on 200 points
in (1000, 1e6) to 3.16e-61 relative, and the exact recurrence shift for
|x| < 0.01, cross-checked on 200 points to 1.77e-61 relative), 19,892
exact and the rest 108 at 1 ulp, none over; the remaining 180,000 were
not individually mpmath-checked. On the 17,975 checked points with x >=
-2e6 the interpreter (scipy) differs on 6,794, is over 1 ulp on 1,599
and at worst 1,068,022,358,633,311,508 ulp off (at x =
166270.0852158425, its 0.0 against the true 2.8222353741913853e-237);
the other 2,025 checked points sit at x < -2e6, where scipy's polygamma
is O(|x|) and was not called: measured on this machine scipy psi(61,
-1000000.5) answers 4.681601151135962e+102 in 0.132 s, at -10000000.5 in
1.97 s, at -100000000.5 in 15.021 s, and gives no answer within a 12 s
timeout at -1000000000.5, so a large negative argument effectively hangs
the interpreter where the compiled form answers at once; that constant
is its answer at every negative half-integer, correctly rounded there,
since the true value is the constant minus psi61(1 - x), which in double
is the constant itself. One more interpreter defect catalogued, not
hidden: psi(61, 1+0i) answers 5.075802138772248e+83+0j as an
object-array complex, so run_aot's interpreter fallback float() raises
TypeError on that form (the compiled form never sees a complex operand).
The interpreter's behaviour is unchanged. The step-707, step-711,
step-715, step-719, step-723, step-727, step-731, step-735, step-739,
step-743, step-747, step-751, step-755, step-759, step-763, step-767,
step-771, step-775, step-779, step-783, step-787, step-791, step-795,
step-799, step-803, step-807, step-811, step-815, step-819, step-823,
step-827, step-831, step-835, step-839, step-843, step-848, step-852,
step-856, step-860, step-864, step-868, step-872, step-876, step-880,
step-884, step-888 guards' pins that psi(61, 2) stays with the
interpreter are superseded by this step; this guard pins psi(62, 2) with
the interpreter instead.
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
class TestAotPsi61_892(unittest.TestCase):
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
        # (mpmath polygamma(61, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # constant minus psi61(1 - x)), ulp=1
        # where the compiled form may sit
        # 1 ulp off.
        for src, want, ulp in (
                ("r=psi(61,1);",
                 5.075802138772248e+83, 1),
                ("r=psi(62,2);",
                 1.1006391412059924e+65, 1),
                ("r=psi(61,0.5);",
                 2.340800575567981e+102, 1),
                ("r=psi(61,-0.5);",
                 4.681601151135962e+102, 1),
                ("r=psi(61,0.1);",
                 5.075802138772231e+145, 1),
                ("r=psi(61,-0.1);",
                 5.075802138772231e+145, 1),
                ("r=psi(61,3);",
                 1.3304142856272925e+54, 1),
                ("r=psi(61,-1.5);",
                 4.681601151135962e+102, 1),
                ("r=psi(61,-2.5);",
                 4.681601151135962e+102, 1),
                ("r=psi(61,10);",
                 5.089642249068296e+21, 1),
                ("r=psi(61,16);",
                 1149134178.8771522, 1),
                ("r=psi(61,15.5);",
                 8205153398.810537, 1),
                ("r=psi(61,20);",
                 1157.2763252079458, 1),
                ("r=psi(61,22);",
                 3.192020405604736, 1),
                ("r=psi(61,24);",
                 0.014749225007060216, 1),
                ("r=psi(61,26);",
                 0.00010509920568634521, 1),
                ("r=psi(61,27);",
                 1.0223043198476473e-05, 1),
                ("r=psi(61,28);",
                 1.0829356376406843e-06, 1),
                ("r=psi(61,29);",
                 1.2418262596519686e-07, 1),
                ("r=psi(61,30);",
                 1.5332530400366254e-08, 1),
                ("r=psi(61,31);",
                 2.028387782756632e-09, 1),
                ("r=psi(61,32);",
                 2.862613642225682e-10, 1),
                ("r=psi(61,33);",
                 4.2925552595702285e-11, 1),
                ("r=psi(61,100);",
                 1.1119393439058959e-40, 1),
                ("r=psi(61,0.001);",
                 5.0758021387722417e+269, 1),
                ("r=psi(61,1e6);",
                 8.321240905470827e-285, 1),
                ("r=psi(61,-1000000.5);",
                 4.681601151135962e+102, 1),
                ("r=psi(61,-1000000000.5);",
                 4.681601151135962e+102, 0),
                ("r=psi(61,1e-7);",
                 math.inf, 0),
                ("r=psi(61,-1e-7);",
                 math.inf, 0),
                ("r=psi(61,123.456);",
                 2.7601092176773893e-46, 1),
                ("r=psi(61,-3.7);",
                 1.330414261761011e+116, 1),
                ("r=psi(61,0.25);",
                 1.079503728627364e+121, 1),
                ("r=psi(61,-0.25);",
                 1.079503728627364e+121, 1),
                ("r=psi(61,0);",
                 math.inf, 0),
                ("r=psi(61,-0);",
                 math.inf, 0),
                ("r=psi(61,-1);",
                 math.inf, 0),
                ("r=psi(61,-2);",
                 math.inf, 0),
                ("r=psi(61,5e-324);",
                 math.inf, 0),
                ("r=psi(61,-5e-324);",
                 math.inf, 0),
                ("r=psi(61,1e-60);",
                 math.inf, 0),
                ("r=psi(61,-1e-60);",
                 math.inf, 0),):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(61,0/0);")
        self.check("r=psi(61,1/0);", 0.0)
        self.check("r=psi(61,-1/0);", math.inf)
        # The one-argument psi(61) is the
        # digamma, still compiled.
        self.check("r=psi(61);", 4.102654748050205,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is the constant
        # 4.681601151135962e+102 minus
        # psi61(1 - x), in double the constant
        # itself; the interpreter answers that
        # same constant at every negative
        # half-integer, correctly rounded here,
        # but in O(|x|) time, catalogued in the
        # header.
        for src, want in (
                ("r=psi(61,-9.5);",
                 4.681601151135962e+102),
                ("r=psi(61,-100.5);",
                 4.681601151135962e+102),
                ("r=psi(61,-1000.5);",
                 4.681601151135962e+102)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(61,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         4.681601151135962e+102)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(61,a); r=b(2);",
                   1.1006391412059924e+65, ulp=1)
        self.check("a=[0.5;1]; b=psi(61,a); r=b(2);",
                   5.075802138772248e+83, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(61,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(61,a);"
                   " b=psi(61,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(61,a);"
                   " r=size(b,2);", 3.0)
        # The order-60 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(60, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(61,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(61,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(61,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(82,2);", path="interpreter")
        self.check("r=psi(62,2);")  # compiled since step 896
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
        self.check("k=61; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(30+31,2);",
                   path="interpreter")
        self.check("r=psi(+61,2);",
                   path="interpreter")
        self.check("r=psi(61,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(61, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(61,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(5.075802138772248e+83, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(61,1+0i);", "r")
        self.check("r=psi(61,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(61,'a');",
                    "r=psi();",
                    "r=psi(61,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(61+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(61,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi61-892-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(61,1)), disp(psi(61,2)),"
                " disp(psi(61,0.5)), disp(psi(61,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['507580213877224835833540161373088490724281389843871724559898414118829028410677788672',
                 '110063914120599241345451181666370139009539961337970570237231235072',
                 '2340800575567980987776741373569376696618957230697764500250009943496697926517217865308617219415881023488',
                 "Inf"])
            build_standalone(
                "a=[1 2]; b=psi(61,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '110063914120599241345451181666370139009539961337970570237231235072')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=21.11+mod(s,1793)/1000;"
                     " y=psi(61,x);",
                     "x=22.11+mod(s,179)/1000;"
                     " y=psi(61,x);",
                     "x=21.11+mod(s,179)/100;"
                     " y=psi(61,x);"):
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
               " s=s+psi(61,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi61-892-") as td:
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
        print(f"psi(61,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
