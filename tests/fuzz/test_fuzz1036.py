#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1036 guard: descriptive statistics family (Lane 2).

Witness: fuzz/fuzz1036.py (seed 10361036) -- 1,325 cases, 156
mismatches, all in the seven defect classes D1-D7 below; the rest of
the family (mean/median/std/var/quantile/prctile/mode/skewness/
kurtosis with dim, vecdim, 'all', omitnan/includenan, var/std weight
vectors in MATLAB's population form, quantile n-form and
'Method','exact', mode [M,F,C], complex/logical/Inf/empty edges,
documented errors) had 0 mismatches.  Oracle: documented MATLAB
semantics (MathWorks reference pages read 2026-12-29; R2024a notes
for mean/median 'Weights') computed independently in Python/NumPy.
Octave is not available to this lane, so no Octave oracle.

TestStatsGreen pins correct behaviour.  TestStatsDefects1036Closed
pins D1-D7 as fixed (lane 1 closed all seven in mr.py; the same
fuzz script went 156 -> 0 mismatches):
  D1 mean/median 'Weights' (R2024a) rejected as unknown option.
     100/100 fuzz cases.
  D2 skewness/kurtosis flag [] treated as flag 0 (bias-corrected)
     instead of the default flag 1.  29 mismatches.
  D3 [S,M] = std(...) second output missing (var has it).
     10/10 two-output std cases.
  D4 skewness of a 1-element slice (incl. after NaN removal)
     returns 0 instead of NaN.  8 mismatches.
  D5 mean outtype ('double'/'native'/'default') rejected.
     4/4 cases.
  D6 mean vecdim not validated: [1 0], [0 2], [1 1.5] silently
     accepted (median/quantile/mode/skewness/std all error).
     3/4 cases ([1 -1] does error).
  D7 quantile/prctile of [] with row p returns column of NaNs
     instead of NaNs shaped like p.  2/3 cases.
