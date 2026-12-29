#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1066 guard (Lane 1): the three interpolation defect
classes D1-D3 pinned as expectedFailure in
tests/fuzz/test_fuzz1062.py, now passing assertions.

Witness: fuzz/fuzz1062.py (seed 10621062), same script
before/after -- 342 mismatches of 12,426 before, 66 after.
The remaining 66 are all griddedInterpolant queries outside
the grid (gridded2d-ndgrid 16, gridded2d-fullgrid 24,
gridded3d-ndgrid 26) where the fuzz oracle used
RegularGridInterpolator(fill_value=NaN); documented MATLAB
default ExtrapolationMethod is 'linear', so outside queries
extrapolate and NaN needs 'none'.  A /tmp copy of the fuzz
script with only those three oracles switched to
fill_value=None (linear extrapolation) runs 0 mismatches,
which proves the 66 are oracle-side, not a remaining
defect.  The fuzz script itself was not edited (Lane 2's
file; the oracle fix is theirs/coordinator's).

D1 griddedInterpolant cell form and V-only form are ndgrid:
   size(V) = [numel(x) numel(y) ...], V-only grid is
   1:size(V,i) per dimension, F({xq,yq}) is
   [numel(xq) numel(yq)].  Values/GridVectors round-trip
   exactly as given.  The separate-vector form
   griddedInterpolant(x,y,V) keeps its established meshgrid
   reading (fuzz1062 left that form unverified offline).
D2 interp1(v,xq,method[,extrapolation]) accepts the method;
   samples are 1:numel(v) (matrix v: one series per column).
D3 interp2 'makima' is tensor-product modified Akima with
   the cross derivative taken as y-slopes of the x-slopes,
   the order interpn uses; x-slopes of the y-slopes (the
   old code) deviated on 96/96 fuzz cases.
"""
import unittest

import numpy as np
from scipy.interpolate import RegularGridInterpolator

import mr


def val(src, name="y"):
    return mr.run_source(src).env[name]


class Guard1066(unittest.TestCase):
    def assertMat(self, src, expected):
        got = np.asarray(val(src), dtype=float)
        exp = np.asarray(expected, dtype=float)
        self.assertEqual(got.shape, exp.shape, src)
        np.testing.assert_allclose(got, exp, rtol=1e-9,
                                   atol=1e-9, equal_nan=True)


class TestD1GriddedNdgrid(Guard1066):
    def test_cell_2d(self):
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},"
            "[0 10;1 11;2 12]); y=F(0.5,0.5);", [[5.5]])
        # exact nodes read V(i,j) at (x(i),y(j))
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},"
            "[0 10;1 11;2 12]); y=[F(2,0) F(0,1) F(2,1)];",
            [[2.0, 10.0, 12.0]])

    def test_vonly_orientation(self):
        # grid x=1:2, y=1:3; F(1.5,2)=6
        self.assertMat(
            "F=griddedInterpolant([0 1 2;10 11 12]);"
            " y=F(1.5,2);", [[6.0]])

    def test_fullgrid_query(self):
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},"
            "[0 10;1 11;2 12]); y=F({[0.5 1.5],[0.5 0.75]});",
            [[5.5, 8.0], [6.5, 9.0]])

    def test_cell_3d_asymmetric(self):
        rng = np.random.default_rng(1066)
        gx = np.array([0., 1, 3])
        gy = np.array([0., 2])
        gz = np.array([-1., 0.5, 2, 5])
        V = rng.normal(size=(3, 2, 4))  # ndgrid (x, y, z)
        pages = ",".join(
            "[" + ";".join(
                " ".join(repr(float(t)) for t in row)
                for row in V[:, :, k]) + "]"
            for k in range(4))
        src = ("F=griddedInterpolant({[0 1 3],[0 2],"
               f"[-1 0.5 2 5]}},cat(3,{pages}));"
               " y=F(0.7,1.1,0.2);")
        ref = RegularGridInterpolator(
            (gx, gy, gz), V)([[0.7, 1.1, 0.2]])
        self.assertMat(src, ref.reshape(1, 1))

    def test_properties_roundtrip(self):
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},"
            "[0 10;1 11;2 12]); y=F.Values;",
            [[0, 10], [1, 11], [2, 12]])
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},"
            "[0 10;1 11;2 12]); G=F.GridVectors; y=G{2};",
            [[0.0, 1.0]])
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},"
            "[0 10;1 11;2 12]); F.Values=[0 20;2 22;4 24];"
            " y=F(0.5,0.5);", [[11.0]])

    def test_descending_and_extrapolation(self):
        self.assertMat(
            "F=griddedInterpolant({[2 1 0],[1 0]},"
            "[12 2;11 1;10 0]); y=F(0.5,0.5);", [[5.5]])
        # documented default: linear extrapolation outside
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},"
            "[0 10;1 11;2 12]); y=F(3,0.5);", [[8.0]])
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},"
            "[0 10;1 11;2 12],'linear','none'); y=F(3,0.5);",
            [[np.nan]])

    def test_separate_vector_form_retained(self):
        # established meshgrid reading, unchanged this step
        self.assertMat(
            "F=griddedInterpolant([0 1 2],[0 1],"
            "[0 1 2;10 11 12]); y=F(0.5,0.5);", [[5.5]])
        self.assertMat(
            "F=griddedInterpolant([0 1 2],[0 1],"
            "[0 1 2;10 11 12]); y=F({[0.5 1.5],[0.5 0.75]});",
            [[5.5, 8.0], [6.5, 9.0]])


class TestD2Interp1VOnlyMethod(Guard1066):
    def test_methods(self):
        self.assertMat("y=interp1([0 1 4 9],1.5,'pchip');",
                       [[0.3125]])
        self.assertMat("y=interp1([0 1 4 9],1.5,'spline');",
                       [[0.25]])
        self.assertMat("y=interp1([0 1 4 9],1.5,'linear');",
                       [[0.5]])
        self.assertMat("y=interp1([0 1 4 9],2.5,'nearest');",
                       [[4.0]])

    def test_extrapolation_and_matrix(self):
        self.assertMat(
            "y=interp1([0 1 4 9],[0.5 5],'linear',99);",
            [[99.0, 99.0]])
        self.assertMat(
            "y=interp1([0 1 4 9],5,'linear','extrap');",
            [[14.0]])
        self.assertMat(
            "y=interp1([0 10;1 11;4 14],1.5,'linear');",
            [[0.5, 10.5]])

    def test_bogus_method_still_errors(self):
        with self.assertRaises(mr.EvalError):
            val("y=interp1([0 1 4 9],1.5,'bogus');")


class TestD3Interp2MakimaTensor(Guard1066):
    def test_pin(self):
        self.assertMat(
            "y=interp2([0 1 3],[0 1 2],[0 2 1;3 1 4;2 5 3],"
            "0.5,0.7,'makima');",
            [[1.4151472047179534]])

    def test_agrees_with_interpn_and_gridded(self):
        # same data in meshgrid (interp2), ndgrid (interpn)
        # and ndgrid cell (griddedInterpolant) dress
        self.assertMat(
            "y=interpn([0 1 3],[0 1 2],[0 3 2;2 1 5;1 4 3],"
            "0.5,0.7,'makima');",
            [[1.4151472047179534]])
        self.assertMat(
            "F=griddedInterpolant({[0 1 3],[0 1 2]},"
            "[0 3 2;2 1 5;1 4 3],'makima'); y=F(0.5,0.7);",
            [[1.4151472047179534]])


if __name__ == "__main__":
    unittest.main()
