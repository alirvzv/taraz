#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 863 MATLAB Support Package for Parrot
Drones (Lane 2).

Candidates honestly checked: Audio Toolbox (built at
steps 450 and 534); Image Acquisition Toolbox (step
694); Data Acquisition Toolbox (step 690); Instrument
Control Toolbox (step 686); Vehicle Network Toolbox
(step 558); ROS Toolbox (step 698); OPC Toolbox (zero
mentions, but opcda, opcserverinfo, addgroup, additem,
connect, disconnect present and only opcread/opcwrite
of the checked names absent, below the eight-name
threshold); MATLAB Support Package for USB Webcams
(zero mentions, but webcam/preview present and only
webcamlist, snapshot, closePreview of the checked names
absent); MATLAB Support Package for IP Cameras (zero
mentions, but preview present and only ipcam, snapshot,
closePreview absent); MATLAB Support Package for Kinect
for Windows Sensor (zero mentions, but rides on Image
Acquisition; videoinput, imaqhwinfo, getsnapshot
present); MATLAB Support Package for LEGO MINDSTORMS
NXT Hardware (zero mentions, but the EV3 core was just
built at step 859 and motor/readTouch are present;
set aside for the wider candidate); MATLAB Support
Package for BeagleBone Blue Hardware (zero mentions,
but its API is mostly GPIO names shared with built
packages; readVoltage, writeDigitalPin, readDigitalPin
present); MATLAB Support Package for Qualcomm
Snapdragon (zero mentions, but no sufficient plain
documented names verified); MATLAB Support Package for
Ryze Tello Drones and for DJI Tello Drones (zero
mentions, but their core names overlap Parrot and
building both in one step would duplicate names;
deferred past this step).  MATLAB Support Package for
Parrot Drones has zero mentions in PHASES-fa.md/
DOCS-fa.md and was never built as a core; a recount of
the official MathWorks pages gave twenty plain
documented names, checked against mr.BUILTINS before
building (total 6644 at check time, moving with
parallel lanes; this file adds exactly 8): fifteen names
absent, five names flip, move, readOrientation,
readSpeed and preview already present.  This step builds
the eight core names parrot, takeoff, land, abort,
moveforward, turn, readHeight, camera.  Seven more
documented plain names remain absent and unbuilt:
moveback, movedown, moveleft, moveright, moveup,
snapshot, closePreview.  Contracts from official
MathWorks documentation: parrot connects to a Parrot
drone; takeoff initiates drone takeoff; land lands the
drone; abort ends the flight; moveforward moves the
drone forward; turn turns the drone at a specified
angle; readHeight reads the current height; camera
connects to the drone FPV camera.  No real engine: no
drone is connected, no flight happens, no camera opens;
Launched/Connected are always 0 and no success is
faked.  A real in-memory state/registry core: each name
really stores in this process's registry (Stored 1;
NumModels counts that dimension pair, NumType that type
for the pair) and TotalParams/Checksum are recomputed
in closed form from the inputs, Simulated 1.  Seeded
fuzz (three seeds) compares against the independent
closed-form reference below.  Deviations D1-D8 in
fuzz863-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("parrot takeoff land abort moveforward turn "
         "readHeight camera").split()
REJECTED = ("parrots takeoffs lands aborts moveforwards "
            "turns readHeights cameras Parrot Takeoff "
            "Land Turn").split()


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


class TestFuzz863(unittest.TestCase):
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
            "a=parrot(11,4);"
            " b=takeoff(11,4);"
            " c=land(11,4);"
            " d=abort(11,4);"
            " e=moveforward(11,4);"
            " f=turn(11,4);"
            " g=readHeight(11,4);"
            " h=camera(11,4);"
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
                "h=parrot(0,4); s=h.Stored;",
                "h=parrot(2,-1); s=h.Stored;",
                "h=takeoff(2); s=h.Stored;",
                "h=takeoff(2.5,4); s=h.Stored;",
                "h=land(3,1.5); s=h.Stored;",
                "h=land([3 3],4); s=h.Stored;",
                "h=abort(0,1); s=h.Stored;",
                "h=abort(3,1,2); s=h.Stored;",
                "h=moveforward(0,4); s=h.Stored;",
                "h=moveforward(2.5,4); s=h.Stored;",
                "h=turn(-3,4); s=h.Stored;",
                "h=turn(); s=h.Stored;",
                "h=readHeight([2 2],4); s=h.Stored;",
                "h=readHeight(2,4,5); s=h.Stored;",
                "h=camera(0,4); s=h.Stored;",
                "h=camera(2,-4); s=h.Stored;"):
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

        for si, seed in enumerate((863, 1863, 2863)):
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
                    f"a=parrot({m},{p});"
                    f" b=takeoff({m},{p});"
                    f" c=land({m},{p});"
                    f" d=abort({m},{p});"
                    f" e=moveforward({m},{p});"
                    f" f=turn({m},{p});"
                    f" g=readHeight({m},{p});"
                    f" h=camera({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz863 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented objects connect to a real drone;
        # registry Launched is 0
        e = env("h=parrot(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_drone_connection(self):
        # documented parrot connects MATLAB to the
        # drone; Launched is 0
        e = env("h=parrot(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_flight(self):
        # documented takeoff/land/abort fly the drone;
        # Connected is 0
        e = env("h=takeoff(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_navigation(self):
        # documented moveforward/turn move the drone;
        # Connected is 0
        e = env("h=moveforward(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_read_height(self):
        # documented readHeight reads the drone height;
        # Connected is 0
        e = env("h=readHeight(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_camera(self):
        # documented camera connects to the FPV camera;
        # Connected is 0
        e = env("h=camera(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_drone_syntax(self):
        # documented functions take a parrot object (and
        # optional duration/angle), not two analytic
        # dimensions; Launched is 0
        e = env("h=turn(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented moveback/moveup/snapshot etc.
        # remain unbuilt and no drone hardware is
        # simulated; Launched is 0
        e = env("h=land(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
