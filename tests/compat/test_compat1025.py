#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1025 guard (Lane 1): close the two measured defect classes
of step 1021 in mr.py core.

Witness: the unchanged fuzz/fuzz1021.py (seed 10211021, 2,151
cases) went from 26 mismatches to 0 after the fix:
  D1 conv 'same' ignored the orientation of u (10/56 'same'
     cases): MATLAB documents 'same' as the central part of the
     same size as u, so conv([1;2;3],[1 1],'same') is the column
     [3;5;3], not the row [3 5 3].
  D2 residue dropped a zero direct term (6/90 forward + 10/90
     inverse cases): documented length(k) = length(b) -
     length(a) + 1, so residue([0 2],[1 -5]) gives k = [0], not
     []; the inverse keeps the leading zero of the rebuilt
     numerator, residue([2],[5],[0]) giving b = [0 2], and with
     an empty k the numerator still keeps length(a) - 1
     coefficients, leading zero included when the residues sum
     to zero.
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


class TestConvSameOrientation1025(unittest.TestCase):
    def test_same_column_u_row_v(self):
        assert_arr(self, "x=conv([1;2;3],[1 1],'same')",
                   [[3], [5], [3]])

    def test_same_row_u_column_v(self):
        assert_arr(self, "x=conv([1 2 3],[1;1],'same')", [[3, 5, 3]])

    def test_same_both_column_and_both_row(self):
        assert_arr(self, "x=conv([1;2;3],[1;1],'same')",
                   [[3], [5], [3]])
        assert_arr(self, "x=conv([1 2 3],[1 1],'same')", [[3, 5, 3]])

    def test_same_size_is_size_of_u(self):
        # Longer v than u: still exactly size(u), orientation of u.
        assert_arr(self, "x=conv([1;2],[1 1 1 1],'same')", [[3], [3]])
        assert_arr(self, "x=conv([2],[1;1],'same')", [[2]])
        assert_arr(self, "x=size(conv([1;2;3;4],[1 1],'same'))",
                   [[4, 1]])

    def test_full_and_valid_orientation_unchanged(self):
        assert_arr(self, "x=conv([1;2],[1;-1])", [[1], [1], [-2]])
        assert_arr(self, "x=conv([1;2],[1 -1])", [[1, 1, -2]])
        assert_arr(self, "x=conv([1 2 3],[1 1],'valid')", [[3, 5]])


class TestResidueZeroDirectTerm1025(unittest.TestCase):
    def test_forward_zero_direct_term_kept(self):
        assert_arr(self, "[r,p,k]=residue([0 2],[1 -5]);x=k", [[0]])
        assert_arr(self, "[r,p,k]=residue([0 2],[1 -5]);x=r", [[2]])
        assert_arr(self, "[r,p,k]=residue([0],[1]);x=k", [[0]])
        assert_arr(self, "[r,p,k]=residue([0 0],[1 -5]);x=k", [[0]])

    def test_forward_direct_term_length_formula(self):
        # length(k) = length(b) - length(a) + 1, zeros included.
        assert_arr(self, "[r,p,k]=residue([0 0 3 1],[1 1]);x=k",
                   [[0, 0, 3]])
        assert_arr(self, "[r,p,k]=residue([3 1],[1 1]);x=k", [[3]])
        assert_arr(self, "[r,p,k]=residue([2 0 0 1 0],[1 0 1]);x=k",
                   [[2, 0, -2]])

    def test_forward_proper_direct_term_still_empty(self):
        k = val("[r,p,k]=residue([1 1],[1 3 2]);x=k")
        self.assertEqual(np.asarray(k).shape, (0, 0))

    def test_inverse_zero_direct_term_keeps_leading_zero(self):
        assert_arr(self, "[x,y]=residue([2],[5],[0])", [[0, 2]])
        assert_arr(self, "[x,y]=residue([2],[5],[0])", [[1, -5]], "y")
        assert_arr(self, "[x,y]=residue([2],[5],[0 0])", [[0, 0, 2]])
        assert_arr(self, "[x,y]=residue([-2],[-1],[0 3])", [[0, 3, 1]])

    def test_inverse_empty_k_keeps_numerator_length(self):
        # Residues summing to zero: b keeps length(a) - 1
        # coefficients with its leading zero.
        assert_arr(self, "[x,y]=residue([1;-1],[-1;-2],[])", [[0, 1]])
        assert_arr(self, "[x,y]=residue([0;1],[-1;-2],[])", [[1, 1]])

    def test_round_trip_zero_direct_term(self):
        assert_arr(
            self,
            "[r,p,k]=residue([0 2],[1 -5]);[x,y]=residue(r,p,k)",
            [[0, 2]])
        assert_arr(
            self,
            "[r,p,k]=residue([0 2],[1 -5]);[b,y]=residue(r,p,k);x=k",
            [[0]])


if __name__ == "__main__":
    unittest.main()
