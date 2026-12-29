#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 838 Mixed-Signal Blockset (Lane 2).

Zero-mention candidates honestly rejected: Partial
Differential Equation Toolbox (zero in PHASES-fa.md/
DOCS-fa.md, but the core was built at step 622 and
createpde/generateMesh/solvepde are present); Phased
Array System Toolbox (zero, but core names
steervec/sensorcov/rangeangle are already present);
Signal Processing Toolbox (zero, but fft/filter/fir1
are present); DSP System Toolbox (zero, but its core
classes are dsp.* namespaced); GPU Coder (zero, but
its API is gpucoder.* namespaced); Simulink Coder
(zero, but slbuild/rtwrebuild are present);
Model-Based Calibration Toolbox (zero, but its classes
are mbcmodel.*/mbcdoe.* namespaced and its plain names
are object methods); Simscape Multibody (zero, but
only two plain documented import names
smimport/smexportonshape, short of eight).
Mixed-Signal Blockset has zero mentions in both files
and was never built.  From the official MathWorks
documentation twenty-five plain documented names were
counted and checked against mr.BUILTINS before
building (total 6553 at the check, moving with
parallel lanes; this file adds exactly 8): all
twenty-five absent.  This step builds the eight core
measurement/calibration functions phaseNoiseMeasure,
phaseNoiseToJitter, inldnl, calibrateADC,
calibrateDAC, timeDomainSignal2RiseTime,
timeDomainSignal2FallTime, timeDomainSignal2DutyCycle.
Seventeen more documented plain names remain absent
and unbuilt: adeinfo2msa, msaSessionUpdate,
clockJitterMeasure, lockTimeMeasure, lowpassResample,
interpExtrap, laplace2sos, ac0Reader, tr0Reader,
sw0Reader, msbOptimizer, cktconfig, cktoperpoint,
cktssmodel, cktzpk, ssc2cw, circuitWizard.  Contracts
from official MathWorks documentation:
phaseNoiseMeasure measures the phase-noise profile of
a time- or frequency-domain signal;
phaseNoiseToJitter returns RMS phase jitter from
phase-noise data; inldnl measures INL/DNL of data
converters; calibrateADC removes offset/gain errors
from ADC output; calibrateDAC compensates DAC input
for offset/gain errors; the three
timeDomainSignal2* functions measure rise time, fall
time and duty cycle of a time-domain signal.  No real
engine: no waveform or spectrum is measured, no PLL,
ADC or DAC is simulated, no Cadence or HSpice data is
read; Launched/Connected are always 0 and no success
is faked.  A real in-memory state/registry core: each
name really stores in this process's registry (Stored
1; NumModels counts that dimension pair, NumType that
type for the pair) and TotalParams/Checksum are
recomputed in closed form from the inputs, Simulated
1.  Seeded fuzz (three seeds) compares against the
independent closed-form reference below.  Deviations
D1-D8 in fuzz838-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("phaseNoiseMeasure "
         "phaseNoiseToJitter "
         "inldnl "
         "calibrateADC "
         "calibrateDAC "
         "timeDomainSignal2RiseTime "
         "timeDomainSignal2FallTime "
         "timeDomainSignal2DutyCycle").split()
REJECTED = ("phaseNoiseMeasures "
            "phaseNoiseToJitters "
            "inldnls "
            "calibrateADCs "
            "calibrateDACs "
            "timeDomainSignal2RiseTimes "
            "timeDomainSignal2FallTimes "
            "timeDomainSignal2DutyCycles "
            "phasenoisemeasure PhaseNoiseMeasure "
            "INLDNL calibrateadc").split()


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


class TestFuzz838(unittest.TestCase):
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
            "a=phaseNoiseMeasure(11,4);"
            " b=phaseNoiseToJitter(11,4);"
            " c=inldnl(11,4);"
            " d=calibrateADC(11,4);"
            " e=calibrateDAC(11,4);"
            " f=timeDomainSignal2RiseTime(11,4);"
            " g=timeDomainSignal2FallTime(11,4);"
            " h=timeDomainSignal2DutyCycle(11,4);"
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
                "h=phaseNoiseMeasure(0,4); s=h.Stored;",
                "h=phaseNoiseMeasure(2,-1); s=h.Stored;",
                "h=phaseNoiseToJitter(2); s=h.Stored;",
                "h=phaseNoiseToJitter(2.5,4);"
                " s=h.Stored;",
                "h=inldnl(3,1.5); s=h.Stored;",
                "h=inldnl([3 3],4); s=h.Stored;",
                "h=calibrateADC(0,1); s=h.Stored;",
                "h=calibrateADC(3,1,2); s=h.Stored;",
                "h=calibrateDAC(0,4); s=h.Stored;",
                "h=calibrateDAC(2.5,4); s=h.Stored;",
                "h=timeDomainSignal2RiseTime(-3,4);"
                " s=h.Stored;",
                "h=timeDomainSignal2RiseTime();"
                " s=h.Stored;",
                "h=timeDomainSignal2FallTime([2 2],4);"
                " s=h.Stored;",
                "h=timeDomainSignal2FallTime(2,4,5);"
                " s=h.Stored;",
                "h=timeDomainSignal2DutyCycle(0,4);"
                " s=h.Stored;",
                "h=timeDomainSignal2DutyCycle(2,-4);"
                " s=h.Stored;"):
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

        for si, seed in enumerate((838, 1838, 2838)):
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
                    f"a=phaseNoiseMeasure({m},{p});"
                    f" b=phaseNoiseToJitter({m},{p});"
                    f" c=inldnl({m},{p});"
                    f" d=calibrateADC({m},{p});"
                    f" e=calibrateDAC({m},{p});"
                    f" f=timeDomainSignal2RiseTime({m},{p});"
                    f" g=timeDomainSignal2FallTime({m},{p});"
                    f" h=timeDomainSignal2DutyCycle({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz838 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented names return measurement results;
        # registry core Launched is 0
        e = env("h=inldnl(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_phase_noise(self):
        # documented phaseNoiseMeasure measures the
        # phase-noise profile; Launched is 0
        e = env("h=phaseNoiseMeasure(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_jitter_conversion(self):
        # documented phaseNoiseToJitter returns RMS
        # jitter from phase-noise data; Connected is 0
        e = env("h=phaseNoiseToJitter(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_inl_dnl(self):
        # documented inldnl measures converter INL/DNL;
        # Connected is 0
        e = env("h=inldnl(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_calibration(self):
        # documented calibrateADC/calibrateDAC remove
        # offset/gain errors; Connected is 0
        e = env("h=calibrateADC(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_timing_measurements(self):
        # documented timeDomainSignal2* functions
        # measure rise/fall/duty cycle; Connected is 0
        e = env("h=timeDomainSignal2RiseTime(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_waveform_syntax(self):
        # documented functions take waveform/spectrum
        # vectors and options, not two analytic
        # dimensions; Launched is 0
        e = env("h=timeDomainSignal2DutyCycle(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented adeinfo2msa/msbOptimizer/cktconfig
        # etc. remain unbuilt and nothing is simulated;
        # Launched is 0
        e = env("h=calibrateDAC(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
