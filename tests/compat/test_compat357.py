#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 357 guard: datetime family D1-D8 of fuzz354-fa.md,
verified against the documented MathWorks contract and
independent Python datetime/calendar arithmetic recomputed
here.  Witness: fuzz354_scratch.py 642/3870 before
ext_compat357, 68/3870 after; the residue is four rejected
catalogue claims (eomdate Excel signature 60, split(duration)
3, datestr AM/PM zero-padding 2, numeric dow off-by-one 3),
each pinned below as the documented behaviour.
"""
import datetime
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def val(src, var="x"):
    v = env(src)[var]
    if isinstance(v, (mr.DateTimeArray, mr.DurationArray)):
        return np.array(v.data, dtype=float)
    return np.asarray(v, dtype=float)


def dn(d):
    return d.toordinal() + 366


class TestD1DatenumDatevec(unittest.TestCase):
    def test_component_arrays_broadcast(self):
        got = val("x=datenum([2023 2024],[1 2],[31 29]);")
        want = [dn(datetime.date(2023, 1, 31)),
                dn(datetime.date(2024, 2, 29))]
        np.testing.assert_array_equal(got.ravel(), want)
        got = val("x=datenum(2023,[1;2;3],15);")
        self.assertEqual(got.shape, (3, 1))
        self.assertEqual(got[1, 0], dn(datetime.date(2023, 2, 15)))

    def test_matrix_forms_column(self):
        got = val("x=datenum([2023 1 31; 2024 2 29]);")
        self.assertEqual(got.shape, (2, 1))
        self.assertEqual(got[1, 0], dn(datetime.date(2024, 2, 29)))
        got = val("x=datenum([2023 1 31 12 30 15]);")
        self.assertAlmostEqual(
            got[0, 0],
            dn(datetime.date(2023, 1, 31)) + 45015 / 86400)

    def test_rollover_documented(self):
        self.assertEqual(val("x=datenum(2023,13,1);")[0, 0],
                         dn(datetime.date(2024, 1, 1)))
        # month < 1 is set to 1, not rolled back
        self.assertEqual(val("x=datenum(2023,0,15);")[0, 0],
                         dn(datetime.date(2023, 1, 15)))
        self.assertEqual(val("x=datenum(2023,1,32);")[0, 0],
                         dn(datetime.date(2023, 2, 1)))
        self.assertEqual(val("x=datenum(2023,3,0);")[0, 0],
                         dn(datetime.date(2023, 2, 28)))
        self.assertAlmostEqual(
            val("x=datenum(2023,1,1,25,0,0);")[0, 0],
            dn(datetime.date(2023, 1, 2)) + 1 / 24)

    def test_text_and_format(self):
        self.assertEqual(
            val("x=datenum('31-Jan-2023');")[0, 0],
            dn(datetime.date(2023, 1, 31)))
        self.assertEqual(
            val("x=datenum('31/01/2023','dd/mm/yyyy');")[0, 0],
            dn(datetime.date(2023, 1, 31)))
        self.assertEqual(
            val("x=datenum({'2023-01-31';'2024-02-29'});")
            .ravel().tolist(),
            [dn(datetime.date(2023, 1, 31)),
             dn(datetime.date(2024, 2, 29))])

    def test_datevec_array_and_outputs(self):
        got = val("x=datevec([738917;739282]);")
        np.testing.assert_array_equal(
            got, [[2023, 1, 31, 0, 0, 0], [2024, 1, 31, 0, 0, 0]])
        e = env("[y,m,d]=datevec(738917);")
        self.assertEqual(
            [np.asarray(e[k]).ravel()[0] for k in "ymd"],
            [2023, 1, 31])
        got = val("x=datevec(datenum(2023,1,1,0,0,1.5));")
        self.assertEqual(got[0, 5], 1.5)

    def test_invalid_named(self):
        for src in ("x=datenum([1 2]);",
                    "x=datenum(2023.5,1,1);",
                    "x=datenum('nonsense');",
                    "x=datevec(inf);",
                    "x=datenum(2023,1);"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)


class TestD2DatetimeConvertZone(unittest.TestCase):
    def test_convertfrom(self):
        self.assertEqual(
            val("x=datetime(0,'ConvertFrom','posixtime');")[0, 0],
            719529)
        self.assertEqual(
            val("x=datetime(44927,'ConvertFrom','excel');")[0, 0],
            dn(datetime.date(2023, 1, 1)))
        self.assertEqual(
            val("x=datetime(44927-1462,'ConvertFrom',"
                "'excel1904');")[0, 0],
            dn(datetime.date(2023, 1, 1)))
        self.assertEqual(
            val("x=datetime(2451545,'ConvertFrom','juliandate');")
            [0, 0], dn(datetime.date(2000, 1, 1)) + 0.5)
        self.assertEqual(
            val("x=datetime(59975,'ConvertFrom',"
                "'modifiedjuliandate');")[0, 0],
            dn(datetime.date(2023, 1, 31)))
        self.assertEqual(
            val("x=datetime(20240229,'ConvertFrom','yyyymmdd');")
            [0, 0], dn(datetime.date(2024, 2, 29)))
        with self.assertRaises(mr.EvalError):
            env("x=datetime(20230229,'ConvertFrom','yyyymmdd');")
        with self.assertRaises(mr.EvalError):
            env("x=datetime(0,'ConvertFrom','epochtime');")

    def test_inputformat(self):
        self.assertEqual(
            val("x=datetime('31/01/2023 13:45',"
                "'InputFormat','dd/MM/yyyy HH:mm');")[0, 0],
            dn(datetime.date(2023, 1, 31)) + 13.75 / 24)
        self.assertEqual(
            val("x=datetime('Jan 31, 2023',"
                "'InputFormat','MMM dd, yyyy');")[0, 0],
            dn(datetime.date(2023, 1, 31)))
        # step 1109: invalid date text is NaT (documented),
        # not an error
        e = env("x=datetime('2023-02-29',"
                "'InputFormat','yyyy-MM-dd');"
                " n=isnat(x);")
        self.assertTrue(bool(np.asarray(e["n"]).ravel()[0]))

    def test_timezone_posix_dst_offset(self):
        # 2023-07-01 12:00 America/New_York = 16:00 UTC, EDT
        want = (datetime.datetime(2023, 7, 1, 16)
                - datetime.datetime(1970, 1, 1)).total_seconds()
        e = env("t=datetime(2023,7,1,12,0,0,'TimeZone',"
                "'America/New_York'); p=posixtime(t);"
                " d=isdst(t); [o,dd]=tzoffset(t);")
        self.assertEqual(np.asarray(e["p"]).ravel()[0], want)
        self.assertTrue(np.asarray(e["d"]).ravel()[0])
        self.assertAlmostEqual(e["o"].data[0][0], -4 / 24)
        self.assertAlmostEqual(e["dd"].data[0][0], 1 / 24)
        # winter: EST, no DST
        e = env("t=datetime(2023,1,15,12,0,0,'TimeZone',"
                "'America/New_York'); d=isdst(t); [o,dd]="
                "tzoffset(t);")
        self.assertFalse(np.asarray(e["d"]).ravel()[0])
        self.assertAlmostEqual(e["o"].data[0][0], -5 / 24)

    def test_timezone_convert_and_fixed(self):
        # unzoned wall time read in the zone; zoned converts
        e = env("t=datetime(2023,7,1,12,0,0);"
                " a=datetime(t,'TimeZone','UTC');"
                " b=datetime(a,'TimeZone','+03:30');"
                " pa=posixtime(a); pb=posixtime(b);")
        self.assertEqual(np.asarray(e["pa"]).ravel()[0],
                         np.asarray(e["pb"]).ravel()[0])
        self.assertAlmostEqual(
            b_serial(e), dn(datetime.date(2023, 7, 1)) + 15.5 / 24)
        with self.assertRaises(mr.EvalError):
            env("t=datetime(2023,1,1,'TimeZone','Nowhere/Zone');")

    def test_fractional_second_kept(self):
        self.assertEqual(
            val("x=second(datetime(2023,1,1,0,0,1.5));")[0, 0],
            1.5)


def b_serial(e):
    return e["b"].data[0][0]


class TestD3Datestr(unittest.TestCase):
    def test_codes(self):
        cases = {6: "01/31", 23: "01/31/2023",
                 30: "20230131T123015",
                 31: "2023-01-31 12:30:15", 1: "31-Jan-2023",
                 29: "2023-01-31", 13: "12:30:15"}
        for code, want in cases.items():
            got = env(f"x=datestr(datenum(2023,1,31,12,30,15),"
                      f"{code});")["x"]
            self.assertEqual(got, want, code)

    def test_ampm_no_leading_zero_documented(self):
        # MathWorks table: '3:45:17 PM'; HH drops the zero
        self.assertEqual(
            env("x=datestr(datenum(2023,1,31,6,13,4),14);")["x"],
            "6:13:04 AM")
        self.assertEqual(
            env("x=datestr(datenum(2023,1,31,15,45,17),14);")
            ["x"], "3:45:17 PM")
        self.assertEqual(
            env("x=datestr(datenum(2023,1,31,0,5,0),16);")["x"],
            "12:05 AM")

    def test_format_string_and_array(self):
        self.assertEqual(
            env("x=datestr(datenum(2023,1,31),"
                "'dddd, mmmm dd, yyyy');")["x"],
            "Tuesday, January 31, 2023")
        e = env("x=datestr([738917;739282],29);")
        self.assertEqual([r[0] for r in e["x"].data],
                         ["2023-01-31", "2024-01-31"])
        with self.assertRaises(mr.EvalError):
            env("x=datestr(738917,99);")


class TestD4Components(unittest.TestCase):
    def test_names(self):
        e = env("t=datetime(2023,1,31); a=month(t,'name');"
                " b=month(t,'shortname'); c=day(t,'name');"
                " d=day(t,'shortname');")
        self.assertEqual(
            [e[k].data[0][0] for k in "abcd"],
            ["January", "Jan", "Tuesday", "Tue"])

    def test_day_types_and_secondofday(self):
        self.assertEqual(
            val("x=day(datetime(2023,12,31),'dayofyear');")[0, 0],
            365)
        self.assertEqual(
            val("x=day(datetime(2023,1,1),'dayofweek');")[0, 0], 1)
        self.assertEqual(
            val("x=second(datetime(2023,1,1,1,2,3.5),"
                "'secondofday');")[0, 0], 3723.5)

    def test_weekday_serial_text(self):
        e = env("[n,nm]=weekday(datenum(2023,1,1));")
        self.assertEqual(np.asarray(e["n"]).ravel()[0], 1)
        self.assertEqual(e["nm"].data[0][0], "Sunday")
        e = env("[n,nm]=weekday('2023-01-02','short');")
        self.assertEqual(e["nm"].data[0][0], "Mon")
        with self.assertRaises(mr.EvalError):
            env("x=weekday('x');")
        with self.assertRaises(mr.EvalError):
            env("x=month(738917,'name');")


class TestD5EomdateDocumented(unittest.TestCase):
    def test_documented_forms(self):
        # MathWorks example
        self.assertEqual(val("x=eomdate(2001,2);")[0, 0], 730910)
        self.assertEqual(
            val("x=eomdate(datenum(2023,1,15));")[0, 0],
            dn(datetime.date(2023, 1, 31)))
        got = val("x=eomdate([2023 2024],2);")
        self.assertEqual(
            got.ravel().tolist(),
            [dn(datetime.date(2023, 2, 28)),
             dn(datetime.date(2024, 2, 29))])
        self.assertEqual(
            val("x=eomdate(2023,2,'datetime');")[0, 0],
            dn(datetime.date(2023, 2, 28)))
        self.assertEqual(
            val("x=eomdate(datetime(2023,2,10));")[0, 0],
            dn(datetime.date(2023, 2, 28)))

    def test_no_excel_offset(self):
        with self.assertRaises(mr.EvalError):
            env("x=eomdate(2024,13);")
        with self.assertRaises(mr.EvalError):
            env("x=eomdate(datenum(2023,1,15),0);")


class TestD6DurationSplit(unittest.TestCase):
    def test_duration_format(self):
        self.assertEqual(
            val("x=seconds(duration(1,30,0,'Format',"
                "'hh:mm:ss'));")[0, 0], 5400)
        self.assertEqual(
            val("x=hours(duration('01:30:00','InputFormat',"
                "'hh:mm:ss'));")[0, 0], 1.5)
        with self.assertRaises(mr.EvalError):
            env("x=duration(1,30,0,'Format','bogus');")

    def test_split_calendar(self):
        e = env("[y,m,d,t]=split(calendarDuration(1,2,3,4,5,6));")
        self.assertEqual(
            [np.asarray(e[k]).ravel()[0] for k in "ymd"],
            [1, 2, 3])
        self.assertAlmostEqual(e["t"].data[0][0],
                               (4 * 3600 + 5 * 60 + 6) / 86400)
        e = env("[q,w]=split(calmonths(7)+caldays(10),"
                "{'quarters','weeks'});")
        self.assertEqual(
            [np.asarray(e[k]).ravel()[0] for k in "qw"], [2, 1])

    def test_split_duration_rejected_documented(self):
        with self.assertRaises(mr.EvalError):
            env("[a,b,c]=split(duration(25,30,15),"
                "{'hours','minutes','seconds'});")
        # the documented duration form still works
        e = env("[h,m,s]=hms(duration(25,30,15));")
        self.assertEqual(
            [np.asarray(e[k]).ravel()[0] for k in "hms"],
            [25, 30, 15])

    def test_split_string_kept(self):
        e = env("[a,b]=split('a,b,c',',');")
        self.assertEqual([r[0] for r in e["a"].data],
                         ["a", "b", "c"])


class TestD7DateshiftDow(unittest.TestCase):
    def test_text_rules(self):
        # Sunday 15-Jan-2023
        cases = {"'Monday','next'": datetime.date(2023, 1, 16),
                 "'Monday','previous'": datetime.date(2023, 1, 9),
                 "'Saturday','nearest'": datetime.date(2023, 1, 14),
                 "'Sunday','next'": datetime.date(2023, 1, 15),
                 "'Sunday','previous'": datetime.date(2023, 1, 15),
                 "2,'next'": datetime.date(2023, 1, 16),
                 "'weekend','next'": datetime.date(2023, 1, 15),
                 "'weekday','next'": datetime.date(2023, 1, 16)}
        for args, want in cases.items():
            got = val(f"x=dateshift(datetime(2023,1,15,6,13,4),"
                      f"'dayofweek',{args});")[0, 0]
            # step 1061 (fuzz1057 D4): the time of day is
            # preserved, as MathWorks documents; this pin once
            # expected midnight
            self.assertEqual(
                got, dn(want) + (6 * 3600 + 13 * 60 + 4) / 86400,
                args)

    def test_default_next_and_numeric_rule_kept(self):
        self.assertEqual(
            val("x=dateshift(datetime(2020,2,29),'dayofweek',1);")
            [0, 0], dn(datetime.date(2020, 3, 1)))
        got = val("x=dateshift(datetime(2020,2,29),'dayofweek',"
                  "'Monday',1:3);")
        self.assertEqual(
            got.ravel().tolist(),
            [dn(datetime.date(2020, 3, d)) for d in (2, 9, 16)])
        with self.assertRaises(mr.EvalError):
            env("x=dateshift(datetime(2023,1,15),'dayofweek',"
                "'Funday','next');")
        with self.assertRaises(mr.EvalError):
            env("x=dateshift(datetime(2023,1,15),'bogus',1);")


class TestD8Juliandate(unittest.TestCase):
    def test_modified(self):
        self.assertEqual(
            val("x=juliandate(datetime(2023,1,31),"
                "'modifiedjuliandate');")[0, 0], 59975)
        self.assertEqual(
            val("x=juliandate(datetime(2023,1,31),'juliandate');")
            [0, 0], 59975 + 2400000.5)
        with self.assertRaises(mr.EvalError):
            env("x=juliandate(datetime(2023,1,31),'bogus');")


class TestOldFormsKept(unittest.TestCase):
    def test_house_pins(self):
        self.assertEqual(val("x=datenum(2000,1,1);")[0, 0], 730486)
        self.assertEqual(
            env("x=datestr(datenum('01-Jan-2026'));")["x"],
            "01-Jan-2026 00:00:00")
        e = env("[n,nm]=weekday(datetime(2026,1,1));")
        self.assertEqual(e["nm"].data[0][0], "Thursday")
        self.assertEqual(
            val("x=posixtime(datetime(1970,1,2));")[0, 0], 86400)
        # step 1061 (fuzz1057 D1): out-of-range components
        # normalize into adjacent units, as documented; this
        # pin once expected an error
        self.assertEqual(val("x=datenum(datetime(2026,13,1));")
                         [0, 0], dn(datetime.date(2027, 1, 1)))
        with self.assertRaises(mr.EvalError):
            env("x=duration(1,2);")


if __name__ == "__main__":
    unittest.main()
