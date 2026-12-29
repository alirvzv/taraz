#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 891 MATLAB Coder Support Package for
NVIDIA Jetson and NVIDIA DRIVE Platforms (Lane 2).

Fresh candidates were checked in order and six honestly
rejected: Model-Based Calibration Toolbox has fourteen
plain documented names checked (fitlookupn,
calibratepmsm, xregstatsmodel, mbcproject, mbcrunner
and nine method names), all fourteen absent, absent
count 14, below the sixteen threshold; SoC Blockset
has seven plain documented names (socModelAnalyzer,
socFunctionAnalyzer, socAlgorithmAnalyzerReport,
socExportReferenceDesign, socTaskSchedulability,
socCreateModel, socModelBuilder) and with the four AMD
support-package names fpga, jtagchain, xilinxsoc,
zynqlib eleven checked, all eleven absent, absent
count 11; Spreadsheet Link has ten plain documented
names (mlappendmatrix, mlauto, mlclose, mldelete,
mlgetmatrix, mlgetvar, mlputmatrix, mlputvar,
mlstartdir, mluse), all ten absent, absent count 10;
Simulink Design Optimization has sixteen plain
documented names checked, twelve present and only
prepareToDeploy, updateIOData, restore, evalRequirement
absent, the rest of its API being sdo.* dotted, absent
count 4; Simscape Multibody has four plain documented
names (smnew, sm_lib, smimport, smexportonshape), all
four absent, absent count 4; Motor Control Blockset
has six documented names checked, all mcb.* dotted,
plain count 0.  The next candidate, MATLAB Coder
Support Package for NVIDIA Jetson and NVIDIA DRIVE
Platforms, has zero mentions in PHASES-fa.md/DOCS-fa.md,
was never built as a core, and met the threshold.  A
recount of official MathWorks documented plain names
on the deployment-to-NVIDIA-hardware page gave
thirty-five plain names, checked against mr.BUILTINS
before building (total 6764 at check time, moving with
parallel lanes; this file adds exactly 8): twenty
absent, fifteen already present.  This step builds the
eight core names jetson, audiocapture, audioplayer,
imageDisplay, velodynelidar, getCameraList,
listAudioDevices, updatePeripheralInfo.  Twelve more
documented plain names remain absent and unbuilt: play,
image, getL4TVersion, getPdkorSdkVersion,
getDisplayEnvironment, setDisplayEnvironment,
runExecutable, workspaceDir, setPILTimeout, modbus,
codegen, drive.  Contracts from official MathWorks
documentation: jetson creates a connection to NVIDIA
Jetson hardware; audiocapture is the connection between
an audio input device and NVIDIA hardware; audioplayer
the connection between an audio output device and
NVIDIA hardware; imageDisplay is the NVIDIA display
object; velodynelidar is the connection to a Velodyne
LiDAR sensor; getCameraList gets a list of available
cameras on the NVIDIA hardware; listAudioDevices gets
a list of available audio devices on the NVIDIA
hardware; updatePeripheralInfo scans for and updates
the list of peripherals connected to the target
hardware.  No real engine: no Jetson or DRIVE hardware,
camera, audio device or LiDAR is connected and no
executable is launched on a target; Launched/Connected
are always 0 and no success is faked.  A real
in-memory state/registry core: each name really stores
in this process's registry (Stored 1; NumModels counts
that dimension pair, NumType that type for the pair)
and TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz891-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("jetson audiocapture audioplayer imageDisplay velodynelidar getCameraList listAudioDevices updatePeripheralInfo").split()
REJECTED = ("jetsons audiocaptures audioplayers velodynelidars Jetson Audiocapture Audioplayer ImageDisplay Velodynelidar GetCameraList ListAudioDevices UpdatePeripheralInfo").split()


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


class TestFuzz891(unittest.TestCase):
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
            "a=jetson(11,4); b=audiocapture(11,4); c=audioplayer(11,4); d=imageDisplay(11,4); e=velodynelidar(11,4); f=getCameraList(11,4); g=listAudioDevices(11,4); h=updatePeripheralInfo(11,4);"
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
                "h=jetson(0,4); s=h.Stored;",
                "h=jetson(2); s=h.Stored;",
                "h=audiocapture(0,4); s=h.Stored;",
                "h=audiocapture(2.5,4); s=h.Stored;",
                "h=audioplayer(0,4); s=h.Stored;",
                "h=audioplayer([3 3],4); s=h.Stored;",
                "h=imageDisplay(0,4); s=h.Stored;",
                "h=imageDisplay(3,1,2); s=h.Stored;",
                "h=velodynelidar(0,4); s=h.Stored;",
                "h=velodynelidar(); s=h.Stored;",
                "h=getCameraList(0,4); s=h.Stored;",
                "h=getCameraList([2 2],4); s=h.Stored;",
                "h=listAudioDevices(0,4); s=h.Stored;",
                "h=listAudioDevices(2,4,5); s=h.Stored;",
                "h=updatePeripheralInfo(0,4); s=h.Stored;",
                "h=updatePeripheralInfo(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((891, 1891, 2891)):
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
                    f"a=jetson({m},{p});"
                    f" b=audiocapture({m},{p});"
                    f" c=audioplayer({m},{p});"
                    f" d=imageDisplay({m},{p});"
                    f" e=velodynelidar({m},{p});"
                    f" f=getCameraList({m},{p});"
                    f" g=listAudioDevices({m},{p});"
                    f" h=updatePeripheralInfo({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz891 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented functions connect to real NVIDIA
        # hardware/peripherals; registry Launched is 0
        e = env("h=jetson(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_jetson(self):
        # documented jetson connects to Jetson hardware;
        # Launched is 0
        e = env("h=jetson(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_audio(self):
        # documented audiocapture/audioplayer connect audio
        # devices; Connected is 0
        e = env("h=audiocapture(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_image_display(self):
        # documented imageDisplay is the NVIDIA display
        # object; Connected is 0
        e = env("h=imageDisplay(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_velodyne(self):
        # documented velodynelidar connects a Velodyne
        # LiDAR sensor; Connected is 0
        e = env("h=velodynelidar(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_enumeration(self):
        # documented getCameraList/listAudioDevices/
        # updatePeripheralInfo enumerate real peripherals;
        # Connected is 0
        e = env("h=getCameraList(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_hardware_syntax(self):
        # documented functions take hardware addresses and
        # peripheral arguments, not two analytic
        # dimensions; Launched is 0
        e = env("h=listAudioDevices(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented play and eleven more remain unbuilt
        # and no hardware is simulated; Launched is 0
        e = env("h=updatePeripheralInfo(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
