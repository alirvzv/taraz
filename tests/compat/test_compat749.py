#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 749 Arduino compatibility (Lane 1).

Addresses D1-D8 of fuzz746-fa.md in ext_compat749.py:
18 documented new names (readRegister, writeRegister,
writeSpeed, readAngularPosition, writeAngularPosition,
lsm9ds1, bno055, apds9960, hts221, lps22hb,
readAcceleration, readAngularVelocity,
readMagneticField, readOrientation, readTemperature,
readHumidity, readPressure, readProximity; absence
verified against mr.BUILTINS before building, total
5984 at the check) and 47 overrides (the 26 step-746
names on a side registry, plus device, read, write,
reset, start, stop, move, release, flush, class, isa,
isobject, properties, methods, get, set, isvalid, eq,
ne, delete and copyobj delegating for non-Arduino
inputs).  Contracts from official MathWorks Arduino
pages: device with mandatory I2CAddress, Bus default
0, BitRate default 100000, readRegister/writeRegister;
shiftRegister read/write/reset with no read for
74HC595; stepper move/release, dcmotor start/stop;
pidMotor writeSpeed/readSpeed and
writeAngularPosition/readAngularPosition; lsm9ds1,
bno055, apds9960, hts221 and lps22hb sensors;
three-pin ultrasonic with OutputFormat.  4 pins
removed from test_fuzz746 (D1, D2, D5, D7), 4 remain
(D3 real echo, D4 real encoder motion, D6 assigned
no-output value, D8 setup GUI).  Real hardware, a
real echo/interrupt, ESP32/CAN/GPS and the setup GUI
cannot exist here; remainders are pinned
expectedFailure below, never claimed closed.
"""
import math
import random
import unittest

import numpy as np

import mr
from test_fuzz746 import ref_adc, ref_pwm

NEW = ("readRegister writeRegister writeSpeed "
       "readAngularPosition writeAngularPosition "
       "lsm9ds1 bno055 apds9960 hts221 lps22hb "
       "readAcceleration readAngularVelocity "
       "readMagneticField readOrientation "
       "readTemperature readHumidity readPressure "
       "readProximity").split()
OVERRIDES = (
    "arduino configurePin readDigitalPin "
    "writeDigitalPin readVoltage writePWMDutyCycle "
    "writePWMVoltage playTone scanI2CBus servo "
    "writePosition readPosition rotaryEncoder "
    "readCount readSpeed resetCount ultrasonic "
    "readDistance shiftRegister addon dcmotor "
    "stepper motorCarrier pidMotor "
    "listArduinoLibraries arduinosetup device read "
    "write reset start stop move release flush class "
    "isa isobject properties methods get set isvalid "
    "eq ne delete copyobj").split()
REJECTED = ("Arduino Servo Ultrasonic RotaryEncoder "
            "ShiftRegister readvoltage writedigitalpin "
            "configurepin playtone scanI2Cbus DCMotor "
            "Stepper").split()
UNBUILT = ("gpsdev mpu9250 mpu6050 "
           "readGesture readCalibrationStatus "
           "writeBytes").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


class TestCompat749(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 18)
        self.assertEqual(len(OVERRIDES), 47)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED + UNBUILT:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_d1_classes_methods_protocol(self):
        cases = [
            ("s=class(arduino());", "arduino"),
            ("a=arduino(); s=class(servo(a,'D9'));",
             "servo"),
            ("a=arduino();"
             " s=class(rotaryEncoder(a,'D2','D3',180));",
             "rotaryEncoder"),
            ("a=arduino();"
             " s=class(ultrasonic(a,'D12','D13'));",
             "ultrasonic"),
            ("a=arduino(); s=class(shiftRegister(a,"
             "'74HC595','D2','D3','D4'));",
             "shiftRegister"),
            ("a=arduino(); s=class(addon(a,"
             "'Adafruit/MotorShieldV2'));", "addon"),
            ("a=arduino(); s=class(motorCarrier(a));",
             "motorCarrier"),
            ("a=arduino(); mc=motorCarrier(a);"
             " s=class(pidMotor(mc,1));", "pidMotor"),
            ("a=arduino(); s=class(lsm9ds1(a));",
             "lsm9ds1"),
            ("a=arduino(); s=class(bno055(a));",
             "bno055"),
        ]
        for src, want in cases:
            self.assertEqual(env(src)["s"], want, src)
        e = env("a=arduino('COM4','Uno');"
                " sv=servo(a,'D9');"
                " s=[isa(a,'arduino') isa(a,'handle')"
                " isobject(a) isvalid(a) eq(a,a) ne(a,a)"
                " numel(properties(a))"
                " numel(methods(a))"
                " strcmp(get(a,'Board'),'Uno')];"
                " writePosition(sv,0.25);"
                " s2=[sv.readPosition()"
                " a.readDigitalPin('D13')];"
                " set(sv,'MinPulseDuration',6e-4);"
                " s3=[get(sv,'MinPulseDuration')"
                " sv.PulseDuration];"
                " a2=copyobj(a);"
                " a2.AnalogVoltages=[2.5 0 0 0 0 0];"
                " s4=[a.AnalogVoltages(1)"
                " a2.AnalogVoltages(1) eq(a,a2)];"
                " delete(a2); s5=[isvalid(a2) isvalid(a)];")
        np.testing.assert_allclose(
            val(e), [1, 1, 1, 1, 1, 0, 14, 31, 1],
            rtol=1e-12)
        np.testing.assert_allclose(val(e, "s2"),
                                   [0.25, 0])
        np.testing.assert_allclose(
            val(e, "s3"),
            [6e-4, 6e-4 + 0.25 * (2.4e-3 - 6e-4)],
            rtol=1e-12)
        np.testing.assert_allclose(val(e, "s4"),
                                   [0, 2.5, 0])
        np.testing.assert_allclose(val(e, "s5"), [0, 1])
        for src in ("a=arduino(); a.Board='Due'; s=1;",
                    "a=arduino(); a.servo=1; s=1;",
                    "a=arduino(); sv=servo(a,'D9');"
                    " sv.Position=0.5; s=1;"):
            with self.assertRaises(Exception, msg=src):
                env(src)
        # delegation: antenna, RF PCB, plain values
        e = env("s=class(dipole());"
                " t=class(microstripLine());"
                " u=class(1);"
                " s2=[eq(1,1) ne(1,2) isa(1,'double')];")
        self.assertEqual(e["s"], "dipole")
        self.assertEqual(e["t"], "microstripLine")
        self.assertEqual(e["u"], "double")
        np.testing.assert_allclose(val(e, "s2"),
                                   [1, 1, 1])

    def test_d2_simulated_port_registry(self):
        e = env("a=arduino('COM4','Uno');"
                " configurePin(a,'D2','DigitalInput');"
                " configurePin(a,'D13','DigitalOutput');"
                " writeDigitalPin(a,'D13',1);"
                " a.AnalogVoltages(1)=2.5;"
                " s=[readDigitalPin(a,'D13')"
                " readVoltage(a,'A0')"
                " writePWMDutyCycle(a,'D9',0.5)"
                " strcmp(configurePin(a,'D2'),"
                "'DigitalInput') a.Simulated];")
        np.testing.assert_allclose(
            val(e), [1, ref_adc(2.5, 5.0, 10),
                     ref_pwm(0.5), 1, 1], rtol=1e-12)
        e = env("a=arduino('SIM749','Due');"
                " s=[a.AnalogReferenceVoltage a.ADCBits"
                " numel(a.AvailableI2CBusIDs)];")
        np.testing.assert_allclose(val(e), [3.3, 12, 2])
        for src in ("a=arduino('COM999','Uno'); s=1;",
                    "a=arduino('COM6','Mega2560'); s=1;",
                    "a=arduino('192.168.1.2','Uno'); s=1;",
                    "a=arduino(); configurePin(a,'D2',"
                    "'PWM'); s=1;",
                    "a=arduino(); configurePin(a,'D2',"
                    "'AnalogInput'); s=1;"):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_d3_ultrasonic_temperature_timeout(self):
        e = env("a=arduino();"
                " u=ultrasonic(a,'D12');"
                " u.EchoTime=0.002;"
                " s=[readDistance(u)"
                " strcmp(u.EchoPin,'D12')];"
                " u2=ultrasonic(a,'D12','D13',"
                "'OutputFormat','double',"
                "'Temperature',30); u2.EchoTime=0.002;"
                " s2=[readDistance(u2) u2.SpeedOfSound];"
                " u2.Timeout=0.001;"
                " s3=readDistance(u2);")
        np.testing.assert_allclose(val(e),
                                   [343.0 * 0.002 / 2, 1],
                                   rtol=1e-12)
        c30 = 343.0 * math.sqrt(303.15 / 293.15)
        np.testing.assert_allclose(
            val(e, "s2"), [c30 * 0.002 / 2, c30],
            rtol=1e-12)
        self.assertTrue(np.isinf(val(e, "s3")[0]))
        # no echo stays Inf, honestly
        e = env("a=arduino(); u=ultrasonic(a,'D12','D13');"
                " s=readDistance(u);")
        self.assertTrue(np.isinf(val(e)[0]))

    def test_d4_encoder_shaft_speed(self):
        e = env("a=arduino();"
                " e=rotaryEncoder(a,'D2','D3',180);"
                " resetCount(e,10); e.Count=730;"
                " e.ElapsedTime=2; e.ShaftSpeed=0.5;"
                " [c,t]=readCount(e);"
                " s=[c t readSpeed(e)];")
        want_c = 10 + 0.5 * 2 * 4 * 180 / (2 * math.pi)
        want_w = 720 / (4 * 180) * 2 * math.pi / 2 + 0.5
        np.testing.assert_allclose(
            val(e), [want_c, 2, want_w], rtol=1e-12)
        # at rest the simulated shaft does not move
        e = env("a=arduino();"
                " e=rotaryEncoder(a,'D2','D3',180);"
                " resetCount(e,0); s=readSpeed(e);")
        np.testing.assert_allclose(val(e), [0])

    def test_d5_shift_register_verbs(self):
        e = env("a=arduino();"
                " r=shiftRegister(a,'74HC595','D2','D3',"
                "'D4'); write(r,[1 0 1 0 1 0 1 0]);"
                " s=[r.Value r.Bits];"
                " write(r,'11110000'); s2=r.Value;"
                " reset(r); s3=[r.Value r.Bits];"
                " r2=shiftRegister(a,'74HC165','D2','D3',"
                "'D4','Value',165); s4=read(r2);"
                " r2.Bits=[0 0 0 0 1 1 1 1];"
                " s5=r2.Value;")
        np.testing.assert_allclose(
            val(e), [170, 1, 0, 1, 0, 1, 0, 1, 0])
        np.testing.assert_allclose(val(e, "s2"), [240])
        np.testing.assert_allclose(
            val(e, "s3"), [0, 0, 0, 0, 0, 0, 0, 0, 0])
        np.testing.assert_allclose(
            val(e, "s4"), [1, 0, 1, 0, 0, 1, 0, 1])
        np.testing.assert_allclose(val(e, "s5"), [15])
        with self.assertRaises(Exception):
            env("a=arduino(); r=shiftRegister(a,"
                "'74HC595','D2','D3','D4'); s=read(r);")
        # delegation: prior errors preserved
        for src in ("s=write(1,2);", "s=read(1);",
                    "s=reset(1);"):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_d6_no_output_bare_statement(self):
        result = mr.run_source(
            "a=arduino(); sv=servo(a,'D9');"
            " writePosition(sv,0.5);"
            " writeDigitalPin(a,'D13',1);"
            " playTone(a,'D8',440);"
            " s=[readPosition(sv)"
            " readDigitalPin(a,'D13')];")
        np.testing.assert_allclose(
            val(result.env), [0.5, 1])
        # bare no-output calls print nothing
        self.assertEqual(result.output, [])
        e = env("s=[nargout('writePosition')"
                " nargout('playTone')"
                " nargout('writeDigitalPin')"
                " nargout('writeSpeed')];"
                " a=arduino(); sv=servo(a,'D9');"
                " s2=writePosition(sv,0.5);")
        np.testing.assert_allclose(val(e), [0, 0, 0, 0])
        # assigned call still returns the simulation
        # value (step-746 basket); pin remains below
        np.testing.assert_allclose(
            val(e, "s2"), [(5.44e-4 + 2.4e-3) / 2],
            rtol=1e-12)

    def test_d7_motors_move_start_stop_pid(self):
        e = env("a=arduino();"
                " sh=addon(a,'Adafruit/MotorShieldV2');"
                " sm=stepper(sh,1,200,'RPM',10);"
                " move(sm,100); move(sm,-25);"
                " s=[sm.Position sm.Angle sm.StepAngle];"
                " release(sm); s2=sm.Released;"
                " m=dcmotor(sh,1,'Speed',0.5);"
                " start(m); s3=[m.Running m.PWMValue];"
                " stop(m); s4=m.Running;"
                " mc=motorCarrier(a);"
                " p=pidMotor(mc,2,'Kp',2);"
                " writeSpeed(p,120);"
                " writeAngularPosition(p,90);"
                " writeAngularPosition(p,-30);"
                " s5=[readSpeed(p)"
                " readAngularPosition(p) p.Kp];")
        np.testing.assert_allclose(val(e),
                                   [75, 135, 1.8])
        np.testing.assert_allclose(val(e, "s2"), [1])
        np.testing.assert_allclose(val(e, "s3"),
                                   [1, 128])
        np.testing.assert_allclose(val(e, "s4"), [0])
        np.testing.assert_allclose(val(e, "s5"),
                                   [120, 60, 2])
        # delegation: occupancy-map move still works
        e = env("m=binaryOccupancyMap(10,10);"
                " move(m,[5 0]);"
                " s=m.GridLocationInWorld(1);")
        np.testing.assert_allclose(val(e), [5])
        for src in ("s=start(1);", "s=stop(1);",
                    "s=release(1);", "s=move(1,2);"):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_d8_i2c_device_and_sensors(self):
        e = env("a=arduino();"
                " d=device(a,'I2CAddress','0x60');"
                " writeRegister(d,1,[7 8 9]);"
                " s=[d.I2CAddress d.Bus d.BitRate"
                " readRegister(d,1,3)];"
                " writeRegister(d,16,4660,'uint16');"
                " s2=readRegister(d,16,'uint16');"
                " write(d,[1 2 3]); s3=read(d,2);"
                " c=scanI2CBus(a);"
                " s4=strcmp(c{1},'0x60');"
                " imu=lsm9ds1(a);"
                " imu.SimulatedAcceleration=[1 2 3];"
                " imu.SimulatedAngularVelocity=[4 5 6];"
                " imu.SimulatedMagneticField=[7 8 9];"
                " s5=[readAcceleration(imu)"
                " readAngularVelocity(imu)"
                " readMagneticField(imu) imu.I2CAddress];"
                " b=bno055(a);"
                " b.SimulatedOrientation=[2 0 0 0];"
                " s6=readOrientation(b);"
                " h=hts221(a); h.SimulatedTemperature=25;"
                " h.SimulatedHumidity=55;"
                " l=lps22hb(a);"
                " l.SimulatedPressure=1013;"
                " ap=apds9960(a);"
                " ap.SimulatedProximity=42;"
                " s7=[readTemperature(h) readHumidity(h)"
                " readPressure(l) readProximity(ap)];"
                " setup=arduinosetup();"
                " s8=[setup.Simulated"
                " numel(setup.Libraries)"
                " numel(setup.Boards)];"
                " t=setup.Type;")
        np.testing.assert_allclose(
            val(e), [96, 0, 100000, 7, 8, 9])
        np.testing.assert_allclose(val(e, "s2"), [4660])
        np.testing.assert_allclose(val(e, "s3"), [1, 2])
        np.testing.assert_allclose(val(e, "s4"), [1])
        np.testing.assert_allclose(
            val(e, "s5"),
            [1, 2, 3, 4, 5, 6, 7, 8, 9, 0x6A, 0x1C])
        np.testing.assert_allclose(val(e, "s6"),
                                   [1, 0, 0, 0])
        np.testing.assert_allclose(
            val(e, "s7"), [25, 55, 1013, 42])
        np.testing.assert_allclose(val(e, "s8"),
                                   [1, 9, 5])
        self.assertEqual(e["t"], "arduinosetup")
        with self.assertRaises(Exception):
            env("a=arduino(); d=device(a); s=1;")
        with self.assertRaises(Exception):
            env("s=device(1,2);")

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0

        def check(got, want, tol=1e-9):
            nonlocal elements, mismatches
            g = np.asarray(got, dtype=float).ravel()
            w = np.asarray(want, dtype=float).ravel()
            elements += w.size
            if g.shape != w.shape or not np.allclose(
                    g, w, rtol=tol, atol=1e-14):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", g, w)

        for seed in (749, 1749, 2749):
            rng = random.Random(seed)
            for _case in range(60):
                duty = rng.random()
                pwm_v = rng.uniform(0, 5)
                adc_v = rng.uniform(0, 5)
                pos = rng.random()
                lo = rng.uniform(3e-4, 1e-3)
                hi = lo + rng.uniform(8e-4, 2e-3)
                ppr = rng.choice([12, 24, 48, 180, 360,
                                  1024])
                base = rng.randint(-5000, 5000)
                delta = rng.randint(-20000, 20000)
                elapsed = rng.uniform(0.05, 5)
                shaft = rng.uniform(-3, 3)
                echo = rng.uniform(1e-4, 0.02)
                temp = rng.uniform(-10, 45)
                reg = rng.randint(0, 255)
                steps = rng.randint(-1000, 1000)
                sprev = rng.choice([48, 100, 200, 400])
                rpm = rng.uniform(1, 300)
                dc_speed = rng.uniform(-1, 1)
                digital = rng.randint(0, 1)
                freq = rng.uniform(50, 5000)
                pid_speed = rng.uniform(-300, 300)
                pid_angle = rng.uniform(-720, 720)
                i2c_reg = rng.randint(0, 200)
                data = [rng.randint(0, 255)
                        for _ in range(4)]
                acc = [rng.uniform(-20, 20)
                       for _ in range(3)]
                gyro = [rng.uniform(-10, 10)
                        for _ in range(3)]
                mag = [rng.uniform(-100, 100)
                       for _ in range(3)]
                quat = np.array(
                    [rng.uniform(-2, 2) for _ in range(4)])
                if np.linalg.norm(quat) < 0.1:
                    quat[0] += 1.0
                env_temp = rng.uniform(-20, 60)
                hum = rng.uniform(0, 100)
                press = rng.uniform(800, 1100)
                prox = rng.uniform(0, 255)
                bits = [(reg >> (7 - i)) & 1
                        for i in range(8)]
                src = (
                    "a=arduino('COM4','Uno');"
                    f"a.AnalogVoltages(2)={adc_v!r};"
                    "configurePin(a,'D2','DigitalInput');"
                    f"writeDigitalPin(a,'D13',{digital});"
                    f"sv=servo(a,'D9','MinPulseDuration',"
                    f"{lo!r},'MaxPulseDuration',{hi!r});"
                    f"pulse=writePosition(sv,{pos!r});"
                    f"e=rotaryEncoder(a,'D2','D3',{ppr});"
                    f"resetCount(e,{base});"
                    f"e.Count={base + delta};"
                    f"e.ElapsedTime={elapsed!r};"
                    f"e.ShaftSpeed={shaft!r};"
                    "[c,t]=readCount(e);"
                    "u=ultrasonic(a,'D12','D13',"
                    f"'Temperature',{temp!r});"
                    f"u.EchoTime={echo!r};"
                    "r=shiftRegister(a,'74HC595','D4','D5',"
                    "'D6');"
                    f"write(r,{bits});"
                    "sh=addon(a,'Adafruit/MotorShieldV2');"
                    f"m=dcmotor(sh,2,'Speed',{dc_speed!r});"
                    "start(m);"
                    f"sm=stepper(sh,1,{sprev},'RPM',"
                    f"{rpm!r}); move(sm,{steps});"
                    "mc=motorCarrier(a);"
                    "p=pidMotor(mc,1);"
                    f"writeSpeed(p,{pid_speed!r});"
                    "writeAngularPosition(p,"
                    f"{pid_angle!r});"
                    "d=device(a,'I2CAddress','0x60');"
                    f"writeRegister(d,{i2c_reg},{data});"
                    f"regdata=readRegister(d,{i2c_reg},4);"
                    "imu=lsm9ds1(a);"
                    f"imu.SimulatedAcceleration={acc};"
                    f"imu.SimulatedAngularVelocity={gyro};"
                    f"imu.SimulatedMagneticField={mag};"
                    "b=bno055(a);"
                    "b.SimulatedOrientation="
                    f"{list(quat)!r};"
                    "h=hts221(a);"
                    f"h.SimulatedTemperature={env_temp!r};"
                    f"h.SimulatedHumidity={hum!r};"
                    "l=lps22hb(a);"
                    f"l.SimulatedPressure={press!r};"
                    "ap=apds9960(a);"
                    f"ap.SimulatedProximity={prox!r};"
                    "s=[writePWMDutyCycle(a,'D9',"
                    f"{duty!r})"
                    f" writePWMVoltage(a,'D10',{pwm_v!r})"
                    " readVoltage(a,'A1')"
                    " readDigitalPin(a,'D13') pulse"
                    " readPosition(sv) c readSpeed(e)"
                    " readDistance(u) r.Bits r.Value"
                    " m.PWMValue m.Direction m.Running"
                    " sm.StepAngle sm.StepPeriod"
                    " sm.Position sm.Angle readSpeed(p)"
                    " readAngularPosition(p) regdata"
                    " readAcceleration(imu)"
                    " readAngularVelocity(imu)"
                    " readMagneticField(imu)"
                    " readOrientation(b)"
                    " readTemperature(h) readHumidity(h)"
                    " readPressure(l) readProximity(ap)"
                    f" playTone(a,'D8',{freq!r})];")
                e = env(src)
                c_want = base + shaft * elapsed * 4 * ppr \
                    / (2 * math.pi)
                w_want = delta / (4 * ppr) * 2 * math.pi \
                    / elapsed + shaft
                c_sound = 343.0 * math.sqrt(
                    (273.15 + temp) / 293.15)
                check(val(e), [
                    ref_pwm(duty), ref_pwm(pwm_v / 5) * 5,
                    ref_adc(adc_v, 5.0, 10), digital,
                    lo + pos * (hi - lo), pos, c_want,
                    w_want, c_sound * echo / 2, *bits, reg,
                    math.floor(abs(dc_speed) * 255 + 0.5),
                    (dc_speed > 0) - (dc_speed < 0), 1,
                    360.0 / sprev, 60.0 / (rpm * sprev),
                    steps, steps * 360.0 / sprev,
                    pid_speed, pid_angle, *data, *acc,
                    *gyro, *mag,
                    *(quat / np.linalg.norm(quat)),
                    env_temp, hum, press, prox,
                    1.0 / freq])
                g = val(e)
                check([g[4] - lo, g[21] * sprev,
                       np.linalg.norm(g[40:44])],
                      [pos * (hi - lo), 360.0, 1.0])
                cases += 1
        print(f"fuzz749 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 150)
        self.assertGreaterEqual(elements, 3000)

    # ---- remainder pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_real_port(self):
        # D2: a real board on COM6 would connect
        e = env("a=arduino('COM6','Mega2560');"
                " s=a.Simulated;")
        np.testing.assert_allclose(val(e), [0])

    @unittest.expectedFailure
    def test_pin_real_ultrasonic(self):
        # D3: documented readDistance measures a real
        # echo and returns a finite distance
        e = env("a=arduino(); u=ultrasonic(a,'D12','D13');"
                " s=readDistance(u);")
        self.assertTrue(np.isfinite(val(e)[0]))

    @unittest.expectedFailure
    def test_pin_real_encoder(self):
        # D4: documented readSpeed measures real shaft
        # motion; simulated encoder at rest returns 0
        e = env("a=arduino();"
                " e=rotaryEncoder(a,'D2','D3',180);"
                " resetCount(e,0); s=readSpeed(e);")
        self.assertNotEqual(val(e)[0], 0.0)

    @unittest.expectedFailure
    def test_pin_no_output_assignment(self):
        # D6: documented writePosition returns nothing
        e = env("a=arduino(); sv=servo(a,'D9');"
                " s=writePosition(sv,0.5);")
        self.assertEqual(val(e).size, 0)

    @unittest.expectedFailure
    def test_pin_setup_gui(self):
        # D8: documented arduinosetup opens the setup
        # GUI and installs firmware
        e = env("s=arduinosetup();")
        self.assertEqual(e["s"], "GUI")

    @unittest.expectedFailure
    def test_pin_delete_property_access(self):
        # D1: handle access after delete must error
        with self.assertRaises(Exception):
            env("a=arduino(); delete(a); s=a.Port;")

    @unittest.expectedFailure
    def test_pin_copyobj_nested_edit(self):
        # D1: nested edit on a copyobj copy recurses
        e = env("a=arduino(); a2=copyobj(a);"
                " a2.AnalogVoltages(1)=2.5;"
                " s=readVoltage(a2,'A0');")
        np.testing.assert_allclose(val(e), [2.5])

    @unittest.expectedFailure
    def test_pin_esp32_board(self):
        # D8: ESP32 boards are documented but absent
        e = env("a=arduino('SIM749','ESP32'); s=1;")
        self.assertIn("s", e)


if __name__ == "__main__":
    unittest.main()
