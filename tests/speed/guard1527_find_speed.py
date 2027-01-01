#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1527 guard: find speed cut (mr.py _find_builtin).

Root cause (step 1525 bench): find(x>0.5) at n=1e6 took 1834 ms
in Taraz vs 1.89 ms in Octave (~970x), because the builtin
list()-ified the whole array and ran five Python loops (hits,
linear, row, col, v) even when only k was requested. After:
np.flatnonzero on the column-major view, row/col/v built only
when nout > 1. Isolated builtin timing, same session, HEAD vs
patched: 1821.19 ms -> 1.02 ms, checksum identical
(length 333336, sum(idx) 166671029695).

Every expected (shape, dtype, values) below was read off the
pre-change interpreter, so this pins the semantics the speedup
must not move: row/column orientation, 2- and 3-output forms,
k with 'first'/'last'/inf/past-count, logical v staying
logical, complex pure-imaginary and NaN/Inf counting as
nonzero (-0 not), empty shapes, scalar, char, sparse, ND,
uint8/single v widening to float64, and the error cases.
"""
import time
import unittest

import numpy as np

import mr


def val(src, name):
    return mr.run_source(src).env[name]


def shape_dtype_values(src, name="k"):
    y = val(src, name)
    return y.shape, str(y.dtype), y.ravel(order="F").tolist()


class Test1527FindSpeed(unittest.TestCase):
    def assert_k(self, src, shape, values, dtype="float64", name="k"):
        self.assertEqual(shape_dtype_values(src, name),
                         (shape, dtype, values), src)

    def test_orientation_and_outputs(self):
        self.assert_k("k=find([0 5;0 7]);", (2, 1), [3.0, 4.0])
        self.assert_k("k=find([0 5 0 7]);", (1, 2), [2.0, 4.0])
        self.assert_k("k=find([0;5;0;7]);", (2, 1), [2.0, 4.0])
        self.assert_k("[r,c,v]=find([0 5;3 0]);", (2, 1), [2.0, 1.0],
                      name="r")
        self.assert_k("[r,c,v]=find([0 5;3 0]);", (2, 1), [1.0, 2.0],
                      name="c")
        self.assert_k("[r,c,v]=find([0 5;3 0]);", (2, 1), [3.0, 5.0],
                      name="v")
        self.assert_k("[r,c]=find([0 5 0 7]);", (1, 2), [1.0, 1.0],
                      name="r")
        self.assert_k("[r,c,v]=find([0 5 0 7]);", (1, 2), [5.0, 7.0],
                      name="v")

    def test_count_and_direction(self):
        self.assert_k("k=find([1 0 1 1],2);", (1, 2), [1.0, 3.0])
        self.assert_k("k=find([1 0 1 1],2,'last');", (1, 2), [3.0, 4.0])
        self.assert_k("k=find([1 0 1],10);", (1, 2), [1.0, 3.0])
        self.assert_k("k=find([1 0 1],10,'last');", (1, 2), [1.0, 3.0])
        self.assert_k("k=find([1 0 1],inf);", (1, 2), [1.0, 3.0])
        self.assert_k("k=find([1 0 1],inf,'last');", (1, 2), [1.0, 3.0])
        self.assert_k("k=find([1 0 1],'last');", (1, 2), [1.0, 3.0])

    def test_nonzero_kinds(self):
        self.assert_k("k=find([0/0 0 2 inf -0]);", (1, 3),
                      [1.0, 3.0, 4.0])
        self.assert_k("[r,c,v]=find(logical([1 0;0 1]));", (2, 1),
                      [True, True], dtype="bool", name="v")
        self.assert_k("k=find(logical([1 0 1]));", (1, 2), [1.0, 3.0])
        self.assert_k("[r,c,v]=find([0+1i 2;0 0-3i]);", (3, 1),
                      [1j, 2 + 0j, -3j], dtype="complex128", name="v")
        self.assert_k("[r,c,v]=find(uint8([0 3 0 255]));", (1, 2),
                      [3.0, 255.0], name="v")
        self.assert_k("[r,c,v]=find(single([0 1.5 0]));", (1, 1),
                      [1.5], name="v")

    def test_empty_and_scalar_shapes(self):
        for src, shape in [
                ("k=find([]);", (0, 1)),
                ("k=find(zeros(1,3));", (1, 0)),
                ("k=find(zeros(2,3));", (0, 1)),
                ("k=find(zeros(3,1));", (0, 1)),
                ("k=find(zeros(0,3));", (0, 1)),
                ("k=find(zeros(3,0));", (0, 1)),
                ("k=find(zeros(1,0));", (1, 0)),
                ("k=find(zeros(0,1));", (0, 1)),
                ("k=find(0);", (0, 1))]:
            self.assert_k(src, shape, [])
        self.assert_k("k=find(5);", (1, 1), [1.0])
        self.assert_k("[r,c,v]=find(zeros(1,3));", (1, 0), [], name="v")
        self.assert_k("[r,c,v]=find(zeros(0,3));", (0, 1), [], name="r")
        self.assert_k("[r,c,v]=find(zeros(2,2));", (0, 1), [], name="c")

    def test_char_sparse_nd(self):
        self.assert_k("k=find('abc');", (1, 3), [1.0, 2.0, 3.0])
        self.assert_k("k=find('abc',2,'last');", (1, 2), [2.0, 3.0])
        self.assert_k("k=find('');", (1, 0), [])
        env = mr.run_source("[r,c,v]=find('ab');").env
        self.assertEqual(env["v"], "ab")
        self.assertEqual(env["r"].shape, (1, 2))
        self.assert_k("k=find(sparse([0 5;3 0]));", (2, 1), [2.0, 3.0])
        self.assert_k("[r,c,v]=find(sparse([0 5;3 0]));", (2, 1),
                      [3.0, 5.0], name="v")
        self.assert_k(
            "A=zeros(2,2,2); A(2,1,2)=9; A(1,2,1)=7; k=find(A);",
            (2, 1), [3.0, 6.0])
        self.assert_k(
            "A=zeros(2,2,2); A(2,1,2)=9; [r,c,v]=find(A);",
            (1, 1), [3.0], name="c")

    def test_errors_unchanged(self):
        for src in ["k=find();", "k=find([1 0],2.5);",
                    "k=find([1 0],-1);", "k=find([1 0],'middle');",
                    "k=find({1,2});", "k=find([1 0],1,1);"]:
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)

    def test_witness_checksum_and_speed(self):
        env = mr.run_source(
            "x=sin(1:1000000); idx=find(x>0.5);"
            " n=length(idx); s=sum(idx);").env
        self.assertEqual(env["idx"].shape, (1, 333336))
        self.assertEqual(float(env["n"].ravel()[0]), 333336.0)
        self.assertEqual(float(env["s"].ravel()[0]), 166671029695.0)
        # loose regression bound on the builtin alone: ~1 ms
        # after, ~1821 ms before; 200 ms leaves load headroom
        mask = np.sin(np.arange(1, 1000001, dtype=float)
                      ).reshape(1, -1) > 0.5

        class _It:
            _nout_stack = [1]

        t0 = time.process_time()
        out = mr._find_builtin(_It(), [mask])
        elapsed = time.process_time() - t0
        self.assertEqual(out.shape, (1, 333336))
        self.assertLess(elapsed, 0.2)


if __name__ == "__main__":
    unittest.main()
