#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1323 guard (Lane 1, corpus/compatibility): corpus was
141/141 before the change, so one new external-style script was
added, samples/external/numeric/20_set_operations_indices.m,
covering the documented set-operation index contracts that the
corpus did not exercise: unique (sorted, first-occurrence ia, ic),
unique 'stable', ismember Locb (lowest index), intersect / union /
setdiff / setxor index partitions, and unique(...,'rows').
Expected values computed independently in Python from the
documented MathWorks semantics; no MATLAB code copied.
"""
import unittest

import numpy as np

import mr


def val(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


class TestSetOperations1323(unittest.TestCase):
    def test_unique_sorted_first_occurrence(self):
        got = val("A=[5 3 5 1 3 9 1]; [C,ia,ic]=unique(A);"
                  "y=[C(:); ia(:); ic(:)];")
        self.assertEqual(got.flatten().tolist(),
                         [1, 3, 5, 9, 4, 2, 1, 6, 3, 2, 3, 1, 2, 4, 1])

    def test_unique_stable(self):
        got = val("A=[5 3 5 1 3 9 1]; [C,ia,ic]=unique(A,'stable');"
                  "y=[C(:); ia(:); ic(:)];")
        self.assertEqual(got.flatten().tolist(),
                         [5, 3, 1, 9, 1, 2, 4, 6, 1, 2, 1, 3, 2, 4, 3])

    def test_ismember_locb_lowest_index(self):
        got = val("A=[5 3 5 1 3 9 1]; B=[3 9 7 5];"
                  "[Lia,Locb]=ismember(A,B); y=[double(Lia(:)); Locb(:)];")
        self.assertEqual(got.flatten().tolist(),
                         [1, 1, 1, 0, 1, 1, 0, 4, 1, 4, 0, 1, 2, 0])

    def test_intersect_indices(self):
        got = val("A=[5 3 5 1 3 9 1]; B=[3 9 7 5];"
                  "[C,ia,ib]=intersect(A,B); y=[C(:); ia(:); ib(:)];")
        self.assertEqual(got.flatten().tolist(),
                         [3, 5, 9, 2, 1, 6, 1, 4, 2])

    def test_union_index_partition(self):
        got = val("A=[5 3 5 1 3 9 1]; B=[3 9 7 5];"
                  "[C,ia,ib]=union(A,B); y=[C(:); ia(:); ib(:)];")
        self.assertEqual(got.flatten().tolist(),
                         [1, 3, 5, 7, 9, 4, 2, 1, 6, 3])

    def test_setdiff_and_setxor(self):
        got = val("A=[5 3 5 1 3 9 1]; B=[3 9 7 5];"
                  "[Cd,iad]=setdiff(A,B); [Cx,iax,ibx]=setxor(A,B);"
                  "y=[Cd(:); iad(:); Cx(:); iax(:); ibx(:)];")
        self.assertEqual(got.flatten().tolist(), [1, 4, 1, 7, 4, 3])

    def test_unique_rows(self):
        got = val("M=[2 5; 1 9; 2 3; 1 9]; [Mr,imr,icr]=unique(M,'rows');"
                  "y=[Mr(:); imr(:); icr(:)];")
        self.assertEqual(got.flatten().tolist(),
                         [1, 2, 2, 9, 3, 5, 2, 3, 1, 3, 1, 2, 1])


if __name__ == "__main__":
    unittest.main()
