#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for 'legacy' + TreatMissingAsDistinct in binary set ops
(Plan-2 step 165), closing the flag left by step 161.

MathWorks contract (union/intersect/setdiff/setxor pages):
- 'legacy' preserves the R2012b-and-earlier behaviour: ia/ib are
  row vectors and, for repeated values, hold the index of the
  LAST occurrence.  C itself is unchanged (sorted).  'legacy'
  cannot be combined with 'stable', and is not supported for
  categorical, datetime or duration inputs.  ismember has no
  'legacy' flag (Locb was always the lowest index).
- TreatMissingAsDistinct name-value (default true): with false,
  missing values (NaN, NaT, <missing>, <undefined>) compare
  equal instead of each being distinct -- one NaN in a union,
  NaN present in an intersect when both sides hold one, removed
  by setdiff/setxor, and found by ismember.  Documented for
  union/intersect/setdiff/setxor/ismember (and unique, which
  step 161 closed for legacy; its TreatMissingAsDistinct stays
  a flagged remainder, not redone here).

Before this step every 'legacy' / TreatMissingAsDistinct call on
the binary ops and ismember raised "unknown option".
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


class TestLegacyBinary165(unittest.TestCase):
    def test_union_legacy_row_last(self):
        e = env("[C, ia, ib] = union([9 9 1], [9 2], 'legacy');")
        self.assertTrue(np.allclose(e["C"], [[1, 2, 9]]))
        # Step 1030 (D6): common elements sourced from B --
        # ia only the A-only 1, ib every B group, last index.
        self.assertEqual(e["ia"].shape, (1, 1))
        self.assertTrue(np.allclose(e["ia"], [[3]]))
        self.assertTrue(np.allclose(e["ib"], [[2, 1]]))

    def test_intersect_legacy_row_last(self):
        e = env("[C, ia, ib] = intersect([9 9 1], [9 9 3],"
                " 'legacy');")
        self.assertTrue(np.allclose(e["C"], [[9]]))
        self.assertEqual(e["ia"].shape, (1, 1))
        self.assertTrue(np.allclose(e["ia"], [[2]]))
        self.assertTrue(np.allclose(e["ib"], [[2]]))

    def test_setdiff_legacy_row_last(self):
        e = env("[C, ia] = setdiff([9 9 1], [1], 'legacy');")
        self.assertTrue(np.allclose(e["C"], [[9]]))
        self.assertEqual(e["ia"].shape, (1, 1))
        self.assertTrue(np.allclose(e["ia"], [[2]]))

    def test_setxor_legacy_row_last(self):
        e = env("[C, ia, ib] = setxor([9 9 1], [2 2 9],"
                " 'legacy');")
        self.assertTrue(np.allclose(e["C"], [[1, 2]]))
        self.assertTrue(np.allclose(e["ia"], [[3]]))
        self.assertTrue(np.allclose(e["ib"], [[2]]))  # last 2 = 2

    def test_legacy_rows_and_empty(self):
        e = env("[C, ia, ib] = union([1 2; 1 2; 3 4], [1 2],"
                " 'rows', 'legacy');")
        self.assertTrue(np.allclose(e["C"], [[1, 2], [3, 4]]))
        # Step 1030 (D6): 'rows' legacy union too -- the common
        # [1 2] row is sourced from B.
        self.assertEqual(e["ia"].shape, (1, 1))
        self.assertTrue(np.allclose(e["ia"], [[3]]))
        self.assertTrue(np.allclose(e["ib"], [[1]]))
        e = env("[C, ia] = setdiff([1 1], [1], 'legacy');")
        self.assertEqual(e["ia"].shape, (1, 0))

    def test_legacy_nan_distinct_like_unique(self):
        e = env("[C, ia, ib] = union([NaN NaN 1], [NaN],"
                " 'legacy');")
        self.assertEqual(e["C"].shape, (1, 4))  # 1 + three NaN
        self.assertEqual(e["ia"].shape, (1, 3))
        self.assertTrue(np.allclose(e["ia"], [[3, 1, 2]]))
        self.assertTrue(np.allclose(e["ib"], [[1]]))

    def test_legacy_sorted_allowed_stable_rejected(self):
        e = env("[C, ia, ib] = union([9 9 1], [2], 'sorted',"
                " 'legacy');")
        self.assertTrue(np.allclose(e["ia"], [[3, 2]]))
        with self.assertRaises(EvalError):
            env("union([9 1], [2], 'stable', 'legacy');")

    def test_legacy_rejections(self):
        for src in ("union([9 1], [2], 'legacy', 'legacy');",
                    "union(datetime(2026,1,[1 2]),"
                    " datetime(2026,1,2), 'legacy');",
                    "intersect(categorical({'b','a'}),"
                    " categorical({'a'}), 'legacy');",
                    ):
            with self.assertRaises(EvalError, msg=src):
                env(src)


