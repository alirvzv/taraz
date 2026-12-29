#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for psi(22, x) polygamma (step 735).

MathWorks' psi(k, x) is the polygamma
function of order k, elementwise; the
k = 22 form is psi(22, x) =
-1124000727777607680000 sum_{k>=0} 1 / (x + k)^23 for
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
order-16 psi(16, x) (step 711), the
order-17 psi(17, x) (step 715), the
order-18 psi(18, x) (step 719), the
order-19 psi(19, x) (step 723), the
order-20 psi(20, x) (step 727) and the
order-21 psi(21, x) (step 731) were
already compiled, so this order is the
next real scalar special in the family;
it was present in the interpreter as
scipy.special.polygamma(22, x) and
absent from aot.py by grep. This step
adds no builtin and no ext file; the
literal-order call psi(22, x) compiles
scalar, as taraz_psi22, and so does the
assignment array form b = psi(22, a)
with an array variable as the second
operand. psi(0, x) through psi(22, x)
keep their existing routes; psi(23, x)
and higher orders, a non-literal order
(a variable or an expression holding 22
included), a complex or logical
operand, a string, a nested array
expression, a literal array, a wrong
arity and a second requested output
stay with the interpreter and its exact
answers and errors; the one-argument
psi(22) is the digamma and still
compiles through _CALL1. The value is
the recurrence psi22(x) = psi22(x + 1)
- 1124000727777607680000 / x^23 up to x >= 16 and
the Bernoulli asymptotic series through
x^-64 in long double for x > 0, and
the reflection psi22(x) =
psi22(1 - x) - 256 pi^23 cos(pi x)
(3966499556667392 + 115802510356602880 cos^2(pi x)
+ 750690538441482240 cos^4(pi x)
+ 1634793426497372160 cos^6(pi x)
+ 1372863791750277120 cos^8(pi x)
+ 454782884191727616 cos^10(pi x)
+ 55620650452254720 cos^12(pi x)
+ 2091556136386560 cos^14(pi x)
+ 15976908656640 cos^16(pi x)
+ 8589844480 cos^18(pi x)
+ 8192 cos^20(pi x)) / sin^23(pi x)
for a negative non-integer, the sine
formed on d = x - round(x), exact in
long double, and the cosine as
sin(pi (1/2 - |d|)), exact at
d = +-1/2 (the (-1)^round(x) signs of
cos(pi x) and sin^23(pi x) cancel in
the quotient), so the pole distance
beside a negative integer and the
phase at a large negative
half-integer stay exact, rounded once
at the end, with the overflow beside a
pole clamped at the exact midpoint
past DBL_MAX on both sides. The
reflection's two terms cancel at the
one root in each negative interval;
there psi22(1 - x) is at most
|psi22(1)|, about 1.124e21, in
magnitude (and under |psi22(2)| past
the first interval), so the
cancellation's absolute floor is a
few long-double ulps of that and no
relative claim stands at the root
itself. Specials as the interpreter:
psi(22, +-0) is -Inf, psi(22, x) at a
negative integer is -Inf, psi(22, Inf)
is -0, psi(22, -Inf) is -Inf, and a
NaN input keeps its sign. Sweep:
200,000 seeded points (seed 73522,
20,000 in each regime) across central
positive, (0, 2), tiny positive with
subnormal-adjacent inputs, large
positive, negative central, near-pole,
large negative, negative half-integer,
near-zero and positive integer/half
regimes, the shipped helper extracted
from aot.py and built with cc -O2 -lm;
20,000 of them (every tenth) checked
against mpmath polygamma(22, x) at 60
digits (the exact reflection identity
with sin(pi d) and the cosine formed as
sin(pi (1/2 - |d|)) directly at 60
digits for x < -100 and at negative
half-integers, where mpmath's direct
polygamma at 60 digits is itself off
-- at x = -95.5 it answers
-1.251364998679708e-24 against the
true -1.2513649986797067e-24, agreeing
only from 80 digits -- and is O(|x|)
for large negative x, cross-checked
against the direct form on 200 points
in (-100, 0) to 3.0e-60 relative, the
asymptotic series at 60 digits for
x > 1000, cross-checked against the
direct form on 200 points in (1000, 1e6)
to 3.1e-61 relative, and the exact
recurrence shift for |x| < 0.01,
cross-checked on 200 points to
1.6e-61 relative), 19,930 exact and the
rest 1 ulp, none over; the remaining
180,000 were not individually
mpmath-checked. On the 18,037 checked
points with x >= -2e6 the interpreter
(scipy) differs on 6,730, is over 1 ulp
on 1,984 and at worst
1,950,155,182,296,882,458 ulp off (at
x = -1990070.5, its constant
-307348236161.48486 against the true
-1.3590497288373303e-119); the other
1,963 checked points sit at x < -2e6,
where scipy's polygamma is O(|x|) and
was not called: measured on this
machine scipy psi(22, -1000000.5)
answers -307348236161.48486 in
0.048 s, at -10000000.5 in 0.329 s and
at -100000000.5 in 3.456 s, and gives
no answer within a 12 s timeout at
-1000000000.5, so a large negative
argument effectively hangs the
interpreter where the compiled form
answers at once. One more interpreter
defect catalogued, not hidden:
psi(22, 1+0i) answers
-1.1240008617808911e+21+0j as an
object-array complex, so run_aot's
interpreter fallback float() raises
TypeError on that form (the compiled
form never sees a complex operand).
The interpreter's behaviour is
unchanged. The step-707,
step-711, step-715, step-719, step-723,
step-727 and step-731 guards' pins that
psi(22, 2) stays with the interpreter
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
class TestAotPsi22_735(unittest.TestCase):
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
        # (mpmath polygamma(22, x) at 60 digits
        # on the exact double arguments),
        # ulp=1 where the compiled form may
        # sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(22,1);",
                 -1.1240008617808913e+21, 1),
                ("r=psi(22,2);",
                 -134003283550602.16, 1),
                ("r=psi(22,0.5);",
                 -9.428801497141217e+27, 1),
                ("r=psi(22,-0.5);",
                 -1.0015463795839445e+17, 1),
                ("r=psi(22,0.1);",
                 -1.1240007277776063e+44, 1),
                ("r=psi(22,-0.1);",
                 1.1240007277776063e+44, 1),
                ("r=psi(22,3);",
                 -11955337672.465448, 1),
                ("r=psi(22,-1.5);",
                 -791290781089.1704, 1),
                ("r=psi(22,-2.5);",
                 -345584404.2640965, 1),
                ("r=psi(22,10);",
                 -0.012698059544539139, 1),
                ("r=psi(22,16);",
                 -3.047724727055085e-07, 1),
                ("r=psi(22,15.5);",
                 -6.234816912822766e-07, 1),
                ("r=psi(22,100);",
                 -5.692616420930111e-25, 1),
                ("r=psi(22,0.001);",
                 -1.1240007277776072e+90, 1),
                ("r=psi(22,1e6);",
                 -5.109150417422766e-113, 1),
                ("r=psi(22,-1000000.5);",
                 -5.1089818182830425e-113, 1),
                ("r=psi(22,-1000000000.5);",
                 -5.109094104770872e-179, 1),
                ("r=psi(22,1e-8);",
                 -1.124000727777607e+205, 1),
                ("r=psi(22,-1e-8);",
                 1.124000727777607e+205, 1),
                ("r=psi(22,123.456);",
                 -5.410589168957113e-27, 1),
                ("r=psi(22,-3.7);",
                 -1.193926886595549e+33, 1),
                ("r=psi(22,0.25);",
                 -7.909451966849064e+34, 1),
                ("r=psi(22,-0.25);",
                 7.909451966765048e+34, 1),
                ("r=psi(22,0);", -math.inf, 0),
                ("r=psi(22,-0);", -math.inf, 0),
                ("r=psi(22,-1);", -math.inf, 0),
                ("r=psi(22,-2);", -math.inf, 0),
                ("r=psi(22,5e-324);", -math.inf, 0),
                ("r=psi(22,-5e-324);", math.inf, 0),
                ("r=psi(22,1e-60);", -math.inf, 0),
                ("r=psi(22,-1e-60);", math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(22,0/0);")
        self.check("r=psi(22,1/0);", -0.0)
        self.check("r=psi(22,-1/0);", -math.inf)
        # The one-argument psi(22) is the
        # digamma, still compiled.
        self.check("r=psi(22);", 3.0681430398611966,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the
        # reflection's cosine is exact zero,
        # so the value is psi22(1 - x), tiny
        # and negative there; the interpreter
        # answers the constant
        # -307348236161.48486 at each of
        # these, catalogued in the header, so
        # the compiled form is checked
        # against the true values, not it.
        for src, want in (
                ("r=psi(22,-9.5);",
                 -0.0041914420015886425),
                ("r=psi(22,-100.5);",
                 -4.096158034952983e-25),
                ("r=psi(22,-1000.5);",
                 -4.997871306983982e-47)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(22,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp, -307348236161.48486)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(22,a); r=b(2);",
                   -134003283550602.16, ulp=1)
        self.check("a=[0.5;1]; b=psi(22,a); r=b(2);",
                   -1.1240008617808913e+21, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(22,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # positive results feed the second,
        # so agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(22,a);"
                   " b=psi(22,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(22,a);"
                   " r=size(b,2);", 3.0)
        # The order-21, order-20, order-19, order-18, order-17, order-16, order-15, order-14, order-13,
        # order-12, order-11, order-10, order-9,
        # order-8, order-7, order-6, order-5,
        # order-4, order-3, order-2, trigamma
        # and digamma array forms still
        # compile.
        for order in (21, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11,
                      10, 9, 8, 7, 6, 5, 4, 3, 2, 1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(22,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(22,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(22,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=22; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(11+11,2);",
                   path="interpreter")
        self.check("r=psi(+22,2);",
                   path="interpreter")
        self.check("r=psi(22,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(22, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(22,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-1.1240008617808911e+21, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(22,1+0i);", "r")
        self.check("r=psi(22,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(22,'a');",
                    "r=psi();",
                    "r=psi(22,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(22+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(22,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi22-735-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(22,1)), disp(psi(22,2)),"
                " disp(psi(22,0.5)), disp(psi(22,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ["-1124000861780891271168", "-1.34003e+14",
                 "-9428801497141216519483555840", "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(22,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             "-1.34003e+14")

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=6.11+mod(s,1793)/1000;"
                     " y=psi(22,x);",
                     "x=8.11+mod(s,179)/1000;"
                     " y=psi(22,x);",
                     "x=10.11+mod(s,1793)/100;"
                     " y=psi(22,x);"):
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
               " s=s+psi(22,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi22-735-") as td:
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
        print(f"psi(22,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
