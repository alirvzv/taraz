#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1524 guard: logical-indexing speed cut (mr.py
_try_scalar_indices early-None + eval_index single-arg
boolean-mask direct gather).

Witness script (notes/speed/step1524-lane3-fa.md): x=1:1e6,
y=x(x>500000), s=sum(y), checksum 375000250000. Before, the
inline comparison ran three times (scalar-index probe twice,
then _index_arrays) and the mask was materialised as int64
indices via flatnonzero before gathering. After: the
comparison runs once and the mask gathers directly.

Every expected (shape, dtype, values) below was read off the
pre-change interpreter (and matches Octave 8.4 semantics for
these cases): row/column orientation kept, matrix selection
a column in column-major order, a short mask padded with
false, trailing false ignored, a trailing true an error,
empty selection keeping the vector orientation (row 1x0,
column/matrix 0x1), logical arrays staying logical, and the
scalar a(i)/A(i,j) loop untouched.
"""
import unittest

import mr


def run_y(src):
    y = mr.run_source(src).env["y"]
    return y.shape, str(y.dtype), y.ravel(order="F").tolist()


class Test1524LogicalIndex(unittest.TestCase):
    def assert_y(self, src, shape, values, dtype="float64"):
        self.assertEqual(run_y(src), (shape, dtype, values), src)

    def test_row_mask(self):
        self.assert_y("x=[10 20 30 40]; y=x([true false true false]);",
                      (1, 2), [10.0, 30.0])
        self.assert_y("x=[10 20 30]; m=[true;false;true]; y=x(m);",
                      (1, 2), [10.0, 30.0])
        self.assert_y("x=1:10; y=x(x>7);", (1, 3), [8.0, 9.0, 10.0])

    def test_column_mask(self):
        self.assert_y("x=[10;20;30;40]; y=x([true false true false]);",
                      (2, 1), [10.0, 30.0])
        self.assert_y("x=(1:10).'; y=x(x>7);", (3, 1), [8.0, 9.0, 10.0])

    def test_matrix_mask_column_major(self):
        # reshape makes the matrix F-contiguous (fast path);
        # the literal is C-contiguous (general path); both give
        # a column in column-major order
        self.assert_y("A=reshape(1:4,2,2); y=A(A>1);",
                      (3, 1), [2.0, 3.0, 4.0])
        self.assert_y("A=[1 2;3 4]; y=A(A>1);", (3, 1), [3.0, 2.0, 4.0])
        self.assert_y(
            "A=reshape(1:4,2,2); m=[true false; false true]; y=A(m);",
            (2, 1), [1.0, 4.0])

    def test_short_and_trailing_mask(self):
        self.assert_y("x=[10 20 30 40]; y=x([true false]);",
                      (1, 1), [10.0])
        self.assert_y(
            "x=[10 20 30 40]; y=x([true false false false false]);",
            (1, 1), [10.0])
        with self.assertRaises(Exception) as cm:
            mr.run_source(
                "x=[10 20 30 40]; y=x([false false false false true]);")
        self.assertIn("true بیرون از محدوده", str(cm.exception))

    def test_empty_selection_orientation(self):
        self.assert_y("x=[10 20 30]; y=x([false false false]);",
                      (1, 0), [])
        self.assert_y("x=[10;20;30]; y=x([false false false]);",
                      (0, 1), [])
        self.assert_y("A=reshape(1:4,2,2); y=A([false false false false]);",
                      (0, 1), [])
        self.assert_y("x=5; y=x(false);", (0, 1), [])
        self.assert_y("x=5; y=x(true);", (1, 1), [5.0])
        self.assert_y("x=[]; y=x([]>0);", (0, 1), [])

    def test_logical_and_complex_arrays(self):
        self.assert_y("x=[true false true]; y=x(x);",
                      (1, 2), [True, True], dtype="bool")
        self.assert_y("x=[1+2i 3+4i 5]; y=x([true false true]);",
                      (1, 2), [1 + 2j, 5 + 0j], dtype="complex128")

    def test_non_mask_fallbacks(self):
        # numeric index, sparse mask and string keep the
        # general path and its errors
        self.assert_y("x=[10 20 30 40]; idx=[2 4]; y=x(idx);",
                      (1, 2), [20.0, 40.0])
        self.assert_y("x=[10 20 30 40]; idx=[1 3]; y=x(idx+1);",
                      (1, 2), [20.0, 40.0])
        self.assert_y(
            "x=[10 20 30]; m=sparse([true false true]); y=x(m);",
            (1, 2), [10.0, 30.0])
        self.assert_y("x=[10 20 30]; y=x(end);", (1, 1), [30.0])
        self.assert_y(
            "x=[10 20 30]; m=[true false true]; y=x(m & end>0);",
            (1, 2), [10.0, 30.0])
        with self.assertRaises(Exception):
            mr.run_source("x=[10 20 30]; s='ab'; y=x(s);")
        with self.assertRaises(Exception):
            mr.run_source("x=[10 20 30]; y=x(2.5);")

    def test_scalar_loop_unchanged(self):
        env = mr.run_source(
            "a=[5 6 7]; s=0; for i=1:3; s=s+a(i); end").env
        self.assertEqual(float(env["s"][0, 0]), 18.0)
        env = mr.run_source(
            "A=[1 2;3 4]; s=0; for i=1:2; for j=1:2; "
            "s=s+A(i,j); end; end").env
        self.assertEqual(float(env["s"][0, 0]), 10.0)

    def test_inline_comparison_runs_once(self):
        orig = mr.Interpreter.eval_bin
        count = [0]

        def counting(self, op, ln, rn):
            if op == ">":
                count[0] += 1
            return orig(self, op, ln, rn)

        mr.Interpreter.eval_bin = counting
        try:
            env = mr.run_source(
                "x=1:1000; y=x(x>500); s=sum(y);").env
        finally:
            mr.Interpreter.eval_bin = orig
        self.assertEqual(count[0], 1)
        self.assertEqual(float(env["s"][0, 0]), 375250.0)

    def test_witness_checksum(self):
        env = mr.run_source(
            "x=1:1000000; y=x(x>500000); s=sum(y);").env
        self.assertEqual(float(env["s"][0, 0]), 375000250000.0)
        self.assertEqual(env["y"].shape, (1, 500000))


if __name__ == "__main__":
    unittest.main()
