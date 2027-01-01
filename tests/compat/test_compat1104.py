#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1104 guard: sparse classes from fuzz1099.

Witness: fuzz/fuzz1099.py (seed 10991099) went 9,026 cases /
112,687 elements / 94 mismatches in 10 classes -> 9,026 /
112,687 / 4 mismatches in 2 classes, and the remaining 4 are
oracle-wrong: D08 onenormest (3) is a GNU Octave / SciPy
function, not MATLAB (MathWorks documents normest and
condest, both present), and one D09 check (1) asks for
class(sparse(int32(...))) == 'double' while its own four
check_err probes and the MathWorks sparse page require the
undefined-function error.  Closed here: D01-D07, D09, D10.
See notes/compat/compat1104-fa.md.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    return np.asarray(mr.run_source(src).env[var])


def flag(src):
    return bool(val(src).ravel()[0])


class TestComplexSparse1104(unittest.TestCase):
    def test_d01_complex_assignment_into_real_sparse(self):
        got = val("S=sparse([1 0;0 2]);S(1,2)=3+4i;y=full(S);")
        self.assertEqual(got.tolist(), [[1, 3 + 4j], [0, 2]])
        self.assertTrue(flag(
            "S=sparse([1 0;0 2]);S(1,2)=3+4i;y=issparse(S);"))
        self.assertFalse(flag(
            "S=sparse([1 0;0 2]);S(1,2)=3+4i;y=isreal(S);"))

    def test_d01_complex_scalar_assignment_dense(self):
        got = val("A=[1 0;0 2];A(1,2)=3+4i;y=A;")
        self.assertEqual(got.tolist(), [[1, 3 + 4j], [0, 2]])

    def test_d02_double_complex_sparse_unchanged(self):
        got = val("y=full(double(sparse([1+2i 0;0 3])));")
        self.assertEqual(got.tolist(), [[1 + 2j, 0], [0, 3]])
        self.assertTrue(flag(
            "y=issparse(double(sparse([1+2i 0;0 3])));"))
        got = val("y=full(double(sparse(logical([1 0;0 1]))));")
        self.assertEqual(got.tolist(), [[1, 0], [0, 1]])
        self.assertEqual(
            mr.run_source(
                "y=class(double(sparse(logical([1 0;0 1]))));"
            ).env["y"], "double")

    def test_d03_complex_sparse_only_when_both_sparse(self):
        base = "S=sparse([1 0;0 2]);"
        self.assertTrue(flag(base + "y=issparse(complex(S,S));"))
        self.assertTrue(flag(base + "y=issparse(complex(S,0*S));"))
        self.assertTrue(flag(base + "y=issparse(complex(S));"))
        self.assertFalse(flag(base + "y=isreal(complex(S));"))
        self.assertFalse(flag(base + "y=issparse(complex(S,1));"))
        self.assertFalse(flag(base + "y=issparse(complex(1,S));"))
        got = val(base + "y=full(complex(S,S));")
        self.assertEqual(got.tolist(), [[1 + 1j, 0], [0, 2 + 2j]])


class TestStoragePropagation1104(unittest.TestCase):
    def test_d04_scalar_comparison_and_not_sparse_logical(self):
        base = "S=sparse([1 0;0 2]);"
        for expr in ["S==0", "~S", "S<1", "S<=0", "S~=1",
                     "S>=0", "S>0", "S~=0", "S==1", "0==S"]:
            self.assertTrue(flag(base + f"y=issparse({expr});"),
                            expr)
        self.assertEqual(val(base + "y=full(S==0);").tolist(),
                         [[False, True], [True, False]])
        self.assertEqual(val(base + "y=full(~S);").tolist(),
                         [[False, True], [True, False]])
        self.assertEqual(
            mr.run_source(base + "y=class(S==0);").env["y"],
            "logical")

    def test_d05_unary_functions_preserve_storage(self):
        base = "S=sparse([-1.5 0;0 2.5]);"
        for fn in ["floor", "round", "ceil", "fix", "sign",
                   "isfinite", "isinf"]:
            self.assertTrue(flag(base + f"y=issparse({fn}(S));"),
                            fn)
        self.assertEqual(val(base + "y=full(floor(S));").tolist(),
                         [[-2, 0], [0, 2]])
        self.assertEqual(
            val("S=sparse([-2 0;0 3]);y=full(sign(S));").tolist(),
            [[-1, 0], [0, 1]])
        self.assertEqual(
            val("S=sparse([1 0;0 2]);y=full(isfinite(S));")
            .tolist(), [[True, True], [True, True]])

    def test_d06_mod_rem_scalar_sparse(self):
        base = "S=sparse([1 0;0 2]);"
        for expr in ["mod(S,2)", "rem(S,2)", "mod(S,3)",
                     "rem(S,-2)", "mod(S,0)"]:
            self.assertTrue(flag(base + f"y=issparse({expr});"),
                            expr)
        # rem(0,0) is NaN, so rem(S,0) densifies
        self.assertFalse(flag(base + "y=issparse(rem(S,0));"))
        self.assertEqual(val(base + "y=full(mod(S,2));").tolist(),
                         [[1, 0], [0, 0]])

    def test_d07_densifying_elementwise_full(self):
        base = "S=sparse([1 0;0 2]);F=[1 1;1 1];T=sparse([0 3;4 0]);"
        for expr in ["F./S", "2./S", "S|F", "S.^0", "2.^S",
                     "S.^-1", "S.^S", "S./S", "F.^S", "S./0"]:
            self.assertFalse(flag(base + f"y=issparse({expr});"),
                             expr)
        for expr in ["S./2", "S.^2", "S&F", "S|T", "S|1",
                     "2.\\S"]:
            self.assertTrue(flag(base + f"y=issparse({expr});"),
                            expr)
        self.assertEqual(val(base + "y=full(S.^0);").tolist(),
                         [[1, 1], [1, 1]])
        got = val(base + "y=full(F./S);")
        self.assertEqual(got[0, 0], 1)
        self.assertTrue(np.isinf(got[0, 1]))


