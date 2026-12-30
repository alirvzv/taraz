#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for datetime component functions (Plan-2 step 249, Lane 1).

isweekend, quarter, week, timeofday, ymd, hms and today were
entirely undefined in Taraz (coordinator verified exist(name)=0
for all seven; re-verified before this step), although year /
month / day / hour / minute / second / weekday exist, so the
standard documented component extractions died at first call.

Reference contract is the MathWorks reference pages
(datetime.isweekend / .quarter / .week / .timeofday / .ymd /
.hms and today, R2026b).  Witness values are the pages' own
examples:

- isweekend: Fri 02-May-2014 .. Mon 05-May-2014 -> [0 1 1 0]
  (weekend = Saturday and Sunday), logical, same size.
- quarter: 31-May-2013, 31-Aug-2013, 30-Nov-2013, 28-Feb-2014,
  31-May-2014 -> [2 3 4 1 2]; legacy serial/text inputs and
  the fiscal month1 form (quarter of 28-Sep-2021 is 3, and 4
  when the fiscal year starts in October).
- week: same five dates -> [22 35 48 9 22].  Default
  'weekofyear': week 1 starts on January 1st, every following
  week starts on a Sunday.  'weekofmonth' is the same rule
  within the month; 'iso-weekofyear' / 'iso-weekofmonth'
  (R2023a) are the ISO 8601 Monday-start, at-least-four-days
  rules.  Note: the page states ranges 1..53 / 1..5, but its
  own Sunday-start definition yields 54 for 31-Dec-2000 (leap
  year starting on a Saturday) and 6 for 30-Aug-2020; the
  definition, not the stated range, is followed here and the
  two edge values are locked as definition-derived.
- timeofday: [T,D] = timeofday(DT), T the duration since
  midnight, D the date portion at midnight.
- ymd: the five dates -> y [2013 2013 2013 2014 2014],
  m [5 8 11 2 5], d [31 31 30 28 31].
- hms: hour/minute/second numbers of a datetime or a
  duration, second may be fractional.
- today: current date as a serial date number by default,
  today("datetime") as a datetime, today("datenum") explicit.
  Nondeterministic: only type/shape/plausibility is tested,
  against the system date.

