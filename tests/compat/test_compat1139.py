#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1139 guard: computational geometry defect classes
D01-D11 of fuzz1135 closed (Lane 1 compatibility).

Witness: fuzz/fuzz1135.py (seed 11351135) unchanged --
12,906 cases, 133,922 elements, mismatches 2,378 -> 1.
The single remaining case is a numRegions oracle assumption
(two clusters assumed to be two regions, but one cluster's
kept triangles meet only at a vertex, which is two regions
under facet adjacency); see notes/compat/compat1139-fa.md.
Oracle: hand computation and documented MATLAB semantics
(MathWorks alphaShape, polyshape intersect, knnsearch,
createns, pdist, polyarea, convhulln pages): the alpha
shape is the polygonal union of Delaunay simplices with
circumradius at most alpha, default alpha is criticalAlpha
'all-points', alpha 0 is empty and Inf is the convex hull,
regions are numbered largest first, and the MATLAB metric
spelling is 'chebychev'.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-9):
    return np.allclose(np.asarray(got, dtype=float),
                       np.asarray(want, dtype=float),
                       rtol=tol, atol=tol)


SQ = "[0 0;1 0;0 1;1 1]"


class TestAlphaShape1139(unittest.TestCase):
    def test_d01_polygonal_area_perimeter(self):
        # default alpha = sqrt(1/2): both square triangles kept
        self.assertTrue(close(
            val(f"sh=alphaShape({SQ});"
                " y=[sh.Alpha area(sh) perimeter(sh)];"),
            [[np.sqrt(0.5), 1.0, 4.0]]))
        # circumradius sqrt(2) <= 1.5: whole triangle
        self.assertTrue(close(
            val("sh=alphaShape([0 0;2 0;0 2],1.5);"
                " y=[area(sh) perimeter(sh)];"),
            [[2.0, 4.0 + 2 * np.sqrt(2.0)]]))
        # circumradius sqrt(2) > 1.4: empty shape
        self.assertTrue(close(
            val("sh=alphaShape([0 0;2 0;0 2],1.4); y=area(sh);"),
            [[0.0]]))

    def test_d02_object_functions(self):
        self.assertTrue(close(
            val(f"sh=alphaShape({SQ},10);"
                " y=[numRegions(sh) numHoles(sh)];"),
            [[1.0, 0.0]]))
        self.assertTrue(np.array_equal(
            val(f"sh=alphaShape({SQ},10);"
                " y=inShape(sh,[0.5 0.5;2 2]);"),
            [[True], [False]]))
        tri = val(f"sh=alphaShape({SQ},10);"
                  " y=alphaTriangulation(sh);")
        self.assertEqual(
            sorted(tuple(sorted(int(v) for v in row))
                   for row in tri),
            [(1, 2, 4), (1, 3, 4)])
        self.assertTrue(close(
            val(f"sh=alphaShape({SQ},10);"
                " [bf,P]=boundaryFacets(sh);"
                " y=[size(bf,1) size(P)];"),
            [[4.0, 4.0, 2.0]]))
        # two clusters, one region each at alpha 1
        self.assertTrue(close(
            val("P=[0 0;1 0;0 1;1 1;10 0;11 0;10 1;11 1];"
                " sh=alphaShape(P,1); y=numRegions(sh);"),
            [[2.0]]))
        # RegionID numbering is largest first
        self.assertTrue(close(
            val("P=[0 0;2 0;0 2;2 2;10 0;11 0;10 1;11 1];"
                " sh=alphaShape(P,2);"
                " y=[area(sh,1) area(sh,2)];"),
            [[4.0, 1.0]]))

    def test_d03_3d_volume_surface(self):
        self.assertTrue(close(
            val("sh=alphaShape([0 0 0;1 0 0;0 1 0;0 0 1],inf);"
                " y=[volume(sh) surfaceArea(sh)];"),
            [[1.0 / 6.0, 1.5 + np.sqrt(3.0) / 2.0]]))
        self.assertTrue(close(
            val("sh=alphaShape([0 0 0;1 0 0;0 1 0;0 0 1],0.9);"
                " y=volume(sh);"),
            [[1.0 / 6.0]]))  # circumradius sqrt(3)/2 < 0.9
        self.assertTrue(close(
            val("sh=alphaShape([0 0 0;1 0 0;0 1 0;0 0 1],0.8);"
                " y=volume(sh);"),
            [[0.0]]))

    def test_d04_alpha_zero_and_negative(self):
        self.assertTrue(close(
            val(f"sh=alphaShape({SQ},0);"
                " y=[area(sh) numRegions(sh)];"),
            [[0.0, 0.0]]))
        with self.assertRaises(mr.EvalError):
            mr.run_source(f"sh=alphaShape({SQ},-1);")

    def test_thresholds(self):
        # RegionThreshold suppresses the smaller region
        self.assertTrue(close(
            val("P=[0 0;2 0;0 2;2 2;10 0;11 0;10 1;11 1];"
                " sh=alphaShape(P,2,'RegionThreshold',2);"
                " y=[numRegions(sh) area(sh)];"),
            [[1.0, 4.0]]))


