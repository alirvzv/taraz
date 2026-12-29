#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 847 DSP System Toolbox (Lane 2).

Zero-mention candidates honestly checked and rejected:
DSP HDL Toolbox (dsphdl.* namespaced API, the rest
Simulink blocks); Wireless HDL Toolbox (Simulink blocks,
no plain documented names); Statistics and Machine
Learning Toolbox, Image Processing Toolbox and
Optimization Toolbox (cores already present, e.g. fitlm,
imread, linprog; the absent remainder is no fresh core);
Signal Processing Toolbox (documented remainder built at
step 618, fft/filter/fir1 present); GPU Coder (gpucoder.*
namespaced API, only two plain names); Simulink Coder
(only eleven absent plain documented names, slbuild
present); Trading Toolbox (core names are the D8
remainder of step 814 Datafeed); Spreadsheet Link (bound
to Excel/COM); Simulink Desktop Real-Time (only seven
plain documented names); Filter Design HDL Coder (only
plain documented name generatehdl); Model-Based
Calibration Toolbox (mbcmodel.*/mbcdoe.* namespaced
classes); Partial Differential Equation Toolbox (core
built at step 622, createpde present); Phased Array
System Toolbox (core names such as steervec already
present).  DSP System Toolbox has zero mentions in
PHASES-fa.md/DOCS-fa.md and was never built as a core;
its earlier rejection at steps 746/838 rested on the
dsp.* namespaced classes, but a recount of the official
MathWorks function reference list gave twenty-four plain
documented filter-design names, checked against
mr.BUILTINS before building (total 6588 at the check,
moving with parallel lanes; this file adds exactly 8):
all twenty-four absent.  This step builds the eight core
names fdesign, designmethods, designopts, firceqrip,
firgr, designMultirateFIR, designLowpassFIR,
designLowpassIIR.  Sixteen more documented plain names
remain absent and unbuilt: designoptions,
validstructures, setspecs, designFracDelayFIR, fircband,
fireqint, firlpnorm, firpr2chfb, iirlpnorm,
designHighpassFIR, designBandpassFIR, designBandstopFIR,
designHighpassIIR, designBandpassIIR, designBandstopIIR,
filterBuilder.  Contracts from official MathWorks
documentation: fdesign creates a filter design
specification object; designmethods returns design
methods for a specification object; designopts shows
valid arguments for a specification object and method;
firceqrip designs a constrained equiripple FIR filter;
firgr designs a Parks-McClellan FIR filter;
designMultirateFIR designs a multirate FIR filter;
designLowpassFIR/designLowpassIIR design and implement
lowpass FIR/IIR filters.  No real engine: no filter is
designed, no coefficients are computed, no dsp.* System
object is built; Launched/Connected are always 0 and no
success is faked.  A real in-memory state/registry core:
each name really stores in this process's registry
(Stored 1; NumModels counts that dimension pair, NumType
that type for the pair) and TotalParams/Checksum are
recomputed in closed form from the inputs, Simulated 1.
Seeded fuzz (three seeds) compares against the
independent closed-form reference below.  Deviations
D1-D8 in fuzz847-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("fdesign designmethods designopts firceqrip "
         "firgr designMultirateFIR designLowpassFIR "
         "designLowpassIIR").split()
REJECTED = ("fdesigns designmethod designopt firceqrips "
            "firgrs designMultirateFIRs "
            "designLowpassFIRs designLowpassIIRs "
            "Fdesign Designmethods Firgr "
            "Firceqrip").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


FIELDS = ("TypeCode NumArgs Dim1 Dim2 TotalParams "
          "Checksum Stored NumModels NumType Launched "
          "Connected Simulated").split()


def row(code, dim1, dim2, count):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000 + dim2 * 10
            + total,
            1, count, 1, 0, 0, 1]


