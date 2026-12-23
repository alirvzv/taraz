#!/usr/bin/env python3
"""Guard for Plan-2 step 110: reversal of deviations D01/D02.

sum/mean/prod/min/max without a dimension operated on the whole
matrix in Taraz (COMPAT-fa.md D01/D02); MATLAB operates along the
first non-singleton dimension (column-wise for a matrix).  The
external sample doe/13_mean_matrix_column_means was the sole
failure of the 134-sample external suite for exactly this reason.

Witnesses are the documented MATLAB semantics and closed forms:
- doe/13 data column means [28/3, 40/3, 51/3, 65/3];
- sum/mean/prod/min/max of [1 2;3 4] column-wise, 'all' total,
  explicit dim unchanged, vector/scalar unchanged;
- [M,I] = min/max(A) index within each column;
- first non-singleton dimension: row vector, 1x1x3 page, empty
  0x3 (sum -> [0 0 0], mean -> NaNs), sum([]) = 0, mean([]) NaN;
- NaN: mean propagates per column, min omits per column.
"""
import math
import unittest

import numpy as np

from mr import run_source


def val(src, name="r"):
    return np.asarray(run_source(src).env[name], dtype=float)


class TestD01D02(unittest.TestCase):
    def test_doe13_column_means(self):
        r = val("y=[8 13 15 20;6 16 17 24;14 11 19 21]; r=mean(y);")
        self.assertEqual(r.shape, (1, 4))
        np.testing.assert_allclose(
            r, [[28 / 3, 40 / 3, 51 / 3, 65 / 3]])

    def test_matrix_columnwise(self):
        np.testing.assert_allclose(
            val("r=sum([1 2;3 4]);"), [[4, 6]])
        np.testing.assert_allclose(
            val("r=mean([1 2;3 4]);"), [[2, 3]])
        np.testing.assert_allclose(
            val("r=prod([1 2;3 4]);"), [[3, 8]])
        np.testing.assert_allclose(
            val("r=min([1 2;3 4]);"), [[1, 2]])
        np.testing.assert_allclose(
            val("r=max([1 2;3 4]);"), [[3, 4]])

    def test_all_and_dim_unchanged(self):
        self.assertEqual(val("r=sum([1 2;3 4],'all');")[0, 0], 10)
        self.assertEqual(val("r=mean([1 2;3 4],'all');")[0, 0], 2.5)
        self.assertEqual(val("r=min([1 2;3 4],[],'all');")[0, 0], 1)
        np.testing.assert_allclose(
            val("r=sum([1 2;3 4],2);"), [[3], [7]])
        np.testing.assert_allclose(
            val("r=sum(sum([1 2;3 4]));"), [[10]])

    def test_vector_scalar_unchanged(self):
        self.assertEqual(val("r=mean([1;2;3]);")[0, 0], 2)
        self.assertEqual(val("r=mean([1 2 3]);")[0, 0], 2)
        self.assertEqual(val("r=sum(5);")[0, 0], 5)
        self.assertEqual(val("r=min([3 1 2]);")[0, 0], 1)

    def test_minmax_index_per_column(self):
        e = run_source("[m,i]=min([3 2;1 4]);").env
        np.testing.assert_allclose(np.asarray(e["m"], float), [[1, 2]])
        np.testing.assert_allclose(np.asarray(e["i"], float), [[2, 1]])
        e = run_source("[m,i]=max([3 2;1 4]);").env
        np.testing.assert_allclose(np.asarray(e["m"], float), [[3, 4]])
        np.testing.assert_allclose(np.asarray(e["i"], float), [[1, 2]])

    def test_first_nonsingleton(self):
        # 1x1x3 page: operates along dimension 3 -> scalar.
        r = val("a=zeros(1,1,3); a(1,1,1)=1; a(1,1,2)=2;"
                " a(1,1,3)=3; r=sum(a);")
        self.assertEqual(r.ravel()[0], 6)
        # 1x3 row: along dimension 2.
        self.assertEqual(val("r=sum([1 2 3]);")[0, 0], 6)

    def test_empty(self):
        self.assertEqual(val("r=sum([]);")[0, 0], 0)
        self.assertTrue(math.isnan(val("r=mean([]);")[0, 0]))
        self.assertEqual(val("r=prod([]);")[0, 0], 1)
        np.testing.assert_allclose(
            val("r=sum(zeros(0,3));"), [[0, 0, 0]])
        r = val("r=mean(zeros(0,3));")
        self.assertEqual(r.shape, (1, 3))
        self.assertTrue(np.all(np.isnan(r)))
        self.assertEqual(val("r=min([]);").size, 0)

    def test_nan_per_column(self):
        r = val("r=mean([1 nan;3 4]);")
        self.assertEqual(r[0, 0], 2)
        self.assertTrue(math.isnan(r[0, 1]))
        np.testing.assert_allclose(
            val("r=min([1 nan;3 4]);"), [[1, 4]])
        np.testing.assert_allclose(
            val("r=sum([1 nan;3 4],'omitnan');"), [[4, 4]])


if __name__ == "__main__":
    unittest.main()
