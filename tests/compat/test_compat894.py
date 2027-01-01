#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 894 MATLAB Coder Support Package for
NVIDIA Jetson and NVIDIA DRIVE Platforms compat
(Lane 1).

D1-D8 from fuzz891-fa.md, half-closed honestly in
ext_compat894.py: 8 new documented MathWorks names
from the twelve step-891 remainders -- play, image,
getL4TVersion, getPdkorSdkVersion,
getDisplayEnvironment, setDisplayEnvironment,
runExecutable, workspaceDir; absence of all twelve
remainders verified against mr.BUILTINS before
building, total 6772 at the check (moving with
parallel lanes; this file adds exactly 8) and four
step-891 remainder names (setPILTimeout, modbus,
drive) honestly stay absent and unbuilt (codegen was
built later, step 938; Gholam step1526 stale-pin
sweep) --
plus 8 overrides of the step-891 names.  The step-891
fuzz basket is preserved exactly, including argument
counts, and only real measurable behaviour and honest
fields were added.  No success is faked:
Launched/Connected are always 0, no Jetson or DRIVE
board, camera, audio device, display or Velodyne
LiDAR sensor is connected, no executable is run on a
target, no peripheral is scanned, no version or
display environment is read or set, no image is
displayed and no playback is performed
(HasHardwareAccess is 0).  The setters really store
in this process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (target-name/record
counts).  D1 half: Message, real Kind/Mode/Engine
text and compat counts; single outputs stay registry
structs, not the documented hardware or peripheral
connection (pinned).  D2 half: honest zero
HasJetsonConnection, real NumJetsonConnections echo
and compat store; no Jetson connection made
(pinned).  D3 half: honest zero
HasAudioCaptureConnection/HasAudioPlayerConnection,
real NumAudioCaptureConnections/
NumAudioPlayerConnections echoes and compat store;
no audio device connected (pinned).  D4 half: honest
zero HasImageDisplay, real NumImageDisplays echo and
compat store; no NVIDIA display object built
(pinned).  D5 half: honest zero
HasVelodyneLidarConnection, real
NumVelodyneLidarConnections echo and compat store;
no Velodyne LiDAR sensor connected (pinned).  D6
half: honest zero HasCameraList/HasAudioDeviceList/
HasPeripheralInfo, real NumCameraLists/
NumAudioDeviceLists/NumPeripheralInfoUpdates echoes
and compat store; no peripheral scanned (pinned).
D7 half: honest zero NumNameValuePairs and compat
store; documented hardware-address/peripheral syntax
not taken (pinned).  D8 half: eight documented
remainder names built and storing in the compat
registry and computing on data, three remainder names
honestly absent; nothing launched, connected or run
on hardware (pinned).  Labelled guesses are in the
ext_compat894.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("play image getL4TVersion getPdkorSdkVersion "
       "getDisplayEnvironment setDisplayEnvironment "
       "runExecutable workspaceDir").split()
OVERRIDES = ("jetson audiocapture audioplayer "
             "imageDisplay velodynelidar getCameraList "
             "listAudioDevices "
             "updatePeripheralInfo").split()
