#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1135 guard: computational geometry family, first dedicated
fuzz pass (recent lanes: categorical 1130, table 1126, optimization
1120, signal 1115, graph 1110, datetime 1105, sparse 1099).

Witness: fuzz/fuzz1135.py (seed 11351135) -- 12,906 cases, 133,922
compared elements, 2,378 mismatches in 11 defect classes D01-D11;
everything else 0 mismatches, including polyarea (either orientation,
matrix columns), inpolygon in/on with NaN-separated polygons and
holes, convhull CCW cycle/area/Simplify and 3-D volume, boundary
shrink factors enclosing all points, delaunay/delaunayn connectivity
vs SciPy, dsearchn/tsearchn, voronoin vertices/cells and voronoi
segments vs SciPy, pdist/pdist2 metrics (euclidean, cityblock,
minkowski, cosine, correlation, spearman, hamming, jaccard,
seuclidean, mahalanobis) and Smallest/Largest, squareform both ways,
rectint, polyshape area/perimeter/centroid/boundingbox/isinterior/
nearestvertex/translate/rotate/scale/boundary, Boolean ops on
rectangles, holes and multiple regions, nsidedpoly,
delaunayTriangulation/triangulation connectivity, edges,
freeBoundary, neighbors, vertexAttachments, circumcenter, incenter,
pointLocation, nearestNeighbor, convexHull, barycentric conversion,
constrained triangulation, and knnsearch/rangesearch on data.
Oracle: SciPy ConvexHull/Delaunay/Voronoi/spatial.distance plus a
hand model of documented MATLAB semantics read live this run from
MathWorks (convhull, alphaShape, polyshape, pdist2, boundary,
createns/knnsearch pages).
Not asserted: plotting/display, exact error text, Qhull option
effects beyond acceptance, cocircular tie-breaking, polybuffer
discretisation beyond area, turningdist beyond self-distance.

TestGeometryGreen1135 pins correct behaviour.
TestGeometryDefects1135 pinned D01-D11 as expectedFailure;
step 1139 closed all eleven classes (fuzz1135 unchanged:
2,378 -> 1 mismatch, the remaining case being a numRegions
oracle assumption documented in notes/compat/compat1139-fa.md),
so the pins now assert the documented behaviour:
  D01 alphaShape area/perimeter are circular-arc values, not the
      polygonal Delaunay-union values (251).
  D02 alphaShape object functions missing: numRegions, numHoles,
      inShape, alphaTriangulation, [bf,P]=boundaryFacets (560,
      heaviest).
  D03 alphaShape 3-D unsupported: volume/surfaceArea (60).
  D04 alphaShape alpha=0 errors instead of the empty shape (110).
  D05 polyarea(X,Y,dim) form missing (320).
  D06 convhulln(P,options) Qhull-options form missing (80).
  D07 knnsearch on a createns searcher object broken (330);
      rangesearch on the same object works.
  D08 knnsearch 'IncludeTies'/'SortIndices' options missing (220).
  D09 polyshape forms missing: polybuffer around points,
      convhull(pgon), triangulation(pgon), boundaryshape,
      turningdist, sortboundaries, rmslivers, intersect with a
      line (320).
  D10 MATLAB metric spelling 'chebychev' rejected by pdist/pdist2/
      knnsearch (only 'chebyshev' accepted) (122).
  D11 polyshape Boolean ops return 0 area for one full-precision
      rectangle pair (5).
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-9):
    return np.allclose(np.asarray(got, dtype=float),
                       np.asarray(want, dtype=float), rtol=tol, atol=tol)


