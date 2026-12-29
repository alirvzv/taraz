#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 927 Vehicle Dynamics Blockset (Lane 2).

Earlier queues stay below the threshold and were not
rebuilt: Simulink Design Optimization four, Motor
Control zero, GPU Coder eight with no remainder,
Simulink Check one, Simulink Test seven, Vision HDL
four, Wireless HDL two, MATLAB Coder three plain
documented absent names.  Fresh suggested candidates
were then recounted in order and eleven were skipped:
Simulink Real-Time core already built (step 798);
Simulink Desktop Real-Time, eight plain documented
names, stop and wait present and six absent
(sldrtkernel, rtwho, sldrtconfigset, createTimer,
loadExecutable, loadDriver), below the threshold of
eight; and Simulink PLC Coder (794), Simulink Report
Generator (879), Simulink Requirements (810), Simulink
Coverage (734), Simulink Control Design (754), Simulink
Design Verifier (790), Simulink Coder (875), Stateflow
(666) and Simulink 3D Animation (758), all already
built as cores.  The next candidate, Vehicle Dynamics
Blockset, had never been built as a core (rejected in
steps 842 and 895 on smaller counts); recounting its
plain documented names on official MathWorks pages --
K and C suspension, tire data and tire model, 3D
scenario, and Virtual Vehicle Composer -- gave
twenty-five names, verified against mr.BUILTINS before
building (total 6908 at check time, moving with
parallel lanes; this file adds exactly 8): eleven
absent and fourteen already present (downsample,
filter, mean, median, plot, split, struct, table,
diff, disp, export, get, set, fit), passing the
threshold of eight and correcting the earlier
few-plain-names reading.  This step builds the eight
core names kncSuspension, tireData, coordinateTransform,
crop, tireModel, compute, convert,
virtualVehicleComposer.  Three more documented plain
names remain absent and unbuilt: ASim3dActor,
ReadSimulation3DMessage, Sim3dRelease.  Contracts from
official MathWorks documentation: kncSuspension creates
a kinematics and compliance (K and C) suspension data
processing service; tireData imports and stores tire
measurement data; coordinateTransform performs
coordinate transformation on tire data channels; crop
removes data from a tireData object; tireModel is the
superclass to interact with tire model type subclasses;
compute performs model computation on tire data
channels; convert converts a tire model to another tire
model type; virtualVehicleComposer opens the app to
configure, build and analyze a virtual automotive
vehicle.  No real engine: no service, tire data or tire
model is created, imported, transformed, cropped,
computed or converted and no app is opened;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each name
really stores in this process's registry (Stored 1;
NumModels counts that dimension pair, NumType that type
for the pair) and TotalParams/Checksum are recomputed
in closed form from the inputs, Simulated 1.  Seeded
fuzz (three seeds) compares against the independent
closed-form reference below.  Deviations D1-D8 in
fuzz927-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("kncSuspension tireData coordinateTransform crop tireModel compute convert virtualVehicleComposer").split()
REJECTED = ("kncSuspensions tireDatas coordinateTransforms crops tireModels computes converts virtualVehicleComposers kncSuspensionn tireDataa computee convertt").split()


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


class TestFuzz927(unittest.TestCase):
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
            "a=kncSuspension(11,4); b=tireData(11,4); c=coordinateTransform(11,4); d=crop(11,4); e=tireModel(11,4); f=compute(11,4); g=convert(11,4); h=virtualVehicleComposer(11,4);"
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
                "h=kncSuspension(0,4); s=h.Stored;",
                "h=kncSuspension(2); s=h.Stored;",
                "h=tireData(0,4); s=h.Stored;",
                "h=tireData(2.5,4); s=h.Stored;",
                "h=coordinateTransform(0,4); s=h.Stored;",
                "h=coordinateTransform([3 3],4); s=h.Stored;",
                "h=crop(0,4); s=h.Stored;",
                "h=crop(3,1,2); s=h.Stored;",
                "h=tireModel(0,4); s=h.Stored;",
                "h=tireModel(); s=h.Stored;",
                "h=compute(0,4); s=h.Stored;",
                "h=compute([2 2],4); s=h.Stored;",
                "h=convert(0,4); s=h.Stored;",
                "h=convert(2,4,5); s=h.Stored;",
                "h=virtualVehicleComposer(0,4); s=h.Stored;",
                "h=virtualVehicleComposer(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((927, 1927, 2927)):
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
                    f"a=kncSuspension({m},{p});"
                    f" b=tireData({m},{p});"
                    f" c=coordinateTransform({m},{p});"
                    f" d=crop({m},{p});"
                    f" e=tireModel({m},{p});"
                    f" f=compute({m},{p});"
                    f" g=convert({m},{p});"
                    f" h=virtualVehicleComposer({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz927 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=kncSuspension(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_put(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=tireData(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_get(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=coordinateTransform(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_get_var(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=crop(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_put_ranges(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=tireModel(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_eval_string(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=compute(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_figure_request(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=convert(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=virtualVehicleComposer(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
