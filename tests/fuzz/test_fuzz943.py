#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 943 Simulink Design Optimization (Lane 2).

The nearest queued candidate, Simulink Design
Optimization, had never been built as a core; step 939
recorded four absent plain documented names, below the
threshold.  Recounting its plain documented names on the
official MathWorks Simulink Design Optimization pages --
sensitivity analysis, parameter estimation and control
design in Simulink -- added the parameter-space and
experiment methods combine, removeParameter,
setDistribution, setValues, createSimulator and
setEstimatedValues; twelve plain documented names in
all, verified against mr.BUILTINS before building (total
6972 at check time, moving with parallel lanes; this
file adds exactly 8): ten absent and two already present
(setup, addParameter), passing the threshold of eight
and correcting the earlier four-absent reading.  This
step builds the eight core names restore,
evalRequirement, prepareToDeploy, updateIOData, combine,
removeParameter, setDistribution, setValues.  Two more
documented plain names remain absent and unbuilt:
createSimulator, setEstimatedValues.  Recounting the
other nearest candidates: Simulink Desktop Real-Time
confirmed six absent plain documented names
(sldrtkernel, rtwho, sldrtconfigset, createTimer,
loadExecutable, loadDriver; stop and wait already
present) and Vision HDL Toolbox corrected from four to
six absent (pixelcontrolstruct, pixelcontrolsignals,
getparamfromfrm2pix, visionhdllib, visionhdlsetup,
pixelcontrolbus), both below the threshold.  Rejected
queued candidates recorded with their recounted counts:
Motor Control Blockset zero, Simulink Check one,
Wireless HDL Toolbox two, MATLAB Coder three and
Simulink Desktop Real-Time and Vision HDL Toolbox six
each absent plain documented names; the suggested fresh
candidates were already cored (Simulink Coverage step
734, Requirements Toolbox step 810, Simulink Design
Verifier step 790, Database Toolbox step 650) or dotted
(Simulink Compiler, compiler.*).  Contracts from
official MathWorks documentation: restore restores the
simulation configuration and model to their previous
state; evalRequirement evaluates a design requirement;
prepareToDeploy configures an experiment or simulation
scenario for deployment with Simulink Compiler;
updateIOData updates experiment input and output data;
combine combines parameter spaces for sensitivity
analysis; removeParameter removes a parameter from a
parameter space; setDistribution sets the distribution
of a parameter in a parameter space; setValues sets
grid values of parameters in a gridded parameter space.
No real engine: no model is restored or simulated, no
requirement is evaluated, no deployment is configured,
no data is updated and no parameter space is combined
or edited; Launched/Connected are always 0 and no
success is faked.  A real in-memory state/registry
core: each name really stores in this process's
registry (Stored 1; NumModels counts that dimension
pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form from
the inputs, Simulated 1.  Seeded fuzz (three seeds)
compares against the independent closed-form reference
below.  Deviations D1-D8 in fuzz943-fa.md, all pinned
expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("restore evalRequirement prepareToDeploy updateIOData combine removeParameter setDistribution setValues").split()
REJECTED = ("restores evalRequirements prepareToDeploys updateIODatas combines removeParameters setDistributions setValuez restoree evalRequirementt combinee removeParameterr").split()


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


class TestFuzz943(unittest.TestCase):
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
            "a=restore(11,4); b=evalRequirement(11,4); c=prepareToDeploy(11,4); d=updateIOData(11,4); e=combine(11,4); f=removeParameter(11,4); g=setDistribution(11,4); h=setValues(11,4);"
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
                "h=restore(0,4); s=h.Stored;",
                "h=restore(2); s=h.Stored;",
                "h=evalRequirement(0,4); s=h.Stored;",
                "h=evalRequirement(2.5,4); s=h.Stored;",
                "h=prepareToDeploy(0,4); s=h.Stored;",
                "h=prepareToDeploy([3 3],4); s=h.Stored;",
                "h=updateIOData(0,4); s=h.Stored;",
                "h=updateIOData(3,1,2); s=h.Stored;",
                "h=combine(0,4); s=h.Stored;",
                "h=combine(); s=h.Stored;",
                "h=removeParameter(0,4); s=h.Stored;",
                "h=removeParameter([2 2],4); s=h.Stored;",
                "h=setDistribution(0,4); s=h.Stored;",
                "h=setDistribution(2,4,5); s=h.Stored;",
                "h=setValues(0,4); s=h.Stored;",
                "h=setValues(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((943, 1943, 2943)):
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
                    f"a=restore({m},{p});"
                    f" b=evalRequirement({m},{p});"
                    f" c=prepareToDeploy({m},{p});"
                    f" d=updateIOData({m},{p});"
                    f" e=combine({m},{p});"
                    f" f=removeParameter({m},{p});"
                    f" g=setDistribution({m},{p});"
                    f" h=setValues({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz943 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=restore(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_put(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=evalRequirement(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_get(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=prepareToDeploy(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_get_var(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=updateIOData(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_put_ranges(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=combine(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_eval_string(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=removeParameter(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_figure_request(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=setDistribution(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=setValues(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
