#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 862 MATLAB Support Package for LEGO
MINDSTORMS EV3 Hardware compat (Lane 1).

D1-D8 from fuzz859-fa.md, half-closed honestly in
ext_compat862.py: 8 new documented MathWorks plain
names, the first eight of the thirteen-name step-859
remainder -- writeLCD, clearLCD, readButton,
writeStatusLight, readColor, readLightIntensity,
readRotationAngle, readRotationRate; absence of all
thirteen verified against mr.BUILTINS before building,
total 6644 at the check -- plus 8 overrides of the
step-859 names; this file adds exactly 8 names.
Sources (from the step-859 catalog, read 2026-12-28):
legoev3 page (uk.mathworks.com/help/matlab/supportpkg/
legoev3.html); package overview (mathworks.com/help/
matlab/legomindstormsev3io.html); color sensors page
(mathworks.com/help/matlab/
legomindstormsev3io-color-sensors.html); gyroscopic
sensor page (mathworks.com/help/matlab/
legomindstormsev3io-touch-sensors-1.html).  Five
documented names stay in the labelled remainder,
unbuilt: resetRotationAngle, readBeaconProximity,
readBeaconButton, readRotation, resetRotation.  The
step-859 fuzz basket is preserved exactly, including
argument counts, and only real measurable behaviour
and honest fields were added.  No success is faked:
Launched/Connected are always 0, no brick is
connected, no motor turns, no sensor is read, no
touch value is read, no LCD text is written or
cleared, no button is read, no status light is
written and no color, light intensity, rotation angle
or rotation rate is read and no hardware runs
(HasHardware is 0).  The setters really store in this
process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (LightValue,
name/record counts).  D1 half: Message, real
Kind/Mode/Engine text and compat counts; single
outputs stay registry structs, not the documented
brick-connection object (pinned).  D2 half: honest
zero HasBrick, real NumBricks echo and compat store;
no brick connected (pinned).  D3 half: honest zero
HasMotor, real NumMotors echo and compat store; no
motor turns (pinned).  D4 half: honest zero
HasTouchSensor/HasIRSensor/HasGyroSensor/
HasColorSensor/HasSonicSensor, real NumSensors
echoes and compat store; no sensor read (pinned).
D5 half: honest zero HasTouchValue, real NumReads
echo and compat store; no touch value read (pinned).
D6 half: honest zero Has*Sensor fields, real
NumSensors echoes and compat store; sensor objects
return no real value (pinned).  D7 half: honest zero
NumNameValuePairs and compat store; documented
connection-type or brick-object-plus-port syntax not
taken (pinned).  D8 half: eight plain documented
names built and storing in the compat registry and
computing on data, five documented names still
absent; nothing launched, connected or run on
hardware (pinned).  Labelled guesses are in the
ext_compat862.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("writeLCD clearLCD readButton writeStatusLight "
       "readColor readLightIntensity readRotationAngle "
       "readRotationRate").split()
OVERRIDES = ("legoev3 motor touchSensor irSensor "
             "gyroSensor colorSensor sonicSensor "
             "readTouch").split()
REMAINING = ("resetRotationAngle readBeaconProximity "
             "readBeaconButton readRotation "
             "resetRotation").split()
