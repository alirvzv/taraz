#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 959 Visual Inspection Toolbox
(Lane 2).

The queued candidates did not pass the threshold of
eight absent plain documented names: Simulink Check
one, Wireless HDL Toolbox two, MATLAB Coder three,
Motor Control Blockset zero and Simulink Desktop
Real-Time and Vision HDL Toolbox six each (step 943
recount, confirmed at step 947).  Fresh candidates in
this step were also honestly counted and rejected:
Communications Toolbox Support Package for USRP
Radio, 14 unique plain documented names but only 6
absent; Simulink Coder Support Package for BBC
micro:bit, 19 names and 2 absent (microbit,
clearLED); Instrument Control Toolbox Support
Package for IVI and VXIplug&play Drivers, 8 names
and 4 absent; and Image Acquisition Toolbox Support
Package for Kinect for Windows Sensor, 5 names and 0
absent.  The families cored in notes/fuzz/ were
checked to avoid repetition.  So a fresh family was
taken from the official MathWorks documentation:
Visual Inspection Toolbox, never built as a core.
Recounting its official category pages (Anomaly and
Defect Detection 14 names, Measurement 8 names,
Shape Matching 4 names; Object Detection and
Counting and Deployment list no functions) gave 26
unique plain documented names, verified against
mr.BUILTINS before building (total 7036 at check
time, moving with parallel lanes; this file adds
exactly 8): 22 absent and 4 already present
(predict, classify, normalize, show), passing the
threshold of eight.  This step builds eight absent
names studentTeacherAnomalyDetector, fastFlowAnomalyDetector, patchCoreAnomalyDetector, fcddAnomalyDetector, caliper, fitcircle, shapemodel, matchshape.
Fourteen documented absent names honestly remain
unbuilt: anomalyMap, percentileNormalizer,
anomalyMapOverlay, viewAnomalyDetectionResults,
anomalyThreshold, evaluateAnomalyDetection,
anomalyDetectionMetrics, uicaliper, fitangle,
uitsquare, uifitangle, uifitcircle, snap,
showmatches; the four present names were not
rebuilt.
Contracts from official MathWorks documentation: studentTeacherAnomalyDetector detects anomalies using a Student-Teacher network; fastFlowAnomalyDetector detects anomalies using a FastFlow network; patchCoreAnomalyDetector detects anomalies using a PatchCore network; fcddAnomalyDetector detects anomalies using a fully convolutional data description (FCDD) network; caliper measures distance in image data using a caliper tool; fitcircle measures a circle in an image using a circle tool; shapemodel is a shape-based model for object localization and image alignment; matchshape finds and localizes shape model instances in an image.
No real engine: no deep learning network is created
or trained, no anomaly is detected, no distance or
circle is measured in any image, no shape model is
built and no instance is localized; Launched and
Connected are always 0 and no success is faked.  A
real in-memory state/registry core: each name really
stores in this process's registry (Stored 1;
NumModels counts that dimension pair, NumType that
type for the pair) and TotalParams/Checksum are
recomputed in closed form from the inputs, Simulated
1.
Seeded fuzz (three seeds) compares against the
independent closed-form reference below, mirrored in
fuzz/fuzz959_visual_inspection.py.  Deviations D1-D8
in fuzz959-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("studentTeacherAnomalyDetector fastFlowAnomalyDetector patchCoreAnomalyDetector fcddAnomalyDetector caliper fitcircle shapemodel matchshape").split()
REJECTED = ("studentTeacherAnomalyDetectors fastFlowAnomalyDetectors patchCoreAnomalyDetectors fcddAnomalyDetectors calipers fitcircles shapemodels matchshapes caliperx fitcirclex shapemodelx matchshapex").split()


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


class TestFuzz959(unittest.TestCase):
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
            "a=studentTeacherAnomalyDetector(11,4); b=fastFlowAnomalyDetector(11,4); c=patchCoreAnomalyDetector(11,4); d=fcddAnomalyDetector(11,4); e=caliper(11,4); f=fitcircle(11,4); g=shapemodel(11,4); h=matchshape(11,4);"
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
                "h=studentTeacherAnomalyDetector(0,4); s=h.Stored;",
                "h=fastFlowAnomalyDetector(0,4); s=h.Stored;",
                "h=patchCoreAnomalyDetector(0,4); s=h.Stored;",
                "h=fcddAnomalyDetector(0,4); s=h.Stored;",
                "h=caliper(0,4); s=h.Stored;",
                "h=fitcircle(0,4); s=h.Stored;",
                "h=shapemodel(0,4); s=h.Stored;",
                "h=matchshape(0,4); s=h.Stored;",
                "h=studentTeacherAnomalyDetector(2); s=h.Stored;",
                "h=fastFlowAnomalyDetector(2.5,4); s=h.Stored;",
                "h=patchCoreAnomalyDetector([3 3],4); s=h.Stored;",
                "h=fcddAnomalyDetector(3,1,2); s=h.Stored;",
                "h=caliper(); s=h.Stored;",
                "h=fitcircle([2 2],4); s=h.Stored;",
                "h=shapemodel(2,4,5); s=h.Stored;",
                "h=matchshape(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((959, 1959, 2959)):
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
                    f"a=studentTeacherAnomalyDetector({m},{p});"
                    f" b=fastFlowAnomalyDetector({m},{p});"
                    f" c=patchCoreAnomalyDetector({m},{p});"
                    f" d=fcddAnomalyDetector({m},{p});"
                    f" e=caliper({m},{p});"
                    f" f=fitcircle({m},{p});"
                    f" g=shapemodel({m},{p});"
                    f" h=matchshape({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz959 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_studentteacheranomalydetector(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=studentTeacherAnomalyDetector(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_fastflowanomalydetector(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=fastFlowAnomalyDetector(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_patchcoreanomalydetector(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=patchCoreAnomalyDetector(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_fcddanomalydetector(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=fcddAnomalyDetector(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_caliper(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=caliper(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_fitcircle(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=fitcircle(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_shapemodel(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=shapemodel(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_matchshape(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=matchshape(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
