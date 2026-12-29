#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 186 guard: the set family (unique, ismember,
intersect, union, setdiff, setxor, ismembertol).

Witness: fuzz_186.py, seeded differential fuzz against the
MathWorks contract implemented independently in the harness --
6,229 cases per seed, 1,301/1,305/1,311 mismatches on seeds
186186/2718/42 (3,917/18,687).  The ordinary contract is exact
(unique/binary/ismember real+rows+legacy+empty, logical,
cellstr, char, errors all 100% per seed); every mismatch is a
core mr.py defect an ext module cannot override (the loader
raises on a name collision), classified in ext_fuzz186.py.

TestSetFamilyGreen pins the correct behaviour.
TestCoreDefects186 encodes the correct MATLAB behaviour for
each defect class (red until the coordinator applies the
mr.py patch in ext_fuzz186.py):
  1. complex input truncated to its real part in unique /
     union / intersect / setdiff / setxor / ismember
     (1,075-1,089 fuzz cases per seed).
  2. unique rejects TreatMissingAsDistinct (120 per seed).
  3. ismembertol default DataScale poisoned by NaN
     (66/62/60 per seed).
  4. ismembertol rejects ND input (40 per seed).
"""
import unittest
import warnings

import numpy as np

import mr

warnings.filterwarnings("ignore")


def run(src):
    return mr.run_source(src).env


def arr(src, name="c"):
    return np.asarray(run(src)[name])


class TestSetFamilyGreen(unittest.TestCase):
    def test_unique_order_occurrence_indices(self):
        env = run("[c,ia,ic]=unique([3 1 3 2 1]);")
        np.testing.assert_array_equal(env["c"], [[1., 2., 3.]])
        np.testing.assert_array_equal(env["ia"], [[2.], [4.], [1.]])
        np.testing.assert_array_equal(
            env["ic"], [[3.], [1.], [3.], [2.], [1.]])
        env = run("[c,ia,ic]=unique([3;1;3],'stable','last');")
        np.testing.assert_array_equal(env["c"], [[3.], [1.]])
        np.testing.assert_array_equal(env["ia"], [[3.], [2.]])
        np.testing.assert_array_equal(env["ic"], [[1.], [2.], [1.]])

    def test_unique_nan_distinct_and_rows(self):
        env = run("[c,ia,ic]=unique([1 NaN NaN 1]);")
        self.assertEqual(env["c"].shape, (1, 3))
        self.assertTrue(np.isnan(env["c"][0, 1:]).all())
        np.testing.assert_array_equal(
            env["ic"], [[1.], [2.], [3.], [1.]])
        env = run("[c,ia,ic]=unique([2 1;1 2;2 1],'rows');")
        np.testing.assert_array_equal(
            env["c"], [[1., 2.], [2., 1.]])
        np.testing.assert_array_equal(env["ia"], [[2.], [1.]])

    def test_binary_orientation_and_indices(self):
        env = run("[c,ia,ib]=union([3 1],[2 1]);")
        np.testing.assert_array_equal(env["c"], [[1., 2., 3.]])
        np.testing.assert_array_equal(env["ia"], [[2.], [1.]])
        np.testing.assert_array_equal(env["ib"], [[1.]])
        # column unless both inputs are row vectors
        self.assertEqual(arr("c=union([3;1],[2 1]);").shape, (3, 1))
        self.assertEqual(arr("c=union([],[1 2]);").shape, (2, 1))
        self.assertEqual(arr("c=union([],[]);").shape, (0, 0))
        # setdiff follows A's orientation
        self.assertEqual(arr("c=setdiff([3 1],[1;2]);").shape, (1, 1))
        env = run("[c,ia,ib]=setxor([3 1],[2 1],'stable');")
        np.testing.assert_array_equal(env["c"], [[3., 2.]])
        np.testing.assert_array_equal(env["ia"], [[1.]])
        np.testing.assert_array_equal(env["ib"], [[1.]])
        env = run("[c,ia,ib]=intersect([2 1 3],[3 2],'stable');")
        np.testing.assert_array_equal(env["c"], [[2., 3.]])
        np.testing.assert_array_equal(env["ib"], [[2.], [1.]])

    def test_binary_nan_and_treatmissing(self):
        c = arr("c=union([NaN 1],[NaN 2]);")
        self.assertEqual(c.shape, (1, 4))
        self.assertEqual(arr("c=intersect([NaN 1],[NaN]);").shape,
                         (1, 0))
        c = arr("c=union([NaN 1],[NaN],"
                "'TreatMissingAsDistinct',false);")
        self.assertEqual(c.shape, (1, 2))
        env = run("[l,loc]=ismember([NaN 1],[1 NaN],"
                  "'TreatMissingAsDistinct',false);")
        np.testing.assert_array_equal(env["l"], [[True, True]])
        np.testing.assert_array_equal(env["loc"], [[2., 1.]])

    def test_ismember(self):
        env = run("[l,loc]=ismember([1 NaN 2],[2 NaN 1 1]);")
        np.testing.assert_array_equal(
            env["l"], [[True, False, True]])
        np.testing.assert_array_equal(env["loc"], [[3., 0., 1.]])
        env = run("[l,loc]=ismember([1 2;3 4],[3 4;1 2],'rows');")
        np.testing.assert_array_equal(env["loc"], [[2.], [1.]])

    def test_legacy(self):
        env = run("[c,ia,ic]=unique([2 1 2],'legacy');")
        np.testing.assert_array_equal(env["ia"], [[2., 3.]])
        np.testing.assert_array_equal(env["ic"], [[2., 1., 2.]])
        env = run("[c,ia,ib]=union([2 1],[1 3],'legacy');")
        # Step 1030 (D6): common 1 sourced from B.
        np.testing.assert_array_equal(env["ia"], [[1.]])
        np.testing.assert_array_equal(env["ib"], [[1., 2.]])

    def test_ismembertol(self):
        env = run("[l,loc]=ismembertol([1 2 3],[1.001 3],0.01,"
                  "'DataScale',1);")
        np.testing.assert_array_equal(
            env["l"], [[True, False, True]])
        np.testing.assert_array_equal(env["loc"], [[1., 0., 2.]])
        env = run("[l,loc]=ismembertol([1 2;3 4],[1 2],0.01,"
                  "'ByRows',true);")
        np.testing.assert_array_equal(env["l"], [[True], [False]])
        env = run("[l,loc]=ismembertol([1 2],[1.05 1.95 2.04],"
                  "0.1,'DataScale',1,'OutputAllIndices',true);")
        cells = [env["loc"].data[0][j].ravel().tolist()
                 for j in range(2)]
        self.assertEqual(cells, [[1.0], [2.0, 3.0]])
        # default scale is max(abs([A(:);B(:)]))
        env = run("[l,loc]=ismembertol([100],[60],0.5);")
        np.testing.assert_array_equal(env["l"], [[True]])

    def test_logical_char_cellstr(self):
        np.testing.assert_array_equal(
            arr("c=unique([true false true]);"), [[False, True]])
        self.assertEqual(run("c=unique('banana');")["c"], "abn")
        env = run("[c,ia,ic]=unique({'b';'a';'b'});")
        self.assertEqual([r[0] for r in env["c"].data], ["a", "b"])

    def test_errors(self):
        for src in ["c=unique([1 2],'stable','sorted');",
                    "c=unique([1 2],'first','last');",
                    "c=union([1],[2],'first');",
                    "c=setdiff([1],[2],'stable','legacy');",
                    "c=union([1 2],[1 2 3],'rows');",
                    "l=ismember([1],[1],'stable');",
                    "l=ismembertol([1],[1],0);",
                    "l=ismembertol([1 2],[1],0.1,'ByRows',true);"]:
            with self.assertRaises(mr.EvalError, msg=src):
                run(src)


class TestCoreDefects186(unittest.TestCase):
    """One test per defect class (see module docstring)."""

    def test_complex_not_truncated(self):
        env = run("[c,ia,ic]=unique([1+2i 1-2i 1+2i 1i]);")
        np.testing.assert_array_equal(
            env["c"], [[1j, 1 - 2j, 1 + 2j]])
        np.testing.assert_array_equal(env["ia"], [[4.], [2.], [1.]])
        np.testing.assert_array_equal(
            env["ic"], [[3.], [2.], [3.], [1.]])
        self.assertEqual(
            arr("c=intersect([1+1i],[1-1i]);").shape, (1, 0))
        np.testing.assert_array_equal(
            arr("c=union([1+1i 2],[2 3i]);"),
            [[1 + 1j, 2 + 0j, 3j]])
        np.testing.assert_array_equal(
            arr("c=setdiff([1+1i 2],[1+1i]);"), [[2 + 0j]])
        env = run("[l,loc]=ismember([1i 1+1i],[0 1+1i]);")
        np.testing.assert_array_equal(env["l"], [[False, True]])
        np.testing.assert_array_equal(env["loc"], [[0., 2.]])
        np.testing.assert_array_equal(
            arr("c=unique([1+1i 1+1i;2 2],'rows');"),
            [[1 + 1j, 1 + 1j], [2 + 0j, 2 + 0j]])
        # NaN in either part is missing and distinct
        c = arr("c=unique([NaN+1i 1+NaN*1i 1]);")
        self.assertEqual(c.shape, (1, 3))
        self.assertTrue(np.iscomplexobj(c))

    def test_unique_treatmissingasdistinct(self):
        env = run("[c,ia,ic]=unique([1 NaN NaN 1],"
                  "'TreatMissingAsDistinct',false);")
        self.assertEqual(env["c"].shape, (1, 2))
        self.assertEqual(env["c"][0, 0], 1)
        self.assertTrue(np.isnan(env["c"][0, 1]))
        np.testing.assert_array_equal(env["ia"], [[1.], [2.]])
        np.testing.assert_array_equal(
            env["ic"], [[1.], [2.], [2.], [1.]])
        env = run("[c,ia,ic]=unique([NaN 1;NaN 1;2 3],'rows',"
                  "'TreatMissingAsDistinct',false);")
        self.assertEqual(env["c"].shape, (2, 2))
        # the NaN row sorts last, as missing values do
        np.testing.assert_array_equal(env["ic"], [[2.], [2.], [1.]])

    def test_ismembertol_default_scale_ignores_nan(self):
        env = run("[l,loc]=ismembertol([100 NaN],[60],0.5);")
        np.testing.assert_array_equal(env["l"], [[True, False]])
        np.testing.assert_array_equal(env["loc"], [[1., 0.]])
        env = run("[l,loc]=ismembertol([1 50],[1 NaN;1 5],0.1,"
                  "'ByRows',true);")
        np.testing.assert_array_equal(env["l"], [[False]])
        np.testing.assert_array_equal(env["loc"], [[0.]])

    def test_ismembertol_nd(self):
        env = run("[l,loc]=ismembertol(reshape([1 2 3 4],2,1,2),"
                  "[1 4],0.01,'DataScale',1);")
        self.assertEqual(env["l"].shape, (2, 1, 2))
        np.testing.assert_array_equal(
            env["l"].ravel(order="F"),
            [True, False, False, True])
        np.testing.assert_array_equal(
            env["loc"].ravel(order="F"), [1., 0., 0., 2.])


if __name__ == "__main__":
    unittest.main()
