#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 549: D1-D8 lidar SLAM catalogue of step 546.

Contracts read from the official MathWorks pages (see
ext_compat549.py docstring). D1, D4, D5, D6, D7 are
semi-closed with labelled remainders; D2 (bare constructor)
and D3 (method syntax) stay pinned because both need mr.py;
D8 partially addressed (theta -pi normalised to pi in
nodeEstimates; unverified defaults stay labelled, not
guessed). Nine new names and twenty overrides, all in
ext_compat549.py; mr.py untouched.

Documented anchors asserted: poseGraph3D NumNodes 1 /
NumEdges 0 / NumLoopClosureEdges 0 and the 21-element
default information matrix [1 0 0 0 0 0 1 0 0 0 0 1 0 0 0
1 0 0 1 0 1]; nodeEstimates n-by-7 [x y z qw qx qy qz];
trimLoopClosures example form (struct TruncationThreshold
/ MaxIterations, poseGraphSolverOptions(
"g2o-levenberg-marquardt"), trimInfo.LoopClosuresToRemove);
lidarscanmap addScan / detectLoopClosure (MatchThreshold,
SearchRadius, NumMatches, NumExcludeViews) /
addLoopClosure / deleteLoopClosure example forms;
copy deep-copy example; show 'IDs','off'; nodes/edges as
the renamed-from names of nodeEstimates/edgeNodePairs;
PhaseCorrelation ignoring relPoseEst.
"""
import math
import unittest

import numpy as np

import mr

NEW = ("poseGraph3D trimLoopClosures "
       "poseGraphSolverOptions lidarscanmap "
       "detectLoopClosure addLoopClosure "
       "deleteLoopClosure addLandmarkPose nodes").split()
REJECTED = ("lidarSLAMObject poseGraph2D addPoseNode "
            "getNodeEstimates getEdgeConstraints "
            "optimizeGraph removeLoopClosure "
            "addLoopClosureEdge matchScan "
            "transformLidarScan scansAndPose "
            "buildOccupancyGrid").split()
INFO21 = [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0,
          1, 0, 0, 1, 0, 1]


def env(src):
    return mr.run_source(src).env


def lit(x):
    x = np.atleast_2d(np.asarray(x, dtype=float))
    return "[" + ";".join(
        " ".join(repr(float(v)) for v in row)
        for row in x) + "]"


def world_scans(poses, seed=11):
    """lidarScan sources for a fixed world seen from poses."""
    rng = np.random.default_rng(seed)
    world = rng.uniform(-4, 4, (120, 2))
    world = world[np.hypot(world[:, 0], world[:, 1]) > 1.0]
    srcs = []
    for pose in poses:
        c, s = math.cos(pose[2]), math.sin(pose[2])
        rot = np.array([[c, s], [-s, c]])
        pts = (world - np.asarray(pose[:2])) @ rot.T
        ranges = np.hypot(pts[:, 0], pts[:, 1])
        angles = np.arctan2(pts[:, 1], pts[:, 0])
        srcs.append(f"lidarScan({lit(ranges)},"
                    f"{lit(angles)})")
    return srcs


class TestCompat549(unittest.TestCase):
    def test_exist_built_and_rejected(self):
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(NEW + REJECTED))
        e = env(src)
        vals = [e[f"a{i}"][0, 0]
                for i in range(len(NEW + REJECTED))]
        self.assertEqual(vals[:len(NEW)], [5] * len(NEW))
        self.assertEqual(vals[len(NEW):],
                         [0] * len(REJECTED))

    def test_d1_pose_graph_3d(self):
        e = env(
            "pg=poseGraph3D();"
            "nn0=pg.NumNodes;ne0=pg.NumEdges;"
            "nlc0=pg.NumLoopClosureEdges;"
            "addRelativePose(pg,[1 0 0 1 0 0 0]);"
            "addRelativePose(pg,[0 1 0 "
            "0.7071067811865476 0 0 0.7071067811865476]);"
            "addPointLandmark(pg,[1 0 0]);"
            "poses=nodeEstimates(pg);"
            "pairs=edgeNodePairs(pg);"
            "[meas,info]=edgeConstraints(pg);"
            "lmids=pg.LandmarkNodeIDs;"
            "fid=findEdgeID(pg,[2 3]);"
            "res=edgeResidualErrors(pg);")
        self.assertEqual(e["nn0"][0, 0], 1.0)
        self.assertEqual(e["ne0"][0, 0], 0.0)
        self.assertEqual(e["nlc0"][0, 0], 0.0)
        self.assertTrue(np.allclose(e["poses"][:3], [
            [0, 0, 0, 1, 0, 0, 0],
            [1, 0, 0, 1, 0, 0, 0],
            [1, 1, 0, math.sqrt(0.5), 0, 0,
             math.sqrt(0.5)]], atol=1e-12))
        # point landmark: xyz placed, quaternion NaN
        self.assertTrue(np.allclose(e["poses"][3, :3],
                                    [1, 2, 0]))
        self.assertTrue(np.all(np.isnan(e["poses"][3, 3:])))
        self.assertTrue(np.allclose(
            e["pairs"], [[1, 2], [2, 3], [3, 4]]))
        self.assertEqual(e["meas"].shape, (3, 7))
        self.assertEqual(e["info"].shape, (3, 21))
        self.assertTrue(np.allclose(e["info"][0], INFO21))
        self.assertTrue(np.allclose(e["lmids"], [[4]]))
        self.assertTrue(np.allclose(e["fid"], [[2]]))
        self.assertTrue(np.allclose(e["res"], np.zeros((1, 3)),
                                    atol=1e-12))

    def test_d1_pose_graph_3d_optimize_anchor(self):
        # Chain of two unit steps, loop closure -1.8:
        # least squares optimum x = 0, 14/15, 28/15.
        e = env(
            "pg=poseGraph3D();"
            "addRelativePose(pg,[1 0 0 1 0 0 0]);"
            "addRelativePose(pg,[1 0 0 1 0 0 0]);"
            "[pair,eid]=addRelativePose(pg,"
            "[-1.8 0 0 1 0 0 0],[],3,1);"
            "nlc=pg.NumLoopClosureEdges;"
            "[upd,info]=optimizePoseGraph(pg);"
            "new=nodeEstimates(upd);"
            "resid=info.ResidualError;"
            "old=nodeEstimates(pg);"
            "removeEdges(pg,eid);after=pg.NumEdges;")
        self.assertTrue(np.allclose(e["pair"], [[3, 1]]))
        self.assertEqual(e["nlc"][0, 0], 1.0)
        self.assertTrue(np.allclose(
            e["new"][:, 0], [0, 14 / 15, 28 / 15],
            atol=1e-8))
        self.assertTrue(np.allclose(
            e["new"][:, 3], [1, 1, 1], atol=1e-8))
        self.assertGreater(e["resid"][0, 0], 0)
        # original graph untouched by optimisation
        self.assertTrue(np.allclose(e["old"][:, 0],
                                    [0, 1, 2]))
        self.assertEqual(e["after"][0, 0], 2.0)

    def test_d1_add_landmark_pose_2d_and_3d(self):
        e = env(
            "pg=poseGraph();"
            "addRelativePose(pg,[1 0 0]);"
            "[pair,eid]=addLandmarkPose(pg,[0 1 pi/2]);"
            "poses=nodeEstimates(pg);"
            "lmids=pg.LandmarkNodeIDs;"
            "[meas,info]=edgeConstraints(pg);"
            "pg3=poseGraph3D();"
            "addRelativePose(pg3,[1 0 0 1 0 0 0]);"
            "addLandmarkPose(pg3,[0 1 0 1 0 0 0]);"
            "poses3=nodeEstimates(pg3);"
            "lm3=pg3.LandmarkNodeIDs;")
        self.assertTrue(np.allclose(e["pair"], [[2, 3]]))
        self.assertTrue(np.allclose(
            e["poses"][2], [1, 1, math.pi / 2]))
        self.assertTrue(np.allclose(e["lmids"], [[3]]))
        self.assertTrue(np.allclose(
            e["meas"][1], [0, 1, math.pi / 2]))
        self.assertTrue(np.allclose(
            e["info"][1], [1, 0, 0, 1, 0, 1]))
        self.assertTrue(np.allclose(
            e["poses3"][2], [1, 1, 0, 1, 0, 0, 0]))
        self.assertTrue(np.allclose(e["lm3"], [[3]]))

    def test_d1_trim_and_solver_options(self):
        e = env(
            "opts=poseGraphSolverOptions("
            "'g2o-levenberg-marquardt');"
            "mi=opts.MaxIterations;"
            "opts2=poseGraphSolverOptions("
            "'MaxIterations',50);mi2=opts2.MaxIterations;"
            "pg=poseGraph();"
            "addRelativePose(pg,[1 0 pi/2]);"
            "addRelativePose(pg,[1 0 pi/2]);"
            "addRelativePose(pg,[1 0 pi/2]);"
            "addRelativePose(pg,[1 0 pi/2],[],4,1);"
            "[pair,bad]=addRelativePose(pg,[5 5 0],[],2,4);"
            "trimParams=struct('TruncationThreshold',0.5,"
            "'MaxIterations',100);"
            "[newPG,trimInfo]=trimLoopClosures(pg,"
            "trimParams,opts);"
            "removed=trimInfo.LoopClosuresToRemove;"
            "nn=newPG.NumNodes;ne=newPG.NumEdges;"
            "nlc=newPG.NumLoopClosureEdges;"
            "oldne=pg.NumEdges;")
        self.assertEqual(e["mi"][0, 0], 300.0)
        self.assertEqual(e["mi2"][0, 0], 50.0)
        self.assertTrue(np.allclose(e["bad"], [[5]]))
        self.assertIn(5.0, list(e["removed"].ravel()))
        self.assertEqual(e["nn"][0, 0], 4.0)
        self.assertEqual(e["ne"][0, 0], 4.0)
        self.assertEqual(e["nlc"][0, 0], 1.0)
        self.assertEqual(e["oldne"][0, 0], 5.0)

    def test_d1_lidarscanmap_workflow(self):
        scans = world_scans(
            [[0, 0, 0], [0.5, 0, 0], [1, 0.5, 0.1]])
        e = env(
            "mapObj=lidarscanmap(20,8);"
            "gr=mapObj.GridResolution;"
            "mr8=mapObj.MaxLidarRange;"
            f"ok1=addScan(mapObj,{scans[0]});"
            f"ok2=addScan(mapObj,{scans[1]},[0.5 0 0]);"
            f"ok3=addScan(mapObj,{scans[2]});"
            "ns=mapObj.NumScans;nc=mapObj.NumConnections;"
            "[relPose,matchID,score]=detectLoopClosure("
            "mapObj,'MatchThreshold',1,'SearchRadius',5,"
            "'NumExcludeViews',1,'NumMatches',1);"
            "addLoopClosure(mapObj,matchID,3,relPose);"
            "nlc=mapObj.NumLoopClosures;"
            "fromID=mapObj.LoopClosureIDs.FromScanID;"
            "toID=mapObj.LoopClosureIDs.ToScanID;"
            "pg=poseGraph(mapObj);"
            "pnn=pg.NumNodes;poses=nodeEstimates(pg);"
            "deleteLoopClosure(mapObj,matchID,3);"
            "nlc2=mapObj.NumLoopClosures;")
        self.assertEqual(e["gr"][0, 0], 20.0)
        self.assertEqual(e["mr8"][0, 0], 8.0)
        self.assertTrue(bool(e["ok1"][0, 0]))
        self.assertTrue(bool(e["ok2"][0, 0]))
        self.assertTrue(bool(e["ok3"][0, 0]))
        self.assertEqual(e["ns"][0, 0], 3.0)
        self.assertEqual(e["nc"][0, 0], 2.0)
        self.assertEqual(e["matchID"][0, 0], 2.0)
        self.assertGreater(e["score"][0, 0], 1)
        self.assertTrue(np.allclose(
            e["relPose"], [[0.5, 0.5, 0.1]], atol=0.03))
        self.assertEqual(e["nlc"][0, 0], 1.0)
        self.assertTrue(np.allclose(e["fromID"], [[2]]))
        self.assertTrue(np.allclose(e["toID"], [[3]]))
        self.assertEqual(e["pnn"][0, 0], 3.0)
        self.assertTrue(np.allclose(
            e["poses"], [[0, 0, 0], [0.5, 0, 0],
                         [1, 0.5, 0.1]], atol=0.03))
        self.assertEqual(e["nlc2"][0, 0], 0.0)

    def test_d4_copy_and_show(self):
        scans = world_scans([[0, 0, 0], [0.5, 0, 0]])
        e = env(
            "pg=poseGraph();addRelativePose(pg,[1 0 0]);"
            "pg2=copy(pg);addRelativePose(pg2,[1 0 0]);"
            "n=pg.NumNodes;n2=pg2.NumNodes;"
            "show(pg,'IDs','off');"
            "slamObj=lidarSLAM(20,8);"
            f"addScan(slamObj,{scans[0]});"
            "slam2=copy(slamObj);"
            f"addScan(slam2,{scans[1]},[0.5 0 0]);"
            "[sc1,po1]=scansAndPoses(slamObj);"
            "[sc2,po2]=scansAndPoses(slam2);"
            "show(slamObj,'Poses','off');"
            "mapObj=lidarscanmap(20,8);"
            f"addScan(mapObj,{scans[0]});"
            "map2=copy(mapObj);"
            f"addScan(map2,{scans[1]},[0.5 0 0]);"
            "ns=mapObj.NumScans;ns2=map2.NumScans;"
            "show(mapObj);")
        self.assertEqual(e["n"][0, 0], 2.0)
        self.assertEqual(e["n2"][0, 0], 3.0)
        self.assertEqual(e["po1"].shape[0], 1)
        self.assertEqual(e["po2"].shape[0], 2)
        self.assertEqual(e["ns"][0, 0], 1.0)
        self.assertEqual(e["ns2"][0, 0], 2.0)

    def test_d5_phase_correlation(self):
        scans = world_scans([[0, 0, 0], [0.3, -0.2, 0.1]])
        e = env(
            "slamObj=lidarSLAM(20,8);"
            "slamObj.ScanRegistrationMethod="
            "'PhaseCorrelation';"
            f"ok1=addScan(slamObj,{scans[0]});"
            # relPoseEst is documented as ignored here
            f"ok2=addScan(slamObj,{scans[1]},[9 9 9]);"
            "[scans,poses]=scansAndPoses(slamObj);")
        self.assertTrue(bool(e["ok1"][0, 0]))
        self.assertTrue(bool(e["ok2"][0, 0]))
        self.assertTrue(np.allclose(
            e["poses"], [[0, 0, 0], [0.3, -0.2, 0.1]],
            atol=0.03))

    def test_d5_optimization_fcn(self):
        poses_true = [[0, 0, 0], [0.8, 0, 0.1],
                      [0.8, 0.8, 0.2], [0, 0.8, 0.1],
                      [0.15, 0.1, 0.05]]
        scans = world_scans(poses_true, seed=7)
        src = (
            "function out=myopt549(pg)\n"
            "addRelativePose(pg,[0 0 0]);\n"
            "out=pg;\nend\n"
            "slamObj=lidarSLAM(20,8);"
            "slamObj.LoopClosureThreshold=10;"
            "slamObj.LoopClosureSearchRadius=0.5;"
            "slamObj.OptimizationFcn=@myopt549;")
        prev = None
        for pose, scan in zip(poses_true, scans):
            if prev is None:
                rel = [0, 0, 0]
            else:
                d = np.asarray(pose[:2]) - np.asarray(prev[:2])
                c, s = math.cos(prev[2]), math.sin(prev[2])
                rel = [c * d[0] + s * d[1],
                       -s * d[0] + c * d[1],
                       pose[2] - prev[2]]
            src += (f"ok=addScan(slamObj,{scan},"
                    f"{lit(rel)});")
            prev = pose
        src += "pg=slamObj.PoseGraph;nn=pg.NumNodes;"
        e = env(src)
        # 5 scan nodes + 1 node added by the custom
        # optimisation function when it was invoked
        self.assertEqual(e["nn"][0, 0], 6.0)

    def test_d6_nodes_edges(self):
        e = env(
            "pg=poseGraph();"
            "addRelativePose(pg,[1 1 pi/2]);"
            "addRelativePose(pg,[2 2 pi/3]);"
            "nd=nodes(pg);ed=edges(pg);"
            "nd2=nodes(pg,[1 3]);ed2=edges(pg,2);")
        self.assertTrue(np.allclose(e["nd"], [
            [0, 0, 0], [1, 1, math.pi / 2],
            [-1, 3, 5 * math.pi / 6]], atol=1e-12))
        self.assertTrue(np.allclose(e["ed"],
                                    [[1, 2], [2, 3]]))
        self.assertEqual(e["nd2"].shape, (2, 3))
        self.assertTrue(np.allclose(e["ed2"], [[2, 3]]))

    def test_d7_class_and_alias(self):
        e = env(
            "pg=poseGraph();pg2=pg;"
            "addRelativePose(pg2,[1 0 0]);"
            "n=pg.NumNodes;c=class(pg);"
            "ia=isa(pg,'poseGraph');io=isobject(pg);"
            "fn=fieldnames(pg);pr=properties(pg);"
            "disp(pg);"
            "pg3=poseGraph3D();c3=class(pg3);"
            "slamObj=lidarSLAM(20,8);cs=class(slamObj);"
            "mapObj=lidarscanmap(20,8);cm=class(mapObj);")
        self.assertEqual(e["n"][0, 0], 2.0)
        self.assertEqual(e["c"], "poseGraph")
        self.assertEqual(e["ia"][0, 0], 1.0)
        self.assertEqual(e["io"][0, 0], 1.0)
        names = [row[0] for row in e["fn"].data]
        self.assertIn("NumNodes", names)
        self.assertNotIn("Nodes546", names)
        self.assertEqual(e["c3"], "poseGraph3D")
        self.assertEqual(e["cs"], "lidarSLAM")
        self.assertEqual(e["cm"], "lidarscanmap")

    def test_d8_theta_pi_normalised(self):
        e = env(
            "pg=poseGraph();"
            "addRelativePose(pg,[1 0 pi/2]);"
            "addRelativePose(pg,[1 0 pi/2]);"
            "poses=nodeEstimates(pg);")
        self.assertAlmostEqual(e["poses"][2, 2], math.pi,
                               places=12)

    def test_invalid_inputs_error(self):
        for src in (
                "pg=poseGraph3D('MaxNumNodes',0);",
                "pg=poseGraph3D('Bogus',1);",
                "pg=poseGraph3D();"
                "addRelativePose(pg,[1 0 0]);",
                "pg=poseGraph3D();"
                "addRelativePose(pg,[1 0 0 1 0 0 0],"
                "[1 0 0 1 0 1]);",
                "pg=poseGraph3D();"
                "addPointLandmark(pg,[1 0]);",
                "pg=poseGraph();addLandmarkPose(pg,[1 0]);",
                "pg=poseGraph();"
                "addLandmarkPose(pg,[1 0 0],[],9);",
                "opts=poseGraphSolverOptions('bogus');",
                "opts=poseGraphSolverOptions("
                "'MaxIterations',0);",
                "pg=poseGraph();"
                "trimLoopClosures(pg,struct("
                "'TruncationThreshold',-1));",
                "mapObj=lidarscanmap(0,8);",
                "mapObj=lidarscanmap(20,-8);",
                "mapObj=lidarscanmap(20,8);"
                "addLoopClosure(mapObj,1,2,[0 0 0]);",
                "mapObj=lidarscanmap(20,8);"
                "deleteLoopClosure(mapObj,1,2);",
                "mapObj=lidarscanmap(20,8);"
                "[r,i,s]=detectLoopClosure(mapObj,"
                "'Bogus',1);",
                "nd=nodes(5);",
                "x=copy(5);",
                "show(1);",
                "pg=poseGraph();show(pg,'IDs','bogus');",
        ):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_help_examples_run(self):
        for name in NEW:
            text = mr.BUILTIN_HELP[name]
            self.assertIn("مثال:", text, name)
            example = text.split("مثال:", 1)[1].strip()
            env(example)

    def test_d2_bare_constructors(self):
        e = env("pg=poseGraph;n=pg.NumNodes;"
                "slamObj=lidarSLAM;"
                "r=slamObj.MapResolution;")
        self.assertEqual(e["n"][0, 0], 1.0)
        self.assertEqual(e["r"][0, 0], 20.0)

    @unittest.expectedFailure
    def test_d3_method_syntax(self):
        e = env("pg=poseGraph();"
                "pg.addRelativePose([1 0 0]);"
                "n=pg.NumNodes;")
        self.assertEqual(e["n"][0, 0], 2.0)


if __name__ == "__main__":
    unittest.main()
