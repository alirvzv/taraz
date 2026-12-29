#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for Plan-2 step 133: weighted mean, closing D14.

Updated at step 1036: MATLAB R2024a added the documented
mean(A, 'Weights', w) name-value, and the implicit two-argument
mean(A, w) form of step 133 was retired because it silently
accepted invalid vecdims ([1 0], [0 2], [1 1.5]) that MATLAB
errors on.  A lone vector second argument is now always
vecdim.  The explicit mean(A, w, dim) / mean(A, w, 'all') forms
still read w as weights, as does 'Weights'.  Witness:
independent NumPy np.average recomputation.
"""
import unittest

import numpy as np

from mr import run_source


def val(src, name="r"):
    return np.asarray(run_source(src).env[name], dtype=float)


def err(src):
    try:
        run_source(src)
    except Exception as exc:  # EvalError, Persian message
        return str(exc)
    return ""


class TestWeightedMean133(unittest.TestCase):
    def test_weights_name_value_vs_numpy(self):
        cases = [
            ("r=mean([1 2 3],'Weights',[1 1 2]);",
             np.average([1, 2, 3], weights=[1, 1, 2])),
            ("r=mean([1 2 3],'Weights',[0.5 0.25 0.25]);",
             np.average([1, 2, 3], weights=[0.5, 0.25, 0.25])),
            ("r=mean([1;2;3],'Weights',[0.5;0.25;0.25]);",
             np.average([1, 2, 3], weights=[0.5, 0.25, 0.25])),
            ("r=mean([1 2;3 4],'Weights',[0.25 0.75]);",
             np.average([[1, 2], [3, 4]], axis=0,
                        weights=[0.25, 0.75])),
            ("r=mean([1 2 3 4;5 6 7 8],'Weights',[0 1]);",
             np.average([[1, 2, 3, 4], [5, 6, 7, 8]], axis=0,
                        weights=[0, 1])),
        ]
        for src, want in cases:
            np.testing.assert_allclose(
                val(src), np.atleast_2d(want), rtol=0, atol=1e-12)

    def test_explicit_dim_and_all_vs_numpy(self):
        a = np.array([[1.0, 2.0], [3.0, 4.0]])
        np.testing.assert_allclose(
            val("r=mean([1 2;3 4],[1 3],2);"),
            np.average(a, axis=1, weights=[1, 3]).reshape(2, 1),
            rtol=0, atol=1e-12)
        np.testing.assert_allclose(
            val("r=mean([1 2;3 4],[1 3],1);"),
            np.average(a, axis=0, weights=[1, 3]).reshape(1, 2),
            rtol=0, atol=1e-12)
        # 'all' with a vector pairs weights column-major.
        np.testing.assert_allclose(
            val("r=mean([1 2;3 4],[1 2 3 4],'all');"),
            [[np.average(a.ravel(order="F"),
                          weights=[1, 2, 3, 4])]],
            rtol=0, atol=1e-12)
        # 'all' with same-size weights pairs elementwise.
        np.testing.assert_allclose(
            val("r=mean([1 2;3 4],[1 2;3 4],'all');"),
            [[np.average(a.ravel(), weights=[1, 2, 3, 4])]],
            rtol=0, atol=1e-12)

    def test_omitnan_and_zero_total(self):
        np.testing.assert_allclose(
            val("r=mean([1 nan;3 4],[1 3],1,'omitnan');"),
            [[2.5, 4.0]], rtol=0, atol=1e-12)
        np.testing.assert_allclose(
            val("r=mean([1 nan 3],'omitnan','Weights',[1 1 1]);"),
            [[2.0]], rtol=0, atol=1e-12)
        self.assertTrue(np.isnan(
            val("r=mean([1 2 3],'Weights',[0 0 0]);")[0, 0]))

    def test_errors_persian(self):
        self.assertIn("نامنفی",
                      err("r=mean([1 2 3],'Weights',[-1 1 1]);"))
        self.assertIn("نامنفی",
                      err("r=mean([1 2;3 4],[-1 2],1);"))
        self.assertIn("طول بردار وزن",
                      err("r=mean([1 2;3 4],[1 1 1],1);"))
        self.assertIn("طول بردار وزن",
                      err("r=mean([1 2;3 4],[1 1],'all');"))
        self.assertIn("نامنفی",
                      err("r=mean([1 2 3],'Weights',[nan 1 1]);"))
        # step 1036 D6: a lone vector is vecdim, so invalid
        # vecdims error instead of being read as weights
        for src in ("r=mean([1 2;3 4],[1 0]);",
                    "r=mean([1 2;3 4],[0 2]);",
                    "r=mean([1 2;3 4],[1 1.5]);",
                    "r=mean([1 2 3],[0.5 0.25 0.25]);"):
            self.assertNotEqual(err(src), "", src)

    def test_matlab_forms_preserved(self):
        np.testing.assert_allclose(val("r=mean([1 2;3 4]);"),
                                   [[2, 3]])
        np.testing.assert_allclose(val("r=mean([1 2;3 4],2);"),
                                   [[1.5], [3.5]])
        # vecdim: distinct positive integers stay vecdim even
        # when their length equals the operating dimension.
        np.testing.assert_allclose(
            val("r=mean([1 2;3 4],[1 2]);"), [[2.5]])
        np.testing.assert_allclose(
            val("r=mean([1 2;3 4],[1 2],'omitnan');"), [[2.5]])
        np.testing.assert_allclose(
            val("r=mean([1 2;3 4],'all');"), [[2.5]])
        np.testing.assert_allclose(
            val("r=mean([1 nan 3],'omitnan');"), [[2.0]])
        np.testing.assert_allclose(
            val("r=mean([1 2 3],[1 1]);"), [[1, 2, 3]])


if __name__ == "__main__":
    unittest.main()
