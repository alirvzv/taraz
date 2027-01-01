#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1526 guard: documented MATLAB Financial Toolbox datemnth.

Oracle: the three documented MathWorks examples, plus hand
calendar arithmetic rebuilt here with datetime.date (serial =
ordinal + 366, the MATLAB datenum convention, cross-checked
against Taraz datenum/datevec which predate this module):
- datemnth(31-Jan-2001, [1;3;5;7;9]) = 28-Feb, 30-Apr, 30-Jun,
  31-Aug, 31-Oct-2001 (documented vector example).
- datemnth(03-Jun-1997, 6, 0, 0, 1) = 03-Dec-1997 (documented).
- datemnth('02/28/2023', 4, 1, 0, 1) = 30-Jun-2023 (documented
  EndMonthRule note: rule overrides DayFlag=1).
Labelled assumptions (not documented examples): EndMonthRule
default 1, 30/360 day cap at 30, time-of-day preservation.
"""
import datetime
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def serial(y, m, d):
    return datetime.date(y, m, d).toordinal() + 366


class Test1526(unittest.TestCase):
    def test_documented_vector_example(self):
        env = run("a=datemnth(datenum(2001,1,31),[1;3;5;7;9])")
        want = [serial(2001, 2, 28), serial(2001, 4, 30),
                serial(2001, 6, 30), serial(2001, 8, 31),
                serial(2001, 10, 31)]
        self.assertEqual(env["a"].shape, (5, 1))
        self.assertTrue(np.array_equal(
            env["a"].ravel(), np.asarray(want, dtype=float)))
        # Gholam: همان مثال با datetime باید datetime برگرداند
        env = run("a=datemnth(datetime(2001,1,31),[1;3;5;7;9])")
        self.assertEqual(type(env["a"]).__name__, "DateTimeArray")
        self.assertEqual(env["a"].shape, (5, 1))
        self.assertTrue(np.array_equal(
            np.asarray(env["a"].data, dtype=float).ravel(),
            np.asarray(want, dtype=float)))

    def test_documented_examples(self):
        env = run("a=datemnth(datetime(1997,6,3),6,0,0,1);"
                  "b=datemnth('02/28/2023',4,1,0,1)")
        self.assertEqual(float(np.asarray(
            env["a"].data, dtype=float).ravel()[0]),
            serial(1997, 12, 3))
        self.assertEqual(float(env["b"].ravel()[0]),
                         serial(2023, 6, 30))

    def test_end_month_rule_on_off(self):
        # Gholam: شروع از آخر ماه ۳۰ روزه با قانون روشن به آخر
        # ماه هدف می‌رسد، خاموش روز شروع را نگه می‌دارد
        env = run("a=datemnth(datenum(2023,4,30),1);"
                  "b=datemnth(datenum(2023,4,30),1,0,0,0);"
                  "c=datemnth(datenum(2023,2,28),4,1,0,0);"
                  "d=datemnth(datenum(2023,2,28),4,0,0,0)")
        self.assertEqual(float(env["a"].ravel()[0]),
                         serial(2023, 5, 31))
        self.assertEqual(float(env["b"].ravel()[0]),
                         serial(2023, 5, 30))
        self.assertEqual(float(env["c"].ravel()[0]),
                         serial(2023, 6, 1))
        self.assertEqual(float(env["d"].ravel()[0]),
                         serial(2023, 6, 28))
        # Gholam: شروع از روز ۳۱ قانون را روشن نمی‌کند
        env = run("a=datemnth(datenum(2023,3,31),1);"
                  "b=datemnth(datenum(2023,3,31),2)")
        self.assertEqual(float(env["a"].ravel()[0]),
                         serial(2023, 4, 30))
        self.assertEqual(float(env["b"].ravel()[0]),
                         serial(2023, 5, 31))

    def test_leap_and_negative_months(self):
        env = run("a=datemnth(datenum(2020,1,31),1);"
                  "b=datemnth(datenum(2020,3,31),-1);"
                  "c=datemnth(datenum(2021,3,31),-1);"
                  "d=datemnth(datenum(2023,1,15),-2);"
                  "e=datemnth(datenum(2023,6,15),0)")
        self.assertEqual(float(env["a"].ravel()[0]),
                         serial(2020, 2, 29))
        self.assertEqual(float(env["b"].ravel()[0]),
                         serial(2020, 2, 29))
        self.assertEqual(float(env["c"].ravel()[0]),
                         serial(2021, 2, 28))
        self.assertEqual(float(env["d"].ravel()[0]),
                         serial(2022, 11, 15))
        self.assertEqual(float(env["e"].ravel()[0]),
                         serial(2023, 6, 15))

    def test_day_flag(self):
        env = run("a=datemnth(datenum(2023,1,15),1,1,0,0);"
                  "b=datemnth(datenum(2020,1,15),1,2,0,0);"
                  "c=datemnth(datenum(2023,1,15),13,2,0,0)")
        self.assertEqual(float(env["a"].ravel()[0]),
                         serial(2023, 2, 1))
        self.assertEqual(float(env["b"].ravel()[0]),
                         serial(2020, 2, 29))
        self.assertEqual(float(env["c"].ravel()[0]),
                         serial(2024, 2, 29))

    def test_broadcast_and_orientation(self):
        env = run("a=datemnth(datenum(2023,1,15),[0 1 2]);"
                  "b=datemnth([datenum(2023,1,31) "
                  "datenum(2023,4,30)],1)")
        self.assertEqual(env["a"].shape, (1, 3))
        self.assertTrue(np.array_equal(env["a"].ravel(), [
            serial(2023, 1, 15), serial(2023, 2, 15),
            serial(2023, 3, 15)]))
        self.assertEqual(env["b"].shape, (1, 2))
        self.assertTrue(np.array_equal(env["b"].ravel(), [
            serial(2023, 2, 28), serial(2023, 5, 31)]))
        with self.assertRaises(Exception) as cm:
            run("a=datemnth([datenum(2023,1,15) "
                "datenum(2023,2,15)],[1 2 3])")
        self.assertIn("datemnth", str(cm.exception))

    def test_text_inputs(self):
        env = run("a=datemnth('31-Jan-2023',1);"
                  "b=datemnth(\"2023-01-31\",1);"
                  "c=datemnth({'31-Jan-2023','30-Apr-2023'},1)")
        self.assertEqual(float(env["a"].ravel()[0]),
                         serial(2023, 2, 28))
        self.assertEqual(float(env["b"].ravel()[0]),
                         serial(2023, 2, 28))
        self.assertTrue(np.array_equal(env["c"].ravel(), [
            serial(2023, 2, 28), serial(2023, 5, 31)]))

    def test_basis_30360_cap_labelled_assumption(self):
        # Gholam: فرض برچسب‌دار؛ خانوادهٔ 30/360 روز ۳۱ را ۳۰
        # می‌گیرد، مبنای واقعی همان ۳۱ را نگه می‌دارد
        env = run("a=datemnth(datenum(2023,1,31),2,0,1,0);"
                  "b=datemnth(datenum(2023,1,31),2,0,0,0);"
                  "c=datemnth(datenum(2023,1,31),2,0,3,0)")
        self.assertEqual(float(env["a"].ravel()[0]),
                         serial(2023, 3, 30))
        self.assertEqual(float(env["b"].ravel()[0]),
                         serial(2023, 3, 31))
        self.assertEqual(float(env["c"].ravel()[0]),
                         serial(2023, 3, 31))

    def test_time_of_day_preserved_labelled_assumption(self):
        env = run("a=datemnth(datenum(2023,1,31)+0.5,1)")
        self.assertEqual(float(env["a"].ravel()[0]),
                         serial(2023, 2, 28) + 0.5)

    def test_errors(self):
        for src in ("a=datemnth(datenum(2023,1,15))",
                    "a=datemnth(datenum(2023,1,15),1,3)",
                    "a=datemnth(datenum(2023,1,15),1,0,14)",
                    "a=datemnth(datenum(2023,1,15),1,0,0,2)",
                    "a=datemnth(datenum(2023,1,15),1.5)",
                    "a=datemnth(nan,1)",
                    "a=datemnth('not-a-date',1)",
                    "a=datemnth(datenum(2023,1,15),1,0,0,1,9)"):
            with self.assertRaises(Exception, msg=src) as cm:
                run(src)
            self.assertIn("datemnth", str(cm.exception), src)

    def test_help_registered(self):
        self.assertIn("datemnth", mr.BUILTINS)
        self.assertIn("datemnth", mr.BUILTIN_HELP["datemnth"])


if __name__ == "__main__":
    unittest.main()
