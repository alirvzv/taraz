#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1230 (Lane 1, compat): descriptive-statistics defects
D01-D05 of fuzz1224 closed by ext_compat1230 (mr.py untouched).

Witness: fuzz/fuzz1224.py, seed 12241224, same script before
and after: 1,536 cases, mismatches 156 -> 0 (D01 30, D02 30,
D03 36, D04 30, D05 30, all to zero). Builtins 7,365 -> 7,375
(nanmean/nanmedian/nanstd/nanvar/nansum/nanmin/nanmax/
nanquantile/nancov/tiedrank are new; the rest are wrappers
delegating to the previous implementation). Semantics are
the documented MATLAB forms; Octave 8.4 on this machine has
no statistics package, so there is no live second reference
for the nan* family.
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


def num(src):
    return np.asarray(val(src), dtype=float)


class TestLinearIndex1230(unittest.TestCase):
    def test_d01_max_min_all_linear(self):
        r = mr.run_source("[y,j]=max([1,5;3,2],[],'all','linear');")
        self.assertEqual(np.asarray(r.env["y"])[0, 0], 5)
        self.assertEqual(np.asarray(r.env["j"])[0, 0], 3)
        r = mr.run_source("[y,j]=min([2,1;1,3],[],'all','linear');")
        self.assertEqual(np.asarray(r.env["y"])[0, 0], 1)
        # First occurrence in column-major order.
        self.assertEqual(np.asarray(r.env["j"])[0, 0], 2)

    def test_d01_vecdim_linear(self):
        r = mr.run_source("[y,j]=max([1,9;8,2],[],[1,2],'linear');")
        self.assertEqual(np.asarray(r.env["y"])[0, 0], 9)
        self.assertEqual(np.asarray(r.env["j"])[0, 0], 3)

    def test_d01_nan_default_omit_and_includenan(self):
        # MATLAB max/min default nanflag is 'omitnan'.
        r = mr.run_source("[y,j]=max([1,nan,3],[],'all','linear');")
        self.assertEqual(np.asarray(r.env["y"])[0, 0], 3)
        self.assertEqual(np.asarray(r.env["j"])[0, 0], 3)
        r = mr.run_source(
            "[y,j]=max([1,nan,3],[],'all','includenan','linear');")
        self.assertTrue(np.isnan(np.asarray(r.env["y"])[0, 0]))
        self.assertEqual(np.asarray(r.env["j"])[0, 0], 2)

    def test_d01_scalar_dim_linear_documented(self):
        # Step 1510 correction: MathWorks documents
        # [M,I] = max(A,[],2,"linear"); the step-1230
        # premise that scalar-dim 'linear' errors was wrong.
        r = mr.run_source("[y,j]=max([1,5;3,2],[],1,'linear');")
        self.assertTrue(np.array_equal(
            np.asarray(r.env["j"], dtype=float),
            np.array([[2.0, 3.0]])))

    def test_d01_plain_forms_unchanged(self):
        self.assertTrue(np.array_equal(
            num("y=max([1,5],[3,2]);"), np.array([[3.0, 5.0]])))
        r = mr.run_source("[y,j]=max([1,5;3,2]);")
        self.assertTrue(np.array_equal(
            np.asarray(r.env["j"], dtype=float),
            np.array([[2.0, 1.0]])))


class TestOuttype1230(unittest.TestCase):
    def test_d02_values_all_outtypes(self):
        for outtype in ("double", "native", "default"):
            self.assertTrue(np.array_equal(
                num(f"y=sum([1,2;3,4],1,'{outtype}');"),
                np.array([[4.0, 6.0]])))
            self.assertEqual(
                num(f"y=sum([1,2;3,4],'all','{outtype}');")[0, 0],
                10)
            self.assertTrue(np.array_equal(
                num(f"y=cumsum([1,2,3],2,'{outtype}');"),
                np.array([[1.0, 3.0, 6.0]])))
        self.assertTrue(np.array_equal(
            num("y=prod([2,3;4,5],2,'double');"),
            np.array([[6.0], [20.0]])))

    def test_d02_native_class_and_saturation(self):
        self.assertEqual(
            val("y=class(sum(uint8([200,200]),'native'));"),
            "uint8")
        self.assertEqual(num("y=sum(uint8([200,200]),'native');")
                         [0, 0], 255)
        self.assertEqual(
            val("y=class(cumsum(int32([1,2]),'native'));"),
            "int32")
        self.assertEqual(
            val("y=class(sum(single([1,2]),'native'));"),
            "single")

    def test_d02_default_and_double_class(self):
        self.assertEqual(
            val("y=class(sum(single([1,2]),'default'));"),
            "single")
        self.assertEqual(
            val("y=class(sum(int32([1,2]),'default'));"),
            "double")
        self.assertEqual(
            val("y=class(cumsum(single([1,2]),'double'));"),
            "double")
        self.assertEqual(
            val("y=class(cumprod(int32([2,3]),'native'));"),
            "int32")

    def test_d02_plain_forms_unchanged(self):
        self.assertEqual(num("y=sum([1,2;3,4],1);")[0, 0], 4)
        self.assertTrue(np.array_equal(
            num("y=cumsum([1,2,3]);"), np.array([[1.0, 3.0, 6.0]])))


