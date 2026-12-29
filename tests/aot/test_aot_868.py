#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(55, x) polygamma (step 868). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 55 form is psi(55,
x) = 12696403353658275925965100847566516959580321051449436762275840000000000000
sum_{k>=0} 1 / (x + k)^56 for x > 0. The digamma psi (step 551), the trigamma psi(1, x) (step 651), the order-1 psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the
order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the
order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the
order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the
order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the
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
order-53 psi(53, x) (step 860), the order-54 psi(54, x) (step 864)
were already compiled, so this order is the next real scalar special
in the family; it was present in the interpreter as
scipy.special.polygamma(55, x) and absent from aot.py by grep. This
step adds no builtin and no ext file; the literal-order call psi(55,
x) compiles scalar, as taraz_psi55, and so does the assignment array
form b = psi(55, a) with an array variable as the second operand.
psi(0, x) through psi(54, x) keep their existing routes; psi(56, x)
and higher orders, a non-literal order (a variable or an expression
holding 55 included), a complex or logical operand, a string, a nested
array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and
errors; the one-argument psi(55) is the digamma and still compiles
through _CALL1. The value is the recurrence psi55(x) = psi55(x + 1) +
12696403353658275925965100847566516959580321051449436762275840000000000000 / x^56
up to x >= 29 and the Bernoulli asymptotic series through x^-283 in
long double for x > 0 (the derivative of the order-54 series, extended
three Bernoulli terms past it; coefficients verified with exact
integer and rational arithmetic against the Bernoulli form and that
derivative, the same derivative reconstructing the order-54 series and
reflection coefficients from the order-53 ones, and the order-53 ones
from the order-52 ones; the shift stays at the 29 of the order-54
form because at x = 28 this series' remainder is about 4.19e-14
relative, some 189 double ulps, where the order-54 remainder at 29
was about 2.11e-19 relative, and at 29 the remainder is about
1.41e-17 relative, some 0.063 double ulp, under half an ulp; at
x = 24 it is about 74.4 relative and at x = 27 about 1.66e-10
relative, some 748,674 double ulps), and the reflection
psi55(x) = -psi55(1 - x) + 256 pi^56 (1032185200343362825274135725022315033159105695978715718090752 + 638751746686711193138758670984436501038500985486786289878433792 cos^2(pi x) + 59081552449070218768113887764340219199896116938184233185659846656 cos^4(pi x) + 1949063524596691772475145608346614539648796342165222599432255569920 cos^6(pi x) + 30518211281992474932274987892403971091986824738319256209161998827520 cos^8(pi x) + 261568386591296208824767907731141552440719765681711594337734083215360 cos^10(pi x) + 1334095005360658843873632098486238593131339891100359590631421257973760 cos^12(pi x) + 4269023957617285414177346136403967497818812416584421172972943877079040 cos^14(pi x) + 8871346528283233888447371632593029733946992300655869510267772935864320 cos^16(pi x) + 12240733326424942934248175676681660271949120915246600269099094161489920 cos^18(pi x) + 11363011876145023935258309142695477709141130512331906169065459196887040 cos^20(pi x) + 7138360331414371584074508616235612598194918184259030375104911549399040 cos^22(pi x) + 3033117243617436156667492747558522784653594969025967558006007954145280 cos^24(pi x) + 865864700609579049988410663291783142164022036191651579395145486827520 cos^26(pi x) + 163889486843729589979426335288613354840230339210849468403732835205120 cos^28(pi x) + 20149884586261731724895723719471099369593519773141065054016451379200 cos^30(pi x) + 1562520214521154942933256046035915321066021709300472859939202662400 cos^32(pi x) + 73357502266891881428136413578234913241530427631238003190776463360 cos^34(pi x) + 1970681141244148943527582564687049498049413117298270879948472320 cos^36(pi x) + 28004138819373997182352327711065533497235544411391913801809920 cos^38(pi x) + 188273815739563106170042645658384103282783855375694461665280 cos^40(pi x) + 508518425346669801877251679597403176288776701951952814080 cos^42(pi x) + 429970294150973736696575028907638151887637381644288000 cos^44(pi x) + 76256837131575563440367518784539377184802781265920 cos^46(pi x) + 1427227360958970421587930261190349615026667520 cos^48(pi x) + 767235726730223407607533883628472762368 cos^50(pi x) + 633825300114112765607886716928 cos^52(pi x) + 70368744177664 cos^54(pi x)) /
sin^56(pi x) for a negative non-integer, the sine formed on d = x -
round(x), exact in long double, and the cosine as sin(pi (1/2 - |d|)),
exact at d = +-1/2 (the reflection depends on cos^2 and sin^56 alone,
so cos(pi d) and sin(pi d) stand in for cos(pi x) and sin(pi x)
exactly), so the pole distance beside a negative integer and the
phase at a large negative half-integer stay exact, rounded once at
the end, with the overflow beside a pole clamped at the exact
midpoint past DBL_MAX on both sides. Unlike the even orders there is
no root and no cancellation on the negative side: the reflection term
is positive and at least its half-integer value, about 1.830e90,
while psi55(1 - x) is at most psi55(1), about 1.270e73, so the
subtraction costs nothing relative. At a negative half-integer the
cosine is exactly zero and the value is that constant
1.8297445571993897e+90 minus psi55(1 - x), which in double is the
constant itself. Specials as the interpreter: psi(55, +-0) is +Inf,
psi(55, x) at a negative integer is +Inf, psi(55, Inf) is +0,
psi(55, -Inf) is +Inf, and a NaN input keeps its sign. Sweep:
200,000 seeded points (seed 86855, 20,000 in each regime) across
central positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole, large negative,
negative half-integer, near-zero and positive integer/half regimes,
the shipped helper extracted from aot.py and built with cc -O2 -lm;
20,000 of them (every tenth) checked against mpmath polygamma(55, x)
at 60 digits (the exact reflection identity with sin(pi d) and the
cosine formed as sin(pi (1/2 - |d|)) directly at 60 digits for
x < -100 and at negative half-integers, where mpmath's direct
polygamma is O(|x|) or worse -- cross-checked against the direct form
on 193 points in (-100, 0), half-integers excluded, to 8.59e-60
relative, the asymptotic series at 60 digits for x > 1000,
cross-checked against the direct form on 200 points in (1000, 1e6)
to 4.28e-61 relative, and the exact recurrence shift for |x| < 0.01,
cross-checked on 200 points to 1.49e-61 relative), 19,890 exact and
the rest 1 ulp, none over; the remaining 180,000 were not
individually mpmath-checked. On the 18,642 checked points with
x >= -2e6 the interpreter (scipy) differs on 11,486, is over 1 ulp
on 4,249 and at worst 919,571,386,198,761,241 ulp off (at
x = 600868.5, its 0.0 against the true 3.3921016415904977e-247); the
other 1,358 checked points sit at x < -2e6, where scipy's polygamma
is O(|x|) and was not called: measured on this machine scipy
psi(55, -1000000.5) answers 1.82974455719939e+90 in 0.073 s, at
-10000000.5 in 0.892 s, at -100000000.5 in 9.170 s, and gives no
answer within a 12 s timeout at -1000000000.5, so a large negative
argument effectively hangs the interpreter where the compiled form
answers at once; that constant, 1 ulp above the correctly rounded
1.8297445571993897e+90, is its answer at every negative half-integer,
where psi55(1 - x) sits far under its ulp. One more interpreter
defect catalogued, not hidden: psi(55, 1+0i) answers
1.2696403353658276e+73+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707, step-711, step-715, step-719, step-723, step-727, step-731, step-735, step-739, step-743, step-747, step-751, step-755, step-759, step-763, step-767, step-771, step-775, step-779, step-783, step-787, step-791, step-795, step-799, step-803, step-807, step-811, step-815, step-819, step-823, step-827, step-831, step-835, step-839, step-843, step-848, step-852, step-856, step-860, step-864
guards' pins that psi(55, 2) stays with the interpreter are superseded
by this step and moved to psi(56, 2) in those files.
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
class TestAotPsi55_868(unittest.TestCase):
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
        # (mpmath polygamma(55, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # constant minus psi55(1 - x)), ulp=1 where the
        # compiled form may sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(55,1);",
                 1.2696403353658276e+73, 1),
                ("r=psi(55,2);",
                 1.7619799168875338e+56, 1),
                ("r=psi(55,0.5);",
                 9.148722785996949e+89, 1),
                ("r=psi(55,-0.5);",
                 1.8297445571993897e+90, 1),
                ("r=psi(55,0.1);",
                 1.2696403353658237e+129, 1),
                ("r=psi(55,-0.1);",
                 1.2696403353658237e+129, 1),
                ("r=psi(55,3);",
                 2.425998291026759e+46, 1),
                ("r=psi(55,-1.5);",
                 1.8297445571993897e+90, 1),
                ("r=psi(55,-2.5);",
                 1.8297445571993897e+90, 1),
                ("r=psi(55,10);",
                 1.275792660865984e+17, 1),
                ("r=psi(55,16);",
                 487407.90305044135, 1),
                ("r=psi(55,15.5);",
                 2874119.047658105, 1),
                ("r=psi(55,20);",
                 1.8858845146763128, 1),
                ("r=psi(55,22);",
                 0.009247695252214269, 1),
                ("r=psi(55,24);",
                 7.226872623297947e-05, 1),
                ("r=psi(55,26);",
                 8.351570537585866e-07, 1),
                ("r=psi(55,27);",
                 1.0204016444910571e-07, 1),
                ("r=psi(55,28);",
                 1.346541791672573e-08, 1),
                ("r=psi(55,29);",
                 1.9087946506483738e-09, 1),
                ("r=psi(55,100);",
                 3.002183282435222e-39, 1),
                ("r=psi(55,0.001);",
                 1.2696403353658261e+241, 1),
                ("r=psi(55,1e6);",
                 2.308500456001681e-259, 1),
                ("r=psi(55,-1000000.5);",
                 1.8297445571993897e+90, 1),
                ("r=psi(55,-1000000000.5);",
                 1.8297445571993897e+90, 1),
                ("r=psi(55,1e-7);",
                 math.inf, 0),
                ("r=psi(55,-1e-7);",
                 math.inf, 0),
                ("r=psi(55,123.456);",
                 2.650967011576504e-44, 1),
                ("r=psi(55,-3.7);",
                 2.425998046502091e+102, 1),
                ("r=psi(55,0.25);",
                 6.592349524789092e+106, 1),
                ("r=psi(55,-0.25);",
                 6.592349524789092e+106, 1),
                ("r=psi(55,0);",
                 math.inf, 0),
                ("r=psi(55,-0);",
                 math.inf, 0),
                ("r=psi(55,-1);",
                 math.inf, 0),
                ("r=psi(55,-2);",
                 math.inf, 0),
                ("r=psi(55,5e-324);",
                 math.inf, 0),
                ("r=psi(55,-5e-324);",
                 math.inf, 0),
                ("r=psi(55,1e-60);",
                 math.inf, 0),
                ("r=psi(55,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(55,0/0);")
        self.check("r=psi(55,1/0);", 0.0)
        self.check("r=psi(55,-1/0);", math.inf)
        # The one-argument psi(55) is the
        # digamma, still compiled.
        self.check("r=psi(55);", 3.9982147288427368,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is the constant
        # 1.8297445571993897e+90 minus
        # psi55(1 - x), which in double is the
        # constant itself; the interpreter
        # answers 1.82974455719939e+90, 1 ulp
        # above it, at every negative
        # half-integer, in O(|x|) time,
        # catalogued in the header.
        for src, want in (
                ("r=psi(55,-9.5);",
                 1.8297445571993897e+90),
                ("r=psi(55,-100.5);",
                 1.8297445571993897e+90),
                ("r=psi(55,-1000.5);",
                 1.8297445571993897e+90)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(55,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         1.82974455719939e+90)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(55,a); r=b(2);",
                   1.7619799168875338e+56, ulp=1)
        self.check("a=[0.5;1]; b=psi(55,a); r=b(2);",
                   1.2696403353658276e+73, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(55,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(55,a);"
                   " b=psi(55,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(55,a);"
                   " r=size(b,2);", 3.0)
        # The order-54 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(54, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(55,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(55,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(55,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=55; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(27+28,2);",
                   path="interpreter")
        self.check("r=psi(+55,2);",
                   path="interpreter")
        self.check("r=psi(55,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(55, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(55,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(1.2696403353658276e+73, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(55,1+0i);", "r")
        self.check("r=psi(55,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(55,'a');",
                    "r=psi();",
                    "r=psi(55,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(55+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(55,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi55-868-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(55,1)), disp(psi(55,2)),"
                " disp(psi(55,0.5)), disp(psi(55,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['12696403353658276446882823840816011312245221598828319560272916152712167424',
                 '176197991688753375041878197853440118713591489363313688576',
                 '914872278599694872776981560842719913970917271234514707682582500597754665472051168478756864',
                 "Inf"])
            build_standalone(
                "a=[1 2]; b=psi(55,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '176197991688753375041878197853440118713591489363313688576')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=20.11+mod(s,1793)/1000;"
                     " y=psi(55,x);",
                     "x=21.11+mod(s,179)/1000;"
                     " y=psi(55,x);",
                     "x=20.11+mod(s,179)/100;"
                     " y=psi(55,x);"):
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
               " s=s+psi(55,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi55-868-") as td:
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
        print(f"psi(55,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
