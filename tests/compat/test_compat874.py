#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 874 MATLAB Support Package for
BeagleBone Black Hardware compat (Lane 1).

D1-D8 from fuzz871-fa.md, half-closed honestly in
ext_compat874.py: 8 new documented MathWorks names --
the step-871 remainder writeRead plus seven documented
beaglebone-object properties BoardName, DeviceAddress,
AvailableDigitalPins, AvailableAnalogPins,
AvailablePWMPins, AvailableI2CBuses,
AvailableSPIChannels; absence of all eight verified
against mr.BUILTINS before building, total 6692 at
the check -- plus 8 overrides of the step-871 names;
this file adds exactly 8 names.  Sources (read
2026-12-28): LED example page (www.mathworks.com/
help/matlab/supportpkg/
turn-the-beaglebone-black-led-on-and-off.html);
configureDigitalPin page (in.mathworks.com/help/
matlab/supportpkg/
beagleboneio.configuredigitalpin.html); package page
(www.mathworks.com/help/matlab/beagleboneio.html).
Three documented beaglebone-object properties stay in
the labelled remainder, unbuilt: AvailableLEDs,
AvailableSerialPorts, AvailableWebcams.  The step-871
fuzz basket is preserved exactly, including argument
counts, and only real measurable behaviour and honest
fields were added.  No success is faked:
Launched/Connected are always 0, no BeagleBone Black
board is connected, no pin diagram is shown, no GPIO
pin is configured, no serial/I2C/SPI interface is
enabled, no PWM pin is enabled, no frequency is
written, no byte is written or read and no board
property is read from hardware (HasHardware is 0).
The setters really store in this process's compat
registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (board-name/record counts).  D1 half:
Message, real Kind/Mode/Engine text and compat
counts; single outputs stay registry structs, not the
documented connection object (pinned).  D2 half:
honest zero HasBoard/HasPinDiagram, real
NumBoards/NumPinDiagrams echoes and compat store; no
board connected, no diagram shown (pinned).  D3 half:
honest zero HasDigitalPin, real NumDigitalPins echo
and compat store; no GPIO pin configured (pinned).
D4 half: honest zero HasSerialPort/HasI2CInterface,
real NumSerialPorts/NumI2CInterfaces echoes and
compat store; no interface enabled (pinned).  D5
half: honest zero HasSPIInterface, real
NumSPIInterfaces echo and compat store; no SPI
interface enabled (pinned).  D6 half: honest zero
HasPWMPin/HasPWMFrequency, real
NumPWMPins/NumPWMFrequencies echoes and compat
store; no pin enabled, no frequency written
(pinned).  D7 half: honest zero NumNameValuePairs
and compat store; documented beaglebone-object
syntax not taken (pinned).  D8 half: eight documented
names built and storing in the compat registry and
computing on data, three documented properties still
absent; nothing launched, connected or run on
hardware (pinned).  Labelled guesses are in the
ext_compat874.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("writeRead BoardName DeviceAddress "
       "AvailableDigitalPins AvailableAnalogPins "
       "AvailablePWMPins AvailableI2CBuses "
       "AvailableSPIChannels").split()
OVERRIDES = ("beaglebone showAllPins "
             "configureDigitalPin enableSerialPort "
             "enableI2C enableSPI enablePWM "
             "writePWMFrequency").split()
REMAINING = ("AvailableLEDs AvailableSerialPorts "
             "AvailableWebcams").split()
