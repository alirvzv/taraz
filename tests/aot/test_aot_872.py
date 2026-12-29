#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""
Guard for psi(56, x) polygamma (step 872). MathWorks' psi(k, x) is the
polygamma function of order k, elementwise; the k = 56 form is psi(56,
x) =
-710998587804863451854045647463724949736497978881168458687447040000000000000
sum_{k>=0} 1 / (x + k)^57 for x > 0. The digamma psi (step 551), the
trigamma psi(1, x) (step 651), the order-2 psi(2, x) (step 655), the
order-3 psi(3, x) (step 659), the order-4 psi(4, x) (step 663), the
order-5 psi(5, x) (step 667), the order-6 psi(6, x) (step 671), the
order-7 psi(7, x) (step 675), the order-8 psi(8, x) (step 679), the
order-9 psi(9, x) (step 683), the order-10 psi(10, x) (step 687), the
order-11 psi(11, x) (step 691), the order-12 psi(12, x) (step 695), the
order-13 psi(13, x) (step 699), the order-14 psi(14, x) (step 703), the
order-15 psi(15, x) (step 707), the order-16 psi(16, x) (step 711), the
order-17 psi(17, x) (step 715), the order-18 psi(18, x) (step 719), the
order-19 psi(19, x) (step 723), the order-20 psi(20, x) (step 727), the
order-21 psi(21, x) (step 731), the order-22 psi(22, x) (step 735), the
order-23 psi(23, x) (step 739), the order-24 psi(24, x) (step 743), the
order-25 psi(25, x) (step 747), the order-26 psi(26, x) (step 751), the
order-27 psi(27, x) (step 755), the order-28 psi(28, x) (step 759), the
order-29 psi(29, x) (step 763), the order-30 psi(30, x) (step 767), the
order-31 psi(31, x) (step 771), the order-32 psi(32, x) (step 775), the
order-33 psi(33, x) (step 779), the order-34 psi(34, x) (step 783), the
order-35 psi(35, x) (step 787), the order-36 psi(36, x) (step 791), the
order-37 psi(37, x) (step 795), the order-38 psi(38, x) (step 799), the
order-39 psi(39, x) (step 803), the order-40 psi(40, x) (step 807), the
order-41 psi(41, x) (step 811), the order-42 psi(42, x) (step 815), the
order-43 psi(43, x) (step 819), the order-44 psi(44, x) (step 823), the
order-45 psi(45, x) (step 827), the order-46 psi(46, x) (step 831), the
order-47 psi(47, x) (step 835), the order-48 psi(48, x) (step 839), the
order-49 psi(49, x) (step 843), the order-50 psi(50, x) (step 848), the
order-51 psi(51, x) (step 852), the order-52 psi(52, x) (step 856), the
order-53 psi(53, x) (step 860), the order-54 psi(54, x) (step 864), the
order-55 psi(55, x) (step 868)
were already compiled, so this order is the next real scalar special
in the family; it was present in the interpreter as
scipy.special.polygamma(56, x) and absent from aot.py by grep. This
step adds no builtin and no ext file; the literal-order call psi(56,
x) compiles scalar, as taraz_psi56, and so does the assignment array
form b = psi(56, a) with an array variable as the second operand.
psi(0, x) through psi(55, x) keep their existing routes; psi(57, x)
and higher orders, a non-literal order (a variable or an expression
holding 56 included), a complex or logical operand, a string, a nested
array expression, a literal array, a wrong arity and a second
requested output stay with the interpreter and its exact answers and
errors; the one-argument psi(56) is the digamma and still compiles
through _CALL1. The value is the recurrence psi56(x) = psi56(x + 1) -
710998587804863451854045647463724949736497978881168458687447040000000000000
/ x^57
up to x >= 30 and the Bernoulli asymptotic series through x^-290 in
long double for x > 0 (the derivative of the order-55 series, extended
three Bernoulli terms past it; coefficients verified with exact
integer and rational arithmetic against the Bernoulli form and that
derivative, the same derivative reconstructing the order-55 series and
reflection coefficients from the order-54 ones, and the order-54 ones
from the order-53 ones; the shift rises from the 29 of the order-54
and order-55 forms to 30 because at x = 29 this series' remainder is
about 1.10e-15 relative, some 4.94 double ulps, where the order-55
remainder at 29 was about 1.41e-17 relative, and at 30 the remainder
is about 3.95e-19 relative, some 0.0018 double ulp, far under double
resolution; at x = 24 it is about 1.80e4 relative, at x = 27 about
1.99e-8 relative, some 8.94e7 double ulps, and at x = 28 about
4.02e-12 relative, some 18,120 double ulps), and the reflection
psi56(x) = psi56(1 - x) - 256 pi^57 cos(pi x)
(1335305864592650704492868942570122643933911889948380659969949696 +
270818804117363279501948519290520447855663520969023392396074811392
cos^2(pi x) +
14766621874931802010792795813825378636287376133776915722247845445632
cos^4(pi x) +
341598866485774388081957183556562495718334415014815179644908769116160
cos^6(pi x) +
4080558007448600884996878496146806136822565244256440241417116775874560
cos^8(pi x) +
28041285847527531732422908937467374529849187914563048427112822923591680
cos^10(pi x) +
118466515642510984928922658243050043067242329040597718409403749629952000
cos^12(pi x) +
321240550672457729610606483850455110651541998307039601429148009811148800
cos^14(pi x) +
575187061006978328354362027483991074252963868500673585254494612341391360
cos^16(pi x) +
692408103927048310206596858567812644516889205026008933607074762074357760
cos^18(pi x) +
566112354832337036518938318694220674689368898497647290338664585174712320
cos^20(pi x) +
315499065114907101618553118893415375170313497521430254145711183579054080
cos^22(pi x) +
119572234011607012313058445167459090805179611949813902920466037190164480
cos^24(pi x) +
30564846649911800019076257286834668200447110583653332497158883990568960
cos^26(pi x) +
5193402169212280471170809099665306916614255091098017066925012927119360
cos^28(pi x) +
573897646107481983021153010179397873883544208799282822922482221056000
cos^30(pi x) +
39994640225582042598954783166521954755796555562673440747027263651840
cos^32(pi x) +
1684809570956410753385994071049901873243448280109973821875227197440
cos^34(pi x) +
40477780100019190763481039746761480233883213033598310323438223360
cos^36(pi x) +
511605451378314473529143604625514967081551153620082226899189760
cos^38(pi x) +
3033738825697569830399526901077236585928670307493093404835840 cos^40(pi
x) + 7138176647796020070696172815635580546725929872119688069120
cos^42(pi x) + 5163151344319737316277157252755746634002149507669688320
cos^44(pi x) + 762636878229081664983911408497930908629549092700160
cos^46(pi x) + 11417857249458099883873822466216978343851458560 cos^48(pi
x) + 4603414393340256051579067113380945854464 cos^50(pi x) +
2535301200456454862343732461568 cos^52(pi x) + 140737488355328 cos^54(pi
x)) / sin^57(pi x)
for a negative non-integer, the sine formed on d = x -
round(x), exact in long double, and the cosine as sin(pi (1/2 - |d|)),
exact at d = +-1/2 (the (-1)^round(x) signs of cos(pi x) and
sin^57(pi x) cancel in the quotient, so cos(pi d) and sin(pi d) stand
in for cos(pi x) and sin(pi x) exactly), so the pole distance beside a
negative integer and the phase at a large negative half-integer stay
exact, rounded once at the end, with the overflow beside a pole
clamped at the exact midpoint past DBL_MAX on both sides. The
reflection's two terms cancel at the one root in each negative
interval; there psi56(1 - x) is at most |psi56(1)|, about 7.110e74, in
magnitude (and under |psi56(2)|, about 4.934e57, past the first
interval), so the cancellation's absolute floor is a few long-double
ulps of that and no relative claim stands at the root itself. At a
negative half-integer the cosine is exactly zero and the value is
psi56(1 - x), falling away at once (at -9.5, -4.431228077496553e16; at
-100.5, -7.178601446383184e-40). Specials as the interpreter:
psi(56, +-0) is -Inf, psi(56, x) at a negative integer is -Inf,
psi(56, Inf) is -0, psi(56, -Inf) is -Inf, and a NaN input keeps its
sign. Sweep: 200,000 seeded points (seed 87256, 20,000 in each regime)
across central positive, (0, 2), tiny positive with subnormal-adjacent
inputs, large positive, negative central, near-pole, large negative,
negative half-integer, near-zero and positive integer/half regimes,
the shipped helper extracted from aot.py and built with cc -O2 -lm;
20,000 of them (every tenth) checked against mpmath polygamma(56, x)
at 60 digits (the exact reflection identity with sin(pi d) and the
cosine formed as sin(pi (1/2 - |d|)) directly at 60 digits for
x < -100 and at negative half-integers, where mpmath's direct
polygamma is O(|x|) or worse and at a negative half-integer past -2.5
answers a spurious constant that moves with the working precision --
cross-checked against the direct form on 200 points in (-100, 0),
half-integers excluded, to 6.30e-60 relative, the asymptotic series at
60 digits for x > 1000, cross-checked against the direct form on 200
points in (1000, 1e6) to 4.19e-60 relative, and the exact recurrence
shift for |x| < 0.01, cross-checked on 200 points to 1.52e-61
relative), 19,890 exact and the rest 1 ulp, none over; the remaining
180,000 were not individually mpmath-checked. On the 18,884 checked
points with x >= -2e6 the interpreter (scipy) differs on 12,262, is
over 1 ulp on 6,670 and at worst 4,901,617,301,091,996,195 ulp off (at
x = -997288.5, its constant -6.526299075209673e+64 against the true
-1.4780975460065012e-263); the other 1,116 checked points sit at
x < -2e6, where scipy's polygamma is O(|x|) and was not called:
measured on this machine scipy psi(56, -1000000.5) answers
-6.526299075209673e+64 in 0.104 s, at -10000000.5 in 1.194 s, at
-100000000.5 in 11.823 s, and gives no answer within a 12 s timeout
at -1000000000.5, so a large negative argument effectively hangs the
interpreter where the compiled form answers at once; that constant
is its answer at every negative half-integer, where the true value
is psi56(1 - x) and falls away at once -- even at -9.5 it answers
that constant against the true -4.431228077496553e16, and at -0.5 it
is within 2 ulp of the true psi56(1.5), -6.526299075209671e+64. One
more interpreter defect catalogued, not hidden: psi(56, 1+0i) answers
-7.109985878048635e+74+0j as an object-array complex, so run_aot's
interpreter fallback float() raises TypeError on that form (the
compiled form never sees a complex operand). The interpreter's
behaviour is unchanged. The step-707, step-711, step-715, step-719,
step-723, step-727, step-731, step-735, step-739, step-743, step-747,
step-751, step-755, step-759, step-763, step-767, step-771, step-775,
step-779, step-783, step-787, step-791, step-795, step-799, step-803,
step-807, step-811, step-815, step-819, step-823, step-827, step-831,
step-835, step-839, step-843, step-848, step-852, step-856, step-860,
step-864, step-868
guards' pins that psi(56, 2) stays with the interpreter are superseded
by this step and moved to psi(57, 2) in those files.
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
class TestAotPsi56_872(unittest.TestCase):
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
        # (mpmath polygamma(55, x) at 60 digits
        # on the exact double arguments; at a
        # negative half-integer the reflection
        # value psi56(1 - x)), ulp=1 where the
        # compiled form may sit 1 ulp off.
        for src, want, ulp in (
                ("r=psi(56,1);",
                 -7.109985878048635e+74, 1),
                ("r=psi(56,2);",
                 -4.933543767058668e+57, 1),
                ("r=psi(56,0.5);",
                 -1.0246569520316583e+92, 1),
                ("r=psi(56,-0.5);",
                 -6.526299075209671e+64, 1),
                ("r=psi(56,0.1);",
                 -7.109985878048611e+131, 1),
                ("r=psi(56,-0.1);",
                 7.109985878048611e+131, 1),
                ("r=psi(56,3);",
                 -4.528530029138145e+47, 1),
                ("r=psi(56,-1.5);",
                 -1.4766863004709143e+52, 1),
                ("r=psi(56,-2.5);",
                 -6.918157915688721e+43, 1),
                ("r=psi(56,10);",
                 -7.141286562902463e+17, 1),
                ("r=psi(56,16);",
                 -1702406.8586992389, 1),
                ("r=psi(56,15.5);",
                 -10364134.745249666, 1),
                ("r=psi(56,20);",
                 -5.262741194675485, 1),
                ("r=psi(56,22);",
                 -0.023445687325230308, 1),
                ("r=psi(56,24);",
                 -0.00016785255093078091, 1),
                ("r=psi(56,26);",
                 -1.789508801579182e-06, 1),
                ("r=psi(56,27);",
                 -2.104878092203002e-07, 1),
                ("r=psi(56,28);",
                 -2.677722381980837e-08, 1),
                ("r=psi(56,29);",
                 -3.663977287653653e-09, 1),
                ("r=psi(56,30);",
                 -5.365814206572592e-10, 1),
                ("r=psi(56,100);",
                 -1.6587211090322327e-39, 1),
                ("r=psi(56,0.001);",
                 -7.109985878048626e+245, 1),
                ("r=psi(56,1e6);",
                 -1.2696758856329421e-263, 1),
                ("r=psi(56,-1000000.5);",
                 -1.2695692373645016e-263, 1),
                ("r=psi(56,-1000000000.5);",
                 -0.0, 0),
                ("r=psi(56,1e-7);",
                 -math.inf, 0),
                ("r=psi(56,-1e-7);",
                 math.inf, 0),
                ("r=psi(56,123.456);",
                 -1.1854514627602484e-44, 1),
                ("r=psi(56,-3.7);",
                 -4.5285296868039054e+104, 1),
                ("r=psi(56,0.25);",
                 -1.4766862935527566e+109, 1),
                ("r=psi(56,-0.25);",
                 1.4766862935527566e+109, 1),
                ("r=psi(56,0);",
                 -math.inf, 0),
                ("r=psi(56,-0);",
                 -math.inf, 0),
                ("r=psi(56,-1);",
                 -math.inf, 0),
                ("r=psi(56,-2);",
                 -math.inf, 0),
                ("r=psi(56,5e-324);",
                 -math.inf, 0),
                ("r=psi(56,-5e-324);",
                 math.inf, 0),
                ("r=psi(56,1e-60);",
                 -math.inf, 0),
                ("r=psi(56,-1e-60);",
                 math.inf, 0)):
            self.check(src, want, ulp=ulp)
        self.check("r=psi(56,0/0);")
        self.check("r=psi(56,1/0);", -0.0)
        self.check("r=psi(56,-1/0);", -math.inf)
        # The one-argument psi(56) is the
        # digamma, still compiled.
        self.check("r=psi(56);", 4.016396547024555,
                   ulp=1)

    def test_negative_half_integers(self):
        # At a negative half-integer the cosine
        # in the reflection is exactly zero and
        # the value is psi56(1 - x), falling
        # away at once; the interpreter
        # answers -6.526299075209673e+64 at
        # every negative half-integer, in
        # O(|x|) time, catalogued in the
        # header.
        for src, want in (
                ("r=psi(56,-9.5);",
                 -4.431228077496553e+16),
                ("r=psi(56,-100.5);",
                 -7.178601446383184e-40),
                ("r=psi(56,-1000.5);",
                 -1.200368882000956e-95)):
            self.check(src, want, ulp=1)
        interp = float(run_source(
            "r=psi(56,-9.5);").env["r"].ravel()[0])
        self.assertEqual(interp,
                         -6.526299075209673e+64)

    def test_array_forms(self):
        # Array variable as the second
        # operand, in place, a matrix shape
        # preserved, an empty array.
        self.check("a=[1 2]; b=psi(56,a); r=b(2);",
                   -4.933543767058668e+57, ulp=1)
        self.check("a=[0.5;1]; b=psi(56,a); r=b(2);",
                   -7.109985878048635e+74, ulp=1)
        self.check("a=[1 2;0.5 3]; b=psi(56,a);"
                   " r=b(2,2);", path="compiled")
        # In place twice; the first call's
        # results feed the second, so
        # agreement with the interpreter
        # within the harness's 64 ulp is the
        # check.
        self.check("a=[-0.1 -0.25]; b=psi(56,a);"
                   " b=psi(56,b); r=b(1);",
                   path="compiled")
        self.check("a=zeros(0,3); b=psi(56,a);"
                   " r=size(b,2);", 3.0)
        # The order-55 through order-2,
        # trigamma and digamma array forms
        # still compile.
        for order in range(55, 0, -1):
            self.check(f"a=[1 2]; b=psi({order},a);"
                       " r=b(1);", path="compiled")
        self.check("a=[1 2]; b=psi(a); r=b(1);",
                   path="compiled")
        # A nested array expression, a
        # literal array and a logical array
        # stay with the interpreter.
        self.check("a=[1 2]; b=psi(56,a+1); r=b(1);",
                   path="interpreter")
        self.check("b=psi(56,[1 2]); r=b(2);",
                   path="interpreter")
        self.check("a=[true false]; b=psi(56,a);"
                   " r=b(1);", path="interpreter")

    def test_fallbacks_and_errors(self):
        # Other orders, a non-literal order, a
        # complex or logical operand stay with
        # the interpreter and its exact
        # answers.
        self.check("r=psi(0,2);", path="interpreter")
        self.check("r=psi(85,2);", path="interpreter")
        self.check("r=psi(56,2);")  # compiled since step 872
        self.check("r=psi(55,2);")  # compiled since step 868
        self.check("r=psi(54,2);")  # compiled since step 864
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
        self.check("k=56; r=psi(k,2);",
                   path="interpreter")
        self.check("r=psi(28+28,2);",
                   path="interpreter")
        self.check("r=psi(+56,2);",
                   path="interpreter")
        self.check("r=psi(56,true);",
                   path="interpreter")
        self.check("r=psi(true,2);",
                   path="interpreter")
        # psi(56, 1+0i) stays with the
        # interpreter, whose scipy answer
        # comes back as an object-array
        # complex with zero imaginary part,
        # so run_aot's interpreter fallback
        # float() raises TypeError on it
        # (catalogued in the header); the
        # interpreter's own answer is
        # checked directly.
        interp = run_source(
            "r=psi(56,1+0i);").env["r"].ravel()[0]
        self.assertEqual(
            complex(interp),
            complex(-7.109985878048635e+74, 0.0))
        with self.assertRaises(TypeError):
            run_aot("r=psi(56,1+0i);", "r")
        self.check("r=psi(56,1+1i);",
                   path="interpreter")
        for src in ("r=psi('a',2);",
                    "r=psi(56,'a');",
                    "r=psi();",
                    "r=psi(56,2,3);",
                    "r=psi(-1,2);",
                    "r=psi(1.5,2);",
                    "r=psi(56+0i,2);",
                    "a=[1 2]; b=psi(a,2); r=b(1);",
                    "[a,b]=psi(56,2); r=a;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        self.check("psi=[10 20 30]; r=psi(2);", 20.0)

    def test_standalone(self):
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi56-872-sa-") as td:
            out = os.path.join(td, "prog")
            build_standalone(
                "disp(psi(56,1)), disp(psi(56,2)),"
                " disp(psi(56,0.5)), disp(psi(56,0))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(
                run.stdout.strip().splitlines(),
                ['-710998587804863481025438135085696633485732409534385895375283304551881375744',
                 '-4933543767058668327525891377601319386318101192787579895808',
                 '-102465695203165825751021934814384630364742734378265647260449240066948522532869730869620768768',
                 "-Inf"])
            build_standalone(
                "a=[1 2]; b=psi(56,a); disp(b(2))",
                out)
            run = subprocess.run([out], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(),
                             '-4933543767058668327525891377601319386318101192787579895808')

    _FOLD = (" c=mod(floor(pow2(y+10,10)),2147483647);"
             " h=mod(h*1000003+c,2147483647);")

    def test_seeded_batch(self):
        # 10,000 cases in each regime; the
        # fold quantizes to 1/1024, far above
        # the interpreter gap at these
        # arguments, so the fold agrees.
        for expr in ("x=20.11+mod(s,1793)/1000;"
                     " y=psi(56,x);",
                     "x=21.11+mod(s,179)/1000;"
                     " y=psi(56,x);",
                     "x=20.11+mod(s,179)/100;"
                     " y=psi(56,x);"):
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
               " s=s+psi(56,0.11+mod(k,179)/250);"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-psi56-872-") as td:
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
        print(f"psi(56,x) hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