class TestGeometryGreen1135(unittest.TestCase):
    def test_polyarea_inpolygon(self):
        self.assertTrue(close(val("y=polyarea([0 1 1 0],[0 0 1 1]);"),
                              [[1.0]]))
        self.assertTrue(close(val("y=polyarea([0 0 1 1],[0 1 1 0]);"),
                              [[1.0]]))
        self.assertTrue(close(
            val("y=polyarea([0 0;1 2;1 2;0 0],[0 0;0 0;1 2;1 2]);"),
            [[1.0, 4.0]]))
        self.assertTrue(np.array_equal(
            val("[a,b]=inpolygon([0.5 2 0],[0.5 2 0.5],"
                "[0 1 1 0],[0 0 1 1]); y=[a;b];"),
            [[True, False, True], [False, False, True]]))
        self.assertTrue(np.array_equal(
            val("y=inpolygon(1.5,1.5,"
                "[0 3 3 0 NaN 1 1 2 2],[0 0 3 3 NaN 1 2 2 1]);"),
            [[False]]))

    def test_hull_delaunay_voronoi(self):
        self.assertTrue(close(
            val("[k,a]=convhull([0 1 1 0 0.5],[0 0 1 1 0.5]); y=a;"),
            [[1.0]]))
        self.assertTrue(np.array_equal(
            val("k=convhull([0 0.5 1 1 0],[0 0 0 1 1]); y=k;"),
            [[1.0], [2.0], [3.0], [4.0], [5.0], [1.0]]))
        self.assertTrue(np.array_equal(
            val("k=convhull([0 0.5 1 1 0],[0 0 0 1 1],"
                "'Simplify',true); y=k;"),
            [[1.0], [3.0], [4.0], [5.0], [1.0]]))
        self.assertTrue(close(
            val("[k,v]=convhulln([0 0 0;1 0 0;0 1 0;0 0 1]); y=v;"),
            [[1.0 / 6.0]]))
        tri = val("y=delaunay([0 1 0 1 0.5],[0 0 1 1 0.5]);")
        self.assertEqual(sorted(tuple(sorted(int(v) for v in row))
                                for row in tri),
                         [(1, 2, 5), (1, 3, 5), (2, 4, 5), (3, 4, 5)])
        v = val("[v,c]=voronoin([0 0;2 0;0 2;2 2]); y=v;")
        self.assertTrue(np.all(np.isinf(v[0])))
        self.assertTrue(close(v[1:], [[1.0, 1.0]]))

    def test_distances(self):
        self.assertTrue(close(val("y=pdist([0 0;3 4;6 8],'cityblock');"),
                              [[7.0, 14.0, 7.0]]))
        self.assertTrue(close(
            val("y=squareform([1 2 3]);"),
            [[0.0, 1.0, 2.0], [1.0, 0.0, 3.0], [2.0, 3.0, 0.0]]))
        self.assertTrue(close(
            val("y=pdist2([0 0;10 0],[1 0;9 0],'euclidean',"
                "'Smallest',1);"),
            [[1.0, 1.0]]))
        self.assertTrue(close(
            val("[d,i]=pdist2([0 0;10 0],[1 0;9 0],'euclidean',"
                "'Largest',1); y=i;"),
            [[2.0, 1.0]]))
        self.assertTrue(close(
            val("y=rectint([0 0 2 2;5 5 1 1],[1 1 2 2;0 0 10 10]);"),
            [[1.0, 4.0], [0.0, 1.0]]))

    def test_polyshape_and_triangulation(self):
        self.assertTrue(close(
            val("pg=polyshape([0 2 2 0],[0 0 2 2]);"
                " pg2=polyshape([1 3 3 1],[1 1 3 3]);"
                " y=[area(intersect(pg,pg2)) area(union(pg,pg2))"
                " area(subtract(pg,pg2)) area(xor(pg,pg2))];"),
            [[1.0, 7.0, 3.0, 6.0]]))
        self.assertTrue(close(
            val("pg=polyshape({[0 3 3 0],[1 2 2 1]},"
                "{[0 0 3 3],[1 1 2 2]});"
                " y=[area(pg) numboundaries(pg) pg.NumHoles];"),
            [[8.0, 2.0, 1.0]]))
        self.assertTrue(close(
            val("pg=nsidedpoly(6); y=area(pg);"),
            [[1.5 * np.sqrt(3.0)]]))
        self.assertTrue(close(
            val("dt=delaunayTriangulation([0 0;2 0;0 2]);"
                " [c,r]=circumcenter(dt); y=[c r];"),
            [[1.0, 1.0, np.sqrt(2.0)]]))
        self.assertTrue(close(
            val("dt=delaunayTriangulation([0 0;2 0;0 2;2 2;1 1]);"
                " [k,a]=convexHull(dt); y=a;"),
            [[4.0]]))
        self.assertTrue(close(
            val("y=knnsearch([0 0;1 0;0 1],[0.1 0.1],'K',2);"),
            [[1.0, 2.0]]))
        self.assertTrue(close(
            val("ns=createns([0 0;1 0;0 1]);"
                " idx=rangesearch(ns,[0 0],1.1); y=idx{1};"),
            [[1.0, 2.0, 3.0]]))
        self.assertTrue(close(
            val("sh=alphaShape([0 0;1 0;0 1;1 1],inf); y=area(sh);"),
            [[1.0]]))