REJECTED = ("writeReads BoardNames DeviceAddresss "
            "AvailableDigitalPinss "
            "AvailableAnalogPinss "
            "AvailablePWMPinss AvailableI2CBusess "
            "AvailableSPIChannelss WriteRead "
            "boardName deviceAddress "
            "availableDigitalPins").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat874(unittest.TestCase):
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
            "a=configureDigitalPin(874101,4);"
            " b=enableSPI(874101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasHardware];")
        np.testing.assert_allclose(
            val(e), [1, len("configureDigitalPin"),
                     len("Configure"), len("BEAGLEBONE"),
                     0, 0, 1, 1, 2,
                     len("enableSPI"), len("Enable"), 0,
                     2, 4, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_board_fields(self):
        e = env(
            "a=beaglebone(874102,3);"
            " b=showAllPins(874102,3);"
            " s=[a.HasBoard a.NumBoards a.Launched"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " b.HasPinDiagram b.NumPinDiagrams"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 874102, 0, 1, 2,
                     len("beaglebone"), len("Connect"),
                     0, 874102, 0, 2, 4,
                     len("showAllPins"), len("Show")],
            rtol=1e-12, atol=1e-12)

    def test_d3_digital_pin_fields(self):
        e = env(
            "a=configureDigitalPin(874103,2);"
            " s=[a.HasDigitalPin a.NumDigitalPins"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasHardware];")
        np.testing.assert_allclose(
            val(e), [0, 874103, 0, 1, 2,
                     len("configureDigitalPin"),
                     len("Configure"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d4_serial_i2c_fields(self):
        e = env(
            "a=enableSerialPort(874104,4);"
            " b=enableI2C(874104,4);"
            " s=[a.HasSerialPort a.NumSerialPorts"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasI2CInterface b.NumI2CInterfaces"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 874104, 0, 1, 2,
                     len("enableSerialPort"),
                     len("Enable"),
                     0, 874104, 0, 2, 4,
                     len("enableI2C"), len("Enable")],
            rtol=1e-12, atol=1e-12)

    def test_d5_spi_fields(self):
        e = env(
            "a=enableSPI(874105,5);"
            " s=[a.HasSPIInterface a.NumSPIInterfaces"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasHardware];")
        np.testing.assert_allclose(
            val(e), [0, 874105, 0, 1, 2,
                     len("enableSPI"), len("Enable"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_pwm_fields(self):
        e = env(
            "a=enablePWM(874106,5);"
            " b=writePWMFrequency(874106,5);"
            " s=[a.HasPWMPin a.NumPWMPins"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasPWMFrequency b.NumPWMFrequencies"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 874106, 0, 1, 2,
                     len("enablePWM"), len("Enable"),
                     0, 874106, 0, 2, 4,
                     len("writePWMFrequency"),
                     len("Write")],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=enableSPI(874108,2);"
            " b=configureDigitalPin(874109,2);"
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
        e = env(
            "a=writeRead('bbb874a',874201);"
            " b=BoardName('bbb874bb',874202);"
            " c=DeviceAddress('bbb874ccc',874203);"
            " d=AvailableDigitalPins"
            "('bbb874dddd',874204);"
            " e=AvailableAnalogPins"
            "('bbb874eeeee',874205);"
            " f=AvailablePWMPins"
            "('bbb874ffffff',874206);"
            " g=AvailableI2CBuses"
            "('bbb874ggggggg',874207);"
            " h=AvailableSPIChannels"
            "('bbb874hhhhhhhh',874208);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected"
            " a.BoardNameLength a.NumBytes"
            " a.HasWriteRead a.BytesTransferred"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected"
            " b.BoardNameLength b.NumBoardNames"
            " b.HasBoardName b.BoardNamesRead"
            " length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected"
            " c.BoardNameLength c.NumDeviceAddresses"
            " c.HasDeviceAddress"
            " c.DeviceAddressesRead length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected"
            " d.BoardNameLength"
            " d.NumAvailableDigitalPins"
            " d.HasAvailableDigitalPins"
            " d.AvailableDigitalPinsRead"
            " length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected"
            " e.BoardNameLength"
            " e.NumAvailableAnalogPins"
            " e.HasAvailableAnalogPins"
            " e.AvailableAnalogPinsRead"
            " length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected"
            " f.BoardNameLength"
            " f.NumAvailablePWMPins"
            " f.HasAvailablePWMPins"
            " f.AvailablePWMPinsRead length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected"
            " g.BoardNameLength"
            " g.NumAvailableI2CBuses"
            " g.HasAvailableI2CBuses"
            " g.AvailableI2CBusesRead length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected"
            " h.BoardNameLength"
            " h.NumAvailableSPIChannels"
            " h.HasAvailableSPIChannels"
            " h.AvailableSPIChannelsRead"
            " length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 7, 874201, 0, 0,
             len("writeRead"),
             1, 1, 0, 0, 8, 874202, 0, 0,
             len("BoardName"),
             1, 1, 0, 0, 9, 874203, 0, 0,
             len("DeviceAddress"),
             1, 1, 0, 0, 10, 874204, 0, 0,
             len("AvailableDigitalPins"),
             1, 1, 0, 0, 11, 874205, 0, 0,
             len("AvailableAnalogPins"),
             1, 1, 0, 0, 12, 874206, 0, 0,
             len("AvailablePWMPins"),
             1, 1, 0, 0, 13, 874207, 0, 0,
             len("AvailableI2CBuses"),
             1, 1, 0, 0, 14, 874208, 0, 0,
             len("AvailableSPIChannels")],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=writeRead(123,3);"
                " s=h.BoardNameLength;",
                "h=writeRead('',3);"
                " s=h.BoardNameLength;",
                "h=writeRead('a',-1); s=h.NumBytes;",
                "h=BoardName('a',-1);"
                " s=h.NumBoardNames;",
                "h=BoardName('',2);"
                " s=h.NumBoardNames;",
                "h=BoardName('a',1.5);"
                " s=h.NumBoardNames;",
                "h=DeviceAddress(123,1);"
                " s=h.NumDeviceAddresses;",
                "h=DeviceAddress('a',-2);"
                " s=h.NumDeviceAddresses;",
                "h=AvailableDigitalPins('a',-1);"
                " s=h.NumAvailableDigitalPins;",
                "h=AvailableAnalogPins('',1);"
                " s=h.NumAvailableAnalogPins;",
                "h=AvailablePWMPins('a',1.5);"
                " s=h.NumAvailablePWMPins;",
                "h=AvailableI2CBuses('a',-1);"
                " s=h.NumAvailableI2CBuses;",
                "h=AvailableSPIChannels('a',-1);"
                " s=h.NumAvailableSPIChannels;",
                "h=AvailableSPIChannels('a');"
                " s=h.NumAvailableSPIChannels;",
                "h=writeRead('a',-2); s=h.NumBytes;",
                "h=BoardName('a',2,3);"
                " s=h.NumBoardNames;",
                "h=beaglebone(0,4); s=h.Stored;",
                "h=configureDigitalPin(2,-1);"
                " s=h.Stored;"):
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
            # step-871 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("BEAGLEBONE"),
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
                    len("BEAGLEBONE"),
                    1] + specific

        # distinct name lengths isolate each new name's
        # compat-registry dimension pair
        boards = ["bbb874a", "bbb874bb", "bbb874ccc",
                  "bbb874dddd", "bbb874eeeee",
                  "bbb874ffffff", "bbb874ggggggg",
                  "bbb874hhhhhhhh"]
        new_names = ["writeRead", "BoardName",
                     "DeviceAddress",
                     "AvailableDigitalPins",
                     "AvailableAnalogPins",
                     "AvailablePWMPins",
                     "AvailableI2CBuses",
                     "AvailableSPIChannels"]

        for si, seed in enumerate((874, 1874, 2874)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 974000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [630000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = (
                    basket(1, m, p, 1, "beaglebone",
                           "Connect", [0, m])
                    + basket(2, m, p, 2, "showAllPins",
                             "Show", [0, m])
                    + basket(3, m, p, 3,
                             "configureDigitalPin",
                             "Configure", [0, m])
                    + basket(4, m, p, 4,
                             "enableSerialPort",
                             "Enable", [0, m])
                    + basket(5, m, p, 5, "enableI2C",
                             "Enable", [0, m])
                    + basket(6, m, p, 6, "enableSPI",
                             "Enable", [0, m])
                    + basket(7, m, p, 7, "enablePWM",
                             "Enable", [0, m])
                    + basket(8, m, p, 8,
                             "writePWMFrequency",
                             "Write", [0, m]))
                for i in range(8):
                    want += new_row(
                        9 + i, 2, len(boards[i]),
                        counts[i], 2, [boards[i]], 0,
                        new_names[i],
                        [len(boards[i]), counts[i], 0, 0])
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
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasBoard a.NumBoards",
                    "b.HasPinDiagram b.NumPinDiagrams",
                    "c.HasDigitalPin c.NumDigitalPins",
                    "d.HasSerialPort d.NumSerialPorts",
                    "e.HasI2CInterface"
                    " e.NumI2CInterfaces",
                    "f.HasSPIInterface"
                    " f.NumSPIInterfaces",
                    "g.HasPWMPin g.NumPWMPins",
                    "h.HasPWMFrequency"
                    " h.NumPWMFrequencies"]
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
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.BoardNameLength i.NumBytes"
                    " i.HasWriteRead"
                    " i.BytesTransferred",
                    "j.BoardNameLength j.NumBoardNames"
                    " j.HasBoardName j.BoardNamesRead",
                    "k.BoardNameLength"
                    " k.NumDeviceAddresses"
                    " k.HasDeviceAddress"
                    " k.DeviceAddressesRead",
                    "l.BoardNameLength"
                    " l.NumAvailableDigitalPins"
                    " l.HasAvailableDigitalPins"
                    " l.AvailableDigitalPinsRead",
                    "m.BoardNameLength"
                    " m.NumAvailableAnalogPins"
                    " m.HasAvailableAnalogPins"
                    " m.AvailableAnalogPinsRead",
                    "n.BoardNameLength"
                    " n.NumAvailablePWMPins"
                    " n.HasAvailablePWMPins"
                    " n.AvailablePWMPinsRead",
                    "o.BoardNameLength"
                    " o.NumAvailableI2CBuses"
                    " o.HasAvailableI2CBuses"
                    " o.AvailableI2CBusesRead",
                    "q.BoardNameLength"
                    " q.NumAvailableSPIChannels"
                    " q.HasAvailableSPIChannels"
                    " q.AvailableSPIChannelsRead"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnoq",
                                       new_specifics))
                src_code = (
                    f"a=beaglebone({m},{p});"
                    f" b=showAllPins({m},{p});"
                    f" c=configureDigitalPin({m},{p});"
                    f" d=enableSerialPort({m},{p});"
                    f" e=enableI2C({m},{p});"
                    f" f=enableSPI({m},{p});"
                    f" g=enablePWM({m},{p});"
                    f" h=writePWMFrequency({m},{p});"
                    f" i=writeRead('{boards[0]}',"
                    f"{counts[0]});"
                    f" j=BoardName('{boards[1]}',"
                    f"{counts[1]});"
                    f" k=DeviceAddress('{boards[2]}',"
                    f"{counts[2]});"
                    f" l=AvailableDigitalPins"
                    f"('{boards[3]}',{counts[3]});"
                    f" m=AvailableAnalogPins"
                    f"('{boards[4]}',{counts[4]});"
                    f" n=AvailablePWMPins"
                    f"('{boards[5]}',{counts[5]});"
                    f" o=AvailableI2CBuses"
                    f"('{boards[6]}',{counts[6]});"
                    f" q=AvailableSPIChannels"
                    f"('{boards[7]}',{counts[7]});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz874 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=beaglebone(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_board_connection(self):
        e = env("h=beaglebone(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_configure_pin(self):
        e = env("h=configureDigitalPin(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_serial_i2c_enable(self):
        e = env("h=enableI2C(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_spi_enable(self):
        e = env("h=enableSPI(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_pwm_enable(self):
        e = env("h=writePWMFrequency(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_board_syntax(self):
        e = env("h=enableSPI(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=writeRead('bbb874z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
