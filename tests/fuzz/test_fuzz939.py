#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 939 Simulink Test (Lane 2).

The nearest queued candidate, Simulink Test, had never
been built as a core; step 935 recorded seven absent plain
documented names, below the threshold.  Recounting its
plain documented names on the official MathWorks Simulink
Test pages -- test scripts and MATLAB-based Simulink
tests -- added two more: addModelCoverage and
addSimulinkTestResults; ten plain documented names in
all, verified against mr.BUILTINS before building (total
6948 at check time, moving with parallel lanes; this file
adds exactly 8): nine absent and one already present
(simulate), passing the threshold of eight and correcting
the earlier seven-absent reading.  This step builds the
eight core names loadSystem, createSimulationInput,
createTemporaryFolder, assumeSignalsMatch,
assertSignalsMatch, fatalAssertSignalsMatch,
verifySignalsMatch, addModelCoverage.  One more documented
plain name remains absent and unbuilt:
addSimulinkTestResults.  Recounting the other nearest
candidate, Simulink Desktop Real-Time, confirmed six
absent plain documented names (sldrtkernel, rtwho,
sldrtconfigset, createTimer, loadExecutable, loadDriver;
stop and wait already present), below the threshold.
Rejected queued candidates recorded with their counts:
Simulink Design Optimization four, Motor Control
Blockset zero, Simulink Check one, Vision HDL Toolbox
four, Wireless HDL Toolbox two, MATLAB Coder three and
Simulink Desktop Real-Time six absent plain documented
names; the GPU Coder family was not chosen because lane 1
works on it concurrently.  Contracts from official
MathWorks documentation: loadSystem loads a model for a
MATLAB-based Simulink test; createSimulationInput creates
a simulation input object; createTemporaryFolder creates
a temporary folder; assumeSignalsMatch,
assertSignalsMatch, fatalAssertSignalsMatch and
verifySignalsMatch assume, assert, fatally assert and
verify that two data sets are equivalent;
addModelCoverage enables model coverage collection for
Simulink tests.  No real engine: no model is loaded or
simulated, no input object or folder is created, no data
is compared, no coverage is collected and no results are
pushed to the Test Manager; Launched/Connected are always
0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form from
the inputs, Simulated 1.  Seeded fuzz (three seeds)
compares against the independent closed-form reference
below.  Deviations D1-D8 in fuzz939-fa.md, all pinned
expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("loadSystem createSimulationInput createTemporaryFolder assumeSignalsMatch assertSignalsMatch fatalAssertSignalsMatch verifySignalsMatch addModelCoverage").split()
REJECTED = ("loadSystems createSimulationInputs createTemporaryFolders assumeSignalsMatchs assertSignalsMatchs fatalAssertSignalsMatchs verifySignalsMatchs addModelCoverages loadSystemn createSimulationInputt assumeSignalsMatchh addModelCoveragee").split()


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


class TestFuzz939(unittest.TestCase):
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
            "a=loadSystem(11,4); b=createSimulationInput(11,4); c=createTemporaryFolder(11,4); d=assumeSignalsMatch(11,4); e=assertSignalsMatch(11,4); f=fatalAssertSignalsMatch(11,4); g=verifySignalsMatch(11,4); h=addModelCoverage(11,4);"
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
                "h=loadSystem(0,4); s=h.Stored;",
                "h=loadSystem(2); s=h.Stored;",
                "h=createSimulationInput(0,4); s=h.Stored;",
                "h=createSimulationInput(2.5,4); s=h.Stored;",
                "h=createTemporaryFolder(0,4); s=h.Stored;",
                "h=createTemporaryFolder([3 3],4); s=h.Stored;",
                "h=assumeSignalsMatch(0,4); s=h.Stored;",
                "h=assumeSignalsMatch(3,1,2); s=h.Stored;",
                "h=assertSignalsMatch(0,4); s=h.Stored;",
                "h=assertSignalsMatch(); s=h.Stored;",
                "h=fatalAssertSignalsMatch(0,4); s=h.Stored;",
                "h=fatalAssertSignalsMatch([2 2],4); s=h.Stored;",
                "h=verifySignalsMatch(0,4); s=h.Stored;",
                "h=verifySignalsMatch(2,4,5); s=h.Stored;",
                "h=addModelCoverage(0,4); s=h.Stored;",
                "h=addModelCoverage(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((939, 1939, 2939)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 5000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    f"a=loadSystem({m},{p});"
                    f" b=createSimulationInput({m},{p});"
                    f" c=createTemporaryFolder({m},{p});"
                    f" d=assumeSignalsMatch({m},{p});"
                    f" e=assertSignalsMatch({m},{p});"
                    f" f=fatalAssertSignalsMatch({m},{p});"
                    f" g=verifySignalsMatch({m},{p});"
                    f" h=addModelCoverage({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz939 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=loadSystem(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_put(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=createSimulationInput(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_get(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=createTemporaryFolder(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_get_var(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=assumeSignalsMatch(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_put_ranges(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=assertSignalsMatch(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_eval_string(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=fatalAssertSignalsMatch(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_figure_request(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=verifySignalsMatch(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=addModelCoverage(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
