#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for psi(18, x) polygamma (step 719).

MathWorks' psi(k, x) is the polygamma
function of order k, elementwise; the
k = 18 form is psi(18, x) =
-6402373705728000 sum_{k>=0} 1 / (x + k)^19 for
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
order-13 psi(13, x) (step 699), the
order-14 psi(14, x) (step 703), the
order-15 psi(15, x) (step 707), the
order-16 psi(16, x) (step 711) and the
order-17 psi(17, x) (step 715) were
already compiled, so this order is the
next real scalar special in the family;
it was present in the interpreter as
scipy.special.polygamma(18, x) and
absent from aot.py by grep. This step
adds no builtin and no ext file; the
literal-order call psi(18, x) compiles
scalar, as taraz_psi18, and so does the
assignment array form b = psi(18, a)
with an array variable as the second
operand. psi(0, x) through psi(18, x)
keep their existing routes; psi(19, x)
and higher orders, a non-literal order
(a variable or an expression holding 18
included), a complex or logical
operand, a string, a nested array
expression, a literal array, a wrong
arity and a second requested output
stay with the interpreter and its exact
answers and errors; the one-argument
psi(18) is the digamma and still
compiles through _CALL1. The value is
the recurrence psi18(x) = psi18(x + 1)
- 6402373705728000 / x^19 up to x >= 16 and
the Bernoulli asymptotic series through
x^-58 in long double for x > 0, and
the reflection psi18(x) =
psi18(1 - x) - 256 pi^19 cos(pi x)
(113628457472 + 2163099275264 cos^2(pi x)
+ 8457838447616 cos^4(pi x)
+ 9962174486528 cos^6(pi x)
+ 3848744330240 cos^8(pi x)
+ 451641479168 cos^10(pi x)
+ 12112261376 cos^12(pi x)
+ 33549824 cos^14(pi x)
+ 512 cos^16(pi x)) / sin^19(pi x)
for a negative non-integer, the sine
formed on d = x - round(x), exact in
long double, and the cosine as
sin(pi (1/2 - |d|)), exact at
d = +-1/2 (the (-1)^round(x) signs of
cos(pi x) and sin^19(pi x) cancel in
the quotient), so the pole distance
beside a negative integer and the phase
at a large negative half-integer stay
exact, rounded once at the end, with
the overflow beside a pole clamped at
the exact midpoint past DBL_MAX on both
sides. The reflection's two terms
cancel at the one root in each negative
interval; there psi18(1 - x) is at most
|psi18(1)|, about 6.40e15, in magnitude
(and under |psi18(2)| past the first
interval), so the cancellation's
absolute floor is a few long-double
ulps of that, about 6e-4, and no
relative claim stands at the root
itself. Specials as the
interpreter: psi(18, +-0) is -Inf,
psi(18, x) at a negative integer is
-Inf, psi(18, Inf) is -0, psi(18,
-Inf) is -Inf, and a NaN input keeps
its sign. Sweep: 200,000 seeded points
(seed 71918, 20,000 in each regime)
across central positive, (0, 2), tiny
positive with subnormal-adjacent
inputs, large positive, negative
central, near-pole, large negative,
negative half-integer, near-zero and
positive integer/half regimes, the
shipped helper extracted from aot.py
and built with cc -O2 -lm; 20,000 of
them (every tenth) checked against
mpmath polygamma(18, x) at 60 digits
(the exact reflection identity with
sin(pi d) and the cosine formed as
sin(pi (1/2 - |d|)) directly at 60
digits for x < -100, where mpmath's
polygamma is O(|x|), cross-checked
against the direct form on 200 points
in (-100, 0) to 3.1e-60 relative, the
asymptotic series at 60 digits for
x > 1000, where mpmath's polygamma
underflows internally, cross-checked
against the direct form on 200 points
in (1000, 1e6) to 3.0e-61 relative, and
the exact recurrence shift for
|x| < 0.01), 19,959 exact and the rest
1 ulp, none over; the remaining
180,000 were not individually
mpmath-checked. On the 17,928 checked
points with x >= -2e6 the interpreter
(scipy) differs on 7,371, is over 1 ulp
on 2,874 and at worst
9,342,336,195,909,578,206 ulp off (at
x = -3.5, its constant
153882.91060887458 against the true
-2542.2157023436885);
the other 2,072 checked points sit at
x < -2e6, where scipy's polygamma is
O(|x|) and was not called: measured on
this machine scipy psi(18, -1000000.5)
answers the constant
153882.91060887458 in 0.024 s, at
-10000000.5 in 0.599 s and at
-100000000.5 in 5.666 s, and gives no
answer within a 12 s timeout at
-1000000000.5, so a large negative
argument effectively hangs the
interpreter where the compiled form
answers at once. The interpreter's
behaviour is unchanged. The step-707,
step-711 and step-715 guards' pins that
psi(18, 2) stays with the interpreter
are superseded by this step.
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
class TestAotPsi18_719(unittest.TestCase):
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
        # (mpmath polygamma(18, x) at 60 digits
        # on the exact double arguments),
        # ulp=1 where the compiled form may
        # sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(18,1);",
                 -6402385922818921.0, 1),
                ("r=psi(18,2);",
                 -12217090921.400736, 1),
                ("r=psi(18,0.5);",
                 -3.356687708316964e+21, 1),
                ("r=psi(18,-0.5);",
                 -2888242180427.491, 1),
                ("r=psi(18,0.1);",
                 -6.402373705727993e+34, 1),
                ("r=psi(18,-0.1);",
                 6.402373705727993e+34, 1),
                ("r=psi(18,3);",
                 -5532187.025735649, 1),
                ("r=psi(18,-1.5);",
                 -176284125.41463867, 1),
                ("r=psi(18,-2.5);",
                 -297017.0442573042, 1),
                ("r=psi(18,10);",
                 -0.0007708266598752588, 1),
                ("r=psi(18,16);",
                 -1.2585321921779672e-07, 1),
                ("r=psi(18,15.5);",
                 -2.2621337974670387e-07, 1),
                ("r=psi(18,100);",
                 -3.887122970519092e-22, 1),
                ("r=psi(18,0.001);",
                 -6.4023737057279976e+72, 1),
                ("r=psi(18,1e6);",
                 -3.5569062929299e-94, 1),
                ("r=psi(18,-1000000.5);",
                 -3.5568102577804797e-94, 1),
                ("r=psi(18,-1000000000.5);",
                 -3.556874216936263e-148, 1),
                ("r=psi(18,1e-8);",
                 -6.402373705727997e+167, 1),
                ("r=psi(18,-1e-8);",
                 6.402373705727997e+167, 1),
                ("r=psi(18,123.456);",
                 -8.613193943133284e-24, 1),
                ("r=psi(18,-3.7);",
                 -5.508547977122427e+25, 1),
                ("r=psi(18,0.25);",
                 -1.759871083703906e+27, 1),
                ("r=psi(18,-0.25);",
                 1.7598710821896352e+27, 1),
                ("r=psi(18,0);", -math.inf, 0),
                ("r=psi(18,-0);", -math.inf, 0),
                ("r=psi(18,-1);", -math.inf, 0),
                ("r=psi(18,-2);", -math.inf, 0),
                ("r=psi(18,5e-324);", -math.inf, 0),
                ("r=psi(18,-5e-324);", math.inf, 0),
                ("r=psi(18,1e-60);", -math.inf, 0),
                ("r=psi(18,-1e-60);", math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(18,0/0);")
        self.check("r=psi(18,1/0);", -0.0)
        self.check("r=psi(18,-1/0);", -math.inf)
        # The one-argument psi(18) is the
        # digamma, still compiled.
        self.check("r=psi(18);", 2.862336857739225,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the
        # reflection's cosine is exact zero,
        # so the value is psi18(1 - x); the
        # interpreter answers the constant
        # 153882.91060887458 at each of
        # these, wildly off the true values
        # (catalogued in the header), so the
        # compiled form is checked against
        # the true values, not it.
        for src, want in (
                ("r=psi(18,-9.5);",
                 -0.00031049110045758006),
                ("r=psi(18,-100.5);",
                 -2.969459566308391e-22),
                ("r=psi(18,-1000.5);",
                 -3.4934050540543813e-40)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(18,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp, 153882.91060887458)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(18,a); r=b(2);",
                   -12217090921.400736, ulp=1)
        self.check("a=[0.5;1]; b=psi(18,a); r=b(2);",
                   -6402385922818921.0, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(18,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results on (-1, 0) are positive and
        # feed the second (a negative result
        # fed back would hang the interpreter
        # check on its O(|x|) path), so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.25 -0.1]; b=psi(18,a);"
                   " b=psi(18,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(18,a);"
                   " r=size(b,2);", 3.0)
        # The order-17, order-16, order-15, order-14, order-13, order-12,
        # order-11, order-10, order-9, order-8,
        # order-7, order-6, order-5, order-4,
        # order-3, order-2, trigamma and digamma
        # array forms still compile.
        for order in (17, 16, 15, 14, 13, 12, 11, 10, 9, 8,
                      7, 6, 5, 4, 3, 2, 1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(18,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(18,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(18,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=18; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(9+9,2);",
                   path="interpreter")
        self.check("r=psi(+18,2);",
                   path="interpreter")
        self.check("r=psi(18,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        self.check("r=psi(18,1+0i);",
                   path="interpreter")
        self.check("r=psi(18,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(18,'a');",
                    "r=psi();",
                    "r=psi(18,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(18+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(18,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi18-719-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(18,1)), disp(psi(18,2)),"
                " disp(psi(18,0.5)), disp(psi(18,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ["-6402385922818921", "-1.22171e+10",
                 "-3356687708316963962880", "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(18,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             "-1.22171e+10")

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=3.11+mod(s,1793)/1000;"
                     " y=psi(18,x);",
                     "x=2.11+mod(s,179)/1000;"
                     " y=psi(18,x);",
                     "x=10.11+mod(s,1793)/100;"
                     " y=psi(18,x);"):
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
               " s=s+psi(18,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi18-719-") as td:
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
        print(f"psi(18,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
