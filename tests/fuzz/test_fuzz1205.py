#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1205 guard: sparse linear algebra (Lane 2).

Witness: fuzz/fuzz1205.py (seed 12051205) -- 1,195 cases, 16,168
compared elements, 65 mismatches in 2 defect classes (D09, D10).
Green with 0 mismatches: D01 construction/find/nnz/nzmax/nonzeros/
spones/spfun/spdiags(square)/speye/spalloc/spconvert/spy vs SciPy
sparse, D02 arithmetic A*B/A+B/A\\b/kron/tril/triu/indexing vs NumPy,
D03 pcg/bicgstab/cgs/gmres/minres/symmlq/lsqr/qmr/tfqmr/bicg vs
numpy.linalg.solve (flags, resvec shape, preconditioners, x0,
function handle), D04 eigs/svds vs dense NumPy spectra, D05
ichol/ilu factorisation identities, D06 symrcm/colamd/amd/symamd/
colperm/etree validity, D07 sprand/sprandn/sprandsym properties,
D08 sparse(logical matrix).
Oracle-proven: SciPy sparse / NumPy in the fuzz script.
Doc-assumed (no live MATLAB): sparse column reductions return full,
sprandsym(n,density,[],kind) accepts [] for rc.
Not asserted: rectangular spdiags padding, error text, spy graphics,
eigs k>=n, bicgstab breakdown flags.

TestSparseGreen1205 pins correct behaviour.
TestSparseDefects1205 pins the defect classes as expectedFailure:
  D09 sum/max/min/mean/prod/any/all of a sparse matrix return sparse
      instead of full (35).
  D10 sprandsym(n,density,[],kind) rejects [] for rc (30).
Neither fix fits in a new ext/fuzz file: both would override
existing registered names (reductions in mr.py, sprandsym in
ext/compat/ext_compat1104.py), so they are recorded unfixed.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-8):
    return np.allclose(np.asarray(got, dtype=complex).ravel(),
                       np.asarray(want, dtype=complex).ravel(),
                       rtol=tol, atol=tol, equal_nan=True)


class TestSparseGreen1205(unittest.TestCase):
    def test_construction_find_spdiags(self):
        self.assertTrue(close(
            val("A=sparse([1 1 2],[1 1 2],[3 4 0],2,2);"
                " [i,j,v]=find(A); y=[full(A)(:);i;j;v;nnz(A)];"),
            [7, 0, 0, 0, 1, 1, 7, 1]))
        self.assertTrue(close(
            val("A=sparse([1 2 0;3 4 5;0 6 7]); [B,d]=spdiags(A);"
                " y=[B(:);d];"),
            [3, 6, 0, 1, 4, 7, 0, 2, 5, -1, 0, 1]))
        self.assertTrue(close(
            val("A=sparse(logical([1 0;0 1])); y=[full(A)(:);nnz(A)];"),
            [1, 0, 0, 1, 2]))

    def test_arithmetic_and_solvers(self):
        self.assertTrue(close(
            val("A=sparse([4 1;1 3]); B=sparse([0 1;1 0]);"
                " y=[full(A*B)(:);full(A+B)(:);A\\[1;2]];"),
            [1, 3, 4, 1, 4, 2, 2, 3, 1 / 11, 7 / 11], tol=1e-9))
        for solver in ["pcg", "bicgstab", "cgs", "minres", "lsqr"]:
            self.assertTrue(close(
                val(f"A=sparse([4 1;1 3]); [x,f]={solver}(A,[1;2],"
                    "1e-11,100); y=[x;f];"),
                [1 / 11, 7 / 11, 0], tol=1e-7), solver)
        self.assertTrue(close(
            val("A=sparse([4 1;1 3]); [x,f]=gmres(A,[1;2],2,1e-11,100);"
                " y=[x;f];"), [1 / 11, 7 / 11, 0], tol=1e-7))

    def test_eigs_svds_ichol_ilu_perm(self):
        self.assertTrue(close(
            val("A=sparse(diag([5 3 1]));"
                " y=[sort(eigs(A,2,'largestabs'));"
                "sort(eigs(A,2,'smallestabs'));sort(svds(A,2))];"),
            [3, 5, 1, 3, 3, 5], tol=1e-7))
        self.assertTrue(close(
            val("A=sparse([4 1 0;1 4 1;0 1 4]); L=ichol(A);"
                " [Li,Ui]=ilu(A); y=[norm(full(L*L')-full(A));"
                "norm(full(Li*Ui)-full(A))];"),
            [0, 0], tol=1e-9))
        self.assertTrue(close(
            val("A=sparse([0 1 0;1 0 1;0 1 0]);"
                " y=[sort(symrcm(A))';sort(colamd(A))';"
                "sort(amd(A))'];"),
            [1, 2, 3, 1, 2, 3, 1, 2, 3]))
        self.assertTrue(close(
            val("A=sprandsym(6,0.5,0.1);"
                " y=[max(max(abs(full(A-A'))));min(eig(full(A)));"
                "max(eig(full(A)))];"),
            [0, 0.1, 1.0], tol=1e-6))


class TestSparseDefects1205(unittest.TestCase):
    @unittest.expectedFailure
    def test_d09_reductions_return_full(self):
        for fn in ["sum", "max", "min", "mean", "prod", "any", "all"]:
            self.assertTrue(close(
                val(f"A=sparse([1 2;3 4]);"
                    f" y=double(issparse({fn}(A)));"), [0.0]), fn)

    @unittest.expectedFailure
    def test_d10_sprandsym_empty_rc(self):
        self.assertTrue(close(
            val("A=sprandsym(6,0.4,[],1);"
                " y=[max(max(abs(full(A-A'))));double(nnz(A)>0)];"),
            [0.0, 1.0]))


if __name__ == "__main__":
    unittest.main()