class TestNanFamily1230(unittest.TestCase):
    def test_d03_scalar_forms(self):
        self.assertEqual(num("y=nanmean([1,NaN,3]);")[0, 0], 2)
        self.assertEqual(num("y=nanmedian([1,NaN,3,5]);")[0, 0], 3)
        self.assertAlmostEqual(
            num("y=nanstd([1,NaN,3]);")[0, 0], np.sqrt(2))
        self.assertEqual(num("y=nanvar([1,NaN,3],1);")[0, 0], 1)
        self.assertEqual(num("y=nansum([1,NaN,3]);")[0, 0], 4)
        self.assertEqual(num("y=nansum([NaN,NaN]);")[0, 0], 0)
        self.assertEqual(num("y=nanmin([1,NaN,3]);")[0, 0], 1)
        self.assertEqual(num("y=nanmax([1,NaN,3]);")[0, 0], 3)
        self.assertEqual(
            num("y=nanquantile([1,NaN,3],0.5);")[0, 0], 2)

    def test_d03_dim_forms(self):
        self.assertTrue(np.array_equal(
            num("y=nanmean([1,NaN;3,4],1);"),
            np.array([[2.0, 4.0]])))
        self.assertTrue(np.array_equal(
            num("y=nansum([1,NaN;3,4],2);"),
            np.array([[1.0], [7.0]])))
        self.assertTrue(np.allclose(
            num("y=nanstd([1,2;3,NaN],0,1);"),
            np.array([[np.sqrt(2), 0.0]])))

    def test_d03_nanminmax_index_and_two_array(self):
        r = mr.run_source("[y,j]=nanmax([1,NaN,3]);")
        self.assertEqual(np.asarray(r.env["y"])[0, 0], 3)
        self.assertEqual(np.asarray(r.env["j"])[0, 0], 3)
        self.assertTrue(np.array_equal(
            num("y=nanmin([1,NaN],[2,3]);"),
            np.array([[1.0, 3.0]])))
        self.assertTrue(np.array_equal(
            num("y=nanmax([1,NaN],[2,3]);"),
            np.array([[2.0, 3.0]])))

    def test_d03_nancov_row_and_pair_removal(self):
        self.assertTrue(np.allclose(
            num("y=nancov([1,2;NaN,3;4,5]);"),
            np.array([[4.5, 4.5], [4.5, 4.5]])))
        self.assertTrue(np.allclose(
            num("y=nancov([1,2,NaN],[3,5,7]);"),
            np.array([[0.5, 1.0], [1.0, 2.0]])))
        self.assertEqual(num("y=nancov([1,2,3]);")[0, 0], 1)


class TestTiedrank1230(unittest.TestCase):
    def test_d04_average_ranks(self):
        self.assertTrue(np.array_equal(
            num("y=tiedrank([10,20,20,30]);"),
            np.array([[1.0, 2.5, 2.5, 4.0]])))
        self.assertTrue(np.array_equal(
            num("y=tiedrank([5,5,5]);"),
            np.array([[2.0, 2.0, 2.0]])))

    def test_d04_matrix_columns_and_dim(self):
        self.assertTrue(np.array_equal(
            num("y=tiedrank([3,1;2,2]);"),
            np.array([[2.0, 1.0], [1.0, 2.0]])))
        self.assertTrue(np.array_equal(
            num("y=tiedrank([3,1;2,2],2);"),
            np.array([[2.0, 1.0], [1.5, 1.5]])))

    def test_d04_nan_rank_is_nan(self):
        got = num("y=tiedrank([1,NaN,1]);")
        self.assertEqual(got[0, 0], 1.5)
        self.assertTrue(np.isnan(got[0, 1]))
        self.assertEqual(got[0, 2], 1.5)


class TestOmitmissing1230(unittest.TestCase):
    def test_d05_six_functions(self):
        self.assertEqual(
            num("y=mean([1,NaN,3],'omitmissing');")[0, 0], 2)
        self.assertEqual(
            num("y=median([1,NaN,3],'omitmissing');")[0, 0], 2)
        self.assertAlmostEqual(
            num("y=std([1,NaN,3],0,'omitmissing');")[0, 0],
            np.sqrt(2))
        self.assertEqual(
            num("y=var([1,NaN,3],0,'omitmissing');")[0, 0], 2)
        self.assertEqual(
            num("y=sum([1,NaN,3],'omitmissing');")[0, 0], 4)
        self.assertEqual(
            num("y=prod([2,NaN,3],'omitmissing');")[0, 0], 6)

    def test_d05_dim_and_all_forms(self):
        self.assertTrue(np.array_equal(
            num("y=mean([1,NaN;3,4],2,'omitmissing');"),
            np.array([[1.0], [3.5]])))
        self.assertEqual(
            num("y=sum([1,NaN;3,4],'all','omitmissing');")[0, 0],
            8)

    def test_d05_plain_forms_unchanged(self):
        self.assertEqual(num("y=mean([1,2,3]);")[0, 0], 2)
        self.assertTrue(np.isnan(num("y=mean([1,NaN,3]);")[0, 0]))
        self.assertEqual(
            num("y=mean([1,NaN,3],'omitnan');")[0, 0], 2)


if __name__ == "__main__":
    unittest.main()