"""
import math
import unittest

import numpy as np

import mr


def val(src, name="y"):
    return mr.run_source(src).env[name]


def assert_arr(case, src, expected, name="y"):
    got = np.asarray(val(src, name), dtype=complex)
    exp = np.asarray(expected, dtype=complex)
    case.assertEqual(got.shape, exp.shape, src)
    for a, b in zip(got.ravel(), exp.ravel()):
        for x, y in ((a.real, b.real), (a.imag, b.imag)):
            if math.isnan(y):
                case.assertTrue(math.isnan(x), f"{src}: {got} != {exp}")
            elif math.isinf(y):
                case.assertEqual(x, y, src)
            else:
                case.assertAlmostEqual(x, y, places=12, msg=src)


class TestStatsGreen(unittest.TestCase):
    def test_mean_median(self):
        assert_arr(self, "y=mean([1 2;3 4]);", [[2, 3]])
        assert_arr(self, "y=mean([1 2;3 4],2);", [[1.5], [3.5]])
        assert_arr(self, "y=mean([1 2;3 4],'all');", [[2.5]])
        assert_arr(self, "y=mean([1 NaN 3],'omitnan');", [[2]])
        assert_arr(self, "y=mean([1 NaN 3]);", [[np.nan]])
        assert_arr(self, "y=median([1 2 3 4]);", [[2.5]])
        assert_arr(self, "y=median([1 2;3 10],2,'omitnan');",
                   [[1.5], [6.5]])
        assert_arr(self, "y=median([1+10i 2 3]);", [[3]])
        assert_arr(self, "y=mean([true true false]);", [[2 / 3]])

    def test_std_var(self):
        assert_arr(self, "y=std([1 2 3]);", [[1]])
        assert_arr(self, "y=std([1 2 3],1);", [[math.sqrt(2 / 3)]])
        assert_arr(self, "y=var([1 2;3 4],0,2);", [[0.5], [0.5]])
        assert_arr(self, "y=var([1 NaN 3],0,'omitnan');", [[2]])
        # weight vector: normalised, population form (no correction)
        assert_arr(self, "y=var([1 2 3],[1 1 2]);", [[0.6875]])
        assert_arr(self, "y=std([1 2 3],[1 1 2]);",
                   [[0.82915619758885]])
        assert_arr(self, "y=var([1 2 3],[0 0 1]);", [[0]])
        assert_arr(self, "[y,m]=var([1 2 3],[1 1 2]);", [[0.6875]])
        assert_arr(self, "[y,m]=var([1 2 3],[1 1 2]);", [[2.25]],
                   name="m")
        assert_arr(self, "y=var([1+1i 2+2i]);", [[1]])

    def test_quantile_prctile(self):
        assert_arr(self, "y=quantile([1 2 3 4],0.25);", [[1.5]])
        assert_arr(self, "y=quantile([1 2;3 4],[0.25 0.75]);",
                   [[1, 2], [3, 4]])
        assert_arr(self, "y=quantile([1 2;3 4],[0.25 0.75],2);",
                   [[1, 2], [3, 4]])
        assert_arr(self, "y=quantile([1 2;3 4],[0.25 0.75],'all');",
                   [[1.5], [3.5]])
        assert_arr(self, "y=quantile([1 2 3 4],3);", [[1.5, 2.5, 3.5]])
        assert_arr(self, "y=quantile([1 NaN 3],0.5);", [[2]])
        assert_arr(self, "y=prctile([1 2 3 4],[25;75]);",
                   [[1.5], [3.5]])
        assert_arr(self, "y=quantile([3 1 2],[0.75 0.25]);",
                   [[2.75, 1.25]])

    def test_mode(self):
        assert_arr(self, "[y,f]=mode([1 1 2 2 3]);", [[1]])
        assert_arr(self, "[y,f]=mode([1 1 2 2 3]);", [[2]], name="f")
        assert_arr(self, "[y,f,c]=mode([1 1 2 2 3]);c1=c{1};",
                   [[1], [2]], name="c1")
        assert_arr(self, "y=mode([1 2;1 3]);", [[1, 2]])
        assert_arr(self, "[y,f]=mode([NaN NaN]);", [[np.nan]])
        assert_arr(self, "[y,f]=mode([NaN NaN]);", [[0]], name="f")
        assert_arr(self, "y=mode([]);", [[np.nan]])

    def test_skew_kurt(self):
        assert_arr(self, "y=skewness([1 2 3 4 10]);",
                   [[1.1384199576606167]])
        assert_arr(self, "y=kurtosis([1 2 3 4 10]);", [[2.788]])
        assert_arr(self, "y=skewness([1 2 10],1);",
                   [[0.6745554845457661]])
        assert_arr(self, "y=skewness([1 NaN 3 4 10]);",
                   [[0.7950463919999253]])
        assert_arr(self, "y=kurtosis([1 2 3],0);", [[np.nan]])
        assert_arr(self, "y=skewness([7 7 7]);", [[np.nan]])
        assert_arr(self, "y=skewness([1 2;3 10],1,'all');",
                   [[1.0182337649086286]])

    def test_errors(self):
        for src in ("y=quantile([1 2 3],1.5);",
                    "y=prctile([1 2 3],150);",
                    "y=var([1 2 3],[-1 1 1]);",
                    "y=std([1 2 3],[1 1 2],'all');",
                    "y=skewness([1 2 3 4],2);",
                    "y=median([1 2;3 4],[1 0]);"):
            with self.assertRaises(mr.EvalError, msg=src):
                mr.run_source(src)


class TestStatsDefects1036Closed(unittest.TestCase):
    def test_d1_mean_weights(self):
        assert_arr(self, "y=mean([1 2 3],'Weights',[1 1 2]);",
                   [[2.25]])

    def test_d1_mean_weights_dim(self):
        assert_arr(self, "y=mean([1 2;3 4],2,'Weights',[1 3]);",
                   [[1.75], [3.75]])

    def test_d1_median_weights(self):
        assert_arr(self, "y=median([1 2 3 4],'Weights',[1 1 1 1]);",
                   [[2.5]])

    def test_d2_skewness_flag_empty(self):
        assert_arr(self, "y=skewness([1 2 10],[]);",
                   [[0.6745554845457661]])

    def test_d2_kurtosis_flag_empty_dim(self):
        assert_arr(self, "y=kurtosis([1 2 10;3 4 5],[],2);",
                   [[1.5], [1.5]])

    def test_d3_std_second_output(self):
        assert_arr(self, "[y,m]=std([1 2 3]);", [[1]])
        assert_arr(self, "[y,m]=std([1 2 3]);", [[2]], name="m")

    def test_d3_std_second_output_weighted(self):
        assert_arr(self, "[y,m]=std([1 2 3],[1 1 2]);",
                   [[0.82915619758885]])
        assert_arr(self, "[y,m]=std([1 2 3],[1 1 2]);", [[2.25]],
                   name="m")

    def test_d4_skewness_single(self):
        assert_arr(self, "y=skewness([5]);", [[np.nan]])

    def test_d4_skewness_single_after_nan(self):
        assert_arr(self, "y=skewness([0.708 -0.83;NaN 1.247],1,1);",
                   [[np.nan, 0]])

    def test_d5_mean_outtype(self):
        assert_arr(self, "y=mean([1 2 3],'double');", [[2]])

    def test_d5_mean_outtype_dim(self):
        assert_arr(self, "y=mean([1 2;3 4],1,'native');", [[2, 3]])

    def test_d6_mean_vecdim_invalid(self):
        with self.assertRaises(mr.EvalError):
            mr.run_source("y=mean([1 2;3 4],[1 0]);")

    def test_d6_mean_vecdim_fraction(self):
        with self.assertRaises(mr.EvalError):
            mr.run_source("y=mean([1 2;3 4],[1 1.5]);")

    def test_d7_quantile_empty_row_p(self):
        assert_arr(self, "y=quantile([],[0.25 0.75]);",
                   [[np.nan, np.nan]])

    def test_d7_prctile_empty_row_p(self):
        assert_arr(self, "y=prctile([],[25 75]);", [[np.nan, np.nan]])


if __name__ == "__main__":
    unittest.main()
