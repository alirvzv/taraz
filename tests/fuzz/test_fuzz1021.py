#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1021 guard: polynomial family (Lane 2).

Witness: fuzz/fuzz1021.py (seed 10211021) -- 2,151 cases,
26 mismatches, all in the two defect classes D1-D2 below.  Oracle:
documented MATLAB semantics computed independently in Python/NumPy
(descending coefficients; roots column with leading zeros stripped;
polyder length-1 untrimmed but quotient numerator trimmed; conv
full orientation column only when both inputs column, scalar
counting as column, 'same' the central part with the size of u;
deconv r the length of u; polyfit S.df/S.normr and mu=[mean;std];
residue k empty iff length(b)<length(a), else
length(k)=length(b)-length(a)+1).  Octave is not on this machine
(`which octave` empty, 2026-12-29), so no Octave oracle this step.
Unverified, deliberately not pinned: empty coefficient vector for
polyval/roots/polyder/polyint/polyvalm (all error), polyval at Inf
with a leading zero (NaN), roots with NaN coefficients (error),
polyfit degree >= points (non-unique fit returned), conv with an
empty input, conv 'valid' orientation for mixed row/column inputs
(row returned for u column / v row, same root as D1 but not
documented), polyval delta magnitude.

TestPolynomialGreen pins correct behaviour.  TestPolynomialDefects1021
pinned D1-D2 as expectedFailure until step 1025 closed both
in mr.py core polynomial code; the pins are now ordinary tests:
  D1 conv 'same' ignores the orientation of u: conv([1;2;3],[1 1],
     'same') gives the row [3 5 3]; MATLAB documents 'same' as the
     central part of the same size as u, i.e. the column [3;5;3].
     10/56 random 'same' cases (every u-column/v-row case).
  D2 residue drops a zero direct term: [r,p,k]=residue([0 2],[1 -5])
     gives k=[] (0x0); documented length(k)=length(b)-length(a)+1=1
     gives k=[0].  Inverse residue([2],[5],[0]) likewise trims the
     leading zero of b, giving [2] instead of [0 2], so the pair
     does not round-trip.  6/90 forward + 10/90 inverse cases,
     every case whose direct term is exactly zero.