REJECTED = ("writeLCDs clearLCDs readButtons "
            "writeStatusLights readColors "
            "readLightIntensitys readRotationAngles "
            "readRotationRates WriteLCD ClearLCD "
            "ReadButton ReadColor").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat862(unittest.TestCase):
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
            "a=readTouch(862101,4);"
            " b=sonicSensor(862101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasHardware];")
        np.testing.assert_allclose(
            val(e), [1, 9, 4, 7, 0, 0, 1, 1, 2,
                     11, 7, 0, 2, 4, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_brick_fields(self):
        e = env(
            "a=legoev3(862102,3);"
            " s=[a.HasBrick a.NumBricks"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 862102, 0, 1, 2, 7, 7],
            rtol=1e-12, atol=1e-12)

    def test_d3_motor_fields(self):
        e = env(
            "a=motor(862103,2);"
            " s=[a.HasMotor a.NumMotors"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 862103, 0, 1, 2, 5, 7],
            rtol=1e-12, atol=1e-12)

    def test_d4_sensor_fields(self):
        e = env(
            "a=touchSensor(862104,4);"
            " b=irSensor(862104,4);"
            " c=gyroSensor(862104,4);"
            " d=colorSensor(862104,4);"
            " f=sonicSensor(862104,4);"
            " s=[a.HasTouchSensor a.NumSensors"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasIRSensor b.NumSensors"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " c.HasGyroSensor c.NumSensors"
            " c.Connected c.NumCompatSettings"
            " c.TotalNumModels length(c.Kind)"
            " d.HasColorSensor d.NumSensors"
            " d.Connected d.NumCompatSettings"
            " d.TotalNumModels length(d.Kind)"
            " f.HasSonicSensor f.NumSensors"
            " f.Connected f.NumCompatSettings"
            " f.TotalNumModels length(f.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 862104, 0, 1, 2, 11,
                     0, 862104, 0, 2, 4, 8,
                     0, 862104, 0, 3, 6, 10,
                     0, 862104, 0, 4, 8, 11,
                     0, 862104, 0, 5, 10, 11],
            rtol=1e-12, atol=1e-12)

    def test_d5_read_touch_fields(self):
        e = env(
            "a=readTouch(862105,5);"
            " s=[a.HasTouchValue a.NumReads"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasHardware];")
        np.testing.assert_allclose(
            val(e), [0, 862105, 0, 1, 2, 9, 4, 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_sensor_value_fields(self):
        e = env(
            "a=sonicSensor(862106,5);"
            " b=colorSensor(862106,5);"
            " s=[a.HasSonicSensor a.NumSensors"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasHardware"
            " b.HasColorSensor b.NumSensors"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels];")
        np.testing.assert_allclose(
            val(e), [0, 862106, 0, 1, 2, 11, 7, 0,
                     0, 862106, 0, 2, 4],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=colorSensor(862108,2);"
            " b=readTouch(862109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 5)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=writeLCD('brick862a',862201);"
            " b=clearLCD('brick862b',862202);"
            " c=readButton('brick862c',862203);"
            " d=writeStatusLight('brick862d',0.25);"
            " e=readColor('brick862e',862205);"
            " f=readLightIntensity('brick862f',862206);"
            " g=readRotationAngle('brick862g',862207);"
            " h=readRotationRate('brick862h',862208);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected"
            " a.BrickNameLength a.NumLines"
            " a.HasLCD a.LCDWritten"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.BrickNameLength"
            " b.NumClears b.HasLCD"
            " b.LCDCleared length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.BrickNameLength"
            " c.NumButtons c.HasButton"
            " c.ButtonsRead length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.BrickNameLength"
            " d.LightValue d.HasStatusLight"
            " d.StatusLightWritten length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.BrickNameLength"
            " e.NumReads e.HasColorValue"
            " e.ColorsRead length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.BrickNameLength"
            " f.NumReads f.HasLightIntensity"
            " f.IntensitiesRead length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.BrickNameLength"
            " g.NumReads g.HasRotationAngle"
            " g.AnglesRead length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.BrickNameLength"
            " h.NumReads h.HasRotationRate"
            " h.RatesRead length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 9, 862201, 0, 0, 8,
             1, 1, 0, 0, 9, 862202, 0, 0, 8,
             1, 1, 0, 0, 9, 862203, 0, 0, 10,
             1, 1, 0, 0, 9, 0.25, 0, 0, 16,
             1, 1, 0, 0, 9, 862205, 0, 0, 9,
             1, 1, 0, 0, 9, 862206, 0, 0, 18,
             1, 1, 0, 0, 9, 862207, 0, 0, 17,
             1, 1, 0, 0, 9, 862208, 0, 0, 16],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=writeLCD(123,3);"
                " s=h.BrickNameLength;",
                "h=writeLCD('',3);"
                " s=h.BrickNameLength;",
                "h=writeLCD('a',-1); s=h.NumLines;",
                "h=clearLCD('a',-1); s=h.NumClears;",
                "h=readButton('',2); s=h.NumButtons;",
                "h=readButton('a',1.5); s=h.NumButtons;",
                "h=writeStatusLight(123,1);"
                " s=h.LightValue;",
                "h=writeStatusLight('a',-0.5);"
                " s=h.LightValue;",
                "h=writeStatusLight('a',1.5);"
                " s=h.LightValue;",
                "h=readColor('a',-1); s=h.NumReads;",
                "h=readColor('',1); s=h.NumReads;",
                "h=readLightIntensity('a',1.5);"
                " s=h.NumReads;",
                "h=readRotationAngle('a',-1);"
                " s=h.NumReads;",
                "h=readRotationRate('a',1.5);"
                " s=h.NumReads;",
                "h=readRotationRate('a'); s=h.NumReads;",
                "h=clearLCD('',1); s=h.NumClears;",
                "h=readColor('a',-2); s=h.NumReads;",
                "h=legoev3(0,4); s=h.Stored;",
                "h=readTouch(2,-1); s=h.Stored;"):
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
            # step-859 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("LEGOEV3"),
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
                    len("LEGOEV3"),
                    1] + specific

        brick = "brick862x"

        for si, seed in enumerate((862, 1862, 2862)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 962000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                num_lines = 630000 + si * 1000 + case
                num_clears = 640000 + si * 1000 + case
                num_buttons = 650000 + si * 1000 + case
                light_value = 0.01 * (1 + case % 9)
                num_color = 660000 + si * 1000 + case
                num_light = 670000 + si * 1000 + case
                num_angle = 680000 + si * 1000 + case
                num_rate = 700000 + si * 1000 + case
                want = (
                    basket(1, m, p, 1, "legoev3",
                           "Connect", [0, m])
                    + basket(2, m, p, 2, "motor",
                             "Connect", [0, m])
                    + basket(3, m, p, 3, "touchSensor",
                             "Connect", [0, m])
                    + basket(4, m, p, 4, "irSensor",
                             "Connect", [0, m])
                    + basket(5, m, p, 5, "gyroSensor",
                             "Connect", [0, m])
                    + basket(6, m, p, 6, "colorSensor",
                             "Connect", [0, m])
                    + basket(7, m, p, 7, "sonicSensor",
                             "Connect", [0, m])
                    + basket(8, m, p, 8, "readTouch",
                             "Read", [0, m])
                    + new_row(9, 2, len(brick),
                              num_lines, 2, [brick], 0,
                              "WriteLCD",
                              [len(brick), num_lines,
                               0, 0])
                    + new_row(10, 2, len(brick),
                              num_clears, 2, [brick], 0,
                              "ClearLCD",
                              [len(brick), num_clears,
                               0, 0])
                    + new_row(11, 2, len(brick),
                              num_buttons, 2, [brick], 0,
                              "ReadButton",
                              [len(brick), num_buttons,
                               0, 0])
                    + new_row(12, 2, len(brick),
                              light_value, 2, [brick], 0,
                              "WriteStatusLight",
                              [len(brick), light_value,
                               0, 0])
                    + new_row(13, 2, len(brick),
                              num_color, 2, [brick], 0,
                              "ReadColor",
                              [len(brick), num_color,
                               0, 0])
                    + new_row(14, 2, len(brick),
                              num_light, 2, [brick], 0,
                              "ReadLightIntensity",
                              [len(brick), num_light,
                               0, 0])
                    + new_row(15, 2, len(brick),
                              num_angle, 2, [brick], 0,
                              "ReadRotationAngle",
                              [len(brick), num_angle,
                               0, 0])
                    + new_row(16, 2, len(brick),
                              num_rate, 2, [brick], 0,
                              "ReadRotationRate",
                              [len(brick), num_rate,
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
                    "a.HasBrick a.NumBricks",
                    "b.HasMotor b.NumMotors",
                    "c.HasTouchSensor c.NumSensors",
                    "d.HasIRSensor d.NumSensors",
                    "e.HasGyroSensor e.NumSensors",
                    "f.HasColorSensor f.NumSensors",
                    "g.HasSonicSensor g.NumSensors",
                    "h.HasTouchValue h.NumReads"]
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
                    "i.BrickNameLength i.NumLines"
                    " i.HasLCD i.LCDWritten",
                    "j.BrickNameLength j.NumClears"
                    " j.HasLCD j.LCDCleared",
                    "k.BrickNameLength k.NumButtons"
                    " k.HasButton k.ButtonsRead",
                    "l.BrickNameLength l.LightValue"
                    " l.HasStatusLight"
                    " l.StatusLightWritten",
                    "m.BrickNameLength m.NumReads"
                    " m.HasColorValue m.ColorsRead",
                    "n.BrickNameLength n.NumReads"
                    " n.HasLightIntensity"
                    " n.IntensitiesRead",
                    "o.BrickNameLength o.NumReads"
                    " o.HasRotationAngle o.AnglesRead",
                    "p.BrickNameLength p.NumReads"
                    " p.HasRotationRate p.RatesRead"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=legoev3({m},{p});"
                    f" b=motor({m},{p});"
                    f" c=touchSensor({m},{p});"
                    f" d=irSensor({m},{p});"
                    f" e=gyroSensor({m},{p});"
                    f" f=colorSensor({m},{p});"
                    f" g=sonicSensor({m},{p});"
                    f" h=readTouch({m},{p});"
                    f" i=writeLCD('{brick}',"
                    f"{num_lines});"
                    f" j=clearLCD('{brick}',"
                    f"{num_clears});"
                    f" k=readButton('{brick}',"
                    f"{num_buttons});"
                    f" l=writeStatusLight('{brick}',"
                    f"{light_value!r});"
                    f" m=readColor('{brick}',"
                    f"{num_color});"
                    f" n=readLightIntensity('{brick}',"
                    f"{num_light});"
                    f" o=readRotationAngle('{brick}',"
                    f"{num_angle});"
                    f" p=readRotationRate('{brick}',"
                    f"{num_rate});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz862 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=legoev3(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_brick_connection(self):
        e = env("h=legoev3(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_motor(self):
        e = env("h=motor(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_sensors(self):
        e = env("h=touchSensor(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_read_touch(self):
        e = env("h=readTouch(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_sensor_values(self):
        e = env("h=sonicSensor(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_brick_syntax(self):
        e = env("h=colorSensor(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=writeLCD('brick862z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
