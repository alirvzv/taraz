#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1109 guard: datetime/duration/calendarDuration classes
D01-D11 of fuzz1105 (Lane 1 compat).

Witness: fuzz/fuzz1105.py (seed 11051105) went 7,380 cases /
18,046 elements / 166 mismatches in 11 classes -> 7,380 /
18,046 / 2 mismatches, and both remaining are oracle-wrong:
one D02 check expects t.Month=2 on 31-Jan to clamp to 29-Feb
while documented MATLAB normalization rolls to 2-Mar, and
one D03 check writes a quoted-literal format with invalid
MATLAB syntax ('yyyy-MM-dd'T'HH:mm:ss' instead of ''T'').
Closed here: D01-D11.  See notes/compat/compat1109-fa.md.
"""
import unittest

import numpy as np

import mr


def env(src):
    return mr.run_source(src).env


def val(src, var="y"):
    v = env(src)[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


class TestZoned1109(unittest.TestCase):
    def test_d01_dst_elapsed_vs_wall(self):
        base = ("t=datetime(2024,3,9,12,0,0,"
                "'TimeZone','America/New_York');")
        self.assertEqual(
            val(base + "u=t+caldays(1);y=[hour(u) hours(u-t)];"
                ).tolist(), [[12, 23]])
        self.assertEqual(
            val(base + "u=t+days(1);y=[hour(u) hours(u-t)];"
                ).tolist(), [[13, 24]])
        self.assertEqual(
            val("t=datetime(2024,3,10,1,30,0,"
                "'TimeZone','America/New_York');"
                "u=t+hours(1);y=[hour(u) minute(u)];").tolist(),
            [[3, 30]])

    def test_d01_cross_zone_and_mixed_error(self):
        self.assertEqual(
            val("a=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                "b=datetime(2024,1,15,7,0,0,"
                "'TimeZone','America/New_York');"
                "y=[a==b hours(a-b)];").tolist(), [[True, 0]])
        with self.assertRaises(mr.EvalError):
            env("a=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                "y=a==datetime(2024,1,15,12,0,0);")
        with self.assertRaises(mr.EvalError):
            env("a=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                "y=hours(a-datetime(2024,1,15,12,0,0));")


class TestProperties1109(unittest.TestCase):
    def test_d02_timezone_property(self):
        self.assertEqual(val("t=datetime(2024,1,15);y=t.TimeZone;"),
                         "")
        self.assertEqual(
            val("t=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                "y=t.TimeZone;"), "UTC")
        self.assertEqual(
            val("t=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                "t.TimeZone='America/New_York';y=[hour(t)];"
                ).tolist(), [[7]])
        self.assertEqual(
            val("t=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                "t.TimeZone='';y=[hour(t)];").tolist(), [[12]])

    def test_d02_component_assignment_normalizes(self):
        self.assertEqual(
            val("t=datetime(2024,1,15);t.Year=2025;y=[year(t)];"
                ).tolist(), [[2025]])
        self.assertEqual(
            val("t=datetime(2024,1,15);t.Month=13;"
                "y=[year(t) month(t)];").tolist(), [[2025, 1]])
        # documented normalization rolls, never clamps:
        # 31-Jan with Month=2 is 31-Feb = 2-Mar-2024
        self.assertEqual(
            val("t=datetime(2024,1,31);t.Month=2;"
                "y=[month(t) day(t)];").tolist(), [[3, 2]])
        self.assertEqual(
            val("t=datetime(2024,2,29);t.Year=2023;"
                "y=[month(t) day(t)];").tolist(), [[3, 1]])
        self.assertEqual(
            val("t=datetime(2024,1,15);t.Day=-1;"
                "y=[month(t) day(t)];").tolist(), [[12, 30]])
        self.assertEqual(
            val("t=datetime(2024,1,15);t.Second=NaN;y=isnat(t);"
                ).tolist(), [[True]])
        self.assertEqual(
            val("t=datetime(2024,1,[15 16]);t.Day=[1 32];"
                "y=[month(t) day(t)];").tolist(),
            [[1, 2, 1, 1]])


class TestFormat1109(unittest.TestCase):
    def test_d03_datetime_tokens(self):
        cases = [
            ("MMMM d, yyyy", "January 15, 2024"),
            ("eeee, MMMM d, yyyy h:mm a",
             "Monday, January 15, 2024 1:05 PM"),
            ("eee dd-MMM-yy", "Mon 15-Jan-24"),
            ("yy-M-d", "24-1-15"),
            ("DDD", "015"),
            ("default", "15-Jan-2024 13:05:09"),
            ("defaultdate", "15-Jan-2024"),
            ("HH:mm:ss.SSS", "13:05:09.000"),
        ]
        for fmt, want in cases:
            self.assertEqual(
                val(f"t=datetime(2024,1,15,13,5,9,"
                    f"'Format','{fmt}');y=string(t);"),
                [[want]], fmt)
        # quoted literal, with MATLAB '' escaping
        self.assertEqual(
            val("t=datetime(2024,1,15,13,5,9,'Format',"
                "'yyyy-MM-dd''T''HH:mm:ss');y=string(t);"),
            [["2024-01-15T13:05:09"]])
        self.assertEqual(
            val("t=datetime(2024,1,15,12,0,0,"
                "'TimeZone','America/New_York',"
                "'Format','yyyy-MM-dd HH:mm:ss Z');y=string(t);"),
            [["2024-01-15 12:00:00 -0500"]])
        self.assertEqual(
            val("t=datetime(2024,1,15,12,0,0,"
                "'TimeZone','America/New_York',"
                "'Format','yyyy-MM-dd HH:mmXXX');y=string(t);"),
            [["2024-01-15 12:00-05:00"]])

    def test_d04_duration_and_cal_format(self):
        self.assertEqual(
            val("d=hours(1.5);d.Format='hh:mm:ss';y=string(d);"),
            [["01:30:00"]])
        self.assertEqual(
            val("d=hours(25.5);d.Format='dd:hh:mm:ss';"
                "y=string(d);"), [["01:01:30:00"]])
        self.assertEqual(
            val("d=minutes(90);d.Format='mm:ss';y=string(d);"),
            [["90:00"]])
        self.assertEqual(
            val("d=duration(12,30,0,'Format','hh:mm:ss');"
                "y=string(d);"), [["12:30:00"]])
        self.assertEqual(
            val("c=calmonths(14)+caldays(3);y=c.Format;"), "ymdt")
        self.assertEqual(
            val("c=calendarDuration(1,2,3,'Format','ymdt');"
                "y=string(c);"), [["1y 2mo 3d"]])
        self.assertEqual(val("y=string(calmonths(-14));"),
                         [["-1y -2mo"]])
        self.assertEqual(
            val("y=string(calendarDuration(0,-14,-3));"),
            [["-1y -2mo -3d"]])

    def test_d10_string_with_format(self):
        self.assertEqual(
            val("y=string(datetime(2024,1,15),'dd/MM/yyyy');"),
            [["15/01/2024"]])
        self.assertEqual(val("y=string(hours(1.5),'hh:mm:ss');"),
                         [["01:30:00"]])
        self.assertEqual(val("y=string(calmonths(14),'ymdt');"),
                         [["1y 2mo"]])


class TestTextAndMixed1109(unittest.TestCase):
    def test_d05_unparseable_is_nat(self):
        self.assertEqual(
            val("t=datetime('notadate');y=isnat(t);").tolist(),
            [[True]])
        self.assertEqual(
            val("t=datetime({'2024-01-01','bad'});y=isnat(t);"
                ).tolist(), [[False, True]])
        self.assertEqual(
            val("t=datetime('2024-02-30');y=isnat(t);").tolist(),
            [[True]])
        self.assertEqual(
            val("t=datetime('Jan 15, 2024');"
                "y=[year(t) month(t) day(t)];").tolist(),
            [[2024, 1, 15]])
        self.assertEqual(
            val("t=datetime('2024-01-15T10:30:00');"
                "y=[day(t) hour(t)];").tolist(), [[15, 10]])

    def test_d06_elementwise_and_mixed_compare(self):
        self.assertEqual(val("y=hours([2 4])./hours([1 2]);"
                             ).tolist(), [[2, 2]])
        self.assertEqual(val("y=hours(2).\\hours(1);").tolist(),
                         [[0.5]])
        self.assertEqual(
            val("y=[days(2)>1 hours(12)<1 days(1)==1];").tolist(),
            [[True, True, True]])
        self.assertEqual(
            val("y=datetime(2024,1,15)=='15-Jan-2024';").tolist(),
            [[True]])
        self.assertEqual(
            val("y='15-Jan-2024'==datetime(2024,1,15);").tolist(),
            [[True]])


class TestGrowthYearInf1109(unittest.TestCase):
    def test_d07_cal_growth(self):
        self.assertEqual(
            val("c=calmonths([1 2]);c(4)=calmonths(4);"
                "y=calmonths(c);").tolist(), [[1, 2, 0, 4]])
        self.assertEqual(
            val("c=calmonths(1);c(2,2)=calmonths(4);"
                "y=calmonths(c);").tolist(), [[1, 0], [0, 4]])

    def test_d08_year_range_and_inf(self):
        self.assertEqual(
            val("t=datetime(0,1,1);y=[year(t) month(t) day(t)];"
                ).tolist(), [[0, 1, 1]])
        self.assertEqual(
            val("t=datetime(-1,6,15);y=[year(t) month(t) day(t)];"
                ).tolist(), [[-1, 6, 15]])
        self.assertEqual(
            val("t=datetime(10000,1,1);y=[year(t)];").tolist(),
            [[10000]])
        self.assertEqual(
            val("t=datetime(2024,1,1)+days(Inf);y=isinf(t);"
                ).tolist(), [[True]])
        self.assertEqual(
            val("y=string(datetime(2024,1,1)+days(Inf));"),
            [["Inf"]])
        self.assertEqual(
            val("t=NaT(1,2,'TimeZone','UTC');y=[size(t) isnat(t)];"
                ).tolist(), [[1, 2, True, True]])


class TestMtimesAndNoise1109(unittest.TestCase):
    def test_d09_duration_mtimes(self):
        self.assertEqual(
            val("y=hours(hours([1 2;3 4])*[1;1]);").tolist(),
            [[3], [7]])
        self.assertEqual(
            val("y=hours([1 1]*hours([1 2;3 4]));").tolist(),
            [[4, 6]])
        self.assertEqual(
            val("y=calmonths(calmonths([1 2])*[1;1]);").tolist(),
            [[3]])

    def test_d11_second_and_between_roundtrip(self):
        self.assertEqual(
            val("y=second(datetime(2006,7,23,7,30,51));"
                ).tolist(), [[51]])
        self.assertEqual(
            val("t=datetime(2024,1,15,10,30,15.25);y=t.Second;"
                ).tolist(), [[15.25]])
        self.assertEqual(
            val("t1=datetime(1999,2,28,15,17,16);"
                "t2=datetime(2032,3,3,7,12,12);"
                "y=[(t1+between(t1,t2))==t2 "
                "(t2+between(t2,t1))==t1];").tolist(),
            [[True, True]])


if __name__ == "__main__":
    unittest.main()
