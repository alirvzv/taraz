#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(47, x) polygamma (step 835). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 47 form is psi(47,
x) = 258623241511168180642964355153611979969197632389120000000000
sum_{k>=0} 1 / (x + k)^48 for x > 0. The digamma psi (step 551), the
order-1 psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the
order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the
order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the
order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the
order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the
order-11 psi(11, x) (step 691), the order-12 psi(12, x) (step 695),
the order-13 psi(13, x) (step 699), the order-14 psi(14, x) (step
703), the order-15 psi(15, x) (step 707), the order-16 psi(16, x)
(step 711), the order-17 psi(17, x) (step 715), the order-18 psi(18,
x) (step 719), the order-19 psi(19, x) (step 723), the order-20
psi(20, x) (step 727), the order-21 psi(21, x) (step 731), the
order-22 psi(22, x) (step 735), the order-23 psi(23, x) (step 739),
the order-24 psi(24, x) (step 743), the order-25 psi(25, x) (step
747), the order-26 psi(26, x) (step 751), the order-27 psi(27, x)
(step 755), the order-28 psi(28, x) (step 759), the order-29 psi(29,
x) (step 763), the order-30 psi(30, x) (step 767), the order-31
psi(31, x) (step 771), the order-32 psi(32, x) (step 775), the
order-33 psi(33, x) (step 779), the order-34 psi(34, x) (step 783),
the order-35 psi(35, x) (step 787), the order-36 psi(36, x) (step
791), the order-37 psi(37, x) (step 795), the order-38 psi(38, x)
(step 799), the order-39 psi(39, x) (step 803), the order-40 psi(40,
x) (step 807), the order-41 psi(41, x) (step 811), the order-42
psi(42, x) (step 815), the order-43 psi(43, x) (step 819), the
order-44 psi(44, x) (step 823), the order-45 psi(45, x) (step 827),
the order-46 psi(46, x) (step 831) were already compiled, so
this order is the next real scalar special in the family; it was
present in the interpreter as scipy.special.polygamma(47, x) and
absent from aot.py by grep. This step adds no builtin and no ext file;
the literal-order call psi(47, x) compiles scalar, as taraz_psi47, and
so does the assignment array form b = psi(47, a) with an array
variable as the second operand. psi(0, x) through psi(46, x) keep
their existing routes; psi(48, x) and higher orders, a non-literal
order (a variable or an expression holding 47 included), a complex or
logical operand, a string, a nested array expression, a literal
array, a wrong arity and a second requested output stay with the
interpreter and its exact answers and errors; the one-argument
psi(47) is the digamma and still compiles through _CALL1. The value is
the recurrence psi47(x) = psi47(x + 1) +
258623241511168180642964355153611979969197632389120000000000 / x^48 up
to x >= 26 and the Bernoulli asymptotic series through x^-227 in long
double for x > 0 (the derivative of the order-46 series, extended
three Bernoulli terms past it; coefficients verified with exact
integer and rational arithmetic against the Bernoulli form and that
derivative, the same derivative reconstructing the order-46 series
and reflection coefficients from the order-45 ones, and the order-45
ones from the order-44 ones; the shift stays at the 26 of the
order-46 form rather than returning to the 24 of the order-43 through
order-45 forms because at x = 24 this series' remainder is about
2.43e-15 relative, some 11 double ulps, where the order-46 remainder
there was 4.77e-17 relative, and at 26 the remainder is about
1.35e-21 relative), and the reflection
psi47(x) = -psi47(1 - x) + 256 pi^48
(779297859991636839949845701731233039712268582912 +
352721782332717177120960431818460033203248866263040 cos^2(pi x) +
23412927770689093999780261307882785365730969763446784 cos^4(pi x) +
542629423766611124136545203208377976604609125898256384 cos^6(pi x) +
5828054715153752648945215783171797161166292216258232320 cos^8(pi x) +
33348324104031618869092277338725838181751538468626890752 cos^10(pi x)
+ 110098609373797827507445927636667796042620083479741726720 cos^12(pi
x) + 220090583807042165983950243258905262209227545287615053824
cos^14(pi x) +
274182547471701996951521554334804781023845158076551266304 cos^16(pi x)
+ 216100140097614479141508667958542982731609149753723453440 cos^18(pi
x) + 108209020093944927203891877225326801575470311147854364672
cos^20(pi x) +
34229849926258364616360877474357722639795600905732096000 cos^22(pi x)
+ 6733986427614690599640375092796418866218420967753908224 cos^24(pi x)
+ 801913018234611235569464887918165804639010425283805184 cos^26(pi x)
+ 55473450137521350447474840223334131854877711830876160 cos^28(pi x) +
2098718808654650426106329875258724390105910714826752 cos^30(pi x) +
39764105922676229540364782759992867255651852615680 cos^32(pi x) +
330947804684500768609380695806704591002815954944 cos^34(pi x) +
988113437027576192215028234653698791711965184 cos^36(pi x) +
761068010507919418428660546248430929838080 cos^38(pi x) +
85060313904750270407608789069476134912 cos^40(pi x) +
456792130002199916080316085698560 cos^42(pi x) +
9671406556910573766836224 cos^44(pi x) + 274877906944 cos^46(pi x)) /
sin^48(pi x) for a negative non-integer, the sine formed on d = x -
round(x), exact in long double, and the cosine as sin(pi (1/2 -
|d|)), exact at d = +-1/2 (the reflection depends on cos^2 and sin^48
alone, so cos(pi d) and sin(pi d) stand in for cos(pi x) and sin(pi
x) exactly), so the pole distance beside a negative integer and the
phase at a large negative half-integer stay exact, rounded once at
the end, with the overflow beside a pole clamped at the exact
midpoint past DBL_MAX on both sides. Unlike the even orders there is
no root and no cancellation on the negative side: the reflection term
is positive and at least its half-integer value, about 1.456e74,
while psi47(1 - x) is at most psi47(1), about 2.586e59, so the
subtraction costs nothing relative. At a negative half-integer the
cosine is exactly zero and the value is that constant
1.4559194176238085e+74 minus psi47(1 - x), which in double is the
constant itself. Specials as the interpreter: psi(47, +-0) is +Inf,
psi(47, x) at a negative integer is +Inf, psi(47, Inf) is +0,
psi(47, -Inf) is +Inf, and a NaN input keeps its sign. Sweep:
200,000 seeded points (seed 83547, 20,000 in each regime) across
central positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole, large negative,
negative half-integer, near-zero and positive integer/half regimes,
the shipped helper extracted from aot.py and built with cc -O2 -lm;
20,000 of them (every tenth) checked against mpmath polygamma(47, x)
at 60 digits (the exact reflection identity with sin(pi d) and the
cosine formed as sin(pi (1/2 - |d|)) directly at 60 digits for
x < -100 and at negative half-integers, where mpmath's direct
polygamma is O(|x|) or worse and inaccurate at negative
half-integers -- cross-checked against the direct form on 200 points
in (-100, 0) to 6.807e-60 relative, the asymptotic series at 60
digits for x > 1000, cross-checked against the direct form on 200
points in (1000, 1e6) to 4.486e-61 relative, and the exact recurrence
shift for |x| < 0.01, cross-checked on 200 points to 1.545e-61
relative), 19,912 exact and the rest 1 ulp, none over; the remaining
180,000 were not individually mpmath-checked. On the 18,619 checked
points with x >= -2e6 the interpreter (scipy) differs on 4,574, is
over 1 ulp on 691 and at worst 645,757,084,570,345,796 ulp off (at
x = 7274564.668539776, its 0.0 against the true
1.7204484890201423e-265); the other 1,381 checked points sit at
x < -2e6, where scipy's polygamma is O(|x|) and was not called:
measured on this machine scipy psi(47, -1000000.5) answers
1.4559194176238085e+74 in 0.029 s, at -10000000.5 in 0.906 s, at
-100000000.5 in 8.788 s, and gives no answer within a 12 s timeout at
-1000000000.5, so a large negative argument effectively hangs the
interpreter where the compiled form answers at once; that constant is
its answer at every negative half-integer, where it is correctly
rounded because the reflection term dominates psi47(1 - x) by over
1e14. One more interpreter defect catalogued, not hidden:
psi(47, 1+0i) answers 2.586232415111691e+59+0j as an object-array
complex, so run_aot's interpreter fallback float() raises TypeError
on that form (the compiled form never sees a complex operand). The
interpreter's behaviour is unchanged. The step-707, step-711,
step-715, step-719, step-723, step-727, step-731, step-735, step-739,
step-743, step-747, step-751, step-755, step-759, step-763, step-767,
step-771, step-775, step-779, step-783, step-787, step-791, step-795,
step-799, step-803, step-807, step-811, step-815, step-819, step-823,
step-827, step-831
guards' pins that psi(47, 2) stays with the interpreter are
superseded by this step (moved to psi(48, 2)).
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
class TestAotPsi47_835(unittest.TestCase):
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
        # (mpmath polygamma(47, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # where mpmath's direct form is
        # inaccurate), ulp=1 where the
        # compiled form may sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(47,1);",
                 2.586232415111691e+59, 1),
                ("r=psi(47,2);",
                 9.188143310147122e+44, 1),
                ("r=psi(47,0.5);",
                 7.279597088119042e+73, 1),
                ("r=psi(47,-0.5);",
                 1.4559194176238085e+74, 1),
                ("r=psi(47,0.1);",
                 2.5862324151116748e+107, 1),
                ("r=psi(47,-0.1);",
                 2.5862324151116748e+107, 1),
                ("r=psi(47,3);",
                 3.24225942540872e+36, 1),
                ("r=psi(47,-1.5);",
                 1.4559194176238085e+74, 1),
                ("r=psi(47,-2.5);",
                 1.4559194176238085e+74, 1),
                ("r=psi(47,10);",
                 261330813676.22858, 1),
                ("r=psi(47,16);",
                 43.6017594556914, 1),
                ("r=psi(47,15.5);",
                 199.13089653421898, 1),
                ("r=psi(47,20);",
                 0.0010179126454931198, 1),
                ("r=psi(47,22);",
                 1.0761570481105188e-05, 1),
                ("r=psi(47,24);",
                 1.696156647460621e-07, 1),
                ("r=psi(47,26);",
                 3.73762599590866e-09, 1),
                ("r=psi(47,100);",
                 6.898767894341862e-37, 1),
                ("r=psi(47,0.001);",
                 2.586232415111679e+203, 1),
                ("r=psi(47,1e6);",
                 5.502751472467338e-225, 1),
                ("r=psi(47,-1000000.5);",
                 1.4559194176238085e+74, 1),
                ("r=psi(47,-1000000000.5);",
                 1.4559194176238085e+74, 0),
                ("r=psi(47,1e-7);",
                 math.inf, 0),
                ("r=psi(47,-1e-7);",
                 math.inf, 0),
                ("r=psi(47,123.456);",
                 3.3085416636607993e-41, 1),
                ("r=psi(47,-3.7);",
                 3.242256161051774e+84, 1),
                ("r=psi(47,0.25);",
                 2.0490244208412667e+88, 1),
                ("r=psi(47,-0.25);",
                 2.0490244208412667e+88, 1),
                ("r=psi(47,0);",
                 math.inf, 0),
                ("r=psi(47,-0);",
                 math.inf, 0),
                ("r=psi(47,-1);",
                 math.inf, 0),
                ("r=psi(47,-2);",
                 math.inf, 0),
                ("r=psi(47,5e-324);",
                 math.inf, 0),
                ("r=psi(47,-5e-324);",
                 math.inf, 0),
                ("r=psi(47,1e-60);",
                 math.inf, 0),
                ("r=psi(47,-1e-60);",
                 math.inf, 0),):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(47,0/0);")
        self.check("r=psi(47,1/0);", 0.0)
        self.check("r=psi(47,-1/0);", math.inf)
        # The one-argument psi(47) is the
        # digamma, still compiled.
        self.check("r=psi(47);", 3.839471581084572,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is the constant
        # 1.4559194176238085e+74 minus
        # psi47(1 - x), which in double is the
        # constant itself; the interpreter
        # answers the same constant at each of
        # these but in O(|x|) time, catalogued
        # in the header.
        for src, want in (
                ("r=psi(47,-9.5);",
                 1.4559194176238085e+74),
                ("r=psi(47,-100.5);",
                 1.4559194176238085e+74),
                ("r=psi(47,-1000.5);",
                 1.4559194176238085e+74)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(47,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         1.4559194176238085e+74)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(47,a); r=b(2);",
                   9.188143310147122e+44, ulp=1)
        self.check("a=[0.5;1]; b=psi(47,a); r=b(2);",
                   2.586232415111691e+59, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(47,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # positive results feed the second,
        # so agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(47,a);"
                   " b=psi(47,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(47,a);"
                   " r=size(b,2);", 3.0)
        # The order-46, order-45, order-44, order-43, order-42, order-41, order-40, order-39, order-38, order-37, order-36, order-35, order-34, order-33, order-32, order-31, order-30, order-29, order-28, order-27, order-26, order-25, order-24, order-23, order-22, order-21, order-20, order-19, order-18, order-17, order-16, order-15, order-14, order-13, order-12, order-11, order-10, order-9, order-8, order-7, order-6, order-5, order-4, order-3, order-2, trigamma
        # and digamma array forms still
        # compile.
        for order in (46, 45, 44, 43, 42, 41, 40,
                      39, 38, 37, 36, 35, 34,
                      33, 32, 31, 30, 29, 28,
                      27, 26, 25, 24, 23, 22,
                      21, 20, 19, 18, 17, 16,
                      15, 14, 13, 12, 11, 10,
                      9, 8, 7, 6, 5, 4, 3, 2,
                      1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(47,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(47,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(47,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=47; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(23+24,2);",
                   path="interpreter")
        self.check("r=psi(+47,2);",
                   path="interpreter")
        self.check("r=psi(47,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(47, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(47,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(2.586232415111691e+59, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(47,1+0i);", "r")
        self.check("r=psi(47,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(47,'a');",
                    "r=psi();",
                    "r=psi(47,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(47+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(47,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi47-835-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(47,1)), disp(psi(47,2)),"
                " disp(psi(47,0.5)), disp(psi(47,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ["258623241511169114304789344939168971052492651057421087670272",
                 "918814331014712201847889607920325438260379648",
                 "72795970881190424861970349406600603200879353266854716404817680103427276800",
                 "Inf"])
            build_standalone(
                "a=[1 2]; b=psi(47,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             "918814331014712201847889607920325438260379648")

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=16.11+mod(s,1793)/1000;"
                     " y=psi(47,x);",
                     "x=18.11+mod(s,179)/1000;"
                     " y=psi(47,x);",
                     "x=15.11+mod(s,1793)/100;"
                     " y=psi(47,x);"):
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
               " s=s+psi(47,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi47-835-") as td:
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
        print(f"psi(47,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
