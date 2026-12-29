#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 841 Mixed-Signal Blockset compat
(Lane 1).

D1-D8 from fuzz838-fa.md, half-closed honestly in
ext_compat841.py: 8 new documented MathWorks plain
names from the seventeen-name step-838 remainder --
adeinfo2msa, msaSessionUpdate, clockJitterMeasure,
lockTimeMeasure, lowpassResample, interpExtrap,
laplace2sos, ac0Reader; absence of all seventeen
verified against mr.BUILTINS before building, total
6561 at the check -- plus 8 overrides of the step-838
names; this file adds exactly 8 names.  Sources (from
the step-838 catalog, read 2026-12-28): Measurements
and Testbenches page (se.mathworks.com/help/releases/
R2023a/msblks/measurement-and-testbenches.html) for
the measurement/calibration functions and
adeinfo2msa/msaSessionUpdate; Analysis and
Optimization page (mathworks.com/help/msblks/
analysis-and-optimization-using-matlab.html) for
clockJitterMeasure, lockTimeMeasure, lowpassResample,
interpExtrap, laplace2sos, ac0Reader; Simscape
Automation CLI page and optimizeDesign page and the
Mixed-Signal Blockset index for the remainder names.
Nine documented names stay in the labelled remainder,
unbuilt: tr0Reader, sw0Reader, msbOptimizer,
cktconfig, cktoperpoint, cktssmodel, cktzpk, ssc2cw,
circuitWizard.  The step-838 fuzz basket is preserved
exactly, including argument counts, and only real
measurable behaviour and honest fields were added.
No success is faked: Launched/Connected are always 0,
no waveform or spectrum is measured, no PLL, ADC or
DAC is simulated, no Cadence or HSpice data is read
and no MSA session is created or updated.  The
setters really store in this process's compat
registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (JitterRatio, JitterPercent, LockTime,
Nyquist, CutoffRatio, ExtrapolatedValue,
OmegaSquared, name/record counts).  D1 half: Message,
real Kind/Mode/Engine text and compat counts; single
outputs stay registry structs, not the documented
measurement results (pinned).  D2 half: honest zero
HasPhaseNoiseProfile, real NumSamples echo and compat
store; no phase-noise profile measured (pinned).
D3 half: honest zero HasJitterResult, real
NumFrequencyPoints echo and compat store; no RMS
jitter returned (pinned).  D4 half: honest zero
HasInlDnlResult, real NumCodes echo and compat store;
no INL/DNL measured (pinned).  D5 half: honest zero
HasAdcCalibration/HasDacCalibration, real NumSamples
echoes and compat store; no offset/gain removed or
compensated (pinned).  D6 half: honest zero
HasTimingResult, real NumSamples echoes and compat
store; no rise/fall/duty cycle measured (pinned).
D7 half: honest zero NumNameValuePairs and compat
store; documented waveform/spectrum/name-value
options not taken (pinned).  D8 half: eight plain
documented names built and storing in the compat
registry and computing on data, nine documented names
still absent; nothing launched or connected (pinned).
Labelled guesses are in the ext_compat841.py
docstring.
"""
import math
import random
import unittest

import numpy as np

import mr

NEW = ("adeinfo2msa msaSessionUpdate "
       "clockJitterMeasure lockTimeMeasure "
       "lowpassResample interpExtrap laplace2sos "
       "ac0Reader").split()
OVERRIDES = ("phaseNoiseMeasure phaseNoiseToJitter "
             "inldnl calibrateADC calibrateDAC "
             "timeDomainSignal2RiseTime "
             "timeDomainSignal2FallTime "
             "timeDomainSignal2DutyCycle").split()
REMAINING = ("tr0Reader sw0Reader msbOptimizer "
             "cktconfig cktoperpoint cktssmodel "
             "cktzpk ssc2cw circuitWizard").split()
REJECTED = ("adeinfo2msas msaSessionUpdates "
            "clockJitterMeasures lockTimeMeasures "
            "lowpassResamples interpExtraps "
            "laplace2soss ac0Readers Adeinfo2msa "
            "ClockJitterMeasure laplace2SOS "
            "AC0Reader").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat841(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 8)
        self.assertEqual(len(OVERRIDES), 8)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_d1_message_and_kind(self):
        e = env(
            "a=inldnl(841101,4);"
            " b=calibrateDAC(841101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs];")
        np.testing.assert_allclose(
            val(e), [1, 6, 7, 19, 0, 0, 1, 1, 2,
                     14, 9, 0, 2, 4, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_phase_noise_fields(self):
        e = env(
            "a=phaseNoiseMeasure(841102,3);"
            " s=[a.HasPhaseNoiseProfile a.NumSamples"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 841102, 0, 1, 2, 10, 7],
            rtol=1e-12, atol=1e-12)

    def test_d3_jitter_fields(self):
        e = env(
            "a=phaseNoiseToJitter(841103,2);"
            " s=[a.HasJitterResult"
            " a.NumFrequencyPoints a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 841103, 0, 1, 2, 6, 7],
            rtol=1e-12, atol=1e-12)

    def test_d4_inl_dnl_fields(self):
        e = env(
            "a=inldnl(841104,4);"
            " s=[a.HasInlDnlResult a.NumCodes"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 841104, 0, 1, 2, 6, 7],
            rtol=1e-12, atol=1e-12)

    def test_d5_calibration_fields(self):
        e = env(
            "a=calibrateADC(841105,4);"
            " b=calibrateDAC(841105,4);"
            " s=[a.HasAdcCalibration a.NumSamples"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasDacCalibration b.NumSamples"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 841105, 0, 1, 2, 14,
                     0, 841105, 0, 2, 4, 14],
            rtol=1e-12, atol=1e-12)

    def test_d6_timing_fields(self):
        e = env(
            "a=timeDomainSignal2RiseTime(841106,5);"
            " b=timeDomainSignal2FallTime(841106,5);"
            " c=timeDomainSignal2DutyCycle(841106,5);"
            " s=[a.HasTimingResult a.NumSamples"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasTimingResult b.NumSamples"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " c.HasTimingResult c.NumSamples"
            " c.Connected c.NumCompatSettings"
            " c.TotalNumModels length(c.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 841106, 0, 1, 2, 8,
                     0, 841106, 0, 2, 4, 8,
                     0, 841106, 0, 3, 6, 9],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=phaseNoiseMeasure(841107,2);"
            " b=timeDomainSignal2DutyCycle(841108,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 9)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        lock = 2.5e-6 * math.log(250.0)
        omega2 = (2.0 * math.pi * 3.0e6) ** 2
        e = env(
            "a=adeinfo2msa('sess841a',841201);"
            " b=msaSessionUpdate('sess841b',841202);"
            " c=clockJitterMeasure(2e-9,5e-12);"
            " d=lockTimeMeasure(2.5e-6,250);"
            " e=lowpassResample(4e9,5e8);"
            " f=interpExtrap(3.5,6);"
            " g=laplace2sos(3e6,0.65);"
            " h=ac0Reader('sim841.ac0',841203);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected"
            " a.SessionNameLength a.NumRecords"
            " a.HasAdeData a.SessionCreated"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected"
            " b.SessionNameLength b.NumUpdates"
            " b.HasSession b.SessionCreated"
            " length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.Period"
            " c.Jitter c.JitterRatio c.JitterPercent"
            " c.HasWaveform length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.TimeConstant"
            " d.ErrorRatio d.LockTime d.HasPll"
            " length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.SampleRate"
            " e.Cutoff e.Nyquist e.CutoffRatio"
            " e.Resampled length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.X f.Slope"
            " f.ExtrapolatedValue f.HasWaveform"
            " length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.PoleFrequency"
            " g.DampingRatio g.OmegaSquared g.HasSos"
            " length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected"
            " h.FileNameLength h.NumPoints h.FileRead"
            " h.HasSpectrum length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 8, 841201, 0, 0, 10,
             1, 1, 0, 0, 8, 841202, 0, 0, 13,
             1, 1, 0, 0, 2e-9, 5e-12, 0.0025, 0.25,
             0, 11,
             1, 1, 0, 0, 2.5e-6, 250, lock, 0, 8,
             1, 1, 0, 0, 4e9, 5e8, 2e9, 0.125, 0, 15,
             1, 1, 0, 0, 3.5, 6, 21, 0, 12,
             1, 1, 0, 0, 3e6, 0.65, omega2, 0, 10,
             1, 1, 0, 0, 10, 841203, 0, 0, 7],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=adeinfo2msa(123,3);"
                " s=h.SessionNameLength;",
                "h=adeinfo2msa('',3);"
                " s=h.SessionNameLength;",
                "h=adeinfo2msa('a',-1); s=h.NumRecords;",
                "h=msaSessionUpdate('a',1.5);"
                " s=h.NumUpdates;",
                "h=clockJitterMeasure(0,1e-12);"
                " s=h.JitterRatio;",
                "h=clockJitterMeasure(1e-9,-1);"
                " s=h.JitterRatio;",
                "h=clockJitterMeasure(1e-9);"
                " s=h.JitterRatio;",
                "h=lockTimeMeasure(0,100); s=h.LockTime;",
                "h=lockTimeMeasure(1e-6,1);"
                " s=h.LockTime;",
                "h=lowpassResample(0,1e8); s=h.Nyquist;",
                "h=lowpassResample(1e9,-1);"
                " s=h.Nyquist;",
                "h=interpExtrap('x',4);"
                " s=h.ExtrapolatedValue;",
                "h=interpExtrap(2.5);"
                " s=h.ExtrapolatedValue;",
                "h=laplace2sos(0,0.7); s=h.OmegaSquared;",
                "h=laplace2sos(1e6,-0.7);"
                " s=h.OmegaSquared;",
                "h=ac0Reader(123,101);"
                " s=h.FileNameLength;",
                "h=ac0Reader('a.ac0',-1); s=h.NumPoints;",
                "h=inldnl(0,4); s=h.Stored;",
                "h=calibrateADC(2,-1); s=h.Stored;"):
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
                    bad = [i for i in range(w.size)
                           if not np.isclose(
                               g[i], w[i], rtol=tol,
                               atol=1e-10)]
                    print("mismatch idx", bad,
                          [(float(g[i]), float(w[i]))
                           for i in bad])

        def basket(code, dim1, dim2, count,
                   kind, mode, specific):
            # step-838 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("MixedSignalBlockset"),
                    1, count, 2 * count, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 1,
                    len(kind),
                    len("MixedSignalBlockset"),
                    1] + specific

        sess = "sess841x"
        fname = "sim841x.ac0"

        for si, seed in enumerate((841, 1841, 2841)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 940000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                num_records = 600000 + si * 1000 + case
                num_updates = 610000 + si * 1000 + case
                period = (1.0 + si * 0.5 + case * 0.01) \
                    * 1e-9
                jitter = (1.0 + case * 0.1) * 1e-12
                tau = (1.0 + si + case * 0.01) * 1e-6
                ratio = 10.0 + case
                rate = (1.0 + si * 0.5 + case * 0.01) \
                    * 1e9
                cutoff = (1.0 + case * 0.1) * 1e8
                x = 1000.0 + si * 100 + case
                slope = 2.0 + case * 0.01
                freq = (1.0 + si + case * 0.01) * 1e6
                damp = 0.5 + case * 0.001
                num_points = 620000 + si * 1000 + case
                want = (
                    basket(1, m, p, 1, "PhaseNoise",
                           "Measure", [0, m])
                    + basket(2, m, p, 2, "Jitter",
                             "Convert", [0, m])
                    + basket(3, m, p, 3, "InlDnl",
                             "Measure", [0, m])
                    + basket(4, m, p, 4,
                             "AdcCalibration",
                             "Calibrate", [0, m])
                    + basket(5, m, p, 5,
                             "DacCalibration",
                             "Calibrate", [0, m])
                    + basket(6, m, p, 6, "RiseTime",
                             "Measure", [0, m])
                    + basket(7, m, p, 7, "FallTime",
                             "Measure", [0, m])
                    + basket(8, m, p, 8, "DutyCycle",
                             "Measure", [0, m])
                    + new_row(9, 2, len(sess),
                              num_records, 2, [sess], 0,
                              "AdeSession",
                              [len(sess), num_records,
                               0, 0])
                    + new_row(10, 2, len(sess),
                              num_updates, 2, [sess], 0,
                              "SessionUpdate",
                              [len(sess), num_updates,
                               0, 0])
                    + new_row(11, 2, period, jitter, 2,
                              [], 0, "ClockJitter",
                              [period, jitter,
                               jitter / period,
                               100.0 * jitter / period,
                               0])
                    + new_row(12, 2, tau, ratio, 2,
                              [], 0, "LockTime",
                              [tau, ratio,
                               tau * math.log(ratio), 0])
                    + new_row(13, 2, rate, cutoff, 2,
                              [], 0, "LowpassResample",
                              [rate, cutoff, rate / 2.0,
                               cutoff / rate, 0])
                    + new_row(14, 2, x, slope, 2, [], 0,
                              "InterpExtrap",
                              [x, slope, x * slope, 0])
                    + new_row(15, 2, freq, damp, 2, [],
                              0, "LaplaceSos",
                              [freq, damp,
                               (2.0 * math.pi * freq)
                               ** 2, 0])
                    + new_row(16, 2, len(fname),
                              num_points, 2, [fname], 0,
                              "Ac0File",
                              [len(fname), num_points,
                               0, 0]))
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasPhaseNoiseProfile a.NumSamples",
                    "b.HasJitterResult"
                    " b.NumFrequencyPoints",
                    "c.HasInlDnlResult c.NumCodes",
                    "d.HasAdcCalibration d.NumSamples",
                    "e.HasDacCalibration e.NumSamples",
                    "f.HasTimingResult f.NumSamples",
                    "g.HasTimingResult g.NumSamples",
                    "h.HasTimingResult h.NumSamples"]
                fields = " ".join(
                    ov.format(v=v) + " " + spec
                    for v, spec in zip("abcdefgh",
                                       specifics))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.SessionNameLength i.NumRecords"
                    " i.HasAdeData i.SessionCreated",
                    "j.SessionNameLength j.NumUpdates"
                    " j.HasSession j.SessionCreated",
                    "k.Period k.Jitter k.JitterRatio"
                    " k.JitterPercent k.HasWaveform",
                    "l.TimeConstant l.ErrorRatio"
                    " l.LockTime l.HasPll",
                    "m.SampleRate m.Cutoff m.Nyquist"
                    " m.CutoffRatio m.Resampled",
                    "n.X n.Slope n.ExtrapolatedValue"
                    " n.HasWaveform",
                    "o.PoleFrequency o.DampingRatio"
                    " o.OmegaSquared o.HasSos",
                    "p.FileNameLength p.NumPoints"
                    " p.FileRead p.HasSpectrum"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=phaseNoiseMeasure({m},{p});"
                    f" b=phaseNoiseToJitter({m},{p});"
                    f" c=inldnl({m},{p});"
                    f" d=calibrateADC({m},{p});"
                    f" e=calibrateDAC({m},{p});"
                    f" f=timeDomainSignal2RiseTime"
                    f"({m},{p});"
                    f" g=timeDomainSignal2FallTime"
                    f"({m},{p});"
                    f" h=timeDomainSignal2DutyCycle"
                    f"({m},{p});"
                    f" i=adeinfo2msa('{sess}',"
                    f"{num_records});"
                    f" j=msaSessionUpdate('{sess}',"
                    f"{num_updates});"
                    f" k=clockJitterMeasure({period!r},"
                    f"{jitter!r});"
                    f" l=lockTimeMeasure({tau!r},"
                    f"{ratio!r});"
                    f" m=lowpassResample({rate!r},"
                    f"{cutoff!r});"
                    f" n=interpExtrap({x!r},{slope!r});"
                    f" o=laplace2sos({freq!r},{damp!r});"
                    f" p=ac0Reader('{fname}',"
                    f"{num_points});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz841 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=inldnl(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_phase_noise(self):
        e = env("h=phaseNoiseMeasure(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_jitter_conversion(self):
        e = env("h=phaseNoiseToJitter(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_inl_dnl(self):
        e = env("h=inldnl(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_calibration(self):
        e = env("h=calibrateADC(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_timing_measurements(self):
        e = env("h=timeDomainSignal2RiseTime(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_waveform_syntax(self):
        e = env("h=timeDomainSignal2DutyCycle(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=adeinfo2msa('sessA',3);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
