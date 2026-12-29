#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 967 three-seed differential fuzzer (Lane 2):
Computer Vision Toolbox Interface for OpenCV in MATLAB.

Fresh candidates in this step were honestly counted
and rejected: Text Analytics Toolbox was already cored
at step 458 (10 absent among the newer names checked,
but the family is covered); MATLAB Support Package for
Apple iOS Sensors, 12 plain documented names
(mobiledev, mobiledevlist, accellog, angvellog,
magfieldlog, orientlog, poslog, discardlogs,
readMobileSensorData, readAudio, camera, snapshot)
and 0 absent, the same names the Android Sensors core
of step 867 built; Communications Toolbox Support
Package for RTL-SDR Radio, 2 plain documented names
(info, capture) and 0 absent, the rest dotted
(comm.SDRRTLReceiver); Aerospace Blockset, the plain
names found (ASim3dActor, copyExampleSim3dProject,
open) all present and the trajectory functions dotted
(Aero.trajectory.*); Data Acquisition Toolbox Support
Package for Digilent Analog Discovery, no plain names
of its own, it rides the Data Acquisition names
(daqlist, daq, addinput, addoutput); Deep Learning
Toolbox Converter for TensorFlow Models, 3 plain names
(importNetworkFromTensorFlow, importNetworkFromKeras,
exportNetworkToTensorFlow), below threshold; and
Communications Toolbox Support Package for Xilinx
Zynq-Based Radio, only dotted comm.SDR* objects.
The families cored in notes/fuzz/ and notes/compat/
were checked to avoid repetition.  So a fresh family
was taken from the official MathWorks documentation:
Computer Vision Toolbox Interface for OpenCV in
MATLAB, never built as a core.  Recounting its
official OpenCV Support category page gave 20 function
entries: OpenCV Interface C++ API 14 entries (7 plain
names and 7 templated _{DataType} entries, excluded
from the plain count) and Prebuilt MATLAB Interface
to OpenCV 6 plain names; 13 unique plain documented
names in all, verified against mr.BUILTINS before
building (total 7060 at check time, moving with
parallel lanes; this file adds exactly 8): all 13
absent and 0 already present, passing the threshold
of eight.  This step builds eight absent names
createMat, createUMat, getBasePtr, getImage,
keyPointsToStruct, rectToBbox,
ocvCheckFeaturePointsStruct, ocvStructToKeyPoints.
Five documented absent plain names honestly remain
unbuilt: ocvKeyPointsToStruct, ocvMxArrayToCvRect,
ocvCvRectToMxArray, ocvCvBox2DToMxArray,
ocvMxArrayFromPoints2f; no present name existed to
rebuild.
Contracts from official MathWorks documentation:
createMat creates a MATLAB interface object for the
OpenCV Mat class; createUMat creates one for the
UMat class; getBasePtr creates one for an OpenCV base
class; getImage reads images stored in a MATLAB
interface object for an OpenCV class; keyPointsToStruct
converts an OpenCV KeyPoints object to a MATLAB
structure; rectToBbox computes bounding boxes from
outputs returned by a MATLAB interface object for the
OpenCV Rect class; ocvCheckFeaturePointsStruct checks
that a MATLAB struct represents feature points;
ocvStructToKeyPoints converts a MATLAB feature points
struct to an OpenCV KeyPoint vector.
No real engine: no OpenCV library is called, no Mat or
UMat object is created, no image is read and no
conversion is performed; Launched and Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.
The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz967-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("createMat createUMat getBasePtr getImage "
         "keyPointsToStruct rectToBbox "
         "ocvCheckFeaturePointsStruct "
         "ocvStructToKeyPoints").split()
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
    for si, seed in enumerate((967, 1967, 2967)):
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
    print(f"fuzz967 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
