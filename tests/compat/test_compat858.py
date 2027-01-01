#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 858 MATLAB Support Package for
Raspberry Pi Hardware compat (Lane 1).

D1-D8 from fuzz855-fa.md, half-closed honestly in
ext_compat858.py: 8 new documented MathWorks plain
names, the first eight of the fifteen-name step-855
remainder -- showPins, writeLED, showLEDs, system,
openShell, getFile, putFile, deleteFile; absence of
all fifteen verified against mr.BUILTINS before
building, total 6628 at the check -- plus 8 overrides
of the step-855 names; this file adds exactly 8 names.
Sources (from the step-855 catalog, read 2026-12-28):
raspi page (mathworks.com/help/raspberrypi/ref/
raspi.html); release notes (in.mathworks.com/help/
releases/r2022b/pdf_doc/supportpkg/raspberrypiio/
rn.pdf); spidev page (ch.mathworks.com/help/matlab/
supportpkg/spidev.html); package overview
(mathworks.com/help/releases/R2023a/supportpkg/
raspberrypiio/index.html).  Six documented names
stay in the labelled remainder, unbuilt (snapshot was
built later, step 866; Gholam step1526 stale-pin sweep):
enableCAN, disableCAN, readJoystick, displayImage,
writePixel, clearLEDMatrix.  The step-855 fuzz basket
is preserved exactly, including argument counts, and
only real measurable behaviour and honest fields were
added.  No success is faked: Launched/Connected are
always 0, no board is connected, no bus data moves,
no image is captured, no sensor is read, no pin or
LED is shown or written, no command or shell runs and
no file is transferred or deleted and no hardware
runs (HasHardware and HasBus are 0).  The setters
really store in this process's compat registry
(Stored 1, NumCompatSettings, TotalNumModels) and the
new names really compute on their inputs (LEDValue,
name/record counts).  D1 half: Message, real
Kind/Mode/Engine text and compat counts; single
outputs stay registry structs, not the documented
board-connection object (pinned).  D2 half: honest
zero HasBoard, real NumBoards echo and compat store;
no board connected (pinned).  D3 half: honest zero
HasI2CDevice/HasSPIDevice/HasSerialDevice, real
NumDevices echoes and compat store; no bus data
moves (pinned).  D4 half: honest zero
HasCameraBoard/HasWebcam, real NumFrames echoes and
compat store; no image captured (pinned).  D5 half:
honest zero HasSenseHat, real NumSensors echo and
compat store; no sensor read (pinned).  D6 half:
honest zero HasBoardList, real NumBoards echo and
compat store; no board listed (pinned).  D7 half:
honest zero NumNameValuePairs and compat store;
documented address/credentials or raspi-object-plus-
channel syntax not taken (pinned).  D8 half: eight
plain documented names built and storing in the
compat registry and computing on data, six
documented names still absent; nothing launched,
connected or run on hardware (pinned).  Labelled
guesses are in the ext_compat858.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("showPins writeLED showLEDs system openShell "
       "getFile putFile deleteFile").split()
OVERRIDES = ("raspi i2cdev spidev serialdev "
             "cameraboard webcam sensehat "
             "raspilist").split()
REMAINING = ("enableCAN disableCAN "
             "readJoystick displayImage writePixel "
             "clearLEDMatrix").split()
