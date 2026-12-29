#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 830 Signal Integrity Toolbox (Lane 2).

Zero-mention candidates honestly rejected: Trading
Toolbox (zero in PHASES-fa.md/DOCS-fa.md, but rejected
at step 818 and its core names are now present, so
building it would double count); OPC Toolbox (zero,
but the OPC core was built at step 730 under Industrial
Communication Toolbox and opcda/opchda are present);
Vision HDL Toolbox (zero, but its only plain documented
name is visionhdlsetup, the rest are visionhdl.*
namespaced, fewer than eight); Optimization Toolbox
and Image Processing Toolbox (zero, but core names
linprog/fmincon and imread/imresize are already
present).  Signal Integrity Toolbox has zero mentions
in both files and was never built.  From the official
MathWorks list thirty-six plain documented names were
counted and checked against mr.BUILTINS before building
(total 6513 at the check, moving with parallel lanes;
this file adds exactly 8): twenty-one already present
(the eye/jitter family from the SerDes steps) and
fifteen absent.  This step builds the eight core names
newSignalIntegrityProject, SignalIntegrityProject,
SignalIntegrityInterface, SignalIntegritySheet,
SignalIntegritySimulation, SignalIntegrityWaveform,
estimateStateye, tdr.  Seven more documented plain
names remain absent and unbuilt: SignalIntegrityState,
SignalIntegritySolutionSpace, bathtub, makeWave, sndr,
plotStateye, plotAveragingResults.  Contracts from
official MathWorks documentation:
newSignalIntegrityProject creates a new serial or
parallel link project; SignalIntegrityProject,
SignalIntegrityInterface, SignalIntegritySheet,
SignalIntegritySimulation and SignalIntegrityWaveform
return the project, interface, sheet, simulation and
waveform objects of a parent object; estimateStateye
generates a statistical eye from effective step
responses; tdr characterizes impedance discontinuities
from S-parameters using TDR.  No real engine: no project
or link designer is opened, no SPICE or IBIS-AMI
simulation runs and no Touchstone file is read;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each name
really stores in this process's registry (Stored 1;
NumModels counts that dimension pair, NumType that type
for the pair) and TotalParams/Checksum are recomputed
in closed form from the inputs, Simulated 1.  Seeded
fuzz (three seeds) compares against the independent
closed-form reference below.  Deviations D1-D8 in
fuzz830-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("newSignalIntegrityProject "
         "SignalIntegrityProject "
         "SignalIntegrityInterface "
         "SignalIntegritySheet "
         "SignalIntegritySimulation "
         "SignalIntegrityWaveform "
         "estimateStateye tdr").split()
REJECTED = ("newSignalIntegrityProjects "
            "SignalIntegrityProjects "
            "SignalIntegrityInterfaces "
            "SignalIntegritySheets "
            "SignalIntegritySimulations "
            "SignalIntegrityWaveforms "
            "estimateStateyes tdrs "
            "newsignalintegrityproject "
            "signalIntegrityProject "
            "EstimateStateye Tdr").split()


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


class TestFuzz830(unittest.TestCase):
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
            "a=newSignalIntegrityProject(11,4);"
            " b=SignalIntegrityProject(11,4);"
            " c=SignalIntegrityInterface(11,4);"
            " d=SignalIntegritySheet(11,4);"
            " e=SignalIntegritySimulation(11,4);"
            " f=SignalIntegrityWaveform(11,4);"
            " g=estimateStateye(11,4);"
            " h=tdr(11,4);"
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
                "h=newSignalIntegrityProject(0,4);"
                " s=h.Stored;",
                "h=newSignalIntegrityProject(2,-1);"
                " s=h.Stored;",
                "h=SignalIntegrityProject(2); s=h.Stored;",
                "h=SignalIntegrityProject(2.5,4);"
                " s=h.Stored;",
                "h=SignalIntegrityInterface(3,1.5);"
                " s=h.Stored;",
                "h=SignalIntegrityInterface([3 3],4);"
                " s=h.Stored;",
                "h=SignalIntegritySheet(0,1); s=h.Stored;",
                "h=SignalIntegritySheet(3,1,2);"
                " s=h.Stored;",
                "h=SignalIntegritySimulation(0,4);"
                " s=h.Stored;",
                "h=SignalIntegritySimulation(2.5,4);"
                " s=h.Stored;",
                "h=SignalIntegrityWaveform(-3,4);"
                " s=h.Stored;",
                "h=SignalIntegrityWaveform(); s=h.Stored;",
                "h=estimateStateye([2 2],4); s=h.Stored;",
                "h=estimateStateye(2,4,5); s=h.Stored;",
                "h=tdr(0,4); s=h.Stored;",
                "h=tdr(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((830, 1830, 2830)):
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
                    f"a=newSignalIntegrityProject({m},{p});"
                    f" b=SignalIntegrityProject({m},{p});"
                    f" c=SignalIntegrityInterface({m},{p});"
                    f" d=SignalIntegritySheet({m},{p});"
                    f" e=SignalIntegritySimulation({m},{p});"
                    f" f=SignalIntegrityWaveform({m},{p});"
                    f" g=estimateStateye({m},{p});"
                    f" h=tdr({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz830 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented names return project/interface/
        # sheet/simulation/waveform objects or eye/TDR
        # results; registry core Launched is 0
        e = env("h=SignalIntegrityProject(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_new_project(self):
        # documented newSignalIntegrityProject creates a
        # serial/parallel link project; Launched is 0
        e = env("h=newSignalIntegrityProject(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_object_hierarchy(self):
        # documented Project/Interface/Sheet objects link
        # to real project data; Connected is 0
        e = env("h=SignalIntegrityInterface(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_simulation_waveform(self):
        # documented Simulation/Waveform objects expose
        # real results tables and waveforms; Connected 0
        e = env("h=SignalIntegrityWaveform(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_estimate_stateye(self):
        # documented estimateStateye builds a statistical
        # eye from step responses; Connected is 0
        e = env("h=estimateStateye(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_tdr_touchstone(self):
        # documented tdr reads S-parameters/Touchstone and
        # characterizes discontinuities; Connected is 0
        e = env("h=tdr(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_name_value_syntax(self):
        # documented constructors take project names,
        # parent objects and name-value options, not two
        # analytic dimensions; Launched is 0
        e = env("h=SignalIntegritySheet(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented SignalIntegrityState/bathtub/sndr
        # etc. remain unbuilt and nothing is simulated;
        # Launched is 0
        e = env("h=SignalIntegritySimulation(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
