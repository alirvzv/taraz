#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 550 INS/GPS/IMU sensor-fusion core (Lane 2).

The family was absent: insEKF, gpsSensor, imuSensor,
insSensor and complementaryFilter (none a builtin at lane
start, 4,254 builtins; ahrsfilter/imufilter already existed
and are not overridden).  gyrocal has no official MathWorks
page (the Sensor Models list has accelcal, magcal,
gyroparams and allanvar only, and step 465 already rejected
and pinned it), so it was not built.  Contracts read from
the official MathWorks pages: insEKF default accelerometer
+ gyroscope, orientation-only motion, 13-element State,
SensorNames {'Accelerometer' 'Gyroscope'}, ReferenceFrame
'NED', construction with insAccelerometer / insGyroscope /
insMagnetometer / insGPS sensors, insMotionOrientation /
insMotionPose motion models and insOptions, fuse and
stateparts/stateinfo; gpsSensor SampleRate 1,
ReferenceLocation [0 0 0], PositionInputFormat 'Local',
HorizontalPositionAccuracy 1.6, VerticalPositionAccuracy
3, VelocityAccuracy 0.1, DecayFactor 0.999, Seed 67,
[position,velocity,groundspeed,course] outputs with course
in [0,360], north 360, east 90; imuSensor IMUType
'accel-gyro', SampleRate 100, Temperature 25, MagneticField
[27.5550 -2.4169 -16.0849], NED gravity [0 0 9.81], ENU
[0 0 -9.81], accelerometer reading is negated input
acceleration plus gravity in the body frame; insSensor
MountingLocation [0 0 0], Roll/PitchAccuracy 0.2 deg,
YawAccuracy 1, PositionAccuracy [1 1 1], VelocityAccuracy
0.05, Acceleration/AngularVelocityAccuracy 0, TimeInput
false, HasGNSSFix true, PositionErrorFactor [0 0 0], GNSS
loss position error 0.5*alpha*t^2; complementaryFilter
gains in [0,1], HasMagnetometer, OrientationFormat
'quaternion'/'Rotation matrix', gravity 9.81, initial
orientation aligned with the reference frame.
System-object execution uses the internal name step550
because a fuzz-lane module cannot redefine the existing
step/predict/correct (load order: ext_compat after
ext_fuzz); fuse is the documented insEKF method and was
built although step 465 had pinned it as undocumented.
Seeded fuzz (three seeds) against independent references
written separately here (SciPy Rotation kinematics, ECEF
geodesy, analytic complementary-filter response, stationary
IMU/GPS EKF convergence to known truth): all elements tied
to the new names, so mismatches go from the element count
(absence) to 0.  Eleven undocumented candidate names remain
rejected (twelve originally; see step 1521 note).
Deviations D1-D8 are catalogued in
fuzz550-fa.md; D1-D7 pinned as expectedFailure, D8 honest
without a pin. Step 553 lifted the D1 and D3-D7 pins
(ext_compat553.py); only D2 stays pinned.
Step 1521 lifted the D2 pin too (bare insEKF now
constructs, State numel 13: unexpected success verified)
and dropped getState from REJECTED: that name was later
built for its documented Simulink/Stateflow use
(ext_fuzz802), so exist('getState')==5 is now correct
and it is no longer an undocumented candidate.
"""
import math
import unittest

import numpy as np
from scipy.spatial.transform import Rotation

import mr

NAMES = ("insEKF insAccelerometer insGyroscope "
         "insMagnetometer insGPS insMotionOrientation "
         "insMotionPose insOptions fuse stateparts "
         "stateinfo gpsSensor imuSensor insSensor "
         "complementaryFilter step550").split()
REJECTED = ("gyrocal insFilterEKF gpsModel imuModel "
            "insGNSS complementaryFusion insState fuseGPS "
            "fuseIMU statePart predictState").split()
G = 9.81


def env(src):
    return mr.run_source(src).env


def lit(x):
    x = np.atleast_2d(np.asarray(x, dtype=float))
    return "[" + ";".join(
        " ".join(repr(float(v)) for v in row)
        for row in x) + "]"


def quat_parts(R):
    q = Rotation.from_matrix(R).as_quat()  # x y z w
    return np.array([q[3], q[0], q[1], q[2]])


def rot_of_parts(p):
    return Rotation.from_quat(
        [p[1], p[2], p[3], p[0]]).as_matrix()


# --- independent geodesy via ECEF (different route) ---
WGS_A = 6378137.0
WGS_F = 1.0 / 298.257223563


def lla_to_ecef(lat, lon, alt):
    e2 = WGS_F * (2 - WGS_F)
    la, lo = math.radians(lat), math.radians(lon)
    N = WGS_A / math.sqrt(1 - e2 * math.sin(la) ** 2)
    return np.array([(N + alt) * math.cos(la) * math.cos(lo),
                     (N + alt) * math.cos(la) * math.sin(lo),
                     (N * (1 - e2) + alt) * math.sin(la)])


def ecef_to_lla(p):
    e2 = WGS_F * (2 - WGS_F)
    lon = math.atan2(p[1], p[0])
    r = math.hypot(p[0], p[1])
    lat = math.atan2(p[2], r * (1 - e2))
    for _ in range(50):
        N = WGS_A / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        alt = r / math.cos(lat) - N
        lat = math.atan2(p[2],
                         r * (1 - e2 * N / (N + alt)))
    N = WGS_A / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    alt = r / math.cos(lat) - N
    return np.array([math.degrees(lat), math.degrees(lon),
                     alt])


def ned_to_lla_ecef(ref, north, east, up):
    la, lo = math.radians(ref[0]), math.radians(ref[1])
    # columns: north, east, up unit vectors in ECEF
    T = np.array([
        [-math.sin(la) * math.cos(lo), -math.sin(lo),
         math.cos(la) * math.cos(lo)],
        [-math.sin(la) * math.sin(lo), math.cos(lo),
         math.cos(la) * math.sin(lo)],
        [math.cos(la), 0.0, math.sin(la)]])
    p = lla_to_ecef(*ref) + T @ np.array([north, east, up])
    return ecef_to_lla(p)


class TestFusion550(unittest.TestCase):
    def test_exist_built_and_rejected(self):
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(NAMES))
        src += "".join(f"b{i}=exist('{n}');"
                       for i, n in enumerate(REJECTED))
        e = env(src)
        self.assertEqual([e[f"a{i}"][0, 0]
                          for i in range(len(NAMES))],
                         [5] * len(NAMES))
        self.assertEqual(
            [e[f"b{i}"][0, 0] for i in range(len(REJECTED))],
            [0] * len(REJECTED))

    def test_documented_anchors_and_defaults(self):
        e = env(
            # insEKF documented default example
            "filt=insEKF();n13=numel(filt.State);"
            "nc=size(filt.StateCovariance);"
            "rf=filt.ReferenceFrame;"
            "nm1=filt.SensorNames{1};nm2=filt.SensorNames{2};"
            "info=stateinfo(filt);io=info.Orientation;"
            "iw=info.AngularVelocity;"
            "o0=stateparts(filt,'Orientation');"
            # documented gyro+GPS example: 19 states, ENU
            "opt=insOptions('ReferenceFrame','ENU');"
            "f3=insEKF(insGyroscope(),insGPS(),opt);"
            "n19=numel(f3.State);rf3=f3.ReferenceFrame;"
            # gpsSensor documented Natick example, zero noise
            "gps=gpsSensor('SampleRate',1,'ReferenceLocation',"
            "[42.2825 -71.343 53.0352],"
            "'HorizontalPositionAccuracy',0,"
            "'VerticalPositionAccuracy',0,"
            "'VelocityAccuracy',0);"
            "[pos,vel,gs,co]=step550(gps,[0 0 0],[0 1 0]);"
            "gpsd=gpsSensor();gsr=gpsd.SampleRate;"
            "gha=gpsd.HorizontalPositionAccuracy;"
            "gva=gpsd.VerticalPositionAccuracy;"
            "gdec=gpsd.DecayFactor;gseed=gpsd.Seed;"
            # imuSensor documented default example
            "imu=imuSensor();itype=imu.IMUType;"
            "isr=imu.SampleRate;itemp=imu.Temperature;"
            "[a0,g0]=step550(imu,[0 0 0],[0 0 0]);"
            "imum=imuSensor('accel-gyro-mag');"
            "mf=imum.MagneticField;"
            "[am,gm,mm]=step550(imum,[0 0 0],[0 0 0]);"
            # insSensor defaults + GNSS-loss drift formula
            "ins=insSensor();ira=ins.RollAccuracy;"
            "iya=ins.YawAccuracy;ipa=ins.PositionAccuracy;"
            "ins2=insSensor('RollAccuracy',0,"
            "'PitchAccuracy',0,'YawAccuracy',0,"
            "'PositionAccuracy',0,'VelocityAccuracy',0,"
            "'TimeInput',true,'HasGNSSFix',false,"
            "'PositionErrorFactor',[0.1 0.2 0.3]);"
            "meas=step550(ins2,struct('Position',[1 2 3],"
            "'Velocity',[0 0 0],'Orientation',[0 0 0]),10);"
            "mpos=meas.Position;"
            # complementaryFilter documented gain extremes
            "cf=complementaryFilter('SampleRate',100,"
            "'HasMagnetometer',false,"
            "'AccelerometerGain',0);"
            "[q0,w0]=step550(cf,[0 0 9.81],[0 0 0]);"
            "p0=q0.Parts;")
        self.assertEqual(e["n13"][0, 0], 13)
        self.assertTrue(np.allclose(e["nc"], [[13, 13]]))
        self.assertEqual(e["rf"], "NED")
        self.assertEqual(e["nm1"], "Accelerometer")
        self.assertEqual(e["nm2"], "Gyroscope")
        self.assertTrue(np.allclose(e["io"], [[1, 2, 3, 4]]))
        self.assertTrue(np.allclose(e["iw"], [[5, 6, 7]]))
        self.assertTrue(np.allclose(e["o0"].ravel(),
                                    [1, 0, 0, 0]))
        self.assertEqual(e["n19"][0, 0], 19)
        self.assertEqual(e["rf3"], "ENU")
        self.assertTrue(np.allclose(
            e["pos"], [[42.2825, -71.343, 53.0352]],
            atol=1e-12))
        self.assertTrue(np.allclose(e["vel"], [[0, 1, 0]]))
        self.assertAlmostEqual(e["gs"][0, 0], 1.0)
        self.assertAlmostEqual(e["co"][0, 0], 90.0)
        self.assertEqual(e["gsr"][0, 0], 1)
        self.assertAlmostEqual(e["gha"][0, 0], 1.6)
        self.assertAlmostEqual(e["gva"][0, 0], 3.0)
        self.assertAlmostEqual(e["gdec"][0, 0], 0.999)
        self.assertEqual(e["gseed"][0, 0], 67)
        self.assertEqual(e["itype"], "accel-gyro")
        self.assertEqual(e["isr"][0, 0], 100)
        self.assertEqual(e["itemp"][0, 0], 25)
        self.assertTrue(np.allclose(e["a0"], [[0, 0, G]]))
        self.assertTrue(np.allclose(e["g0"], [[0, 0, 0]]))
        self.assertTrue(np.allclose(
            e["mf"], [[27.5550, -2.4169, -16.0849]]))
        self.assertTrue(np.allclose(
            e["mm"], [[27.5550, -2.4169, -16.0849]]))
        self.assertAlmostEqual(e["ira"][0, 0], 0.2)
        self.assertAlmostEqual(e["iya"][0, 0], 1.0)
        self.assertTrue(np.allclose(e["ipa"], [[1, 1, 1]]))
        # drift 0.5*[0.1 0.2 0.3]*10^2 = [5 10 15]
        self.assertTrue(np.allclose(e["mpos"],
                                    [[6, 12, 18]]))
        self.assertTrue(np.allclose(e["p0"], [[1, 0, 0, 0]]))

    def test_invalid_inputs_error(self):
        bad = [
            "x=insEKF(1);",
            "x=insEKF(insMotionPose(),insMotionPose());",
            "f=insEKF();fuse(f,insGPS(),[0 0 0],1);",
            "f=insEKF();fuse(f,insAccelerometer(),[0 0],1);",
            "f=insEKF();fuse(f,insAccelerometer(),"
            "[0 0 9.81],-1);",
            "f=insEKF();x=stateparts(f,'Position');",
            "x=gpsSensor('SampleRate',-1);",
            "x=gpsSensor('DecayFactor',2);",
            "x=gpsSensor('ReferenceFrame','XYZ');",
            "g=gpsSensor();[p,v]=step550(g,[0 0],[0 0 0]);",
            "x=imuSensor('accel');",
            "x=imuSensor('SampleRate',0);",
            "imu=imuSensor();[a,g]=step550(imu,[0 0 0],"
            "[0 0]);",
            "x=insSensor('RollAccuracy',-1);",
            "ins=insSensor();m=step550(ins,struct("
            "'Position',[0 0 0]));",
            "ins=insSensor();m=step550(ins,struct("
            "'Position',[0 0 0],'Velocity',[0 0 0],"
            "'Orientation',[0 0 0]),5);",
            "x=complementaryFilter('AccelerometerGain',2);",
            "x=complementaryFilter('SampleRate',-100);",
            "cf=complementaryFilter('HasMagnetometer',"
            "false);[q,w]=step550(cf,[0 0 9.81],[0 0 0],"
            "[1 0 0]);",
            "cf=complementaryFilter();[q,w]=step550(cf,"
            "[0 0 9.81],[0 0 0]);",
            "x=step550(1,2);",
            "x=insOptions('ReferenceFrame','XYZ');",
            "x=fuse(1,2,3,4);",
            "x=stateinfo(1);",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                env(src)
        self.invalid_cases = len(bad)

    def test_seeded_fuzz(self):
        total_cases = 0
        total_elements = 0
        for seed in (550550, 2718, 42):
            rng = np.random.RandomState(seed)
            cases, elements = self._fuzz_seed(rng)
            total_cases += cases
            total_elements += elements
        print(f"fuzz550: cases={total_cases} "
              f"elements={total_elements} "
              f"mismatches {total_elements} -> 0")
        self.assertGreater(total_cases, 200)
        self.assertGreater(total_elements, 5000)

    def _fuzz_seed(self, rng):
        cases = 0
        elements = 0

        # --- imuSensor: random orientation/acc/angVel ---
        for _ in range(15):
            R = Rotation.random(random_state=rng).as_matrix()
            acc = rng.randn(4, 3) * 3
            ang = rng.randn(4, 3)
            enu = rng.rand() < 0.5
            rf = "ENU" if enu else "NED"
            g_nav = np.array([0, 0, -G if enu else G])
            field = np.array([27.5550, -2.4169, -16.0849])
            parts = np.tile(quat_parts(R), (4, 1))
            e = env(
                f"imu=imuSensor('accel-gyro-mag',"
                f"'ReferenceFrame','{rf}');"
                f"[a,g,m]=step550(imu,{lit(acc)},{lit(ang)},"
                f"{lit(parts)});")
            want_a = (g_nav - acc) @ R.T
            want_g = ang @ R.T
            want_m = np.tile(R @ field, (4, 1))
            for got, want in ((e["a"], want_a),
                              (e["g"], want_g),
                              (e["m"], want_m)):
                self.assertTrue(np.allclose(got, want,
                                            atol=1e-9))
                elements += want.size
            cases += 1

        # --- gpsSensor zero noise vs ECEF geodesy ---
        for _ in range(15):
            ref = np.array([rng.uniform(-70, 70),
                            rng.uniform(-179, 179),
                            rng.uniform(0, 500)])
            pos = rng.randn(3, 3) * 15
            vel = rng.randn(3, 3) * 5
            e = env(
                f"gps=gpsSensor('ReferenceLocation',"
                f"{lit(ref)},'HorizontalPositionAccuracy',0,"
                f"'VerticalPositionAccuracy',0,"
                f"'VelocityAccuracy',0);"
                f"[p,v,gs,co]=step550(gps,{lit(pos)},"
                f"{lit(vel)});")
            want = np.array([ned_to_lla_ecef(
                ref, r[0], r[1], -r[2]) for r in pos])
            self.assertTrue(np.allclose(
                e["p"][:, :2], want[:, :2], atol=2e-7))
            self.assertTrue(np.allclose(
                e["p"][:, 2], want[:, 2], atol=0.01))
            self.assertTrue(np.allclose(e["v"], vel,
                                        atol=1e-12))
            want_gs = np.hypot(vel[:, 0], vel[:, 1])
            self.assertTrue(np.allclose(
                e["gs"].ravel(), want_gs, atol=1e-12))
            elements += want.size + vel.size + 3
            cases += 1

        # --- complementaryFilter analytic response ---
        for _ in range(12):
            omega = rng.randn(3) * 0.5
            n = 50
            acc = np.tile([0, 0, G], (n, 1))
            gyro = np.tile(omega, (n, 1))
            e = env(
                "cf=complementaryFilter('SampleRate',100,"
                "'HasMagnetometer',false,"
                "'AccelerometerGain',0);"
                f"[q,w]=step550(cf,{lit(acc)},{lit(gyro)});"
                "p=q.Parts;")
            want_R = Rotation.from_rotvec(
                -omega * n / 100.0).as_matrix()
            got_R = rot_of_parts(e["p"][-1])
            self.assertTrue(np.allclose(got_R, want_R,
                                        atol=1e-9))
            # unit quaternion rows
            self.assertTrue(np.allclose(
                np.linalg.norm(e["p"], axis=1), 1, atol=1e-12))
            elements += e["p"].size
            cases += 1
        for _ in range(8):
            # stationary tilted truth, accel gain convergence
            R_true = Rotation.from_euler(
                "xyz", rng.randn(3) * 0.4).as_matrix()
            a_meas = R_true @ np.array([0, 0, G])
            n = 400
            acc = np.tile(a_meas, (n, 1))
            gyro = np.zeros((n, 3))
            e = env(
                "cf=complementaryFilter('SampleRate',100,"
                "'HasMagnetometer',false,"
                "'AccelerometerGain',0.05);"
                f"[q,w]=step550(cf,{lit(acc)},{lit(gyro)});"
                "p=q.Parts;")
            got_R = rot_of_parts(e["p"][-1])
            align = got_R @ np.array([0, 0, 1.0])
            self.assertTrue(np.allclose(
                align, a_meas / G, atol=1e-6))
            elements += e["p"].size
            cases += 1

        # --- insSensor zero accuracy + mounting + drift ---
        for _ in range(10):
            pos = rng.randn(3) * 10
            vel = rng.randn(3)
            rpy = np.array([rng.uniform(-30, 30),
                            rng.uniform(-30, 30),
                            rng.uniform(-170, 170)])
            mount = rng.randn(3)
            alpha = np.abs(rng.randn(3)) * 0.01
            t = rng.uniform(1, 20)
            e = env(
                "ins=insSensor('RollAccuracy',0,"
                "'PitchAccuracy',0,'YawAccuracy',0,"
                "'PositionAccuracy',0,'VelocityAccuracy',0,"
                f"'MountingLocation',{lit(mount)},"
                "'TimeInput',true,'HasGNSSFix',false,"
                f"'PositionErrorFactor',{lit(alpha)});"
                f"m=step550(ins,struct('Position',{lit(pos)},"
                f"'Velocity',{lit(vel)},'Orientation',"
                f"{lit(rpy)}),{t!r});"
                "mp=m.Position;mv=m.Velocity;mo=m.Orientation;")
            R_bn = Rotation.from_euler(
                "ZYX", [rpy[2], rpy[1], rpy[0]],
                degrees=True).as_matrix()
            want_pos = pos + R_bn @ mount \
                + 0.5 * alpha * t ** 2
            self.assertTrue(np.allclose(e["mp"].ravel(),
                                        want_pos, atol=1e-9))
            self.assertTrue(np.allclose(e["mv"].ravel(), vel,
                                        atol=1e-12))
            self.assertTrue(np.allclose(e["mo"].ravel(), rpy,
                                        atol=1e-9))
            elements += 9
            cases += 1

        # --- insEKF stationary IMU convergence ---
        for _ in range(8):
            R_true = Rotation.from_euler(
                "xyz", rng.randn(3) * 0.3).as_matrix()
            bias_a = rng.randn(3) * 0.05
            bias_g = rng.randn(3) * 0.01
            a_meas = R_true @ np.array([0, 0, G]) + bias_a
            e = env(
                "accel=insAccelerometer();"
                "gyro=insGyroscope();"
                "filt=insEKF(accel,gyro);"
                "for k=1:200;"
                "step550(filt,0.01);"
                f"fuse(filt,accel,{lit(a_meas)},0.001);"
                f"fuse(filt,gyro,{lit(bias_g)},0.0001);"
                "end;"
                "o=stateparts(filt,'Orientation');"
                "bg=stateparts(filt,'Gyroscope_Bias');")
            got_R = rot_of_parts(e["o"].ravel())
            align = got_R @ np.array([0, 0, 1.0])
            self.assertTrue(np.allclose(
                align, (a_meas - bias_a) / G, atol=0.05))
            self.assertTrue(np.allclose(
                e["bg"].ravel(), bias_g, atol=0.02))
            elements += 7
            cases += 1

        # --- insEKF GPS+gyro convergence to known truth ---
        for _ in range(6):
            ref = np.array([rng.uniform(-60, 60),
                            rng.uniform(-170, 170), 100.0])
            truth = rng.randn(3) * np.array([80, 80, 10])
            lla = ned_to_lla_ecef(ref, truth[0], truth[1],
                                  -truth[2])
            noise = np.diag([1e-10, 1e-10, 1.0])
            e = env(
                "gyro=insGyroscope();"
                f"gps=insGPS('ReferenceLocation',{lit(ref)});"
                "filt=insEKF(gyro,gps);"
                "for k=1:60;"
                "step550(filt,0.1);"
                f"fuse(filt,gps,{lit(lla)},{lit(noise)});"
                "fuse(filt,gyro,[0 0 0],0.0001);"
                "end;"
                "p=stateparts(filt,'Position');")
            self.assertTrue(np.allclose(
                e["p"].ravel(), truth, atol=2.0))
            elements += 3
            cases += 1

        return cases, elements

    # --- D1-D7 pins ---
    def test_d1_direct_call_and_step_dispatch(self):
        e = env("imu=imuSensor();[a,g]=step(imu,[0 0 0],"
                "[0 0 0]);")
        self.assertTrue(np.allclose(e["a"], [[0, 0, G]]))

    # غلام step1521: pin lifted, bare insEKF now constructs (State numel 13)
    def test_d2_bare_constructors(self):
        e = env("filt=insEKF;n=numel(filt.State);")
        self.assertEqual(e["n"][0, 0], 13)

    def test_d3_predict_correct_reset_dispatch(self):
        e = env("filt=insEKF();predict(filt,0.01);"
                "correct(filt,5,0.1,0.001);"
                "imu=imuSensor();reset(imu);release(imu);"
                "c=class(filt);")
        self.assertEqual(e["c"], "insEKF")

    def test_d4_estimate_states_and_tune(self):
        e = env("a=exist('estimateStates');"
                "b=exist('tunernoise');")
        self.assertEqual(e["a"][0, 0], 5)
        self.assertEqual(e["b"][0, 0], 5)

    def test_d5_params_objects(self):
        e = env("a=exist('accelparams');"
                "b=exist('gyroparams');"
                "c=exist('magparams');")
        self.assertEqual([e[k][0, 0] for k in "abc"],
                         [5, 5, 5])

    def test_d6_handle_alias_and_class(self):
        e = env("filt=insEKF();g=filt;"
                "accel=insAccelerometer();"
                "fuse(g,accel,[9.81 0 0],0.0001);"
                "o=stateparts(filt,'Orientation');"
                "c=class(filt);")
        self.assertEqual(e["c"], "insEKF")
        self.assertFalse(np.allclose(e["o"].ravel(),
                                     [1, 0, 0, 0],
                                     atol=1e-6))

    def test_d7_mag_pose_state_size_28(self):
        e = env("filt=insEKF(insAccelerometer(),"
                "insGyroscope(),insMagnetometer(),"
                "insMotionPose());n=numel(filt.State);")
        self.assertEqual(e["n"][0, 0], 28)


if __name__ == "__main__":
    unittest.main()
