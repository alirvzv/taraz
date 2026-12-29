#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 301 guard: griddedInterpolant non-2-D forms (D1) and
scatteredInterpolant 3-D (D2) from fuzz298-fa.md.

Witness: fuzz298_scratch.py recorded 15 mismatches / 5,154
elements, exactly these two classes; the repros below
failed on the pre-step code with "صورت‌ها (x, y, V) و
({x, y}, V) اند" / "صورت‌ها (x, y, v) و (points, v) اند".
References here are independent: SciPy RegularGrid /
LinearND / NearestND interpolators, CubicSpline not-a-knot
and PchipInterpolator, plus closed-form values.  Axis
convention is the established Taraz one (fuzz298 encodes
it): query (x, y, z, ...) against Values axes (y, x, z,
...), i.e. the meshgrid/interp3 order for the first two
dimensions.
"""
import os
import sys
import tempfile
import unittest

import numpy as np
from scipy.interpolate import (CubicSpline, LinearNDInterpolator,
                               NearestNDInterpolator,
                               PchipInterpolator,
                               RegularGridInterpolator)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def val(src, var="x"):
    return np.asarray(env(src)[var], dtype=complex)


def fmt(a):
    a = np.asarray(a, dtype=float)
    if a.ndim == 1:
        return "[" + " ".join(repr(float(v)) for v in a) + "]"
    if a.ndim == 2:
        return "[" + "; ".join(
            " ".join(repr(float(v)) for v in row)
            for row in a) + "]"
    raise ValueError(a.shape)


class TestGridded1D301(unittest.TestCase):
    def test_linear_and_query_shapes(self):
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2],[0 1 4]);"
                "x=F(0.5);"), [[0.5]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2],[0 1 4]);"
                "x=F([0.5 1.5]);"), [[0.5, 2.5]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0;1;2],[0;1;4]);"
                "x=F([0.5;1.5]);"), [[0.5], [2.5]])
        # cell-vector query returns a column
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2],[0 1 4]);"
                "x=F({[0.5 1.5]});"), [[0.5], [2.5]])
        # descending x flips, as the 2-D form does
        np.testing.assert_allclose(
            val("F=griddedInterpolant([2 1 0],[4 1 0]);"
                "x=F(0.5);"), [[0.5]])

    def test_methods_vs_scipy(self):
        xs = np.array([0., 1, 2, 4])
        vs = np.array([1., 0, 3, 2])
        xq = np.array([0.5, 1.5, 3.0])
        base = (f"F=griddedInterpolant({fmt(xs)},{fmt(vs)},"
                "'%s'); x=F(%s);")
        np.testing.assert_allclose(
            val(base % ("spline", fmt(xq))).ravel(),
            CubicSpline(xs, vs, bc_type="not-a-knot")(xq),
            atol=1e-12)
        np.testing.assert_allclose(
            val(base % ("pchip", fmt(xq))).ravel(),
            PchipInterpolator(xs, vs)(xq), atol=1e-12)
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2 3],[0 1 4 9],"
                "'spline'); x=F(3.5);"), [[12.25]])
        # nearest ties take the larger sample; next/previous
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2 3],[0 1 4 9],"
                "'nearest'); x=F([0.5 2.5]);"), [[1, 9]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2 3],[0 1 4 9],"
                "'next'); x=F([0.5 2.5]);"), [[1, 9]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2 3],[0 1 4 9],"
                "'previous'); x=F([0.5 2.5]);"), [[0, 4]])
        # cubic/makima reproduce a quadratic at the midpoint
        # of the first interval of x.^2 samples (closed form
        # from the fuzz298 references)
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2 3],[0 1 4 9],"
                "'cubic'); x=F(0.5);"), [[0.25]], atol=1e-12)
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2 3],[0 1 4 9],"
                "'makima'); x=F(0.5);"), [[0.3125]], atol=1e-12)

    def test_extrapolation_vocabulary(self):
        for extrap, want in (("linear", [[-1, 7]]),
                             ("nearest", [[0, 4]]),
                             ("clip", [[0, 4]])):
            np.testing.assert_allclose(
                val("F=griddedInterpolant([0 1 2],[0 1 4],"
                    f"'linear','{extrap}'); x=F([-1 3]);"),
                want)
        got = val("F=griddedInterpolant([0 1 2],[0 1 4],"
                  "'linear','none'); x=F([-1 3]);")
        self.assertTrue(np.all(np.isnan(got)))
        # default extrapolation extends the method
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2 3],[0 1 4 9],"
                "'spline'); x=F(4);"), [[16]])
        # nearest/clip clamp, then evaluate the method
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2 3],[0 1 4 9],"
                "'spline','nearest'); x=F(4);"), [[9]])

    def test_properties_and_value_semantics(self):
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2],[0 1 4]);"
                "G=F.GridVectors; x=G{1};"), [[0, 1, 2]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0;1;2],[0;1;4]);"
                "x=F.Values;"), [[0], [1], [4]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2],[0 1 4]);"
                "F.Method='pchip'; x=F(0.5);"), [[0.3125]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2],[0 1 4]);"
                "F.GridVectors={[0 2 4]}; x=F(1);"), [[0.5]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2],[0 1 4]);"
                "F.Values=[0 2 8]; x=F(0.5);"), [[1]])
        got = val("F=griddedInterpolant([0 1 2],[0 1 4]);"
                  "F.ExtrapolationMethod='none'; x=F(3);")
        self.assertTrue(np.isnan(got[0, 0]))
        # copy is a value copy
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1 2],[0 1 4]); G=F;"
                "G.Method='nearest'; x=[F(0.4) G(0.4)];"),
            [[0.4, 0]])


class TestGriddedVOnly301(unittest.TestCase):
    def test_default_grid(self):
        np.testing.assert_allclose(
            val("F=griddedInterpolant([1 2;3 4]);"
                "x=F(1.5,1.5);"), [[2.5]])
        # ndgrid order (step 1066, D1 of fuzz1062): the
        # default grid is 1:size(V,i) per dimension, so
        # x runs down the rows and y across the columns;
        # V(i,j)=3(i-1)+j gives F(3,2)=8 by extrapolation
        np.testing.assert_allclose(
            val("F=griddedInterpolant([1 2 3;4 5 6]);"
                "x=F(3,2);"), [[8]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([1 2 3;4 5 6]);"
                "x=F(2,3);"), [[6]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant([10 20 30]);"
                "x=F(1.5);"), [[15]])
        # ndgrid V-only 3-D: F(2,1,2) is V(2,1,2)=7
        np.testing.assert_allclose(
            val("F=griddedInterpolant("
                "cat(3,[1 2;3 4],[5 6;7 8])); x=F(2,1,2);"),
            [[7]])
        # ndgrid: nearest node to (1.4,1.6) is (1,2), V(1,2)=2
        np.testing.assert_allclose(
            val("F=griddedInterpolant([1 2;3 4],'nearest');"
                "x=F(1.4,1.6);"), [[2]])
        got = val("F=griddedInterpolant([10;20;30],"
                  "'linear','none'); x=F(4);")
        self.assertTrue(np.isnan(got[0, 0]))


class TestGriddedND301(unittest.TestCase):
    def test_cell_3d_vs_regular_grid(self):
        rng = np.random.default_rng(301)
        gx = np.array([0., 1, 3])
        gy = np.array([0., 2])
        gz = np.array([-1., 0.5, 2])
        # ndgrid axes (x, y, z), step 1066 (D1 of fuzz1062)
        V = rng.normal(0, 2, (3, 2, 3))
        # build V in Taraz via cat over z pages
        pages = (f"cat(3,{fmt(V[:, :, 0])},{fmt(V[:, :, 1])},"
                 f"{fmt(V[:, :, 2])})")
        src = (f"F=griddedInterpolant({{{fmt(gx)},{fmt(gy)},"
               f"{fmt(gz)}}},{pages}); x=F(0.7,1.1,0.2);")
        ref = RegularGridInterpolator(
            (gx, gy, gz), V)([[0.7, 1.1, 0.2]])
        np.testing.assert_allclose(val(src), ref.reshape(1, 1),
                                   atol=1e-12)
        # exact corner and the fuzz298 symmetric case
        np.testing.assert_allclose(
            val("F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                "cat(3,[1 2;3 4],[5 6;7 8]));"
                "x=F(0.5,0.5,0.5);"), [[4.5]])
        np.testing.assert_allclose(
            val("V=zeros(3,2,2); V(3,1,2)=12;"
                "F=griddedInterpolant({[0 1 2],[0 10],"
                "[0 100]},V); x=F(2,0,100);"), [[12]])

    def test_separate_vectors_and_queries(self):
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1],[0 1],[0 1],"
                "cat(3,[1 2;3 4],[5 6;7 8]));"
                "x=F(0.5,0.5,0.5);"), [[4.5]])
        # point-matrix query
        np.testing.assert_allclose(
            val("F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                "cat(3,[1 2;3 4],[5 6;7 8]));"
                "x=F([0.5 0.5 0.5;0 0 0]);"), [[4.5], [1]])
        # grid-vector query: result axes (x, y, z), ndgrid
        # (step 1066); V(i,j,k)=1+2(i-1)+(j-1)+4(k-1)
        got = val("F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                  "cat(3,[1 2;3 4],[5 6;7 8]));"
                  "x=F({[0 0.5],[0 1],[0.5]});")
        self.assertEqual(got.shape, (2, 2, 1))
        np.testing.assert_allclose(
            got[:, :, 0], [[3, 4], [4, 5]])
        # 4-D cell form
        np.testing.assert_allclose(
            val("F=griddedInterpolant({[0 1],[0 1],[0 1],"
                "[0 1]},ones(2,2,2,2));"
                "x=F(0.5,0.5,0.5,0.5);"), [[1]])
        # exact knot beside a NaN neighbour
        np.testing.assert_allclose(
            val("F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                "cat(3,[1 NaN;3 4],[5 6;7 8])); x=F(0,0,0);"),
            [[1]])

    def test_nd_methods_and_properties(self):
        for method in ("linear", "nearest", "cubic",
                       "spline", "makima"):
            got = val(
                "F=griddedInterpolant({[0 1 2 3],[0 1 2 3],"
                "[0 1 2 3]},ones(4,4,4),"
                f"'{method}'); x=F(0.5,0.5,0.5);")
            np.testing.assert_allclose(got, [[1]], atol=1e-12)
        np.testing.assert_allclose(
            val("F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                "cat(3,[1 2;3 4],[5 6;7 8]));"
                "G=F.GridVectors; x=G{3};"), [[0, 1]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                "cat(3,[1 2;3 4],[5 6;7 8]));"
                "x=size(F.Values);"), [[2, 2, 2]])
        np.testing.assert_allclose(
            val("F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                "cat(3,[1 2;3 4],[5 6;7 8]));"
                "F.GridVectors={[0 2],[0 1],[0 1]};"
                "x=F(1,0.5,0.5);"), [[4.5]])
        with self.assertRaises(Exception):
            env("F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                "cat(3,[1 2;3 4],[5 6;7 8]),'pchip');")


class TestScattered3D301(unittest.TestCase):
    PTS = np.array([[0., 0, 0], [1, 0, 0], [0, 1, 0],
                    [0, 0, 1], [1, 1, 1], [2, 0.5, 0.5]])
    VALS = 1 + PTS[:, 0] + 2 * PTS[:, 1] + 3 * PTS[:, 2]

    def test_linear_vs_scipy_both_forms(self):
        q = np.array([0.4, 0.3, 0.2])
        ref = float(LinearNDInterpolator(self.PTS,
                                         self.VALS)(q))
        src = ("F=scatteredInterpolant(%s,%s,%s,%s);"
               "x=F(0.4,0.3,0.2);") % (
            fmt(self.PTS[:, 0].reshape(-1, 1).T),
            fmt(self.PTS[:, 1].reshape(-1, 1).T),
            fmt(self.PTS[:, 2].reshape(-1, 1).T),
            fmt(self.VALS.reshape(1, -1)))
        # row vectors are accepted, as in the 2-D form
        np.testing.assert_allclose(val(src), [[ref]],
                                   atol=1e-12)
        src = ("F=scatteredInterpolant(%s,%s);"
               "x=F([0.4 0.3 0.2;0 0 0]);") % (
            fmt(self.PTS), fmt(self.VALS.reshape(1, -1)))
        np.testing.assert_allclose(
            val(src), [[ref], [1]], atol=1e-12)
        np.testing.assert_allclose(
            val("F=scatteredInterpolant([0;1;0;0],[0;0;1;0],"
                "[0;0;0;1],[1;2;3;4]); x=F(0.1,0.1,0.1);"),
            [[1.6]])

    def test_nearest_natural_extrapolation(self):
        ref = float(NearestNDInterpolator(
            self.PTS, self.VALS)([0.9, 0.1, 0.1]))
        src = ("F=scatteredInterpolant(%s,%s,'nearest');"
               "x=F(0.9,0.1,0.1);") % (
            fmt(self.PTS), fmt(self.VALS.reshape(1, -1)))
        np.testing.assert_allclose(val(src), [[ref]])
        # natural reproduces a linear function inside the hull
        np.testing.assert_allclose(
            val("F=scatteredInterpolant("
                "[0;1;0;0;1;1;0;1],[0;0;1;0;1;0;1;1],"
                "[0;0;0;1;0;1;1;1],[0;1;2;3;3;4;5;6],"
                "'natural'); x=F(0.5,0.5,0.5);"), [[3]],
            atol=1e-9)
        tet = ("F=scatteredInterpolant([0;1;0;0],[0;0;1;0],"
               "[0;0;0;1],[1;2;3;4]%s); x=F(2,0,0);")
        # default linear extrapolation: plane 1+x+2y+3z
        np.testing.assert_allclose(val(tet % ""), [[3]])
        np.testing.assert_allclose(
            val(tet % ",'linear','nearest'"), [[2]])
        got = val(tet % ",'linear','none'")
        self.assertTrue(np.isnan(got[0, 0]))

    def test_properties_duplicates_nan_coords(self):
        np.testing.assert_allclose(
            val("F=scatteredInterpolant([0;1;0;0],[0;0;1;0],"
                "[0;0;0;1],[1;2;3;4]); x=F.Points;"),
            [[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
        np.testing.assert_allclose(
            val("F=scatteredInterpolant([0;1;0;0],[0;0;1;0],"
                "[0;0;0;1],[1;2;3;4]); F.Values=[2;4;6;8];"
                "x=F(0.1,0.1,0.1);"), [[3.2]])
        np.testing.assert_allclose(
            val("F=scatteredInterpolant([0;1;0;0],[0;0;1;0],"
                "[0;0;0;1],[1;2;3;4]); F.Method='nearest';"
                "x=F(0.1,0.1,0.1);"), [[1]])
        # duplicate points average; NaN-coordinate rows drop
        np.testing.assert_allclose(
            val("F=scatteredInterpolant([0;0;1;0;0],"
                "[0;0;0;1;0],[0;0;0;0;1],[1;3;2;3;4]);"
                "x=F(0,0,0);"), [[2]])
        np.testing.assert_allclose(
            val("F=scatteredInterpolant([0;1;0;0;NaN],"
                "[0;0;1;0;0],[0;0;0;1;0],[1;2;3;4;99]);"
                "x=F(0.1,0.1,0.1);"), [[1.6]])


class TestErrorsAndPersistence301(unittest.TestCase):
    def test_errors_are_eval_errors(self):
        for src in (
                "F=griddedInterpolant([0 1 1],[0 1 2]);",
                "F=griddedInterpolant([0 1 2],[0 1]);",
                "F=griddedInterpolant([0 1 2],[0 1 4],'bogus');",
                "F=griddedInterpolant([0 1 2],[0 1 4],"
                "'linear','bogus');",
                "F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                "[1 2;3 4]);",
                "F=griddedInterpolant([0 1 2],[0 1 4]);"
                "x=F(0.5,0.5);",
                "F=griddedInterpolant([0 1],[0 1],[1 2;3 4],"
                "'pchip');",
                "F=scatteredInterpolant([0 0 0 0;1 0 0 0],"
                "[1;2]);",
                "F=scatteredInterpolant([0;1;0;0],[0;0;1;0],"
                "[0;0;0;1],[1;2;3;4],'cubic');",
                "F=scatteredInterpolant([0;1;0;0],[0;0;1;0],"
                "[0;0;0;1],[1;2;3;4]); x=F(0.1,0.1);",
                "F=scatteredInterpolant([0;1],[0;0],[0;0],"
                "[1;2]); x=F(0.5,0.5,0.5);"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)

    def test_save_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            fn = os.path.join(d, "t.mat")
            src = (
                "F=griddedInterpolant({[0 1],[0 1],[0 1]},"
                "cat(3,[1 2;3 4],[5 6;7 8]));"
                "S=scatteredInterpolant([0;1;0;0],[0;0;1;0],"
                "[0;0;0;1],[1;2;3;4]);"
                "H=griddedInterpolant([0 1 2],[0 1 4],'pchip');"
                f"save('{fn}','F','S','H'); clear F S H;"
                f"load('{fn}');"
                "x=[F(0.5,0.5,0.5) S(0.1,0.1,0.1) H(0.5)];")
            np.testing.assert_allclose(
                val(src), [[4.5, 1.6, 0.3125]], atol=1e-12)

    def test_existing_2d_forms_unchanged(self):
        np.testing.assert_allclose(
            val("F=griddedInterpolant([0 1],[0 1],[1 2;3 4]);"
                "x=F(0.5,0.5);"), [[2.5]])
        np.testing.assert_allclose(
            val("F=scatteredInterpolant([0;1;0],[0;0;1],"
                "[1;2;3]); x=F(0.1,0.1);"), [[1.3]])


if __name__ == "__main__":
    unittest.main()
