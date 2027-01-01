#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 553: D1-D8 INS/GPS/IMU catalogue of
step 550.

Contracts read from the official MathWorks pages (see
ext_compat553.py docstring). D7 closed (GeomagneticVector
state: magnetometer-only filter 13 states with
GeomagneticVector at 8:10 and Magnetometer_Bias at 11:13;
accel+gyro+mag+insMotionPose 28 states). D1, D3, D4, D5,
D6 semi-closed with labelled remainders; D2 (bare
constructor) and the direct-call half of D1 stay pinned
because both need mr.py; D8 partially addressed
(insSensor Seed 67 verified against the official page;
complementaryFilter and insEKF covariance defaults stay
labelled, not guessed). Nine new names and seventeen
overrides, all in ext_compat553.py; mr.py untouched.

Documented anchors asserted: insMagnetometer example
stateinfo indices; 28-element documented example;
accelparams documented example values and
imuSensor('Accelerometer',params) form; tunerconfig
defaults StepForward 1.1 / StepBackward 0.5 /
MaxIterations 20 / ObjectiveLimit 0.1; insSensor Seed 67.
"""
import unittest

import numpy as np

import mr

NEW = ("estimateStates tune tunernoise tunerconfig "
       "accelparams gyroparams magparams statecovparts "
       "isLocked").split()
REJECTED = ("loadimupart gyrocal insFilterEKF "
            "tunerCostFcnParam createTunerCostTemplate "
            "estimateState tuneFilter").split()
G = 9.81


def env(src):
    return mr.run_source(src).env


class TestCompat553(unittest.TestCase):
    def test_exist_built_and_rejected(self):
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(NEW + REJECTED))
        e = env(src)
        vals = [e[f"a{i}"][0, 0]
                for i in range(len(NEW + REJECTED))]
        self.assertEqual(vals[:len(NEW)], [5] * len(NEW))
        self.assertEqual(vals[len(NEW):],
                         [0] * len(REJECTED))

    def test_d1_step_dispatch(self):
        e = env(
            "imu=imuSensor();[a,g]=step(imu,[0 0 0],"
            "[0 0 0]);lk=isLocked(imu);release(imu);"
            "lk2=isLocked(imu);"
            "gps=gpsSensor('HorizontalPositionAccuracy',0,"
            "'VerticalPositionAccuracy',0,"
            "'VelocityAccuracy',0);"
            "[pos,vel,gs,co]=step(gps,[0 0 0],[0 1 0]);"
            "ins=insSensor('RollAccuracy',0,"
            "'PitchAccuracy',0,'YawAccuracy',0,"
            "'PositionAccuracy',0,'VelocityAccuracy',0);"
            "m=step(ins,struct('Position',[1 2 3],"
            "'Velocity',[0 0 0],'Orientation',[0 0 0]));"
            "cf=complementaryFilter('SampleRate',100,"
            "'HasMagnetometer',false,"
            "'AccelerometerGain',0);"
            "[q,w]=step(cf,[0 0 9.81],[0 0 0]);p=q.Parts;")
        self.assertTrue(np.allclose(e["a"], [[0, 0, G]]))
        self.assertTrue(bool(e["lk"][0, 0]))
        self.assertFalse(bool(e["lk2"][0, 0]))
        self.assertAlmostEqual(e["co"][0, 0], 90.0)
        self.assertTrue(np.allclose(e["m"].data[0][0]
                                    ["Position"],
                                    [[1, 2, 3]]))
        self.assertTrue(np.allclose(e["p"], [[1, 0, 0, 0]]))

    def test_d3_predict_correct_residual_reset(self):
        e = env(
            "filt=insEKF();predict(filt,0.01);"
            "[r0,rc0]=residual(filt,5,0.1,0.001);"
            "correct(filt,5,0.1,0.001);"
            "[r1,rc1]=residual(filt,5,0.1,0.001);"
            "w=stateparts(filt,'AngularVelocity');"
            "c=class(filt);"
            "cp=copy(filt);correct(cp,5,-1,1e-9);"
            "w2=stateparts(filt,'AngularVelocity');"
            "reset(filt);w3=stateparts(filt,"
            "'AngularVelocity');o3=stateparts(filt,"
            "'Orientation');"
            "imu=imuSensor();[a,g]=step(imu,[0 0 0],"
            "[0 0 0]);reset(imu);release(imu);"
            "cl=clone(imu);cc=class(cl);"
            "statecovparts(filt,'Orientation',0.01);"
            "cov=statecovparts(filt,'Orientation');")
        self.assertAlmostEqual(e["r0"][0, 0], 0.1, places=9)
        self.assertLess(abs(e["r1"][0, 0]),
                        abs(e["r0"][0, 0]))
        self.assertGreater(e["rc0"][0, 0], 0.001)
        self.assertGreater(e["w"][0, 0], 0)
        self.assertLess(e["w"][0, 0], 0.1)
        self.assertEqual(e["c"], "insEKF")
        # copy is independent of the original
        self.assertTrue(np.allclose(e["w"], e["w2"]))
        self.assertTrue(np.allclose(e["w3"], np.zeros((3, 1))))
        self.assertTrue(np.allclose(e["o3"].ravel(),
                                    [1, 0, 0, 0]))
        self.assertEqual(e["cc"], "imuSensor")
        self.assertTrue(np.allclose(e["cov"],
                                    0.01 * np.eye(4)))

    def test_d4_estimate_states_and_tune(self):
        e = env(
            "filt=insEKF();"
            "n=40;acc=repmat([0 0 9.81],n,1);"
            "gyr=zeros(n,3);"
            "sd=timetable(seconds((0:n-1)'*0.1),acc,gyr,"
            "'VariableNames',{'Accelerometer',"
            "'Gyroscope'});"
            "mn=tunernoise(filt);"
            "ma=mn.AccelerometerNoise;mg=mn.GyroscopeNoise;"
            "[est,sm]=estimateStates(filt,sd,mn);"
            "eo=est.Orientation;so=sm.Orientation;"
            "cfg=tunerconfig(filt);"
            "sf=cfg.StepForward;sb=cfg.StepBackward;"
            "mi=cfg.MaxIterations;ol=cfg.ObjectiveLimit;"
            "gt=timetable(seconds((0:n-1)'*0.1),"
            "repmat([1 0 0 0],n,1),"
            "'VariableNames',{'Orientation'});"
            "cfg2=tunerconfig(filt,'MaxIterations',2,"
            "'Display','none');"
            "tn=tune(filt,mn,sd,gt,cfg2);"
            "ta=tn.AccelerometerNoise;")
        self.assertEqual(e["ma"][0, 0], 1.0)
        self.assertEqual(e["mg"][0, 0], 1.0)
        self.assertEqual(e["eo"].shape, (40, 4))
        self.assertTrue(np.allclose(
            e["eo"][-1], [1, 0, 0, 0], atol=0.05))
        self.assertTrue(np.allclose(
            e["so"][-1], [1, 0, 0, 0], atol=0.05))
        self.assertAlmostEqual(e["sf"][0, 0], 1.1)
        self.assertAlmostEqual(e["sb"][0, 0], 0.5)
        self.assertEqual(e["mi"][0, 0], 20.0)
        self.assertAlmostEqual(e["ol"][0, 0], 0.1)
        self.assertGreater(e["ta"][0, 0], 0)

    def test_d5_params_objects(self):
        e = env(
            "p=accelparams('MeasurementRange',19.6,"
            "'Resolution',0.598e-3,'ConstantBias',0.49,"
            "'NoiseDensity',3920e-6,'TemperatureBias',"
            "0.294,'TemperatureScaleFactor',0.02,"
            "'AxesMisalignment',2);"
            "mr8=p.MeasurementRange;cb=p.ConstantBias;"
            "pc=class(p);"
            "imu=imuSensor('SampleRate',100,"
            "'Accelerometer',accelparams("
            "'ConstantBias',0.49));"
            "[a,g]=step(imu,[0 0 0],[0 0 0]);"
            "ac=class(imu.Accelerometer);"
            "gc=class(imu.Gyroscope);"
            "gp=gyroparams();ab=gp.AccelerationBias;"
            "mp=magparams('MeasurementRange',1200,"
            "'ConstantBias',1);mb=mp.ConstantBias;"
            "d=accelparams();dr=d.MeasurementRange;"
            "dcb=d.ConstantBias;dam=d.AxesMisalignment;")
        self.assertAlmostEqual(e["mr8"][0, 0], 19.6)
        self.assertTrue(np.allclose(e["cb"],
                                    [[0.49, 0.49, 0.49]]))
        self.assertEqual(e["pc"], "accelparams")
        # constant bias shifts the stationary reading
        self.assertTrue(np.allclose(
            e["a"], [[0.49, 0.49, G + 0.49]], atol=0.05))
        self.assertEqual(e["ac"], "accelparams")
        self.assertEqual(e["gc"], "gyroparams")
        self.assertTrue(np.allclose(e["ab"], [[0, 0, 0]]))
        self.assertTrue(np.allclose(e["mb"], [[1, 1, 1]]))
        self.assertTrue(np.isinf(e["dr"][0, 0]))
        self.assertTrue(np.allclose(e["dcb"], [[0, 0, 0]]))
        self.assertTrue(np.allclose(e["dam"],
                                    100 * np.eye(3)))

    def test_d6_class_and_alias(self):
        e = env(
            "filt=insEKF();g=filt;"
            "accel=insAccelerometer();"
            "fuse(g,accel,[9.81 0 0],0.0001);"
            "o=stateparts(filt,'Orientation');"
            "c=class(filt);ia=isa(filt,'insEKF');"
            "ih=isa(filt,'handle');io=isobject(filt);"
            "fn=fieldnames(filt);pr=properties(filt);"
            "disp(filt);"
            "imu=imuSensor();ci=class(imu);"
            "gps=gpsSensor();cg=class(gps);"
            "ins=insSensor();cn=class(ins);"
            "cf=complementaryFilter();cc=class(cf);")
        self.assertEqual(e["c"], "insEKF")
        self.assertFalse(np.allclose(e["o"].ravel(),
                                     [1, 0, 0, 0],
                                     atol=1e-6))
        self.assertEqual(e["ia"][0, 0], 1.0)
        self.assertEqual(e["ih"][0, 0], 1.0)
        self.assertEqual(e["io"][0, 0], 1.0)
        names = [row[0] for row in e["fn"].data]
        self.assertIn("State", names)
        self.assertNotIn("Layout550", names)
        self.assertNotIn("FusionClass550", names)
        self.assertEqual(e["ci"], "imuSensor")
        self.assertEqual(e["cg"], "gpsSensor")
        self.assertEqual(e["cn"], "insSensor")
        self.assertEqual(e["cc"], "complementaryFilter")

    def test_d7_geomagnetic_vector_state(self):
        e = env(
            "sensor=insMagnetometer();"
            "fo=insEKF(sensor);n13=numel(fo.State);"
            "info=stateinfo(fo);gv=info.GeomagneticVector;"
            "mb=info.Magnetometer_Bias;"
            "g0=stateparts(fo,'GeomagneticVector');"
            "fuse(fo,sensor,[27 -2 -16],"
            "diag([0.1 0.1 0.1]));"
            "g1=stateparts(fo,'GeomagneticVector');"
            "o1=stateparts(fo,'Orientation');"
            "f2=insEKF(insAccelerometer(),insGyroscope(),"
            "insMagnetometer(),insMotionPose());"
            "n28=numel(f2.State);info2=stateinfo(f2);"
            "gv2=info2.GeomagneticVector;"
            "mb2=info2.Magnetometer_Bias;")
        self.assertEqual(e["n13"][0, 0], 13)
        self.assertTrue(np.allclose(e["gv"], [[8, 9, 10]]))
        self.assertTrue(np.allclose(e["mb"],
                                    [[11, 12, 13]]))
        self.assertTrue(np.allclose(
            e["g0"].ravel(), [27.5550, -2.4169, -16.0849]))
        # documented fuse example keeps the geomagnetic
        # vector near [27.5550 -2.4168 -16.0849]
        self.assertTrue(np.allclose(
            e["g1"].ravel(), [27.5550, -2.4168, -16.0849],
            atol=1.0))
        self.assertAlmostEqual(e["o1"][0, 0], 0.9957,
                               delta=0.01)
        self.assertEqual(e["n28"][0, 0], 28)
        self.assertTrue(np.allclose(e["gv2"],
                                    [[23, 24, 25]]))
        self.assertTrue(np.allclose(e["mb2"],
                                    [[26, 27, 28]]))

    def test_d8_ins_sensor_seed_verified(self):
        e = env("ins=insSensor();s=ins.Seed;"
                "rs=ins.RandomStream;")
        self.assertEqual(e["s"][0, 0], 67)
        self.assertEqual(e["rs"], "Global stream")

    def test_invalid_inputs_error(self):
        for src in (
                "x=accelparams('MeasurementRange',-1);",
                "x=gyroparams('Resolution',-1);",
                "x=magparams('ConstantBias',[1 2]);",
                "x=accelparams('Bogus',1);",
                "imu=imuSensor('Accelerometer',"
                "gyroparams());",
                "filt=insEKF();predict(filt);",
                "filt=insEKF();correct(filt,99,0,1);",
                "filt=insEKF();correct(filt,5,0,-1);",
                "filt=insEKF();[r,c]=residual(filt,0,0,1);",
                "x=tunernoise(1);",
                "x=tunerconfig('insEKF');",
                "filt=insEKF();"
                "x=tunerconfig(filt,'StepForward',0.5);",
                "filt=insEKF();"
                "x=tunerconfig(filt,'MaxIterations',0);",
                "filt=insEKF();sd=timetable(seconds([0;1]),"
                "[0 0 9.81;0 0 9.81],"
                "'VariableNames',{'Bogus'});"
                "est=estimateStates(filt,sd,"
                "tunernoise(filt));",
                "filt=insEKF();"
                "est=estimateStates(filt,1,tunernoise(filt));",
                "x=isLocked(1);",
                "filt=insEKF();"
                "statecovparts(filt,'Bogus',1);",
        ):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_help_examples_run(self):
        for name in NEW:
            text = mr.BUILTIN_HELP[name]
            self.assertIn("مثال:", text, name)
            example = text.split("مثال:", 1)[1].strip()
            env(example)

    def test_predict_two_outputs_nonfusion(self):
        # Coordinator regression: the predict override must
        # keep the original (-1, 2) arity so non-fusion
        # models keep their second output (core test_mr
        # phase 114 died on this).
        e = env("mdl=fitcknn([0;1;8;9;10],[1;1;2;2;2],"
                "'NumNeighbors',3);"
                "[lab,sc]=predict(mdl,[2;9]);")
        self.assertTrue(np.allclose(e["lab"].ravel(),
                                    [1, 2]))
        self.assertEqual(e["sc"].shape, (2, 2))

    def test_d2_bare_constructors(self):
        e = env("filt=insEKF;n=numel(filt.State);")
        self.assertEqual(e["n"][0, 0], 13)

    @unittest.expectedFailure
    def test_d1_direct_call(self):
        e = env("imu=imuSensor();[a,g]=imu([0 0 0],"
                "[0 0 0]);")
        self.assertTrue(np.allclose(e["a"], [[0, 0, G]]))


if __name__ == "__main__":
    unittest.main()
