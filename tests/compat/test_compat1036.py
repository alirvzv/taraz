#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1036 guard (Lane 1, compat): descriptive-statistics
defect classes D1-D7 found by fuzz/fuzz1036.py (1,325 cases,
156 mismatches) closed in mr.py; the same script now reports
0 mismatches.  Oracle: documented MATLAB semantics (MathWorks
reference pages; R2024a 'Weights' for mean/median) as recorded
in notes/fuzz/fuzz1036-fa.md.

  D1 mean/median 'Weights' name-value.
  D2 skewness/kurtosis flag [] = default flag 1.
  D3 [S,M] = std(...) second output (weighted mean).
  D4 skewness of a single-element slice is NaN.
  D5 mean outtype 'double'/'native'/'default'.
  D6 mean vecdim validated (implicit mean(A,w) retired).
  D7 quantile/prctile of [] follows the shape of p.
"""
import math
import unittest

import numpy as np

import mr


def val(src, name="y"):
    return np.asarray(mr.run_source(src).env[name], dtype=complex)


class TestCompat1036(unittest.TestCase):
    def assertArr(self, src, expected, name="y"):
        got, exp = val(src, name), np.asarray(expected, complex)
        self.assertEqual(got.shape, exp.shape, src)
        for a, b in zip(got.ravel(), exp.ravel()):
            if math.isnan(b.real):
                self.assertTrue(math.isnan(a.real), src)
            else:
                self.assertAlmostEqual(a.real, b.real, places=12,
                                       msg=src)
                self.assertAlmostEqual(a.imag, b.imag, places=12,
                                       msg=src)

    def test_d1_mean_weights(self):
        self.assertArr("y=mean([1 2 3],'Weights',[1 1 2]);", [[2.25]])
        self.assertArr("y=mean([1 2;3 4],2,'Weights',[1 3]);",
                       [[1.75], [3.75]])
        self.assertArr("y=mean([1 NaN 3],'omitnan','Weights',[1 5 1]);",
                       [[2]])
        self.assertArr("y=mean([1 2 3],'Weights',[0 0 0]);", [[np.nan]])
        self.assertArr("y=mean([1+2i 3+4i],'Weights',[1 3]);",
                       [[2.5 + 3.5j]])
        for src in ("y=mean([1 2 3],'Weights',[1 -1 1]);",
                    "y=mean([1 2 3],'Weights',[1 1]);",
                    "y=mean([1 2 3],'Weights');",
                    "y=median([1 2 3],'Weights',[1 NaN 1]);"):
            with self.assertRaises(mr.EvalError, msg=src):
                mr.run_source(src)

    def test_d1_median_weights(self):
        # equal weights = ordinary median, one-hot = hot element
        self.assertArr("y=median([1 2 3 4],'Weights',[1 1 1 1]);",
                       [[2.5]])
        self.assertArr("y=median([1 2 3],'Weights',[0 0 5]);", [[3]])
        self.assertArr("y=median([1 2;3 4],2,'Weights',[1 3]);",
                       [[2], [4]])
        self.assertArr("y=median([3 1 2],'Weights',[1 3 1]);", [[1]])
        self.assertArr("y=median([1 NaN 3],'omitnan','Weights',[1 9 1]);",
                       [[2]])
        self.assertArr("y=median([1 NaN 3],'Weights',[1 1 1]);",
                       [[np.nan]])

    def test_d2_flag_empty_is_default(self):
        self.assertArr("y=skewness([1 2 10],[]);",
                       [[0.6745554845457661]])
        self.assertArr("y=skewness([1 2 10],[]);",
                       val("y=skewness([1 2 10],1);"))
        self.assertArr("y=kurtosis([1 2 10;3 4 5],[],2);",
                       [[1.5], [1.5]])
        # std/var [] still means w = 0
        self.assertArr("y=std([1 2 3],[]);", [[1]])
        self.assertArr("y=var([1 2 3],[]);", [[1]])

    def test_d3_std_second_output(self):
        self.assertArr("[y,m]=std([1 2 3]);", [[1]])
        self.assertArr("[y,m]=std([1 2 3]);", [[2]], name="m")
        self.assertArr("[y,m]=std([1 2 3],[1 1 2]);",
                       [[0.82915619758885]])
        self.assertArr("[y,m]=std([1 2 3],[1 1 2]);", [[2.25]],
                       name="m")
        self.assertArr("[y,m]=std([1 2;3 4],0,2);",
                       [[math.sqrt(0.5)], [math.sqrt(0.5)]])
        self.assertArr("[y,m]=std([1 2;3 4],0,2);", [[1.5], [3.5]],
                       name="m")

    def test_d4_skewness_single_is_nan(self):
        self.assertArr("y=skewness([5]);", [[np.nan]])
        self.assertArr("y=skewness([5 NaN]);", [[np.nan]])
        self.assertArr("y=skewness([0.708 -0.83;NaN 1.247],1,1);",
                       [[np.nan, 0]])
        self.assertArr("y=kurtosis([5]);", [[np.nan]])

    def test_d5_mean_outtype(self):
        for src, exp in (("y=mean([1 2 3],'double');", [[2]]),
                         ("y=mean([1 2;3 4],1,'native');", [[2, 3]]),
                         ("y=mean([1 2;3 4],'all','default');", [[2.5]]),
                         ("y=mean([1 NaN 3],'omitnan','double');",
                          [[2]])):
            self.assertArr(src, exp)
        with self.assertRaises(mr.EvalError):
            mr.run_source("y=mean([1 2 3],'single');")

    def test_d6_mean_vecdim_validated(self):
        for src in ("y=mean([1 2;3 4],[1 0]);",
                    "y=mean([1 2;3 4],[0 2]);",
                    "y=mean([1 2;3 4],[1 1.5]);",
                    "y=mean([1 2;3 4],[1 -1]);"):
            with self.assertRaises(mr.EvalError, msg=src):
                mr.run_source(src)
        # valid vecdim and explicit weighted forms still work
        self.assertArr("y=mean([1 2;3 4],[1 2]);", [[2.5]])
        self.assertArr("y=mean([1 2;3 4],[1 3],2);", [[1.75], [3.75]])

    def test_d7_quantile_empty_shape(self):
        self.assertArr("y=quantile([],[0.25 0.75]);",
                       [[np.nan, np.nan]])
        self.assertArr("y=quantile([],[0.25;0.75]);",
                       [[np.nan], [np.nan]])
        self.assertArr("y=prctile([],[25 75]);", [[np.nan, np.nan]])
        # non-empty empty shapes keep their documented form
        self.assertArr("y=quantile(zeros(0,3),0.5);",
                       [[np.nan, np.nan, np.nan]])


if __name__ == "__main__":
    unittest.main()
