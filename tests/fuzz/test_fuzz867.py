#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 867 MATLAB Support Package for Android
Sensors (Lane 2, REDO replacing the Ryze Tello version
that collided with compat866; no ryze/moveback/movedown/
moveleft/moveright/moveup/snapshot/closePreview/
BatteryLevel is built here).

Candidates honestly checked: the first candidate,
MATLAB Support Package for Android Sensors, has zero
mentions in PHASES-fa.md/DOCS-fa.md, was never built,
and met the threshold, so later candidates were not
needed; Database Toolbox, Financial Toolbox, MATLAB
Compiler, Embedded Coder, HDL Coder, Fixed-Point
Designer, Simulink Test, Simulink Coverage, Requirements
Toolbox, System Composer, Simulink PLC Coder and MATLAB
Report Generator are mentioned in PHASES-fa.md and fail
the zero-mention condition, and the remaining
zero-mention candidates (Apple iOS Sensors, BeagleBone
Black, LEGO MINDSTORMS NXT, Simulink Arduino, ARM
Cortex-A, Altera SoC, Xilinx Zynq, Simulink Coder, IEC
Certification Kit, DO Qualification Kit, Polyspace Bug
Finder, Simulink Report Generator) are deferred past
this step.  A recount of the official MathWorks page
gave twelve plain documented names, checked against
mr.BUILTINS before building (total 6669 at check time,
moving with parallel lanes; this file adds exactly 8):
ten names absent, camera and snapshot already present.
This step builds the eight core names mobiledev,
mobiledevlist, accellog, angvellog, magfieldlog,
orientlog, poslog, discardlogs.  Two more documented
plain names remain absent and unbuilt:
readMobileSensorData, readAudio.  Contracts from
official MathWorks documentation: mobiledev creates a
mobile device object to acquire sensor data;
mobiledevlist lists mobile devices with accessible
sensor data; accellog returns logged acceleration data;
angvellog returns logged angular velocity data;
magfieldlog returns logged magnetic field data;
orientlog returns logged orientation data; poslog
returns logged position data; discardlogs discards all
logged sensor data.  No real engine: no Android device
is connected, no sensor is read, no log is discarded;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each name
really stores in this process's registry (Stored 1;
NumModels counts that dimension pair, NumType that type
for the pair) and TotalParams/Checksum are recomputed
in closed form from the inputs, Simulated 1.  Seeded
fuzz (three seeds) compares against the independent
closed-form reference below.  Deviations D1-D8 in
fuzz867-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("mobiledev mobiledevlist accellog angvellog "
         "magfieldlog orientlog poslog discardlogs").split()
REJECTED = ("mobiledevs mobiledevlists accellogs angvellogs "
            "magfieldlogs orientlogs poslogs discardlogss "
            "Mobiledev Accellog Poslog Discardlogs").split()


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


class TestFuzz867(unittest.TestCase):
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
            "a=mobiledev(11,4);"
            " b=mobiledevlist(11,4);"
            " c=accellog(11,4);"
            " d=angvellog(11,4);"
            " e=magfieldlog(11,4);"
            " f=orientlog(11,4);"
            " g=poslog(11,4);"
            " h=discardlogs(11,4);"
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
                "h=mobiledev(0,4); s=h.Stored;",
                "h=mobiledev(2,-1); s=h.Stored;",
                "h=mobiledevlist(2); s=h.Stored;",
                "h=mobiledevlist(2.5,4); s=h.Stored;",
                "h=accellog(3,1.5); s=h.Stored;",
                "h=accellog([3 3],4); s=h.Stored;",
                "h=angvellog(0,1); s=h.Stored;",
                "h=angvellog(3,1,2); s=h.Stored;",
                "h=magfieldlog(0,4); s=h.Stored;",
                "h=magfieldlog(2.5,4); s=h.Stored;",
                "h=orientlog(-3,4); s=h.Stored;",
                "h=orientlog(); s=h.Stored;",
                "h=poslog([2 2],4); s=h.Stored;",
                "h=poslog(2,4,5); s=h.Stored;",
                "h=discardlogs(0,4); s=h.Stored;",
                "h=discardlogs(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((867, 1867, 2867)):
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
                    f"a=mobiledev({m},{p});"
                    f" b=mobiledevlist({m},{p});"
                    f" c=accellog({m},{p});"
                    f" d=angvellog({m},{p});"
                    f" e=magfieldlog({m},{p});"
                    f" f=orientlog({m},{p});"
                    f" g=poslog({m},{p});"
                    f" h=discardlogs({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz867 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented objects connect to a real Android device;
        # registry Launched is 0
        e = env("h=mobiledev(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_device_connection(self):
        # documented mobiledev creates a device object;
        # Launched is 0
        e = env("h=mobiledev(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_accel_angvel_logs(self):
        # documented accellog/angvellog return logged data;
        # Connected is 0
        e = env("h=accellog(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_mag_orient_logs(self):
        # documented magfieldlog/orientlog return logged data;
        # Connected is 0
        e = env("h=magfieldlog(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_pos_log(self):
        # documented poslog returns logged position;
        # Connected is 0
        e = env("h=poslog(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_discardlogs(self):
        # documented discardlogs discards logged data;
        # Connected is 0
        e = env("h=discardlogs(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_device_syntax(self):
        # documented functions take a mobiledev object,
        # not two analytic dimensions; Launched is 0
        e = env("h=orientlog(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented readMobileSensorData/readAudio
        # remain unbuilt and no Android hardware is
        # simulated; Launched is 0
        e = env("h=accellog(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
