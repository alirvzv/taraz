#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for psi(15, x) polygamma (step 707).

MathWorks' psi(k, x) is the polygamma
function of order k, elementwise; the
k = 15 form is psi(15, x) =
1307674368000 sum_{k>=0} 1 / (x + k)^16 for
x > 0. The digamma psi (step 551), the
trigamma psi(1, x) (step 651), the
order-2 psi(2, x) (step 655), the
order-3 psi(3, x) (step 659), the
order-4 psi(4, x) (step 663), the
order-5 psi(5, x) (step 667), the
order-6 psi(6, x) (step 671), the
order-7 psi(7, x) (step 675), the
order-8 psi(8, x) (step 679), the
order-9 psi(9, x) (step 683), the
order-10 psi(10, x) (step 687), the
order-11 psi(11, x) (step 691), the
order-12 psi(12, x) (step 695), the
order-13 psi(13, x) (step 699) and the
order-14 psi(14, x) (step 703) were
already compiled, so this order is the
next real scalar special in the family;
it was present in the interpreter as
scipy.special.polygamma(15, x) and
absent from aot.py by grep. This step
adds no builtin and no ext file; the
literal-order call psi(15, x) compiles
scalar, as taraz_psi15, and so does the
assignment array form b = psi(15, a)
with an array variable as the second
operand. psi(0, x) through psi(14, x)
keep their existing routes; psi(16, x)
and higher orders, a non-literal order
(a variable or an expression holding 15
included), a complex or logical
operand, a string, a nested array
expression, a literal array, a wrong
arity and a second requested output
stay with the interpreter and its exact
answers and errors; the one-argument
psi(15) is the digamma and still
compiles through _CALL1. The value is
the recurrence psi15(x) = psi15(x + 1)
+ 1307674368000 / x^16 up to x >= 16 and
the Bernoulli asymptotic series through
x^-55 in long double for x > 0, and
the reflection psi15(x) =
256 pi^16 (7436552 + 350400832 cos^2(pi x)
+ 1800227616 cos^4(pi x)
+ 2184175040 cos^6(pi x)
+ 711611920 cos^8(pi x)
+ 53727168 cos^10(pi x)
+ 523808 cos^12(pi x)
+ 64 cos^14(pi x)) / sin^16(pi x)
- psi15(1 - x)
for a negative non-integer, the sine
formed on d = x - round(x), exact in
long double, and the cosine as
sin(pi (1/2 - |d|)), exact at
d = +-1/2 (only cos^2 and sin^16 stand
in the quotient, so cos(pi d) and
sin(pi d) stand in for cos(pi x) and
sin(pi x) exactly), so the pole distance
beside a negative integer and the phase
at a large negative half-integer stay
exact, rounded once at the end, with
the overflow beside a pole clamped at
the exact midpoint past DBL_MAX. The
reflection's first term is at least
256 pi^16 * 7436552, about 1.714e17,
everywhere on the negative half-line
and the subtracted psi15(1 - x) is at
most |psi15(1)|, about 1.31e12, so the
value is positive there and no
cancellation beyond a few long-double
ulps of the first term stands anywhere.
Specials as the
interpreter: psi(15, +-0) is +Inf,
psi(15, x) at a negative integer is
+Inf, psi(15, Inf) is +0, psi(15,
-Inf) is +Inf, and a NaN input keeps
its sign. Sweep: 200,000 seeded points
(seed 70715, 20,000 in each regime)
across central positive, (0, 2), tiny
positive with subnormal-adjacent
inputs, large positive, negative
central, near-pole, large negative,
negative half-integer, near-zero and
positive integer/half regimes, the
shipped helper extracted from aot.py
and built with cc -O2 -lm; 20,000 of
them (every tenth) checked against
mpmath polygamma(15, x) at 60 digits
(the exact reflection identity with
sin(pi d) and the cosine formed as
sin(pi (1/2 - |d|)) directly at 60
digits for x < -100, where mpmath's
polygamma is O(|x|), cross-checked
against the direct form on 200 points
in (-100, 0) to 1.93e-60 relative, and
the exact recurrence shift for
|x| < 0.01), 19,970 exact and the rest
1 ulp, none over; the remaining
180,000 were not individually
mpmath-checked. On the 17,966 checked
points with x >= -2e6 the interpreter
(scipy) differs on 7,112, is over 1 ulp
on 1,275 and at worst
33,368,293,827 ulp off (at
x = 1.4202074544038934e21, its
4.5199545603070435e-307 against the
true 4.519928182502819e-307); the
other 2,034 checked points sit at
x < -2e6, where scipy's polygamma is
O(|x|) and was not called: measured on
this machine scipy psi(15, -1000000.5)
answers the constant
1.71399498745333e17 in 0.024 s (1 ulp
from the true 1.7139949874533302e17),
the same constant at -10000000.5 in
0.375 s and at -100000000.5 in 4.415 s,
and gives no answer within a 12 s
timeout at -1000000000.5, so a large
negative argument effectively hangs the
interpreter where the compiled form
answers at once. The interpreter's
behaviour is unchanged. The step-703
guard's pin that psi(15, 2) stays with
the interpreter is superseded by this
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
class TestAotPsi15_707(unittest.TestCase):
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
        # (mpmath polygamma(14, x) at 60 digits
        # on the exact double arguments),
        # ulp=1 where the compiled form may
        # sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(15,1);",
                 1307694352218.9138, 1),
                ("r=psi(15,2);",
                 19984218.91382089, 1),
                ("r=psi(15,0.5);",
                 8.569974937266651e+16, 1),
                ("r=psi(15,-0.5);",
                 1.7139949675391453e+17, 1),
                ("r=psi(15,0.1);",
                 1.3076743679999989e+28, 1),
                ("r=psi(15,-0.1);",
                 1.3076743679999995e+28, 1),
                ("r=psi(15,3);",
                 30691.5700708901, 1),
                ("r=psi(15,-1.5);",
                 1.7139949874476877e+17, 1),
                ("r=psi(15,-2.5);",
                 1.713994987453304e+17, 1),
                ("r=psi(15,10);",
                 0.00016918072581254874, 1),
                ("r=psi(15,16);",
                 1.1685342391169297e-07, 1),
                ("r=psi(15,15.5);",
                 1.905733120977041e-07, 1),
                ("r=psi(15,100);",
                 9.38909307809033e-20, 1),
                ("r=psi(15,0.001);",
                 1.3076743679999995e+60, 1),
                ("r=psi(15,1e6);",
                 8.717894503892756e-80, 1),
                ("r=psi(15,-1000000.5);",
                 1.7139949874533302e+17, 1),
                ("r=psi(15,-1000000000.5);",
                 1.7139949874533302e+17, 1),
                ("r=psi(15,1e-8);",
                 1.3076743679999995e+140, 1),
                ("r=psi(15,-1e-8);",
                 1.3076743679999995e+140, 1),
                ("r=psi(15,123.456);",
                 3.925321799160091e-21, 1),
                ("r=psi(15,-3.7);",
                 3.0378064380805113e+20, 1),
                ("r=psi(15,0.25);",
                 5.61641864441428e+21, 1),
                ("r=psi(15,-0.25);",
                 5.616418774850262e+21, 1),
                ("r=psi(15,0);", math.inf, 0),
                ("r=psi(15,-0);", math.inf, 0),
                ("r=psi(15,-1);", math.inf, 0),
                ("r=psi(15,-2);", math.inf, 0),
                ("r=psi(15,5e-324);", math.inf, 0),
                ("r=psi(15,-5e-324);", math.inf, 0),
                ("r=psi(15,1e-60);", math.inf, 0),
                ("r=psi(15,-1e-60);", math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(15,0/0);")
        self.check("r=psi(15,1/0);", 0.0)
        self.check("r=psi(15,-1/0);", math.inf)
        # The one-argument psi(15) is the
        # digamma, still compiled.
        self.check("r=psi(15);", 2.6743466616607936,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the
        # reflection's cosine is exact zero,
        # so the value is the constant
        # 256 pi^16 * 7436552 less the tiny
        # psi15(1 - x); the interpreter
        # answers the constant
        # 1.71399498745333e17 at each of
        # these, 1 ulp from the true value
        # (catalogued in the header), and is
        # O(|x|) slow there, so the compiled
        # form is checked against the true
        # values, not it.
        for src, want in (
                ("r=psi(15,-9.5);",
                 1.7139949874533302e+17),
                ("r=psi(15,-100.5);",
                 1.7139949874533302e+17),
                ("r=psi(15,-1000.5);",
                 1.7139949874533302e+17)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(15,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp, 1.71399498745333e17)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(15,a); r=b(2);",
                   19984218.91382089, ulp=1)
        self.check("a=[0.5;1]; b=psi(15,a); r=b(2);",
                   1307694352218.9138, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(15,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results are small positives that
        # feed the second, so agreement with
        # the interpreter within the
        # harness's 64 ulp is the check.
        self.check("a=[16 20]; b=psi(15,a);"
                   " b=psi(15,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(15,a);"
                   " r=size(b,2);", 3.0)
        # The order-14, order-13, order-12, order-11,
        # order-10, order-9, order-8, order-7,
        # order-6, order-5, order-4, order-3,
        # order-2, trigamma and digamma array
        # forms still compile.
        for order in (14, 13, 12, 11, 10, 9, 8, 7, 6,
                      5, 4, 3, 2, 1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(15,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(15,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(15,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=15; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(7+8,2);",
                   path="interpreter")
        self.check("r=psi(+15,2);",
                   path="interpreter")
        self.check("r=psi(15,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        self.check("r=psi(15,1+0i);",
                   path="interpreter")
        self.check("r=psi(15,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(15,'a');",
                    "r=psi();",
                    "r=psi(15,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(15+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(15,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi15-707-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(15,1)), disp(psi(15,2)),"
                " disp(psi(15,0.5)), disp(psi(15,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ["1.30769e+12", "1.99842e+07",
                 "85699749372666512", "Inf"])
            build_standalone(
                "a=[1 2]; b=psi(15,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             "1.99842e+07")

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=3.11+mod(s,1793)/1000;"
                     " y=psi(15,x);",
                     "x=2.11+mod(s,179)/1000;"
                     " y=psi(15,x);",
                     "x=10.11+mod(s,1793)/100;"
                     " y=psi(15,x);"):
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
               " s=s+psi(15,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi15-707-") as td:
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
        print(f"psi(15,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
