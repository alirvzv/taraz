#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1062 guard: interpolation family, second pass.

Witness: fuzz/fuzz1062.py (seed 10621062) -- 863 runs, 12,426
cases (elements), 342 mismatches, all in the three defect classes
D1-D3 below; the rest of the family (interp1 all nine methods with
default/'extrap'/scalar extrapolation, complex values, matrix Y,
xq shape, NaN-in-v locality and spline global NaN, interp2/
interpn/interp3 linear/nearest/spline/cubic, interp2 refinement
and extrapval, griddedInterpolant 1-D all methods with
nearest/none/clip extrapolation, griddata/scatteredInterpolant
linear/nearest/natural/cubic/v4 properties and extrapolation
modes, spline clamped and row-matrix, pchip/makima pp forms,
fnder/fnint/fnval, mkpp/unmkpp, interpft incl. dim and complex,
17 documented errors) had 0 mismatches.
Oracle: documented MATLAB semantics computed independently in
Python, SciPy where semantics coincide (Octave/MATLAB not on this
machine); see fuzz/fuzz1062.py header for the contract list.
Interpolation was last fuzzed at step 298; its D1/D2 (non-2D
griddedInterpolant, 3-D scatteredInterpolant) have since closed.

TestInterpGreen pins correct behaviour.
TestInterpDefects1062 pins D1-D3 as expectedFailure:
  D1 griddedInterpolant uses meshgrid orientation where MATLAB
     documents ndgrid: F=griddedInterpolant({[0 1 2],[0 1]},
     [0 10;1 11;2 12]) errors demanding V 2x3 (MATLAB: V is
     [numel(x) numel(y)] = 3x2, F(0.5,0.5)=5.5); the V-only form
     transposes the grid the same way, 3-D cell form likewise,
     and the full-grid query F({xq,yq}) does not return
     [numel(xq) numel(yq)] (192 fuzz cases).
  D2 interp1(v,xq,method) rejects the method argument:
     interp1([0 1 4 9],1.5,'pchip') errors on v rows, although
     the v-only form with method/extrapolation is documented
     (54 fuzz cases; v-only without method works).
  D3 interp2 'makima' deviates from tensor-product modified
     Akima (bicubic Hermite with makima node slopes), which
     interpn 'makima' matches exactly on the same data:
     interp2([0 1 3],[0 1 2],[0 2 1;3 1 4;2 5 3],0.5,0.7,'makima')
     gives 1.41165194, tensor makima (and interpn) 1.41514720
     (96/96 fuzz cases).