NaT gives NaN components (as year/weekday already do),
isweekend(NaT) is false, timeofday(NaT) is a NaN duration
with a NaT date portion.
"""
import datetime as _dt
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


def row(v):
    return np.asarray(v, dtype=float).ravel().tolist()


FIVE = ("t=datetime(2013,5,31)+calmonths(0:3:12);")


class TestIsweekend249(unittest.TestCase):
    def test_documented_example(self):
        e = env("t=datetime(2014,5,2:5); tf=isweekend(t);")
        self.assertEqual(e["tf"].dtype, bool)
        self.assertEqual(e["tf"].ravel().tolist(),
                         [False, True, True, False])

    def test_nat_and_shape(self):
        e = env("t=[datetime(2014,5,3) NaT;"
                 "datetime(2014,5,5) datetime(2014,5,4)];"
                 "tf=isweekend(t); w=weekday(t);")
        self.assertEqual(e["tf"].shape, (2, 2))
        self.assertEqual(e["tf"].tolist(),
                         [[True, False], [False, True]])
        # consistent with the existing weekday neighbour
        self.assertEqual(
            e["tf"].ravel().tolist(),
            [bool(x in (1.0, 7.0)) if x == x else False
             for x in np.asarray(e["w"]).ravel(order="F")])


class TestQuarter249(unittest.TestCase):
    def test_documented_example_and_boundaries(self):
        e = env(FIVE + "q=quarter(t);"
                "b=quarter(datetime(2021,1:12,15));"
                "n=quarter(NaT);")
        self.assertEqual(row(e["q"]), [2, 3, 4, 1, 2])
        self.assertEqual(row(e["b"]),
                         [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4])
        self.assertTrue(np.isnan(row(e["n"])[0]))

    def test_legacy_serial_text_and_fiscal(self):
        e = env("a=quarter(738427.656845093);"
                "b=quarter('28-Sep-2021');"
                "c=quarter('2021-09-28',10);"
                "d=quarter([738427 738427]);"
                "f=quarter('2021-01-15',10);")
        self.assertEqual(row(e["a"]), [3])
        self.assertEqual(row(e["b"]), [3])
        self.assertEqual(row(e["c"]), [4])
        self.assertEqual(row(e["d"]), [3, 3])
        self.assertEqual(row(e["f"]), [2])


class TestWeek249(unittest.TestCase):
    def test_documented_example(self):
        e = env(FIVE + "w=week(t);"
                "x=week(t,'weekofyear');")
        self.assertEqual(row(e["w"]), [22, 35, 48, 9, 22])
        self.assertEqual(row(e["x"]), [22, 35, 48, 9, 22])

    def test_weekofyear_sunday_rule(self):
        # 2013-01-01 Tue: week 1 until Sat 01-05, Sun 01-06
        # starts week 2.  2000 is a leap year starting on a
        # Saturday: the stated definition gives 54 on
        # 31-Dec-2000 (see module docstring).
        e = env("w=week(datetime(2013,1,[1 5 6 13]));"
                "z=week(datetime(2000,12,[30 31]));"
                "n=week(NaT);")
        self.assertEqual(row(e["w"]), [1, 1, 2, 3])
        self.assertEqual(row(e["z"]), [53, 54])
        self.assertTrue(np.isnan(row(e["n"])[0]))

    def test_weekofmonth_and_iso(self):
        e = env("a=week(datetime(2020,8,[1 2 29 30]),"
                "'weekofmonth');"
                "b=week(datetime(2021,1,1),'iso-weekofyear');"
                "c=week(datetime(2019,12,30),'iso-weekofyear');"
                "d=week(datetime(2020,8,[1 3 31]),"
                "'iso-weekofmonth');")
        # Aug-2020 starts on a Saturday; definition-derived 6
        self.assertEqual(row(e["a"]), [1, 2, 5, 6])
        self.assertEqual(row(e["b"]), [53])   # ISO 2020-W53
        self.assertEqual(row(e["c"]), [1])    # ISO 2020-W01
        # ISO month weeks extend across the boundary: 01-Aug
        # is in July's last ISO week, 31-Aug in September's 1st
        self.assertEqual(row(e["d"]), [5, 1, 1])


class TestTimeofday249(unittest.TestCase):
    def test_two_outputs_and_reconstruction(self):
        # fractional seconds via duration arithmetic: the
        # datetime constructor itself rounds them (neighbour
        # limitation, not this step's to fix)
        e = env("DT=datetime(2021,9,28,13,30,0)+"
                "seconds(15.5)+hours([0 12]);"
                "[T,D]=timeofday(DT); h=hours(T);"
                "S=timeofday(DT(1));")
        self.assertEqual(e["T"].shape, (1, 2))
        self.assertAlmostEqual(row(e["h"])[0], 13.5043055556,
                               places=6)
        self.assertAlmostEqual(row(e["h"])[1], 1.5043055556,
                               places=6)
        # D is the date portion at midnight; D + T == DT
        for j in range(2):
            self.assertEqual(e["D"].data[0][j] % 1, 0)
            self.assertAlmostEqual(
                e["D"].data[0][j] + e["T"].data[0][j],
                e["DT"].data[0][j], places=9)
        self.assertAlmostEqual(e["S"].data[0][0],
                               e["T"].data[0][0], places=12)

    def test_nat(self):
        e = env("[T,D]=timeofday(NaT);")
        self.assertTrue(np.isnan(e["T"].data[0][0]))
        self.assertTrue(np.isnan(e["D"].data[0][0]))


class TestYmdHms249(unittest.TestCase):
    def test_ymd_documented(self):
        e = env(FIVE + "[y,m,d]=ymd(t); y1=ymd(t);"
                "[yn,mn,dn]=ymd(NaT);"
                "yy=year(t); mm=month(t); dd=day(t);")
        self.assertEqual(row(e["y"]),
                         [2013, 2013, 2013, 2014, 2014])
        self.assertEqual(row(e["m"]), [5, 8, 11, 2, 5])
        self.assertEqual(row(e["d"]), [31, 31, 30, 28, 31])
        self.assertEqual(row(e["y1"]), row(e["y"]))
        self.assertTrue(all(np.isnan(row(e[k])[0])
                            for k in ("yn", "mn", "dn")))
        self.assertEqual(row(e["y"]), row(e["yy"]))
        self.assertEqual(row(e["m"]), row(e["mm"]))
        self.assertEqual(row(e["d"]), row(e["dd"]))

    def test_hms_datetime_fractional(self):
        e = env("t=datetime(2020,1,1,0,46,0)+"
                "seconds(27.8565)+minutes(0:45:135);"
                "[h,m,s]=hms(t);"
                "[hn,mn,sn]=hms(NaT);")
        self.assertEqual(row(e["h"]), [0, 1, 2, 3])
        self.assertEqual(row(e["m"]), [46, 31, 16, 1])
        for v in row(e["s"]):
            self.assertAlmostEqual(v, 27.8565, places=3)
        self.assertTrue(all(np.isnan(row(e[k])[0])
                            for k in ("hn", "mn", "sn")))

    def test_hms_duration(self):
        e = env("[h,m,s]=hms(duration(25,30,15.25));"
                "[h2,m2,s2]=hms(-duration(1,30,0));"
                "[h3,m3,s3]=hms(hours(NaN));")
        self.assertEqual(row(e["h"]), [25])
        self.assertEqual(row(e["m"]), [30])
        self.assertAlmostEqual(row(e["s"])[0], 15.25, places=6)
        self.assertEqual(row(e["h2"]), [-1])
        self.assertEqual(row(e["m2"]), [-30])
        self.assertEqual(row(e["s2"]), [0])
        self.assertTrue(all(np.isnan(row(e[k])[0])
                            for k in ("h3", "m3", "s3")))


class TestToday249(unittest.TestCase):
    def test_today_plausibility(self):
        e = env("d=today; d2=today('datenum');"
                "t=today('datetime'); n=now;")
        # serial date number: integer-valued scalar, today's
        # date (allow the midnight race, +/- 1 day)
        expected = _dt.date.today().toordinal() + 366
        for key in ("d", "d2"):
            v = row(e[key])
            self.assertEqual(len(v), 1)
            self.assertEqual(v[0], int(v[0]))
            self.assertLessEqual(abs(v[0] - expected), 1)
        self.assertLessEqual(
            abs(row(e["d"])[0] - np.floor(row(e["n"])[0])), 1)
        # datetime form: 1x1 datetime at midnight, same date
        t = e["t"]
        self.assertEqual(t.shape, (1, 1))
        self.assertEqual(t.data[0][0] % 1, 0)
        self.assertLessEqual(abs(t.data[0][0] - expected), 1)


class TestEmptyAndExist249(unittest.TestCase):
    def test_empty_shapes(self):
        e = env("t=datetime(zeros(0,3),1,1);"
                "q=quarter(t); tf=isweekend(t); w=week(t);"
                "[y,m,d]=ymd(t); [h,mi,s]=hms(t);"
                "[T,D]=timeofday(t);"
                "[hd,md,sd]=hms(hours(zeros(0,2)));")
        self.assertEqual(e["q"].shape, (0, 3))
        self.assertEqual(e["tf"].shape, (0, 3))
        self.assertEqual(e["tf"].dtype, bool)
        self.assertEqual(e["w"].shape, (0, 3))
        for k in ("y", "m", "d", "h", "mi", "s"):
            self.assertEqual(e[k].shape, (0, 3), k)
        self.assertEqual(e["T"].shape, (0, 3))
        self.assertEqual(e["D"].shape, (0, 3))
        # step 1109: hours(zeros(0,2)) keeps shape (0,2)
        for k in ("hd", "md", "sd"):
            self.assertEqual(e[k].shape, (0, 2), k)

    def test_exist(self):
        for name in ("isweekend", "quarter", "week",
                     "timeofday", "ymd", "hms", "today"):
            e = env(f"x=exist('{name}');")
            self.assertEqual(row(e["x"]), [5], name)


class TestRejected249(unittest.TestCase):
    def test_rejected_by_name(self):
        for src in (
                "x=isweekend(738427);",
                "x=isweekend();",
                "x=isweekend(datetime(2020,1,1),1);",
                "x=quarter();",
                "x=quarter(datetime(2020,1,1),10);",
                "x=quarter('2021/28/09',1,'yyyy/dd/mm');",
                "x=quarter('not a date');",
                "x=quarter(738427,13);",
                "x=week(738427);",
                "x=week(datetime(2020,1,1),'bogus');",
                "x=week(datetime(2020,1,1),2);",
                "x=timeofday(hours(3));",
                "x=timeofday(738427);",
                "x=ymd(hours(3));",
                "[y,m,d]=ymd('2020-01-01');",
                "x=hms('12:30:00');",
                "x=hms(caldays(1));",
                "x=hms(hours(Inf));",
                "x=today('bogus');",
                "x=today(1);",
                "x=today('datetime','datenum');",
                ):
            with self.assertRaises(EvalError, msg=src):
                run_source(src)


if __name__ == "__main__":
    unittest.main()
