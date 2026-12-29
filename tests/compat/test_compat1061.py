#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1061 guard (Lane 1): the seven datetime/duration defect
classes of fuzz1057, closed.  Witness: the same seeded fuzzer,
fuzz/fuzz1057.py -- 4,285 cases, mismatches 1,196 -> 0
(D1 datetime overflow 111, D2 duration/datetime functions 783,
D3 colon sequences 141, D4 dateshift dayofweek time 120,
D5 datestr quarter codes + vector char matrix 34,
D6 char/string/cellstr conversion 4, D7 empty shapes 3).
Oracle: documented MATLAB semantics, as fuzz1057 computed it
independently in Python.  This guard pins the forms the fuzzer
does not reach: unit/ties rounding, second outputs, matrix
reductions, negative colon steps, for-loop colon iteration,
char-matrix round trips, and the documented errors that must
stay errors.
"""
import unittest

import numpy as np

import mr


def val(src, name="y"):
    return mr.run_source(src).env[name]


def assert_arr(case, src, expected):
    got = np.asarray(val(src), dtype=float)
    exp = np.asarray(expected, dtype=float)
    case.assertEqual(got.shape, exp.shape, src)
    case.assertTrue(np.allclose(got, exp, equal_nan=True,
                                rtol=0, atol=1e-9), src)


class TestD1Overflow(unittest.TestCase):
    def test_components_normalize(self):
        assert_arr(self, "y=datenum(datetime(2023,13,1))",
                   [[739252]])
        assert_arr(self, "y=datenum(datetime(2023,0,15))",
                   [[738870]])  # month 0 rolls back, no clamp
        assert_arr(self, "y=datenum(datetime(2023,1,0))",
                   [[738886]])
        assert_arr(self, "y=datenum(datetime(2023,1,1,25,61,61))",
                   [[738888 + 7321 / 86400]])  # Jan 2, 02:02:01
        assert_arr(self, "y=datenum(datetime([2023 13 1]))",
                   [[739252]])  # datevec form
        assert_arr(self,
                   "y=datenum(datetime(2023,13,1,0,0,0.5))",
                   [[739252 + 0.5 / 86400]])  # fractional sec
        assert_arr(self, "y=isnat(datetime(2023,NaN,1))", [[1]])

    def test_datenum_clamp_kept(self):
        # datenum alone clamps month < 1 (documented quirk)
        assert_arr(self, "y=datenum(2023,0,15)", [[738901]])


class TestD2Functions(unittest.TestCase):
    def test_elementary(self):
        assert_arr(self, "y=days(abs(days([-2 3])))", [[2, 3]])
        assert_arr(self, "y=seconds(floor(seconds(3600)))",
                   [[3600]])  # exact unit stays on it
        assert_arr(self, "y=hours(ceil(hours([1.1 2.0]),'hours'))",
                   [[2, 2]])
        assert_arr(self,
                   "y=days(round(days([1.5 2.5]),'days'))",
                   [[2, 3]])  # ties away from zero
        assert_arr(self,
                   "y=days(round(days([1.5 2.5]),'days',"
                   "'ties','tozero'))", [[1, 2]])
        assert_arr(self, "y=isfinite([days(1) days(Inf)])",
                   [[1, 0]])

    def test_statistics(self):
        assert_arr(self, "y=days(median(days([1 3;2 4])))",
                   [[1.5, 3.5]])  # column-wise
        assert_arr(self, "y=days(median(days([1 3;2 4]),2))",
                   [[2], [3]])
        assert_arr(self, "y=days(mode(days([1 2 2 3])))", [[2]])
        assert_arr(self, "[s,m]=std(days([1 2 3])); "
                         "y=[days(s) days(m)]", [[1, 2]])
        assert_arr(self, "[s,m]=std([datetime(2023,1,1) "
                         "datetime(2023,1,3)]); "
                         "y=[days(s) datenum(m)]",
                   [[np.sqrt(2), 738888]])
        assert_arr(self, "y=days(var(days([1 2 3]),1))",
                   [[2 / 3]])  # population weight

    def test_cumulative(self):
        assert_arr(self, "y=days(cumsum(days([1 2;3 4])))",
                   [[1, 2], [4, 6]])
        assert_arr(self, "y=days(cumsum(days([1 2 3]),'reverse'))",
                   [[6, 5, 3]])
        assert_arr(self, "[m,i]=cummax(days([1 3 2])); "
                         "y=[days(m) i]", [[1, 3, 3, 1, 2, 2]])
        assert_arr(self,
                   "y=datenum(cummin([datetime(2023,1,3) "
                   "datetime(2023,1,1) datetime(2023,1,2)]))",
                   [[738889, 738887, 738887]])

    def test_documented_errors_stay(self):
        for src in ("y=var([datetime(2023,1,1) "
                    "datetime(2023,1,2)])",
                    "y=cumsum([datetime(2023,1,1) "
                    "datetime(2023,1,2)])",
                    "y=cumprod(days([1 2]))",
                    "y=floor(days(1),'fortnights')"):
            with self.assertRaises(mr.EvalError, msg=src):
                val(src)


class TestD3Colon(unittest.TestCase):
    def test_sequences(self):
        assert_arr(self,
                   "y=datenum(datetime(2023,1,31):calmonths(1):"
                   "datetime(2023,5,31))",
                   [[738917, 738945, 738976, 739006, 739037]])
        assert_arr(self,
                   "y=datenum(datetime(2023,1,3):days(-1):"
                   "datetime(2023,1,1))",
                   [[738889, 738888, 738887]])
        assert_arr(self,
                   "y=size(datetime(2023,1,3):days(1):"
                   "datetime(2023,1,1))", [[1, 0]])
        assert_arr(self, "y=hours(hours(1):hours(3))",
                   [[1, 2, 3]])  # default step: display unit
        assert_arr(self, "y=days(days(5):days(-2):days(1))",
                   [[5, 3, 1]])

    def test_for_loop_colon(self):
        assert_arr(self,
                   "s=0; for t=datetime(2023,1,1):days(1):"
                   "datetime(2023,1,3), s=s+day(t); end; y=s",
                   [[6]])
        assert_arr(self,
                   "s=0; for d=days(1):days(3), s=s+days(d); "
                   "end; y=s", [[6]])


class TestD4Dateshift(unittest.TestCase):
    def test_time_kept_all_rules(self):
        base = "datetime(2023,1,15,12,30,0)"  # a Sunday
        assert_arr(self,
                   f"y=datenum(dateshift({base},'dayofweek',2,"
                   "'next'))", [[738902 + 12.5 / 24]])
        assert_arr(self,
                   f"y=datenum(dateshift({base},'dayofweek',7,"
                   "'previous'))", [[738900 + 12.5 / 24]])
        assert_arr(self,
                   f"y=datenum(dateshift({base},'dayofweek',2,"
                   "'nearest'))", [[738902 + 12.5 / 24]])


class TestD5Datestr(unittest.TestCase):
    def test_quarter_and_vector(self):
        self.assertEqual(val("y=datestr(datenum(2023,5,17),17)"),
                         "Q2-23")
        self.assertEqual(val("y=datestr(datenum(2023,5,17),27)"),
                         "Q2-2023")
        assert_arr(self,
                   "y=[strcmp(class(datestr([datenum(2023,1,31);"
                   "datenum(2024,2,29)],29)),'char') "
                   "size(datestr([datenum(2023,1,31);"
                   "datenum(2024,2,29)],29))]",
                   [[1, 2, 10]])
        self.assertEqual(
            val("c=cellstr(datestr([datenum(2023,1,31);"
                "datenum(2024,2,29)],29)); y=c{2}"),
            "2024-02-29")

    def test_char_matrix_literal(self):
        assert_arr(self, "y=size(['ab';'c'])", [[2, 2]])
        self.assertEqual(val("c=cellstr(['ab';'cde']); y=c{2}"),
                         "cde")
        assert_arr(self, "y=size(string(['ab';'cde']))",
                   [[2, 1]])


class TestD6Conversion(unittest.TestCase):
    def test_char_string_cellstr(self):
        self.assertEqual(val("y=char(datetime(2023,1,31))"),
                         "31-Jan-2023")
        self.assertEqual(val("y=char(hours(1.5))"), "1.5 hr")
        self.assertEqual(val("y=char(calmonths(14))"), "1y 2mo")
        self.assertEqual(str(val("y=string(calmonths(14))"))
                         .strip('"'), "1y 2mo")
        self.assertEqual(
            val("c=cellstr(datetime(2023,1,31)); y=c{1}"),
            "31-Jan-2023")
        self.assertEqual(val("c=cellstr(hours(1.5)); y=c{1}"),
                         "1.5 hr")
        assert_arr(self,
                   "y=size(char([datetime(2023,1,31) "
                   "datetime(2023,2,1)]))", [[2, 11]])


class TestD7EmptyShape(unittest.TestCase):
    def test_shapes_kept(self):
        assert_arr(self, "y=size(days(zeros(0,3)))", [[0, 3]])
        assert_arr(self, "y=size(days(zeros(3,0)))", [[3, 0]])
        assert_arr(self, "y=size(datetime(2023,1,[]))",
                   [[1, 0]])
        assert_arr(self, "y=size(NaT(0,3))", [[0, 3]])
        assert_arr(self, "y=size(NaT(3,0))", [[3, 0]])


if __name__ == "__main__":
    unittest.main()
