#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 542 Robotics System Toolbox core (Lane 2).

The rigid-body-tree core was absent: rigidBodyTree,
rigidBody, rigidBodyJoint, addBody, getBody, replaceJoint,
replaceBody, removeBody, subtree, addSubtree,
setFixedTransform, homeConfiguration, randomConfiguration,
getTransform, geometricJacobian and centerOfMass (none a
builtin at lane start, 4,162 builtins, +16 from this lane;
registration is the automatic ext_*.py glob, mr.py
untouched, and the existing ``copy`` is not overridden).
Contracts read from the official MathWorks pages:
rigidBodyTree BaseName 'base', Gravity [0 0 0], DataFormat
'struct' with MaxNumBodies/DataFormat name-value pairs;
rigidBody(name) fixed joint by default, Mass 1,
CenterOfMass [0 0 0], Inertia [1 1 1 0 0 0];
rigidBodyJoint(jname[,jtype]) with fixed/revolute/
prismatic, PositionLimits [NaN NaN]/[-pi pi]/[-0.5 0.5],
HomePosition 0, JointAxis [0 0 1] for moving joints;
setFixedTransform tform form sets JointToParentTransform,
'dh' [a alpha d theta] sets ChildToJointTransform (theta
ignored for revolute, d for prismatic), 'mdh' sets
JointToParentTransform; homeConfiguration is the ordered
HomePosition list of the nonfixed joints (struct array of
JointName/JointPosition or row/column vector);
randomConfiguration stays inside PositionLimits;
getTransform converts body-frame points to the base frame
(or source to target); geometricJacobian is 6-by-n
[omega; v] relative to the base; centerOfMass needs row or
column DataFormat and returns [x y z] plus a 3-by-n
Jacobian; removeBody/subtree return a subtree whose
BaseName is the parent name; addSubtree does not add the
subtree base.  Documented anchors asserted verbatim: the
b1 revolute example, the six-body Puma DH build (transform
at q = [pi/2 0 0 0 -pi/4 0] against the published
matrix), the 1x6 home-configuration struct, the
replaceJoint('prismatic') fixed-joint example, and the
removeBody subtree BodyNames/BaseName pattern.  Seeded
fuzz (three seeds) against independent references written
separately here (SciPy Rotation forward kinematics and
finite-difference Jacobians): all elements tied to the new
names, so mismatches go from the element count (absence)
to 0.  Twelve undocumented candidate names were rejected.
Deviations D1-D8 are catalogued in fuzz542-fa.md; D1-D7
pinned as expectedFailure, D8 honest without a pin.
Step 1521 lifted the last pin (D6 bare constructor now
works: unexpected success verified), so no pin remains.
"""
import math
import unittest

import numpy as np
from scipy.spatial.transform import Rotation

import mr

NAMES = ("rigidBodyTree rigidBody rigidBodyJoint addBody "
         "getBody replaceJoint replaceBody removeBody "
         "subtree addSubtree setFixedTransform "
         "homeConfiguration randomConfiguration "
         "getTransform geometricJacobian "
         "centerOfMass").split()
REJECTED = ("rigidBodyModel robotModelTree addRigidBody "
            "removeRigidBody getRigidBody replaceRigidBody "
            "homeJointConfiguration "
            "randomJointConfiguration "
            "computeGeometricJacobian bodyTransform "
            "setJointFixedTransform centreOfMass").split()


def env(src):
    return mr.run_source(src).env


def lit(x):
    x = np.atleast_2d(np.asarray(x, dtype=float))
    return "[" + ";".join(
        " ".join(repr(float(v)) for v in row)
        for row in x) + "]"


# ---- independent reference (SciPy Rotation, finite diff) ----
def ref_motion(jtype, axis, q):
    t = np.eye(4)
    if jtype == "revolute":
        t[:3, :3] = Rotation.from_rotvec(axis * q).as_matrix()
    elif jtype == "prismatic":
        t[:3, 3] = axis * q
    return t


def ref_dh(a, alpha, d, theta):
    ct, st = math.cos(theta), math.sin(theta)
    ca, sa = math.cos(alpha), math.sin(alpha)
    return np.array([
        [ct, -st * ca, st * sa, a * ct],
        [st, ct * ca, -ct * sa, a * st],
        [0.0, sa, ca, d],
        [0.0, 0.0, 0.0, 1.0]])


def ref_fk(bodies, q):
    """bodies: list of dicts; q: nonfixed positions."""
    qmap = {}
    k = 0
    for i, b in enumerate(bodies):
        if b["type"] != "fixed":
            qmap[i] = q[k]
            k += 1
    transforms = []
    for i, b in enumerate(bodies):
        t_parent = transforms[b["parent"]] \
            if b["parent"] >= 0 else np.eye(4)
        if b["form"] == "dh":
            a, alpha, d, theta = b["dh"]
            if b["type"] == "revolute":
                theta = qmap[i]
                fixed = ref_dh(a, alpha, d, 0.0)
                t = t_parent @ ref_motion(
                    "revolute", np.array([0.0, 0.0, 1.0]),
                    theta) @ fixed
            elif b["type"] == "prismatic":
                fixed = ref_dh(a, alpha, 0.0, theta)
                t = t_parent @ ref_motion(
                    "prismatic", np.array([0.0, 0.0, 1.0]),
                    qmap[i]) @ fixed
            else:
                t = t_parent @ ref_dh(a, alpha, d, theta)
        else:
            t = t_parent @ b["j2p"] @ ref_motion(
                b["type"], b["axis"], qmap.get(i, 0.0))
        transforms.append(t)
    return transforms


def ref_com(bodies, q):
    transforms = ref_fk(bodies, q)
    total = sum(b["mass"] for b in bodies)
    com = sum(b["mass"] * (transforms[i]
                           @ np.append(b["com"], 1.0))[:3]
              for i, b in enumerate(bodies)) / total
    return com


def ref_jacobians(bodies, q, ee):
    h = 1e-6
    jac = np.zeros((6, len(q)))
    com_jac = np.zeros((3, len(q)))
    t0 = ref_fk(bodies, q)[ee]
    for j in range(len(q)):
        qp = np.array(q, dtype=float)
        qm = np.array(q, dtype=float)
        qp[j] += h
        qm[j] -= h
        tp = ref_fk(bodies, qp)[ee]
        tm = ref_fk(bodies, qm)[ee]
        jac[3:, j] = (tp[:3, 3] - tm[:3, 3]) / (2 * h)
        dr = (tp[:3, :3] - tm[:3, :3]) / (2 * h)
        omega_hat = dr @ t0[:3, :3].T
        jac[:3, j] = [omega_hat[2, 1], omega_hat[0, 2],
                      omega_hat[1, 0]]
        com_jac[:, j] = (ref_com(bodies, qp)
                         - ref_com(bodies, qm)) / (2 * h)
    return jac, com_jac


PUMA_SRC = (
    "dhparams=[0 pi/2 0 0;0.4318 0 0 0;"
    "0.0203 -pi/2 0.15005 0;0 pi/2 0.4318 0;"
    "0 -pi/2 0 0;0 0 0 0];"
    "robot=rigidBodyTree();"
    "for i=1:6;"
    "b=rigidBody(['body' num2str(i)]);"
    "j=rigidBodyJoint(['jnt' num2str(i)],'revolute');"
    "setFixedTransform(j,dhparams(i,:),'dh');"
    "b.Joint=j;"
    "if i==1;addBody(robot,b,'base');"
    "else;addBody(robot,b,['body' num2str(i-1)]);end;"
    "end;")


class TestRobotics542(unittest.TestCase):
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
            # official b1 example
            "rbtree=rigidBodyTree();"
            "body1=rigidBody('b1');"
            "jnt1=rigidBodyJoint('jnt1','revolute');"
            "body1.Joint=jnt1;"
            "basename=rbtree.BaseName;"
            "addBody(rbtree,body1,basename);"
            "n=rbtree.NumBodies;bn=rbtree.BodyNames{1};"
            "grav=rbtree.Gravity;df=rbtree.DataFormat;"
            "mass=body1.Mass;com0=body1.CenterOfMass;"
            "inertia=body1.Inertia;"
            "lim=jnt1.PositionLimits;axis=jnt1.JointAxis;"
            "home=jnt1.HomePosition;jtype=jnt1.Type;"
            "fixedj=rigidBodyJoint('fj');"
            "flim=fixedj.PositionLimits;"
            "faxis=fixedj.JointAxis;ftype=fixedj.Type;"
            "pris=rigidBodyJoint('pj','prismatic');"
            "plim=pris.PositionLimits;"
            "defbody=rigidBody('db');"
            "defjtype=defbody.Joint.Type;"
            + PUMA_SRC +
            "pn=robot.NumBodies;"
            "cfg=homeConfiguration(robot);"
            "ncfg=numel(cfg);jn1=cfg(1).JointName;"
            "jp1=cfg(1).JointPosition;"
            "robot.DataFormat='row';"
            "q=[pi/2 0 0 0 -pi/4 0];"
            "T=getTransform(robot,q,'body6');"
            "Tsrc=getTransform(robot,q,'body6','body6');"
            "J=geometricJacobian(robot,q,'body6');"
            "newJoint=rigidBodyJoint('prismatic');"
            "replaceJoint(robot,'body3',newJoint);"
            "b3=getBody(robot,'body3');"
            "b3jn=b3.Joint.Name;b3jt=b3.Joint.Type;"
            "sub=removeBody(robot,'body4');"
            "subn=sub.NumBodies;subbase=sub.BaseName;"
            "subnames1=sub.BodyNames{1};"
            "subnames3=sub.BodyNames{3};"
            "aftern=robot.NumBodies;")
        self.assertEqual(e["n"][0, 0], 1.0)
        self.assertEqual(e["bn"], "b1")
        self.assertEqual(e["basename"], "base")
        self.assertTrue(np.allclose(e["grav"], [[0, 0, 0]]))
        self.assertEqual(e["df"], "struct")
        self.assertEqual(e["mass"][0, 0], 1.0)
        self.assertTrue(np.allclose(e["com0"], [[0, 0, 0]]))
        self.assertTrue(np.allclose(
            e["inertia"], [[1, 1, 1, 0, 0, 0]]))
        self.assertTrue(np.allclose(
            e["lim"], [[-math.pi, math.pi]]))
        self.assertTrue(np.allclose(e["axis"], [[0, 0, 1]]))
        self.assertEqual(e["home"][0, 0], 0.0)
        self.assertEqual(e["jtype"], "revolute")
        self.assertTrue(np.all(np.isnan(e["flim"])))
        self.assertTrue(np.all(np.isnan(e["faxis"])))
        self.assertEqual(e["ftype"], "fixed")
        self.assertTrue(np.allclose(e["plim"], [[-0.5, 0.5]]))
        self.assertEqual(e["defjtype"], "fixed")
        # Puma DH build + home struct + published transform
        self.assertEqual(e["pn"][0, 0], 6.0)
        self.assertEqual(e["ncfg"][0, 0], 6.0)
        self.assertEqual(e["jn1"], "jnt1")
        self.assertEqual(e["jp1"][0, 0], 0.0)
        self.assertTrue(np.allclose(e["T"], [
            [0.0, -1.0, 0.0, 0.1501],
            [0.7071, 0.0, 0.7071, 0.4521],
            [-0.7071, 0.0, 0.7071, 0.4318],
            [0.0, 0.0, 0.0, 1.0]], atol=5e-5))
        self.assertTrue(np.allclose(e["Tsrc"], np.eye(4)))
        self.assertEqual(e["J"].shape, (6, 6))
        # first revolute axis is base z
        self.assertTrue(np.allclose(
            e["J"][:3, 0], [0, 0, 1], atol=1e-9))
        # official replaceJoint example: name 'prismatic',
        # type fixed
        self.assertEqual(e["b3jn"], "prismatic")
        self.assertEqual(e["b3jt"], "fixed")
        # removeBody subtree pattern
        self.assertEqual(e["subn"][0, 0], 3.0)
        self.assertEqual(e["subbase"], "body3")
        self.assertEqual(e["subnames1"], "body4")
        self.assertEqual(e["subnames3"], "body6")
        self.assertEqual(e["aftern"][0, 0], 3.0)

    def test_two_link_com_anchor(self):
        # analytic: two unit links along x at q=0, masses
        # 1 and 20 (replaceBody mass example pattern)
        e = env(
            "robot=rigidBodyTree('DataFormat','row');"
            "b1=rigidBody('body1');"
            "j1=rigidBodyJoint('jnt1','revolute');"
            "b1.Joint=j1;b1.CenterOfMass=[0.5 0 0];"
            "addBody(robot,b1,'base');"
            "b2=rigidBody('body2');"
            "j2=rigidBodyJoint('jnt2','revolute');"
            "setFixedTransform(j2,trvec2tform([1 0 0]));"
            "b2.Joint=j2;b2.CenterOfMass=[0.5 0 0];"
            "addBody(robot,b2,'body1');"
            "com1=centerOfMass(robot,[0 0]);"
            "b2.Mass=20;replaceBody(robot,'body2',b2);"
            "[com2,comJac]=centerOfMass(robot,[0 0]);"
            "T=getTransform(robot,[pi/2 0],'body2');")
        self.assertTrue(np.allclose(e["com1"], [[1, 0, 0]]))
        want = (1 * 0.5 + 20 * 1.5) / 21.0
        self.assertTrue(np.allclose(
            e["com2"], [[want, 0, 0]]))
        self.assertEqual(e["comJac"].shape, (3, 2))
        self.assertTrue(np.allclose(
            e["T"][:3, 3], [0, 1, 0], atol=1e-9))

    def test_invalid_inputs_error(self):
        for src in (
                "b=rigidBody();",
                "j=rigidBodyJoint('j','spherical');",
                "j=rigidBodyJoint('j','floatingg');",
                "r=rigidBodyTree('DataFormat','matrix');",
                "r=rigidBodyTree('MaxNumBodies',0,"
                "'DataFormat','row');",
                "r=rigidBodyTree();b=rigidBody('b1');"
                "addBody(r,b,'nowhere');",
                "r=rigidBodyTree();b=rigidBody('b1');"
                "addBody(r,b,'base');"
                "b2=rigidBody('b1');addBody(r,b2,'base');",
                "r=rigidBodyTree('DataFormat','row');"
                "b=rigidBody('b1');"
                "b.Joint=rigidBodyJoint('j1','revolute');"
                "addBody(r,b,'base');"
                "T=getTransform(r,[0 0],'b1');",
                "r=rigidBodyTree('DataFormat','row');"
                "b=rigidBody('b1');"
                "b.Joint=rigidBodyJoint('j1','revolute');"
                "addBody(r,b,'base');"
                "T=getTransform(r,0,'nope');",
                "r=rigidBodyTree();b=rigidBody('b1');"
                "addBody(r,b,'base');c=centerOfMass(r);",
                "j=rigidBodyJoint('j','revolute');"
                "setFixedTransform(j,eye(3));",
                "j=rigidBodyJoint('j','revolute');"
                "setFixedTransform(j,[0 0 0 0],'xyz');",
                "r=rigidBodyTree();"
                "replaceJoint(r,'nope',"
                "rigidBodyJoint('j','revolute'));",
                "r=rigidBodyTree();sub=removeBody(r,'nope');",
                "r=rigidBodyTree('DataFormat','row');"
                "b=rigidBody('b1');"
                "j=rigidBodyJoint('j1','revolute');"
                "j.HomePosition=4;b.Joint=j;"
                "addBody(r,b,'base');c=homeConfiguration(r);",
                "r=rigidBodyTree('DataFormat','column');"
                "b=rigidBody('b1');"
                "b.Joint=rigidBodyJoint('j1','revolute');"
                "addBody(r,b,'base');"
                "T=getTransform(r,[0 0],'b1');",
        ):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_seeded_fuzz(self):
        cases = elements = mismatches = 0

        def count(got, want, tol=1e-9):
            nonlocal elements, mismatches
            got = np.asarray(got, dtype=float)
            want = np.asarray(want, dtype=float)
            elements += want.size
            mismatches += int(np.sum(
                ~np.isclose(got, want, rtol=tol, atol=tol)))

        for seed in (542542, 2718, 42):
            rng = np.random.default_rng(seed)

            # --- random trees: FK / Jacobian / COM ---
            for trial in range(60):
                n = int(rng.integers(1, 7))
                bodies = []
                src = ("robot=rigidBodyTree("
                       "'DataFormat','row');")
                q = []
                home = []
                for i in range(n):
                    parent = -1 if i == 0 or rng.random() < 0.25 \
                        else int(rng.integers(0, i))
                    jtype = str(rng.choice(
                        ["revolute", "revolute", "prismatic",
                         "fixed"]))
                    axis = rng.normal(size=3)
                    axis = axis / np.linalg.norm(axis)
                    form = "dh" if rng.random() < 0.4 \
                        else "tform"
                    if form == "dh":
                        axis = np.array([0.0, 0.0, 1.0])
                    mass = float(rng.uniform(0.2, 5.0))
                    com = rng.uniform(-0.4, 0.4, 3)
                    body = {"parent": parent, "type": jtype,
                            "axis": axis, "form": form,
                            "mass": mass, "com": com}
                    src += (f"b=rigidBody('b{i+1}');"
                            f"j=rigidBodyJoint('j{i+1}',"
                            f"'{jtype}');")
                    if jtype != "fixed":
                        if form == "tform":
                            src += (f"j.JointAxis="
                                    f"{lit(axis)};")
                        hp = float(rng.uniform(-0.4, 0.4)) \
                            if jtype == "revolute" \
                            else float(rng.uniform(-0.2, 0.2))
                        src += f"j.HomePosition={hp!r};"
                        home.append(hp)
                        q.append(float(rng.uniform(-1.2, 1.2))
                                 if jtype == "revolute"
                                 else float(rng.uniform(
                                     -0.4, 0.4)))
                    if form == "dh":
                        dh = np.array([
                            rng.uniform(0.0, 0.6),
                            rng.choice([0.0, math.pi / 2,
                                        -math.pi / 2,
                                        rng.uniform(-1, 1)]),
                            rng.uniform(0.0, 0.5),
                            rng.uniform(-0.5, 0.5)])
                        body["dh"] = dh
                        src += (f"setFixedTransform(j,"
                                f"{lit(dh)},'dh');")
                    else:
                        rot = Rotation.from_rotvec(
                            rng.normal(size=3)).as_matrix()
                        j2p = np.eye(4)
                        j2p[:3, :3] = rot
                        j2p[:3, 3] = rng.uniform(-0.5, 0.5, 3)
                        body["j2p"] = j2p
                        src += (f"setFixedTransform(j,"
                                f"{lit(j2p)});")
                    src += "b.Joint=j;"
                    src += f"b.Mass={mass!r};"
                    src += f"b.CenterOfMass={lit(com)};"
                    pname = "base" if parent < 0 \
                        else f"b{parent+1}"
                    src += f"addBody(robot,b,'{pname}');"
                    bodies.append(body)
                q = np.array(q, dtype=float)
                ee = n - 1
                src += f"q={lit(q) if len(q) else '[]'};"
                for i in range(n):
                    src += (f"T{i}=getTransform(robot,q,"
                            f"'b{i+1}');")
                src += (f"J=geometricJacobian(robot,q,"
                        f"'b{ee+1}');"
                        "[com,comJac]=centerOfMass(robot,q);"
                        "hc=homeConfiguration(robot);"
                        "rc=randomConfiguration(robot);"
                        "nb=robot.NumBodies;")
                e = env(src)
                cases += 1
                transforms = ref_fk(bodies, q)
                for i in range(n):
                    count(e[f"T{i}"], transforms[i])
                jac, com_jac = ref_jacobians(bodies, q, ee)
                count(e["J"], jac, tol=1e-5)
                count(e["com"], [ref_com(bodies, q)])
                count(e["comJac"], com_jac, tol=1e-5)
                if home:
                    count(e["hc"], [home])
                count(e["nb"], [[n]])
                # random configuration inside limits
                rc = np.asarray(e["rc"], dtype=float).ravel()
                elements += len(q)
                k = 0
                for b in bodies:
                    if b["type"] == "fixed":
                        continue
                    lim = math.pi if b["type"] == "revolute" \
                        else 0.5
                    if not (-lim <= rc[k] <= lim):
                        mismatches += 1
                    k += 1

            # --- subtree / remove / addSubtree round trip ---
            for trial in range(40):
                n = int(rng.integers(2, 7))
                cut = int(rng.integers(1, n + 1))
                src = "robot=rigidBodyTree('DataFormat','row');"
                for i in range(n):
                    src += (f"b=rigidBody('b{i+1}');"
                            f"b.Joint=rigidBodyJoint("
                            f"'j{i+1}','revolute');"
                            f"addBody(robot,b,"
                            f"'{'base' if i == 0 else f'b{i}'}');")
                src += (f"sub=subtree(robot,'b{cut}');"
                        "subn=sub.NumBodies;subbase=sub.BaseName;"
                        f"rem=removeBody(robot,'b{cut}');"
                        "remn=rem.NumBodies;midn=robot.NumBodies;"
                        f"addSubtree(robot,"
                        f"'{'base' if cut == 1 else f'b{cut-1}'}'"
                        ",rem);"
                        "finaln=robot.NumBodies;"
                        "q=zeros(1,finaln);"
                        f"T=getTransform(robot,q,'b{n}');")
                e = env(src)
                cases += 1
                count(e["subn"], [[n - cut + 1]])
                count(e["remn"], [[n - cut + 1]])
                count(e["midn"], [[cut - 1]])
                count(e["finaln"], [[n]])
                count(e["T"], np.eye(4))
                elements += 1
                want_base = "base" if cut == 1 else f"b{cut-1}"
                if e["subbase"] != want_base:
                    mismatches += 1

            # --- invalid inputs, 40 cases ---
            invalid = []
            for i in range(10):
                invalid.append(
                    f"j=rigidBodyJoint('j','type{i}');")
                invalid.append(
                    "r=rigidBodyTree('DataFormat','row');"
                    "b=rigidBody('b1');"
                    "b.Joint=rigidBodyJoint('j1','revolute');"
                    "addBody(r,b,'base');"
                    f"T=getTransform(r,zeros(1,{i+2}),'b1');")
                invalid.append(
                    "r=rigidBodyTree();"
                    f"b=rigidBody('b{i}');"
                    f"addBody(r,b,'parent{i}');")
                invalid.append(
                    "j=rigidBodyJoint('j','revolute');"
                    f"setFixedTransform(j,eye({i+5}));")
            for src in invalid:
                cases += 1
                elements += 1
                try:
                    env(src)
                    mismatches += 1
                except Exception:
                    pass

        print(f"fuzz542 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(cases, 3 * (60 + 40 + 40))
        self.assertEqual(elements, ELEMENTS)
        self.assertEqual(mismatches, 0)

    def test_d1_ik_dynamics_collision_show(self):
        names = ("inverseKinematics "
                 "generalizedInverseKinematics "
                 "forwardDynamics inverseDynamics massMatrix "
                 "gravityTorque velocityProduct externalForce "
                 "checkCollision showdetails loadrobot "
                 "importrobot").split()
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(names))
        e = env(src)
        self.assertEqual(
            [e[f"a{i}"][0, 0] for i in range(len(names))],
            [5] * len(names))

    def test_d2_floating_joint(self):
        e = env("j=rigidBodyJoint('j','floating');"
                "t=j.Type;")
        self.assertEqual(e["t"], "floating")

    def test_d3_jacobian_reference_frame(self):
        e = env(
            "r=rigidBodyTree('DataFormat','row');"
            "b=rigidBody('b1');"
            "b.Joint=rigidBodyJoint('j1','revolute');"
            "addBody(r,b,'base');"
            "b2=rigidBody('b2');"
            "b2.Joint=rigidBodyJoint('j2','revolute');"
            "addBody(r,b2,'b1');"
            "J=geometricJacobian(r,[0 0],'b2','b1');")
        self.assertEqual(e["J"].shape, (6, 2))

    def test_d4_visual_collision_frames(self):
        names = ("addVisual addCollision clearCollision "
                 "collisionBox collisionCylinder "
                 "collisionSphere").split()
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(names))
        e = env(src)
        self.assertEqual(
            [e[f"a{i}"][0, 0] for i in range(len(names))],
            [5] * len(names))

    def test_d5_copy_and_write_as_function(self):
        e = env(
            "r=rigidBodyTree();b=rigidBody('b1');"
            "addBody(r,b,'base');r2=copy(r);"
            "b2=rigidBody('b2');addBody(r2,b2,'b1');"
            "n=r.NumBodies;")
        self.assertEqual(e["n"][0, 0], 1.0)

    # غلام step1521: pin lifted, bare rigidBodyTree now constructs (NumBodies 0)
    def test_d6_bare_constructors(self):
        e = env("robot=rigidBodyTree;n=robot.NumBodies;")
        self.assertEqual(e["n"][0, 0], 0.0)

    def test_d7_handle_alias_and_class(self):
        e = env(
            "r=rigidBodyTree();r2=r;b=rigidBody('b1');"
            "addBody(r2,b,'base');n=r.NumBodies;c=class(r);")
        self.assertEqual(e["n"][0, 0], 1.0)
        self.assertEqual(e["c"], "rigidBodyTree")


ELEMENTS = 18618

if __name__ == "__main__":
    unittest.main()
