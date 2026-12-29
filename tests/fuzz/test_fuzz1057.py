#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1057 guard: date / duration family, second pass (Lane 2).

Witness: fuzz/fuzz1057.py (seed 10571057) -- 4,285 cases, 1,196
mismatches, all in the seven defect classes D1-D7 below; the rest
of the family (datenum/datevec incl. overflow and the documented
month<1 clamp, datetime extraction, duration unit conversion and
arithmetic, calendar addition with month-end clamp, between
split in both directions, dateshift start/end boundaries,
datestr codes other than 17/27, week default and ISO, eomday,
posixtime/juliandate/exceltime incl. the 1900 leap bug, NaT
sort/unique/min/max, documented errors) had 0 mismatches.
Oracle: documented MATLAB semantics (MathWorks reference pages
checked directly for eomdate, weekday, datetime component
adjustment, min/max missing handling, cumsum input types,
floor/round duration units, split being calendarDuration-only)
computed independently in Python.  Set operations (1011) and
strings (1016) were the recent lanes; date/duration was last
fuzzed at step 354 and its D1-D8 have mostly closed since.

TestDateDurationGreen pins correct behaviour.
TestDateDurationDefects1057 pinned D1-D7 as expectedFailure
until step 1061 closed all seven (fuzz1057 re-run: 4,285
cases, 1,196 -> 0 mismatches); the pins are now normal
regression tests:
  D1 datetime(Y,M,D,...) rejects out-of-range components instead
     of normalizing them into adjacent units as documented
     (111/140 fuzz cases errored; datenum normalizes correctly).
  D2 duration elementary/statistical/cumulative functions are
     rejected: abs, floor/ceil/round (with and without unit),
     median, mode, std, var, cumsum, cummax, cummin, isnan,
     isinf (702 fuzz cases, all errored).
  D3 colon sequences with datetime/duration/calendarDuration
     operands are rejected (141 fuzz cases, all errored):
     datetime:days(1):datetime, datetime:calmonths(1):datetime,
     days(1):days(1):days(3), and t1:t2 default-step form.
  D4 dateshift(t,'dayofweek',dow,rule) drops the time of day,
     returning midnight instead of preserving t's time
     (120/120 fuzz cases).
  D5 datestr codes 17/27 leave the year literal ('Q1-YY',
     'Q3-YYYY' instead of 'Q1-29', 'Q3-2020'; 14 cases), and a
     vector datestr returns a cellstr column instead of a char
     matrix (20 cases).
  D6 char(datetime), char(duration), string(calendarDuration)
     and cellstr(datetime) are rejected (4 cases;
     string(duration) works).
  D7 empty date/time arrays lose their shape: size(days(
     zeros(0,3))) is [0 0] not [0 3], size(datetime(2023,1,[]))
     is [0 0] not [1 0], size(NaT(0,3)) is [0 0] not [0 3].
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
    case.assertTrue(np.allclose(got, exp, equal_nan=True, rtol=0, atol=1e-6), src)


class TestDateDurationGreen(unittest.TestCase):
    def test_datenum_overflow_and_month_clamp(self):
        assert_arr(self, "y=datenum(2023,13,1)", [[739252]])
        assert_arr(self, "y=datenum(2023,1,32)", [[738918]])
        assert_arr(self, "y=datenum(2023,0,15)", [[738901]])
        assert_arr(self, "y=datenum(2023,1,0)", [[738886]])

    def test_datetime_extraction(self):
        assert_arr(self,
                   "t=datetime(2023,5,17,13,7,9); y=[year(t) month(t) "
                   "day(t) hour(t) minute(t) weekday(t) quarter(t)]",
                   [[2023, 5, 17, 13, 7, 4, 2]])

    def test_duration_units_and_arithmetic(self):
        assert_arr(self, "y=[days(years(1)) hours(days(1)+hours(2)) "
                         "seconds(minutes(1.5)) days(6)/days(2)]",
                   [[365.2425, 26, 90, 3]])

    def test_calendar_clamp_and_between(self):
        assert_arr(self, "y=datenum(datetime(2023,1,31)+calmonths(1))",
                   [[738945]])
        assert_arr(self, "y=datenum(datetime(2024,1,31)+calmonths(1))",
                   [[739311]])
        assert_arr(self,
                   "[a,b,c]=split(between(datetime(2024,3,20),"
                   "datetime(2023,1,15)),{'years','months','days'}); "
                   "y=[a b c]", [[-1, -2, -5]])

    def test_dateshift_boundaries(self):
        assert_arr(self,
                   "y=datenum(dateshift(datetime(2023,2,15),'end','month'))",
                   [[738945]])
        assert_arr(self,
                   "y=datenum(dateshift(datetime(2023,5,17),'start','week'))",
                   [[739020]])

    def test_datestr_and_week(self):
        self.assertEqual(val("y=datestr(datenum(2023,5,17,13,7,9),14)"),
                         "1:07:09 PM")
        assert_arr(self, "y=[week(datetime(2023,12,31)) "
                         "week(datetime(2023,1,1),'iso-weekofyear')]",
                   [[53, 52]])

    def test_conversions_and_nat(self):
        assert_arr(self, "y=[exceltime(datetime(1900,2,28)) "
                         "exceltime(datetime(1900,3,1)) "
                         "posixtime(datetime(1970,1,2))]",
                   [[59, 61, 86400]])
        assert_arr(self, "y=[isnat(NaT) (NaT==NaT) "
                         "length(unique([NaT NaT datetime(2023,1,1)]))]",
                   [[1, 0, 3]])