"""
import unittest

import numpy as np

import mr


def val(src, name="y"):
    return mr.run_source(src).env[name]


class TestInterpGreen(unittest.TestCase):
    def assertMat(self, src, expected):
        got = np.asarray(val(src), dtype=float)
        exp = np.asarray(expected, dtype=float)
        self.assertEqual(got.shape, exp.shape, src)
        np.testing.assert_allclose(got, exp, rtol=1e-9, atol=1e-9,
                                   equal_nan=True)

    def test_interp1_methods(self):
        self.assertMat("y=interp1([0 1 2],[0 1 4],0.5,'pchip');", [[0.3125]])
        self.assertMat("y=interp1([0 1 2],[0 1 4],0.5,'spline');", [[0.25]])
        self.assertMat("y=interp1([0 2],[0 4],1,'nearest');", [[4.0]])
        self.assertMat("y=interp1([0 1 2],[10 20 30],1.5,'next');", [[30.0]])
        self.assertMat("y=interp1([0 1 2],[10 20 30],1.5,'previous');",
                       [[20.0]])
        self.assertMat("y=interp1([0 1 2],[0 1 4],[-1 3],'linear',99);",
                       [[99.0, 99.0]])
        self.assertMat("y=interp1([0 1 4 9],1.5);", [[0.5]])

    def test_interp1_nan_locality(self):
        self.assertMat(
            "y=interp1([0 1 2 3],[0 1 NaN 27],[0 0.5 1.5 3],'linear');",
            [[0.0, 0.5, np.nan, 27.0]])

    def test_interp2_interpn(self):
        self.assertMat(
            "y=interp2([0 1 2],[0 1],[0 1 2;10 11 12],0.5,0.5);", [[5.5]])
        self.assertMat(
            "y=interpn([0 1 2],[0 1],[0 10;1 11;2 12],0.5,0.5);", [[5.5]])
        self.assertMat("y=interp2([0 1;2 3],1);",
                       [[0, 0.5, 1], [1, 1.5, 2], [2, 2.5, 3]])
        self.assertMat(
            "y=interpn([0 1 3],[0 1 2],[0 3 2;2 1 5;1 4 3],0.5,0.7,'makima');",
            [[1.4151472047179534]])

    def test_gridded_1d_and_scattered(self):
        self.assertMat(
            "F=griddedInterpolant([0 1 2],[0 1 4],'pchip','none');"
            " y=F([-1 0.5 3]);",
            [[np.nan, 0.3125, np.nan]])
        self.assertMat(
            "F=griddedInterpolant([0 1 2],[0 1 4],'linear','clip');"
            " y=F([-1 0.5 3]);",
            [[0.0, 0.5, 4.0]])
        self.assertMat(
            "F=scatteredInterpolant([0;1;0;0],[0;0;1;0],[0;0;0;1],"
            "[1;2;3;4]); y=F(0.1,0.1,0.1);",
            [[1.6]])
        self.assertMat(
            "y=griddata([0 1 0 1],[0 0 1 1],[0 1 2 3],0.5,0.5,'natural');",
            [[1.5]])

    def test_pp_forms(self):
        self.assertMat("pp=spline([0 1 2],[0 0 1 4 0]); y=ppval(pp,0.5);",
                       [[0.125]])
        self.assertMat("y=spline([0 1 2],[0 1 4;10 11 12],0.5);",
                       [[0.25], [10.5]])
        self.assertMat(
            "pp=pchip([0 1 2],[0 1 4]); y=ppval(fnder(pp),0.5);",
            [[1.125]])
        self.assertMat(
            "pp=pchip([0 1 2],[0 1 4]); y=ppval(fnint(pp),2);",
            [[2.6666666666666665]])
        self.assertMat("y=interpft([1 2 3],6);",
                       [[1.0, 1.0, 2.0, 3.0, 3.0, 2.0]])

    def test_errors(self):
        for src in ("y=interp1([0 1 1],[0 1 2],1);",
                    "y=interp1([0 1 2],[0 1 4],1,'bogus');",
                    "y=griddata([0 1 0],[0 0 1],[1 2 3],0.1,0.1,'bogus');",
                    "y=interpft([1 2 3],0);"):
            with self.assertRaises(mr.EvalError, msg=src):
                val(src)


class TestInterpDefects1062(unittest.TestCase):
    def assertMat(self, src, expected):
        got = np.asarray(val(src), dtype=float)
        exp = np.asarray(expected, dtype=float)
        self.assertEqual(got.shape, exp.shape, src)
        np.testing.assert_allclose(got, exp, rtol=1e-9, atol=1e-9,
                                   equal_nan=True)

    def test_d1_gridded_ndgrid(self):
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},[0 10;1 11;2 12]);"
            " y=F(0.5,0.5);",
            [[5.5]])

    def test_d1_gridded_vonly_orientation(self):
        # V(i,j)=10*(i-1)+(j-1) on grid x=1:2, y=1:3 -> F(1.5,2)=6
        self.assertMat(
            "F=griddedInterpolant([0 1 2;10 11 12]); y=F(1.5,2);",
            [[6.0]])

    def test_d1_gridded_fullgrid_query(self):
        self.assertMat(
            "F=griddedInterpolant({[0 1 2],[0 1]},[0 10;1 11;2 12]);"
            " y=F({[0.5 1.5],[0.5 0.75]});",
            [[5.5, 8.0], [6.5, 9.0]])

    def test_d2_interp1_vonly_method(self):
        self.assertMat("y=interp1([0 1 4 9],1.5,'pchip');",
                       [[0.3125]])

    def test_d3_interp2_makima_tensor(self):
        self.assertMat(
            "y=interp2([0 1 3],[0 1 2],[0 2 1;3 1 4;2 5 3],0.5,0.7,"
            "'makima');",
            [[1.4151472047179534]])


if __name__ == "__main__":
    unittest.main()
