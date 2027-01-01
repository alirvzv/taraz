#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 545: D1-D8 robotics catalogue of step 542.

Contracts and examples from the official MathWorks pages
(see ext_compat545.py docstring). D1-D5 and D7 are
semi-closed with labelled remainders, D6 stays pinned
(bare constructor needs mr.py), D8 partially addressed
(addSubtree ReplaceBase; fext shape ambiguity labelled).
Twenty-seven new names and twenty-six overrides, all in
ext_compat545.py; mr.py untouched.

Documented anchors asserted: puma560 six bodies link2-link7
with base link1 and the published getTransform matrix at
q=[pi/2 0 0 0 -pi/4 0]; floating-joint PositionLimits
[NaN(4,2); repmat([-5 5],3,1)] and HomePosition
[1 0 0 0 0 0 0] and the floating-base configuration
[0.75 0.4330 0.4330 -0.25 -1.1 0.2 0.3]; addVisual box
example; collision primitives of the basic-model example;
showdetails one-body table; minimalist URDF (NumBodies 0,
BaseName L0). Seeded fuzz against independent references
lives in fuzz545_compat.py.
"""
import contextlib
import io
import math
import os
import tempfile
import unittest

import numpy as np

import mr

NEW = ("inverseKinematics generalizedInverseKinematics "
       "forwardDynamics inverseDynamics massMatrix "
       "gravityTorque velocityProduct externalForce "
       "checkCollision showdetails loadrobot importrobot "
       "constraintPositionTarget "
       "constraintOrientationTarget "
       "constraintCartesianBounds constraintAiming "
       "constraintJointBounds constraintPoseTarget "
       "addVisual addCollision clearCollision collisionBox "
       "collisionCylinder collisionSphere collisionCapsule "
       "collisionMesh writeAsFunction").split()
REJECTED = ("rigidBodyModel robotModelTree addRigidBody "
            "removeRigidBody getRigidBody replaceRigidBody "
            "homeJointConfiguration "
            "randomJointConfiguration "
            "computeGeometricJacobian bodyTransform "
            "setJointFixedTransform centreOfMass").split()

TWO_LINK = (
    "r=rigidBodyTree('DataFormat','row');"
    "b1=rigidBody('b1');"
    "b1.Joint=rigidBodyJoint('j1','revolute');"
    "b1.CenterOfMass=[0.5 0 0];addBody(r,b1,'base');"
    "b2=rigidBody('b2');"
    "j2=rigidBodyJoint('j2','revolute');"
    "setFixedTransform(j2,trvec2tform([1 0 0]));"
    "b2.Joint=j2;b2.CenterOfMass=[0.5 0 0];"
    "addBody(r,b2,'b1');r.Gravity=[0 0 -9.81];")


def env(src):
    return mr.run_source(src).env


class TestCompat545(unittest.TestCase):
    def test_exist_built_and_rejected(self):
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(NEW + REJECTED))
        e = env(src)
        vals = [e[f"a{i}"][0, 0]
                for i in range(len(NEW + REJECTED))]
        self.assertEqual(vals[:len(NEW)], [5] * len(NEW))
        self.assertEqual(vals[len(NEW):],
                         [0] * len(REJECTED))

    def test_d1_loadrobot_puma_anchor(self):
        e = env(
            "robot=loadrobot('puma560','DataFormat','row');"
            "n=robot.NumBodies;bn=robot.BaseName;"
            "names=robot.BodyNames;"
            "q=[pi/2 0 0 0 -pi/4 0];"
            "T=getTransform(robot,q,'link7');"
            "cfg=homeConfiguration(robot);")
        self.assertEqual(e["n"][0, 0], 6.0)
        self.assertEqual(e["bn"], "link1")
        self.assertEqual(
            [c for c in e["names"].data[0]],
            [f"link{i}" for i in range(2, 8)])
        self.assertTrue(np.allclose(e["T"], [
            [0.0, -1.0, 0.0, 0.1501],
            [0.7071, 0.0, 0.7071, 0.4521],
            [-0.7071, 0.0, 0.7071, 0.4318],
            [0.0, 0.0, 0.0, 1.0]], atol=5e-5))
        self.assertTrue(np.allclose(e["cfg"], np.zeros((1, 6))))

    def test_d1_ik_and_gik(self):
        e = env(
            TWO_LINK
            + "q=[0.3 -0.7];T=getTransform(r,q,'b2');"
            "ik=inverseKinematics('RigidBodyTree',r);"
            "algo=ik.SolverAlgorithm;"
            "[qs,info]=step(ik,'b2',T,"
            "[0.25 0.25 0.25 1 1 1],[0 0]);"
            "Ts=getTransform(r,qs,'b2');"
            "g=generalizedInverseKinematics("
            "'RigidBodyTree',r,'ConstraintInputs',"
            "{'position','joint'});nc=g.NumConstraints;"
            "c1=constraintPositionTarget('b2');"
            "c1.TargetPosition=[sqrt(2)/2 sqrt(2)/2 0];"
            "c2=constraintJointBounds('b2');"
            "c2.Bounds=[-1 1;-1 1];"
            "[qg,gin]=step(g,[0 0],c1,c2);"
            "Tg=getTransform(r,qg,'b2');")
        self.assertEqual(e["algo"], "BFGSGradientProjection")
        self.assertTrue(np.allclose(e["Ts"], e["T"],
                                    atol=1e-6))
        self.assertEqual(e["info"].data[0][0]["Status"],
                         "success")
        self.assertEqual(e["nc"][0, 0], 2.0)
        self.assertTrue(np.allclose(
            e["Tg"][:3, 3],
            [math.sqrt(2) / 2, math.sqrt(2) / 2, 0],
            atol=1e-5))
        self.assertEqual(e["gin"].data[0][0]["Status"],
                         "success")

    def test_d1_dynamics_analytic(self):
        e = env(
            "r=rigidBodyTree('DataFormat','row');"
            "b=rigidBody('b1');"
            "j=rigidBodyJoint('j1','revolute');"
            "j.JointAxis=[0 1 0];b.Joint=j;b.Mass=2;"
            "b.CenterOfMass=[0.5 0 0];"
            "b.Inertia=[0.1 0.7 0.1 0 0 0];"
            "addBody(r,b,'base');r.Gravity=[0 0 -9.81];"
            "M=massMatrix(r,0);g0=gravityTorque(r,0);"
            "g1=gravityTorque(r,pi/2);"
            "tau=inverseDynamics(r,0,0,1,[]);"
            "qdd=forwardDynamics(r,0,0,tau,[]);"
            "vp=velocityProduct(r,0.4,2);"
            "f=externalForce(r,'b1',[0 0 0.5 0 0 0.3]);"
            "tau2=inverseDynamics(r,0,[],[],f);")
        self.assertAlmostEqual(e["M"][0, 0], 0.7, places=12)
        self.assertAlmostEqual(e["g0"][0, 0], -9.81,
                               places=12)
        self.assertAlmostEqual(e["g1"][0, 0], 0.0,
                               places=12)
        self.assertAlmostEqual(e["tau"][0, 0], 0.7 - 9.81,
                               places=12)
        self.assertAlmostEqual(e["qdd"][0, 0], 1.0,
                               places=12)
        self.assertAlmostEqual(e["vp"][0, 0], 0.0,
                               places=12)
        self.assertEqual(e["f"].shape, (1, 6))
        self.assertTrue(np.allclose(
            e["f"], [[0, 0, 0.5, 0, 0, 0.3]]))
        # wrench moment about z does no work about the
        # y joint; force z at the origin neither
        self.assertAlmostEqual(e["tau2"][0, 0], -9.81,
                               places=12)

    def test_d1_showdetails_and_show(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            e = env(
                "r=rigidBodyTree();b=rigidBody('b1');"
                "b.Joint=rigidBodyJoint('jnt1','revolute');"
                "addBody(r,b,'base');showdetails(r);"
                "show(r);n=r.NumBodies;")
        text = out.getvalue()
        self.assertIn("Robot: (1 bodies)", text)
        self.assertIn("b1", text)
        self.assertIn("jnt1", text)
        self.assertIn("revolute", text)
        self.assertIn("base(0)", text)
        self.assertEqual(e["n"][0, 0], 1.0)

    def test_d1_importrobot_urdf(self):
        e = env(
            "robot=importrobot("
            "'<robot name=\"r\"><link name=\"L0\"/>"
            "</robot>');n=robot.NumBodies;"
            "bn=robot.BaseName;df=robot.DataFormat;")
        self.assertEqual(e["n"][0, 0], 0.0)
        self.assertEqual(e["bn"], "L0")
        self.assertEqual(e["df"], "struct")
        urdf = (
            '<robot name="arm">'
            '<link name="base_link"/>'
            '<link name="link1"><inertial>'
            '<origin xyz="0.5 0 0"/>'
            '<mass value="2"/>'
            '<inertia ixx="0.1" ixy="0" ixz="0" '
            'iyy="0.2" iyz="0" izz="0.1"/></inertial>'
            '<collision><origin xyz="0.5 0 0"/>'
            '<geometry><sphere radius="0.1"/></geometry>'
            '</collision></link>'
            '<joint name="j1" type="revolute">'
            '<parent link="base_link"/>'
            '<child link="link1"/>'
            '<origin xyz="0 0 1" rpy="0 0 0"/>'
            '<axis xyz="0 1 0"/>'
            '<limit lower="-1.5" upper="1.5"/>'
            '</joint></robot>')
        e = env(
            "robot=importrobot('" + urdf + "',"
            "'DataFormat','row');"
            "n=robot.NumBodies;b=getBody(robot,'link1');"
            "m=b.Mass;iy=b.Inertia(2);nc=numel(b.Collisions);"
            "lim=b.Joint.PositionLimits;"
            "T=getTransform(robot,0,'link1');")
        self.assertEqual(e["n"][0, 0], 1.0)
        self.assertEqual(e["m"][0, 0], 2.0)
        # URDF inertia about COM -> body origin:
        # 0.2 + 2*0.5^2 = 0.7
        self.assertAlmostEqual(e["iy"][0, 0], 0.7,
                               places=12)
        self.assertEqual(e["nc"][0, 0], 1.0)
        self.assertTrue(np.allclose(e["lim"], [[-1.5, 1.5]]))
        self.assertAlmostEqual(e["T"][2, 3], 1.0, places=12)

    def test_d2_floating_joint(self):
        e = env(
            "j=rigidBodyJoint('j1','floating');"
            "t=j.Type;lim=j.PositionLimits;"
            "home=j.HomePosition;"
            "r=rigidBodyTree('DataFormat','row');"
            "b=rigidBody('floatingBase');b.Joint=j;"
            "addBody(r,b,'base');"
            "q=[0.75 0.4330127 0.4330127 -0.25 "
            "-1.1 0.2 0.3];"
            "T=getTransform(r,q,'floatingBase');"
            "J=geometricJacobian(r,q,'floatingBase');"
            "cfg=homeConfiguration(r);")
        self.assertEqual(e["t"], "floating")
        self.assertTrue(np.all(np.isnan(e["lim"][:4])))
        self.assertTrue(np.allclose(
            e["lim"][4:], [[-5, 5]] * 3))
        self.assertTrue(np.allclose(
            e["home"], [[1, 0, 0, 0, 0, 0, 0]]))
        self.assertTrue(np.allclose(
            e["T"][:3, 3], [-1.1, 0.2, 0.3], atol=1e-12))
        self.assertEqual(e["J"].shape, (6, 6))
        self.assertTrue(np.allclose(
            e["cfg"], [[1, 0, 0, 0, 0, 0, 0]]))
        with self.assertRaises(Exception):
            env("r=rigidBodyTree('DataFormat','row');"
                "b=rigidBody('fb');"
                "b.Joint=rigidBodyJoint('j1','floating');"
                "addBody(r,b,'base');"
                "ik=inverseKinematics('RigidBodyTree',r);"
                "[q,i]=step(ik,'fb',eye(4),ones(1,6),"
                "homeConfiguration(r));")

    def test_d3_jacobian_reference_frame(self):
        e = env(
            TWO_LINK
            + "q=[0.4 -0.9];"
            "J=geometricJacobian(r,q,'b2');"
            "Jb=geometricJacobian(r,q,'b2','base');"
            "Jr=geometricJacobian(r,q,'b2','b1');"
            "T1=getTransform(r,q,'b1');")
        self.assertTrue(np.allclose(e["J"], e["Jb"]))
        rot = e["T1"][:3, :3]
        expect = np.vstack([rot.T @ e["J"][:3],
                            rot.T @ e["J"][3:]])
        self.assertTrue(np.allclose(e["Jr"], expect,
                                    atol=1e-12))

    def test_d4_visual_collision(self):
        e = env(
            "body1=rigidBody('Link1');"
            "boxdims=[0.1,0.1,0.1];"
            "addVisual(body1,'Box',boxdims,"
            "trvec2tform([0,0,-0.2]),"
            "FaceColor=[1 0 0],FaceAlpha=0.5);"
            "addVisual(body1,'Box',boxdims,"
            "trvec2tform([0,0,0.2]),"
            "FaceColor=[0 1 0],FaceAlpha=0.2);"
            "nv=numel(body1.Visuals);"
            "v1=body1.Visuals{1};fc=v1.FaceColor;"
            "fa=v1.FaceAlpha;pz=v1.Pose(3,4);"
            "cyl=collisionCylinder(0.05,0.04);"
            "cyl.Pose=trvec2tform([0 0 0.02]);"
            "box=collisionBox(0.01,0.02,0.15);"
            "box.Pose=trvec2tform([0 0 0.075]);"
            "sph=collisionSphere(0.025);"
            "addCollision(body1,cyl);"
            "addCollision(body1,box);"
            "addCollision(body1,sph);"
            "nc=numel(body1.Collisions);"
            "clearCollision(body1);"
            "nc2=numel(body1.Collisions);")
        self.assertEqual(e["nv"][0, 0], 2.0)
        self.assertTrue(np.allclose(e["fc"], [[1, 0, 0]]))
        self.assertEqual(e["fa"][0, 0], 0.5)
        self.assertAlmostEqual(e["pz"][0, 0], -0.2,
                               places=12)
        self.assertEqual(e["nc"][0, 0], 3.0)
        self.assertEqual(e["nc2"][0, 0], 0.0)

    def test_d4_check_collision(self):
        e = env(
            "r=rigidBodyTree('DataFormat','row');"
            "b1=rigidBody('b1');"
            "b1.Joint=rigidBodyJoint('j1','revolute');"
            "addBody(r,b1,'base');"
            "b3=rigidBody('b3');"
            "j3=rigidBodyJoint('j3','fixed');"
            "setFixedTransform(j3,trvec2tform([1 0 0]));"
            "b3.Joint=j3;addBody(r,b3,'base');"
            "addCollision(getBody(r,'b1'),"
            "collisionSphere(0.1));"
            "addCollision(getBody(r,'b3'),"
            "collisionSphere(0.1));"
            "[hit,sep,wit]=checkCollision(r,0,"
            "'Exhaustive','on');"
            "w=collisionSphere(0.1);"
            "w.Pose=trvec2tform([0.15 0 0]);"
            "[hit2,sep2,wit2]=checkCollision(r,0,{w});")
        self.assertEqual(e["hit"][0, 0], 0.0)
        self.assertAlmostEqual(e["sep"][0, 1], 0.8,
                               places=9)
        self.assertTrue(np.allclose(
            e["wit"][:3, 2:4],
            [[0.1, 0.9], [0, 0], [0, 0]], atol=1e-9))
        self.assertTrue(np.allclose(e["hit2"], [[0, 1]]))
        self.assertTrue(np.isnan(e["sep2"][0, 3]))

    def test_d5_copy_and_write_as_function(self):
        e = env(
            TWO_LINK
            + "r2=copy(r);"
            "addBody(r2,rigidBody('bx'),'b2');"
            "n1=r.NumBodies;n2=r2.NumBodies;"
            "b=getBody(r,'b1');bc=copy(b);bc.Mass=99;"
            "m=getBody(r,'b1').Mass;")
        self.assertEqual(e["n1"][0, 0], 2.0)
        self.assertEqual(e["n2"][0, 0], 3.0)
        self.assertEqual(e["m"][0, 0], 1.0)
        with tempfile.TemporaryDirectory() as td:
            env(TWO_LINK
                + f"writeAsFunction(r,'{td}/myRobot545');")
            self.assertTrue(os.path.isfile(
                os.path.join(td, "myRobot545.m")))
            cwd = os.getcwd()
            try:
                os.chdir(td)
                e = env("r=myRobot545('row');"
                        "n=r.NumBodies;"
                        "q=homeConfiguration(r);"
                        "T=getTransform(r,[0 0],'b2');")
            finally:
                os.chdir(cwd)
        self.assertEqual(e["n"][0, 0], 2.0)
        self.assertTrue(np.allclose(e["q"], [[0, 0]]))
        self.assertAlmostEqual(e["T"][0, 3], 1.0, places=12)

    def test_d6_bare_constructors(self):
        e = env("robot=rigidBodyTree;n=robot.NumBodies;")
        self.assertEqual(e["n"][0, 0], 0.0)

    def test_d7_object_semantics(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            e = env(
                "r=rigidBodyTree();r2=r;b=rigidBody('b1');"
                "b.Joint=rigidBodyJoint('j1','revolute');"
                "addBody(r2,b,'base');n=r.NumBodies;"
                "c=class(r);cb=class(b);"
                "ia=isa(r,'rigidBodyTree');"
                "io=isobject(r);fn=fieldnames(r);"
                "pr=properties(r);disp(r);"
                "r.BaseName='root';showdetails(r);"
                "bn=r.Base.Name;frames=r.FrameNames;"
                "bb=getBody(r,'b1');pf=bb.ParentFrame;"
                "pn=bb.Parent.Name;")
        self.assertEqual(e["n"][0, 0], 1.0)
        self.assertEqual(e["c"], "rigidBodyTree")
        self.assertEqual(e["cb"], "rigidBody")
        self.assertEqual(e["ia"][0, 0], 1.0)
        self.assertEqual(e["io"][0, 0], 1.0)
        names = [row[0] for row in e["fn"].data]
        self.assertIn("NumBodies", names)
        self.assertIn("FrameNames", names)
        self.assertNotIn("Bodies542", names)
        self.assertEqual(
            [row[0] for row in e["pr"].data], names)
        self.assertIn("rigidBodyTree with properties:",
                      out.getvalue())
        self.assertEqual(e["bn"], "root")
        self.assertEqual(
            [c for c in e["frames"].data[0]],
            ["root", "b1"])
        self.assertEqual(e["pf"], "root")
        self.assertEqual(e["pn"], "root")

    def test_d8_add_subtree_replace_base(self):
        e = env(
            "sub=rigidBodyTree('DataFormat','row');"
            "sub.BaseName='subBase';"
            "sb=rigidBody('sb1');"
            "sb.Joint=rigidBodyJoint('sj1','revolute');"
            "addBody(sub,sb,'subBase');"
            "r=rigidBodyTree('DataFormat','row');"
            "fb=rigidBody('floatingBase');"
            "fb.Joint=rigidBodyJoint('j1','floating');"
            "addBody(r,fb,'base');r.BaseName='world';"
            "addSubtree(r,'floatingBase',sub,"
            "'ReplaceBase',false);"
            "n=r.NumBodies;names=r.BodyNames;"
            "q=homeConfiguration(r);")
        self.assertEqual(e["n"][0, 0], 3.0)
        self.assertEqual(
            [c for c in e["names"].data[0]],
            ["floatingBase", "subBase", "sb1"])
        self.assertEqual(e["q"].shape, (1, 8))

    def test_invalid_inputs_error(self):
        bad = [
            "r=loadrobot('kukaIiwa14');",
            "r=loadrobot('nosuchrobot');",
            "r=importrobot('<sdf version=\"1.6\"></sdf>');",
            "c=collisionBox(-1,1,1);",
            "c=collisionSphere(0);",
            "b=rigidBody('b1');addCollision(b,'cone',[1 1]);",
            "r=rigidBodyTree();M=massMatrix(r,[]);",
            "r=rigidBodyTree('DataFormat','row');"
            "f=externalForce(r,'nope',[0 0 0 0 0 0]);",
            "ik=inverseKinematics('SolverAlgorithm','X');",
            "g=generalizedInverseKinematics("
            "'ConstraintInputs',{'distance'});",
            "r=rigidBodyTree('DataFormat','row');"
            "[h,s,w]=checkCollision(r,0,"
            "'SkippedSelfCollisions','all');",
            "j=rigidBodyJoint('j','floatingg');",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_existing_surfaces_unchanged(self):
        e = env(
            "c1=class(1);c2=class('x');"
            "ia=isa(1,'double');io=isobject(1);"
            "s=struct('a',1);fn=fieldnames(s);"
                        "pp=controllerPurePursuit();"
            "pp.Waypoints=[0 0;1 1];"
            "[v,k]=step(pp,[0 0 0]);"
            "m=binaryOccupancyMap(10,10);cm=class(m);"
            "m2=copy(m);cm2=class(m2);")
        self.assertEqual(e["c1"], "double")
        self.assertEqual(e["ia"][0, 0], 1.0)
        self.assertEqual(e["io"][0, 0], 0.0)
        self.assertEqual(e["fn"].data[0][0], "a")
        self.assertEqual(e["cm2"], "binaryOccupancyMap")
        self.assertGreater(e["v"][0, 0], 0.0)
        self.assertEqual(e["cm"], "binaryOccupancyMap")


if __name__ == "__main__":
    unittest.main()
