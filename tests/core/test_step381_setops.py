#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 381 (Lane 1): close set-operations defects D1-D5
catalogued in fuzz378-fa.md.  Witness: fuzz378_scratch.py
22859 elements / 1394 cases, 1007 mismatched before,
0 after.  Each defect was checked against the documented
MathWorks contract before fixing; none was rejected.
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


class TestD1IsmemberLegacy(unittest.TestCase):
    def test_highest_index_in_b(self):
        e = env("[lia,locb]=ismember([3 1],[1 3 3],'legacy');")
        self.assertEqual(np.asarray(e["lia"]).tolist(),
                         [[True, True]])
        self.assertEqual(np.asarray(e["locb"]).tolist(),
                         [[3, 1]])
        # without 'legacy' Locb stays the lowest index
        e = env("[lia,locb]=ismember([3 1],[1 3 3]);")
        self.assertEqual(np.asarray(e["locb"]).tolist(),
                         [[2, 1]])

    def test_legacy_combines_with_rows(self):
        for src in ("[lia,locb]=ismember([1 2;3 4],"
                    "[3 4;1 2;3 4],'rows','legacy');",
                    "[lia,locb]=ismember([1 2;3 4],"
                    "[3 4;1 2;3 4],'legacy','rows');"):
            e = env(src)
            self.assertEqual(np.asarray(e["locb"]).tolist(),
                             [[2], [3]], src)

    def test_legacy_text_and_nan(self):
        e = env("[lia,locb]=ismember({'a','b'},"
                "{'b','a','a'},'legacy');")
        self.assertEqual(np.asarray(e["locb"]).tolist(),
                         [[3, 1]])
        e = env("[lia,locb]=ismember([NaN 1],[1 1 NaN],"
                "'legacy');")
        self.assertEqual(np.asarray(e["lia"]).tolist(),
                         [[False, True]])
        self.assertEqual(np.asarray(e["locb"]).tolist(),
                         [[0, 2]])

    def test_legacy_duplicate_rejected(self):
        with self.assertRaises(mr.EvalError):
            env("x=ismember([1],[1],'legacy','legacy');")


class TestD2MixedTextClasses(unittest.TestCase):
    def test_char_with_cellstr(self):
        # Step 1030 (D1): row inputs give a row cellstr.
        e = env("c=union('abc',{'d','a'});")
        self.assertEqual(e["c"].data,
                         [["a", "b", "c", "d"]])
        e = env("c=union({'d','a'},'abc');")
        self.assertEqual(e["c"].data,
                         [["a", "b", "c", "d"]])
        e = env("[c,ia,ib]=intersect('abc',{'b','x','a'});")
        self.assertEqual(e["c"].data, [["a", "b"]])
        self.assertEqual(np.asarray(e["ia"]).tolist(),
                         [[1], [2]])
        self.assertEqual(np.asarray(e["ib"]).tolist(),
                         [[3], [1]])
        e = env("[c,ia]=setdiff('abc',{'b'});")
        self.assertEqual(e["c"].data, [["a", "c"]])
        e = env("c=setxor('ab',{'b','c'});")
        self.assertEqual(e["c"].data, [["a", "c"]])

    def test_cellstr_with_string(self):
        # Step 1030 (D1): row inputs give a row string array.
        e = env('c=union({\'b\',\'a\'},["c" "a"]);')
        self.assertEqual(e["c"].data, [["a", "b", "c"]])
        e = env('c=union(["c" "a"],{\'b\',\'a\'});')
        self.assertEqual(e["c"].data, [["a", "b", "c"]])
        e = env('c=intersect({\'a\',\'b\'},["b" "c"]);')
        self.assertEqual(e["c"].data, [["b"]])
        e = env('c=setdiff(["a" "b"],{\'b\'});')
        self.assertEqual(e["c"].data, [["a"]])
        e = env('c=setxor({\'a\',\'b\'},["b" "c"]);')
        self.assertEqual(e["c"].data, [["a", "c"]])

    def test_cellstr_string_missing_and_stable(self):
        e = env('c=union({\'b\'},["a" missing]);')
        self.assertEqual(e["c"].data, [["a", "b", None]])
        e = env('c=union({\'b\',\'a\'},["c" "a"],\'stable\');')
        self.assertEqual(e["c"].data, [["b", "a", "c"]])

    def test_string_with_char_still_rejected(self):
        with self.assertRaises(mr.EvalError):
            env('c=union(["a"],\'b\');')


class TestD3SetdiffOrientation(unittest.TestCase):
    def test_row_a_column_b_gives_row(self):
        # Step 1030 (D2): setdiff follows A alone.
        self.assertEqual(val("x=setdiff([3 1 2 4],[1;2]);")
                         .tolist(), [[3, 4]])

    def test_both_row_stays_row(self):
        self.assertEqual(val("x=setdiff([3 1 2 4],[1 2]);")
                         .tolist(), [[3, 4]])
        self.assertEqual(val("x=setdiff([1 2],[1 2]);").shape,
                         (1, 0))

    def test_column_a_row_b_gives_column(self):
        self.assertEqual(val("x=setdiff([3;1;2;4],[1 2]);")
                         .tolist(), [[3], [4]])


class TestD4UniquetolAllIndicesShape(unittest.TestCase):
    def test_row_c_row_of_cells(self):
        e = env("[c,ia,ic]=uniquetol([1 1.1 2],0.1,"
                "'OutputAllIndices',true);")
        self.assertEqual(np.asarray(e["c"]).tolist(),
                         [[1, 2]])
        self.assertEqual(e["ia"].shape, (1, 2))
        self.assertEqual(
            [np.asarray(cell).tolist()
             for cell in e["ia"].data[0]],
            [[[1], [2]], [[3]]])

    def test_column_c_column_of_cells(self):
        e = env("[c,ia,ic]=uniquetol([1;1.1;2],0.1,"
                "'OutputAllIndices',true);")
        self.assertEqual(e["ia"].shape, (2, 1))

    def test_byrows_ia_stays_column(self):
        e = env("[c,ia,ic]=uniquetol([1 2;1 2;3 4],0.1,"
                "'ByRows',true,'OutputAllIndices',true);")
        self.assertEqual(np.asarray(e["c"]).shape, (2, 2))
        self.assertEqual(e["ia"].shape, (2, 1))


class TestD5UnionEmptyLegacy(unittest.TestCase):
    def test_empty_with_row_legacy_is_row(self):
        self.assertEqual(val("x=union([],[1 2],'legacy');")
                         .tolist(), [[1, 2]])
        self.assertEqual(val("x=union([1 2],[],'legacy');")
                         .tolist(), [[1, 2]])

    def test_empty_with_row_without_legacy_is_column(self):
        self.assertEqual(val("x=union([],[1 2]);").tolist(),
                         [[1], [2]])

    def test_empty_with_column_legacy_is_column(self):
        self.assertEqual(val("x=union([],[1;2],'legacy');")
                         .tolist(), [[1], [2]])


if __name__ == "__main__":
    unittest.main()