class TestForms1139(unittest.TestCase):
    def test_d05_polyarea_dim(self):
        self.assertTrue(close(
            val("y=polyarea([0 0;1 2;1 2;0 0],"
                "[0 0;0 0;1 2;1 2],1);"),
            [[1.0, 4.0]]))
        self.assertTrue(close(
            val("y=polyarea([0 0 1 1;0 2 2 0],"
                "[0 0 1 1;0 0 2 2],2);"),
            [[0.0], [4.0]]))

    def test_d06_convhulln_options(self):
        self.assertTrue(close(
            val("[k,v]=convhulln([0 0 0;1 0 0;0 1 0;0 0 1],"
                "{'Qt','Qbb','Qc','Qz'}); y=v;"),
            [[1.0 / 6.0]]))

    def test_d07_createns_knnsearch(self):
        self.assertTrue(close(
            val("ns=createns([0 0;1 0;0 1]);"
                " y=knnsearch(ns,[0.1 0.1],'K',2);"),
            [[1.0, 2.0]]))
        self.assertTrue(close(
            val("ns=createns([0 0;1 0;0 1],'NSMethod',"
                "'kdtree'); y=knnsearch(ns,[0.1 0.1]);"),
            [[1.0]]))
        self.assertTrue(close(
            val("ns=createns([0 0;2 0;0 2],'NSMethod',"
                "'exhaustive','Distance','cityblock');"
                " [i,d]=knnsearch(ns,[0.1 0.1],'K',2); y=d;"),
            [[0.2, 2.0]]))

    def test_d08_knnsearch_options(self):
        self.assertTrue(close(
            val("c=knnsearch([0 0;1 0;2 0],[1 0],'K',2,"
                "'IncludeTies',true); y=c{1};"),
            [[2.0, 1.0, 3.0]]))
        self.assertTrue(close(
            val("[c,d]=knnsearch([0 0;1 0;2 0],[1 0],'K',2,"
                "'IncludeTies',true); y=d{1};"),
            [[0.0, 1.0, 1.0]]))
        self.assertTrue(close(
            val("y=knnsearch([0 0;1 0;2 0],[1 0],'K',2,"
                "'SortIndices',false);"),
            [[1.0, 2.0]]))

    def test_d10_chebychev(self):
        self.assertTrue(close(
            val("y=pdist([0 0;1 2;4 2],'chebychev');"),
            [[2.0, 4.0, 3.0]]))
        self.assertTrue(close(
            val("y=pdist2([0 0],[1 2],'chebychev');"),
            [[2.0]]))
        self.assertTrue(close(
            val("[d,i]=pdist2([0 0;5 5],[1 2],'chebychev',"
                "'Smallest',1); y=[d i];"),
            [[2.0, 1.0]]))
        self.assertTrue(close(
            val("y=knnsearch([0 0;3 3],[0.1 0],"
                "'Distance','chebychev');"),
            [[1.0]]))
        # the alias keeps working
        self.assertTrue(close(
            val("y=pdist([0 0;1 2],'chebyshev');"), [[2.0]]))


