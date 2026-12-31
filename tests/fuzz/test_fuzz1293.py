#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1293 guard: polynomial/root family, deep pass (Lane 4).

Witness: fuzz/fuzz1293.py (seed 12931293) -- 5,469 cases, 14,114
compared elements.  Green with 0 mismatches (3,625 cases):
polyval/roots/poly constructed, conv/deconv incl. even-length 'same'
centering, polyder/polyint product and quotient forms, polyfit with
mu/S/delta, residue/residuez/tf2zp/zp2tf/cplxpair/mpoles/compan,
polyvalm/polyeig/conv2/convn, single class kept by
polyval/roots/poly/conv/conv2.  Step 1218's four defect classes
spot-check closed and are not recounted.
Defects (documented MATLAB semantics, MathWorks pages read this run):
D01 polydiv undefined, documented since R2024a (240/240);
D02 polyfit S.rsquared missing, since R2024a (80/80);
D03 polyfit Normalize name-value rejected, since R2026b (120/120);
D04 conv integer inputs stay integer and saturate instead of
documented conversion to double (240/240);
D05 single dropped to double by polyder/polyint/polyfit/deconv/convn
(70/70); D06 cplxpair empty input raw reshape error (22/30).
Oracle-uncertain, not defects, not pinned here: empty coefficient
vectors, polyfit degree >= points, conv empty operand values,
deconv column orientation, polyval class with only p single, single
class of compan/cplxpair/residue/polyvalm/polyeig.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    return mr.run_source(src).env[var]


def num(src):
    v = val(src)
    data = getattr(v, "data", v)
    if isinstance(data, memoryview):
        data = np.asarray(data)
    return np.asarray(data, dtype=float)


def cls(src):
    v = val(src)
    return getattr(v, "data", v)


class TestPolyGreen1293(unittest.TestCase):
    def test_eval_roots_conv(self):
        np.testing.assert_allclose(
            num("y=polyval([1 -6 11 -6],2.5);"), [[-0.375]])
        np.testing.assert_allclose(
            num("y=sort(roots([1 -6 11 -6]));"), [[1], [2], [3]])
        np.testing.assert_allclose(
            num("y=conv([1 2 3 4],[1 1],'same');"), [[3, 5, 7, 4]])
        np.testing.assert_allclose(
            num("[q,r]=deconv([2 7 4 9],[1 0 1]); y=[q r];"),
            [[2, 7, 0, 0, 2, 2]])

    def test_der_int_fit(self):
        np.testing.assert_allclose(num("y=polyder([1 0 -1],[10 2]);"),
                                   [[30, 4, -10]])
        np.testing.assert_allclose(num("y=polyint([3 2 1],5);"),
                                   [[1, 1, 1, 5]])
        np.testing.assert_allclose(
            num("[p,S,mu]=polyfit([0 1 2 3],[1 3 7 13],2); y=mu;"),
            [[1.5], [1.2909944487358056]])
        self.assertEqual(cls("y=class(conv(single([1 2]),[1 1]));"),
                         "single")

    def test_residue_cplxpair_compan(self):
        np.testing.assert_allclose(
            num("[r,p,k,e]=residue([1 1 1],[1 -5 8 -4]); y=[r p e];"),
            [[-2, 2, 1], [7, 2, 2], [3, 1, 1]])
        got = val("y=cplxpair([3;1+2i;1-2i;-1]);")
        data = np.asarray(getattr(got, "data", got), dtype=complex)
        np.testing.assert_allclose(
            data, [[1 - 2j], [1 + 2j], [-1], [3]])
        np.testing.assert_allclose(num("y=compan([1 -6 11 -6]);"),
                                   [[6, -11, 6], [1, 0, 0], [0, 1, 0]])


class TestPolyDefects1293(unittest.TestCase):
    @unittest.expectedFailure
    def test_d01_polydiv(self):
        np.testing.assert_allclose(
            num("[q,r]=polydiv([2 7 4 9],[1 0 1]); y=[q r];"),
            [[2, 7, 0, 0, 2, 2]])
        np.testing.assert_allclose(num("y=exist('polydiv');"), [[5]])

    @unittest.expectedFailure
    def test_d02_rsquared(self):
        # y = [1 2 3 5] on x = 0..3, degree 1: R^2 = 1 - 0.3/8.75
        np.testing.assert_allclose(
            num("[p,S]=polyfit([0 1 2 3],[1 2 3 5],1); y=S.rsquared;"),
            [[1 - 0.3 / 8.75]])

    @unittest.expectedFailure
    def test_d03_normalize(self):
        np.testing.assert_allclose(
            num("[p,S,mu]=polyfit([0 1 2 3],[1 2 3 5],1,"
                "Normalize=false); y=[p mu.'];"),
            [[1.3, 0.8, 0, 1]])

    @unittest.expectedFailure
    def test_d04_conv_integer_double(self):
        np.testing.assert_allclose(
            num("y=conv(uint8([200]),uint8([200]));"), [[40000]])
        self.assertEqual(cls("y=class(conv(int8([1 2]),int8([1 1])));"),
                         "double")

    @unittest.expectedFailure
    def test_d05_single_dropped(self):
        for expr in ["polyder(single([1 2 3]))",
                     "polyint(single([1 2]))",
                     "polyfit(single([0 1 2]),single([1 3 7]),2)",
                     "deconv(single([1 2 3]),single([1 1]))",
                     "convn(single([1 2]),[1 1])"]:
            self.assertEqual(cls(f"y=class({expr});"), "single", expr)

    @unittest.expectedFailure
    def test_d06_cplxpair_empty(self):
        np.testing.assert_allclose(num("y=isempty(cplxpair([]));"), [[1]])


if __name__ == "__main__":
    unittest.main()
