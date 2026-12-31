#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1271 guard: datetime/duration/calendarDuration (Lane 2).

Witness: fuzz/fuzz1271.py (seed 12711271) -- 4,794 cases, 6,204
compared elements.  Green with 0 mismatches (4,120 cases): S01
construction/components/weekday/quarter/eomday/week/iso-week/
isweekend/datenum/char; S02 datetime +/- duration, calendar-month
clamp, diff, comparison, numeric operand; S03 duration
conversions/arithmetic/division/floor/ceil/round by unit; S04
dateshift start/end/dayofweek(+previous); S05 between/caldiff
default and 'days', calendarDuration(Y,M,D) split, split; S06
Format tokens and InputFormat parsing; S07 tzoffset/isdst/
posixtime in 8 zones vs zoneinfo; S08 sort/min/max/isbetween/
colon/duration sort.  Last dedicated pass was step 1105 (fixed
1109); this pass targeted week forms, dateshift, between/caldiff
components, split, constructor forms, duration Format defaults,
isbetween on duration, numeric operands, calendarDuration set
operations, fillmissing and 'uuuu'.
Defects (documented MATLAB semantics, MathWorks pages read this
run): D01 duration(H,M,S) default Format 'h' not 'hh:mm:ss'
(170/170); D02 duration/calendarDuration +/- numeric rejected
(60/60); D03 isbetween on duration rejected (50/50); D04
between/caldiff 'weeks' component ignored (60/60); D05
calendarDuration set operations crash (50/50); D06
calendarDuration matrix constructor rejected (40/40); D07
'uuuu' Format identifier literal (40/40); D08 fillmissing on
datetime/duration rejected (50/50).
Oracle-uncertain, not defects, not pinned here: weekofmonth 6
(O01, 0/30 differ), dateshift dayofweek same-day (O02), var of
duration class (O03), min/sort calendarDuration (O04),
EEEE/EEE/w/QQQQ/MMMMM identifiers (O05), zeros 'like' datetime
(O06), duration numeric text (O07).
Defects were pinned here as expectedFailure at step 1271;
step 1276 closed D01-D08 (same script 520 -> 9 oracle-wrong
D02 display expectations) and the coordinator flipped the
pins at step 1282.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    return mr.run_source(src).env[var]


def txt(src):
    v = val(src)
    data = getattr(v, "data", v)
    if isinstance(data, str):
        return data.rstrip()
    return [str(x).rstrip() for x in np.asarray(data).ravel()]


def num(src):
    return np.asarray(val(src), dtype=float)


class TestDatetimeGreen1271(unittest.TestCase):
    def test_construction_and_week(self):
        np.testing.assert_allclose(
            num("t=datetime(2024,3,15,13,30,45);"
                "y=[year(t) month(t) day(t) hour(t) minute(t) second(t)];"),
            [[2024, 3, 15, 13, 30, 45]])
        np.testing.assert_allclose(num("y=weekday(datetime(2024,1,1));"), [[2]])
        np.testing.assert_allclose(num("y=week(datetime(2024,1,7));"), [[2]])
        np.testing.assert_allclose(
            num("y=week(datetime(2023,1,1),'iso-weekofyear');"), [[52]])
        np.testing.assert_allclose(num("y=eomday(2024,2);"), [[29]])
        self.assertEqual(txt("y=char(datetime(2024,1,2));"), "02-Jan-2024")

    def test_arithmetic_and_shift(self):
        self.assertEqual(txt("y=char(datetime(2024,1,31)+calmonths(1));"),
                         "29-Feb-2024")
        self.assertEqual(txt("y=char(datetime(2024,1,1)+2);"), "03-Jan-2024")
        self.assertEqual(
            txt("y=char(dateshift(datetime(2024,3,15),'start','quarter'));"),
            "01-Jan-2024")
        self.assertEqual(
            txt("y=char(dateshift(datetime(2024,3,15),'dayofweek',2));"),
            "18-Mar-2024")
        self.assertEqual(
            txt("y=char(between(datetime(2024,1,1),datetime(2025,3,5)));"),
            "1y 2mo 4d")

    def test_duration_and_zones(self):
        np.testing.assert_allclose(
            num("y=seconds(duration(1,2,3));"), [[3723]])
        np.testing.assert_allclose(
            num("y=hours(floor(duration(1,30,45),'hours'));"), [[1]])
        np.testing.assert_allclose(
            num("y=hours(tzoffset(datetime(2024,1,1,'TimeZone',"
                "'Asia/Tehran')));"), [[3.5]])
        self.assertEqual(
            txt("y=char(datetime(2024,1,2,'Format','yyyy-MM-dd'));"),
            "2024-01-02")


class TestDatetimeDefects1271(unittest.TestCase):
    def test_d01_duration_default_format(self):
        self.assertEqual(txt("y=char(duration(5,12,21));"), "05:12:21")
        self.assertEqual(txt("d=duration(5,12,21);y=d.Format;"), "hh:mm:ss")

    def test_d02_numeric_operand(self):
        np.testing.assert_allclose(num("y=days(days(1)+2);"), [[3]])
        self.assertEqual(txt("y=char(calmonths(1)+2);"), "1mo 2d")

    def test_d03_isbetween_duration(self):
        np.testing.assert_allclose(
            num("y=isbetween(days(2),days(1),days(3));"), [[1]])

    def test_d04_weeks_component(self):
        self.assertEqual(
            txt("y=char(between(datetime(2024,1,1),datetime(2024,1,20),"
                "{'weeks','days'}));"), "2w 5d")

    def test_d05_calendar_set_ops(self):
        np.testing.assert_allclose(
            num("y=calmonths(unique([calmonths(2) calmonths(1) "
                "calmonths(2)]));"), [[1, 2]])

    def test_d06_calendar_matrix_ctor(self):
        np.testing.assert_allclose(
            num("c=calendarDuration([1 2 3;0 4 5]);"
                "y=[calyears(c) calmonths(c) caldays(c)];"),
            [[1, 14, 3], [0, 4, 5]])

    def test_d07_uuuu_format(self):
        self.assertEqual(
            txt("y=char(datetime(2024,1,2,'Format','uuuu-MM-dd'));"),
            "2024-01-02")

    def test_d08_fillmissing(self):
        self.assertEqual(
            txt("y=char(fillmissing([datetime(2024,1,1) NaT "
                "datetime(2024,1,3)],'linear'));"),
            ["01-Jan-2024", "02-Jan-2024", "03-Jan-2024"])


if __name__ == "__main__":
    unittest.main()
