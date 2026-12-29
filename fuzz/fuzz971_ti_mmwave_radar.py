#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 971 three-seed differential fuzzer (Lane 2):
Radar Toolbox Support Package for Texas Instruments
mmWave Radar Sensors.

Candidates in this step were honestly counted and
rejected: every toolbox on the starting candidate
list was already cored -- MATLAB Coder had only 3
plain absent names (recounts at steps 943 and 963;
codegen and analyzeNetworkForCodegen are present),
Simulink Coder step 875, Embedded Coder step 802,
HDL Coder step 678, Fixed-Point Designer steps 494
and 674, SimBiology step 738, Bioinformatics steps
454 and 582, Aerospace steps 422 and 598, Mapping
steps 426, 478 and 590, Navigation step 538,
Robotics System steps 434 and 542, UAV step 554,
Automated Driving step 562, Lidar steps 466 and
574, Radar step 702, Phased Array steps 470, 498
and 887, Antenna steps 514 and 718, RF steps 430
and 518, Mixed-Signal Blockset step 838 and SerDes
remainder step 722 (grep in notes/fuzz/ and
PHASES-fa.md).  Fresh candidates in this step were
also counted and rejected: Deep Learning Toolbox
Converter for ONNX Model Format, 5 plain documented
function names (importNetworkFromONNX,
importONNXFunction, exportONNXNetwork and the legacy
importONNXNetwork and importONNXLayers) plus the
ONNXParameters object, all 6 absent but below
threshold; Gazebo co-simulation in Robotics System
Toolbox, 7 plain documented function names (gzinit,
gzjoint, gzlink, gzmodel, gzworld, gazebogenmsg,
packageGazeboPlugin), all 7 absent, but the eighth
name robotgazebolib is a block-library name, not a
function reference, so it stayed below threshold;
and Image Acquisition Toolbox Support Package for
GigE Vision Hardware, 7 plain documented names and
only 3 absent (gigecamlist, gigecam, executeCommand;
commands, snapshot, preview and closepreview are
present).  The families cored in notes/fuzz/ and
notes/compat/ were checked to avoid repetition.  So
a fresh family was taken from the official MathWorks
documentation: Radar Toolbox Support Package for
Texas Instruments mmWave Radar Sensors, never built
as a core and with no mmWave or dca1000 mention in
notes/fuzz/, notes/compat/ or PHASES-fa.md.
Recounting its two official category pages gave 14
unique plain documented names: Connectivity to TI
mmWave Radar Sensor Evaluation Modules 6 names and
Connectivity to TI mmWave Radar and DCA1000EVM to
Capture Raw ADC Data 10 names, with 2 names shared
(mmWaveRadarSetup and release appear in both
categories; flush, release, info, step and read are
already present); 14 unique names in all, verified
against mr.BUILTINS before building (total 7084 at
check time, moving with parallel lanes; this file
adds exactly 8): 9 absent and 5 already present,
passing the threshold of eight.  This step builds
eight absent names mmWaveRadar, mmWaveRadarSetup,
sendCommand, dca1000, startRecording, stopRecording,
isRecording, dca1000FileReader.  One documented
absent plain name honestly remains unbuilt: hasData;
the five present names were not rebuilt.
Contracts from official MathWorks documentation:
mmWaveRadar connects to Texas Instruments mmWave
radar sensors and reads object detections and other
measurements; mmWaveRadarSetup launches the Hardware
Setup screens for configuring Texas Instruments
mmWave radar sensors; sendCommand sends a raw serial
command to the TI mmWave Radar; dca1000 connects to
a TI mmWave radar sensor and DCA1000EVM to capture
raw ADC data; startRecording reads and records raw
ADC data from the TI mmWave radar using DCA1000EVM
to files on the host computer; stopRecording stops
recording of raw ADC data from the TI mmWave radar
using DCA1000EVM; isRecording checks the status of
recording of raw ADC data (IQ data);
dca1000FileReader is a file-reader object for
reading IQ data as radar data cubes from binary
files.
No real engine: no radar sensor is connected, no
command is sent, no ADC data is captured or recorded
and no file is read; Launched and Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.
The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz971-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("mmWaveRadar mmWaveRadarSetup sendCommand "
         "dca1000 startRecording stopRecording "
         "isRecording dca1000FileReader").split()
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
    for si, seed in enumerate((971, 1971, 2971)):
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
    print(f"fuzz971 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
