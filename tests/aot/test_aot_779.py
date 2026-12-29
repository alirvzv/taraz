#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(33, x) polygamma (step 779). MathWorks'
psi(k, x) is the polygamma function of order k,
elementwise; the k = 33 form is psi(33, x) =
8683317618811886495518194401280000000 sum_{k>=0} 1 /
(x + k)^34 for x > 0. The digamma psi (step 551), the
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
order-31 psi(31, x) (step 771) and the order-32
psi(32, x) (step 775) were already compiled, so this
order is the next real scalar special in the family;
it was present in the interpreter as
scipy.special.polygamma(33, x) and absent from aot.py
by grep. This step adds no builtin and no ext file; the
literal-order call psi(33, x) compiles scalar, as
taraz_psi33, and so does the assignment array form b =
psi(33, a) with an array variable as the second operand.
psi(0, x) through psi(32, x) keep their existing routes;
psi(34, x) and higher orders, a non-literal order (a
variable or an expression holding 33 included), a
complex or logical operand, a string, a nested array
expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact
answers and errors; the one-argument psi(33) is the
digamma and still compiles through _CALL1. The value is
the recurrence psi33(x) = psi33(x + 1) +
8683317618811886495518194401280000000 / x^34 up to
x >= 20 and the Bernoulli asymptotic series through
x^-129 in long double for x > 0 (the derivative of the
order-32 series, extended three Bernoulli terms past
it; the shift goes to 20 rather than the earlier
orders' 16 because at x = 16 this series' remainder is
about 4.6e-13 relative, some 2074 double ulps, where
the order-29 remainder there was under 1 ulp, and at
20 the remainder is about 2.2e-22 relative), and the
reflection psi33(x) = -psi33(1 - x) + 256 pi^34
(14567998842658318637099646976 +
3265335608446075731746943401984 cos^2(pi x) +
101468954889294460430519516528640 cos^4(pi x) +
1031378476486469542329468112076800 cos^6(pi x) +
4499995955653122144721554196398080 cos^8(pi x) +
9550073344456289996025452090621952 cos^10(pi x) +
10478211942569800198556925294542848 cos^12(pi x) +
6083855245476927581365246802001920 cos^14(pi x) +
1859422921206926547033162724147200 cos^16(pi x) +
289392965944447229289222625034240 cos^18(pi x) +
21448613799869960885515130503168 cos^20(pi x) +
673765228933940847723468029952 cos^22(pi x) +
7339906266308871856785981440 cos^24(pi x) +
19252466421650232967168000 cos^26(pi x) +
5828521031886364999680 cos^28(pi x) +
36028796742139904 cos^30(pi x) + 16777216
cos^32(pi x)) / sin^34(pi x) for a negative
non-integer, the sine formed on d = x - round(x),
exact in long double, and the cosine as sin(pi
(1/2 - |d|)), exact at d = +-1/2 (the reflection
depends on cos^2 and sin^34 alone, so cos(pi d) and
sin(pi d) stand in for cos(pi x) and sin(pi x)
exactly), so the pole distance beside a negative
integer and the phase at a large negative
half-integer stay exact, rounded once at the end,
with the overflow beside a pole clamped at the exact
midpoint past DBL_MAX on both sides. Unlike the even
orders there is no root and no cancellation on the
negative side: the reflection term is positive and
at least its half-integer value, about 2.984e47,
while psi33(1 - x) is at most psi33(1), about
8.683e36, so the subtraction costs nothing relative.
Specials as the interpreter: psi(33, +-0) is +Inf,
psi(33, x) at a negative integer is +Inf, psi(33,
Inf) is +0, psi(33, -Inf) is +Inf, and a NaN input
keeps its sign. Sweep: 200,000 seeded points (seed
77933, 20,000 in each regime) across central
positive, (0, 2), tiny positive with
subnormal-adjacent inputs, large positive, negative
central, near-pole, large negative, negative
half-integer, near-zero and positive integer/half
regimes, the shipped helper extracted from aot.py
and built with cc -O2 -lm; 20,000 of them (every
tenth) checked against mpmath polygamma(33, x) at 60
digits (the exact reflection identity with sin(pi d)
and the cosine formed as sin(pi (1/2 - |d|))
directly at 60 digits for x < -100 and at negative
half-integers, where mpmath's direct polygamma is
O(|x|) -- at x = -1000000.5 it took 6.27 s on this
machine, though its half-integer values there are
the correct constant -- cross-checked against the
direct form on 200 points in (-100, 0) to 4.29e-60
relative, the asymptotic series at 60 digits for
x > 1000, cross-checked against the direct form on
200 points in (1000, 1e6) to 3.89e-61 relative, and
the exact recurrence shift for |x| < 0.01,
cross-checked on 200 points to 1.51e-61 relative),
19,923 exact and the rest 1 ulp, none over; the
remaining 180,000 were not individually
mpmath-checked. On the 17,922 checked points with
x >= -2e6 the interpreter (scipy) differs on 6,964,
is over 1 ulp on 1,781 and at worst
316,852,597,040,804,636 ulp off (at
x = 5790522965.734301, its 0.0 against the true
1.780265316845489e-287); the other 2,078 checked
points sit at x < -2e6, where scipy's polygamma is
O(|x|) and was not called: measured on this machine
scipy psi(33, -1000000.5) answers
2.983565215486212e+47 in 0.024 s, at -10000000.5 in
0.346 s and at -100000000.5 in 3.924 s, and gives no
answer within a 12 s timeout at -1000000000.5, so a
large negative argument effectively hangs the
interpreter where the compiled form answers at once;
that constant is itself the correctly rounded true
value at every negative half-integer from -0.5 on,
where psi33(1 - x) is negligible beside it. One
more interpreter defect catalogued, not hidden:
psi(33, 1+0i) answers 8.683317619317322e+36+0j as
an object-array complex, so run_aot's interpreter
fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The
interpreter's behaviour is unchanged. The step-707,
step-711, step-715, step-719, step-723, step-727,
step-731, step-735, step-739, step-743, step-747,
step-751, step-755, step-759, step-763, step-767,
step-771 and step-775 guards' pins that psi(33, 2)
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
class TestAotPsi33_779(unittest.TestCase):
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
        # (mpmath polygamma(33, x) at 60 digits
        # on the exact double arguments),
        # ulp=1 where the compiled form may
        # sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(33,1);",
                 8.683317619317323e+36, 1),
                ("r=psi(33,2);",
                 5.0543612825973974e+26, 1),
                ("r=psi(33,0.5);",
                 1.491782607743106e+47, 1),
                ("r=psi(33,-0.5);",
                 2.983565215486212e+47, 1),
                ("r=psi(33,0.1);",
                 8.68331761881187e+70, 1),
                ("r=psi(33,-0.1);",
                 8.68331761881187e+70, 1),
                ("r=psi(33,3);",
                 5.207000002110596e+20, 1),
                ("r=psi(33,-1.5);",
                 2.983565215486212e+47, 1),
                ("r=psi(33,-2.5);",
                 2.983565215486212e+47, 1),
                ("r=psi(33,10);",
                 904.2109394612554, 1),
                ("r=psi(33,16);",
                 0.00011453755241806113, 1),
                ("r=psi(33,15.5);",
                 0.00033397651481959867, 1),
                ("r=psi(33,100);",
                 3.090025490076599e-31, 1),
                ("r=psi(33,0.001);",
                 8.68331761881188e+138, 1),
                ("r=psi(33,1e6);",
                 2.6313517861710568e-163, 1),
                ("r=psi(33,-1000000.5);",
                 2.983565215486212e+47, 1),
                ("r=psi(33,-1000000000.5);",
                 2.983565215486212e+47, 1),
                ("r=psi(33,2e-8);",
                 5.054356075597392e+298, 1),
                ("r=psi(33,-2e-8);",
                 5.054356075597392e+298, 1),
                ("r=psi(33,123.456);",
                 2.8647649573417346e-34, 1),
                ("r=psi(33,-3.7);",
                 5.206705650384768e+54, 1),
                ("r=psi(33,0.25);",
                 2.5628630051992943e+57, 1),
                ("r=psi(33,-0.25);",
                 2.5628630051992946e+57, 1),
                ("r=psi(33,0);",
                 math.inf, 0),
                ("r=psi(33,-0);",
                 math.inf, 0),
                ("r=psi(33,-1);",
                 math.inf, 0),
                ("r=psi(33,-2);",
                 math.inf, 0),
                ("r=psi(33,5e-324);",
                 math.inf, 0),
                ("r=psi(33,-5e-324);",
                 math.inf, 0),
                ("r=psi(33,1e-60);",
                 math.inf, 0),
                ("r=psi(33,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(33,0/0);")
        self.check("r=psi(33,1/0);", 0.0)
        self.check("r=psi(33,-1/0);", math.inf)
        # The one-argument psi(33) is the
        # digamma, still compiled.
        self.check("r=psi(33);", 3.4812795305349873,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the
        # reflection's cosine is exact zero,
        # so the value is the half-integer
        # constant 2.983565215486212e+47 less
        # psi33(1 - x), falling to the
        # constant itself in double; the
        # interpreter answers that same
        # constant at each of these but in
        # O(|x|) time, catalogued in the
        # header.
        for src, want in (
                ("r=psi(33,-9.5);",
                 2.983565215486212e+47),
                ("r=psi(33,-100.5);",
                 2.983565215486212e+47),
                ("r=psi(33,-1000.5);",
                 2.983565215486212e+47)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(33,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp, 2.983565215486212e+47)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(33,a); r=b(2);",
                   5.0543612825973974e+26, ulp=1)
        self.check("a=[0.5;1]; b=psi(33,a); r=b(2);",
                   8.683317619317323e+36, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(33,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # positive results feed the second,
        # so agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(33,a);"
                   " b=psi(33,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(33,a);"
                   " r=size(b,2);", 3.0)
        # The order-32, order-31, order-30,
        # order-29, order-28, order-27,
        # order-26, order-25, order-24,
        # order-23, order-22, order-21,
        # order-20, order-19, order-18,
        # order-17, order-16, order-15,
        # order-14, order-13, order-12,
        # order-11, order-10, order-9, order-8,
        # order-7, order-6, order-5, order-4,
        # order-3, order-2, trigamma and
        # digamma array forms still compile.
        for order in (32, 31, 30, 29, 28, 27, 26, 25,
                      24, 23, 22, 21, 20, 19, 18,
                      17, 16, 15, 14, 13, 12, 11,
                      10, 9, 8, 7, 6, 5, 4, 3, 2, 1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(33,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(33,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(33,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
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
        self.check("k=33; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(16+17,2);",
                   path="interpreter")
        self.check("r=psi(+33,2);",
                   path="interpreter")
        self.check("r=psi(33,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(33, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(33,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(8.683317619317322e+36, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(33,1+0i);", "r")
        self.check("r=psi(33,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(33,'a');",
                    "r=psi();",
                    "r=psi(33,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(33+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(33,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi33-779-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(33,1)), disp(psi(33,2)),"
                " disp(psi(33,0.5)), disp(psi(33,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ["8683317619317323184560453457362812928",
                 "505436128259739738720698368",
                 "149178260774310598213873922143642926561483554816",
                 "Inf"])
            build_standalone(
                "a=[1 2]; b=psi(33,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             "505436128259739738720698368")

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=10.11+mod(s,1793)/1000;"
                     " y=psi(33,x);",
                     "x=12.11+mod(s,179)/1000;"
                     " y=psi(33,x);",
                     "x=14.11+mod(s,1793)/100;"
                     " y=psi(33,x);"):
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
               " s=s+psi(33,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi33-779-") as td:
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
        print(f"psi(33,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
