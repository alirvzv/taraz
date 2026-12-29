#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(51, x) polygamma (step 852). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 51 form is psi(51,
x) = 1551118753287382280224243016469303211063259720016986112000000000000
sum_{k>=0} 1 / (x + k)^52 for x > 0. The digamma psi (step 551), the trigamma psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the order-11 psi(11, x) (step 691), the order-12 psi(12, x) (step 695), the order-13 psi(13, x) (step 699), the order-14 psi(14, x) (step 703), the order-15 psi(15, x) (step 707), the order-16 psi(16, x) (step 711), the order-17 psi(17, x) (step 715), the order-18 psi(18, x) (step 719), the order-19 psi(19, x) (step 723), the order-20 psi(20, x) (step 727), the order-21 psi(21, x) (step 731), the order-22 psi(22, x) (step 735), the order-23 psi(23, x) (step 739), the order-24 psi(24, x) (step 743), the order-25 psi(25, x) (step 747), the order-26 psi(26, x) (step 751), the order-27 psi(27, x) (step 755), the order-28 psi(28, x) (step 759), the order-29 psi(29, x) (step 763), the order-30 psi(30, x) (step 767), the order-31 psi(31, x) (step 771), the order-32 psi(32, x) (step 775), the order-33 psi(33, x) (step 779), the order-34 psi(34, x) (step 783), the order-35 psi(35, x) (step 787), the order-36 psi(36, x) (step 791), the order-37 psi(37, x) (step 795), the order-38 psi(38, x) (step 799), the order-39 psi(39, x) (step 803), the order-40 psi(40, x) (step 807), the order-41 psi(41, x) (step 811), the order-42 psi(42, x) (step 815), the order-43 psi(43, x) (step 819), the order-44 psi(44, x) (step 823), the order-45 psi(45, x) (step 827), the order-46 psi(46, x) (step 831), the order-47 psi(47, x) (step 835), the order-48 psi(48, x) (step 839), the order-49 psi(49, x) (step 843), the order-50 psi(50, x) (step 848)
were already compiled, so this order is the next real scalar special
in the family; it was present in the interpreter as
scipy.special.polygamma(51, x) and absent from aot.py by grep. This
step adds no builtin and no ext file; the literal-order call psi(51,
x) compiles scalar, as taraz_psi51, and so does the assignment array
form b = psi(51, a) with an array variable as the second operand.
psi(0, x) through psi(50, x) keep their existing routes; psi(52, x)
and higher orders, a non-literal order (a variable or an expression
holding 51 included), a complex or logical operand, a string, a nested
array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and
errors; the one-argument psi(51) is the digamma and still compiles
through _CALL1. The value is the recurrence psi51(x) = psi51(x + 1) +
1551118753287382280224243016469303211063259720016986112000000000000 / x^52
up to x >= 27 and the Bernoulli asymptotic series through x^-255 in
long double for x > 0 (the derivative of the order-50 series, extended
three Bernoulli terms past it; coefficients verified with exact
integer and rational arithmetic against the Bernoulli form and that
derivative, the same derivative reconstructing the order-50 series and
reflection coefficients from the order-49 ones, and the order-49 ones
from the order-48 ones; the shift stays at the 27 of the order-50 form
rather than returning to the 26 of the order-47 through order-49 forms
because at x = 26 this series' remainder is about 3.04e-14 relative,
some 137 double ulps, where the order-50 remainder there was
1.33e-16 relative, and at 27 the remainder is about 1.31e-17
relative, some 0.059 double ulp), and the reflection psi51(x) =
-psi51(1 - x) + 256 pi^52 (767717558264343003573800315339804628779292208589176832 + 408796060490520814876335797285470247596567899548371910656 cos^2(pi x) + 32252469150937590049706272104318063575398716877964581011456 cos^4(pi x) + 898772855260485103056573792913131167472955597772169974644736 cos^6(pi x) + 11758977009630305591451167053240011198267953528330524920119296 cos^8(pi x) + 83188334149548926968464316349659951995672166699034144120242176 cos^10(pi x) + 345385757088258411608057197641985585720850391651577672736178176 cos^12(pi x) + 885547190405571204529223192429056811751260855778412964532453376 cos^14(pi x) + 1447879692042094602352249819746777159884552642753865415347142656 cos^16(pi x) + 1539000359518352127413788593608086940895395380093124347550498816 cos^18(pi x) + 1073659763409345045335185006627501343343813563451014962663653376 cos^20(pi x) + 492242360549437240502600237894245603612014737501228328378433536 cos^22(pi x) + 147363859935028579434049793118606402705754356288323994974683136 cos^24(pi x) + 28395619855476671951833749056397986528926957740060613978095616 cos^26(pi x) + 3440131716646155535368070459577627416697841672503616419659776 cos^28(pi x) + 253130411808465687179223360432572198511350759499463179370496 cos^30(pi x) + 10769195485752610599217503693975557901385252625529255755776 cos^32(pi x) + 247074810413128741383662046894896331259715891598276427776 cos^34(pi x) + 2766092449189565445109669308178621478823654417137401856 cos^36(pi x) + 13040551132720179117950817698612489937967497468706816 cos^38(pi x) + 20650055228173025635394913796975420344902684246016 cos^40(pi x) + 7621031922112376391709009626918219789532921856 cos^42(pi x) + 348434639657008621750433636955695670624256 cos^44(pi x) + 592002826871135775461221831997915136 cos^46(pi x) + 2475880078570648399612215296 cos^48(pi x) + 4398046511104 cos^50(pi x)) /
sin^52(pi x) for a negative non-integer, the sine formed on d = x -
round(x), exact in long double, and the cosine as sin(pi (1/2 - |d|)),
exact at d = +-1/2 (the reflection depends on cos^2 and sin^52 alone,
so cos(pi d) and sin(pi d) stand in for cos(pi x) and sin(pi x)
exactly), so the pole distance beside a negative integer and the phase
at a large negative half-integer stay exact, rounded once at the end,
with the overflow beside a pole clamped at the exact midpoint past
DBL_MAX on both sides. Unlike the even orders there is no root and no
cancellation on the negative side: the reflection term is positive and
at least its half-integer value, about 1.397e82, while psi51(1 - x)
is at most psi51(1), about 1.551e66, so the subtraction costs nothing
relative. At a negative half-integer the cosine is exactly zero and
the value is that constant 1.3971235678624885e+82 minus psi51(1 - x),
which in double is the constant itself. Specials as the interpreter:
psi(51, +-0) is +Inf, psi(51, x) at a negative integer is +Inf,
psi(51, Inf) is +0, psi(51, -Inf) is +Inf, and a NaN input keeps its
sign. Sweep: 200,000 seeded points (seed 85251, 20,000 in each regime)
across central positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole, large negative,
negative half-integer, near-zero and positive integer/half regimes,
the shipped helper extracted from aot.py and built with cc -O2 -lm;
20,000 of them (every tenth) checked against mpmath polygamma(51, x)
at 60 digits (the exact reflection identity with sin(pi d) and the
cosine formed as sin(pi (1/2 - |d|)) directly at 60 digits for x <
-100 and at negative half-integers, where mpmath's direct polygamma is
O(|x|) or worse and inaccurate at negative half-integers --
cross-checked against the direct form on 200 points in (-100, 0) to
5.58e-60 relative, the asymptotic series at 60 digits for x > 1000,
cross-checked against the direct form on 200 points in (1000, 1e6) to
3.09e-61 relative, and the exact recurrence shift for |x| < 0.01,
cross-checked on 200 points to 1.51e-61 relative), 19,939 exact and
the rest 1 ulp, none over; the remaining 180,000 were not individually
mpmath-checked. On the 17,484 checked points with x >= -2e6 the
interpreter (scipy) differs on 6,546, is over 1 ulp on 1,053 and at
worst 726,670,442,636,850,525 ulp off (at x = 2237665.919110689, its
0.0 against the true 4.4007044796251896e-260); the other 2,516 checked
points sit at x < -2e6, where scipy's polygamma is O(|x|) and was not
called: measured on this machine scipy psi(51, -1000000.5) answers
1.3971235678624887e+82 in 0.039 s, at -10000000.5 in 0.862 s, at
-100000000.5 in 8.868 s, and gives no answer within a 12 s timeout at
-1000000000.5, so a large negative argument effectively hangs the
interpreter where the compiled form answers at once; that constant is
its answer at every negative half-integer, 1 ulp above the true
constant 1.3971235678624885e+82 (the value there is that constant
minus psi51(1 - x), negligible beside it in double). One more
interpreter defect catalogued, not hidden: psi(51, 1+0i) answers
1.5511187532873826e+66+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707, step-711, step-715, step-719, step-723, step-727, step-731, step-735, step-739, step-743, step-747, step-751, step-755, step-759, step-763, step-767, step-771, step-775, step-779, step-783, step-787, step-791, step-795, step-799, step-803, step-807, step-811, step-815, step-819, step-823, step-827, step-831, step-835, step-839, step-843, step-848
guards' pins that psi(51, 2) stays with the interpreter are superseded
by this step (moved to psi(52, 2)).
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
class TestAotPsi51_852(unittest.TestCase):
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
        # (mpmath polygamma(51, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # constant minus psi51(1 - x), where
        # mpmath's direct form is inaccurate),
        # ulp=1 where the compiled form may
        # sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(51,1);",
                 1.5511187532873826e+66, 1),
                ("r=psi(51,2);",
                 3.4441755100557505e+50, 1),
                ("r=psi(51,0.5);",
                 6.985617839312443e+81, 1),
                ("r=psi(51,-0.5);",
                 1.3971235678624885e+82, 1),
                ("r=psi(51,0.1);",
                 1.5511187532873778e+118, 1),
                ("r=psi(51,-0.1);",
                 1.5511187532873778e+118, 1),
                ("r=psi(51,3);",
                 2.400711326684066e+41, 1),
                ("r=psi(51,-1.5);",
                 1.3971235678624885e+82, 1),
                ("r=psi(51,-2.5);",
                 1.3971235678624885e+82, 1),
                ("r=psi(51,10);",
                 156215907088843.22, 1),
                ("r=psi(51,16);",
                 3940.5209074437967, 1),
                ("r=psi(51,15.5);",
                 20450.53752548697, 1),
                ("r=psi(51,20);",
                 0.037435469444428375, 1),
                ("r=psi(51,22);",
                 0.00026949721944705064, 1),
                ("r=psi(51,24);",
                 2.99053375532598e-06, 1),
                ("r=psi(51,26);",
                 4.771697782803273e-08, 1),
                ("r=psi(51,27);",
                 6.787994769448658e-09, 1),
                ("r=psi(51,100);",
                 3.8838655584698355e-38, 1),
                ("r=psi(51,0.001);",
                 1.5511187532873805e+222, 1),
                ("r=psi(51,1e6);",
                 3.0414868767811537e-242, 1),
                ("r=psi(51,-1000000.5);",
                 1.3971235678624885e+82, 1),
                ("r=psi(51,-1000000000.5);",
                 1.3971235678624885e+82, 1),
                ("r=psi(51,1e-7);",
                 math.inf, 0),
                ("r=psi(51,-1e-7);",
                 math.inf, 0),
                ("r=psi(51,123.456);",
                 7.992275439160514e-43, 1),
                ("r=psi(51,-3.7);",
                 2.400710561916564e+93, 1),
                ("r=psi(51,0.25);",
                 3.1460425898080207e+97, 1),
                ("r=psi(51,-0.25);",
                 3.1460425898080207e+97, 1),
                ("r=psi(51,0);",
                 math.inf, 0),
                ("r=psi(51,-0);",
                 math.inf, 0),
                ("r=psi(51,-1);",
                 math.inf, 0),
                ("r=psi(51,-2);",
                 math.inf, 0),
                ("r=psi(51,5e-324);",
                 math.inf, 0),
                ("r=psi(51,-5e-324);",
                 math.inf, 0),
                ("r=psi(51,1e-60);",
                 math.inf, 0),
                ("r=psi(51,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(51,0/0);")
        self.check("r=psi(51,1/0);", 0.0)
        self.check("r=psi(51,-1/0);", math.inf)
        # The one-argument psi(51) is the
        # digamma, still compiled.
        self.check("r=psi(51);", 3.921989673427892,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is the reflection constant
        # minus psi51(1 - x), the constant
        # itself in double; the interpreter
        # answers a constant 1 ulp above it at
        # each of these but in O(|x|) time,
        # catalogued in the header.
        for src in ("r=psi(51,-9.5);",
                    "r=psi(51,-100.5);",
                    "r=psi(51,-1000.5);"):
            self.check(src, 1.3971235678624885e+82,
                       ulp=1)
        interp = float(run_source(
            "r=psi(51,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         1.3971235678624887e+82)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(51,a); r=b(2);",
                   3.4441755100557505e+50, ulp=1)
        self.check("a=[0.5;1]; b=psi(51,a); r=b(2);",
                   1.5511187532873826e+66, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(51,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # positive results feed the second,
        # so agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(51,a);"
                   " b=psi(51,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(51,a);"
                   " r=size(b,2);", 3.0)
        # The order-50 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(50, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(51,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(51,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(51,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=51; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(25+26,2);",
                   path="interpreter")
        self.check("r=psi(+51,2);",
                   path="interpreter")
        self.check("r=psi(51,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(51, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(51,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(1.5511187532873826e+66, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(51,1+0i);", "r")
        self.check("r=psi(51,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(51,'a');",
                    "r=psi();",
                    "r=psi(51,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(51+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(51,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi51-852-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(51,1)), disp(psi(51,2)),"
                " disp(psi(51,0.5)), disp(psi(51,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['1551118753287382563615173739396964425466663467221499649818533822464',
                 '344417551005575047972204617556710083713565460529152',
                 '6985617839312442745924895617662544434527109684964052394933549866009142059039981568',
                 "Inf"])
            build_standalone(
                "a=[1 2]; b=psi(51,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '344417551005575047972204617556710083713565460529152')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=18.11+mod(s,1793)/1000;"
                     " y=psi(51,x);",
                     "x=19.11+mod(s,179)/1000;"
                     " y=psi(51,x);",
                     "x=18.11+mod(s,179)/100;"
                     " y=psi(51,x);"):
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
               " s=s+psi(51,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi51-852-") as td:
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
        print(f"psi(51,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
