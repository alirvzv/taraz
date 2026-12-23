#!/usr/bin/env python3
"""Guard: vector slice orientation (external campaign wave 2).

b(2:3) of a column vector b returned a row, so the documented
response-surface form inv(B)*b(2:3) died on dimension mismatch;
MATLAB keeps the indexed vector's orientation whatever the
index shape. Witnesses: column/row slices, explicit index
vectors both ways, logical mask on a row vector, matrix linear
indexing unchanged (index shape rules there).
"""
import unittest

import numpy as np

from mr import run_source


def val(src):
    return np.asarray(run_source(src).env["x"], dtype=float)


class TestSliceOrientation(unittest.TestCase):
    def test_column_slice_stays_column(self):
        x = val("b = [10;20;30;40]; x = b(2:3);")
        self.assertEqual(x.shape, (2, 1))
        np.testing.assert_array_equal(x.ravel(), [20, 30])

    def test_row_slice_stays_row(self):
        x = val("b = [10 20 30 40]; x = b(2:3);")
        self.assertEqual(x.shape, (1, 2))

    def test_index_shape_does_not_flip(self):
        x = val("b = [10;20;30;40]; x = b([2 4]);")
        self.assertEqual(x.shape, (2, 1))
        x = val("b = [10 20 30 40]; x = b([2;4]);")
        self.assertEqual(x.shape, (1, 2))

    def test_mask_keeps_orientation(self):
        x = val("b = [1 5 2 8]; x = b(b > 3);")
        self.assertEqual(x.shape, (1, 2))
        np.testing.assert_array_equal(x.ravel(), [5, 8])

    def test_matrix_linear_index_shape_rules(self):
        x = val("A = [1 2; 3 4]; x = A([1 4]);")
        self.assertEqual(x.shape, (1, 2))
        np.testing.assert_array_equal(x.ravel(), [1, 4])


if __name__ == "__main__":
    unittest.main()
