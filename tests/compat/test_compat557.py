#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 557: D1-D8 UAV Toolbox catalogue of
step 554.

Contracts read from the official MathWorks pages (see
ext_compat557.py docstring). D1, D3, D4, D5, D6, D7
semi-closed with labelled remainders; D2 (bare
constructor) and the direct-call half of D1 stay pinned
because both need mr.py; D8 partially addressed
(TransitionRadius 10, UAVType fixed-wing, StartFrom
first, trajectory SampleRate 100 / ReferenceFrame NED,
Gravity 9.8 verified; scenario/platform/lidar defaults
stay labelled, not guessed). Twenty-five new names and
twenty-one overrides, all in ext_compat557.py; mr.py
untouched.

Documented anchors asserted: waypoint-follower example
lookahead [0 6 -5] with course pi/2 via step;
multirotor derivative example rows; uavMission example
(LocalENU, home [0 0 0], InitialYaw 0, Speed 5,
NumMissionItems 0) and its takeoff/waypoint/land items;
parser example values; addMesh custom geometry;
geofence permission semantics.
"""
import math
import unittest

import numpy as np

import mr

NEW = ("uavMission addTakeoff addWaypoint addLand "
       "addChangeSpeed addLoiter addHover "
       "waypointTrajectory polynomialTrajectory "
       "lookupPose multirotorMissionParser "
       "fixedwingMissionParser parse "
       "multirotorFlightTrajectory "
       "fixedwingFlightTrajectory uavWindTurbulence "
       "updateSensors show3D addGeoFence checkPermission "
       "updateMesh terrainHeight windAngularRate "
       "removeWind windDetails").split()
REJECTED = ("uavCamera uavGPS quadrotorModel "
            "droneScenario uavPathFollower windModel "
            "gustModel addCustomTerrain").split()


def env(src):
    return mr.run_source(src).env


class TestCompat557(unittest.TestCase):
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
            "wf=uavWaypointFollower('UAVType','multirotor',"
            "'TransitionRadius',1,'Waypoints',"
            "[0 0 -5; 0 20 -5; 20 20 -5]);"
            "[p,c,y,flag,cte,st,idx]=step(wf,"
            "[0 0 -5 pi/2],6);lk=isLocked(wf);"
            "reset(wf);release(wf);lk2=isLocked(wf);"
            "[p2,c2]=step(wf,[0 0 -5 pi/2],6);")
        self.assertTrue(np.allclose(e["p"], [[0, 6, -5]]))
        self.assertAlmostEqual(e["c"][0, 0], math.pi / 2)
        self.assertAlmostEqual(e["y"][0, 0], math.pi / 2)
        self.assertEqual(e["flag"][0, 0], 0)
        self.assertTrue(np.allclose(e["idx"], [[1], [2]]))
        self.assertTrue(bool(e["lk"][0, 0]))
        self.assertFalse(bool(e["lk2"][0, 0]))
        self.assertTrue(np.allclose(e["p2"], [[0, 6, -5]]))

    def test_d3_derivative_read_move_class(self):
        e = env(
            "model=multirotor();s=state(model);"
            "s(1:3)=[3;2;1];u=control(model);"
            "u.Roll=pi/12;u.Thrust=1;ev=environment(model);"
            "sd=derivative(model,s,u,ev);"
            "fw=fixedwing();sf=state(fw);sf(4)=5;"
            "uf=control(fw);uf.RollAngle=pi/12;"
            "uf.AirSpeed=5;ef=environment(fw);"
            "sdf=derivative(fw,sf,uf,ef);"
            "scene=uavScenario('ReferenceLocation',"
            "[75 -46 0]);"
            "plat=uavPlatform('UAV',scene,"
            "'InitialPosition',[1 2 3]);"
            "[m,lla]=read(plat);"
            "move(plat,[4 5 6 0 0 0 0 0 0 1 0 0 0 0 0 0]);"
            "[m2,lla2]=read(plat);c=class(scene);"
            "cp=class(plat);")
        self.assertAlmostEqual(e["sd"][5, 0], 9.8, places=12)
        self.assertAlmostEqual(
            e["sd"][9, 0], 3402.97 * math.pi / 12, places=9)
        self.assertAlmostEqual(e["sd"][12, 0], 3900.0,
                               places=9)
        self.assertAlmostEqual(e["sdf"][0, 0], 5.0)
        self.assertTrue(np.allclose(
            e["m"].ravel()[:3], [1, 2, 3]))
        self.assertTrue(np.allclose(
            e["m"].ravel()[9:13], [1, 0, 0, 0]))
        self.assertAlmostEqual(e["lla"][0, 2], 3.0)
        self.assertTrue(np.allclose(
            e["m2"].ravel()[:3], [4, 5, 6]))
        self.assertEqual(e["c"], "uavScenario")
        self.assertEqual(e["cp"], "uavPlatform")

    def test_d4_mission_and_parsers(self):
        e = env(
            "m=uavMission('Frame','LocalENU',"
            "'HomeLocation',[0 0 0],'Speed',5);"
            "n0=m.NumMissionItems;fr=m.Frame;"
            "iy=m.InitialYaw;"
            "addTakeoff(m,20,'Pitch',15,'Yaw',0);"
            "addWaypoint(m,[10 0 30]);"
            "addChangeSpeed(m,20);"
            "addWaypoint(m,[20 0 40]);"
            "addChangeSpeed(m,5);"
            "addWaypoint(m,[30 0 50]);"
            "addLoiter(m,[40 0 60],10,20);"
            "addHover(m,[50 0 70],10,20);"
            "addLand(m,[70 0 0],'Yaw',0);"
            "n=m.NumMissionItems;"
            "parser=multirotorMissionParser("
            "'TransitionRadius',2,'TakeoffSpeed',2);"
            "traj=parse(parser,m);w=traj.Waypoints;"
            "toa=traj.TimesOfArrival;ct=class(traj);"
            "fparser=fixedwingMissionParser("
            "'TransitionRadius',15,'TakeoffPitch',10);"
            "ftraj=parse(fparser,m);fc=class(ftraj);"
            "fw=ftraj.Waypoints;")
        self.assertEqual(e["n0"][0, 0], 0)
        self.assertEqual(e["fr"], "LocalENU")
        self.assertEqual(e["iy"][0, 0], 0)
        self.assertEqual(e["n"][0, 0], 9)
        self.assertEqual(e["ct"],
                         "multirotorFlightTrajectory")
        self.assertEqual(e["fc"],
                         "fixedwingFlightTrajectory")
        # ENU takeoff altitude 20 -> NED z -20 (row 2)
        self.assertAlmostEqual(e["w"][1, 2], -20.0)
        # ENU waypoint [10 0 30] -> NED [0 10 -30]
        self.assertTrue(np.allclose(e["w"][2],
                                    [0, 10, -30]))
        self.assertTrue(np.all(np.diff(
            e["toa"].ravel()) > 0))
        self.assertTrue(np.allclose(e["fw"], e["w"]))

    def test_d4_trajectories_and_platform(self):
        e = env(
            "traj=waypointTrajectory([0 0 0; 10 0 0],"
            "[0; 2],'ReferenceFrame','ENU');"
            "sr=traj.SampleRate;rf=traj.ReferenceFrame;"
            "[p,o,v,a,w]=lookupPose(traj,[0; 1; 2; 3]);"
            "scene=uavScenario('UpdateRate',2,"
            "'StopTime',10);"
            "plat=uavPlatform('UAV',scene,"
            "'Trajectory',traj);setup(scene);"
            "advance(scene);advance(scene);"
            "[m,lla]=read(plat);"
            "pp=struct('form','pp','breaks',[0 1],"
            "'coefs',[0 0 0 0; 0 0 10 0; 0 0 0 0],"
            "'pieces',1,'order',4,'dim',3);"
            "ptraj=polynomialTrajectory(pp);"
            "[pp2,po,pv]=lookupPose(ptraj,0.5);")
        self.assertEqual(e["sr"][0, 0], 100)
        self.assertEqual(e["rf"], "ENU")
        self.assertTrue(np.allclose(
            e["p"][:3], [[0, 0, 0], [5, 0, 0],
                         [10, 0, 0]]))
        self.assertTrue(np.all(np.isnan(e["p"][3])))
        self.assertTrue(np.allclose(
            e["m"].ravel()[:3], [5, 0, 0]))
        self.assertAlmostEqual(e["pp2"][0, 1], 5.0)

    def test_d5_custom_mesh_and_turbulence(self):
        e = env(
            "scene=uavScenario('UpdateRate',10,"
            "'StopTime',10);"
            "verts=[5 -5 0; 5 5 0; 5 5 10; 5 -5 10];"
            "faces=[1 2 3; 1 3 4];"
            "addMesh(scene,'custom',{verts,faces},[1 0 0]);"
            "plat=uavPlatform('UAV',scene,"
            "'InitialPosition',[0 0 5]);"
            "lidar=uavSensor('Lidar',plat,"
            "uavLidarPointCloudGenerator('MaxRange',50,"
            "'AzimuthLimits',[-30 30],"
            "'AzimuthResolution',5,"
            "'ElevationLimits',[0 0],"
            "'ElevationResolution',1,'HasNoise',false));"
            "setup(scene);updateSensors(scene);"
            "[u,t,pts]=read(lidar);nm=numel(scene.Meshes);"
            "w=uavWindTurbulence('WindSpeed',5,"
            "'WindDirection',90,"
            "'BandLimitedNoiseSampleTime',0.1);"
            "addWind(plat,w);wv=windVelocity(plat);"
            "wr=windAngularRate(plat);")
        self.assertEqual(e["nm"][0, 0], 1)
        # wall x=5: every ray hits, x coordinate 5
        self.assertEqual(e["pts"].shape, (13, 3))
        self.assertTrue(np.allclose(e["pts"][:, 0], 5.0))
        self.assertTrue(bool(e["u"][0, 0]))
        # mean wind east 5 plus bounded filtered noise
        self.assertAlmostEqual(e["wv"][0, 0], 5.0, delta=1.0)
        self.assertEqual(e["wr"].shape, (1, 3))

    def test_d6_alias_class_copy(self):
        e = env(
            "scene=uavScenario('UpdateRate',10,"
            "'StopTime',10);g=scene;setup(g);advance(g);"
            "t=scene.CurrentTime;c=class(scene);"
            "ia=isa(scene,'uavScenario');"
            "io=isobject(scene);fn=fieldnames(scene);"
            "pr=properties(scene);"
            "plat=uavPlatform('UAV',scene);"
            "sc2=copy(scene);advance(scene);"
            "t2=sc2.CurrentTime;")
        self.assertAlmostEqual(e["t"][0, 0], 0.1)
        self.assertEqual(e["c"], "uavScenario")
        self.assertEqual(e["ia"][0, 0], 1)
        self.assertEqual(e["io"][0, 0], 1)
        names = [r[0] for r in e["fn"].data]
        self.assertIn("UpdateRate", names)
        self.assertNotIn("UAVClass554", names)
        self.assertAlmostEqual(e["t2"][0, 0], 0.1)

    def test_d7_sensors_geofence_mesh_terrain(self):
        e = env(
            "scene=uavScenario('UpdateRate',2,"
            "'StopTime',10);"
            "addMesh(scene,'polygon',"
            "{[-10 -10; 10 -10; 10 10; -10 10],[0 5]},"
            "[0 1 0]);"
            "plat=uavPlatform('UAV',scene,"
            "'InitialPosition',[0 0 10]);"
            "lidar=uavSensor('Lidar',plat,"
            "uavLidarPointCloudGenerator('UpdateRate',2,"
            "'AzimuthLimits',[0 0],'ElevationLimits',[0 0],"
            "'MaxRange',50,'HasNoise',false));"
            "setup(scene);advance(scene);"
            "updateSensors(scene);[u,t,pts]=read(lidar);"
            "[ax,frames]=show3D(scene);np=ax.NumPlatforms;"
            "addGeoFence(plat,'polygon',"
            "{[-10 -10; 10 -10; 10 10; -10 10],[0 50]},"
            "false);"
            "a=checkPermission(plat,[0 0 10]);"
            "b=checkPermission(plat,[20 0 10]);"
            "updateMesh(plat,'quadrotor',{1.5},[1 0 0],"
            "[0 0 0],[1 0 0 0]);mc=plat.MeshColor;"
            "h=terrainHeight(scene,0,0);"
            "h2=terrainHeight(scene,100,100);"
            "w=uavWindSteady('Velocity',[1 2 0]);"
            "addWind(plat,w);d=windDetails(plat);"
            "nd=numel(d);removeWind(plat,w);"
            "wv=windVelocity(plat);"
            "wr=windAngularRate(plat);")
        self.assertTrue(bool(e["u"][0, 0]))
        self.assertAlmostEqual(e["t"][0, 0], 0.5)
        self.assertEqual(e["np"][0, 0], 1)
        self.assertFalse(bool(e["a"][0, 0]))
        self.assertTrue(bool(e["b"][0, 0]))
        self.assertTrue(np.allclose(e["mc"], [[1, 0, 0]]))
        self.assertAlmostEqual(e["h"][0, 0], 5.0)
        self.assertAlmostEqual(e["h2"][0, 0], 0.0)
        self.assertEqual(e["nd"][0, 0], 1)
        self.assertTrue(np.allclose(e["wv"], [[0, 0, 0]]))
        self.assertTrue(np.allclose(e["wr"], [[0, 0, 0]]))

    def test_invalid_inputs_error(self):
        bad = [
            "m=uavMission('Frame','Bogus');",
            "m=uavMission('Speed',-1);",
            "m=uavMission();addWaypoint(m,[1 2]);",
            "m=uavMission();addTakeoff(m,20,'Pitch',-1);",
            "t=waypointTrajectory([0 0 0],[0]);",
            "t=waypointTrajectory([0 0 0; 1 0 0],[1; 0]);",
            "t=polynomialTrajectory(1);",
            "p=multirotorMissionParser("
            "'TransitionRadius',-1);",
            "x=parse(1,2);",
            "w=uavWindTurbulence('WindSpeed',-1);",
            "x=updateSensors(1);",
            "x=show3D(1);",
            "s=uavScenario();p=uavPlatform('U',s);"
            "addGeoFence(p,'polygon',{[0 0; 1 0],[0 1]},"
            "true);",
            "s=uavScenario();p=uavPlatform('U',s);"
            "updateMesh(p,'quadrotor',{-1},[0 0 0]);",
            "s=uavScenario();h=terrainHeight(s,[0 1],0);",
            "s=uavScenario();p=uavPlatform('U',s);"
            "removeWind(p,uavWindSteady());",
            "s=uavScenario();addMesh(s,'custom',"
            "{[0 0 0; 1 0 0; 0 1 0],[1 2 9]},[1 0 0]);",
            "s=uavScenario();p=uavPlatform('U',s,"
            "'Trajectory',1);",
            "t=waypointTrajectory([0 0 0; 1 0 0],[0; 1]);"
            "[p,o]=lookupPose(t,-1);",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_help_examples_run(self):
        for name in NEW:
            text = mr.BUILTIN_HELP[name]
            self.assertIn("مثال:", text, name)
            example = text.split("مثال:", 1)[1].strip()
            env(example)

    def test_d2_bare_constructors(self):
        e = env("scene=uavScenario;t=scene.CurrentTime;")
        self.assertEqual(e["t"][0, 0], 0)

    @unittest.expectedFailure
    def test_d1_direct_call(self):
        e = env("wf=uavWaypointFollower('Waypoints',"
                "[0 0 -5; 0 20 -5]);"
                "[p,c]=wf([0 0 -5 0],6);")
        self.assertTrue(np.allclose(e["p"], [[0, 6, -5]]))

    @unittest.expectedFailure
    def test_d5_terrain_external_data(self):
        e = env("scene=uavScenario();"
                "addMesh(scene,'terrain',"
                "{'gmted2010',[-100 100],[-100 100]},"
                "[0.3 0.6 0.2]);nm=numel(scene.Meshes);")
        self.assertEqual(e["nm"][0, 0], 1)


if __name__ == "__main__":
    unittest.main()
