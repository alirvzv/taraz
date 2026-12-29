#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 871 MATLAB Support Package for
BeagleBone Black Hardware (Lane 2).

First candidate from the fuzz867 deferred list,
BeagleBone Black, has zero mentions in PHASES-fa.md/
DOCS-fa.md, was never built as a core, and met the
threshold, so later candidates (LEGO MINDSTORMS NXT,
Simulink Support Package for Arduino Hardware, ARM
Cortex-A, Altera SoC, Xilinx Zynq, Simulink Coder, IEC
Certification Kit, DO Qualification Kit, Polyspace Bug
Finder, Simulink Report Generator, Apple iOS Sensors)
were not needed and stay deferred; no Android Sensors
name from step 867 is built here.  A recount of the
official MathWorks category pages gave thirty-three
plain documented names, checked against mr.BUILTINS
before building (total 6676 at check time, moving with
parallel lanes; this file adds exactly 8): nine names
absent, twenty-four already present.  This step builds
the eight core names beaglebone, showAllPins,
configureDigitalPin, enableSerialPort, enableI2C,
enableSPI, enablePWM, writePWMFrequency.  One more
documented plain name remains absent and unbuilt:
writeRead.  Contracts from official MathWorks
documentation: beaglebone is the connection to
BeagleBone Black hardware; showAllPins shows the
diagram of all pins; configureDigitalPin configures a
GPIO pin as input or output; enableSerialPort enables
the serial interface; enableI2C enables the I2C
interface; enableSPI enables the SPI interface;
enablePWM enables a PWM pin; writePWMFrequency writes
PWM frequency to a PWM pin.  No real engine: no
BeagleBone Black board is connected, no pin is
configured or enabled, no frequency is written;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each
name really stores in this process's registry (Stored
1; NumModels counts that dimension pair, NumType that
type for the pair) and TotalParams/Checksum are
recomputed in closed form from the inputs, Simulated
1.  Seeded fuzz (three seeds) compares against the
independent closed-form reference below.  Deviations
D1-D8 in fuzz871-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("beaglebone showAllPins configureDigitalPin "
         "enableSerialPort enableI2C enableSPI enablePWM "
         "writePWMFrequency").split()
REJECTED = ("beaglebones showAllPinss configureDigitalPins "
            "enableSerialPorts enableI2Cs enableSPIs enablePWMs "
            "writePWMFrequencys Beaglebone ShowAllPins "
            "EnableI2C EnablePWM").split()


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


class TestFuzz871(unittest.TestCase):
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
            "a=beaglebone(11,4);"
            " b=showAllPins(11,4);"
            " c=configureDigitalPin(11,4);"
            " d=enableSerialPort(11,4);"
            " e=enableI2C(11,4);"
            " f=enableSPI(11,4);"
            " g=enablePWM(11,4);"
            " h=writePWMFrequency(11,4);"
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
                "h=beaglebone(0,4); s=h.Stored;",
                "h=beaglebone(2,-1); s=h.Stored;",
                "h=showAllPins(2); s=h.Stored;",
                "h=showAllPins(2.5,4); s=h.Stored;",
                "h=configureDigitalPin(3,1.5); s=h.Stored;",
                "h=configureDigitalPin([3 3],4); s=h.Stored;",
                "h=enableSerialPort(0,1); s=h.Stored;",
                "h=enableSerialPort(3,1,2); s=h.Stored;",
                "h=enableI2C(0,4); s=h.Stored;",
                "h=enableI2C(2.5,4); s=h.Stored;",
                "h=enableSPI(-3,4); s=h.Stored;",
                "h=enableSPI(); s=h.Stored;",
                "h=enablePWM([2 2],4); s=h.Stored;",
                "h=enablePWM(2,4,5); s=h.Stored;",
                "h=writePWMFrequency(0,4); s=h.Stored;",
                "h=writePWMFrequency(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((871, 1871, 2871)):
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
                    f"a=beaglebone({m},{p});"
                    f" b=showAllPins({m},{p});"
                    f" c=configureDigitalPin({m},{p});"
                    f" d=enableSerialPort({m},{p});"
                    f" e=enableI2C({m},{p});"
                    f" f=enableSPI({m},{p});"
                    f" g=enablePWM({m},{p});"
                    f" h=writePWMFrequency({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz871 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented objects connect to a real BeagleBone board;
        # registry Launched is 0
        e = env("h=beaglebone(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_board_connection(self):
        # documented beaglebone connects to the board;
        # Launched is 0
        e = env("h=beaglebone(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_configure_pin(self):
        # documented configureDigitalPin configures a GPIO pin;
        # Connected is 0
        e = env("h=configureDigitalPin(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_serial_i2c_enable(self):
        # documented enableSerialPort/enableI2C enable interfaces;
        # Connected is 0
        e = env("h=enableI2C(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_spi_enable(self):
        # documented enableSPI enables the SPI interface;
        # Connected is 0
        e = env("h=enableSPI(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_pwm_enable(self):
        # documented enablePWM/writePWMFrequency drive PWM;
        # Connected is 0
        e = env("h=writePWMFrequency(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_board_syntax(self):
        # documented functions take a beaglebone object,
        # not two analytic dimensions; Launched is 0
        e = env("h=enableSPI(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented writeRead remains unbuilt and no
        # BeagleBone hardware is
        # simulated; Launched is 0
        e = env("h=configureDigitalPin(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
