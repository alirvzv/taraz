#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1498 guard: empty selection + empty RHS is a no-op,
not a multi-dimension deletion.

Witness: corpus48 Chapter 6 (LUFactorisationScript and
decompositionScript, pinned third-party course scripts) died
at L(k+1:n,k) = A(k+1:n,k)/A(k,k) when k=n: both sides are
0x1, MATLAB/Octave treat it as assigning nothing to nothing.
Taraz routed every empty RHS to deletion and then refused
the two non-colon subscripts.

Oracle: GNU Octave on this machine, 2027-01-01:
B(4:3,3)=A(4:3,3)/2, B(4:3,3)=[], B(2,4:3)=[], B([],2)=[]
and B(1:0,:)=zeros(0,3) all keep B 3x3 unchanged, while
B(2,2)=[] errors "a null assignment can only have one
non-colon index". Real deletions A(:,2)=[] / A(2,:)=[]
must keep deleting.
"""
import unittest

import numpy as np

import mr
from mr import EvalError


def run(src):
    return mr.run_source(src).env


A = "A=[1 2 3;4 5 6;7 8 9];"


class Test1498(unittest.TestCase):
    def test_empty_range_both_sides_noop(self):
        # Gholam: دقیقاً الگوی LU فصل ۶؛ در k=n هر دو طرف خالی‌اند.
        env = run(A + "L=eye(3);"
                  "for k=1:3; L(k+1:3,k)=A(k+1:3,k)/A(k,k); end;"
                  "b=L;")
        np.testing.assert_allclose(
            np.asarray(env["b"], dtype=float),
            [[1, 0, 0], [4, 1, 0], [7, 8 / 5, 1]])

    def test_empty_selection_variants_noop(self):
        # Gholam: هر برش خالی با مقدار خالی، هر چند بعد، نُ‌اپ است.
        for stmt in ("B(4:3,3)=[];", "B(2,4:3)=[];",
                     "B([],2)=[];", "B(4:3,:)=[];",
                     "B(:,[])=[];", "B(1:0,:)=zeros(0,3);",
                     "B([false false false],2)=[];"):
            env = run(A + "B=A;" + stmt + "s=size(B);")
            np.testing.assert_allclose(
                np.asarray(env["B"], dtype=float),
                [[1, 2, 3], [4, 5, 6], [7, 8, 9]], err_msg=stmt)
            np.testing.assert_allclose(
                np.asarray(env["s"], dtype=float), [[3, 3]],
                err_msg=stmt)

    def test_real_deletion_still_deletes(self):
        # Gholam: حذف واقعی یک‌بعدی دست نخورده می‌ماند.
        env = run(A + "B=A; B(:,2)=[]; C=A; C(2,:)=[];")
        np.testing.assert_allclose(
            np.asarray(env["B"], dtype=float),
            [[1, 3], [4, 6], [7, 9]])
        np.testing.assert_allclose(
            np.asarray(env["C"], dtype=float),
            [[1, 2, 3], [7, 8, 9]])

    def test_nonempty_multi_dim_delete_still_errors(self):
        # Gholam: برش غیرخالی چندبعدی با [] همچنان خطاست،
        # مثل Octave: a null assignment can only have one
        # non-colon index.
        for stmt in ("B(2,2)=[];", "B(1:2,2)=[];"):
            with self.assertRaises(EvalError, msg=stmt):
                run(A + "B=A;" + stmt)


if __name__ == "__main__":
    unittest.main()