REJECTED = ("showPinss writeLEDs showLEDss systems "
            "openShells getFiles putFiles "
            "deleteFiles ShowPins WriteLED System "
            "OpenShell").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat858(unittest.TestCase):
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
            "a=sensehat(858101,4);"
            " b=raspilist(858101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasHardware b.HasBus];")
        np.testing.assert_allclose(
            val(e), [1, 8, 5, 11, 0, 0, 1, 1, 2,
                     9, 5, 0, 2, 4, 0, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_board_fields(self):
        e = env(
            "a=raspi(858102,3);"
            " s=[a.HasBoard a.NumBoards"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 858102, 0, 1, 2, 5, 7],
            rtol=1e-12, atol=1e-12)

    def test_d3_bus_device_fields(self):
        e = env(
            "a=i2cdev(858103,2);"
            " b=spidev(858103,2);"
            " c=serialdev(858103,2);"
            " s=[a.HasI2CDevice a.NumDevices"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasSPIDevice b.NumDevices"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " c.HasSerialDevice c.NumDevices"
            " c.Connected c.NumCompatSettings"
            " c.TotalNumModels length(c.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 858103, 0, 1, 2, 6,
                     0, 858103, 0, 2, 4, 6,
                     0, 858103, 0, 3, 6, 9],
            rtol=1e-12, atol=1e-12)

    def test_d4_camera_fields(self):
        e = env(
            "a=cameraboard(858104,4);"
            " b=webcam(858104,4);"
            " s=[a.HasCameraBoard a.NumFrames"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasWebcam b.NumFrames"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 858104, 0, 1, 2, 11,
                     0, 858104, 0, 2, 4, 6],
            rtol=1e-12, atol=1e-12)

    def test_d5_sensehat_fields(self):
        e = env(
            "a=sensehat(858105,5);"
            " s=[a.HasSenseHat a.NumSensors"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasBus];")
        np.testing.assert_allclose(
            val(e), [0, 858105, 0, 1, 2, 8, 5, 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_raspilist_fields(self):
        e = env(
            "a=raspilist(858106,5);"
            " s=[a.HasBoardList a.NumBoards"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasHardware];")
        np.testing.assert_allclose(
            val(e), [0, 858106, 0, 1, 2, 9, 5, 0],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=webcam(858108,2);"
            " b=raspilist(858109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 6)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        # Gholam step1526: snapshot built later (step 866),
        # so it left REMAINING; verify it really works
        self.assertIn("snapshot", mr.BUILTINS)
        eo = env("y=snapshot('drone866f',2);"
                 " s=y.NumSnapshots;")
        np.testing.assert_allclose(val(eo), [2],
                                   rtol=1e-12, atol=1e-12)
        e = env(
            "a=showPins('board858a',858201);"
            " b=writeLED('board858b',0.25);"
            " c=showLEDs('board858c',858203);"
            " d=system('board858d',858204);"
            " e=openShell('board858e',858205);"
            " f=getFile('board858f',858206);"
            " g=putFile('board858g',858207);"
            " h=deleteFile('board858h',858208);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected"
            " a.BoardNameLength a.NumPins"
            " a.HasPinMap a.PinsShown"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.BoardNameLength"
            " b.LEDValue b.HasLED"
            " b.LEDWritten length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.BoardNameLength"
            " c.NumLEDs c.HasLEDs"
            " c.LEDsShown length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.BoardNameLength"
            " d.NumCommands d.HasSystemShell"
            " d.CommandsRun length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.BoardNameLength"
            " e.NumSessions e.HasShell"
            " e.ShellOpened length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.BoardNameLength"
            " f.NumFiles f.HasFileTransfer"
            " f.FilesReceived length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.BoardNameLength"
            " g.NumFiles g.HasFileTransfer"
            " g.FilesSent length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.BoardNameLength"
            " h.NumFiles h.HasFileDelete"
            " h.FilesDeleted length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 9, 858201, 0, 0, 8,
             1, 1, 0, 0, 9, 0.25, 0, 0, 8,
             1, 1, 0, 0, 9, 858203, 0, 0, 8,
             1, 1, 0, 0, 9, 858204, 0, 0, 6,
             1, 1, 0, 0, 9, 858205, 0, 0, 9,
             1, 1, 0, 0, 9, 858206, 0, 0, 7,
             1, 1, 0, 0, 9, 858207, 0, 0, 7,
             1, 1, 0, 0, 9, 858208, 0, 0, 10],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=showPins(123,3);"
                " s=h.BoardNameLength;",
                "h=showPins('',3);"
                " s=h.BoardNameLength;",
                "h=showPins('a',-1); s=h.NumPins;",
                "h=writeLED(123,1); s=h.LEDValue;",
                "h=writeLED('a',-0.5); s=h.LEDValue;",
                "h=writeLED('a',1.5); s=h.LEDValue;",
                "h=showLEDs('',2); s=h.NumLEDs;",
                "h=showLEDs('a',-1); s=h.NumLEDs;",
                "h=system('a',1.5); s=h.NumCommands;",
                "h=system('a',-1); s=h.NumCommands;",
                "h=openShell('a',0); s=h.NumSessions;",
                "h=openShell(123,1); s=h.NumSessions;",
                "h=getFile('a',-1); s=h.NumFiles;",
                "h=putFile('a',1.5); s=h.NumFiles;",
                "h=deleteFile('a'); s=h.NumFiles;",
                "h=deleteFile('',1); s=h.NumFiles;",
                "h=getFile('a',-2); s=h.NumFiles;",
                "h=raspi(0,4); s=h.Stored;",
                "h=raspilist(2,-1); s=h.Stored;"):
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
            # step-855 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("RaspberryPi"),
                    1, count, 2 * count, 0, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 0, 1,
                    len(kind),
                    len("RaspberryPi"),
                    1] + specific

        board = "board858x"

        for si, seed in enumerate((858, 1858, 2858)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 958000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                num_pins = 630000 + si * 1000 + case
                led_value = 0.01 * (1 + case % 9)
                num_leds = 640000 + si * 1000 + case
                num_commands = 650000 + si * 1000 + case
                num_sessions = 660000 + si * 1000 + case
                num_get = 670000 + si * 1000 + case
                num_put = 680000 + si * 1000 + case
                num_delete = 700000 + si * 1000 + case
                want = (
                    basket(1, m, p, 1, "raspi",
                           "Connect", [0, m])
                    + basket(2, m, p, 2, "i2cdev",
                             "Connect", [0, m])
                    + basket(3, m, p, 3, "spidev",
                             "Connect", [0, m])
                    + basket(4, m, p, 4, "serialdev",
                             "Connect", [0, m])
                    + basket(5, m, p, 5, "cameraboard",
                             "Capture", [0, m])
                    + basket(6, m, p, 6, "webcam",
                             "Capture", [0, m])
                    + basket(7, m, p, 7, "sensehat",
                             "Sense", [0, m])
                    + basket(8, m, p, 8, "raspilist",
                             "Query", [0, m])
                    + new_row(9, 2, len(board),
                              num_pins, 2, [board], 0,
                              "ShowPins",
                              [len(board), num_pins,
                               0, 0])
                    + new_row(10, 2, len(board),
                              led_value, 2, [board], 0,
                              "WriteLED",
                              [len(board), led_value,
                               0, 0])
                    + new_row(11, 2, len(board),
                              num_leds, 2, [board], 0,
                              "ShowLEDs",
                              [len(board), num_leds,
                               0, 0])
                    + new_row(12, 2, len(board),
                              num_commands, 2, [board], 0,
                              "System",
                              [len(board), num_commands,
                               0, 0])
                    + new_row(13, 2, len(board),
                              num_sessions, 2, [board], 0,
                              "OpenShell",
                              [len(board), num_sessions,
                               0, 0])
                    + new_row(14, 2, len(board),
                              num_get, 2, [board], 0,
                              "GetFile",
                              [len(board), num_get,
                               0, 0])
                    + new_row(15, 2, len(board),
                              num_put, 2, [board], 0,
                              "PutFile",
                              [len(board), num_put,
                               0, 0])
                    + new_row(16, 2, len(board),
                              num_delete, 2, [board], 0,
                              "DeleteFile",
                              [len(board), num_delete,
                               0, 0]))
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
                      " {v}.HasHardware"
                      " {v}.HasBus"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasBoard a.NumBoards",
                    "b.HasI2CDevice b.NumDevices",
                    "c.HasSPIDevice c.NumDevices",
                    "d.HasSerialDevice d.NumDevices",
                    "e.HasCameraBoard e.NumFrames",
                    "f.HasWebcam f.NumFrames",
                    "g.HasSenseHat g.NumSensors",
                    "h.HasBoardList h.NumBoards"]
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
                      " {v}.HasHardware"
                      " {v}.HasBus"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.BoardNameLength i.NumPins"
                    " i.HasPinMap i.PinsShown",
                    "j.BoardNameLength j.LEDValue"
                    " j.HasLED j.LEDWritten",
                    "k.BoardNameLength k.NumLEDs"
                    " k.HasLEDs k.LEDsShown",
                    "l.BoardNameLength l.NumCommands"
                    " l.HasSystemShell l.CommandsRun",
                    "m.BoardNameLength m.NumSessions"
                    " m.HasShell m.ShellOpened",
                    "n.BoardNameLength n.NumFiles"
                    " n.HasFileTransfer"
                    " n.FilesReceived",
                    "o.BoardNameLength o.NumFiles"
                    " o.HasFileTransfer o.FilesSent",
                    "p.BoardNameLength p.NumFiles"
                    " p.HasFileDelete"
                    " p.FilesDeleted"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=raspi({m},{p});"
                    f" b=i2cdev({m},{p});"
                    f" c=spidev({m},{p});"
                    f" d=serialdev({m},{p});"
                    f" e=cameraboard({m},{p});"
                    f" f=webcam({m},{p});"
                    f" g=sensehat({m},{p});"
                    f" h=raspilist({m},{p});"
                    f" i=showPins('{board}',"
                    f"{num_pins});"
                    f" j=writeLED('{board}',"
                    f"{led_value!r});"
                    f" k=showLEDs('{board}',"
                    f"{num_leds});"
                    f" l=system('{board}',"
                    f"{num_commands});"
                    f" m=openShell('{board}',"
                    f"{num_sessions});"
                    f" n=getFile('{board}',"
                    f"{num_get});"
                    f" o=putFile('{board}',"
                    f"{num_put});"
                    f" p=deleteFile('{board}',"
                    f"{num_delete});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz858 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=raspi(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_board_connection(self):
        e = env("h=raspi(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_bus_devices(self):
        e = env("h=i2cdev(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_cameras(self):
        e = env("h=cameraboard(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_sensehat(self):
        e = env("h=sensehat(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_raspilist(self):
        e = env("h=raspilist(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_board_syntax(self):
        e = env("h=webcam(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=showPins('board858z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
