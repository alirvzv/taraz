#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 833 Signal Integrity compat (Lane 1).

D1-D8 from fuzz830-fa.md, half-closed honestly in
ext_compat833.py: 8 new documented MathWorks plain
names -- the seven unbuilt remainder names of step 830
plus openSignalIntegrityKit, because that remainder
held only seven names; absence of all eight verified
against mr.BUILTINS before building, total 6529 at the
check -- SignalIntegrityState,
SignalIntegritySolutionSpace, bathtub, makeWave, sndr,
plotStateye, plotAveragingResults,
openSignalIntegrityKit, plus 8 overrides of the
step-830 names; this file adds exactly 8 names.
Sources read 2026-12-28: Signal Integrity reference
list (ch.mathworks.com/help/signal-integrity/
referencelist.html) for the state/solution-space
objects, bathtub curves, makeWave, sndr, plotStateye
and plotAveragingResults; serial-link reference list
(jp.mathworks.com/help/signal-integrity/
referencelist.html) for the sheet state and solution
space objects; command-line analysis page
(in.mathworks.com/help/releases/R2026b/
signal-integrity/signal-integrity-analysis.html) for
tdr/sndr/makeWave/plotStateye/plotAveragingResults;
openSignalIntegrityKit page (www.mathworks.com/help/
signal-integrity/ref/opensignalintegritykit.html) for
downloading, extracting and opening a kit into a
project folder, since R2021b.  Eight documented names
stay in the labelled remainder, unbuilt:
plotDataPattern, plotLPFR, plotMPFR4, plotSigmaNoise,
plotVLik, plotWaveResampled, plotInputs, validateWave.
The step-830 fuzz basket is preserved exactly,
including argument counts, and only real measurable
behaviour and honest fields were added.  No success is
faked: Launched/Connected are always 0, no project or
link designer is opened, no SPICE or IBIS-AMI
simulation runs, no Touchstone file is read, nothing
is plotted and no kit is downloaded, extracted or
opened.  The setters really store in this process's
compat registry (Stored 1, NumCompatSettings,
TotalNumModels) and bathtub/makeWave/sndr/
plotStateye/plotAveragingResults really compute on
their inputs (QFactor, BerApprox, NumSamples,
MeanLevel, SndrDb, EyeArea, AveragedSigma).
D1 half: Message, real Kind/Mode/Engine text and
compat counts; single outputs stay registry structs,
not the documented project/interface/sheet/simulation/
waveform objects or eye/TDR results (pinned).  D2
half: honest zero HasProject and compat store; no
serial/parallel link project created (pinned).  D3
half: honest zero HasProjectObject/HasInterfaceObject/
HasSheetObject and compat store; not connected to real
project data (pinned).  D4 half: honest zero
HasSimulationObject/HasWaveformObject and compat
store; no results table or waveform (pinned).  D5
half: real NumStepResponses/NumSamples echoes, honest
zero HasStatisticalEye and compat store; no statistical
eye built (pinned).  D6 half: real NumPorts/NumSamples
echoes, honest zero HasTouchstoneFile and compat
store; no S-parameters read (pinned).  D7 half: honest
zero NumNameValuePairs and compat store; documented
project-name/parent-object/name-value options not
taken (pinned).  D8 half: eight plain documented names
built and storing in the compat registry, five of them
really computing on data, eight documented names still
absent; nothing launched or connected (pinned).
Labelled guesses are in the ext_compat833.py
docstring.
"""
import math
import random
import unittest

import numpy as np

import mr

NEW = ("SignalIntegrityState "
       "SignalIntegritySolutionSpace bathtub makeWave "
       "sndr plotStateye plotAveragingResults "
       "openSignalIntegrityKit").split()
OVERRIDES = ("newSignalIntegrityProject "
             "SignalIntegrityProject "
             "SignalIntegrityInterface "
             "SignalIntegritySheet "
             "SignalIntegritySimulation "
             "SignalIntegrityWaveform "
             "estimateStateye tdr").split()
REMAINING = ("plotDataPattern plotLPFR plotMPFR4 "
             "plotSigmaNoise plotVLik plotWaveResampled "
             "plotInputs validateWave").split()
REJECTED = ("SignalIntegrityStates "
            "SignalIntegritySolutionSpaces bathtubs "
            "makeWaves sndrs plotStateyes "
            "plotAveragingResultss "
            "openSignalIntegrityKits Bathtub MakeWave "
            "Sndr Tdr").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat833(unittest.TestCase):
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
            "a=newSignalIntegrityProject(833101,4);"
            " b=SignalIntegrityProject(833101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs];")
        np.testing.assert_allclose(
            val(e), [1, 11, 6, 22, 0, 0, 1, 1, 2,
                     13, 6, 0, 2, 4, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_new_project_fields(self):
        e = env(
            "a=newSignalIntegrityProject(833102,3);"
            " s=[a.TypeCode a.HasProject a.Launched"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [1, 0, 0, 1, 2, 11, 6],
            rtol=1e-12, atol=1e-12)

    def test_d3_object_hierarchy_fields(self):
        e = env(
            "a=SignalIntegrityProject(833103,2);"
            " b=SignalIntegrityInterface(833103,2);"
            " c=SignalIntegritySheet(833103,2);"
            " s=[a.HasProjectObject a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind)"
            " b.HasInterfaceObject b.Connected"
            " b.NumCompatSettings b.TotalNumModels"
            " length(b.Kind)"
            " c.HasSheetObject c.Connected"
            " c.NumCompatSettings c.TotalNumModels"
            " length(c.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 0, 1, 2, 13,
                     0, 0, 2, 4, 15,
                     0, 0, 3, 6, 11],
            rtol=1e-12, atol=1e-12)

    def test_d4_simulation_waveform_fields(self):
        e = env(
            "a=SignalIntegritySimulation(833104,4);"
            " b=SignalIntegrityWaveform(833104,4);"
            " s=[a.HasSimulationObject a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind)"
            " b.HasWaveformObject b.Connected"
            " b.NumCompatSettings b.TotalNumModels"
            " length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 0, 1, 2, 16,
                     0, 0, 2, 4, 14],
            rtol=1e-12, atol=1e-12)

    def test_d5_estimate_stateye_fields(self):
        e = env(
            "a=estimateStateye(833105,4);"
            " s=[a.TypeCode a.NumStepResponses"
            " a.NumSamples a.HasStatisticalEye"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [7, 833105, 4, 0, 0, 1, 2, 14, 8],
            rtol=1e-12, atol=1e-12)

    def test_d6_tdr_fields(self):
        e = env(
            "a=tdr(833106,5);"
            " s=[a.TypeCode a.NumPorts a.NumSamples"
            " a.HasTouchstoneFile a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [8, 833106, 5, 0, 0, 1, 2, 23, 12],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=SignalIntegritySheet(833107,2);"
            " b=tdr(833108,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 8)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        ber = 0.5 * math.erfc(7.0 / math.sqrt(2.0))
        e = env(
            "a=SignalIntegrityState('sheet833',833201);"
            " b=SignalIntegritySolutionSpace("
            "'sheet833',833202);"
            " c=bathtub(0.123,0.861);"
            " d=makeWave('10110101',7);"
            " e=sndr(10000,1);"
            " f=plotStateye(0.8,0.6);"
            " g=plotAveragingResults(16,0.4);"
            " h=openSignalIntegrityKit("
            "'PCIe_Gen5_NVMe','proj833');"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected a.SheetNameLength"
            " a.StateIndex a.HasStateObject"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.SheetNameLength"
            " b.NumSolutions b.HasSolutionSpaceObject"
            " length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.Sigma c.Margin"
            " c.QFactor c.BerApprox c.Plotted"
            " length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.NumSymbols"
            " d.SamplesPerSymbol d.NumSamples"
            " d.MeanLevel d.HasWaveform length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.SignalPower"
            " e.NoiseDistortionPower e.PowerRatio"
            " e.SndrDb e.HasSndrObject length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.EyeHeight"
            " f.EyeWidth f.EyeArea f.AspectRatio"
            " f.Plotted length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.NumAverages"
            " g.Sigma g.AveragedSigma"
            " g.VarianceReduction g.Plotted"
            " length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.KitNameLength"
            " h.FolderLength h.Downloaded h.Extracted"
            " h.Opened length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 8, 833201, 0, 11,
             1, 1, 0, 0, 8, 833202, 0, 19,
             1, 1, 0, 0, 0.123, 0.861, 7.0, ber, 0, 12,
             1, 1, 0, 0, 8, 7, 56, 0.625, 0, 21,
             1, 1, 0, 0, 10000, 1, 10000, 40, 0, 10,
             1, 1, 0, 0, 0.8, 0.6, 0.48, 0.75, 0, 18,
             1, 1, 0, 0, 16, 0.4, 0.1, 16, 0, 20,
             1, 1, 0, 0, 14, 7, 0, 0, 0, 18],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=SignalIntegrityState(123);"
                " s=h.SheetNameLength;",
                "h=SignalIntegrityState('');"
                " s=h.SheetNameLength;",
                "h=SignalIntegritySolutionSpace("
                "'sheet',-1); s=h.NumSolutions;",
                "h=bathtub(0,0.5); s=h.QFactor;",
                "h=bathtub(0.1,-0.5); s=h.QFactor;",
                "h=bathtub(0.1); s=h.QFactor;",
                "h=makeWave('102'); s=h.NumSamples;",
                "h=makeWave('101',0); s=h.NumSamples;",
                "h=makeWave(''); s=h.NumSamples;",
                "h=sndr(100,0); s=h.SndrDb;",
                "h=sndr(-100,1); s=h.SndrDb;",
                "h=plotStateye(0,0.6); s=h.EyeArea;",
                "h=plotStateye(0.8,'x'); s=h.EyeArea;",
                "h=plotAveragingResults(0,0.4);"
                " s=h.AveragedSigma;",
                "h=plotAveragingResults(2.5,0.4);"
                " s=h.AveragedSigma;",
                "h=openSignalIntegrityKit();"
                " s=h.KitNameLength;",
                "h=openSignalIntegrityKit('kit',123);"
                " s=h.KitNameLength;",
                "h=tdr(0,4); s=h.Stored;",
                "h=estimateStateye(2,-1); s=h.Stored;"):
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
            # step-830 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("SignalIntegrityToolbox"),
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
                    len("SignalIntegrityToolbox"),
                    1] + specific

        sheet = "sheet833"
        kit = "PCIe_Gen5_NVMe"

        for si, seed in enumerate((833, 1833, 2833)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 900000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                state_idx = 300000 + si * 1000 + case
                num_sol = 400000 + si * 1000 + case
                sigma = 0.01 + si * 0.05 + case * 0.001
                margin = sigma * rng.randint(1, 9)
                q = margin / sigma
                ber = 0.5 * math.erfc(
                    q / math.sqrt(2.0))
                nbits = 12 + case % 9
                ones = rng.randint(0, nbits)
                bits = ("1" * ones
                        + "0" * (nbits - ones))
                sps = 500 + case
                signal = 1000000 + si * 100000 + case * 37
                noise = rng.randint(1, 9)
                ratio = signal / noise
                height = 0.3 + si * 0.1 + case * 0.002
                width = 0.2 + rng.randint(1, 9) * 0.01
                num_avg = 200000 + si * 1000 + case
                avg_sigma = 0.05 + case * 0.001
                folder = "p" * (case + 1)
                want = (
                    basket(1, m, p, 1, "LinkProject",
                           "Create", [0])
                    + basket(2, m, p, 2, "ProjectObject",
                             "Object", [0])
                    + basket(3, m, p, 3, "InterfaceObject",
                             "Object", [0])
                    + basket(4, m, p, 4, "SheetObject",
                             "Object", [0])
                    + basket(5, m, p, 5, "SimulationObject",
                             "Object", [0])
                    + basket(6, m, p, 6, "WaveformObject",
                             "Object", [0])
                    + basket(7, m, p, 7, "StatisticalEye",
                             "Estimate", [m, p, 0])
                    + basket(8, m, p, 8,
                             "TimeDomainReflectometry",
                             "Characterize", [m, p, 0])
                    + new_row(9, 2, len(sheet), state_idx,
                              2, [sheet], 0, "StateObject",
                              [len(sheet), state_idx, 0])
                    + new_row(10, 2, len(sheet), num_sol,
                              2, [sheet], 0,
                              "SolutionSpaceObject",
                              [len(sheet), num_sol, 0])
                    + new_row(11, 2, sigma, margin, 2,
                              [], 0, "BathtubCurve",
                              [sigma, margin, q, ber, 0])
                    + new_row(12, 2, nbits, sps,
                              nbits * sps, [bits], ones,
                              "SymbolPatternWaveform",
                              [nbits, sps, nbits * sps,
                               ones / nbits, 0])
                    + new_row(13, 2, signal, noise, 2,
                              [], 0, "SndrObject",
                              [signal, noise, ratio,
                               10.0 * math.log10(ratio),
                               0])
                    + new_row(14, 2, height, width, 2,
                              [], 0, "StatisticalEyePlot",
                              [height, width,
                               height * width,
                               width / height, 0])
                    + new_row(15, 2, num_avg, avg_sigma,
                              2, [], 0,
                              "AveragingResultsPlot",
                              [num_avg, avg_sigma,
                               avg_sigma
                               / math.sqrt(num_avg),
                               num_avg, 0])
                    + new_row(16, 2, len(kit),
                              len(folder), 2,
                              [kit, folder], 0,
                              "SignalIntegrityKit",
                              [len(kit), len(folder),
                               0, 0, 0]))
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
                specifics = ["a.HasProject",
                             "b.HasProjectObject",
                             "c.HasInterfaceObject",
                             "d.HasSheetObject",
                             "e.HasSimulationObject",
                             "f.HasWaveformObject",
                             "g.NumStepResponses"
                             " g.NumSamples"
                             " g.HasStatisticalEye",
                             "h.NumPorts h.NumSamples"
                             " h.HasTouchstoneFile"]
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
                    "i.SheetNameLength i.StateIndex"
                    " i.HasStateObject",
                    "j.SheetNameLength j.NumSolutions"
                    " j.HasSolutionSpaceObject",
                    "k.Sigma k.Margin k.QFactor"
                    " k.BerApprox k.Plotted",
                    "l.NumSymbols l.SamplesPerSymbol"
                    " l.NumSamples l.MeanLevel"
                    " l.HasWaveform",
                    "m.SignalPower"
                    " m.NoiseDistortionPower"
                    " m.PowerRatio m.SndrDb"
                    " m.HasSndrObject",
                    "n.EyeHeight n.EyeWidth n.EyeArea"
                    " n.AspectRatio n.Plotted",
                    "o.NumAverages o.Sigma"
                    " o.AveragedSigma"
                    " o.VarianceReduction o.Plotted",
                    "p.KitNameLength p.FolderLength"
                    " p.Downloaded p.Extracted p.Opened"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=newSignalIntegrityProject({m},{p});"
                    f" b=SignalIntegrityProject({m},{p});"
                    f" c=SignalIntegrityInterface({m},{p});"
                    f" d=SignalIntegritySheet({m},{p});"
                    f" e=SignalIntegritySimulation({m},{p});"
                    f" f=SignalIntegrityWaveform({m},{p});"
                    f" g=estimateStateye({m},{p});"
                    f" h=tdr({m},{p});"
                    f" i=SignalIntegrityState('{sheet}',"
                    f"{state_idx});"
                    f" j=SignalIntegritySolutionSpace("
                    f"'{sheet}',{num_sol});"
                    f" k=bathtub({sigma!r},{margin!r});"
                    f" l=makeWave('{bits}',{sps});"
                    f" m=sndr({signal},{noise});"
                    f" n=plotStateye({height!r},"
                    f"{width!r});"
                    f" o=plotAveragingResults({num_avg},"
                    f"{avg_sigma!r});"
                    f" p=openSignalIntegrityKit('{kit}',"
                    f"'{folder}');"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz833 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=SignalIntegrityProject(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_new_project(self):
        e = env("h=newSignalIntegrityProject(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_object_hierarchy(self):
        e = env("h=SignalIntegrityInterface(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_simulation_waveform(self):
        e = env("h=SignalIntegrityWaveform(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_estimate_stateye(self):
        e = env("h=estimateStateye(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_tdr_touchstone(self):
        e = env("h=tdr(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_name_value_syntax(self):
        e = env("h=SignalIntegritySheet(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=bathtub(0.1,0.7); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
