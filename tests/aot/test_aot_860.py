#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(53, x) polygamma (step 860). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 53 form is psi(53,
x) = 80658175170943878571660636856403766975289505440883277824000000000000
sum_{k>=0} 1 / (x + k)^54 for x > 0. The digamma psi (step 551), the trigamma psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the order-11 psi(11, x) (step 691), the order-12 psi(12, x) (step 695), the order-13 psi(13, x) (step 699), the order-14 psi(14, x) (step 703), the order-15 psi(15, x) (step 707), the order-16 psi(16, x) (step 711), the order-17 psi(17, x) (step 715), the order-18 psi(18, x) (step 719), the order-19 psi(19, x) (step 723), the order-20 psi(20, x) (step 727), the order-21 psi(21, x) (step 731), the order-22 psi(22, x) (step 735), the order-23 psi(23, x) (step 739), the order-24 psi(24, x) (step 743), the order-25 psi(25, x) (step 747), the order-26 psi(26, x) (step 751), the order-27 psi(27, x) (step 755), the order-28 psi(28, x) (step 759), the order-29 psi(29, x) (step 763), the order-30 psi(30, x) (step 767), the order-31 psi(31, x) (step 771), the order-32 psi(32, x) (step 775), the order-33 psi(33, x) (step 779), the order-34 psi(34, x) (step 783), the order-35 psi(35, x) (step 787), the order-36 psi(36, x) (step 791), the order-37 psi(37, x) (step 795), the order-38 psi(38, x) (step 799), the order-39 psi(39, x) (step 803), the order-40 psi(40, x) (step 807), the order-41 psi(41, x) (step 811), the order-42 psi(42, x) (step 815), the order-43 psi(43, x) (step 819), the order-44 psi(44, x) (step 823), the order-45 psi(45, x) (step 827), the order-46 psi(46, x) (step 831), the order-47 psi(47, x) (step 835), the order-48 psi(48, x) (step 839), the order-49 psi(49, x) (step 843), the order-50 psi(50, x) (step 848), the order-51 psi(51, x) (step 852), the order-52 psi(52, x) (step 856)
were already compiled, so this order is the next real scalar special
in the family; it was present in the interpreter as
scipy.special.polygamma(53, x) and absent from aot.py by grep. This
step adds no builtin and no ext file; the literal-order call psi(53,
x) compiles scalar, as taraz_psi53, and so does the assignment array
form b = psi(53, a) with an array variable as the second operand.
psi(0, x) through psi(52, x) keep their existing routes; psi(54, x)
and higher orders, a non-literal order (a variable or an expression
holding 53 included), a complex or logical operand, a string, a nested
array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and
errors; the one-argument psi(53) is the digamma and still compiles
through _CALL1. The value is the recurrence psi53(x) = psi53(x + 1) +
4274883284060025564298013753389399649690343788366813724672000000000000 / x^54
up to x >= 28 and the Bernoulli asymptotic series through x^-269 in
long double for x > 0 (the derivative of the order-52 series, extended
three Bernoulli terms past it; coefficients verified with exact
integer and rational arithmetic against the Bernoulli form and that
derivative, the same derivative reconstructing the order-52 series and
reflection coefficients from the order-51 ones, and the order-51 ones
from the order-50 ones; the shift stays at the 28 of the order-52
form because at x = 27 this series' remainder is about 1.86e-14
relative, some 83.8 double ulps, where the order-52 remainder at 28
was about 1.21e-19 relative, and at 28 the remainder is about
7.24e-18 relative, some 0.033 double ulp), and the reflection
psi53(x) = -psi53(1 - x) + 256 pi^54 (857513434010787465938509210968610335889658993943381016576 + 492939737453390151056728113815005037510532055152886571597824 cos^2(pi x) + 42176262235453394750758813006507558616355523108340444661022720 cos^4(pi x) + 1281063843171953233460298619586799457739226955914363474710364160 cos^6(pi x) + 18372611870548143377098190245948949785459985543443505676141199360 cos^8(pi x) + 143392176829187514082867822851208035695095304091384947042984919040 cos^10(pi x) + 661588825351994879883340245448281734837245978859982926654860165120 cos^12(pi x) + 1900776662589611624255453680411237652804578027933058625982871633920 cos^14(pi x) + 3516077477249615985198562379602700775141965886212240177858829352960 cos^16(pi x) + 4275909256198853374749328509039138211199671000960898169832430632960 cos^18(pi x) + 3458088386306489565695711053078471788744663805898991463000472289280 cos^20(pi x) + 1866958299021220615531449664212610481312790037721706456753142497280 cos^22(pi x) + 670731958508293936017382857219900826336786972211564967490402385920 cos^24(pi x) + 158739742160178540752155560223077226784700533202745424062091100160 cos^26(pi x) + 24314410045079720869649671020139918147637225134690657796840488960 cos^28(pi x) + 2347087748065521071511703499707603367769044738784855456911196160 cos^30(pi x) + 137481519895147483899909250304563678740656653409335349818163200 cos^32(pi x) + 4634831472428221743360436942350842417567646672771037549035520 cos^34(pi x) + 83500528225741377932082331985772151122742062656532942684160 cos^36(pi x) + 723200677085843790570181802583449193623008071053486325760 cos^38(pi x) + 2577685003530163007598942241157043723218944703384780800 cos^40(pi x) + 2980726655910506882107036153576443267125619101532160 cos^42(pi x) + 762381941148409097691552364806115727725475921920 cos^44(pi x) + 22300201739891603615739057942144846722498560 cos^46(pi x) + 21312102965686845944808586578189352960 cos^48(pi x) + 39614081257131702603841798144 cos^50(pi x) + 17592186044416 cos^52(pi x)) /
sin^54(pi x) for a negative non-integer, the sine formed on d = x -
round(x), exact in long double, and the cosine as sin(pi (1/2 - |d|)),
exact at d = +-1/2 (the reflection depends on cos^2 and sin^54 alone,
so cos(pi d) and sin(pi d) stand in for cos(pi x) and sin(pi x)
exactly), so the pole distance beside a negative integer and the
phase at a large negative half-integer stay exact, rounded once at
the end, with the overflow beside a pole clamped at the exact
midpoint past DBL_MAX on both sides. Unlike the even orders there is
no root and no cancellation on the negative side: the reflection term
is positive and at least its half-integer value, about 1.540e86,
while psi53(1 - x) is at most psi53(1), about 4.275e69, so the
subtraction costs nothing relative. At a negative half-integer the
cosine is exactly zero and the value is that constant
1.5401890212116074e+86 minus psi53(1 - x), which in double is the
constant itself. Specials as the interpreter: psi(53, +-0) is +Inf,
psi(53, x) at a negative integer is +Inf, psi(53, Inf) is +0,
psi(53, -Inf) is +Inf, and a NaN input keeps its sign. Sweep:
200,000 seeded points (seed 86053, 20,000 in each regime) across
central positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole, large negative,
negative half-integer, near-zero and positive integer/half regimes,
the shipped helper extracted from aot.py and built with cc -O2 -lm;
20,000 of them (every tenth) checked against mpmath polygamma(53, x)
at 60 digits (the exact reflection identity with sin(pi d) and the
cosine formed as sin(pi (1/2 - |d|)) directly at 60 digits for
x < -100 and at negative half-integers, where mpmath's direct
polygamma is O(|x|) or worse -- cross-checked against the direct form
on 200 points in (-100, 0) to 6.08e-60 relative, the asymptotic
series at 60 digits for x > 1000, cross-checked against the direct
form on 200 points in (1000, 1e6) to 4.31e-61 relative, and the exact
recurrence shift for |x| < 0.01, cross-checked on 200 points to
1.55e-61 relative), 19,945 exact and the rest 1 ulp, none over; the
remaining 180,000 were not individually mpmath-checked. On the
18,006 checked points with x >= -2e6 the interpreter (scipy) differs
on 4,373, is over 1 ulp on 805 and at worst
869,758,035,424,949,597 ulp off (at x = 987496, its 0.0 against the
true 1.5714000221615037e-250); the other 1,994 checked points sit at
x < -2e6, where scipy's polygamma is O(|x|) and was not called:
measured on this machine scipy psi(53, -1000000.5) answers
1.5401890212116074e+86 in 0.077 s, at -10000000.5 in 0.898 s, at
-100000000.5 in 9.348 s, and gives no answer within a 12 s timeout
at -1000000000.5, so a large negative argument effectively hangs the
interpreter where the compiled form answers at once; that constant
is its answer at every negative half-integer and is correctly rounded
there, since psi53(1 - x) sits far under its ulp. One more
interpreter defect catalogued, not hidden: psi(53, 1+0i) answers
4.2748832840600255e+69+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707, step-711, step-715, step-719, step-723, step-727, step-731, step-735, step-739, step-743, step-747, step-751, step-755, step-759, step-763, step-767, step-771, step-775, step-779, step-783, step-787, step-791, step-795, step-799, step-803, step-807, step-811, step-815, step-819, step-823, step-827, step-831, step-835, step-839, step-843, step-848, step-852, step-856
guards' pins that psi(53, 2) stays with the interpreter are superseded
by this step (to move to psi(54, 2) at integration).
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
class TestAotPsi53_860(unittest.TestCase):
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
        # (mpmath polygamma(53, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # constant minus psi53(1 - x)), ulp=1
        # where the compiled form may sit 1 ulp
        # off.
        for src, want, ulp in (
                ("r=psi(53,1);",
                 4.2748832840600255e+69, 1),
                ("r=psi(53,2);",
                 2.373036925509473e+53, 1),
                ("r=psi(53,0.5);",
                 7.700945106058037e+85, 1),
                ("r=psi(53,-0.5);",
                 1.5401890212116074e+86, 1),
                ("r=psi(53,0.1);",
                 4.274883284060013e+123, 1),
                ("r=psi(53,-0.1);",
                 4.274883284060013e+123, 1),
                ("r=psi(53,3);",
                 7.351510549132091e+43, 1),
                ("r=psi(53,-1.5);",
                 1.5401890212116074e+86, 1),
                ("r=psi(53,-2.5);",
                 1.5401890212116074e+86, 1),
                ("r=psi(53,10);",
                 4299985372114965.5, 1),
                ("r=psi(53,16);",
                 42203.69597657366, 1),
                ("r=psi(53,15.5);",
                 233474.02287820977, 1),
                ("r=psi(53,20);",
                 0.25584856545194384, 1),
                ("r=psi(53,22);",
                 0.0015200601376053945, 1),
                ("r=psi(53,24);",
                 1.4154749225932467e-05, 1),
                ("r=psi(53,26);",
                 1.9220344345910325e-07, 1),
                ("r=psi(53,27);",
                 2.5339127912568208e-08, 1),
                ("r=psi(53,28);",
                 3.5980537637113003e-09, 1),
                ("r=psi(53,29);",
                 5.474165109824624e-10, 1),
                ("r=psi(53,100);",
                 1.0394649113747888e-38, 1),
                ("r=psi(53,0.001);",
                 4.274883284060021e+231, 1),
                ("r=psi(53,1e6);",
                 8.066031263182288e-251, 1),
                ("r=psi(53,-1000000.5);",
                 1.5401890212116074e+86, 1),
                ("r=psi(53,-1000000000.5);",
                 1.5401890212116074e+86, 1),
                ("r=psi(53,1e-7);",
                 math.inf, 0),
                ("r=psi(53,-1e-7);",
                 math.inf, 0),
                ("r=psi(53,123.456);",
                 1.4011804370135857e-43, 1),
                ("r=psi(53,-3.7);",
                 7.351509231824509e+97, 1),
                ("r=psi(53,0.25);",
                 1.3872789404017448e+102, 1),
                ("r=psi(53,-0.25);",
                 1.3872789404017448e+102, 1),
                ("r=psi(53,0);",
                 math.inf, 0),
                ("r=psi(53,-0);",
                 math.inf, 0),
                ("r=psi(53,-1);",
                 math.inf, 0),
                ("r=psi(53,-2);",
                 math.inf, 0),
                ("r=psi(53,5e-324);",
                 math.inf, 0),
                ("r=psi(53,-5e-324);",
                 math.inf, 0),
                ("r=psi(53,1e-60);",
                 math.inf, 0),
                ("r=psi(53,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(53,0/0);")
        self.check("r=psi(53,1/0);", 0.0)
        self.check("r=psi(53,-1/0);", math.inf)
        # The one-argument psi(53) is the
        # digamma, still compiled.
        self.check("r=psi(53);", 3.9608282857959165,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is the reflection constant
        # minus psi53(1 - x), which in double
        # is the constant itself; the
        # interpreter answers the same constant
        # but in O(|x|) time, catalogued in the
        # header.
        for src, want in (
                ("r=psi(53,-9.5);",
                 1.5401890212116074e+86),
                ("r=psi(53,-100.5);",
                 1.5401890212116074e+86),
                ("r=psi(53,-1000.5);",
                 1.5401890212116074e+86)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(53,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         1.5401890212116074e+86)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(53,a); r=b(2);",
                   2.373036925509473e+53, ulp=1)
        self.check("a=[0.5;1]; b=psi(53,a); r=b(2);",
                   4.2748832840600255e+69, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(53,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(53,a);"
                   " b=psi(53,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(53,a);"
                   " r=size(b,2);", 3.0)
        # The order-52 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(52, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(53,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(53,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(53,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(87,2);", path="interpreter")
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
        self.check("k=53; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(26+27,2);",
                   path="interpreter")
        self.check("r=psi(+53,2);",
                   path="interpreter")
        self.check("r=psi(53,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(53, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(53,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(4.2748832840600255e+69, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(53,1+0i);", "r")
        self.check("r=psi(53,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(53,'a');",
                    "r=psi();",
                    "r=psi(53,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(53+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(53,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi53-860-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(53,1)), disp(psi(53,2)),"
                " disp(psi(53,0.5)), disp(psi(53,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['4274883284060025484791254765342395718256495012315011061486797910441984',
                 '237303692550947299764139501816156698506036731759820800',
                 '77009451060580371904509969344284826438266577087281610396381917892510044904668325216256',
                 "Inf"])
            build_standalone(
                "a=[1 2]; b=psi(53,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '237303692550947299764139501816156698506036731759820800')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=18.11+mod(s,1793)/1000;"
                     " y=psi(53,x);",
                     "x=19.11+mod(s,179)/1000;"
                     " y=psi(53,x);",
                     "x=18.11+mod(s,179)/100;"
                     " y=psi(53,x);"):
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
               " s=s+psi(53,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi53-860-") as td:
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
        print(f"psi(53,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
