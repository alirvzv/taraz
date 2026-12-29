#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 870 MATLAB Support Package for Android
Sensors compat (Lane 1).

D1-D8 from fuzz867-fa.md, half-closed honestly in
ext_compat870.py: 8 new documented MathWorks names --
the two-name step-867 remainder readMobileSensorData,
readAudio plus six documented mobiledev-object
properties AccelerationSensorEnabled,
AngularVelocitySensorEnabled, MagneticSensorEnabled,
OrientationSensorEnabled, PositionSensorEnabled,
Logging; absence of all eight verified against
mr.BUILTINS before building, total 6676 at the check
-- plus 8 overrides of the step-867 names; this file
adds exactly 8 names.  Sources (read 2026-12-28):
sensor data collection page
(in.mathworks.com/help/matlabmobile/
sensor-data-collection.html); sensor data streaming
tutorial (au.mathworks.com/help/matlabmobile/ug/
sensor-data-streaming-tutorial.html);
readMobileSensorData page (www.mathworks.com/help/
matlab/ref/readmobilesensordata.html).  Eight
documented mobiledev-object properties stay in the
labelled remainder, unbuilt: InitialTimestamp,
AvailableCameras, Acceleration, AngularVelocity,
MagneticField, Orientation, Latitude, Longitude.
The step-867 fuzz basket is preserved exactly,
including argument counts, and only real measurable
behaviour and honest fields were added.  No success
is faked: Launched/Connected are always 0, no Android
device is connected or listed, no sensor is read or
enabled, no logged data is returned, no log is
discarded, no sensor or audio data is imported, no
logging is started and no hardware runs (HasHardware
is 0).  The setters really store in this process's
compat registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (enabled/logging values, name/record
counts).  D1 half: Message, real Kind/Mode/Engine
text and compat counts; single outputs stay registry
structs, not the documented device object (pinned).
D2 half: honest zero HasDevice/HasDeviceList, real
NumDevices/NumDeviceLists echoes and compat store;
no device connected or listed (pinned).  D3 half:
honest zero HasAccelLog/HasAngVelLog, real
NumAccelLogs/NumAngVelLogs echoes and compat store;
no logged data returned (pinned).  D4 half: honest
zero HasMagFieldLog/HasOrientLog, real
NumMagFieldLogs/NumOrientLogs echoes and compat
store; no logged data returned (pinned).  D5 half:
honest zero HasPosLog, real NumPosLogs echo and
compat store; no position read (pinned).  D6 half:
honest zero HasDiscard, real NumDiscards echo and
compat store; no log discarded (pinned).  D7 half:
honest zero NumNameValuePairs and compat store;
documented mobiledev-object syntax not taken
(pinned).  D8 half: eight documented names built and
storing in the compat registry and computing on
data, eight documented properties still absent;
nothing launched, connected or run on hardware
(pinned).  Labelled guesses are in the
ext_compat870.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("readMobileSensorData readAudio "
       "AccelerationSensorEnabled "
       "AngularVelocitySensorEnabled "
       "MagneticSensorEnabled "
       "OrientationSensorEnabled "
       "PositionSensorEnabled Logging").split()
OVERRIDES = ("mobiledev mobiledevlist accellog "
             "angvellog magfieldlog orientlog poslog "
             "discardlogs").split()
REMAINING = ("InitialTimestamp AvailableCameras "
             "Acceleration AngularVelocity "
             "MagneticField Orientation Latitude "
             "Longitude").split()
