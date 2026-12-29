#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for psi(16, x) polygamma (step 711).

MathWorks' psi(k, x) is the polygamma
function of order k, elementwise; the
k = 16 form is psi(16, x) =
-20922789888000 sum_{k>=0} 1 / (x + k)^17 for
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
order-14 psi(14, x) (step 703) and the
order-15 psi(15, x) (step 707) were
already compiled, so this order is the
next real scalar special in the family;
it was present in the interpreter as
scipy.special.polygamma(16, x) and
absent from aot.py by grep. This step
adds no builtin and no ext file; the
literal-order call psi(16, x) compiles
scalar, as taraz_psi16, and so does the
assignment array form b = psi(16, a)
with an array variable as the second
operand. psi(0, x) through psi(15, x)
keep their existing routes; psi(17, x)
and higher orders, a non-literal order
(a variable or an expression holding 16
included), a complex or logical
operand, a string, a nested array
expression, a literal array, a wrong
arity and a second requested output
stay with the interpreter and its exact
answers and errors; the one-argument
psi(16) is the digamma and still
compiles through _CALL1. The value is
the recurrence psi16(x) = psi16(x + 1)
- 20922789888000 / x^17 up to x >= 16 and
the Bernoulli asymptotic series through
x^-56 in long double for x > 0, and
the reflection psi16(x) =
psi16(1 - x) - 256 pi^17 cos(pi x)
(819786496 + 12106522112 cos^2(pi x)
+ 34707781632 cos^4(pi x)
+ 27534645760 cos^6(pi x)
+ 6230167040 cos^8(pi x)
+ 328648704 cos^10(pi x)
+ 2096128 cos^12(pi x)
+ 128 cos^14(pi x)) / sin^17(pi x)
for a negative non-integer, the sine
formed on d = x - round(x), exact in
long double, and the cosine as
sin(pi (1/2 - |d|)), exact at
d = +-1/2 (the (-1)^round(x) signs of
cos(pi x) and sin^17(pi x) cancel in
the quotient), so the pole distance
beside a negative integer and the phase
at a large negative half-integer stay
exact, rounded once at the end, with
the overflow beside a pole clamped at
the exact midpoint past DBL_MAX on both
sides. The reflection's two terms
cancel at the one root in each negative
interval; there psi16(1 - x) is at most
|psi16(1)| in magnitude, so the
cancellation's absolute floor is a few
long-double ulps of that, about 6e-6,
and no relative claim stands at the
root itself. Specials as the
interpreter: psi(16, +-0) is -Inf,
psi(16, x) at a negative integer is
-Inf, psi(16, Inf) is -0, psi(16,
-Inf) is -Inf, and a NaN input keeps
its sign. Sweep: 200,000 seeded points
(seed 71116, 20,000 in each regime)
across central positive, (0, 2), tiny
positive with subnormal-adjacent
inputs, large positive, negative
central, near-pole, large negative,
negative half-integer, near-zero and
positive integer/half regimes, the
shipped helper extracted from aot.py
and built with cc -O2 -lm; 20,000 of
them (every tenth) checked against
mpmath polygamma(16, x) at 60 digits
(the exact reflection identity with
sin(pi d) and the cosine formed as
sin(pi (1/2 - |d|)) directly at 60
digits for x < -100, where mpmath's
polygamma is O(|x|), cross-checked
against the direct form on 200 points
in (-100, 0) to 2.1e-60 relative, and
the exact recurrence shift for
|x| < 0.01), 19,960 exact and the rest
1 ulp, none over; the remaining
180,000 were not individually
mpmath-checked. On the 17,891 checked
points with x >= -2e6 the interpreter
(scipy) differs on 7,180, is over 1 ulp
on 2,188 and at worst
1,351,548,599,009,233,310 ulp off (at
x = -1974398.5, its constant
-53.280857430601046 against the true
-2.4521151066252148e-89); the other
2,109 checked points sit at x < -2e6,
where scipy's polygamma is O(|x|) and
was not called: measured on this
machine scipy psi(16, -1000000.5)
answers that same constant
-53.280857430601046 in 0.024 s, at
-10000000.5 in 0.240 s and at
-100000000.5 in 2.453 s, and gives no
answer within a 12 s timeout at
-1000000000.5, so a large negative
argument effectively hangs the
interpreter where the compiled form
answers at once. The interpreter's
behaviour is unchanged. The step-707
guard's pin that psi(16, 2) stays with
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
class TestAotPsi16_711(unittest.TestCase):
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
        # (mpmath polygamma(16, x) at 60 digits
        # on the exact double arguments),
        # ulp=1 where the compiled form may
        # sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(16,1);",
                 -20922949679481.51, 1),
                ("r=psi(16,2);",
                 -159791481.51090664, 1),
                ("r=psi(16,0.5);",
                 -2.742391937439321e+18, 1),
                ("r=psi(16,-0.5);",
                 -21239385116.043118, 1),
                ("r=psi(16,0.1);",
                 -2.092278988799998e+30, 1),
                ("r=psi(16,-0.1);",
                 2.092278988799998e+30, 1),
                ("r=psi(16,3);",
                 -163262.76090663165, 1),
                ("r=psi(16,-1.5);",
                 -3606466.763141226, 1),
                ("r=psi(16,-2.5);",
                 -11958.830739645904, 1),
                ("r=psi(16,10);",
                 -0.0002634828281897204, 1),
                ("r=psi(16,16);",
                 -1.1247585039245431e-07, 1),
                ("r=psi(16,15.5);",
                 -1.894812978308069e-07, 1),
                ("r=psi(16,100);",
                 -1.415250691512898e-20, 1),
                ("r=psi(16,0.001);",
                 -2.0922789887999994e+64, 1),
                ("r=psi(16,1e6);",
                 -1.3076848294245846e-84, 1),
                ("r=psi(16,-1000000.5);",
                 -1.3076534453731347e-84, 1),
                ("r=psi(16,-1000000000.5);",
                 -1.3076743470772103e-132, 1),
                ("r=psi(16,1e-8);",
                 -2.092278988799999e+149, 1),
                ("r=psi(16,-1e-8);",
                 2.092278988799999e+149, 1),
                ("r=psi(16,123.456);",
                 -4.788268716540361e-22, 1),
                ("r=psi(16,-3.7);",
                 -1.6201604355604108e+22, 1),
                ("r=psi(16,0.25);",
                 -3.594507932406292e+23, 1),
                ("r=psi(16,-0.25);",
                 3.594507904567405e+23, 1),
                ("r=psi(16,0);", -math.inf, 0),
                ("r=psi(16,-0);", -math.inf, 0),
                ("r=psi(16,-1);", -math.inf, 0),
                ("r=psi(16,-2);", -math.inf, 0),
                ("r=psi(16,5e-324);", -math.inf, 0),
                ("r=psi(16,-5e-324);", math.inf, 0),
                ("r=psi(16,1e-60);", -math.inf, 0),
                ("r=psi(16,-1e-60);", math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(16,0/0);")
        self.check("r=psi(16,1/0);", -0.0)
        self.check("r=psi(16,-1/0);", -math.inf)
        # The one-argument psi(16) is the
        # digamma, still compiled.
        self.check("r=psi(16);", 2.7410133283274605,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the
        # reflection's cosine is exact zero,
        # so the value is psi16(1 - x); the
        # interpreter answers the constant
        # -53.280857430601046 at each of
        # these (catalogued in the header),
        # so the compiled form is checked
        # against the true values, not it.
        for src, want in (
                ("r=psi(16,-9.5);",
                 -0.00011728023376485852),
                ("r=psi(16,-100.5);",
                 -1.113974711778434e-20),
                ("r=psi(16,-1000.5);",
                 -1.2869138038956122e-36)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(16,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp, -53.280857430601046)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(16,a); r=b(2);",
                   -159791481.51090664, ulp=1)
        self.check("a=[0.5;1]; b=psi(16,a); r=b(2);",
                   -20922949679481.51, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(16,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results on (-1, 0) are positive and
        # feed the second (a negative result
        # fed back would hang the interpreter
        # check on its O(|x|) path), so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.25 -0.1]; b=psi(16,a);"
                   " b=psi(16,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(16,a);"
                   " r=size(b,2);", 3.0)
        # The order-15, order-14, order-13, order-12,
        # order-11, order-10, order-9, order-8,
        # order-7, order-6, order-5, order-4,
        # order-3, order-2, trigamma and digamma
        # array forms still compile.
        for order in (15, 14, 13, 12, 11, 10, 9, 8,
                      7, 6, 5, 4, 3, 2, 1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(16,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(16,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(16,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=16; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(8+8,2);",
                   path="interpreter")
        self.check("r=psi(+16,2);",
                   path="interpreter")
        self.check("r=psi(16,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        self.check("r=psi(16,1+0i);",
                   path="interpreter")
        self.check("r=psi(16,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(16,'a');",
                    "r=psi();",
                    "r=psi(16,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(16+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(16,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi16-711-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(16,1)), disp(psi(16,2)),"
                " disp(psi(16,0.5)), disp(psi(16,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ["-2.09229e+13", "-1.59791e+08",
                 "-2742391937439321088", "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(16,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             "-1.59791e+08")

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=3.11+mod(s,1793)/1000;"
                     " y=psi(16,x);",
                     "x=2.11+mod(s,179)/1000;"
                     " y=psi(16,x);",
                     "x=10.11+mod(s,1793)/100;"
                     " y=psi(16,x);"):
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
               " s=s+psi(16,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi16-711-") as td:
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
        print(f"psi(16,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