class TestTreatMissing165(unittest.TestCase):
    def test_union_missing_equal(self):
        e = env("C = union([NaN 1], [NaN 2],"
                " TreatMissingAsDistinct=false);")
        self.assertEqual(e["C"].shape, (1, 3))
        self.assertTrue(np.allclose(e["C"][0, :2], [1, 2]))
        self.assertTrue(np.isnan(e["C"][0, 2]))
        # comma-pair form and explicit true keep default behaviour
        e = env("C = union([NaN 1], [NaN 2],"
                " 'TreatMissingAsDistinct', true);")
        self.assertEqual(e["C"].shape, (1, 4))

    def test_intersect_setdiff_setxor_missing_equal(self):
        e = env("C = intersect([NaN 1], [NaN 2],"
                " TreatMissingAsDistinct=false);")
        self.assertEqual(e["C"].shape, (1, 1))
        self.assertTrue(np.isnan(e["C"][0, 0]))
        e = env("C = setdiff([NaN NaN 1], [NaN],"
                " TreatMissingAsDistinct=false);")
        self.assertTrue(np.allclose(e["C"], [[1]]))
        e = env("C = setxor([NaN 1], [NaN 2],"
                " TreatMissingAsDistinct=false);")
        self.assertTrue(np.allclose(e["C"], [[1, 2]]))
        # default: NaN never intersects / is never removed
        e = env("C = intersect([NaN 1], [NaN 2]);")
        self.assertEqual(e["C"].size, 0)

    def test_ismember_missing_equal(self):
        e = env("[L, Loc] = ismember([NaN 1 3], [2 NaN 1],"
                " TreatMissingAsDistinct=false);")
        self.assertTrue(np.array_equal(
            e["L"], np.array([[True, True, False]])))
        self.assertTrue(np.allclose(e["Loc"], [[2, 3, 0]]))
        e = env("[L, Loc] = ismember([NaN 1], [NaN 1]);")
        self.assertTrue(np.array_equal(
            e["L"], np.array([[False, True]])))

    def test_missing_equal_rows(self):
        e = env("[C, ia] = setdiff([1 NaN; 1 NaN; 2 3],"
                " [1 NaN], 'rows',"
                " TreatMissingAsDistinct=false);")
        self.assertTrue(np.allclose(e["C"], [[2, 3]]))
        self.assertTrue(np.allclose(e["ia"], [[3]]))
        e = env("[L, Loc] = ismember([1 NaN], [1 NaN; 2 3],"
                " 'rows', TreatMissingAsDistinct=false);")
        self.assertTrue(np.array_equal(e["L"], np.array([[True]])))
        self.assertTrue(np.allclose(e["Loc"], [[1]]))

    def test_missing_equal_with_legacy_and_bad_value(self):
        e = env("[C, ia, ib] = union([NaN NaN 1], [NaN],"
                " 'legacy', TreatMissingAsDistinct=false);")
        self.assertEqual(e["C"].shape, (1, 2))
        # Step 1030 (D6): the shared NaN is sourced from B.
        self.assertTrue(np.allclose(e["ia"], [[3]]))
        self.assertTrue(np.allclose(e["ib"], [[1]]))
        with self.assertRaises(EvalError):
            env("union([1], [2], TreatMissingAsDistinct=2);")
        with self.assertRaises(EvalError):
            env("union([1], [2], TreatMissingAsDistinct);")


if __name__ == "__main__":
    unittest.main()