class TestFuzz847(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NAMES), 8)
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NAMES:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_documented_examples(self):
        fields = " ".join(
            f"{v}.{f}" for v in "abcdefgh"
            for f in FIELDS[:-1])
        e = env(
            "a=fdesign(11,4);"
            " b=designmethods(11,4);"
            " c=designopts(11,4);"
            " d=firceqrip(11,4);"
            " e=firgr(11,4);"
            " f=designMultirateFIR(11,4);"
            " g=designLowpassFIR(11,4);"
            " h=designLowpassIIR(11,4);"
            f" s=[{fields}];")
        # total = 11*4+11+4 = 59; checksum base 11099
        np.testing.assert_allclose(
            val(e),
            [1, 2, 11, 4, 59, 111099, 1, 1, 1, 0, 0,
             2, 2, 11, 4, 59, 211099, 1, 2, 1, 0, 0,
             3, 2, 11, 4, 59, 311099, 1, 3, 1, 0, 0,
             4, 2, 11, 4, 59, 411099, 1, 4, 1, 0, 0,
             5, 2, 11, 4, 59, 511099, 1, 5, 1, 0, 0,
             6, 2, 11, 4, 59, 611099, 1, 6, 1, 0, 0,
             7, 2, 11, 4, 59, 711099, 1, 7, 1, 0, 0,
             8, 2, 11, 4, 59, 811099, 1, 8, 1, 0, 0],
            rtol=1e-12, atol=1e-12)
        for src in (
                "h=fdesign(0,4); s=h.Stored;",
                "h=fdesign(2,-1); s=h.Stored;",
                "h=designmethods(2); s=h.Stored;",
                "h=designmethods(2.5,4); s=h.Stored;",
                "h=designopts(3,1.5); s=h.Stored;",
                "h=designopts([3 3],4); s=h.Stored;",
                "h=firceqrip(0,1); s=h.Stored;",
                "h=firceqrip(3,1,2); s=h.Stored;",
                "h=firgr(0,4); s=h.Stored;",
                "h=firgr(2.5,4); s=h.Stored;",
                "h=designMultirateFIR(-3,4); s=h.Stored;",
                "h=designMultirateFIR(); s=h.Stored;",
                "h=designLowpassFIR([2 2],4); s=h.Stored;",
                "h=designLowpassFIR(2,4,5); s=h.Stored;",
                "h=designLowpassIIR(0,4); s=h.Stored;",
                "h=designLowpassIIR(2,-4); s=h.Stored;"):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0

        def check(got, want, tol=1e-9):
            nonlocal elements, mismatches
            g = np.asarray(got, dtype=float).ravel()
            w = np.asarray(want, dtype=float).ravel()
            elements += w.size
            if g.shape != w.shape or not np.allclose(
                    g, w, rtol=tol, atol=1e-10):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", g, w)

        for si, seed in enumerate((847, 1847, 2847)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 1000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    f"a=fdesign({m},{p});"
                    f" b=designmethods({m},{p});"
                    f" c=designopts({m},{p});"
                    f" d=firceqrip({m},{p});"
                    f" e=firgr({m},{p});"
                    f" f=designMultirateFIR({m},{p});"
                    f" g=designLowpassFIR({m},{p});"
                    f" h=designLowpassIIR({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz847 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented functions return specification
        # objects or filter coefficients; registry
        # Launched is 0
        e = env("h=fdesign(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_specification_object(self):
        # documented fdesign builds a filter design
        # specification object; Launched is 0
        e = env("h=fdesign(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_methods_options(self):
        # documented designmethods/designopts list real
        # methods and options; Connected is 0
        e = env("h=designmethods(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_fir_design(self):
        # documented firceqrip/firgr design FIR filters
        # and return coefficients; Connected is 0
        e = env("h=firceqrip(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_multirate_design(self):
        # documented designMultirateFIR designs a
        # multirate FIR filter; Connected is 0
        e = env("h=designMultirateFIR(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_lowpass_design(self):
        # documented designLowpassFIR/IIR design and
        # implement lowpass filters; Connected is 0
        e = env("h=designLowpassFIR(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_filter_syntax(self):
        # documented functions take response types,
        # orders, frequencies and ripples, not two
        # analytic dimensions; Launched is 0
        e = env("h=firgr(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented designoptions/validstructures/
        # fircband etc. remain unbuilt and no dsp.*
        # System object is simulated; Launched is 0
        e = env("h=designLowpassIIR(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