"""
import unittest

import numpy as np

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


def assert_arr(case, src, expected, name="x"):
    got = np.asarray(val(src, name), dtype=complex)
    exp = np.asarray(expected, dtype=complex)
    case.assertEqual(got.shape, exp.shape, src)
    case.assertTrue(np.allclose(got, exp, rtol=1e-7, atol=1e-9),
                    f"{src}: {got} != {exp}")


class TestPolynomialGreen(unittest.TestCase):
    def test_polyval(self):
        assert_arr(self, "x=polyval([1 0 -1],[0 1;2 3])", [[-1, 0], [3, 8]])
        assert_arr(self, "x=polyval([0 0 1],3)", [[1]])
        assert_arr(self, "x=polyval(5,[1 2])", [[5, 5]])

    def test_roots_poly(self):
        assert_arr(self, "x=sort(roots([1 -6 11 -6]))", [[1], [2], [3]])
        assert_arr(self, "x=size(roots([5]))", [[0, 1]])
        assert_arr(self, "x=poly([1 2 3])", [[1, -6, 11, -6]])
        assert_arr(self, "x=poly([1 2;3 4])", [[1, -5, -2]])
        assert_arr(self, "x=poly([])", [[1]])

    def test_polyder_polyint(self):
        assert_arr(self, "x=polyder([0 0 1 0])", [[0, 0, 1]])
        assert_arr(self, "x=polyder([5])", [[0]])
        assert_arr(self, "[x,y]=polyder([1 1],[1 -1])", [[-2]])
        assert_arr(self, "[x,y]=polyder([1 1],[1 -1])", [[1, -2, 1]], "y")
        assert_arr(self, "x=polyint([3 0],7)", [[1.5, 0, 7]])

    def test_conv_deconv(self):
        assert_arr(self, "x=conv([1;2],[1;-1])", [[1], [1], [-2]])
        assert_arr(self, "x=conv([1 2],[1;-1])", [[1, 1, -2]])
        assert_arr(self, "x=conv([1 2 3],[1 1],'same')", [[3, 5, 3]])
        assert_arr(self, "x=conv([1;2;3],[1;1],'same')", [[3], [5], [3]])
        assert_arr(self, "[x,y]=deconv([1 0 -1],[1 -1])", [[1, 1]])
        assert_arr(self, "[x,y]=deconv([1 0 -1],[1 -1])", [[0, 0, 0]], "y")
        assert_arr(self, "[x,y]=deconv([1 2],[1 0 1])", [[0]])
        assert_arr(self, "[x,y]=deconv([1 2],[1 0 1])", [[1, 2]], "y")

    def test_polyfit(self):
        assert_arr(self, "x=polyfit([0 1 2 3],[1 3 7 13],2)", [[1, 1, 1]])
        assert_arr(self, "[p,s,mu]=polyfit([0 2 4],[1 3 7],2);x=mu",
                   [[2], [2]])
        assert_arr(self, "[p,s]=polyfit([0 1 2 3],[1 2 2 4],1);x=s.df",
                   [[2]])
        with self.assertRaises(Exception):
            val("x=polyfit([0 1 2],[1 2 3],-1)")

    def test_residue(self):
        assert_arr(self, "[r,p,k]=residue([1 1],[1 3 2]);x=sort(p)",
                   [[-2], [-1]])
        assert_arr(self, "[r,p,k]=residue([3 1],[1 1]);x=k", [[3]])
        assert_arr(self, "[r,p,k]=residue([2 3],[1 2 1]);x=r", [[2], [1]])
        assert_arr(self, "[x,y]=residue([0;1],[-1;-2],[])", [[1, 1]])
        assert_arr(self, "[x,y]=residue([0;1],[-1;-2],[])", [[1, 3, 2]], "y")

    def test_polyvalm(self):
        assert_arr(self, "x=polyvalm([1 0 -1],[0 1;0 0])",
                   [[-1, 0], [0, -1]])
        assert_arr(self, "x=polyvalm([2],[1 2;3 4])", [[2, 0], [0, 2]])


class TestPolynomialDefects1021(unittest.TestCase):
    def test_d1_conv_same_orientation(self):
        # MATLAB: 'same' has the size of u -> column [3;5;3].
        assert_arr(self, "x=conv([1;2;3],[1 1],'same')", [[3], [5], [3]])

    def test_d2_residue_zero_direct_term_forward(self):
        # length(k) = length(b)-length(a)+1 = 1 -> k = [0], not [].
        assert_arr(self, "[r,p,k]=residue([0 2],[1 -5]);x=k", [[0]])

    def test_d2_residue_zero_direct_term_inverse(self):
        # Round-trip of the forward case: b keeps its leading zero.
        assert_arr(self, "[x,y]=residue([2],[5],[0])", [[0, 2]])

    def test_d1_conv_same_orientation_variants(self):
        # 'same' keeps the size of u in every orientation mix.
        assert_arr(self, "x=conv([1 2 3],[1;1],'same')", [[3, 5, 3]])
        assert_arr(self, "x=conv([1;2],[1 1 1],'same')", [[3], [3]])
        assert_arr(self, "x=conv(2,[1 1],'same')", [[2]])

    def test_d2_residue_zero_direct_term_variants(self):
        # length(k) = length(b)-length(a)+1, zeros kept at any count.
        assert_arr(self, "[r,p,k]=residue([0 0 2],[1 -5]);x=k",
                   [[0, 0]])
        assert_arr(self, "[r,p,k]=residue([0 3 1],[1 1]);x=k",
                   [[0, 3]])
        # Inverse: length(b) = length(a)-1+length(k), zeros kept;
        # empty k still gives length(a)-1 (zero residue sum).
        assert_arr(self, "[x,y]=residue([2],[5],[0 0])", [[0, 0, 2]])
        assert_arr(self, "[x,y]=residue([1;-1],[1;2],[])", [[0, -1]])


if __name__ == "__main__":
    unittest.main()
