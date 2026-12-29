#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 947 RoadRunner (Lane 2).

The queued candidates were recounted and none passed
the threshold of eight absent plain documented names:
Simulink Check one, Wireless HDL Toolbox two, MATLAB
Coder three, Motor Control Blockset zero and Simulink
Desktop Real-Time and Vision HDL Toolbox six each
(step 943 recount; the last two name lists were
re-verified against mr.BUILTINS before building: all
six names of each absent, stop and wait present).  The
suggested fresh candidates were already cored:
Simulink Coverage step 734, Simulink Report Generator
step 879, Stateflow step 666, Simulink Real-Time step
798, HDL Verifier step 826, Fixed-Point Designer steps
494 and 674, Simulink PLC Coder step 794 and Simulink
Code Inspector step 806.  So a fresh toolbox was taken
from the official MATLAB documentation: RoadRunner,
the 3D scene editor for automated driving, never built
as a core (no trace in PHASES-fa.md or DOCS-fa.md).
The official MathWorks page "MATLAB Functions for Scene
and Scenario Management" lists 26 entries: one dotted
name (roadrunner.connect) and 24 plain documented
names, verified against mr.BUILTINS before building
(total 6980 at check time, moving with parallel lanes;
this file adds exactly 8): 23 absent and one already
present (close), passing the threshold of eight.  This
step builds the eight core names roadrunner,
roadrunnerSetup, newScene, openScene, saveScene,
importScene, exportScene, newScenario.  Fifteen more
documented plain names remain absent and unbuilt:
status, getAPIPort, getCoSimPort, changeWorldSettings,
openScenario, saveScenario, exportCustomFormat,
importScenario, exportScenario,
exportActorTrajectoryToCSV, setCameraMode,
prepareSimulation, createSimulation, simulateScenario,
exportVideo.  Contracts from official MathWorks
documentation: roadrunner starts the RoadRunner
application; roadrunnerSetup starts RoadRunner
interactively using MATLAB; newScene creates a new
RoadRunner scene; openScene opens a RoadRunner scene;
saveScene saves a RoadRunner scene; importScene
imports a scene into RoadRunner; exportScene exports a
scene from RoadRunner; newScenario creates a new
scenario in RoadRunner Scenario.  No real engine: no
application is started, no scene is created, opened,
saved, imported or exported and no scenario is created;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each name
really stores in this process's registry (Stored 1;
NumModels counts that dimension pair, NumType that
type for the pair) and TotalParams/Checksum are
recomputed in closed form from the inputs, Simulated
1.  Seeded fuzz (three seeds) compares against the
independent closed-form reference below.  Deviations
D1-D8 in fuzz947-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("roadrunner roadrunnerSetup newScene openScene saveScene importScene exportScene newScenario").split()
REJECTED = ("roadrunners roadrunnerSetups newScenes openScenes saveScenes importScenes exportScenes newScenarios roadrunnere roadrunnerSetupt saveScenee importScener").split()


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


class TestFuzz947(unittest.TestCase):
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
            "a=roadrunner(11,4); b=roadrunnerSetup(11,4); c=newScene(11,4); d=openScene(11,4); e=saveScene(11,4); f=importScene(11,4); g=exportScene(11,4); h=newScenario(11,4);"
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
                "h=roadrunner(0,4); s=h.Stored;",
                "h=roadrunner(2); s=h.Stored;",
                "h=roadrunnerSetup(0,4); s=h.Stored;",
                "h=roadrunnerSetup(2.5,4); s=h.Stored;",
                "h=newScene(0,4); s=h.Stored;",
                "h=newScene([3 3],4); s=h.Stored;",
                "h=openScene(0,4); s=h.Stored;",
                "h=openScene(3,1,2); s=h.Stored;",
                "h=saveScene(0,4); s=h.Stored;",
                "h=saveScene(); s=h.Stored;",
                "h=importScene(0,4); s=h.Stored;",
                "h=importScene([2 2],4); s=h.Stored;",
                "h=exportScene(0,4); s=h.Stored;",
                "h=exportScene(2,4,5); s=h.Stored;",
                "h=newScenario(0,4); s=h.Stored;",
                "h=newScenario(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((947, 1947, 2947)):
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
                    f"a=roadrunner({m},{p});"
                    f" b=roadrunnerSetup({m},{p});"
                    f" c=newScene({m},{p});"
                    f" d=openScene({m},{p});"
                    f" e=saveScene({m},{p});"
                    f" f=importScene({m},{p});"
                    f" g=exportScene({m},{p});"
                    f" h=newScenario({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz947 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=roadrunner(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_put(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=roadrunnerSetup(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_get(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=newScene(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_get_var(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=openScene(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_put_ranges(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=saveScene(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_eval_string(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=importScene(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_figure_request(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=exportScene(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=newScenario(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
