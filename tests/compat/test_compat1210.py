#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1210 guard (Lane 1): sparse defect classes D09/D10 of
fuzz1205 closed in ext/misc/ext_compat1210.py.

Witness: fuzz/fuzz1205.py (seed 12051205), same script before
and after: 1,195 cases / 16,168 elements / 65 mismatches
(D09 35, D10 30) -> 0 mismatches. Values below are checked
against NumPy reductions of the same dense matrix (independent
oracle). Step 1513 correction: the full-not-sparse storage
assumption was wrong -- MathWorks Sparse Matrix Operations
says columnwise sum/max return sparse vectors and Octave 8.4
agrees for all seven reductions, so storage assertions below
now pin sparse; the sprandsym(n,density,[],kind) form stays
doc-assumed from the fuzz1205 note.
"""
import unittest

import numpy as np

import mr
from mr import EvalError, run_source

A = np.array([[1.0, 0.0, 3.0], [0.0, 4.0, 0.0], [2.0, 0.0, 0.0]])
SRC = "A=sparse([1 0 3;0 4 0;2 0 0]); "


def env(src):
    return run_source(src).env


def val(src, var="y"):
    v = env(src)[var]
    # step1513: reductions of sparse stay sparse; compare values
    return np.asarray(v.full() if hasattr(v, "full") else v)


def dense(v):
    return np.asarray(v.full() if hasattr(v, "full") else v)


class TestSparseReductionsSparse1210(unittest.TestCase):
    def test_d09_all_seven_return_sparse_with_numpy_values(self):
        want = {
            "sum": A.sum(0), "max": A.max(0), "min": A.min(0),
            "mean": A.mean(0), "prod": A.prod(0),
            "any": (A != 0).any(0), "all": (A != 0).all(0),
        }
        for fn, w in want.items():
            e = env(SRC + f"y={fn}(A); s=issparse(y);")
            self.assertTrue(bool(np.asarray(e["s"]).ravel()[0]), fn)
            self.assertTrue(np.allclose(
                np.asarray(dense(e["y"]), dtype=float).ravel(),
                np.asarray(w, dtype=float).ravel()), fn)

    def test_d09_dim_and_all_forms_sparse(self):
        e = env(SRC + "a=sum(A,2); b=sum(A,'all'); c=mean(A,2);"
                      " d=any(A,2); s=[issparse(a) issparse(b)"
                      " issparse(c) issparse(d)];")
        self.assertEqual(np.asarray(e["s"]).ravel().tolist(),
                         [True] * 4)
        self.assertTrue(np.allclose(dense(e["a"]).ravel(),
                                    A.sum(1)))
        self.assertTrue(np.allclose(dense(e["b"]).ravel(),
                                    [A.sum()]))
        self.assertTrue(np.allclose(dense(e["d"]).ravel(),
                                    (A != 0).any(1)))

    def test_d09_max_min_multi_output_and_placeholder(self):
        e = env(SRC + "[m,i]=max(A); [n,j]=min(A,[],2);"
                      " s=[issparse(m) issparse(n)];")
        self.assertEqual(np.asarray(e["s"]).ravel().tolist(),
                         [True, True])
        self.assertTrue(np.allclose(dense(e["m"]).ravel(),
                                    A.max(0)))
        self.assertTrue(np.allclose(np.asarray(e["i"]).ravel(),
                                    A.argmax(0) + 1))
        self.assertTrue(np.allclose(dense(e["n"]).ravel(),
                                    A.min(1)))
        self.assertTrue(np.allclose(np.asarray(e["j"]).ravel(),
                                    A.argmin(1) + 1))

    def test_d09_logical_class_kept_and_handle_path(self):
        e = env("A=sparse(logical([1 0;0 1])); y=any(A);"
                " s=issparse(y); c=class(y);")
        self.assertTrue(bool(np.asarray(e["s"]).ravel()[0]))
        self.assertEqual(e["c"], "logical")
        self.assertEqual(dense(e["y"]).tolist(),
                         [[True, True]])
        self.assertTrue(bool(val(
            SRC + "f=@sum; y=issparse(f(A));").ravel()[0]))

    def test_d09_elementwise_max_min_stay_sparse(self):
        # max(A,B) is not a reduction: storage untouched.
        self.assertTrue(bool(val(
            SRC + "B=sparse([0 5 0;1 0 0;0 0 9]);"
                  " y=issparse(max(A,B));").ravel()[0]))
        self.assertTrue(bool(val(
            SRC + "B=sparse([0 5 0;1 0 0;0 0 9]);"
                  " y=issparse(min(A,B));").ravel()[0]))

    def test_d09_dense_input_unchanged(self):
        self.assertTrue(np.allclose(
            val("y=sum([1 2;3 4]);").ravel(), [4, 6]))
        self.assertTrue(np.allclose(
            val("y=max([1 2;3 4],[],2);").ravel(), [2, 4]))


class TestSprandsymEmptyRc1210(unittest.TestCase):
    def test_d10_empty_rc_kinds_1_2_3(self):
        for kind in (1, 2, 3):
            e = env(f"rng(7); A=sprandsym(6,0.4,[],{kind});"
                    " y=[max(max(abs(full(A-A'))));"
                    "double(nnz(A)>0);size(A)';issparse(A)];")
            self.assertTrue(np.allclose(
                np.asarray(dense(e["y"]), dtype=float).ravel(),
                [0.0, 1.0, 6, 6, 1.0]), kind)

    def test_d10_empty_rc_three_arg_and_pattern_kind3(self):
        e = env("rng(7); A=sprandsym(6,0.4,[]);"
                " y=[max(max(abs(full(A-A'))));"
                "double(nnz(A)>0)];")
        self.assertTrue(np.allclose(
            np.asarray(dense(e["y"]), dtype=float).ravel(), [0.0, 1.0]))
        e = env("rng(7); S=sparse([1 1 0;1 1 1;0 1 1]);"
                " A=sprandsym(S,0.5,[],3);"
                " y=[max(max(abs(full(A-A'))));size(A)'];")
        self.assertTrue(np.allclose(
            np.asarray(dense(e["y"]), dtype=float).ravel(),
            [0.0, 3, 3]))

    def test_d10_invalid_kind_still_errors(self):
        with self.assertRaises(EvalError):
            run_source("A=sprandsym(6,0.4,[],9);")

    def test_d10_nonempty_rc_unchanged(self):
        # kind 1 with rc: eigenvalues exactly in [rc, 1]
        # (ext_compat1104 contract, not redefined here).
        e = env("rng(3); A=sprandsym(8,0.5,0.1,1);"
                " y=[min(eig(full(A)));max(eig(full(A)))];")
        self.assertTrue(np.allclose(
            np.asarray(dense(e["y"]), dtype=float).ravel(),
            [0.1, 1.0], atol=1e-6))


if __name__ == "__main__":
    unittest.main()
