#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1051 guard: rounding / remainder family (Lane 2).

Witness: fuzz/fuzz1051.py (seed 10511051) -- 3,161 cases, 270
mismatches, all in the single defect class D1 below; the rest of
the family (round incl. ties away from zero, round(X,N) incl.
negative N and N=+-50, round 'significant'/'decimals' types,
floor/ceil/fix, complex componentwise rounding, NaN/Inf, empty
shapes, mod/rem incl. zero divisor, infinite dividend/divisor,
scalar and implicit expansion, sign real and complex, gcd/lcm
incl. zeros, negatives, scalar expansion and the [G,C,D]=gcd
Bezout identity, documented errors) had 0 mismatches.  Oracle:
documented MATLAB semantics (MathWorks reference pages; round
page checked directly for type/TieBreaker syntax) computed
independently in Python.  Octave is not available to this lane,
so no Octave oracle.

TestRoundingGreen pins correct behaviour.
TestRoundingDefects1051 pinned D1 as expectedFailure; step 1056
(lane 1) implemented it and the pins now pass as plain tests:
  D1 round(...,TieBreaker=direction) was not implemented: every
     one of the 270 fuzz cases using it (all six documented
     directions fromzero/tozero/even/odd/plusinf/minusinf, with
     and without N) errored instead of breaking ties as
     documented (MathWorks round page, TieBreaker added
     R2022a).  Same fuzz script after the fix: 3161 cases,
     0 mismatches.
"""
import unittest

import numpy as np

import mr


def val(src, name="y"):
    return mr.run_source(src).env[name]


def assert_arr(case, src, expected):
    got = np.asarray(val(src))
    exp = np.asarray(expected, dtype=complex if np.iscomplexobj(expected)
                     else float)
    case.assertEqual(got.shape, exp.shape, src)
    case.assertTrue(
        np.allclose(got.astype(complex), exp.astype(complex),
                    equal_nan=True), src)


class TestRoundingGreen(unittest.TestCase):
    def test_round_ties_away_from_zero(self):
        assert_arr(self, "y=round([2.5 -2.5 0.5 -0.5 2.4 -2.6])",
                   [[3, -3, 1, -1, 2, -3]])

    def test_round_n_and_types(self):
        assert_arr(self, "y=round(863178137,-2)", [[863178100]])
        assert_arr(self, "y=round(pi,3)", [[3.142]])
        assert_arr(self, "y=round([1253 1.345 120.44],2,'significant')",
                   [[1300, 1.3, 120]])
        assert_arr(self, "y=round(3132,2,'significant')", [[3100]])
        assert_arr(self, "y=round(1.2345,2,'decimals')", [[1.23]])

    def test_floor_ceil_fix(self):
        assert_arr(self, "y=floor([-1.5 1.5])", [[-2, 1]])
        assert_arr(self, "y=ceil([-1.5 1.5])", [[-1, 2]])
        assert_arr(self, "y=fix([-1.9 1.9])", [[-1, 1]])

    def test_complex_componentwise(self):
        assert_arr(self, "y=round(2.5-3.5i)", [[3 - 4j]])
        assert_arr(self, "y=floor(1.5-2.5i)", [[1 - 3j]])

    def test_nan_inf_empty(self):
        assert_arr(self, "y=floor([NaN Inf -Inf])",
                   [[np.nan, np.inf, -np.inf]])
        self.assertEqual(np.asarray(val("y=round(zeros(0,3))")).shape,
                         (0, 3))

    def test_mod_rem_signs(self):
        assert_arr(self, "y=mod([3 -3 3 -3],[2 2 -2 -2])",
                   [[1, 1, -1, -1]])
        assert_arr(self, "y=rem([3 -3 3 -3],[2 2 -2 -2])",
                   [[1, -1, 1, -1]])
        assert_arr(self, "y=mod(5,0)", [[5]])
        assert_arr(self, "y=rem(5,0)", [[np.nan]])
        assert_arr(self, "y=rem(-3,Inf)", [[-3]])

    def test_implicit_expansion(self):
        assert_arr(self, "y=mod([1;2;3],[2 3])",
                   [[1, 1], [0, 2], [1, 0]])

    def test_sign(self):
        assert_arr(self, "y=sign([-2 0 3 NaN])",
                   [[-1, 0, 1, np.nan]])
        assert_arr(self, "y=sign(3+4i)", [[0.6 + 0.8j]])

    def test_gcd_lcm(self):
        assert_arr(self, "y=[gcd(0,0) gcd(0,-5) lcm(0,5) lcm(-4,6)]",
                   [[0, 5, 0, 12]])
        g, c, d = np.asarray(
            val("[g,c,d]=gcd(30,18); y=[g c d]"), dtype=float).ravel()
        self.assertEqual(g, 6)
        self.assertEqual(30 * c + 18 * d, g)

    def test_documented_errors(self):
        for src in ["y=round([1.5 2.5],1.5)",
                    "y=round(1.5,0,'significant')",
                    "y=round(1.5,1,'bogus')",
                    "y=mod(3+4i,2)", "y=rem(3,2+1i)",
                    "y=mod([1 2],[1 2 3])",
                    "y=gcd(2.5,5)", "y=lcm(5,1.5)", "y=gcd(3+4i,2)"]:
            with self.assertRaises(Exception, msg=src):
                val(src)


class TestRoundingDefects1051(unittest.TestCase):
    def test_d1_tiebreaker_directions(self):
        # Documented (MathWorks round page): X = -2.5:1:2.5 ties.
        assert_arr(self, 'y=round([-2.5 -1.5 -0.5 0.5 1.5 2.5],'
                         'TieBreaker="even")',
                   [[-2, -2, 0, 0, 2, 2]])
        assert_arr(self, 'y=round([-2.5 -1.5 -0.5 0.5 1.5 2.5],'
                         'TieBreaker="odd")',
                   [[-3, -1, -1, 1, 1, 3]])
        assert_arr(self, 'y=round([-2.5 -1.5 -0.5 0.5 1.5 2.5],'
                         'TieBreaker="plusinf")',
                   [[-2, -1, 0, 1, 2, 3]])
        assert_arr(self, 'y=round([-2.5 -1.5 -0.5 0.5 1.5 2.5],'
                         'TieBreaker="minusinf")',
                   [[-3, -2, -1, 0, 1, 2]])
        assert_arr(self, 'y=round([-2.5 -1.5 -0.5 0.5 1.5 2.5],'
                         'TieBreaker="tozero")',
                   [[-2, -1, 0, 0, 1, 2]])
        assert_arr(self, 'y=round([-2.5 -1.5 -0.5 0.5 1.5 2.5],'
                         'TieBreaker="fromzero")',
                   [[-3, -2, -1, 1, 2, 3]])

    def test_d1_tiebreaker_with_n(self):
        assert_arr(self, 'y=round(2.015,2,TieBreaker="even")', [[2.02]])
        assert_arr(self, 'y=round(1.25,1,TieBreaker="even")', [[1.2]])


if __name__ == "__main__":
    unittest.main()
