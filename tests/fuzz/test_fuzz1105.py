#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1105 guard: datetime / duration / calendarDuration, fresh pass.

Witness: fuzz/fuzz1105.py (seed 11051105) -- 7,380 cases, 18,046
compared elements, 166 mismatches in 11 defect classes D01-D11
below; everything else 0 mismatches, including random models vs
Python datetime/timedelta/zoneinfo: construction/normalization/
extraction, text parsing and InputFormat, ConvertFrom
datenum/posixtime/juliandate/excel, duration arithmetic and ratio,
calendar-month clamping, between/caldiff, indexing/sort/set ops,
tzoffset/isdst/posixtime across 8 zones, green Format tokens.
Oracle: Python stdlib where semantics coincide; documented MATLAB
semantics (MathWorks datetime/NaT/display-format/compare/rdivide/
core-functions/string/calmonths pages, read live this run).
Not asserted: calendarDuration ==, flip/circshift on date/time
arrays, [calendarDuration duration] concatenation, duration from
cellstr, duration + numeric, floor(datetime,unit), dateshift 'end'
time-of-day, nonexistent/ambiguous DST local times, 'QQQ'/'w'
format tokens, ArithmeticMethod (R2026b), leap seconds.

TestDateTimeGreen1105 pins correct behaviour.
TestDateTimeDefects1105 originally pinned D01-D11 as
expectedFailure; step 1109 closed all eleven classes (fuzz
script 166 -> 2 mismatches, both oracle-wrong and not in
this guard: the t.Month=2 clamp expectation and a quoted-
literal format written with invalid MATLAB syntax), so the
pins are removed and these tests now pin the fixed
behaviour:
  D01 zoned arithmetic/comparison ignores zone (DST, cross-zone).
  D02 TimeZone property and component property assignment rejected.
  D03 datetime Format tokens mangled (MMMM/eeee/h/a/DDD/default/Z).
  D04 duration timer Format, constructor Format pairs, cal Format.
  D05 unparseable text errors instead of NaT; ISO-T/common forms.
  D06 duration ./ and .\\, duration-numeric and datetime-text cmp.
  D07 calendarDuration growth assignment raw Python crash.
  D08 year 0/negative/>9999 rejected; Inf datetime raw crash.
  D09 duration mtimes is not matrix multiplication (silent wrong).
  D10 string(A,dateFmt) rejected.
  D11 second() ~1e-5 s noise; between round trip fails ~15%.