class TestRejectedAndInteger1104(unittest.TestCase):
    def test_d08_onenormest_is_not_matlab(self):
        # GNU Octave / SciPy name; MathWorks documents
        # normest (2-norm estimate) and condest instead.
        # Step 1441 added onenormest for Octave compatibility,
        # so exist is 5 now (pin updated in step 1513).
        self.assertEqual(val("y=exist('onenormest');")
                         .ravel().tolist(), [5])
        self.assertEqual(val("y=exist('normest');")
                         .ravel().tolist(), [5])
        self.assertEqual(val("y=exist('condest');")
                         .ravel().tolist(), [5])

    def test_d09_integer_sparse_undefined(self):
        for ty in ["int32", "uint8", "int16", "uint64"]:
            with self.assertRaises(mr.EvalError, msg=ty):
                mr.run_source(f"S=sparse({ty}([1 0;0 2]));")
        with self.assertRaises(mr.EvalError):
            mr.run_source("S=sparse([1 2],[1 2],int32([3 4]));")
        # double and logical sparse stay accepted
        self.assertTrue(flag("y=issparse(sparse([1 0;0 2]));"))
        self.assertTrue(flag(
            "y=issparse(sparse(logical([1 0;0 1])));"))


class TestSprandsym1104(unittest.TestCase):
    def test_d10_rc_and_kind_forms(self):
        for src in ["S=sprandsym(6,0.5,0.1);y=size(S);",
                    "S=sprandsym(6,0.5,0.1,1);y=size(S);",
                    "S=sprandsym(6,0.5,0.1,2);y=size(S);",
                    "S=sprandsym(6,0.5,0.1,3);y=size(S);"]:
            self.assertEqual(val(src).tolist(), [[6, 6]], src)
        self.assertTrue(flag(
            "S=sprandsym(6,0.5,0.1);y=issparse(S);"))
        asym = val("rng(3);S=sprandsym(6,0.5,0.1);"
                   "y=max(max(abs(full(S)-full(S)')));")
        self.assertLess(float(asym.ravel()[0]), 1e-12)

    def test_d10_kind1_exact_reciprocal_condition(self):
        got = val("rng(3);S=sprandsym(8,0.5,0.1,1);"
                  "e=eig(full(S));y=[min(e) max(e)];")
        np.testing.assert_allclose(got.ravel(), [0.1, 1.0],
                                   rtol=1e-9, atol=1e-12)

    def test_d10_kind2_positive_definite(self):
        got = val("rng(3);S=sprandsym(8,0.5,0.1,2);"
                  "e=eig(full(S));y=[min(e) max(e)];")
        np.testing.assert_allclose(got.ravel(), [0.1, 1.0],
                                   rtol=1e-9, atol=1e-12)

    def test_d10_rc_vector_eigenvalues(self):
        got = val("rng(3);S=sprandsym(4,0.5,[0.1 0.4 0.7 1]);"
                  "y=sort(eig(full(S)))';")
        np.testing.assert_allclose(
            got.ravel(), [0.1, 0.4, 0.7, 1.0],
            rtol=1e-9, atol=1e-12)

    def test_d10_plain_and_pattern_forms(self):
        self.assertTrue(flag(
            "rng(7);R=sprandsym(30,0.2);y=issparse(R);"))
        asym = val("rng(7);R=sprandsym(30,0.2);"
                   "y=norm(full(R-R'),inf);")
        self.assertLess(float(asym.ravel()[0]), 1e-12)
        got = val("S=sparse([0 1 0;1 0 1;0 1 0]);rng(7);"
                  "R2=sprandsym(S);y=full(spones(R2));")
        self.assertEqual(got.tolist(),
                         [[0, 1, 0], [1, 0, 1], [0, 1, 0]])


if __name__ == "__main__":
    unittest.main()
