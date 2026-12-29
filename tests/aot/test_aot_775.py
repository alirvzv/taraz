#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(32, x) polygamma (step 775). MathWorks'
psi(k, x) is the polygamma function of order k,
elementwise; the k = 32 form is psi(32, x) =
-263130836933693530167218012160000000 sum_{k>=0} 1 /
(x + k)^33 for x > 0. The digamma psi (step 551), the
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
(step 763), the order-30 psi(30, x) (step 767) and the
order-31 psi(31, x) (step 771) were already compiled,
so this order is the next real scalar special in the
family; it was present in the interpreter as
scipy.special.polygamma(32, x) and absent from aot.py
by grep. This step adds no builtin and no ext file; the
literal-order call psi(32, x) compiles scalar, as
taraz_psi32, and so does the assignment array form b =
psi(32, a) with an array variable as the second operand.
psi(0, x) through psi(31, x) keep their existing routes;
psi(33, x) and higher orders, a non-literal order (a
variable or an expression holding 32 included), a
complex or logical operand, a string, a nested array
expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact
answers and errors; the one-argument psi(32) is the
digamma and still compiles through _CALL1. The value is
the recurrence psi32(x) = psi32(x + 1) -
263130836933693530167218012160000000 / x^33 up to
x >= 20 and the Bernoulli asymptotic series through
x^-122 in long double for x > 0 (the derivative of the
order-31 series, extended three Bernoulli terms past
it; the shift goes to 20 rather than the earlier
orders' 16 because at x = 16 this series' remainder is
about 7.8e-14 relative, some 352 double ulps, where the
order-29 remainder there was under 1 ulp), and the
reflection psi32(x) = psi32(1 - x) - 256 pi^33
cos(pi x) (14567998842658318637099646976 +
933053215160336511786584899584 cos^2(pi x) +
14695471686896873015384393908224 cos^4(pi x) +
88557895607622442556957868949504 cos^6(pi x) +
244165629983882070915627733745664 cos^8(pi x) +
335463474985738208550035134611456 cos^10(pi x) +
238308884067966123881242487160832 cos^12(pi x) +
87845170941173673582693137252352 cos^14(pi x) +
16365284956811789561452132564992 cos^16(pi x) +
1449916138708347173999394947072 cos^18(pi x) +
54751802759671449977314344960 cos^20(pi x) +
727982426864497738943299584 cos^22(pi x) +
2403279906555778694119424 cos^24(pi x) +
971376637185311637504 cos^26(pi x) + 9007199120523264
cos^28(pi x) + 8388608 cos^30(pi x)) / sin^33(pi x) for
a negative non-integer, the sine formed on d = x -
round(x), exact in long double, and the cosine as sin(pi
(1/2 - |d|)), exact at d = +-1/2 (the (-1)^round(x)
signs of cos(pi x) and sin^33(pi x) cancel in the
quotient, so cos(pi d) and sin(pi d) stand in for
cos(pi x) and sin(pi x) exactly), so the pole distance
beside a negative integer and the phase at a large
negative half-integer stay exact, rounded once at the
end, with the overflow beside a pole clamped at the
exact midpoint past DBL_MAX on both sides. The
reflection's two terms cancel at the one root in each
negative interval; there psi32(1 - x) is at most
|psi32(1)|, about 2.631e35, in magnitude (and under
|psi32(2)| past the first interval), so the
cancellation's absolute floor is a few long-double ulps
of that and no relative claim stands at the root
itself. Specials as the interpreter: psi(32, +-0) is
-Inf, psi(32, x) at a negative integer is -Inf,
psi(32, Inf) is -0, psi(32, -Inf) is -Inf, and a NaN
input keeps its sign. Sweep: 200,000 seeded points
(seed 77532, 20,000 in each regime) across central
positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole,
large negative, negative half-integer, near-zero and
positive integer/half regimes, the shipped helper
extracted from aot.py and built with cc -O2 -lm; 20,000
of them (every tenth) checked against mpmath
polygamma(32, x) at 60 digits (the exact reflection
identity with sin(pi d) and the cosine formed as sin(pi
(1/2 - |d|)) directly at 60 digits for x < -100 and at
negative half-integers, where mpmath's direct
polygamma is O(|x|) or worse -- at x = -1000000000.5
the step-747 catalogue gave it no answer within 120 s,
and here its direct form already answers the same wrong
-3.2126026570171143e-22 at both -100.5 and -1000.5
against the true -5.954796052802937e-31 and
-7.963650993918932e-63 -- cross-checked against the
direct form on 200 points in (-100, 0) to 4.92e-60
relative, the asymptotic series at 60 digits for
x > 1000, cross-checked against the direct form on 200
points in (1000, 1e6) to 2.90e-61 relative, and the
exact recurrence shift for |x| < 0.01, cross-checked on
200 points to 1.55e-61 relative), 19,938 exact and the
rest 1 ulp, none over; the remaining 180,000 were not
individually mpmath-checked. On the 17,929 checked
points with x >= -2e6 the interpreter (scipy) differs
on 8,196, is over 1 ulp on 2,483 and at worst
9,981,015,240,547,686,621 ulp off (at x = -1.5, its
constant 9.528894105502895e+28 against the true
-1.9415921266113626e+22); the other 2,071 checked
points sit at x < -2e6, where scipy's polygamma is
O(|x|) and was not called: measured on this machine
scipy psi(32, -1000000.5) answers
9.528894105502895e+28 in 0.025 s, at -10000000.5 in
0.484 s and at -100000000.5 in 4.227 s, and gives no
answer within a 12 s timeout at -1000000000.5, so a
large negative argument effectively hangs the
interpreter where the compiled form answers at once;
that constant is itself the answer at every negative
half-integer from -1.5 on, and there it is wrong at
every one of them, the true values falling from
-1.9415921266113626e+22 at -1.5 through
-55.38698921039978 at -9.5 to -7.963650993918932e-63
at -1000.5. One more interpreter defect catalogued,
not hidden: psi(32, 1+0i) answers
-2.6313083696432603e+35+0j as an object-array complex,
so run_aot's interpreter fallback float() raises
TypeError on that form (the compiled form never sees a
complex operand). The interpreter's behaviour is
unchanged. The step-707, step-711, step-715, step-719,
step-723, step-727, step-731, step-735, step-739,
step-743, step-747, step-751, step-755, step-759,
step-763, step-767 and step-771 guards' pins that
psi(32, 2) stays with the interpreter are superseded by
this step.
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
class TestAotPsi32_775(unittest.TestCase):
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
        # (mpmath polygamma(32, x) at 60 digits
        # on the exact double arguments),
        # ulp=1 where the compiled form may
        # sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(32,1);",
                 -2.6313083696432603e+35, 1),
                ("r=psi(32,2);",
                 -3.063250840148272e+25, 1),
                ("r=psi(32,0.5);",
                 -2.2602766783986458e+45, 1),
                ("r=psi(32,-0.5);",
                 -4.0659330102126026e+29, 1),
                ("r=psi(32,0.1);",
                 -2.6313083693369305e+68, 1),
                ("r=psi(32,-0.1);",
                 2.6313083693369305e+68, 1),
                ("r=psi(32,3);",
                 -4.7337256084389724e+19, 1),
                ("r=psi(32,-1.5);",
                 -1.9415921266113626e+22, 1),
                ("r=psi(32,-2.5);",
                 -2.9243884624511e+17, 1),
                ("r=psi(32,10);",
                 -275.1520285470759, 1),
                ("r=psi(32,16);",
                 -5.606236141179788e-05, 1),
                ("r=psi(32,15.5);",
                 -0.0001582997098769101, 1),
                ("r=psi(32,100);",
                 -9.610710756530362e-31, 1),
                ("r=psi(32,0.001);",
                 -2.6313083693369337e+134, 1),
                ("r=psi(32,1e6);",
                 -8.222970220319999e-159, 1),
                ("r=psi(32,-1000000.5);",
                 -8.222575527320806e-159, 1),
                ("r=psi(32,-1000000000.5);",
                 -8.22283839104709e-255, 1),
                ("r=psi(32,1e-8);",
                 -2.6313083693369334e+299, 1),
                ("r=psi(32,-1e-8);",
                 2.6313083693369334e+299, 1),
                ("r=psi(32,123.456);",
                 -1.1009500525617871e-33, 1),
                ("r=psi(32,-3.7);",
                 -4.7333687730721967e+52, 1),
                ("r=psi(32,0.25);",
                 -1.941562882726738e+55, 1),
                ("r=psi(32,-0.25);",
                 1.9415628827267378e+55, 1),
                ("r=psi(32,0);",
                 -math.inf, 0),
                ("r=psi(32,-0);",
                 -math.inf, 0),
                ("r=psi(32,-1);",
                 -math.inf, 0),
                ("r=psi(32,-2);",
                 -math.inf, 0),
                ("r=psi(32,5e-324);",
                 -math.inf, 0),
                ("r=psi(32,-5e-324);",
                 math.inf, 0),
                ("r=psi(32,1e-60);",
                 -math.inf, 0),
                ("r=psi(32,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(32,0/0);")
        self.check("r=psi(32,1/0);", -0.0)
        self.check("r=psi(32,-1/0);", -math.inf)
        # The one-argument psi(32) is the
        # digamma, still compiled.
        self.check("r=psi(32);", 3.4500295305349873,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the
        # reflection's cosine is exact zero,
        # so the value is psi32(1 - x) itself,
        # falling away to nothing; the
        # interpreter answers the constant
        # 9.528894105502895e+28 at each of
        # these but in O(|x|) time, catalogued
        # in the header.
        for src, want in (
                ("r=psi(32,-9.5);",
                 -55.38698921039978),
                ("r=psi(32,-100.5);",
                 -5.954796052802937e-31),
                ("r=psi(32,-1000.5);",
                 -7.963650993918932e-63)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(32,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp, 9.528894105502895e+28)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(32,a); r=b(2);",
                   -3.063250840148272e+25, ulp=1)
        self.check("a=[0.5;1]; b=psi(32,a); r=b(2);",
                   -2.6313083696432603e+35, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(32,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # positive results feed the second,
        # so agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(32,a);"
                   " b=psi(32,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(32,a);"
                   " r=size(b,2);", 3.0)
        # The order-31, order-30, order-29,
        # order-28, order-27, order-26,
        # order-25, order-24, order-23,
        # order-22, order-21, order-20,
        # order-19, order-18, order-17,
        # order-16, order-15, order-14,
        # order-13, order-12, order-11,
        # order-10, order-9, order-8, order-7,
        # order-6, order-5, order-4, order-3,
        # order-2, trigamma and digamma array
        # forms still compile.
        for order in (31, 30, 29, 28, 27, 26, 25, 24,
                      23, 22, 21, 20, 19, 18, 17,
                      16, 15, 14, 13, 12, 11, 10,
                      9, 8, 7, 6, 5, 4, 3, 2, 1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(32,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(32,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(32,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(87,2);", path="interpreter")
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
        self.check("k=32; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(16+16,2);",
                   path="interpreter")
        self.check("r=psi(+32,2);",
                   path="interpreter")
        self.check("r=psi(32,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(32, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(32,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-2.6313083696432603e+35, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(32,1+0i);", "r")
        self.check("r=psi(32,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(32,'a');",
                    "r=psi();",
                    "r=psi(32,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(32+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(32,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi32-775-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(32,1)), disp(psi(32,2)),"
                " disp(psi(32,0.5)), disp(psi(32,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ["-263130836964326033401201809464229888",
                 "-30632508401482721065435136",
                 "-2260276678398645792412656461818205378770370560",
                 "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(32,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             "-30632508401482721065435136")

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=10.11+mod(s,1793)/1000;"
                     " y=psi(32,x);",
                     "x=12.11+mod(s,179)/1000;"
                     " y=psi(32,x);",
                     "x=14.11+mod(s,1793)/100;"
                     " y=psi(32,x);"):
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
               " s=s+psi(32,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi32-775-") as td:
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
        print(f"psi(32,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