class TestDateDurationDefects1057(unittest.TestCase):
    def test_d1_datetime_overflow_normalizes(self):
        # Documented: out-of-range components adjust into adjacent
        # units, as datenum already does in Taraz.
        assert_arr(self, "y=datenum(datetime(2023,13,1))", [[739252]])
        assert_arr(self, "y=datenum(datetime(2023,1,32))", [[738918]])
        assert_arr(self, "y=datenum(datetime(2023,2,29))", [[738946]])
        assert_arr(self, "y=datenum(datetime(2023,1,1,24,0,0))",
                   [[738888]])

    def test_d2_duration_functions(self):
        assert_arr(self, "y=days(abs(days([-2 3])))", [[2, 3]])
        assert_arr(self, "y=seconds(floor(seconds([1.7 2.2])))",
                   [[1, 2]])
        assert_arr(self, "y=hours(floor(hours([1.7 2.2]),'hours'))",
                   [[1, 2]])
        assert_arr(self, "y=seconds(round(seconds([1.6 2.4])))",
                   [[2, 2]])
        assert_arr(self, "y=days(median(days([1 3 2])))", [[2]])
        assert_arr(self, "y=days(mode(days([1 2 2 3])))", [[2]])
        assert_arr(self, "y=days(cumsum(days([1 2 3])))", [[1, 3, 6]])
        assert_arr(self, "y=days(cummax(days([1 3 2])))", [[1, 3, 3]])
        assert_arr(self, "y=isnan([days(1) days(NaN)])", [[0, 1]])
        assert_arr(self, "y=datenum(median([datetime(2023,1,1) "
                         "datetime(2023,1,3) datetime(2023,1,2)]))",
                   [[738888]])

    def test_d3_colon_sequences(self):
        assert_arr(self,
                   "y=datenum(datetime(2023,1,1):days(1):"
                   "datetime(2023,1,3))", [[738887, 738888, 738889]])
        assert_arr(self,
                   "y=datenum(datetime(2023,1,15):calmonths(1):"
                   "datetime(2023,4,15))",
                   [[738901, 738932, 738960, 738991]])
        assert_arr(self, "y=days(days(1):days(2):days(5))",
                   [[1, 3, 5]])
        assert_arr(self, "y=datenum(datetime(2023,1,1):"
                         "datetime(2023,1,3))",
                   [[738887, 738888, 738889]])

    def test_d4_dateshift_dayofweek_keeps_time(self):
        # 2023-01-15 is a Sunday; next Monday keeps 12:30:00.
        assert_arr(self,
                   "y=datenum(dateshift(datetime(2023,1,15,12,30,0),"
                   "'dayofweek',2,'next'))",
                   [[738902 + 12.5 / 24]])

    def test_d5_datestr_quarter_year_and_vector_char(self):
        self.assertEqual(val("y=datestr(datenum(2023,5,17),17)"),
                         "Q2-23")
        self.assertEqual(val("y=datestr(datenum(2023,5,17),27)"),
                         "Q2-2023")
        assert_arr(self,
                   "y=size(datestr([datenum(2023,1,31);"
                   "datenum(2024,2,29)],29))", [[2, 10]])

    def test_d6_char_string_cellstr_conversion(self):
        self.assertEqual(val("y=char(datetime(2023,1,31))"),
                         "31-Jan-2023")
        self.assertEqual(str(val("y=string(calmonths(14))")).strip('"'),
                         "1y 2mo")
        self.assertEqual(
            val("c=cellstr(datetime(2023,1,31)); y=c{1}"),
            "31-Jan-2023")

    def test_d7_empty_shape_kept(self):
        assert_arr(self, "y=size(days(zeros(0,3)))", [[0, 3]])
        assert_arr(self, "y=size(datetime(2023,1,[]))", [[1, 0]])
        assert_arr(self, "y=size(NaT(0,3))", [[0, 3]])


if __name__ == "__main__":
    unittest.main()
