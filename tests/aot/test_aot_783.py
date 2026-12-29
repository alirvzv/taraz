#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(34, x) polygamma (step 783). MathWorks'
psi(k, x) is the polygamma function of order k,
elementwise; the k = 34 form is psi(34, x) =
-295232799039604140847618609643520000000 sum_{k>=0} 1 /
(x + k)^35 for x > 0. The digamma psi (step 551), the
trigamma psi(1, x) (step 651), the order-2 psi(2, x)
(step 655), the order-3 psi(3, x) (step 659), the
order-4 psi(4, x) (step 663), the order-5 psi(5, x)
(step 667), the order-6 psi(6, x) (step 671), the
order-7 psi(7, x) (step 675), the order-8 psi(8, x)
(step 679), the order-9 psi(9, x) (step 683), the
order-10 psi(10, x) (step 687), the order-11 psi(11, x)
(step 691), the order-12 psi(12, x) (step 695), the
order-13 psi(13, x) (step 699), the order-14 psi(14, x)
(step 703), the order-15 psi(15, x) (step 707), the
order-16 psi(16, x) (step 711), the order-17 psi(17, x)
(step 715), the order-18 psi(18, x) (step 719), the
order-19 psi(19, x) (step 723), the order-20 psi(20, x)
(step 727), the order-21 psi(21, x) (step 731), the
order-22 psi(22, x) (step 735), the order-23 psi(23, x)
(step 739), the order-24 psi(24, x) (step 743), the
order-25 psi(25, x) (step 747), the order-26 psi(26, x)
(step 751), the order-27 psi(27, x) (step 755), the
order-28 psi(28, x) (step 759), the order-29 psi(29, x)
(step 763), the order-30 psi(30, x) (step 767), the
order-31 psi(31, x) (step 771), the order-32 psi(32, x)
(step 775) and the order-33 psi(33, x) (step 779) were
already compiled, so this order is the next real
scalar special in the family; it was present in the
interpreter as scipy.special.polygamma(34, x) and
absent from aot.py by grep. This step adds no builtin
and no ext file; the literal-order call psi(34, x)
compiles scalar, as taraz_psi34, and so does the
assignment array form b = psi(34, a) with an array
variable as the second operand. psi(0, x) through
psi(33, x) keep their existing routes; psi(35, x) and
higher orders, a non-literal order (a variable or an
expression holding 34 included), a complex or logical
operand, a string, a nested array expression, a
literal array, a wrong arity and a second requested
output stay with the interpreter and its exact answers
and errors; the one-argument psi(34) is the digamma
and still compiles through _CALL1. The value is the
recurrence psi34(x) = psi34(x + 1) -
295232799039604140847618609643520000000 / x^35 up to
x >= 20 and the Bernoulli asymptotic series through
x^-136 in long double for x > 0 (the derivative of
the order-33 series, extended three Bernoulli terms
past it; the shift goes to 20 rather than the earlier
orders' 16 because at x = 16 this series' remainder
is about 9.6e-12 relative, some 43,269 double ulps,
where the order-29 remainder there was under 1 ulp,
and at 20 the remainder is about 1.2e-21 relative),
and the reflection psi34(x) = psi34(1 - x) - 256
pi^35 cos(pi x) (7025983177542534297155274801152 +
510366559027452265137980254978048 cos^2(pi x) +
9232339505597651066892394168320000 cos^4(pi x) +
64878564986846124342997540709335040 cos^6(pi x) +
212500628291544075723014930012569600 cos^8(pi x) +
354940303577788562287293953709441024 cos^10(pi x) +
315694636173212590507365811707969536 cos^12(pi x) +
151427871648849376379835539626393600 cos^14(pi x) +
38678685968724727973802936285265920 cos^16(pi x) +
5059259731108554886337864610611200 cos^18(pi x) +
315103428234726151047128123703296 cos^20(pi x) +
8261340497598703097244479913984 cos^22(pi x) +
73899626790051624625006182400 cos^24(pi x) +
154182929962094681957335040 cos^26(pi x) +
34972207055220454195200 cos^28(pi x) +
144115187505430528 cos^30(pi x) + 33554432
cos^32(pi x)) / sin^35(pi x) for a negative
non-integer, the sine formed on d = x - round(x),
exact in long double, and the cosine as sin(pi
(1/2 - |d|)), exact at d = +-1/2 (the (-1)^round(x)
signs of cos(pi x) and sin^35(pi x) cancel in the
quotient, so cos(pi d) and sin(pi d) stand in for
cos(pi x) and sin(pi x) exactly), so the pole distance
beside a negative integer and the phase at a large
negative half-integer stay exact, rounded once at the
end, with the overflow beside a pole clamped at the
exact midpoint past DBL_MAX on both sides. The
reflection's two terms cancel at the one root in each
negative interval; there psi34(1 - x) is at most
|psi34(1)|, about 2.952e38, in magnitude (and under
|psi34(2)| past the first interval), so the
cancellation's absolute floor is a few long-double
ulps of that and no relative claim stands at the root
itself. Specials as the interpreter: psi(34, +-0) is
-Inf, psi(34, x) at a negative integer is -Inf,
psi(34, Inf) is -0, psi(34, -Inf) is -Inf, and a NaN
input keeps its sign. Sweep: 200,000 seeded points
(seed 78334, 20,000 in each regime) across central
positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole,
large negative, negative half-integer, near-zero and
positive integer/half regimes, the shipped helper
extracted from aot.py and built with cc -O2 -lm;
20,000 of them (every tenth) checked against mpmath
polygamma(34, x) at 60 digits (the exact reflection
identity with sin(pi d) and the cosine formed as
sin(pi (1/2 - |d|)) directly at 60 digits for
x < -100 and at negative half-integers, where
mpmath's direct polygamma is O(|x|) or worse and
already answers the same wrong
-1.4192077312926933e-19 at both -100.5 and -1000.5
against the true -6.160996079493409e-32 and
-8.392774648871937e-66 -- cross-checked against the
direct form on 200 points in (-100, 0) to 3.76e-60
relative, the asymptotic series at 60 digits for
x > 1000, cross-checked against the direct form on
200 points in (1000, 1e6) to 4.41e-61 relative, and
the exact recurrence shift for |x| < 0.01,
cross-checked on 200 points to 1.51e-61 relative),
19,918 exact and the rest 1 ulp, none over; the
remaining 180,000 were not individually
mpmath-checked. On the 17,636 checked points with
x >= -2e6 the interpreter (scipy) differs on 13,077,
is over 1 ulp on 5,719 and at worst
3,131,636,003,081,459,941 ulp off (at
x = -1964377.5, its constant
-2.0275451991271625e+32 against the true
-9.311798979294482e-178); the other 2,364 checked
points sit at x < -2e6, where scipy's polygamma is
O(|x|) and was not called: measured on this machine
scipy psi(34, -1000000.5) answers
-2.0275451991271625e+32 in 0.025 s, at -10000000.5
in 0.268 s and at -100000000.5 in 2.684 s, and gives
no answer within a 12 s timeout at -1000000000.5, so
a large negative argument effectively hangs the
interpreter where the compiled form answers at once;
that constant is itself the answer at every negative
half-integer from -1.5 on, and there it is wrong at
every one of them, the true values falling from
-3.485520469430218e+24 at -1.5 through
-558.683056352627 at -9.5 to -8.392774648871937e-66
at -1000.5. One more interpreter defect catalogued,
not hidden: psi(34, 1+0i) answers
-2.9523279904819656e+38+0j as an object-array
complex, so run_aot's interpreter fallback float()
raises TypeError on that form (the compiled form
never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707, step-711,
step-715, step-719, step-723, step-727, step-731,
step-735, step-739, step-743, step-747, step-751,
step-755, step-759, step-763, step-767, step-771,
step-775 and step-779 guards' pins that psi(34, 2)
stays with the interpreter are superseded by this
step.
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
class TestAotPsi34_783(unittest.TestCase):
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
        # (mpmath polygamma(34, x) at 60 digits
        # on the exact double arguments),
        # ulp=1 where the compiled form may
        # sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(34,1);",
                 -2.9523279904819656e+38, 1),
                ("r=psi(34,2);",
                 -8.592411229698816e+27, 1),
                ("r=psi(34,0.5);",
                 -1.014412173265312e+49, 1),
                ("r=psi(34,-0.5);",
                 -2.027545199127162e+32, 1),
                ("r=psi(34,0.1);",
                 -2.952327990396036e+73, 1),
                ("r=psi(34,-0.1);",
                 2.952327990396036e+73, 1),
                ("r=psi(34,3);",
                 -5.901183243955773e+21, 1),
                ("r=psi(34,-1.5);",
                 -3.485520469430218e+24, 1),
                ("r=psi(34,-2.5);",
                 -2.678235917779069e+19, 1),
                ("r=psi(34,10);",
                 -3062.7106605740923, 1),
                ("r=psi(34,16);",
                 -0.00024125223161210782, 1),
                ("r=psi(34,15.5);",
                 -0.000726428085773624, 1),
                ("r=psi(34,100);",
                 -1.0245400688939182e-31, 1),
                ("r=psi(34,0.001);",
                 -2.952327990396039e+143, 1),
                ("r=psi(34,1e6);",
                 -8.683465236072501e-168, 1),
                ("r=psi(34,-1000000.5);",
                 -8.683022390748826e-168, 1),
                ("r=psi(34,-1000000000.5);",
                 -8.683317323579093e-270, 1),
                ("r=psi(34,2e-8);",
                 -8.592405328515566e+307, 1),
                ("r=psi(34,-2e-8);",
                 8.592405328515566e+307, 1),
                ("r=psi(34,123.456);",
                 -7.687266778976597e-35, 1),
                ("r=psi(34,-3.7);",
                 -5.900933070433476e+56, 1),
                ("r=psi(34,0.25);",
                 -3.4854936870710406e+59, 1),
                ("r=psi(34,-0.25);",
                 3.48549368707104e+59, 1),
                ("r=psi(34,0);",
                 -math.inf, 0),
                ("r=psi(34,-0);",
                 -math.inf, 0),
                ("r=psi(34,-1);",
                 -math.inf, 0),
                ("r=psi(34,-2);",
                 -math.inf, 0),
                ("r=psi(34,5e-324);",
                 -math.inf, 0),
                ("r=psi(34,-5e-324);",
                 math.inf, 0),
                ("r=psi(34,1e-60);",
                 -math.inf, 0),
                ("r=psi(34,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(34,0/0);")
        self.check("r=psi(34,1/0);", -0.0)
        self.check("r=psi(34,-1/0);", -math.inf)
        # The one-argument psi(34) is the
        # digamma, still compiled.
        self.check("r=psi(34);", 3.5115825608380176,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the
        # reflection's cosine is exact zero,
        # so the value is psi34(1 - x) itself,
        # falling away to nothing; the
        # interpreter answers the constant
        # -2.0275451991271625e+32 at each of
        # these but in O(|x|) time, catalogued
        # in the header.
        for src, want in (
                ("r=psi(34,-9.5);",
                 -558.683056352627),
                ("r=psi(34,-100.5);",
                 -6.160996079493409e-32),
                ("r=psi(34,-1000.5);",
                 -8.392774648871937e-66)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(34,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -2.0275451991271625e+32)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(34,a); r=b(2);",
                   -8.592411229698816e+27, ulp=1)
        self.check("a=[0.5;1]; b=psi(34,a); r=b(2);",
                   -2.9523279904819656e+38, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(34,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # positive results feed the second,
        # so agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(34,a);"
                   " b=psi(34,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(34,a);"
                   " r=size(b,2);", 3.0)
        # The order-33, order-32, order-31,
        # order-30, order-29, order-28,
        # order-27, order-26, order-25,
        # order-24, order-23, order-22,
        # order-21, order-20, order-19,
        # order-18, order-17, order-16,
        # order-15, order-14, order-13,
        # order-12, order-11, order-10, order-9,
        # order-8, order-7, order-6, order-5,
        # order-4, order-3, order-2, trigamma
        # and digamma array forms still compile.
        for order in (33, 32, 31, 30, 29, 28, 27, 26,
                      25, 24, 23, 22, 21, 20, 19,
                      18, 17, 16, 15, 14, 13, 12,
                      11, 10, 9, 8, 7, 6, 5, 4, 3,
                      2, 1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(34,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(34,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(34,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=34; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(17+17,2);",
                   path="interpreter")
        self.check("r=psi(+34,2);",
                   path="interpreter")
        self.check("r=psi(34,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(34, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(34,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-2.9523279904819656e+38, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(34,1+0i);", "r")
        self.check("r=psi(34,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(34,'a');",
                    "r=psi();",
                    "r=psi(34,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(34+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(34,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi34-783-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(34,1)), disp(psi(34,2)),"
                " disp(psi(34,0.5)), disp(psi(34,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ["-295232799048196559818060647865224527872",
                 "-8592411229698815726016528384",
                 "-10144121732653120516284149876554355614602871439360",
                 "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(34,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             "-8592411229698815726016528384")

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=10.11+mod(s,1793)/1000;"
                     " y=psi(34,x);",
                     "x=12.11+mod(s,179)/1000;"
                     " y=psi(34,x);",
                     "x=14.11+mod(s,1793)/100;"
                     " y=psi(34,x);"):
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
               " s=s+psi(34,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi34-783-") as td:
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
        print(f"psi(34,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
