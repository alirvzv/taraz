#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 378 guard: set-operations family fuzz
(fuzz378_scratch.py, 22859 elements, 1394 cases, 3 seeds,
Python/NumPy set semantics + documented MathWorks contract):
1007 elements mismatched, all of it the five core defects
D1-D5 catalogued in fuzz378-fa.md and pinned here as
expectedFailure.  No documented name was missing, so
ext_fuzz378 registers nothing and the builtin count stays
3049.
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def val(src, var="x"):
    return np.asarray(env(src)[var], dtype=float)


class TestSetOps378(unittest.TestCase):
    def test_family_exists(self):
        for name in ("unique", "union", "intersect", "setdiff",
                     "setxor", "ismember", "ismembertol",
                     "uniquetol"):
            self.assertEqual(
                val("x=exist('%s');" % name)[0, 0], 5, name)
        self.assertEqual(len(mr.BUILTINS), 3050)

    def test_unique_orders_and_indices(self):
        e = env("[c,ia,ic]=unique([3 1 3 1]);")
        self.assertEqual(np.asarray(e["c"]).tolist(), [[1, 3]])
        self.assertEqual(np.asarray(e["ia"]).tolist(), [[2], [1]])
        self.assertEqual(np.asarray(e["ic"]).tolist(),
                         [[2], [1], [2], [1]])
        e = env("[c,ia,ic]=unique([3 1 3 1],'stable','last');")
        self.assertEqual(np.asarray(e["c"]).tolist(), [[3, 1]])
        self.assertEqual(np.asarray(e["ia"]).tolist(), [[3], [4]])
        e = env("[c,ia,ic]=unique([3;1;3],'legacy');")
        self.assertEqual(np.asarray(e["ia"]).tolist(), [[2, 3]])
        self.assertEqual(np.asarray(e["ic"]).tolist(), [[2, 1, 2]])

    def test_binary_ops(self):
        e = env("[c,ia,ib]=union([3 1 3],[2 1]);")
        self.assertEqual(np.asarray(e["c"]).tolist(), [[1, 2, 3]])
        self.assertEqual(np.asarray(e["ia"]).tolist(), [[2], [1]])
        self.assertEqual(np.asarray(e["ib"]).tolist(), [[1]])
        e = env("[c,ia,ib]=intersect([5 3 5 1],[3 5],'stable');")
        self.assertEqual(np.asarray(e["c"]).tolist(), [[5, 3]])
        self.assertEqual(np.asarray(e["ia"]).tolist(), [[1], [2]])
        self.assertEqual(np.asarray(e["ib"]).tolist(), [[2], [1]])
        e = env("[c,ia,ib]=setxor([3 1 3],[2 1]);")
        self.assertEqual(np.asarray(e["c"]).tolist(), [[2, 3]])
        self.assertEqual(val("x=union([],[1 2]);").tolist(),
                         [[1], [2]])

    def test_rows(self):
        e = env("[c,ia,ic]=unique([1 2;1 2;3 4],'rows');")
        self.assertEqual(np.asarray(e["c"]).tolist(),
                         [[1, 2], [3, 4]])
        self.assertEqual(np.asarray(e["ic"]).tolist(),
                         [[1], [1], [2]])
        e = env("[lia,locb]=ismember([1 2;3 4;3 4],"
                "[3 4;3 4],'rows');")
        self.assertEqual(np.asarray(e["lia"]).tolist(),
                         [[False], [True], [True]])
        self.assertEqual(np.asarray(e["locb"]).tolist(),
                         [[0], [1], [1]])

    def test_nan_and_missing_distinct(self):
        x = val("x=unique([1 NaN NaN 2]);")
        self.assertEqual(x.shape, (1, 4))
        self.assertTrue(np.isnan(x[0, 2:]).all())
        self.assertEqual(
            env("x=ismember(NaN,NaN);")["x"].tolist(), [[False]])
        e = env('x=unique(["a" missing "a" missing],'
                "'TreatMissingAsDistinct',false);")
        self.assertEqual(e["x"].data, [["a", None]])

    def test_text_and_complex(self):
        e = env("[c,ia,ic]=unique({'b','a','b'});")
        # Step 1030 (D1): row cellstr in, row cellstr out.
        self.assertEqual(e["c"].data, [["a", "b"]])
        self.assertEqual(env("x=unique('banana');")["x"], "abn")
        x = np.asarray(env("x=unique([3+4i 1+1i 3-4i]);")["x"])
        self.assertEqual(x.tolist(), [[1 + 1j, 3 - 4j, 3 + 4j]])

    def test_tol_family(self):
        e = env("[c,ia,ic]=uniquetol([2 1.001 1],0.01);")
        self.assertEqual(np.asarray(e["c"]).tolist(), [[1, 2]])
        self.assertEqual(np.asarray(e["ia"]).tolist(), [[3], [1]])
        e = env("[lia,locb]=ismembertol([1.001 5],"
                "[1 1.002 2],0.01,'OutputAllIndices',true);")
        self.assertEqual(np.asarray(e["lia"]).tolist(),
                         [[True, False]])
        self.assertEqual(e["locb"].shape, (1, 2))

    def test_invalid_inputs(self):
        for src in ("x=unique([1 2],'bogus');",
                    "x=union([1 2],{'a'});",
                    "x=ismembertol([1],[1],-1);",
                    "x=unique({'a'},'rows');"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)


class TestDefects378(unittest.TestCase):
    def test_d1_ismember_legacy(self):
        e = env("[lia,locb]=ismember([3 1],[1 3 3],'legacy');")
        self.assertEqual(np.asarray(e["locb"]).tolist(), [[3, 1]])

    def test_d2_mixed_text_classes(self):
        # Step 1030 (D1): row inputs give a row result.
        e = env("c=union('abc',{'d','a'});")
        self.assertEqual(e["c"].data,
                         [["a", "b", "c", "d"]])
        e = env('c=union({\'b\',\'a\'},["c" "a"]);')
        self.assertEqual(e["c"].data, [["a", "b", "c"]])

    def test_d3_setdiff_orientation(self):
        # Step 1030 (D2): setdiff follows A alone -- a row.
        self.assertEqual(val("x=setdiff([3 1 2 4],[1;2]);")
                         .tolist(), [[3, 4]])

    def test_d4_uniquetol_all_indices_shape(self):
        e = env("[c,ia,ic]=uniquetol([1 1.1 2],0.1,"
                "'OutputAllIndices',true);")
        self.assertEqual(e["ia"].shape, (1, 2))

    def test_d5_union_empty_legacy(self):
        self.assertEqual(val("x=union([],[1 2],'legacy');")
                         .tolist(), [[1, 2]])


if __name__ == "__main__":
    unittest.main()
