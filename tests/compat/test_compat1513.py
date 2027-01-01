#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1513 guard: sparse storage propagation repaired.

Witness: tests/fuzz/test_fuzz1099.py had 2 real FAILs left
(issparse(sum(S)) and issparse(isfinite(S)) both false) plus
the stale onenormest expectedFailure pin. Root causes:
ext_compat1210 densified the seven sparse reductions on a
wrong documented-assumption (MathWorks Sparse Matrix
Operations: columnwise sum/max return sparse vectors;
Octave 8.4 agrees for all seven), and ext_compat1109's
call_named interception bypassed ext_compat1104's sparse-keep
wrapper for isfinite/isinf. cumprod was dense too. Values
checked against NumPy/Octave semantics, storage against the
documented rule.
"""
import unittest

import numpy as np

import mr


def env(src):
    return mr.run_source(src).env


def flag(src):
    return bool(np.asarray(env(src)["y"]).ravel()[0])


class Test1513SparseStorage(unittest.TestCase):
    def test_reductions_stay_sparse(self):
        base = "S=sparse([1 0 3;0 4 0]);"
        for expr in ("sum(S)", "prod(S)", "mean(S)", "max(S)",
                     "min(S)", "any(S)", "all(S)", "sum(S,2)",
                     "max(S,[],2)", "cumsum(S)", "cumprod(S)"):
            self.assertTrue(flag(base + f"y=issparse({expr});"),
                            expr)

    def test_reduction_values(self):
        e = env("S=sparse([1 0 3;0 4 0]);a=full(sum(S));"
                "b=full(cumprod(S));c=full(max(S));")
        self.assertEqual(e["a"].tolist(), [[1.0, 4.0, 3.0]])
        self.assertEqual(e["b"].tolist(),
                         [[1.0, 0.0, 3.0], [0.0, 0.0, 0.0]])
        self.assertEqual(e["c"].tolist(), [[1.0, 4.0, 3.0]])

    def test_unary_predicates_stay_sparse(self):
        base = "S=sparse([Inf 0;0 NaN]);"
        for fn in ("isfinite", "isinf", "isnan", "floor",
                   "sign"):
            self.assertTrue(flag(base + f"y=issparse({fn}(S));"),
                            fn)
        e = env(base + "y=full(isfinite(S));z=full(isinf(S));")
        self.assertEqual(e["y"].tolist(),
                         [[False, True], [True, False]])
        self.assertEqual(e["z"].tolist(),
                         [[True, False], [False, False]])

    def test_dense_unchanged_and_densifying_stays_full(self):
        e = env("y=sum([1 2;3 4]);")
        self.assertEqual(np.asarray(e["y"]).tolist(),
                         [[4.0, 6.0]])
        self.assertFalse(flag(
            "S=sparse([1 0;0 2]);y=issparse(exp(S));"))
        self.assertFalse(flag(
            "S=sparse([1 0;0 2]);F=[1 1;1 1];"
            "y=issparse(S+F);"))

    def test_onenormest_pin_paid(self):
        e = env("y=exist('onenormest');")
        self.assertEqual(np.asarray(e["y"]).ravel().tolist(),
                         [5.0])


if __name__ == "__main__":
    unittest.main()