REJECTED = ("readMobileSensorDatas readAudios "
            "AccelerationSensorEnableds "
            "AngularVelocitySensorEnableds "
            "MagneticSensorEnableds "
            "OrientationSensorEnableds "
            "PositionSensorEnableds Loggings "
            "ReadMobileSensorData ReadAudio "
            "logging accelerationSensorEnabled").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat870(unittest.TestCase):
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
            "a=accellog(870101,4);"
            " b=poslog(870101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasHardware];")
        np.testing.assert_allclose(
            val(e), [1, len("accellog"), len("Log"),
                     len("ANDROID"), 0, 0, 1, 1, 2,
                     len("poslog"), len("Log"), 0, 2, 4,
                     0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_device_fields(self):
        e = env(
            "a=mobiledev(870102,3);"
            " b=mobiledevlist(870102,3);"
            " s=[a.HasDevice a.NumDevices a.Launched"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " b.HasDeviceList b.NumDeviceLists"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 870102, 0, 1, 2,
                     len("mobiledev"), len("Connect"),
                     0, 870102, 0, 2, 4,
                     len("mobiledevlist"), len("List")],
            rtol=1e-12, atol=1e-12)

    def test_d3_accel_angvel_fields(self):
        e = env(
            "a=accellog(870103,2);"
            " b=angvellog(870103,2);"
            " s=[a.HasAccelLog a.NumAccelLogs"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasAngVelLog b.NumAngVelLogs"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 870103, 0, 1, 2,
                     len("accellog"), len("Log"),
                     0, 870103, 0, 2, 4,
                     len("angvellog"), len("Log")],
            rtol=1e-12, atol=1e-12)

    def test_d4_mag_orient_fields(self):
        e = env(
            "a=magfieldlog(870104,4);"
            " b=orientlog(870104,4);"
            " s=[a.HasMagFieldLog a.NumMagFieldLogs"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasOrientLog b.NumOrientLogs"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 870104, 0, 1, 2,
                     len("magfieldlog"), len("Log"),
                     0, 870104, 0, 2, 4,
                     len("orientlog"), len("Log")],
            rtol=1e-12, atol=1e-12)

    def test_d5_poslog_fields(self):
        e = env(
            "a=poslog(870105,5);"
            " s=[a.HasPosLog a.NumPosLogs a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " a.HasHardware];")
        np.testing.assert_allclose(
            val(e), [0, 870105, 0, 1, 2,
                     len("poslog"), len("Log"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_discard_fields(self):
        e = env(
            "a=discardlogs(870106,5);"
            " s=[a.HasDiscard a.NumDiscards a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " a.HasHardware];")
        np.testing.assert_allclose(
            val(e), [0, 870106, 0, 1, 2,
                     len("discardlogs"), len("Discard"),
                     0],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=orientlog(870108,2);"
            " b=accellog(870109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 8)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=readMobileSensorData('dev870a',870201);"
            " b=readAudio('dev870bb',870202);"
            " c=AccelerationSensorEnabled"
            "('dev870ccc',1);"
            " d=AngularVelocitySensorEnabled"
            "('dev870dddd',0);"
            " e=MagneticSensorEnabled"
            "('dev870eeeee',1);"
            " f=OrientationSensorEnabled"
            "('dev870ffffff',0);"
            " g=PositionSensorEnabled"
            "('dev870ggggggg',1);"
            " h=Logging('dev870hhhhhhhh',1);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected"
            " a.DeviceNameLength a.NumFiles"
            " a.HasSensorData a.SensorDataRead"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.DeviceNameLength"
            " b.NumAudioFiles b.HasAudioData"
            " b.AudioDataRead length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.DeviceNameLength"
            " c.EnabledValue c.HasSensor"
            " c.SensorsEnabled length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.DeviceNameLength"
            " d.EnabledValue d.HasSensor"
            " d.SensorsEnabled length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.DeviceNameLength"
            " e.EnabledValue e.HasSensor"
            " e.SensorsEnabled length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.DeviceNameLength"
            " f.EnabledValue f.HasSensor"
            " f.SensorsEnabled length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.DeviceNameLength"
            " g.EnabledValue g.HasSensor"
            " g.SensorsEnabled length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.DeviceNameLength"
            " h.LoggingValue h.HasLogging"
            " h.LoggingStarted length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 7, 870201, 0, 0,
             len("readMobileSensorData"),
             1, 1, 0, 0, 8, 870202, 0, 0,
             len("readAudio"),
             1, 1, 0, 0, 9, 1, 0, 0,
             len("AccelerationSensorEnabled"),
             1, 1, 0, 0, 10, 0, 0, 0,
             len("AngularVelocitySensorEnabled"),
             1, 1, 0, 0, 11, 1, 0, 0,
             len("MagneticSensorEnabled"),
             1, 1, 0, 0, 12, 0, 0, 0,
             len("OrientationSensorEnabled"),
             1, 1, 0, 0, 13, 1, 0, 0,
             len("PositionSensorEnabled"),
             1, 1, 0, 0, 14, 1, 0, 0,
             len("Logging")],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=readMobileSensorData(123,3);"
                " s=h.DeviceNameLength;",
                "h=readMobileSensorData('',3);"
                " s=h.DeviceNameLength;",
                "h=readMobileSensorData('a',-1);"
                " s=h.NumFiles;",
                "h=readAudio('a',-1);"
                " s=h.NumAudioFiles;",
                "h=readAudio('',2);"
                " s=h.NumAudioFiles;",
                "h=readAudio('a',1.5);"
                " s=h.NumAudioFiles;",
                "h=AccelerationSensorEnabled(123,1);"
                " s=h.EnabledValue;",
                "h=AccelerationSensorEnabled('a',2);"
                " s=h.EnabledValue;",
                "h=AngularVelocitySensorEnabled('a',-1);"
                " s=h.EnabledValue;",
                "h=MagneticSensorEnabled('',1);"
                " s=h.EnabledValue;",
                "h=OrientationSensorEnabled('a',1.5);"
                " s=h.EnabledValue;",
                "h=PositionSensorEnabled('a',2);"
                " s=h.EnabledValue;",
                "h=Logging('a',-1); s=h.LoggingValue;",
                "h=Logging('a',2); s=h.LoggingValue;",
                "h=Logging('a'); s=h.LoggingValue;",
                "h=readAudio('a',-2);"
                " s=h.NumAudioFiles;",
                "h=mobiledev(0,4); s=h.Stored;",
                "h=accellog(2,-1); s=h.Stored;"):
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
            # step-867 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("ANDROID"),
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
                    len("ANDROID"),
                    1] + specific

        # distinct name lengths isolate each new name's
        # compat-registry dimension pair
        devices = ["dev870a", "dev870bb", "dev870ccc",
                   "dev870dddd", "dev870eeeee",
                   "dev870ffffff", "dev870ggggggg",
                   "dev870hhhhhhhh"]

        for si, seed in enumerate((870, 1870, 2870)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 970000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                num_files = 630000 + si * 1000 + case
                num_audio = 640000 + si * 1000 + case
                enabled = [case % 2, (case + 1) % 2,
                           case % 2, (case + 1) % 2,
                           case % 2, (case + 1) % 2]
                want = (
                    basket(1, m, p, 1, "mobiledev",
                           "Connect", [0, m])
                    + basket(2, m, p, 2, "mobiledevlist",
                             "List", [0, m])
                    + basket(3, m, p, 3, "accellog",
                             "Log", [0, m])
                    + basket(4, m, p, 4, "angvellog",
                             "Log", [0, m])
                    + basket(5, m, p, 5, "magfieldlog",
                             "Log", [0, m])
                    + basket(6, m, p, 6, "orientlog",
                             "Log", [0, m])
                    + basket(7, m, p, 7, "poslog",
                             "Log", [0, m])
                    + basket(8, m, p, 8, "discardlogs",
                             "Discard", [0, m])
                    + new_row(9, 2, len(devices[0]),
                              num_files, 2, [devices[0]],
                              0, "readMobileSensorData",
                              [len(devices[0]), num_files,
                               0, 0])
                    + new_row(10, 2, len(devices[1]),
                              num_audio, 2, [devices[1]],
                              0, "readAudio",
                              [len(devices[1]), num_audio,
                               0, 0])
                    + new_row(
                        11, 2, len(devices[2]),
                        enabled[0], 2, [devices[2]], 0,
                        "AccelerationSensorEnabled",
                        [len(devices[2]), enabled[0],
                         0, 0])
                    + new_row(
                        12, 2, len(devices[3]),
                        enabled[1], 2, [devices[3]], 0,
                        "AngularVelocitySensorEnabled",
                        [len(devices[3]), enabled[1],
                         0, 0])
                    + new_row(
                        13, 2, len(devices[4]),
                        enabled[2], 2, [devices[4]], 0,
                        "MagneticSensorEnabled",
                        [len(devices[4]), enabled[2],
                         0, 0])
                    + new_row(
                        14, 2, len(devices[5]),
                        enabled[3], 2, [devices[5]], 0,
                        "OrientationSensorEnabled",
                        [len(devices[5]), enabled[3],
                         0, 0])
                    + new_row(
                        15, 2, len(devices[6]),
                        enabled[4], 2, [devices[6]], 0,
                        "PositionSensorEnabled",
                        [len(devices[6]), enabled[4],
                         0, 0])
                    + new_row(
                        16, 2, len(devices[7]),
                        enabled[5], 2, [devices[7]], 0,
                        "Logging",
                        [len(devices[7]), enabled[5],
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
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasDevice a.NumDevices",
                    "b.HasDeviceList b.NumDeviceLists",
                    "c.HasAccelLog c.NumAccelLogs",
                    "d.HasAngVelLog d.NumAngVelLogs",
                    "e.HasMagFieldLog e.NumMagFieldLogs",
                    "f.HasOrientLog f.NumOrientLogs",
                    "g.HasPosLog g.NumPosLogs",
                    "h.HasDiscard h.NumDiscards"]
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
                    "i.DeviceNameLength i.NumFiles"
                    " i.HasSensorData i.SensorDataRead",
                    "j.DeviceNameLength j.NumAudioFiles"
                    " j.HasAudioData j.AudioDataRead",
                    "k.DeviceNameLength k.EnabledValue"
                    " k.HasSensor k.SensorsEnabled",
                    "l.DeviceNameLength l.EnabledValue"
                    " l.HasSensor l.SensorsEnabled",
                    "m.DeviceNameLength m.EnabledValue"
                    " m.HasSensor m.SensorsEnabled",
                    "n.DeviceNameLength n.EnabledValue"
                    " n.HasSensor n.SensorsEnabled",
                    "o.DeviceNameLength o.EnabledValue"
                    " o.HasSensor o.SensorsEnabled",
                    "p.DeviceNameLength p.LoggingValue"
                    " p.HasLogging p.LoggingStarted"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=mobiledev({m},{p});"
                    f" b=mobiledevlist({m},{p});"
                    f" c=accellog({m},{p});"
                    f" d=angvellog({m},{p});"
                    f" e=magfieldlog({m},{p});"
                    f" f=orientlog({m},{p});"
                    f" g=poslog({m},{p});"
                    f" h=discardlogs({m},{p});"
                    f" i=readMobileSensorData"
                    f"('{devices[0]}',{num_files});"
                    f" j=readAudio('{devices[1]}',"
                    f"{num_audio});"
                    f" k=AccelerationSensorEnabled"
                    f"('{devices[2]}',{enabled[0]});"
                    f" l=AngularVelocitySensorEnabled"
                    f"('{devices[3]}',{enabled[1]});"
                    f" m=MagneticSensorEnabled"
                    f"('{devices[4]}',{enabled[2]});"
                    f" n=OrientationSensorEnabled"
                    f"('{devices[5]}',{enabled[3]});"
                    f" o=PositionSensorEnabled"
                    f"('{devices[6]}',{enabled[4]});"
                    f" p=Logging('{devices[7]}',"
                    f"{enabled[5]});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz870 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=mobiledev(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_device_connection(self):
        e = env("h=mobiledev(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_accel_angvel_logs(self):
        e = env("h=accellog(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_mag_orient_logs(self):
        e = env("h=magfieldlog(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_poslog(self):
        e = env("h=poslog(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_discardlogs(self):
        e = env("h=discardlogs(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_device_syntax(self):
        e = env("h=orientlog(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=readMobileSensorData('dev870z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
