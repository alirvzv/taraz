#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1276 guard: datetime/duration defect classes D01-D08 of
fuzz1271 (Lane 1 compat).

Witness: the same fuzz/fuzz1271.py (seed 12711271) before/after on
this machine: 4,794 cases, 520 defect mismatches in D01-D08 ->
9, and all 9 are oracle-wrong display expectations in D02 (the
fuzzer expects char(calmonths(-16)+5) == '-16mo 5d'; documented
calendarDuration Format 'ymdt' decomposes years, so MATLAB shows
'-1y -4mo 5d' -- the value itself is exact, asserted below).
Oracle-uncertain O01-O07 untouched.  See
notes/compat/compat1276-fa.md.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    if isinstance(v, mr.CharArray):
        return v.data
    return v if isinstance(v, (np.ndarray, str)) else v.data


class TestDatetime1276(unittest.TestCase):
    def test_d01_duration_timer_format(self):
        self.assertEqual(val("y=char(duration(5,12,21));"),
                         "05:12:21")
        self.assertEqual(
            val("d=duration(5,12,21);y=d.Format;"), "hh:mm:ss")
        self.assertEqual(val("y=char(duration('05:12:21'));"),
                         "05:12:21")
        self.assertEqual(
            val("y=char(timeofday(datetime(2024,1,2,5,6,7)));"),
            "05:06:07")
        self.assertEqual(
            val("y=char(datetime(2024,1,2)"
                "-datetime(2024,1,1,12,0,0));"), "12:00:00")
        # unit constructors keep their unit Format
        self.assertEqual(val("y=char(days(1));"), "1 day")
        self.assertEqual(val("y=char(hours(2));"), "2 hr")

    def test_d02_numeric_operand_days(self):
        self.assertEqual(val("y=days(days(1)+2);").tolist(),
                         [[3.0]])
        self.assertEqual(val("y=days(2+days(1));").tolist(),
                         [[3.0]])
        self.assertEqual(val("y=days(hours(48)-1);").tolist(),
                         [[1.0]])
        self.assertEqual(val("y=char(calmonths(2)+3);"), "2mo 3d")
        self.assertEqual(val("y=char(3+calmonths(2));"), "2mo 3d")
        # value exact past a year; display decomposes (oracle note)
        self.assertEqual(
            val("c=calmonths(-16)+5;"
                "y=[calmonths(c) caldays(c)];").tolist(),
            [[-16.0, 5.0]])
        self.assertEqual(val("y=char(calmonths(-16)+5);"),
                         "-1y -4mo 5d")

    def test_d03_isbetween_duration(self):
        self.assertEqual(
            val("y=isbetween(days(2),days(1),days(3));").tolist(),
            [[True]])
        self.assertEqual(
            val("y=isbetween(days([0 2 4]),days(1),days(3));"
                ).tolist(), [[False, True, False]])
        self.assertEqual(
            val("y=isbetween(days(1),days(1),days(3),'open');"
                ).tolist(), [[False]])

    def test_d04_weeks_component(self):
        self.assertEqual(
            val("y=char(between(datetime(2024,1,1),"
                "datetime(2024,1,20),{'weeks','days'}));"),
            "2w 5d")
        self.assertEqual(
            val("y=char(caldiff([datetime(2024,1,1) "
                "datetime(2024,1,15)],{'weeks'}));"), "2w")
        self.assertEqual(
            val("c=between(datetime(2024,1,1),"
                "datetime(2024,1,20),{'weeks','days'});"
                "y=c.Format;"), "wd")
        # default components keep the documented display
        self.assertEqual(
            val("y=char(between(datetime(2024,1,1),"
                "datetime(2024,3,5)));"), "2mo 4d")

    def test_d05_calendar_set_ops(self):
        self.assertEqual(
            val("y=calmonths(unique([calmonths(2) calmonths(1) "
                "calmonths(2)]));").tolist(), [[1.0, 2.0]])
        self.assertEqual(
            val("y=calmonths(intersect([calmonths(1) calmonths(3)],"
                "[calmonths(3) calmonths(4)]));").tolist(),
            [[3.0]])
        self.assertEqual(
            val("y=calmonths(union([calmonths(3)],"
                "[calmonths(1) calmonths(3)]));").tolist(),
            [[1.0, 3.0]])
        self.assertEqual(
            val("y=calmonths(setdiff([calmonths(1) calmonths(3)],"
                "[calmonths(3)]));").tolist(), [[1.0]])
        self.assertEqual(
            val("y=ismember(calmonths(1),"
                "[calmonths(1) calmonths(2)]);").tolist(),
            [[True]])

    def test_d06_calendar_matrix_ctor(self):
        self.assertEqual(
            val("c=calendarDuration([1 2 3;0 1 0]);"
                "y=[calyears(c) calmonths(c) caldays(c)];"
                ).tolist(),
            [[1.0, 14.0, 3.0], [0.0, 1.0, 0.0]])
        self.assertEqual(
            val("c=calendarDuration([0 0 1 2 30 0]);"
                "y=[caldays(c) hours(split(c,'time'))];"
                ).tolist(), [[1.0, 2.5]])

    def test_d07_uuuu_format(self):
        self.assertEqual(
            val("y=char(datetime(2024,1,2,'Format',"
                "'uuuu-MM-dd'));"), "2024-01-02")

    def test_d08_fillmissing_datetime_duration(self):
        self.assertEqual(
            val("y=char(fillmissing([datetime(2024,1,1) NaT "
                "datetime(2024,1,5)],'linear'));"),
            [["01-Jan-2024"], ["03-Jan-2024"], ["05-Jan-2024"]])
        self.assertEqual(
            val("y=days(fillmissing([days(1) days(NaN) days(3)],"
                "'linear'));").tolist(), [[1.0, 2.0, 3.0]])
        self.assertEqual(
            val("y=char(fillmissing([datetime(2024,1,1) NaT],"
                "'previous'));"),
            [["01-Jan-2024"], ["01-Jan-2024"]])
        self.assertEqual(
            val("y=hours(fillmissing([hours(1) hours(NaN)],"
                "'constant',hours(9)));").tolist(), [[1.0, 9.0]])


if __name__ == "__main__":
    unittest.main()
