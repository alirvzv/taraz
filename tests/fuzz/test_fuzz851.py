#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 851 Wireless Testbench (Lane 2).

Zero-mention candidates honestly checked and rejected:
Global Optimization Toolbox and Predictive Maintenance
Toolbox (zero full-name mentions, but cores built at
steps 502/530 under shorter names; ga, particleswarm and
diagnosticFeatureDesigner present); OPC Toolbox (built
at step 730; opcfind, opcda present); Motor Control
Blockset (mcb.* namespaced API, the rest Simulink
blocks); Simscape Multibody, Simscape Fluids and
Simscape Driveline (Simulink blocks, few plain
documented names); SoC Blockset (blocks and soc.*
namespaced); Vehicle Dynamics Blockset (rejected at
step 842 as few/namespaced); Deep Learning HDL Toolbox,
Vision HDL Toolbox and Image Processing HDL Toolbox
(namespaced/blocks, rejected at steps 834/830);
Polyspace Bug Finder (polyspaceBugFinder present);
MATLAB Production Server (server deployment, few plain
names); Simulink Compiler (compiler.* namespaced API);
Simulink Report Generator (slreportgen.* namespaced
classes); AUTOSAR Blockset and DDS Blockset (namespaced,
recorded at step 678); MATLAB Test (matlabtest.*
namespaced classes).  Wireless Testbench has zero
mentions in PHASES-fa.md/DOCS-fa.md and was never built
as a core; a recount of the official MathWorks pages
gave twenty-seven plain documented names, checked
against mr.BUILTINS before building (total 6604 at the
check, moving with parallel lanes; this file adds
exactly 8): the eight core names and seventeen
remainder names absent, capture and transmit already
present.  This step builds the eight core names
basebandTransceiver, basebandTransmitter,
basebandReceiver, preambleDetector, energyDetector,
radioConfigurations, stopTransmission, stopCapture.
Seventeen more documented plain names remain absent and
unbuilt: captureOutputs, isCapturing, getRadioTime,
referenceLockedStatus, hasGPSDO, gpsLockedStatus,
setTimeNextPPS, usrp, plotThreshold,
plotDetectionSignals, loLockedStatus, getTimeLastPPS,
getGPSTime, getGPSNMEA, setCommandTime, getCommandTime,
clearCommandTime.  Contracts from official MathWorks
documentation: basebandTransceiver configures an SDR as
a baseband transceiver, basebandTransmitter as a
transmitter and basebandReceiver as a receiver;
preambleDetector detects and captures a signal by
correlation with a known preamble sequence and
energyDetector by an increase in signal energy;
radioConfigurations lists saved radio setup
configurations; stopTransmission stops transmission and
stopCapture stops a background capture.  No real
engine: no radio is configured, no IQ waveform is
transmitted or captured, no detection happens;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each name
really stores in this process's registry (Stored 1;
NumModels counts that dimension pair, NumType that type
for the pair) and TotalParams/Checksum are recomputed
in closed form from the inputs, Simulated 1.  Seeded
fuzz (three seeds) compares against the independent
closed-form reference below.  Deviations D1-D8 in
fuzz851-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("basebandTransceiver basebandTransmitter "
         "basebandReceiver preambleDetector "
         "energyDetector radioConfigurations "
         "stopTransmission stopCapture").split()
REJECTED = ("basebandTransceivers basebandTransmitters "
            "basebandReceivers preambleDetectors "
            "energyDetectors radioConfiguration "
            "stopTransmissions stopCaptures "
            "BasebandTransceiver PreambleDetector "
            "RadioConfigurations StopCapture").split()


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


class TestFuzz851(unittest.TestCase):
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
            "a=basebandTransceiver(11,4);"
            " b=basebandTransmitter(11,4);"
            " c=basebandReceiver(11,4);"
            " d=preambleDetector(11,4);"
            " e=energyDetector(11,4);"
            " f=radioConfigurations(11,4);"
            " g=stopTransmission(11,4);"
            " h=stopCapture(11,4);"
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
                "h=basebandTransceiver(0,4); s=h.Stored;",
                "h=basebandTransceiver(2,-1); s=h.Stored;",
                "h=basebandTransmitter(2); s=h.Stored;",
                "h=basebandTransmitter(2.5,4); s=h.Stored;",
                "h=basebandReceiver(3,1.5); s=h.Stored;",
                "h=basebandReceiver([3 3],4); s=h.Stored;",
                "h=preambleDetector(0,1); s=h.Stored;",
                "h=preambleDetector(3,1,2); s=h.Stored;",
                "h=energyDetector(0,4); s=h.Stored;",
                "h=energyDetector(2.5,4); s=h.Stored;",
                "h=radioConfigurations(-3,4); s=h.Stored;",
                "h=radioConfigurations(); s=h.Stored;",
                "h=stopTransmission([2 2],4); s=h.Stored;",
                "h=stopTransmission(2,4,5); s=h.Stored;",
                "h=stopCapture(0,4); s=h.Stored;",
                "h=stopCapture(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((851, 1851, 2851)):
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
                    f"a=basebandTransceiver({m},{p});"
                    f" b=basebandTransmitter({m},{p});"
                    f" c=basebandReceiver({m},{p});"
                    f" d=preambleDetector({m},{p});"
                    f" e=energyDetector({m},{p});"
                    f" f=radioConfigurations({m},{p});"
                    f" g=stopTransmission({m},{p});"
                    f" h=stopCapture({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz851 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented objects configure a real SDR radio;
        # registry Launched is 0
        e = env("h=basebandTransceiver(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_transceiver_object(self):
        # documented basebandTransceiver configures an
        # SDR as transceiver; Launched is 0
        e = env("h=basebandTransceiver(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_transmit_capture(self):
        # documented transmitter/receiver send and
        # capture IQ data; Connected is 0
        e = env("h=basebandTransmitter(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_detectors(self):
        # documented preamble/energy detectors detect
        # and capture signals; Connected is 0
        e = env("h=preambleDetector(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_radio_configurations(self):
        # documented radioConfigurations lists saved
        # radio setups; Connected is 0
        e = env("h=radioConfigurations(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_stop_functions(self):
        # documented stopTransmission/stopCapture stop
        # real transmission/capture; Connected is 0
        e = env("h=stopTransmission(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_radio_syntax(self):
        # documented objects take a radio setup name and
        # name-value properties, not two analytic
        # dimensions; Launched is 0
        e = env("h=energyDetector(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented captureOutputs/isCapturing/usrp etc.
        # remain unbuilt and no wt.radio.* object is
        # simulated; Launched is 0
        e = env("h=stopCapture(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
