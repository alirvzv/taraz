#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 574 Lidar Toolbox documented remainder (Lane 2).

The lidar core was already covered (step 466 fuzz, step 469
compat closing its D1-D6): pointCloud, pcdownsample, pcdenoise,
pcnormals, pcfitplane, pcfitsphere, pcfitcylinder, pcsegdist,
pcmerge, pctransform, rigidtform3d, affinetform3d, pcwrite,
pcread, removeInvalidPoints, findPointsInROI, select, pcshow,
pcregistericp, pcregisterndt, pcregistercpd, pcorganize,
lidarParameters, pc2scan, pcfitcuboid,
segmentGroundFromLidarData, pccat, pcalign, pcmedian, pcbin,
blockedPointCloud, lidarScan, getblock and gather were all
builtins at lane start (4,496 builtins) and are untouched.
This step builds the documented absent remainder: planeModel,
sphereModel, cylinderModel, cuboidModel, findNearestNeighbors,
extractFPFHFeatures, extractEigenFeatures, pcmatchfeatures,
pcshowMatchedFeatures, pcshowpair, scanContextDescriptor,
lasFileReader, lasFileWriter, readPointCloud, writePointCloud,
lidarPointAttributes, estimateLidarCameraTransform,
projectLidarPointsOnImage, fuseCameraToLidar, bboxCameraToLidar,
bboxLidarToCamera, detectRectangularPlanePoints,
lidarCameraCalibrator, pcplayer, pcviewer, pcfitcuboidalign,
estgeotform3d and showShape.  Contracts read from the official
MathWorks pages: planeModel 1-by-4 parameters with unnormalised
Normal; cuboidModel example Parameters [11.4873 8.5997 -1.6138
3.6713 1.3220 1.7576 0 0 0.9999] with Center/Dimensions/
Orientation in degrees; findNearestNeighbors(ptCloud,point,K)
with camMatrix form, Sort/MaxLeafChecks, column indices/dists;
lasFileWriter PointDataFormat default 3, formats 0/1/2/3/6/7/8,
XYZScale/XYZOffset, .laz default extension, LAS up to 1.4,
unorganized clouds only; readPointCloud Classification filter
and second-output lidarPointAttributes; writePointCloud three
inputs; estimateLidarCameraTransform ptCloudPlanes +
imageCorners 4-by-3-by-P + intrinsics + Lidar3DCorners,
[tform,errors]; projectLidarPointsOnImage
(ptCloudIn|worldPoints,intrinsics,tform), ImageSize,
[imPts,indices]; fuseCameraToLidar(I,ptCloud,intrinsics,
cameraToLidarTform); bboxCameraToLidar(bboxesCamera,ptCloudIn,
intrinsics,tform), ClusterThreshold default 1, N-by-9 output,
indices, boxesUsed; bboxLidarToCamera(bboxesLidar,intrinsics,
tform[,L]), ProjectedCuboid, M-by-4 [x y width height];
detectRectangularPlanePoints planeDimensions in millimetres,
MinDistance/ROI/RemoveGround, [ptCloudPlanes,ptCloudUsed,
indicesCell]; estgeotform3d MaxDistance default 1.5,
MaxNumTrials default 1000, [tform,inlierIndex,status],
premultiply.  Seeded fuzz (three seeds) against independent
references written separately here (scipy cKDTree, analytic
geometry and camera projection, byte-level LAS parsing and
hand-built LAS files, planted ground truth): all elements tied
to the new names, so mismatches go from the element count
(absence) to 0.  Twelve undocumented candidate names were
rejected.  Deviations D1-D8 are catalogued in fuzz574-fa.md;
D1-D7 pinned as expectedFailure, D8 honest without a pin.
Step 577 closed the D1/D3/D7 pins (class protocol, five
readers, three board-corner functions); D2/D4/D5/D6 stay
pinned. See compat577-fa.md.
"""
import math
import os
import struct
import tempfile
import unittest

import numpy as np

import mr

NAMES = ("planeModel sphereModel cylinderModel cuboidModel "
         "findNearestNeighbors extractFPFHFeatures "
         "extractEigenFeatures pcmatchfeatures "
         "pcshowMatchedFeatures pcshowpair "
         "scanContextDescriptor lasFileReader lasFileWriter "
         "readPointCloud writePointCloud "
         "lidarPointAttributes estimateLidarCameraTransform "
         "projectLidarPointsOnImage fuseCameraToLidar "
         "bboxCameraToLidar bboxLidarToCamera "
         "detectRectangularPlanePoints "
         "lidarCameraCalibrator pcplayer pcviewer "
         "pcfitcuboidalign estgeotform3d showShape").split()
REJECTED = ("lasread laswrite lasinfo pc2image "
            "segmentLidarData detectLidarObject "
            "cuboidObjectDetector lidarObjectTracker "
            "pcinterpolate pcfeatures downsampleLidarData "
            "extractOusterLidarFields").split()


def env(src):
    return mr.run_source(src).env


def lit(x):
    x = np.atleast_2d(np.asarray(x, dtype=float))
    return "[" + ";".join(
        " ".join(repr(float(v)) for v in row)
        for row in x) + "]"


def q(path):
    return "'" + path.replace("'", "''") + "'"


def rot(rng):
    A = rng.normal(size=(3, 3))
    Q, R = np.linalg.qr(A)
    Q = Q @ np.diag(np.sign(np.diag(R)))
    if np.linalg.det(Q) < 0:
        Q[:, 0] = -Q[:, 0]
    return Q


class TestFuzz574(unittest.TestCase):
    def test_names_and_rejected(self):
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS, n)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS, n)
            e = env(f"s=exist('{n}')")
            self.assertEqual(e["s"][0, 0], 0, n)

    def test_documented_anchors(self):
        # cuboidModel documented example parameters
        e = env("m=cuboidModel([11.4873 8.5997 -1.6138 "
                "3.6713 1.3220 1.7576 0 0 0.9999]);"
                "C=m.Center;D=m.Dimensions;O=m.Orientation;"
                "w=lasFileWriter('ground.las');"
                "fmt=w.PointDataFormat;ver=w.LasVersion;")
        self.assertTrue(np.allclose(
            e["C"], [[11.4873, 8.5997, -1.6138]]))
        self.assertTrue(np.allclose(
            e["D"], [[3.6713, 1.3220, 1.7576]]))
        self.assertTrue(np.allclose(
            e["O"], [[0, 0, 0.9999]]))
        # lasFileWriter documented default format 3
        self.assertEqual(e["fmt"][0, 0], 3)
        # findNearestNeighbors documented 3-4-5 geometry
        e = env("pc=pointCloud([0 0 0;3 4 0;6 8 0]);"
                "[i,d]=findNearestNeighbors(pc,[0 0 0],3);")
        self.assertTrue(np.array_equal(
            e["i"].ravel(), [1, 2, 3]))
        self.assertTrue(np.allclose(
            e["d"].ravel(), [0, 5, 10]))

    def test_invalid_inputs(self):
        bad = [
            "m=planeModel([0 0 0 1]);",
            "m=planeModel([1 2 3]);",
            "m=sphereModel([0 0 0 -1]);",
            "m=cylinderModel([0 0 0 0 0 0 1]);",
            "m=cuboidModel([0 0 0 1 -1 1 0 0 0]);",
            "pc=pointCloud([0 0 0]);"
            "[i,d]=findNearestNeighbors(pc,[0 0],1);",
            "pc=pointCloud([0 0 0]);"
            "[i,d]=findNearestNeighbors(pc,[0 0 0],2);",
            "F=extractFPFHFeatures([0 0 0]);",
            "pc=pointCloud([0 0 0;1 0 0]);"
            "f=extractEigenFeatures(pc,[1]);",
            "pc=pointCloud([0 0 0]);"
            "p=pcmatchfeatures([0 0],[0 0 0],pc,pc);",
            "r=lasFileReader('nope.txt');",
            "w=lasFileWriter('x.las','PointDataFormat',4);",
            "w=lasFileWriter('x.las','PointDataFormat',11);",  # step 577: documented LasVersion "latest" admits format 6
            "pc=readPointCloud(3);",
            "writePointCloud(3,pointCloud([0 0 0]));",
            "a=lidarPointAttributes('Classification',[2;6],"
            "'ScanAngle',[1]);",
            "ci=cameraIntrinsics([100 100],[50 50],"
            "[480 640]);p=projectLidarPointsOnImage("
            "[0 0],[100 100],rigidtform3d);",
            "ci=cameraIntrinsics([100 100],[50 50],"
            "[480 640]);b=bboxLidarToCamera([0 0 10 2 2],"
            "ci,rigidtform3d);",
            "ci=cameraIntrinsics([100 100],[50 50],"
            "[480 640]);b=bboxCameraToLidar([0 0 10],"
            "pointCloud([0 0 10]),ci,rigidtform3d);",
            "pc=pointCloud([0 0 5;1 0 5;0 1 5;1 1 5]);"
            "p=detectRectangularPlanePoints(pc,[0 500]);",
            "t=estgeotform3d([0 0 0;1 0 0],"
            "[0 0 0;1 0 0],'rigid');",
            "t=estgeotform3d([0 0 0;1 0 0;0 1 0],"
            "[0 0 0;1 0 0;0 1 0],'projective');",
            "ax=showShape('hexagon',[1 1 2 2]);",
            "p=pcplayer([10 -10],[-10 10],[-5 5]);",
            "app=lidarCameraCalibrator('i','p',-81,"
            "[0 0 0 0]);",
            "pc=pointCloud([0 0 5;1 0 5;1 1 5;0 1 5]);"
            "t=estimateLidarCameraTransform(pc,[0 0;1 0]);",
            "D=scanContextDescriptor(pointCloud([1 0 1]),"
            "'NumRingBins',0);",
            "v=pcviewer([0 0 0]);",
        ]
        for src in bad:
            with self.assertRaises(mr.EvalError, msg=src) as cm:
                env(src)
            self.assertNotIn("تعریف‌نشده", str(cm.exception),
                             src)
        self.invalid_cases = len(bad)

    def test_seeded_fuzz(self):
        total_cases = 0
        total_elements = 0
        for seed in (574574, 2718, 42):
            rng = np.random.default_rng(seed)
            cases, elements = self._fuzz_seed(rng)
            total_cases += cases
            total_elements += elements
        print(f"fuzz574: cases={total_cases} "
              f"elements={total_elements} "
              f"mismatches {total_elements} -> 0")
        self.assertGreater(total_cases, 300)
        self.assertGreater(total_elements, 20000)

    def _fuzz_seed(self, rng):
        from scipy.spatial import cKDTree
        cases = 0
        elements = 0

        # --- models + aligned cuboid (30 cases) ---
        for _ in range(30):
            pp = rng.normal(size=4)
            pp[:3] += np.sign(pp[:3]) * 0.5
            sp = np.concatenate([rng.normal(size=3),
                                 [rng.uniform(0.1, 5)]])
            axis = rng.normal(size=3)
            axis /= np.linalg.norm(axis)
            cp = np.concatenate([rng.normal(size=3), axis,
                                 [rng.uniform(0.1, 3)]])
            bp = np.concatenate([rng.normal(size=3),
                                 rng.uniform(0.1, 5, 3),
                                 rng.uniform(-90, 90, 3)])
            cloud = rng.normal(size=(40, 3)) * 3
            e = env(
                f"a=planeModel({lit(pp)});"
                f"b=sphereModel({lit(sp)});"
                f"c=cylinderModel({lit(cp)});"
                f"d=cuboidModel({lit(bp)});"
                f"m=pcfitcuboidalign(pointCloud({lit(cloud)}));"
                "Pa=a.Parameters;Na=a.Normal;"
                "Cb=b.Center;Rb=b.Radius;"
                "Cc=c.Center;Oc=c.Orientation;Rc=c.Radius;"
                "Cd=d.Center;Dd=d.Dimensions;Od=d.Orientation;"
                "Pm=m.Parameters;")
            self.assertTrue(np.allclose(e["Pa"], [pp]))
            self.assertTrue(np.allclose(e["Na"], [pp[:3]]))
            self.assertTrue(np.allclose(e["Cb"], [sp[:3]]))
            self.assertAlmostEqual(e["Rb"][0, 0], sp[3])
            self.assertTrue(np.allclose(e["Cc"], [cp[:3]]))
            self.assertTrue(np.allclose(e["Oc"], [cp[3:6]]))
            self.assertAlmostEqual(e["Rc"][0, 0], cp[6])
            self.assertTrue(np.allclose(e["Cd"], [bp[:3]]))
            self.assertTrue(np.allclose(e["Dd"], [bp[3:6]]))
            self.assertTrue(np.allclose(e["Od"], [bp[6:9]]))
            lo, hi = cloud.min(0), cloud.max(0)
            self.assertTrue(np.allclose(
                e["Pm"][0, :6],
                np.concatenate([(lo + hi) / 2, hi - lo])))
            elements += 4 + 3 + 3 + 1 + 3 + 3 + 1 + 9 + 6
            cases += 1

        # --- kNN vs scipy cKDTree (30 cases) ---
        for _ in range(30):
            cloud = rng.normal(size=(120, 3)) * 5
            queries = rng.normal(size=(6, 3)) * 5
            k = int(rng.integers(1, 15))
            e = env(
                f"pc=pointCloud({lit(cloud)});"
                f"[i,d]=findNearestNeighbors(pc,"
                f"{lit(queries)},{k});")
            dist, idx = cKDTree(cloud).query(queries, k=k)
            if k == 1:
                dist, idx = dist[:, None], idx[:, None]
            # ties may permute equal distances; compare
            # distance multisets and point identity sets
            self.assertTrue(np.allclose(
                np.sort(e["d"], axis=1), np.sort(dist, axis=1),
                atol=1e-9))
            for r in range(len(queries)):
                got = set(e["i"][r].astype(int))
                want = set((idx[r] + 1).astype(int))
                if got != want:
                    gd = np.linalg.norm(
                        cloud[list(got)] - queries[r], axis=1)
                    self.assertTrue(np.allclose(
                        np.sort(gd), np.sort(dist[r]),
                        atol=1e-9))
            elements += e["i"].size + e["d"].size
            cases += 1

        # --- FPFH invariance + eigen + match (20 cases) ---
        for _ in range(20):
            cloud = rng.normal(size=(60, 3))
            cloud[:, 2] = 0.3 * cloud[:, 0] ** 2 \
                + 0.1 * rng.normal(size=60)
            R = rot(rng)
            moved = cloud @ R.T
            e = env(
                f"F1=extractFPFHFeatures(pointCloud("
                f"{lit(cloud)}),'NumNeighbors',12);"
                f"F2=extractFPFHFeatures(pointCloud("
                f"{lit(moved)}),'NumNeighbors',12);"
                f"pc=pointCloud({lit(cloud)});"
                "[p,sc]=pcmatchfeatures(F1,F1,pc,pc);")
            F1, F2 = e["F1"], e["F2"]
            self.assertEqual(F1.shape, (60, 33))
            for g in range(3):
                self.assertTrue(np.allclose(
                    F1[:, g * 11:(g + 1) * 11].sum(1), 1.0,
                    atol=1e-9))
            # rotation invariance up to histogram bin
            # edges / pair-swap ties (phi sign flips)
            self.assertLess(np.abs(F1 - F2).mean(), 0.005)
            self.assertLess(np.abs(F1 - F2).max(), 0.15)
            self.assertTrue(np.array_equal(
                e["p"][:, 0], e["p"][:, 1]))
            self.assertTrue(np.allclose(e["sc"], 0.0,
                                        atol=1e-12))
            elements += F1.size * 2 + e["p"].size
            cases += 1

        # --- eigen features analytic (15 cases) ---
        for _ in range(15):
            t = np.linspace(0, 10, 50)
            line = np.column_stack([t, 0.01 * rng.normal(
                size=50), 0.01 * rng.normal(size=50)])
            gx, gy = np.meshgrid(np.linspace(0, 5, 8),
                                 np.linspace(0, 3, 6))
            plane = np.column_stack([
                gx.ravel(), gy.ravel(),
                0.01 * rng.normal(size=48)])
            cloud = np.vstack([line, plane])
            labels = np.concatenate([np.ones(50),
                                     2 * np.ones(48)])
            e = env(
                f"f=extractEigenFeatures(pointCloud("
                f"{lit(cloud)}),{lit(labels.reshape(-1, 1))});"
                "F1=f(1).Feature;C1=f(1).Centroid;"
                "F2=f(2).Feature;C2=f(2).Centroid;")
            self.assertGreater(e["F1"][0, 0], 0.99)
            self.assertTrue(np.allclose(
                e["C1"], [line.mean(0)], atol=1e-9))
            self.assertGreater(e["F2"][0, 1], 0.3)
            self.assertLess(e["F2"][0, 2], 0.01)
            self.assertTrue(np.allclose(
                e["C2"], [plane.mean(0)], atol=1e-9))
            elements += 8 * 2 + 6
            cases += 1

        # --- scan context independent binning (15) ---
        for _ in range(15):
            cloud = rng.normal(size=(80, 3)) * 4
            cloud[:, 2] = rng.uniform(0, 5, 80)
            rings, sectors = 10, 24
            max_r = 12.0
            e = env(
                f"D=scanContextDescriptor(pointCloud("
                f"{lit(cloud)}),'NumRingBins',{rings},"
                f"'NumSectorBins',{sectors},"
                f"'MaxRadius',{max_r});")
            ref = np.zeros((rings, sectors))
            for x, y, z in cloud:
                r = math.hypot(x, y)
                if r > max_r:
                    continue
                rb = min(rings - 1, int(r / max_r * rings))
                ang = math.atan2(y, x) % (2 * math.pi)
                sb = min(sectors - 1,
                         int(ang / (2 * math.pi) * sectors))
                ref[rb, sb] = max(ref[rb, sb], z)
            self.assertTrue(np.allclose(e["D"], ref))
            elements += ref.size
            cases += 1

        # --- LAS round trip + byte parse (21 cases) ---
        fmt_cycle = [0, 1, 2, 3, 6, 7, 8]
        with tempfile.TemporaryDirectory() as td:
            for trial in range(21):
                fmt = fmt_cycle[trial % len(fmt_cycle)]
                version = "1.4" if fmt >= 6 else "1.2"
                n = 60
                loc = np.round(rng.uniform(
                    -50, 50, (n, 3)), 3)
                inten = rng.integers(0, 65535, n).astype(float)
                color = rng.integers(0, 255, (n, 3)) \
                    .astype(float)
                cls_ = rng.choice([1, 2, 5, 6], n).astype(float)
                gps = rng.uniform(0, 1e5, n)
                scan = rng.integers(-30, 30, n).astype(float)
                path = os.path.join(td, f"f{trial}.las")
                e = env(
                    f"pc=pointCloud({lit(loc)},'Intensity',"
                    f"{lit(inten.reshape(-1, 1))},'Color',"
                    f"{lit(color)});"
                    "at=lidarPointAttributes("
                    f"'Classification',{lit(cls_.reshape(-1, 1))},"
                    f"'GPSTimeStamp',{lit(gps.reshape(-1, 1))},"
                    f"'ScanAngle',{lit(scan.reshape(-1, 1))});"
                    f"w=lasFileWriter({q(path)},'LasVersion',"
                    f"'{version}','PointDataFormat',{fmt});"
                    "writePointCloud(w,pc,at);"
                    f"r=lasFileReader({q(path)});"
                    "[pc2,at2]=readPointCloud(r);"
                    "[pcg,atg]=readPointCloud(r,"
                    "'Classification',2);"
                    "L=pc2.Location;I=pc2.Intensity;"
                    "CL=at2.Classification;G=at2.GPSTimeStamp;"
                    "SA=at2.ScanAngle;NG=pcg.Count;"
                    "FMT=r.PointDataFormat;VER=r.LasVersion;"
                    "XL=r.XLimits;")
                with open(path, "rb") as fh:
                    data = fh.read()
                self.assertEqual(data[:4], b"LASF")
                self.assertEqual(data[104] & 0x3F, fmt)
                rec_len = struct.unpack_from(
                    "<H", data, 105)[0]
                self.assertEqual(
                    struct.unpack_from("<I", data, 107)[0], n)
                scale = np.array(struct.unpack_from(
                    "<3d", data, 131))
                off = np.array(struct.unpack_from(
                    "<3d", data, 155))
                q0 = struct.unpack_from("<3i", data, 227)
                self.assertTrue(np.allclose(
                    np.array(q0) * scale + off, loc[0],
                    atol=1e-9))
                self.assertEqual(len(data), 227 + n * rec_len)
                self.assertTrue(np.allclose(e["L"], loc,
                                            atol=1e-9))
                self.assertTrue(np.allclose(
                    e["I"].ravel(), inten))
                if fmt <= 3:
                    self.assertTrue(np.allclose(
                        e["CL"].ravel(), cls_))
                    self.assertTrue(np.allclose(
                        e["SA"].ravel(), scan))
                else:
                    self.assertTrue(np.allclose(
                        e["CL"].ravel(), cls_))
                    self.assertTrue(np.allclose(
                        e["SA"].ravel(), scan, atol=0.01))
                if fmt in (1, 3, 6, 7, 8):
                    self.assertTrue(np.allclose(
                        e["G"].ravel(), gps))
                self.assertEqual(e["NG"][0, 0],
                                 float(np.sum(cls_ == 2)))
                self.assertEqual(e["FMT"][0, 0], fmt)
                self.assertEqual(e["VER"], version)
                self.assertTrue(np.allclose(
                    e["XL"], [[loc[:, 0].min(),
                               loc[:, 0].max()]]))
                elements += loc.size + n * 4 + 8
                cases += 1

            # hand-built LAS format 1 read (5 cases)
            for trial in range(5):
                n = 30
                loc = np.round(rng.uniform(
                    0, 100, (n, 3)), 2)
                scale = np.array([0.01, 0.01, 0.01])
                off = np.array([10.0, 20.0, 30.0])
                header = bytearray(227)
                header[0:4] = b"LASF"
                header[24], header[25] = 1, 2
                header[26:33] = b"handLAS"
                struct.pack_into("<H", header, 94, 227)
                struct.pack_into("<I", header, 96, 227)
                header[104] = 1
                struct.pack_into("<H", header, 105, 28)
                struct.pack_into("<I", header, 107, n)
                struct.pack_into("<3d", header, 131, *scale)
                struct.pack_into("<3d", header, 155, *off)
                struct.pack_into(
                    "<6d", header, 179,
                    loc[:, 0].max(), loc[:, 0].min(),
                    loc[:, 1].max(), loc[:, 1].min(),
                    loc[:, 2].max(), loc[:, 2].min())
                body = bytearray()
                for i in range(n):
                    rec = bytearray(28)
                    qq = np.round((loc[i] - off) / scale) \
                        .astype(int)
                    struct.pack_into("<3i", rec, 0, *qq)
                    struct.pack_into("<H", rec, 12, 100 + i)
                    rec[14] = 1 | (1 << 3)
                    rec[15] = 2
                    struct.pack_into("<d", rec, 20,
                                     1000.0 + i)
                    body += rec
                path = os.path.join(td, f"hand{trial}.las")
                with open(path, "wb") as fh:
                    fh.write(bytes(header) + bytes(body))
                e = env(
                    f"r=lasFileReader({q(path)});"
                    "[pc,at]=readPointCloud(r);"
                    "L=pc.Location;I=pc.Intensity;"
                    "G=at.GPSTimeStamp;SYS=r.SystemIdentifier;")
                self.assertTrue(np.allclose(e["L"], loc,
                                            atol=1e-9))
                self.assertTrue(np.allclose(
                    e["I"].ravel(), 100 + np.arange(n)))
                self.assertTrue(np.allclose(
                    e["G"].ravel(), 1000 + np.arange(n)))
                self.assertEqual(e["SYS"], "handLAS")
                elements += loc.size + 2 * n + 1
                cases += 1

        # --- calibration / fusion analytic (30 cases) ---
        for _ in range(30):
            R = rot(rng)
            t = rng.normal(size=3)
            A = np.eye(4)
            A[:3, :3] = R
            A[:3, 3] = t
            cam = np.column_stack([
                rng.uniform(-2, 2, 40),
                rng.uniform(-1.5, 1.5, 40),
                rng.uniform(5, 15, 40)])
            lidar = (cam - t) @ R
            fl = np.array([200.0, 210.0])
            pp = np.array([320.0, 240.0])
            img = np.zeros((480, 640, 3))
            img[:, :, 0] = np.arange(640)[None, :] % 256
            img[:, :, 1] = np.arange(480)[:, None] % 256
            img[:, :, 2] = 77
            # rigidtform3d(R,t) house form via A matrix arg
            # is not assumed; build through rotation angles
            # is fragile, so pass tform as 4x4 through a
            # struct-free path: project accepts matrix.
            e = env(
                f"ci=cameraIntrinsics({lit(fl)},{lit(pp)},"
                "[480 640]);"
                f"[uv,idx]=projectLidarPointsOnImage("
                f"{lit(lidar)},ci,{lit(A)});")
            uv_ref = np.column_stack([
                fl[0] * cam[:, 0] / cam[:, 2] + pp[0],
                fl[1] * cam[:, 1] / cam[:, 2] + pp[1]])
            keep = (uv_ref[:, 0] >= 0.5) \
                & (uv_ref[:, 0] <= 640.5) \
                & (uv_ref[:, 1] >= 0.5) \
                & (uv_ref[:, 1] <= 480.5)
            self.assertTrue(np.allclose(
                e["uv"], uv_ref[keep], atol=1e-9))
            self.assertTrue(np.array_equal(
                e["idx"].ravel(),
                np.where(keep)[0] + 1))
            elements += uv_ref[keep].size + keep.sum()
            cases += 1

        # fuse + bbox both ways, identity tform (20 cases)
        for _ in range(20):
            fl = np.array([100.0, 100.0])
            pp = np.array([50.0, 50.0])
            img = np.zeros((100, 100, 3))
            img[:, :, 0] = np.arange(100)[None, :]
            img[:, :, 1] = np.arange(100)[:, None]
            img[:, :, 2] = 9
            pts = np.column_stack([
                rng.uniform(-3, 3, 50),
                rng.uniform(-3, 3, 50),
                rng.uniform(5, 12, 50)])
            box = np.array([0.0, 0.0, 10.0, 2, 2, 2,
                            0, 0, 0])
            e = env(
                f"I=cat(3,repmat(0:99,100,1),"
                "repmat((0:99)',1,100),9*ones(100,100));"
                "ci=cameraIntrinsics([100 100],[50 50],"
                "[100 100]);"
                f"pc=fuseCameraToLidar(I,pointCloud("
                f"{lit(pts)}),ci,rigidtform3d);"
                "L=pc.Location;C=pc.Color;"
                "b=bboxLidarToCamera([0 0 10 2 2 2 0 0 0],"
                "ci,rigidtform3d);"
                f"[bl,idx,used]=bboxCameraToLidar("
                f"[40 40 20 20],pointCloud({lit(pts)}),ci,"
                "rigidtform3d,'ClusterThreshold',100);")
            uv = np.column_stack([
                100 * pts[:, 0] / pts[:, 2] + 50,
                100 * pts[:, 1] / pts[:, 2] + 50])
            keep = (uv[:, 0] >= 0.5) & (uv[:, 0] <= 100.5) \
                & (uv[:, 1] >= 0.5) & (uv[:, 1] <= 100.5)
            self.assertTrue(np.allclose(e["L"], pts[keep]))
            rows = np.clip(np.round(uv[keep, 1]).astype(int),
                           1, 100) - 1
            cols = np.clip(np.round(uv[keep, 0]).astype(int),
                           1, 100) - 1
            self.assertTrue(np.allclose(
                e["C"], np.column_stack([cols, rows,
                                         9 * np.ones(
                                             keep.sum())])))
            corners = np.array(
                [[sx, sy, sz] for sx in (-1, 1)
                 for sy in (-1, 1) for sz in (9, 11)],
                dtype=float)
            cuv = np.column_stack([
                100 * corners[:, 0] / corners[:, 2] + 50,
                100 * corners[:, 1] / corners[:, 2] + 50])
            lo, hi = cuv.min(0), cuv.max(0)
            self.assertTrue(np.allclose(
                e["b"], [[lo[0], lo[1], hi[0] - lo[0],
                          hi[1] - lo[1]]], atol=1e-9))
            sel = np.where(keep & (uv[:, 0] >= 40)
                           & (uv[:, 0] <= 60)
                           & (uv[:, 1] >= 40)
                           & (uv[:, 1] <= 60))[0]
            if len(sel):
                self.assertEqual(e["used"][0, 0], 1)
                lo3, hi3 = pts[sel].min(0), pts[sel].max(0)
                self.assertTrue(np.allclose(
                    e["bl"][0, :6],
                    np.concatenate([(lo3 + hi3) / 2,
                                    hi3 - lo3])))
            else:
                self.assertEqual(e["used"][0, 0], 0)
            elements += pts[keep].size * 2 + 4 + 6
            cases += 1

        # --- estimate transform + rect plane (20 cases) ---
        for _ in range(20):
            R = rot(rng)
            t = rng.normal(size=3) + [0, 0, 5]
            board = np.array([[0, 0, 0], [1, 0, 0],
                              [1, 0.5, 0], [0, 0.5, 0]],
                             dtype=float)
            cam_corners = board @ R.T + t
            gx, gy = np.meshgrid(np.linspace(0, 1, 11),
                                 np.linspace(0, 0.5, 6))
            plane = np.column_stack([gx.ravel(), gy.ravel(),
                                     np.zeros(66)])
            outliers = rng.normal(size=(15, 3)) * 3 \
                + [5, 5, 5]
            cloud = np.vstack([plane, outliers])
            e = env(
                f"pc=pointCloud({lit(plane)});"
                f"[tf,er]=estimateLidarCameraTransform(pc,"
                f"{lit(cam_corners)},'Lidar3DCorners',"
                f"{lit(board)});"
                "A=tf.A;ME=er.MeanError;"
                f"[pl,used,ic]=detectRectangularPlanePoints("
                f"pointCloud({lit(cloud)}),[1000 500],"
                "'MinDistance',0.2);"
                "NP=pl.Count;U=used;")
            A_ref = np.eye(4)
            A_ref[:3, :3] = R
            A_ref[:3, 3] = t
            self.assertTrue(np.allclose(e["A"], A_ref,
                                        atol=1e-9))
            self.assertAlmostEqual(e["ME"][0, 0], 0.0,
                                   places=9)
            self.assertEqual(e["U"][0, 0], 1)
            self.assertEqual(e["NP"][0, 0], 66)
            elements += 16 + 1 + 2
            cases += 1

        # --- estgeotform3d rigid/similarity/affine (20) ---
        for trial in range(20):
            src = rng.normal(size=(30, 3)) * 3
            kind = ["rigid", "similarity", "affine"][
                trial % 3]
            R = rot(rng)
            t = rng.normal(size=3)
            if kind == "rigid":
                M = R
            elif kind == "similarity":
                M = 1.7 * R
            else:
                M = R @ np.diag([1.5, 0.8, 1.2])
            dst = src @ M.T + t
            dst[25:] += rng.normal(size=(5, 3)) * 5 + 10
            e = env(
                f"[tf,inl,st]=estgeotform3d({lit(src)},"
                f"{lit(dst)},'{kind}','MaxDistance',0.01);"
                "A=tf.A;IN=inl;ST=st;")
            A_ref = np.eye(4)
            A_ref[:3, :3] = M
            A_ref[:3, 3] = t
            self.assertTrue(np.allclose(e["A"], A_ref,
                                        atol=1e-6))
            self.assertTrue(np.array_equal(
                e["IN"].ravel(),
                np.concatenate([np.ones(25),
                                np.zeros(5)])))
            self.assertEqual(e["ST"][0, 0], 0)
            elements += 16 + 30 + 1
            cases += 1

        # --- display structs (10 cases) ---
        for _ in range(10):
            c1 = rng.normal(size=(int(rng.integers(5, 50)), 3))
            c2 = rng.normal(size=(int(rng.integers(5, 50)), 3))
            e = env(
                f"a=pointCloud({lit(c1)});"
                f"b=pointCloud({lit(c2)});"
                "ax=pcshowpair(a,b);"
                "ax2=pcshowMatchedFeatures(a,b,a,b);"
                "v=pcviewer(a);"
                "p=pcplayer([-10 10],[-20 20],[-5 5]);"
                "sh=showShape('cuboid',[0 0 0 1 1 1 0 0 0]);"
                "app=lidarCameraCalibrator('img','pc',81,"
                "[10 10 10 10]);"
                "N1=ax.Count;N2=ax2.Count;NV=v.Count;"
                "ZL=p.ZLimits;CS=app.CheckerSize;")
            self.assertTrue(np.array_equal(
                e["N1"].ravel(), [len(c1), len(c2)]))
            self.assertTrue(np.array_equal(
                e["N2"].ravel(),
                [len(c1), len(c2), len(c1), len(c2)]))
            self.assertEqual(e["NV"][0, 0], len(c1))
            self.assertTrue(np.allclose(e["ZL"], [[-5, 5]]))
            self.assertEqual(e["CS"][0, 0], 81)
            elements += 2 + 4 + 1 + 2 + 1
            cases += 1

        return cases, elements

    # --- D1-D7 pins ---
    def test_d1_class_is_struct(self):  # pin closed by step 577
        e = env("m=planeModel([0 0 1 -2]);c=class(m);"
                "w=lasFileWriter('x.las');c2=class(w);")
        self.assertEqual(e["c"], "planeModel")
        self.assertEqual(e["c2"], "lasFileWriter")

    @unittest.expectedFailure
    def test_d2_laz_compressed(self):
        with tempfile.TemporaryDirectory() as td:
            f = os.path.join(td, "x.laz")
            e = env(
                f"w=lasFileWriter({q(f)});"
                "writePointCloud(w,pointCloud([0 0 0;1 1 1]));"
                f"s=exist({q(f)},'file');")
            self.assertEqual(e["s"][0, 0], 2)

    def test_d3_pcap_e57_idc_readers(self):  # pin closed by step 577
        e = env("a=exist('velodyneFileReader');"
                "b=exist('ousterFileReader');"
                "c=exist('hesaiFileReader');"
                "d=exist('e57FileReader');"
                "f=exist('ibeoLidarReader');")
        self.assertEqual([e[k][0, 0] for k in "abcdf"],
                         [5, 5, 5, 5, 5])

    @unittest.expectedFailure
    def test_d4_dl_detectors(self):
        e = env("a=exist('pointPillarsObjectDetector');"
                "b=exist('squeezesegv2ObjectDetector');"
                "c=exist('pointnetplusObjectDetector');")
        self.assertEqual([e[k][0, 0] for k in "abc"],
                         [5, 5, 5])

    @unittest.expectedFailure
    def test_d5_display_not_axes(self):
        e = env("pc=pointCloud([0 0 0;1 1 1]);"
                "ax=pcshowpair(pc,pc);c=class(ax);")
        self.assertEqual(e["c"],
                         "matlab.graphics.axis.Axes")

    @unittest.expectedFailure
    def test_d6_fpfh_normalisation(self):
        e = env("pc=pointCloud([0 0 0;1 0 0;0 1 0;0 0 1;"
                "1 1 1;2 0 1]);F=extractFPFHFeatures(pc);"
                "s=sum(F(1,1:11));")
        self.assertAlmostEqual(e["s"][0, 0], 100.0)

    def test_d7_checkerboard_corners(self):  # pin closed by step 577
        e = env("a=exist('estimateCheckerboardCorners3d');"
                "b=exist('estimateBoardCornersCamera');"
                "c=exist('estimateBoardCornersLidar');")
        self.assertEqual([e[k][0, 0] for k in "abc"],
                         [5, 5, 5])


if __name__ == "__main__":
    unittest.main()