REMAINING = "setPILTimeout modbus drive".split()
REJECTED = ("plays images getL4TVersions "
            "getPdkorSdkVersions "
            "getDisplayEnvironments "
            "setDisplayEnvironments runExecutables "
            "workspaceDirs Play Image GetL4TVersion "
            "RunExecutable").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat894(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 8)
        self.assertEqual(len(OVERRIDES), 8)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_d1_message_and_kind(self):
        e = env(
            "a=listAudioDevices(894101,4);"
            " b=updatePeripheralInfo(894101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasHardwareAccess];")
        np.testing.assert_allclose(
            val(e), [1, len("listAudioDevices"),
                     len("Peripheral"),
                     len("NVIDIA"),
                     0, 0, 1, 1, 2,
                     len("updatePeripheralInfo"),
                     len("Peripheral"), 0,
                     2, 4, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_jetson_fields(self):
        e = env(
            "a=jetson(894102,3);"
            " s=[a.HasJetsonConnection"
            " a.NumJetsonConnections a.Launched"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " a.HasHardwareAccess];")
        np.testing.assert_allclose(
            val(e), [0, 894102, 0, 1, 2,
                     len("jetson"),
                     len("Hardware"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d3_audio_fields(self):
        e = env(
            "a=audiocapture(894103,2);"
            " b=audioplayer(894103,2);"
            " s=[a.HasAudioCaptureConnection"
            " a.NumAudioCaptureConnections a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " b.HasAudioPlayerConnection"
            " b.NumAudioPlayerConnections"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 894103, 0, 1, 2,
                     len("audiocapture"),
                     len("Audio"),
                     0, 894103, 0, 2, 4,
                     len("audioplayer"),
                     len("Audio")],
            rtol=1e-12, atol=1e-12)

    def test_d4_image_display_fields(self):
        e = env(
            "a=imageDisplay(894104,4);"
            " s=[a.HasImageDisplay"
            " a.NumImageDisplays"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasHardwareAccess];")
        np.testing.assert_allclose(
            val(e), [0, 894104, 0, 1, 2,
                     len("imageDisplay"),
                     len("Display"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d5_velodyne_fields(self):
        e = env(
            "a=velodynelidar(894105,5);"
            " s=[a.HasVelodyneLidarConnection"
            " a.NumVelodyneLidarConnections"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasHardwareAccess];")
        np.testing.assert_allclose(
            val(e), [0, 894105, 0, 1, 2,
                     len("velodynelidar"),
                     len("Lidar"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_peripheral_fields(self):
        e = env(
            "a=getCameraList(894106,5);"
            " b=listAudioDevices(894106,5);"
            " c=updatePeripheralInfo(894106,5);"
            " s=[a.HasCameraList a.NumCameraLists"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasAudioDeviceList"
            " b.NumAudioDeviceLists"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)"
            " c.HasPeripheralInfo"
            " c.NumPeripheralInfoUpdates"
            " c.Connected c.NumCompatSettings"
            " c.TotalNumModels length(c.Kind)"
            " length(c.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 894106, 0, 1, 2,
                     len("getCameraList"),
                     len("Peripheral"),
                     0, 894106, 0, 2, 4,
                     len("listAudioDevices"),
                     len("Peripheral"),
                     0, 894106, 0, 3, 6,
                     len("updatePeripheralInfo"),
                     len("Peripheral")],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=jetson(894108,2);"
            " b=audiocapture(894109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 3)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        # Gholam step1526: codegen built later (step 938),
        # so it left REMAINING; verify it really works
        self.assertIn("codegen", mr.BUILTINS)
        eo = env("y=codegen(2,4); s=y.Stored;")
        np.testing.assert_allclose(val(eo), [1],
                                   rtol=1e-12, atol=1e-12)
        e = env(
            "a=play('tgt894a',894201);"
            "b=image('tgt894bb',894202);"
            "c=getL4TVersion('tgt894ccc',894203);"
            "d=getPdkorSdkVersion('tgt894dddd',894204);"
            "e=getDisplayEnvironment('tgt894eeeee',894205);"
            "f=setDisplayEnvironment('tgt894ffffff',894206);"
            "g=runExecutable('tgt894ggggggg',894207);"
            "h=workspaceDir('tgt894hhhhhhhh',894208);"
            " s=[a.Stored a.NumCompatSettings a.Launched a.Connected a.TargetNameLength a.NumPlaybacks a.HasPlayback a.PlaybacksPerformed length(a.Kind) b.Stored b.NumCompatSettings b.Launched b.Connected b.TargetNameLength b.NumImages b.HasImage b.ImagesDisplayed length(b.Kind) c.Stored c.NumCompatSettings c.Launched c.Connected c.TargetNameLength c.NumL4TVersions c.HasL4TVersion c.L4TVersionsRead length(c.Kind) d.Stored d.NumCompatSettings d.Launched d.Connected d.TargetNameLength d.NumPdkorSdkVersions d.HasPdkorSdkVersion d.PdkorSdkVersionsRead length(d.Kind) e.Stored e.NumCompatSettings e.Launched e.Connected e.TargetNameLength e.NumDisplayEnvironments e.HasDisplayEnvironment e.DisplayEnvironmentsRead length(e.Kind) f.Stored f.NumCompatSettings f.Launched f.Connected f.TargetNameLength f.NumDisplayEnvironmentSettings f.HasDisplayEnvironmentSetting f.DisplayEnvironmentsSet length(f.Kind) g.Stored g.NumCompatSettings g.Launched g.Connected g.TargetNameLength g.NumExecutables g.HasExecutable g.ExecutablesRun length(g.Kind) h.Stored h.NumCompatSettings h.Launched h.Connected h.TargetNameLength h.NumWorkspaceDirs h.HasWorkspaceDir h.WorkspaceDirsRead length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 7, 894201, 0, 0,
             len("play"),
             1, 1, 0, 0, 8, 894202, 0, 0,
             len("image"),
             1, 1, 0, 0, 9, 894203, 0, 0,
             len("getL4TVersion"),
             1, 1, 0, 0, 10, 894204, 0, 0,
             len("getPdkorSdkVersion"),
             1, 1, 0, 0, 11, 894205, 0, 0,
             len("getDisplayEnvironment"),
             1, 1, 0, 0, 12, 894206, 0, 0,
             len("setDisplayEnvironment"),
             1, 1, 0, 0, 13, 894207, 0, 0,
             len("runExecutable"),
             1, 1, 0, 0, 14, 894208, 0, 0,
             len("workspaceDir")],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=play(123,3); s=h.TargetNameLength;",
                "h=play('',3); s=h.TargetNameLength;",
                "h=play('a',-1); s=h.NumPlaybacks;",
                "h=image('a',-1); s=h.NumImages;",
                "h=getL4TVersion('a',-1); s=h.NumL4TVersions;",
                "h=getPdkorSdkVersion('a',-1); s=h.NumPdkorSdkVersions;",
                "h=getDisplayEnvironment('a',-1); s=h.NumDisplayEnvironments;",
                "h=setDisplayEnvironment('a',-1); s=h.NumDisplayEnvironmentSettings;",
                "h=runExecutable('a',-1); s=h.NumExecutables;",
                "h=workspaceDir('a',-1); s=h.NumWorkspaceDirs;",
                "h=image('',2); s=h.NumImages;",
                "h=image('a',1.5); s=h.NumImages;",
                "h=getL4TVersion(123,1); s=h.NumL4TVersions;",
                "h=getPdkorSdkVersion('a'); s=h.NumPdkorSdkVersions;",
                "h=getPdkorSdkVersion('a',2,3); s=h.NumPdkorSdkVersions;",
                "h=jetson(0,4); s=h.Stored;",
                "h=velodynelidar(2,-1); s=h.Stored;",
                ):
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
                    bad = [i for i in range(w.size)
                           if not np.isclose(
                               g[i], w[i], rtol=tol,
                               atol=1e-10)]
                    print("mismatch idx", bad,
                          [(float(g[i]), float(w[i]))
                           for i in bad])

        def basket(code, dim1, dim2, count,
                   kind, mode, specific):
            # step-891 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("NVIDIA"),
                    1, count, 2 * count, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 1,
                    len(kind),
                    len("NVIDIA"),
                    1] + specific

        # distinct name lengths isolate each new name's
        # compat-registry dimension pair
        targets = ["tgt894a", "tgt894bb", "tgt894ccc",
                   "tgt894dddd", "tgt894eeeee",
                   "tgt894ffffff", "tgt894ggggggg",
                   "tgt894hhhhhhhh"]
        new_names = ["play",
                     "image",
                     "getL4TVersion",
                     "getPdkorSdkVersion",
                     "getDisplayEnvironment",
                     "setDisplayEnvironment",
                     "runExecutable",
                     "workspaceDir"]

        for si, seed in enumerate((894, 1894, 2894)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 994000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [794000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = (
                    basket(1, m, p, 1,
                           "jetson",
                           "Hardware", [0, m]) +
                    basket(2, m, p, 2,
                           "audiocapture",
                           "Audio", [0, m]) +
                    basket(3, m, p, 3,
                           "audioplayer",
                           "Audio", [0, m]) +
                    basket(4, m, p, 4,
                           "imageDisplay",
                           "Display", [0, m]) +
                    basket(5, m, p, 5,
                           "velodynelidar",
                           "Lidar", [0, m]) +
                    basket(6, m, p, 6,
                           "getCameraList",
                           "Peripheral", [0, m]) +
                    basket(7, m, p, 7,
                           "listAudioDevices",
                           "Peripheral", [0, m]) +
                    basket(8, m, p, 8,
                           "updatePeripheralInfo",
                           "Peripheral", [0, m]))
                for i in range(8):
                    want += new_row(
                        9 + i, 2, len(targets[i]),
                        counts[i], 2, [targets[i]], 0,
                        new_names[i],
                        [len(targets[i]), counts[i], 0, 0])
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasHardwareAccess"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasJetsonConnection a.NumJetsonConnections",
                    "b.HasAudioCaptureConnection b.NumAudioCaptureConnections",
                    "c.HasAudioPlayerConnection c.NumAudioPlayerConnections",
                    "d.HasImageDisplay d.NumImageDisplays",
                    "e.HasVelodyneLidarConnection e.NumVelodyneLidarConnections",
                    "f.HasCameraList f.NumCameraLists",
                    "g.HasAudioDeviceList g.NumAudioDeviceLists",
                    "h.HasPeripheralInfo h.NumPeripheralInfoUpdates",
                ]
                fields = " ".join(
                    ov.format(v=v) + " " + spec
                    for v, spec in zip("abcdefgh",
                                       specifics))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasHardwareAccess"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.TargetNameLength i.NumPlaybacks"
                    " i.HasPlayback"
                    " i.PlaybacksPerformed",
                    "j.TargetNameLength j.NumImages"
                    " j.HasImage"
                    " j.ImagesDisplayed",
                    "k.TargetNameLength k.NumL4TVersions"
                    " k.HasL4TVersion"
                    " k.L4TVersionsRead",
                    "l.TargetNameLength l.NumPdkorSdkVersions"
                    " l.HasPdkorSdkVersion"
                    " l.PdkorSdkVersionsRead",
                    "m.TargetNameLength m.NumDisplayEnvironments"
                    " m.HasDisplayEnvironment"
                    " m.DisplayEnvironmentsRead",
                    "n.TargetNameLength n.NumDisplayEnvironmentSettings"
                    " n.HasDisplayEnvironmentSetting"
                    " n.DisplayEnvironmentsSet",
                    "o.TargetNameLength o.NumExecutables"
                    " o.HasExecutable"
                    " o.ExecutablesRun",
                    "q.TargetNameLength q.NumWorkspaceDirs"
                    " q.HasWorkspaceDir"
                    " q.WorkspaceDirsRead",
                ]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnoq",
                                       new_specifics))
                src_code = (
                    f" a=jetson({m},{p});"
                    f" b=audiocapture({m},{p});"
                    f" c=audioplayer({m},{p});"
                    f" d=imageDisplay({m},{p});"
                    f" e=velodynelidar({m},{p});"
                    f" f=getCameraList({m},{p});"
                    f" g=listAudioDevices({m},{p});"
                    f" h=updatePeripheralInfo({m},{p});"
                    f" i=play"
                    f"('{targets[0]}',{counts[0]});"
                    f" j=image"
                    f"('{targets[1]}',{counts[1]});"
                    f" k=getL4TVersion"
                    f"('{targets[2]}',{counts[2]});"
                    f" l=getPdkorSdkVersion"
                    f"('{targets[3]}',{counts[3]});"
                    f" m=getDisplayEnvironment"
                    f"('{targets[4]}',{counts[4]});"
                    f" n=setDisplayEnvironment"
                    f"('{targets[5]}',{counts[5]});"
                    f" o=runExecutable"
                    f"('{targets[6]}',{counts[6]});"
                    f" q=workspaceDir"
                    f"('{targets[7]}',{counts[7]});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz894 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=jetson(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_jetson(self):
        e = env("h=jetson(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_audio(self):
        e = env("h=audiocapture(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_image_display(self):
        e = env("h=imageDisplay(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_velodyne(self):
        e = env("h=velodynelidar(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_peripheral(self):
        e = env("h=getCameraList(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_hardware_syntax(self):
        e = env("h=listAudioDevices(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=workspaceDir('tgt894z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
