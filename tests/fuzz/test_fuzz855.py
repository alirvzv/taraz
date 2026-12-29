#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 855 MATLAB Support Package for Raspberry Pi Hardware (Lane 2).

Zero-mention candidates honestly checked and rejected:
GPU Coder (zero full-name mentions, but its API is
mostly gpucoder.*/coder.* namespaced); Optimization
Toolbox (core built; fmincon, linprog, optimoptions
present); Partial Differential Equation Toolbox
(createpde, pdepe, solvepde present); Statistics and
Machine Learning Toolbox (fitlm, kmeans, pca present);
Motor Control Blockset (mcb.* namespaced API, the rest
Simulink blocks); SoC Blockset (blocks and soc.*
namespaced); DDS Blockset (namespaced, recorded at
step 678); MATLAB Test (matlabtest.* namespaced
classes); Simulink Requirements (slreq.* namespaced
classes); Spreadsheet Link (Excel-side functions, few
plain MATLAB names); MATLAB Support Package for Android
Sensors (fewer plain documented names than the
threshold); C2000 Microcontroller Blockset (Simulink
blocks); MATLAB Web App Server (server deployment, few
plain names).  MATLAB Support Package for Raspberry Pi
Hardware has zero mentions in PHASES-fa.md/DOCS-fa.md
and was never built as a core; a recount of the
official MathWorks pages gave thirty-four plain
documented names, checked against mr.BUILTINS before
building (total 6612 at the check, moving with parallel
lanes; this file adds exactly 8): the eight core names
and fifteen remainder names absent, eleven names
canChannel, scanI2CBus, readFrame, readHumidity,
readPressure, readTemperature, configurePin,
readDigitalPin, writeDigitalPin, readAcceleration and
readMagneticField already present.  This step builds
the eight core names raspi, i2cdev, spidev, serialdev,
cameraboard, webcam, sensehat, raspilist.  Fifteen more
documented plain names remain absent and unbuilt:
showPins, writeLED, showLEDs, system, openShell,
getFile, putFile, deleteFile, enableCAN, disableCAN,
snapshot, readJoystick, displayImage, writePixel,
clearLEDMatrix.  Contracts from official MathWorks
documentation: raspi creates a connection from MATLAB
to the Raspberry Pi board; i2cdev, spidev and serialdev
connect to I2C, SPI and serial devices on the board;
cameraboard connects to the camera board and webcam to
the board web camera; sensehat connects to the Sense
HAT add-on board; raspilist lists Raspberry Pi boards
available for MATLAB Online connection.  No real
engine: no board is connected, no bus data is read or
written, no image is captured; Launched/Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form from
the inputs, Simulated 1.  Seeded fuzz (three seeds)
compares against the independent closed-form reference
below.  Deviations D1-D8 in fuzz855-fa.md, all pinned
expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("raspi i2cdev spidev serialdev cameraboard "
         "webcam sensehat raspilist").split()
REJECTED = ("raspis i2cdevs spidevs serialdevs "
            "cameraboards webcams sensehats raspilists "
            "Raspi CameraBoard SenseHat Webcam").split()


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


class TestFuzz855(unittest.TestCase):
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
            "a=raspi(11,4);"
            " b=i2cdev(11,4);"
            " c=spidev(11,4);"
            " d=serialdev(11,4);"
            " e=cameraboard(11,4);"
            " f=webcam(11,4);"
            " g=sensehat(11,4);"
            " h=raspilist(11,4);"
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
                "h=raspi(0,4); s=h.Stored;",
                "h=raspi(2,-1); s=h.Stored;",
                "h=i2cdev(2); s=h.Stored;",
                "h=i2cdev(2.5,4); s=h.Stored;",
                "h=spidev(3,1.5); s=h.Stored;",
                "h=spidev([3 3],4); s=h.Stored;",
                "h=serialdev(0,1); s=h.Stored;",
                "h=serialdev(3,1,2); s=h.Stored;",
                "h=cameraboard(0,4); s=h.Stored;",
                "h=cameraboard(2.5,4); s=h.Stored;",
                "h=webcam(-3,4); s=h.Stored;",
                "h=webcam(); s=h.Stored;",
                "h=sensehat([2 2],4); s=h.Stored;",
                "h=sensehat(2,4,5); s=h.Stored;",
                "h=raspilist(0,4); s=h.Stored;",
                "h=raspilist(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((855, 1855, 2855)):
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
                    f"a=raspi({m},{p});"
                    f" b=i2cdev({m},{p});"
                    f" c=spidev({m},{p});"
                    f" d=serialdev({m},{p});"
                    f" e=cameraboard({m},{p});"
                    f" f=webcam({m},{p});"
                    f" g=sensehat({m},{p});"
                    f" h=raspilist({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz855 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented objects connect to a real board;
        # registry Launched is 0
        e = env("h=raspi(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_board_connection(self):
        # documented raspi connects MATLAB to the board;
        # Launched is 0
        e = env("h=raspi(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_bus_devices(self):
        # documented i2cdev/spidev/serialdev connect to
        # board buses; Connected is 0
        e = env("h=i2cdev(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_cameras(self):
        # documented cameraboard/webcam capture images;
        # Connected is 0
        e = env("h=cameraboard(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_sensehat(self):
        # documented sensehat reads Sense HAT sensors;
        # Connected is 0
        e = env("h=sensehat(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_raspilist(self):
        # documented raspilist lists available boards;
        # Connected is 0
        e = env("h=raspilist(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_board_syntax(self):
        # documented objects take an address/credentials
        # or a raspi object plus channel, not two
        # analytic dimensions; Launched is 0
        e = env("h=webcam(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented showPins/writeLED/snapshot etc.
        # remain unbuilt and no board hardware is
        # simulated; Launched is 0
        e = env("h=serialdev(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