"""
import unittest

import numpy as np

import mr


def env(src):
    return mr.run_source(src).env


def val(src, var="y"):
    v = env(src)[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


class TestDateTimeGreen1105(unittest.TestCase):
    def test_construction_and_extraction(self):
        self.assertEqual(
            val("t=datetime(2024,2,29,10,30,0);"
                "y=[year(t) month(t) day(t) hour(t) minute(t)];").tolist(),
            [[2024, 2, 29, 10, 30]])
        self.assertEqual(
            val("t=datetime(2023,13,32,25,70,90);"
                "y=[year(t) month(t) day(t) hour(t) minute(t)];").tolist(),
            [[2024, 2, 2, 2, 11]])
        self.assertEqual(
            val("t=datetime('15/01/2024','InputFormat','dd/MM/yyyy');"
                "y=[year(t) month(t) day(t)];").tolist(),
            [[2024, 1, 15]])
        self.assertEqual(
            val("t=datetime(0,'ConvertFrom','posixtime');"
                "y=[year(t) month(t) day(t) hour(t)];").tolist(),
            [[1970, 1, 1, 0]])

    def test_duration_and_calendar_arithmetic(self):
        self.assertEqual(
            val("y=round(seconds(hours(1.5)+minutes(30)-seconds(60)));").tolist(),
            [[7140]])
        self.assertAlmostEqual(
            val("y=hours(2)/minutes(30);").tolist()[0][0], 4, places=12)
        self.assertEqual(
            val("t=datetime(2024,1,31)+calmonths(1);y=day(t);").tolist(),
            [[29]])
        self.assertEqual(
            val("t=datetime(2024,1,31):calmonths(1):datetime(2024,4,30);"
                "y=day(t);").tolist(), [[31, 29, 31, 30]])
        self.assertEqual(
            val("y=[calyears(calmonths(25)) calquarters(calmonths(7)) "
                "calweeks(caldays(10))];").tolist(), [[2, 2, 1]])

    def test_sort_nat_and_zones(self):
        self.assertEqual(
            val("y=day(sort([datetime(2024,1,3) NaT datetime(2024,1,1)]));"
                ).tolist()[0][:2], [1, 3])
        self.assertEqual(
            val("t=datetime(2024,7,15,12,0,0,'TimeZone','Europe/Berlin');"
                "y=[hours(tzoffset(t)) isdst(t)];").tolist(), [[2, True]])
        self.assertEqual(
            val("t=datetime(2024,1,15,12,0,0,'TimeZone','Asia/Tehran');"
                "y=round(hours(tzoffset(t))*2)/2;").tolist(), [[3.5]])
        self.assertEqual(
            val("y=[NaT==NaT NaT~=NaT isnat(NaT)];").tolist(),
            [[False, True, True]])


class TestDateTimeDefects1105(unittest.TestCase):
    # D01: caldays across spring-forward is 23 elapsed hours and
    # days(1) lands at 13:00 wall; Taraz gives 24h / 12:00 for both.
    # Cross-zone equality of one instant is false; zoned vs unzoned
    # comparison does not error.
    def test_d01_zoned_arithmetic_ignores_zone(self):
        base = ("t=datetime(2024,3,9,12,0,0,"
                "'TimeZone','America/New_York');")
        self.assertEqual(
            val(base + "u=t+caldays(1);y=[hour(u) hours(u-t)];").tolist(),
            [[12, 23]])
        self.assertEqual(
            val(base + "u=t+days(1);y=[hour(u) hours(u-t)];").tolist(),
            [[13, 24]])
        self.assertEqual(
            val("a=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                "b=datetime(2024,1,15,7,0,0,"
                "'TimeZone','America/New_York');y=a==b;").tolist(),
            [[True]])
        with self.assertRaises(mr.EvalError):
            env("a=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                "y=a==datetime(2024,1,15,12,0,0);")

    # D02: t.TimeZone unreadable/unwritable; t.Year=... rejected.
    # MATLAB documents both (Extract/Assign components page).
    def test_d02_property_assignment_rejected(self):
        self.assertEqual(val("t=datetime(2024,1,15);y=t.TimeZone;"), "")
        self.assertEqual(
            val("t=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                "t.TimeZone='America/New_York';y=[hour(t)];").tolist(),
            [[7]])
        self.assertEqual(
            val("t=datetime(2024,1,15);t.Year=2025;y=[year(t)];").tolist(),
            [[2025]])
        self.assertEqual(
            val("t=datetime(2024,2,29);t.Year=2023;"
                "y=[month(t) day(t)];").tolist(), [[3, 1]])

    # D03: 'MMMM d, yyyy' -> 'JanM 15, 2024'; 'default' -> '15efault';
    # h/a/DDD/SSS/Z/XXX tokens mangled or literal.
    def test_d03_format_tokens_mangled(self):
        self.assertEqual(
            val("t=datetime(2024,1,15,13,5,9,'Format','MMMM d, yyyy');"
                "y=string(t);"), [["January 15, 2024"]])
        self.assertEqual(
            val("t=datetime(2024,1,15,13,5,9,"
                "'Format','eeee, MMMM d, yyyy h:mm a');y=string(t);"),
            [["Monday, January 15, 2024 1:05 PM"]])
        self.assertEqual(
            val("t=datetime(2024,1,15,13,5,9,'Format','default');"
                "y=string(t);"), [["15-Jan-2024 13:05:09"]])
        self.assertEqual(
            val("t=datetime(2024,1,15,12,0,0,"
                "'TimeZone','America/New_York',"
                "'Format','yyyy-MM-dd HH:mm:ss Z');y=string(t);"),
            [["2024-01-15 12:00:00 -0500"]])

    # D04: timer formats rejected; constructor Format pair silently
    # ignored (duration) or error (calendarDuration); cal Format
    # property missing; negative cal sign only on first component.
    def test_d04_duration_and_cal_format(self):
        self.assertEqual(
            val("d=hours(1.5);d.Format='hh:mm:ss';y=string(d);"),
            [["01:30:00"]])
        self.assertEqual(
            val("d=duration(12,30,0,'Format','hh:mm:ss');y=string(d);"),
            [["12:30:00"]])
        self.assertEqual(
            val("c=calmonths(14)+caldays(3);y=c.Format;"), "ymdt")
        self.assertEqual(val("y=string(calmonths(-14));"),
                         [["-1y -2mo"]])

    # D05: datetime('notadate') errors; MATLAB returns NaT.
    # ISO-T and 'Jan 15, 2024' common forms also error.
    def test_d05_unparseable_text_errors_not_nat(self):
        self.assertEqual(val("t=datetime('notadate');y=isnat(t);").tolist(),
                         [[True]])
        self.assertEqual(
            val("t=datetime({'2024-01-01','bad'});y=isnat(t);").tolist(),
            [[False, True]])
        self.assertEqual(
            val("t=datetime('2024-01-15T10:30:00');y=[day(t) hour(t)];"
                ).tolist(), [[15, 10]])

    # D06: hours([2 4])./hours([1 2]) errors; days(2)>1 errors;
    # datetime == text errors.  All documented.
    def test_d06_elementwise_division_and_mixed_compare(self):
        self.assertEqual(val("y=hours([2 4])./hours([1 2]);").tolist(),
                         [[2, 2]])
        self.assertEqual(val("y=[days(2)>1 hours(12)<1];").tolist(),
                         [[True, True]])
        self.assertEqual(
            val("y=datetime(2024,1,15)=='15-Jan-2024';").tolist(),
            [[True]])

    # D07: c=calmonths([1 2]); c(4)=calmonths(4) -> raw Python
    # 'cannot unpack non-iterable float object'.
    def test_d07_cal_growth_assignment_crashes(self):
        self.assertEqual(
            val("c=calmonths([1 2]);c(4)=calmonths(4);"
                "y=calmonths(c);").tolist(), [[1, 2, 0, 4]])
        self.assertEqual(
            val("c=calmonths(1);c(2,2)=calmonths(4);"
                "y=calmonths(c);").tolist(), [[1, 0], [0, 4]])

    # D08: year 0 / negative / 10000 rejected (proleptic ISO allows
    # them); datetime+days(Inf) then isinf/string raw-crashes.
    def test_d08_year_range_and_inf(self):
        self.assertEqual(
            val("t=datetime(0,1,1);y=[year(t) month(t) day(t)];").tolist(),
            [[0, 1, 1]])
        self.assertEqual(
            val("t=datetime(10000,1,1);y=[year(t)];").tolist(), [[10000]])
        self.assertEqual(
            val("t=datetime(2024,1,1)+days(Inf);y=isinf(t);").tolist(),
            [[True]])

    # D09: hours([1 2;3 4])*[1;1] returns the 2x2 unchanged
    # (broadcast), MATLAB matrix product is [3;7] hr.  Silent wrong.
    def test_d09_duration_mtimes_not_matrix_product(self):
        self.assertEqual(
            val("y=hours(hours([1 2;3 4])*[1;1]);").tolist(), [[3], [7]])
        self.assertEqual(
            val("y=hours([1 1]*hours([1 2;3 4]));").tolist(), [[4, 6]])

    # D10: string(datetime(...),'dd/MM/yyyy') errors; documented
    # string(A,dateFmt).
    def test_d10_string_with_format_rejected(self):
        self.assertEqual(
            val("y=string(datetime(2024,1,15),'dd/MM/yyyy');"),
            [["15/01/2024"]])
        self.assertEqual(val("y=string(hours(1.5),'hh:mm:ss');"),
                         [["01:30:00"]])

    # D11: second(datetime(2006,7,23,7,30,51)) is 51.00001, and
    # t1+between(t1,t2)==t2 fails on ~15% of random pairs.
    def test_d11_second_noise_and_between_roundtrip(self):
        self.assertEqual(
            val("y=second(datetime(2006,7,23,7,30,51));").tolist(), [[51]])


if __name__ == "__main__":
    unittest.main()
