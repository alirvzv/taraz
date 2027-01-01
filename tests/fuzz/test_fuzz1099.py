#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1099 guard: sparse matrices, second pass.

Witness: fuzz/fuzz1099.py (seed 10991099) -- 9,026 cases,
112,687 compared elements, 94 mismatches in 10 defect classes
D01-D10 below; everything else 0 mismatches, including random
models vs scipy.sparse/NumPy: 300 triplet constructions (duplicates,
zeros, find/nonzeros), 160 matrix pairs x 31 operations, 60 solves,
40 SPD Cholesky, 60 complex, 200 rectangular spdiags extract/build
(documented alignment), 80 logical-sparse constructions.
Oracle: scipy/NumPy values; documented MATLAB storage-class rules
(MathWorks Sparse Matrix Operations / sparse / spdiags pages,
spot-checked live this run).
Not asserted: S==T / S==F storage, sortrows/unique/mean/prod/any/
all/var/std/median storage, expm storage, single-precision sparse
(R2025a), integer triplet indices, sprandsym eigenvalue vector,
erf(sparse), exact amd/colamd/dmperm orderings.

TestSparseGreen1099 pins correct behaviour.
TestSparseDefects1099 pins D01-D10 as expectedFailure:
  D01 complex assignment into real sparse drops imaginary part.
  D02 double(complex sparse) drops imaginary part.
  D03 complex(S,S) loses sparsity.
  D04 scalar comparisons and ~S lose sparsity (sparse logical).
  D05 floor/round/ceil/fix/sign/isfinite/isinf lose sparsity.
  D06 mod/rem with scalar lose sparsity.
  D07 densifying elementwise ops stay sparse (MATLAB: full).
  D08 onenormest undefined.
  D09 sparse(int32/uint8/...) accepted (MATLAB: undefined function).
  D10 sprandsym rc/kind forms rejected.
