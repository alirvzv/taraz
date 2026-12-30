#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 337 guard: geometry defects D1-D9 (fuzz334-fa.md).

Witnesses are independent of the implementation:
scipy.spatial (Delaunay/Voronoi/ConvexHull references),
closed forms (Steiner buffer area, alpha-shape circular
segment and arc length, circumcentre/incentre) and the
documented MathWorks contracts.  Rejected catalogue claims
are pinned as rejected: ConnectivityList rows are not
vertex-sorted (MathWorks' own example row is 230 205 152;
triangles keep counterclockwise orientation), and
buffer(2-by-2 square, 0.5) area is 4+4+pi/4 by Steiner's
formula A+P*d+pi*d^2, not the catalogue's 4+2+pi/4.
"""
import math
import os
import sys
import unittest

import numpy as np
from scipy.spatial import ConvexHull, Delaunay, Voronoi

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def val(src, var="x"):
    return np.asarray(env(src)[var], dtype=float)


def num(src):
    return float(val(src).ravel()[0])


SQ = "[0 0;1 0;0 1;1 1]"


class TestD1DelaunayTriangulation(unittest.TestCase):
    def test_object_forms(self):
        e = env(f"DT=delaunayTriangulation({SQ});"
                "x=DT.Points;c=DT.ConnectivityList;"
                "g=DT.Constraints;")
        np.testing.assert_array_equal(
            e['x'], [[0, 0], [1, 0], [0, 1], [1, 1]])
        self.assertEqual(np.asarray(e['c']).shape, (2, 3))
        self.assertEqual(np.asarray(e['g']).shape, (0, 2))
        # x,y form and 3-D form
        e = env("DT=delaunayTriangulation([0 1 0 1],"
                "[0 0 1 1]);x=DT.Points;")
        np.testing.assert_array_equal(
            e['x'], [[0, 0], [1, 0], [0, 1], [1, 1]])
        e = env("DT=delaunayTriangulation("
                "[0 0 0;1 0 0;0 1 0;0 0 1;1 1 1]);"
                "c=DT.ConnectivityList;")
        self.assertEqual(np.asarray(e['c']).shape[1], 4)
        # triangles are counterclockwise, rows not sorted
        rng = np.random.default_rng(337)
        P = rng.random((12, 2)) * 3
        src = ("DT=delaunayTriangulation(["
               + ";".join(" ".join(repr(v) for v in row)
                          for row in P)
               + "]);c=DT.ConnectivityList;")
        C = val(src, 'c').astype(int)
        ref = {tuple(sorted(t)) for t in
               (Delaunay(P).simplices + 1).tolist()}
        self.assertEqual({tuple(sorted(t)) for t in C.tolist()},
                         ref)
        for t in C:
            a, b, c = P[t - 1]
            self.assertGreater(np.cross(b - a, c - a), 0)

    def test_constrained(self):
        # constraint is the diagonal Delaunay did not choose
        e = env(f"DT=delaunayTriangulation({SQ},[2 3]);"
                "c=DT.ConnectivityList;g=DT.Constraints;"
                "tf=isConstrained(DT,[2 3;1 4]);"
                "all_tf=isConstrained(DT);E=edges(DT);")
        C = np.asarray(e['c'], float)
        edge_set = {tuple(sorted((int(t[i]),
                                   int(t[(i + 1) % 3]))))
                    for t in C for i in range(3)}
        self.assertIn((2, 3), edge_set)
        self.assertNotIn((1, 4), edge_set)
        np.testing.assert_array_equal(e['g'], [[2, 3]])
        np.testing.assert_array_equal(
            np.asarray(e['tf']).ravel(), [True, False])
        E = np.asarray(e['E'], float)
        all_tf = np.asarray(e['all_tf']).ravel()
        self.assertEqual(len(all_tf), len(E))
        self.assertEqual(int(np.sum(all_tf)), 1)
        # long constraint through a grid: present, tiles hull
        pts = [(i, j) for i in range(4) for j in range(4)]
        P = np.array(pts, float)
        src = ("DT=delaunayTriangulation(["
               + ";".join(f"{a} {b}" for a, b in pts)
               + "],[1 16]);c=DT.ConnectivityList;")
        C = val(src, 'c').astype(int)
        edge_set = {tuple(sorted((int(t[i]),
                                   int(t[(i + 1) % 3]))))
                    for t in C for i in range(3)}
        # 1-16 passes through collinear grid points 6, 11
        for e_ in [(1, 6), (6, 11), (11, 16)]:
            self.assertIn(e_, edge_set)
        area = sum(abs(np.cross(P[t[1] - 1] - P[t[0] - 1],
                                P[t[2] - 1] - P[t[0] - 1])) / 2
                   for t in C)
        self.assertAlmostEqual(area, ConvexHull(P).volume,
                               places=9)

    def test_dt_methods_and_legacy(self):
        e = env(f"DT=delaunayTriangulation({SQ});"
                "[V,R]=voronoiDiagram(DT);"
                "[ID,D]=nearestNeighbor(DT,[0.1 0.1]);"
                "tf=isInterior(DT,[0.5 0.5;2 2]);"
                "[k,av]=convexHull(DT);")
        V = np.asarray(e['V'], float)
        self.assertTrue(np.all(np.isinf(V[0])))
        self.assertEqual(len(e['R'].data), 4)
        self.assertEqual(float(np.asarray(e['ID']).ravel()[0]), 1)
        np.testing.assert_array_equal(
            np.asarray(e['tf']).ravel(), [True, False])
        self.assertAlmostEqual(float(np.asarray(e['av'])
                                     .ravel()[0]), 1.0, places=12)
        # constrained region interior flags
        e = env("DT=delaunayTriangulation("
                "[0 0;2 0;2 2;0 2;1 1],[1 2;2 3;3 4;4 1]);"
                "x=isInterior(DT);")
        self.assertTrue(np.all(np.asarray(e['x']).ravel()))
        # legacy invented [T,info] retained behind the object
        e = env(f"[T,info]=delaunayTriangulation({SQ});"
                "n=info.NumTriangles;")
        self.assertEqual(np.asarray(e['T']).shape, (2, 3))
        self.assertEqual(float(np.asarray(e['n']).ravel()[0]), 2)

    def test_invalid(self):
        for src in [
                "DT=delaunayTriangulation([0 0;1 1;2 2]);",
                "DT=delaunayTriangulation([0 0;1 0;1 0]);",
                f"DT=delaunayTriangulation({SQ},[1 5]);",
                f"DT=delaunayTriangulation({SQ},[1 1]);",
                "DT=delaunayTriangulation("
                "[0 0;2 0;2 2;0 2],[1 3;2 4]);",
                "tf=isConstrained([0 0;1 1]);"]:
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)


class TestD2Voronoi(unittest.TestCase):
    def test_unbounded_ridges(self):
        e = env("[vx,vy]=voronoi([0 1 0 1],[0 0 1 1]);")
        vx = np.asarray(e['vx'], float)
        vy = np.asarray(e['vy'], float)
        self.assertEqual(vx.shape, (2, 4))
        # every ridge unbounded: exactly one Inf end each
        ends_inf = np.sum(~np.isfinite(vx) | ~np.isfinite(vy),
                          axis=0)
        np.testing.assert_array_equal(ends_inf, [1, 1, 1, 1])
        # square + centre vs scipy ridges
        P = np.array([[0, 0], [1, 0], [0, 1], [1, 1],
                      [0.5, 0.5]], float)
        vor = Voronoi(P)
        e = env("[vx,vy]=voronoi([0 1 0 1 0.5],"
                "[0 0 1 1 0.5]);")
        vx = np.asarray(e['vx'], float)
        self.assertEqual(vx.shape[1], len(vor.ridge_vertices))
        n_unbounded = sum(1 for r in vor.ridge_vertices
                          if -1 in r)
        got_unbounded = int(np.sum(
            np.any(~np.isfinite(vx), axis=0)))
        self.assertEqual(got_unbounded, n_unbounded)

    def test_invalid(self):
        with self.assertRaises(mr.EvalError):
            env("[vx,vy]=voronoi([0 1],[0 1]);")
        with self.assertRaises(mr.EvalError):
            env("[vx,vy]=voronoi([0 1 2],[0 0]);")


class TestD3PolyshapeBool(unittest.TestCase):
    A = "a=polyshape([0 2 2 0],[0 0 2 2]);"
    B = "b=polyshape([1 3 3 1],[1 1 3 3]);"

    def test_areas(self):
        e = env(self.A + self.B
                + "x=area(intersect(a,b));"
                  "y=area(union(a,b));z=area(xor(a,b));"
                  "w=area(buffer(a,0.5));")
        self.assertAlmostEqual(float(np.asarray(e['x'])
                                     .ravel()[0]), 1.0, places=9)
        self.assertAlmostEqual(float(np.asarray(e['y'])
                                     .ravel()[0]), 7.0, places=9)
        self.assertAlmostEqual(float(np.asarray(e['z'])
                                     .ravel()[0]), 6.0, places=9)
        # Steiner: A + P*d + pi*d^2 = 4 + 4 + pi/4
        self.assertAlmostEqual(
            float(np.asarray(e['w']).ravel()[0]),
            8 + math.pi / 4, delta=2e-3)

    def test_empty_and_joint_types(self):
        e = env(self.A
                + "b=polyshape([5 6 6 5],[5 5 6 6]);"
                  "x=area(intersect(a,b));"
                  "u=union(a,b);y=area(u);nr=u.NumRegions;"
                  "z=area(xor(a,a));"
                  "m=area(buffer(a,0.5,'JointType','miter'));"
                  "s=area(buffer(a,0.5,'JointType','square'));")
        self.assertEqual(float(np.asarray(e['x']).ravel()[0]), 0)
        self.assertAlmostEqual(float(np.asarray(e['y'])
                                     .ravel()[0]), 5.0, places=9)
        self.assertEqual(float(np.asarray(e['nr']).ravel()[0]), 2)
        self.assertEqual(float(np.asarray(e['z']).ravel()[0]), 0)
        self.assertAlmostEqual(float(np.asarray(e['m'])
                                     .ravel()[0]), 9.0, places=9)
        self.assertAlmostEqual(float(np.asarray(e['s'])
                                     .ravel()[0]), 9.0, places=9)

    def test_generic_forms_delegate(self):
        np.testing.assert_array_equal(
            val("x=intersect([1 2 3],[2 4]);"), [[2]])
        np.testing.assert_array_equal(
            val("x=union([1 2],[2 3]);"), [[1, 2, 3]])
        np.testing.assert_array_equal(
            val("x=xor([1 1 0],[1 0 0]);"), [[0, 1, 0]])
        e = env("y=buffer(1:10,4,1);x=y(1,1);")
        self.assertEqual(float(np.asarray(e['x']).ravel()[0]), 0)
        # Step 1139: intersect(pgon,lineseg) is the documented
        # MathWorks form ([in,out] line segments inside and
        # outside the polyshape), fuzz1135 D09; the segment
        # [0 0;1 1] lies inside the 2-by-2 square a
        e = env(self.A + "[c,o]=intersect(a,[0 0;1 1]);")
        np.testing.assert_array_equal(
            np.asarray(e['c'], float), [[0, 0], [1, 1]])
        self.assertEqual(np.asarray(e['o']).size, 0)


class TestD4TriObjectForms(unittest.TestCase):
    TR = ("TR=triangulation([1 2 3;2 4 3],"
          "[0 0;1 0;0 1;1 1]);")

    def test_forms(self):
        e = env(self.TR
                + "F=freeBoundary(TR);nb=neighbors(TR,1);"
                  "all_nb=neighbors(TR);"
                  "[C,R]=circumcenter(TR);"
                  "[C1,R1]=circumcenter(TR,2);"
                  "[ti,b]=pointLocation(TR,[0.25 0.25]);"
                  "[to,bo]=pointLocation(TR,[3 3]);")
        np.testing.assert_array_equal(
            e['F'], [[1, 2], [2, 4], [4, 3], [3, 1]])
        nb = np.asarray(e['nb'], float)
        self.assertEqual(nb[0, 0], 2)
        self.assertTrue(np.all(np.isnan(nb[0, 1:])))
        self.assertEqual(np.asarray(e['all_nb']).shape, (2, 3))
        np.testing.assert_allclose(
            e['C'], [[0.5, 0.5], [0.5, 0.5]], atol=1e-12)
        np.testing.assert_allclose(
            e['R'], [[math.sqrt(0.5)]] * 2, atol=1e-12)
        np.testing.assert_allclose(e['C1'], [[0.5, 0.5]],
                                   atol=1e-12)
        self.assertEqual(float(np.asarray(e['ti']).ravel()[0]), 1)
        np.testing.assert_allclose(
            e['b'], [[0.5, 0.25, 0.25]], atol=1e-12)
        self.assertTrue(np.isnan(
            float(np.asarray(e['to']).ravel()[0])))

    def test_incenter_and_xy_form(self):
        e = env("TR=triangulation([1 2 3],[0 0;3 0;0 4]);"
                "[C,R]=incenter(TR);"
                "[ti,b]=pointLocation(TR,[0.5 1],[0.5 1]);")
        np.testing.assert_allclose(e['C'], [[1, 1]], atol=1e-12)
        np.testing.assert_allclose(e['R'], [[1]], atol=1e-12)
        self.assertEqual(np.asarray(e['ti']).shape, (1, 2))

    def test_invalid(self):
        with self.assertRaises(mr.EvalError):
            env(self.TR + "nb=neighbors(TR,9);")
        with self.assertRaises(mr.EvalError):
            env("F=freeBoundary([0 0;1 1]);")


class TestD5PointLocationNan(unittest.TestCase):
    def test_outside_nan(self):
        e = env("[ti,b]=pointLocation([0 0;2 0;0 2],[1 2 3],"
                "[0.25 0.25;3 3]);")
        ti = np.asarray(e['ti'], float).ravel()
        self.assertEqual(ti[0], 1)
        self.assertTrue(np.isnan(ti[1]))
        self.assertTrue(np.all(np.isnan(
            np.asarray(e['b'], float)[1])))


class TestD6ConvhullSimplify(unittest.TestCase):
    def test_simplify_true_false_default(self):
        k_true = val("x=convhull([0 1 1 0 0.5],[0 0 1 1 0],"
                     "'Simplify',true);").ravel()
        self.assertEqual(len(k_true), 5)  # closed corners
        self.assertNotIn(5, k_true)
        # default is Simplify=false: collinear point kept
        for suffix in ["", ",'Simplify',false"]:
            k = val("x=convhull([0 1 2 2 0],[0 0 0 1 1]"
                    + suffix + ");").ravel()
            self.assertEqual(set(k.astype(int)), {1, 2, 3, 4, 5})
            self.assertEqual(k[0], k[-1])
            # collinear point sits between its edge endpoints
            pos = list(k.astype(int))
            self.assertEqual(pos[pos.index(2) - 1], 1)
            self.assertEqual(pos[pos.index(2) + 1], 3)
        e = env("[k,av]=convhull([0 1 2 2 0],[0 0 0 1 1],"
                "'Simplify',true);")
        self.assertAlmostEqual(float(np.asarray(e['av'])
                                     .ravel()[0]), 2.0, places=12)

    def test_invalid(self):
        with self.assertRaises(mr.EvalError):
            env("k=convhull([0 1 0],[0 0 1],'Bogus',true);")


class TestD7IsinteriorShape(unittest.TestCase):
    PG = "pg=polyshape([0 1 1 0],[0 0 1 1]);"

    def test_shapes(self):
        e = env(self.PG
                + "[inn,onn]=isinterior(pg,[0.5 2],[0.5 0.5]);")
        self.assertEqual(np.asarray(e['inn']).shape, (1, 2))
        self.assertEqual(np.asarray(e['onn']).shape, (1, 2))
        np.testing.assert_array_equal(
            np.asarray(e['inn']).ravel(), [True, False])
        e = env(self.PG
                + "[inn,onn]=isinterior(pg,[0.5;2;0],"
                  "[0.5;0.5;0.5]);")
        self.assertEqual(np.asarray(e['inn']).shape, (3, 1))
        np.testing.assert_array_equal(
            np.asarray(e['inn']).ravel(), [True, False, True])
        np.testing.assert_array_equal(
            np.asarray(e['onn']).ravel(), [False, False, True])
        e = env(self.PG
                + "[inn,onn]=isinterior(pg,[0.5 2;0.2 0.5],"
                  "[0.5 0.5;0.5 2]);")
        self.assertEqual(np.asarray(e['inn']).shape, (2, 2))
        np.testing.assert_array_equal(
            np.asarray(e['inn']),
            [[True, False], [True, False]])


class TestD8CustomDistance(unittest.TestCase):
    def test_pdist_handle(self):
        np.testing.assert_array_equal(
            val("x=pdist([0 0;3 4;6 0],"
                "@(a,b) abs(a(1)-b(1))+abs(a(2)-b(2)));"),
            [[7, 6, 7]])
        # documented vectorised form distfun(ZI,ZJ)
        np.testing.assert_allclose(
            val("x=pdist([0 0;3 4;6 0],"
                "@(ZI,ZJ) sum(abs(ZI-ZJ),2));"),
            [[7, 6, 7]], atol=1e-12)
        # extra argument forwarded
        np.testing.assert_array_equal(
            val("x=pdist([0;3;4],@(a,b,w) w*abs(a(1)-b(1)),2);"),
            [[6, 8, 2]])

    def test_pdist2_handle(self):
        np.testing.assert_array_equal(
            val("x=pdist2([0 0;3 4],[0 0;1 1],"
                "@(a,b) abs(a(1)-b(1))+abs(a(2)-b(2)));"),
            [[0, 2], [7, 5]])
        e = env("[D,I]=pdist2([0 0;3 4;6 0],[0 0],"
                "@(a,b) abs(a(1)-b(1))+abs(a(2)-b(2)),"
                "'Smallest',2);")
        np.testing.assert_array_equal(e['D'], [[0], [6]])
        np.testing.assert_array_equal(e['I'], [[1], [3]])

    def test_invalid(self):
        with self.assertRaises(mr.EvalError):
            env("x=pdist([0 0;1 1],@(a,b) [1 2]);")
        with self.assertRaises(mr.EvalError):
            env("x=pdist2([0 0;1 1],[0 0 0],@(a,b) 1);")


class TestD9AlphaAreaPerimeter(unittest.TestCase):
    def test_inf_is_hull(self):
        e = env(f"shp=alphaShape({SQ},inf);"
                "a=area(shp);p=perimeter(shp);")
        self.assertAlmostEqual(float(np.asarray(e['a'])
                                     .ravel()[0]), 1.0, places=12)
        self.assertAlmostEqual(float(np.asarray(e['p'])
                                     .ravel()[0]), 4.0, places=12)

    def test_finite_alpha_segment(self):
        # Step 1139 correction: the alpha shape is the
        # polygonal union of Delaunay triangles whose
        # circumradius does not exceed alpha (MathWorks
        # alphaShape/alphaTriangulation/boundaryFacets), not
        # a circular-arc shape.  Both triangles of the unit
        # square have circumradius sqrt(2)/2 < 0.8, so the
        # shape is the whole square: area 1, perimeter 4.
        # The previous arc-segment expectation was the
        # fuzz1135 D01 defect.
        alpha = 0.8
        e = env(f"shp=alphaShape({SQ},{alpha});"
                "a=area(shp);p=perimeter(shp);")
        self.assertAlmostEqual(float(np.asarray(e['a'])
                                     .ravel()[0]),
                               1.0, places=12)
        self.assertAlmostEqual(float(np.asarray(e['p'])
                                     .ravel()[0]),
                               4.0, places=12)
        # polyshape area/perimeter still delegate
        self.assertEqual(
            num("x=area(polyshape([0 2 2 0],[0 0 1 1]));"), 2)
        self.assertEqual(
            num("x=perimeter(polyshape([0 3 3 0],"
                "[0 0 4 4]));"), 14)


if __name__ == '__main__':
    unittest.main()
