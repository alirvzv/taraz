#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 959 three-seed differential fuzzer (Lane 2):
Visual Inspection Toolbox.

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
The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz959-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("studentTeacherAnomalyDetector fastFlowAnomalyDetector "
         "patchCoreAnomalyDetector fcddAnomalyDetector caliper "
         "fitcircle shapemodel matchshape").split()
FIELDS = ("TypeCode NumArgs Dim1 Dim2 TotalParams "
          "Checksum Stored NumModels NumType Launched "
          "Connected Simulated").split()


def row(code, dim1, dim2, count):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000 + dim2 * 10
            + total,
            1, count, 1, 0, 0, 1]


def main():
    cases = elements = mismatches = 0
    for si, seed in enumerate((959, 1959, 2959)):
        rng = random.Random(seed)
        for case in range(90):
            # fresh dimension pair per case: records
            # accumulate 1..8 for that pair
            m = 7000 + si * 1000 + case
            p = rng.randint(0, 8)
            want = []
            for code in range(1, 9):
                want += row(code, m, p, code)
            fields = " ".join(
                f"{v}.{f}" for v in "abcdefgh"
                for f in FIELDS)
            calls = "; ".join(
                f"{v}={n}({m},{p})"
                for v, n in zip("abcdefgh", NAMES))
            src = f"{calls}; s=[{fields}];"
            got = np.asarray(
                mr.run_source(src).env["s"],
                dtype=float).ravel()
            want = np.asarray(want, dtype=float)
            elements += want.size
            if got.shape != want.shape or not np.allclose(
                    got, want, rtol=1e-9, atol=1e-10):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", got, want)
            cases += 1
    print(f"fuzz959 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