class TestGeometryDefects1135(unittest.TestCase):
    def test_d01_alphashape_area(self):
        self.assertTrue(close(
            val("sh=alphaShape([0 0;1 0;0 1;1 1]); y=area(sh);"),
            [[1.0]]))
        self.assertTrue(close(
            val("sh=alphaShape([0 0;2 0;0 2],1.5); y=area(sh);"),
            [[2.0]]))

    def test_d02_alphashape_methods(self):
        self.assertTrue(close(
            val("sh=alphaShape([0 0;1 0;0 1;1 1],10);"
                " y=numRegions(sh);"),
            [[1.0]]))
        self.assertTrue(np.array_equal(
            val("sh=alphaShape([0 0;1 0;0 1;1 1],10);"
                " y=inShape(sh,[0.5 0.5;2 2]);"),
            [[True], [False]]))

    def test_d03_alphashape_3d(self):
        self.assertTrue(close(
            val("sh=alphaShape([0 0 0;1 0 0;0 1 0;0 0 1],inf);"
                " y=volume(sh);"),
            [[1.0 / 6.0]]))

    def test_d04_alphashape_zero(self):
        self.assertTrue(close(
            val("sh=alphaShape([0 0;1 0;0 1;1 1],0); y=area(sh);"),
            [[0.0]]))

    def test_d05_polyarea_dim(self):
        self.assertTrue(close(
            val("y=polyarea([0 0;1 2;1 2;0 0],[0 0;0 0;1 2;1 2],1);"),
            [[1.0, 4.0]]))

    def test_d06_convhulln_options(self):
        self.assertTrue(close(
            val("[k,v]=convhulln([0 0 0;1 0 0;0 1 0;0 0 1],"
                "{'Qt','Qbb','Qc','Qz'}); y=v;"),
            [[1.0 / 6.0]]))

    def test_d07_createns_object(self):
        self.assertTrue(close(
            val("ns=createns([0 0;1 0;0 1]);"
                " y=knnsearch(ns,[0.1 0.1]);"),
            [[1.0]]))

    def test_d08_knnsearch_options(self):
        # IncludeTies returns a cell array; the tie at the
        # K-th distance (both neighbours at distance 1) is
        # included, so the cell holds [2 1 3]
        self.assertTrue(close(
            val("c=knnsearch([0 0;1 0;2 0],[1 0],'K',2,"
                "'IncludeTies',true); y=c{1};"),
            [[2.0, 1.0, 3.0]]))
        self.assertTrue(close(
            val("y=knnsearch([0 0;1 0;2 0],[1 0],'K',2,"
                "'SortIndices',true);"),
            [[2.0, 1.0]]))

    def test_d09_polyshape_forms(self):
        self.assertTrue(close(
            val("pg=polyshape([0 2 1],[0 0 2]); h=convhull(pg);"
                " y=area(h);"),
            [[2.0]]))
        self.assertTrue(close(
            val("pg=polybuffer([0 0],1); y=area(pg);"),
            [[np.pi]], tol=0.02))

    def test_d10_chebychev_spelling(self):
        self.assertTrue(close(
            val("y=pdist([0 0;1 2],'chebychev');"), [[2.0]]))

    def test_d11_polyshape_bool_numeric(self):
        self.assertTrue(close(
            val("pg=polyshape([-0.56456861491379851 1.4480685628873209"
                " 1.4480685628873209 -0.56456861491379851],"
                "[0.58735320274398894 0.58735320274398894"
                " 1.9946936540723785 1.9946936540723785]);"
                " pg2=polyshape([-0.39296538249980473 1.7916853573329392"
                " 1.7916853573329392 -0.39296538249980473],"
                "[-1.430974148464434 -1.430974148464434"
                " 1.0179823177018776 1.0179823177018776]);"
                " y=area(intersect(pg,pg2));"),
            [[0.7928028185094879]]))


if __name__ == "__main__":
    unittest.main()