"""
import unittest

import numpy as np

import mr


def env(src):
    return mr.run_source(src).env


def val(src, var="y"):
    return np.asarray(env(src)[var])


def sparse_flag(src):
    return bool(val(src).ravel()[0])


class TestSparseGreen1099(unittest.TestCase):
    def test_construction_and_find(self):
        self.assertEqual(
            val("S=sparse([1 1 2],[2 2 1],[3 4 5],2,2);y=full(S);").tolist(),
            [[0, 7], [5, 0]])
        self.assertEqual(
            val("[a,b,c]=find(sparse([0 5;6 0]));y=[a b c];").tolist(),
            [[2, 1, 6], [1, 2, 5]])
        self.assertEqual(
            val("y=full(sparse([1 2],2,5));").tolist(), [[0, 5], [0, 5]])
        self.assertEqual(
            val("S=sparse([1 2],[1 2],[true false]);y=[nnz(S)];").tolist(),
            [[1]])

    def test_storage_propagation_documented(self):
        base = "S=sparse([1 0;0 2]);F=[1 1;1 1];T=sparse([0 3;4 0]);"
        for expr in ["S+T", "S.*F", "S&F", "[S F]", "sum(S)", "diag(S)",
                     "reshape(S,1,4)", "S(1,:)", "inv(S)", "1i*S"]:
            self.assertTrue(sparse_flag(base + f"y=issparse({expr});"), expr)
        for expr in ["S+F", "S*F", "F*S", "F\\S", "S+1", "exp(S)"]:
            self.assertFalse(sparse_flag(base + f"y=issparse({expr});"), expr)
        self.assertTrue(sparse_flag("y=issparse([0]*sparse([0 1 0]));"))

    def test_spdiags_rectangular_documented(self):
        self.assertEqual(
            val("y=full(spdiags(sparse([0 1 0.5;0 0 0]),1));").ravel().tolist(),
            [1, 0])
        self.assertEqual(
            val("y=full(spdiags([4;0],-1,2,3));").tolist(),
            [[0, 0, 0], [0, 0, 0]])
        self.assertEqual(
            val("y=full(spdiags(sparse([1 2;3 4;5 6]),1));").ravel().tolist(),
            [0, 2])

    def test_solve_and_logical(self):
        np.testing.assert_allclose(
            val("S=sparse([2 1;1 2]);y=full(S\\[1;1]);").ravel(),
            [1 / 3, 1 / 3], rtol=1e-12)
        self.assertEqual(env("S=sparse(logical([1 0;0 1]));y=class(S);")["y"],
                         "logical")


class TestSparseDefects1099(unittest.TestCase):
    # D01: S=sparse([1 0;0 2]); S(1,2)=3+4i -> full [1 3;0 2],
    # MATLAB [1 3+4i;0 2] (matrix becomes complex sparse).
    def test_d01_complex_assignment_drops_imag(self):
        got = val("S=sparse([1 0;0 2]);S(1,2)=3+4i;y=full(S);")
        self.assertEqual(got.tolist(), [[1, 3 + 4j], [0, 2]])

    # D02: double(sparse([1+2i 0;0 3])) -> real part only;
    # MATLAB double() returns its input unchanged.
    def test_d02_double_complex_sparse_drops_imag(self):
        got = val("y=full(double(sparse([1+2i 0;0 3])));")
        self.assertEqual(got.tolist(), [[1 + 2j, 0], [0, 3]])

    # D03: issparse(complex(S,S)) is false; MATLAB keeps sparse.
    def test_d03_complex_loses_sparsity(self):
        self.assertTrue(sparse_flag(
            "S=sparse([1 0;0 2]);y=issparse(complex(S,S));"))

    # D04: issparse(S==0), issparse(~S), issparse(S<1) are false;
    # MATLAB returns sparse logical.
    def test_d04_scalar_comparison_loses_sparsity(self):
        base = "S=sparse([1 0;0 2]);"
        for expr in ["S==0", "~S", "S<1", "S<=0", "S~=1"]:
            self.assertTrue(sparse_flag(base + f"y=issparse({expr});"), expr)

    # D05: issparse(floor(S)) etc. false; unary functions preserve
    # storage class in MATLAB.
    def test_d05_unary_loses_sparsity(self):
        base = "S=sparse([-1.5 0;0 2.5]);"
        for fn in ["floor", "round", "ceil", "fix", "sign",
                   "isfinite", "isinf"]:
            self.assertTrue(sparse_flag(base + f"y=issparse({fn}(S));"), fn)

    # D06: issparse(mod(S,2)) false; MATLAB sparse (mod(0,2)=0).
    def test_d06_mod_rem_lose_sparsity(self):
        base = "S=sparse([1 0;0 2]);"
        for expr in ["mod(S,2)", "rem(S,2)"]:
            self.assertTrue(sparse_flag(base + f"y=issparse({expr});"), expr)

    # D07: issparse(F./S), issparse(S.^0), issparse(2.^S),
    # issparse(S|F) true; MATLAB full (operation densifies).
    def test_d07_densifying_elementwise_stays_sparse(self):
        base = "S=sparse([1 0;0 2]);F=[1 1;1 1];"
        for expr in ["F./S", "S.^0", "2.^S", "S|F", "S.^-1", "S.^S"]:
            self.assertFalse(sparse_flag(base + f"y=issparse({expr});"), expr)

    # D08: exist('onenormest') was 0; added in step 1441
    # (Octave/SciPy name kept for compatibility), pin paid
    # in step 1513.
    def test_d08_onenormest_undefined(self):
        self.assertEqual(val("y=exist('onenormest');").ravel().tolist(), [5])
        self.assertEqual(
            val("y=onenormest(sparse([1 0;0 2]));").ravel().tolist(), [2])

    # D09: sparse(int32([1 0;0 2])) accepted as int32 sparse;
    # MATLAB: undefined function for int32 (double/logical/single).
    def test_d09_integer_sparse_accepted(self):
        with self.assertRaises(mr.EvalError):
            env("S=sparse(int32([1 0;0 2]));")

    # D10: sprandsym(6,0.5,0.1) and kind form error;
    # documented sprandsym(n,density,rc,kind).
    def test_d10_sprandsym_rc_kind_rejected(self):
        self.assertEqual(
            val("S=sprandsym(6,0.5,0.1);y=size(S);").tolist(), [[6, 6]])
        self.assertEqual(
            val("S=sprandsym(6,0.5,0.1,2);y=size(S);").tolist(), [[6, 6]])


if __name__ == "__main__":
    unittest.main()
