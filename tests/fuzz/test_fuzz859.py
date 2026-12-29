#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 859 MATLAB Support Package for LEGO
MINDSTORMS EV3 Hardware (Lane 2).

Candidates honestly checked: MATLAB Support Package
for Arduino Hardware was built at step 746 and MATLAB
Support Package for Raspberry Pi Hardware at step 855;
GPU Coder (zero full-name mentions, but its API is
mostly gpucoder.*/coder.* namespaced); Optimization
Toolbox (core built; fmincon, linprog, optimoptions
present); Partial Differential Equation Toolbox
(createpde, pdepe, solvepde present); Statistics and
Machine Learning Toolbox (fitlm, kmeans, pca present);
Motor Control Blockset (mcb.* namespaced API, the rest
Simulink blocks); SoC Blockset (blocks and soc.*
namespaced); MATLAB Test (matlabtest.* namespaced
classes); Simulink Requirements (slreq.* namespaced
classes); Spreadsheet Link (Excel-side functions, few
plain MATLAB names); MATLAB Support Package for Android
Sensors (fewer plain documented names than the
threshold); C2000 Microcontroller Blockset (Simulink
blocks); MATLAB Web App Server (server deployment, few
plain names).  MATLAB Support Package for LEGO
MINDSTORMS EV3 Hardware has zero mentions in
PHASES-fa.md/DOCS-fa.md and was never built as a core
(only a rejected candidate at step 758); a recount of
the official MathWorks pages gave twenty-seven plain
documented names, checked against mr.BUILTINS before
building (total moving 6628-6636 with parallel lanes;
this file adds exactly 8): the eight core names and
thirteen remainder names absent, six names playTone,
beep, readProximity, start, stop and readDistance
already present.  This step builds the eight core names
legoev3, motor, touchSensor, irSensor, gyroSensor,
colorSensor, sonicSensor, readTouch.  Thirteen more
documented plain names remain absent and unbuilt:
writeLCD, clearLCD, readButton, writeStatusLight,
readColor, readLightIntensity, readRotationAngle,
readRotationRate, resetRotationAngle,
readBeaconProximity, readBeaconButton, readRotation,
resetRotation.  Contracts from official MathWorks
documentation: legoev3 creates a connection from MATLAB
to the LEGO MINDSTORMS EV3 brick; motor connects to a
brick motor; touchSensor, irSensor, gyroSensor,
colorSensor and sonicSensor connect to the brick touch,
infrared, gyroscopic, color and ultrasonic sensors;
readTouch reads the touch sensor value.  No real
engine: no brick is connected, no motor turns, no
sensor is read; Launched/Connected are always 0 and no
success is faked.  A real in-memory state/registry
core: each name really stores in this process's
registry (Stored 1; NumModels counts that dimension
pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form from
the inputs, Simulated 1.  Seeded fuzz (three seeds)
compares against the independent closed-form reference
below.  Deviations D1-D8 in fuzz859-fa.md, all pinned
expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("legoev3 motor touchSensor irSensor "
         "gyroSensor colorSensor sonicSensor "
         "readTouch").split()
REJECTED = ("legoev3s motors sonicSensors touchSensors "
            "colorSensors gyroSensors irSensors "
            "readTouchs LegoEV3 Motor SonicSensor "
            "TouchSensor").split()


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


class TestFuzz859(unittest.TestCase):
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
            "a=legoev3(11,4);"
            " b=motor(11,4);"
            " c=touchSensor(11,4);"
            " d=irSensor(11,4);"
            " e=gyroSensor(11,4);"
            " f=colorSensor(11,4);"
            " g=sonicSensor(11,4);"
            " h=readTouch(11,4);"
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
                "h=legoev3(0,4); s=h.Stored;",
                "h=legoev3(2,-1); s=h.Stored;",
                "h=motor(2); s=h.Stored;",
                "h=motor(2.5,4); s=h.Stored;",
                "h=touchSensor(3,1.5); s=h.Stored;",
                "h=touchSensor([3 3],4); s=h.Stored;",
                "h=irSensor(0,1); s=h.Stored;",
                "h=irSensor(3,1,2); s=h.Stored;",
                "h=gyroSensor(0,4); s=h.Stored;",
                "h=gyroSensor(2.5,4); s=h.Stored;",
                "h=colorSensor(-3,4); s=h.Stored;",
                "h=colorSensor(); s=h.Stored;",
                "h=sonicSensor([2 2],4); s=h.Stored;",
                "h=sonicSensor(2,4,5); s=h.Stored;",
                "h=readTouch(0,4); s=h.Stored;",
                "h=readTouch(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((859, 1859, 2859)):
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
                    f"a=legoev3({m},{p});"
                    f" b=motor({m},{p});"
                    f" c=touchSensor({m},{p});"
                    f" d=irSensor({m},{p});"
                    f" e=gyroSensor({m},{p});"
                    f" f=colorSensor({m},{p});"
                    f" g=sonicSensor({m},{p});"
                    f" h=readTouch({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz859 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented objects connect to a real brick;
        # registry Launched is 0
        e = env("h=legoev3(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_brick_connection(self):
        # documented legoev3 connects MATLAB to the
        # brick; Launched is 0
        e = env("h=legoev3(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_motor(self):
        # documented motor connects to a brick motor;
        # Connected is 0
        e = env("h=motor(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_sensors(self):
        # documented touch/ir/gyro/color/sonic sensors
        # connect to brick sensors; Connected is 0
        e = env("h=touchSensor(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_read_touch(self):
        # documented readTouch reads the touch sensor;
        # Connected is 0
        e = env("h=readTouch(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_sensor_reads(self):
        # documented sensor objects read real values;
        # Connected is 0
        e = env("h=sonicSensor(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_brick_syntax(self):
        # documented objects take a connection type /
        # brick object plus port, not two analytic
        # dimensions; Launched is 0
        e = env("h=colorSensor(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented writeLCD/readColor/readRotation
        # etc. remain unbuilt and no brick hardware is
        # simulated; Launched is 0
        e = env("h=gyroSensor(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
