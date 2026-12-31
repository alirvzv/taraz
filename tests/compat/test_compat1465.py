#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1465 (Lane 1): groupsummary with a
datetime/duration grouping variable and no binning -- the
adjacent gap left by step 1464 (X27 closed it for
groupfilter/groupcounts/grouptransform in ext_compat241).

Before: every form below raised "datetime عدد نیست" /
"duration عدد نیست" because column_values in ext_compat189
did not know the time types and fell through to numeric().
After: grouping is by serial value, groups sorted, BG and
the table grouping column keep the datetime/duration type,
NaT/missing duration is the missing group (last, dropped
with IncludeMissingGroups=false).  Reference values are
hand-computed.  Time-unit groupbins and datetime/duration
as data stay rejected by name (unchanged scope).
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


class ArrayForm(unittest.TestCase):
    def test_datetime_groups(self):
        e = env("[B,BG,BC] = groupsummary([10;20;30;40],"
                " datetime(2024,1,[1;1;2;2]), 'mean');"
                " c = class(BG); d = day(BG);")
        np.testing.assert_allclose(arr(e, "B"), [[15], [35]])
        np.testing.assert_allclose(arr(e, "BC"), [[2], [2]])
        self.assertEqual(e["c"], "datetime")
        np.testing.assert_allclose(arr(e, "d"), [[1], [2]])

    def test_duration_groups(self):
        e = env("[B,BG,BC] = groupsummary([10;20;30;40],"
                " hours([2;2;1;1]), 'sum');"
                " c = class(BG); h = hours(BG);")
        # groups sorted by value: 1h first, then 2h
        np.testing.assert_allclose(arr(e, "B"), [[70], [30]])
        self.assertEqual(e["c"], "duration")
        np.testing.assert_allclose(arr(e, "h"), [[1], [2]])

    def test_row_vector_grouping(self):
        e = env("[B,BG,BC] = groupsummary([10;20;30;40],"
                " datetime(2024,1,[1 1 2 2]), 'mean');"
                " d = day(BG);")
        np.testing.assert_allclose(arr(e, "B"), [[15], [35]])
        np.testing.assert_allclose(arr(e, "d"), [[1], [2]])

    def test_nat_is_missing_group_last(self):
        e = env("[B,BG,BC] = groupsummary([10;20;30],"
                " [datetime(2024,1,1);NaT;datetime(2024,1,1)],"
                " 'mean'); d = day(BG);")
        np.testing.assert_allclose(arr(e, "B"), [[20], [20]])
        np.testing.assert_allclose(arr(e, "BC"), [[2], [1]])
        np.testing.assert_allclose(arr(e, "d"), [[1], [np.nan]],
                                   equal_nan=True)

    def test_include_missing_false_drops_nat(self):
        e = env("[B,BG,BC] = groupsummary([10;20;30],"
                " [datetime(2024,1,1);NaT;datetime(2024,1,1)],"
                " 'mean', 'IncludeMissingGroups', false);")
        np.testing.assert_allclose(arr(e, "B"), [[20]])
        np.testing.assert_allclose(arr(e, "BC"), [[2]])

    def test_cell_mixed_datetime_numeric(self):
        e = env("[B,BG,BC] = groupsummary([10;20;30;40],"
                " {datetime(2024,1,[1;1;1;1]), [1;1;2;2]},"
                " 'sum'); c = class(BG{1}); d = day(BG{1});")
        np.testing.assert_allclose(arr(e, "B"), [[30], [70]])
        self.assertEqual(e["c"], "datetime")
        np.testing.assert_allclose(arr(e, "d"), [[1], [1]])

    def test_multicolumn_datetime_matrix(self):
        e = env("[B,BG,BC] = groupsummary([10;20;30;40],"
                " [datetime(2024,1,[1;1;1;1])"
                "  datetime(2024,2,[1;1;2;2])], 'sum');")
        np.testing.assert_allclose(arr(e, "B"), [[30], [70]])
        np.testing.assert_allclose(arr(e, "BC"), [[2], [2]])

    def test_none_bins_keeps_datetime(self):
        e = env("[B,BG,BC] = groupsummary([10;20;30;40],"
                " datetime(2024,1,[1;1;2;2]), 'none', 'mean');"
                " c = class(BG);")
        np.testing.assert_allclose(arr(e, "B"), [[15], [35]])
        self.assertEqual(e["c"], "datetime")

    def test_include_empty_groups(self):
        e = env("[B,BG,BC] = groupsummary([10;20],"
                " {datetime(2024,1,[1;2]), [1;2]}, 'mean',"
                " 'IncludeEmptyGroups', true);")
        np.testing.assert_allclose(
            arr(e, "B"), [[10], [np.nan], [np.nan], [20]],
            equal_nan=True)
        np.testing.assert_allclose(arr(e, "BC"),
                                   [[1], [0], [0], [1]])


class TableForm(unittest.TestCase):
    def test_datetime_grouping_column(self):
        e = env("T = table(datetime(2024,1,[1;1;2;2]),"
                " [10;20;30;40],"
                " 'VariableNames', {'D','X'});"
                " G = groupsummary(T, 'D', 'mean', 'X');"
                " c = class(G.D); d = day(G.D);"
                " m = G.mean_X; gc = G.GroupCount;")
        self.assertEqual(e["c"], "datetime")
        np.testing.assert_allclose(arr(e, "d"), [[1], [2]])
        np.testing.assert_allclose(arr(e, "m"), [[15], [35]])
        np.testing.assert_allclose(arr(e, "gc"), [[2], [2]])

    def test_duration_grouping_column(self):
        e = env("T = table(hours([1;1;2;2]), [10;20;30;40],"
                " 'VariableNames', {'D','X'});"
                " G = groupsummary(T, 'D', 'mean', 'X');"
                " c = class(G.D); h = hours(G.D);")
        self.assertEqual(e["c"], "duration")
        np.testing.assert_allclose(arr(e, "h"), [[1], [2]])

    def test_counts_only_and_default_datavars(self):
        e = env("T = table(datetime(2024,1,[1;1;2;2]),"
                " [10;20;30;40],"
                " 'VariableNames', {'D','X'});"
                " G = groupsummary(T, 'D'); gc = G.GroupCount;"
                " H = groupsummary(T, 'D', 'sum');"
                " s = H.sum_X;")
        np.testing.assert_allclose(arr(e, "gc"), [[2], [2]])
        np.testing.assert_allclose(arr(e, "s"), [[30], [70]])


class StillRejected(unittest.TestCase):
    def test_time_unit_bins(self):
        # غلام (گام ۱۴۶۸): پین رد شدن برداشته شد؛ بازهٔ
        # زمانی حالا کار می‌کند و نگهبانش test_compat1468
        # است
        e = env("B = groupsummary([10;20],"
                " datetime(2024,1,[1;2]), 'month', 'mean');")
        np.testing.assert_allclose(arr(e, "B"), [[15]])

    def test_datetime_as_data(self):
        with self.assertRaises(EvalError):
            run_source("B = groupsummary("
                       "datetime(2024,1,[1;2]), [1;1], 'mean');")


if __name__ == "__main__":
    unittest.main()
