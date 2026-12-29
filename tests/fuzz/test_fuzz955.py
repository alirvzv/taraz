#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 955 ADALM-Pluto Radio support package
(Lane 2).

The queued candidates did not pass the threshold of
eight absent plain documented names: Simulink Check
one, Wireless HDL Toolbox two, MATLAB Coder three,
Motor Control Blockset zero and Simulink Desktop
Real-Time and Vision HDL Toolbox six each (step 943
recount, confirmed at step 947).  Fresh candidates in
this step were also honestly counted and rejected:
MATLAB Support Package for Ryze Tello Drones, 22
unique plain documented names but only 3 absent (ryze,
ryzelist, ryzesetup; the other 19 already present from
Parrot); MATLAB Support Package for USB Webcams, 6
names and 1 absent (webcamlist); MATLAB Support
Package for IP Cameras, 4 names and 1 absent (ipcam);
MATLAB Support Package for Apple iOS Sensors, 12 names
and 0 absent; Image Acquisition Toolbox Support
Package for GigE Vision Hardware, 7 names and 3 absent
(gigecamlist, gigecam, executeCommand); and ThingSpeak,
2 documented names (thingSpeakRead, thingSpeakWrite),
both absent but below threshold.  The families cored
in notes/fuzz/ were checked to avoid repetition.  So a
fresh family was taken from the official MathWorks
documentation: Communications Toolbox Support Package
for Analog Devices ADALM-Pluto Radio, never built as a
core.  Recounting its official category pages
(Installation and Setup 4 entries, Radio Configuration
8 entries, Radio I/O 6 entries; the other categories
list no functions) gave 18 entries, 10 unique plain
documented names after dropping duplicates, verified
against mr.BUILTINS before building (total 7020 at
check time, moving with parallel lanes; this file adds
exactly 8): 8 absent and 2 already present (info,
capture), exactly passing the threshold of eight.
This step builds all eight absent names findsdr, configurePlutoRadio, findPlutoRadio, sdrdev, sdrrx, sdrtx, designCustomFilter, transmitRepeat.
No other documented plain name remains absent; the two
present names info and capture were not rebuilt.
Contracts from official MathWorks documentation: findsdr reports the status of software-defined radios connected to the host computer; configurePlutoRadio configures ADALM-PLUTO radio firmware; findPlutoRadio reports information about attached radios; sdrdev creates a radio object for specific radio hardware; sdrrx creates a receiver System object for radio hardware; sdrtx creates a transmitter System object for radio hardware; designCustomFilter designs a custom filter for the Analog Devices AD936x RF chip; transmitRepeat downloads a waveform to the radio and repeatedly transmits it over the air.
No real engine: no radio is searched or configured, no
radio/receiver/transmitter object is created, no
filter is designed and no waveform is transmitted;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each
name really stores in this process's registry (Stored
1; NumModels counts that dimension pair, NumType that
type for the pair) and TotalParams/Checksum are
recomputed in closed form from the inputs, Simulated
1.
Seeded fuzz (three seeds) compares against the
independent closed-form reference below, mirrored in
fuzz/fuzz955_pluto_radio.py.  Deviations D1-D8 in
fuzz955-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("findsdr configurePlutoRadio findPlutoRadio sdrdev sdrrx sdrtx designCustomFilter transmitRepeat").split()
REJECTED = ("findsdrs configurePlutoRadios findPlutoRadios sdrdevs sdrrxs sdrtxs designCustomFilters transmitRepeats findsdrx sdrdevx sdrrxx transmitRepeatx").split()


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


class TestFuzz955(unittest.TestCase):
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
            "a=findsdr(11,4); b=configurePlutoRadio(11,4); c=findPlutoRadio(11,4); d=sdrdev(11,4); e=sdrrx(11,4); f=sdrtx(11,4); g=designCustomFilter(11,4); h=transmitRepeat(11,4);"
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
                "h=findsdr(0,4); s=h.Stored;",
                "h=configurePlutoRadio(0,4); s=h.Stored;",
                "h=findPlutoRadio(0,4); s=h.Stored;",
                "h=sdrdev(0,4); s=h.Stored;",
                "h=sdrrx(0,4); s=h.Stored;",
                "h=sdrtx(0,4); s=h.Stored;",
                "h=designCustomFilter(0,4); s=h.Stored;",
                "h=transmitRepeat(0,4); s=h.Stored;",
                "h=findsdr(2); s=h.Stored;",
                "h=configurePlutoRadio(2.5,4); s=h.Stored;",
                "h=findPlutoRadio([3 3],4); s=h.Stored;",
                "h=sdrdev(3,1,2); s=h.Stored;",
                "h=sdrrx(); s=h.Stored;",
                "h=sdrtx([2 2],4); s=h.Stored;",
                "h=designCustomFilter(2,4,5); s=h.Stored;",
                "h=transmitRepeat(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((955, 1955, 2955)):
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
                    f"a=findsdr({m},{p});"
                    f" b=configurePlutoRadio({m},{p});"
                    f" c=findPlutoRadio({m},{p});"
                    f" d=sdrdev({m},{p});"
                    f" e=sdrrx({m},{p});"
                    f" f=sdrtx({m},{p});"
                    f" g=designCustomFilter({m},{p});"
                    f" h=transmitRepeat({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz955 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_findsdr(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=findsdr(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_configureplutoradio(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=configurePlutoRadio(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_findplutoradio(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=findPlutoRadio(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_sdrdev(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=sdrdev(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_sdrrx(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=sdrrx(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_sdrtx(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=sdrtx(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_designcustomfilter(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=designCustomFilter(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_transmitrepeat(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=transmitRepeat(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
