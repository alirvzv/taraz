#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1314 guard: computational geometry, deep pass (Lane 4).

Witness: fuzz/fuzz1314.py (seed 13141314) -- 2,190 cases, 14,568
compared elements.  Green with 0 mismatches (1,910 cases): polyarea
both orientations and dim 1/2 forms, inpolygon interior/on, convhull
2-D vertex set + area and 3-D volume and Simplify collinear handling,
boundary s=0 hull and s=1 containment, delaunay triangle set,
tsearchn NaN-outside, dsearchn, voronoin finite vertices + Inf row,
pdist metrics (euclidean/cityblock/chebychev/cosine/correlation/
hamming/jaccard/minkowski/seuclidean/mahalanobis), pdist2 full and
Smallest/Largest, squareform both ways, rectint, polyshape
area/perimeter/centroid/rectangle booleans/holes/nsidedpoly/
translate/rotate/scale, alphaShape finite-alpha union area, Inf
hull area/perimeter, criticalAlpha 'all-points', 3-D volume/
surfaceArea, alpha=0 empty, inShape, triangulation edges/
freeBoundary/incenter/circumcenter/pointLocation/barycentric
roundtrip, knnsearch data + createns cityblock, rangesearch counts,
IncludeTies.  Step 1135's classes D01-D10 spot-check closed, not
recounted.
Defects (documented MATLAB signatures), each 40/40 in the fuzz run:
D01 polybuffer([x y],'points',d) and polybuffer([x y],'lines',d)
error; D02 polybuffer(pgon,d,'JointType','miter'/'square') errors;
D03 edgeAttachments(TR,startID,endID) errors (edge-ID form works);
D04 polyshape numholes (lowercase documented) undefined;
D05 custom 'Distance' function handle rejected by knnsearch,
rangesearch and createns; D06 voronoin(X,options) Qhull options cell
rejected.
Oracle-uncertain, not defects, not pinned here: O01 faceNormal/
vertexNormal on 2-D triangulation (20/20), O02 exact round-joint
polybuffer area vs analytic rounded rectangle (20/20, discretisation).
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    return np.asarray(mr.run_source(src).env[var], dtype=float)


class TestGeometryGreen1314(unittest.TestCase):
    def test_polyarea_inpolygon(self):
        self.assertAlmostEqual(val("y=polyarea([0 2 2 0],[0 0 3 3]);")[0, 0], 6.0)
        self.assertAlmostEqual(
            val("y=polyarea([0 1;0 1],[0 0;2 3],1);").tolist(), [[0.0, 0.0]])
        got = val("[a,b]=inpolygon([0.5 2 0],[0.5 2 0.5],[0 1 1 0],"
                  "[0 0 1 1]);y=[a b];")
        self.assertEqual(got.tolist(), [[1.0, 0.0, 1.0, 0.0, 0.0, 1.0]])

    def test_hull_delaunay_voronoi(self):
        got = val("[k,v]=convhull([0 0;2 0;0 2;0.2 0.2]);y=[v numel(k)];")
        self.assertEqual(got.tolist(), [[2.0, 4.0]])
        got = val("T=delaunay([0 0;1 0;0 1;1 1]);y=size(T,1);")
        self.assertEqual(got[0, 0], 2.0)
        got = val("[V,C]=voronoin([0 0;2 0;0 2;2 2]);y=size(V,1);")
        self.assertEqual(got[0, 0], 2.0)  # Inf row + centre vertex

    def test_distances(self):
        self.assertAlmostEqual(
            val("y=pdist([0 0;3 4],'chebychev');")[0, 0], 4.0)
        self.assertAlmostEqual(
            val("y=pdist([0 0;1 1],'minkowski',3);")[0, 0], 2 ** (1 / 3))
        got = val("[y,i]=pdist2([0 0;3 4],[0 0],'euclidean','Smallest',1);")
        self.assertEqual(got.tolist(), [[0.0]])
        self.assertAlmostEqual(val("y=rectint([0 0 2 2],[1 1 2 2]);")[0, 0], 1.0)

    def test_polyshape_alphashape(self):
        got = val("pg=polyshape([0 3 3 0],[0 0 3 3]);"
                  "pg=addboundary(pg,[1 2 2 1],[1 1 2 2]);"
                  "y=[area(pg) area(rmholes(pg))];")
        self.assertEqual(got.tolist(), [[8.0, 9.0]])
        got = val("sh=alphaShape([0 0;1 0;0 1;1 1]);"
                  "y=[area(sh) numRegions(sh)];")
        self.assertEqual(got.tolist(), [[1.0, 1.0]])
        got = val("sh=alphaShape([0 0;1 0;0 1],0);y=area(sh);")
        self.assertEqual(got[0, 0], 0.0)

    def test_triangulation_knn(self):
        got = val("dt=delaunayTriangulation([0 0;2 0;0 2]);"
                  "y=[incenter(dt) circumcenter(dt)];")
        self.assertAlmostEqual(got[0, 0], 2 - np.sqrt(2), places=9)
        self.assertEqual(got[0, 2:].tolist(), [1.0, 1.0])
        got = val("X=[0 0;3 0;0 4];[i,y]=knnsearch(X,[0 0],'K',2);")
        self.assertEqual(got.tolist(), [[0.0, 3.0]])
        got = val("ns=createns([0 0;1 0;0 1]);[i,y]=knnsearch(ns,[0.1 0.1]);")
        self.assertAlmostEqual(got[0, 0], np.sqrt(0.02))


class TestGeometryDefects1314(unittest.TestCase):
    def test_d01_polybuffer_points_lines(self):
        got = val("y=area(polybuffer([0 0],'points',1));")
        self.assertAlmostEqual(got[0, 0], np.pi, delta=0.2)

    def test_d02_polybuffer_jointtype(self):
        got = val("pg=polyshape([0 1 1 0],[0 0 1 1]);"
                  "y=area(polybuffer(pg,0.5,'JointType','miter'));")
        self.assertAlmostEqual(got[0, 0], 4.0)

    def test_d03_edge_attachments_start_end(self):
        got = val("dt=delaunayTriangulation([0 0;1 0;0 1;1 1]);"
                  "ea=edgeAttachments(dt,1,2);y=numel(ea);")
        self.assertGreaterEqual(got[0, 0], 1.0)

    def test_d04_polyshape_numholes(self):  # closed step 1317
        got = val("pg=polyshape([0 3 3 0],[0 0 3 3]);"
                  "pg=addboundary(pg,[1 2 2 1],[1 1 2 2]);y=numholes(pg);")
        self.assertEqual(got[0, 0], 1.0)

    def test_d05_custom_distance_handle(self):
        got = val("[i,y]=knnsearch([0 0;1 0;0 1],[0 0],'Distance',"
                  "@(x,y) abs(x(1)-y(1))+3*abs(x(2)-y(2)));")
        self.assertEqual(got[0, 0], 0.0)

    def test_d06_voronoin_options(self):
        got = val("[V,C]=voronoin([0 0;2 0;0 2;2 2],{'Qbb','Qc','Qz'});"
                  "y=size(V,1);")
        self.assertEqual(got[0, 0], 2.0)


if __name__ == "__main__":
    unittest.main()