class TestPolyshapeForms1139(unittest.TestCase):
    def test_d09_forms(self):
        self.assertTrue(close(
            val("pg=polybuffer([0 0],2); y=area(pg);"),
            [[4 * np.pi]], tol=0.01))
        self.assertTrue(close(
            val("pg=polyshape([0 2 1 0.5],[0 0 2 0.5]);"
                " h=convhull(pg); y=area(h);"),
            [[2.0]]))
        self.assertTrue(close(
            val("pg=polyshape([0 2 2 0],[0 0 2 2]);"
                " tr=triangulation(pg);"
                " y=size(tr.ConnectivityList,1);"),
            [[2.0]]))
        self.assertTrue(close(
            val("dt=delaunayTriangulation("
                "[0 0;2 0;0 2;2 2;1 1]);"
                " pg=boundaryshape(dt); y=area(pg);"),
            [[4.0]]))
        self.assertTrue(close(
            val("pg=polyshape([0 1 1 0],[0 0 1 1]);"
                " y=turningdist(pg,pg);"),
            [[0.0]]))
        # a square and a triangle differ
        d = val("pg=polyshape([0 1 1 0],[0 0 1 1]);"
                " pg2=polyshape([0 1 0.5],[0 0 1]);"
                " y=turningdist(pg,pg2);")
        self.assertGreater(float(np.asarray(d).ravel()[0]), 0.1)
        self.assertTrue(close(
            val("pg=polyshape({[0 1 1 0],[2 5 5 2]},"
                "{[0 0 1 1],[0 0 3 3]});"
                " pg=sortboundaries(pg,'area','ascend');"
                " [x,yv]=boundary(pg,1); y=max(x);"),
            [[1.0]]))
        self.assertTrue(close(
            val("pg=polyshape([0 1 1 0],[0 0 1 1]);"
                " pg=rmslivers(pg,0.5); y=area(pg);"),
            [[1.0]]))
        self.assertTrue(close(
            val("pg=polyshape([0 1 1 0],[0 0 1 1]);"
                " [s,o]=intersect(pg,[0.5 -1;0.5 2]);"
                " y=[s(1,:) s(2,:)];"),
            [[0.5, 0.0, 0.5, 1.0]]))

    def test_d11_boolean_full_precision(self):
        src = ("pg=polyshape([-0.56456861491379851"
               " 1.4480685628873209 1.4480685628873209"
               " -0.56456861491379851],"
               "[0.58735320274398894 0.58735320274398894"
               " 1.9946936540723785 1.9946936540723785]);"
               " pg2=polyshape([-0.39296538249980473"
               " 1.7916853573329392 1.7916853573329392"
               " -0.39296538249980473],"
               "[-1.430974148464434 -1.430974148464434"
               " 1.0179823177018776 1.0179823177018776]);")
        self.assertTrue(close(
            val(src + " y=[area(intersect(pg,pg2))"
                      " area(union(pg,pg2))"
                      " area(subtract(pg,pg2))"
                      " area(xor(pg,pg2)) overlaps(pg,pg2)];"),
            [[0.7928028185094879, 7.389777454, 2.039662892,
              6.596974636, 1.0]], tol=1e-8))

    def test_boolean_identities(self):
        # area(A)+area(B) = area(union)+area(intersect) on a
        # concave pair, and xor = union - intersect
        src = ("pg=polyshape([0 3 3 1 1 0],[0 0 3 3 1 1]);"
               " pg2=polyshape([1 4 4 1],[1 1 4 4]);")
        got = val(src + " y=[area(pg) area(pg2)"
                        " area(union(pg,pg2))"
                        " area(intersect(pg,pg2))"
                        " area(xor(pg,pg2))];")
        a, b, u, i, x = np.asarray(got, float).ravel()
        self.assertAlmostEqual(a + b, u + i, places=9)
        self.assertAlmostEqual(x, u - i, places=9)
        self.assertAlmostEqual(i, 4.0, places=9)


if __name__ == "__main__":
    unittest.main()
