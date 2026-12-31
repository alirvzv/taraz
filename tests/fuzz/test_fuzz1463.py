#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1463 guard: groupfilter group filtering (Lane 4).

Witness: fuzz/fuzz1463.py -- 300 cases: E18 documented surface
144/144 green, X26 logical-vector selectors 36/36 failing,
X27 datetime/duration grouping 36/36 failing, X28 dropped
table Properties 24/24 failing, X29 BG matrix instead of
cell array 24/24 failing, O19 oracle-uncertain 32/36
mismatching their hypotheses, not pinned.  GNU Octave has no
table type in core (exist() 0/0/0 on the binary present this
run); the oracle is the MathWorks groupfilter reference read
this run.  sortrows, groupsummary, pivot, retime/synchronize,
stack/unstack, the joins and addvars/removevars were already
pinned in steps 1094/1126/1286; groupfilter had only an
exist() mention.

Defect verdicts:
  - X26 is a proven real defect: groupvars/datavars accept a
    logical vector (trailing false omittable) in the
    reference, but Taraz reads it as variable numbers and
    errors; groupsummary accepts the same selector.
  - X27 is a proven real defect: datetime/duration grouping
    variables are rejected as "not numeric", with or without
    the documented time binning ("month", "year", "dayname",
    duration width, datetime edges), although groupsummary
    bins by "month" in Taraz.
  - X28 is a proven real defect: the output is rows of T but
    VariableUnits, VariableDescriptions, Description and
    DimensionNames are dropped; row indexing and sortrows
    preserve them in Taraz.
  - X29 is a proven real defect: [B,BG] with several numeric
    grouping vectors returns a numeric matrix, not the
    documented cell array of column vectors.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def col(src):  # غلام: ستون عددی به صورت فهرست پایتون
    return [row[0] for row in run(src).tolist()]


T = ("t=table([1;1;1;2;2;3],[3;1;2;9;8;5],"
     "'VariableNames',{'g','v'});")


class TestGroupfilterGreen1463(unittest.TestCase):
    def test_scalar_and_vector_method(self):
        # غلام: روش اسکالر و برداری سند سبزند
        self.assertEqual(
            col(T + "u=groupfilter(t,'g',@(x) numel(x)>2);y=u.v;"),
            [3.0, 1.0, 2.0])
        self.assertEqual(
            col(T + "u=groupfilter(t,'g',@(x) x==max(x));y=u.v;"),
            [3.0, 9.0, 5.0])
        self.assertEqual(
            col(T + "u=groupfilter(t,'g',@(x) min(x)>0 && "
                "max(x)<6);y=u.v;"),
            [3.0, 1.0, 2.0, 5.0])

    def test_selector_and_array_forms(self):
        # غلام: صورت‌های گزیننده و صورت آرایه‌ای و BG سبزند
        self.assertEqual(
            col(T + "u=groupfilter(t,1,@(x) numel(x)>2);y=u.v;"),
            [3.0, 1.0, 2.0])
        self.assertEqual(
            col(T + "u=groupfilter(t,'g',@(x) x==max(x),"
                "vartype('numeric'));y=u.v;"),
            [3.0, 9.0, 5.0])
        self.assertEqual(
            col("[b,bg]=groupfilter([3;1;2;9;8;5],"
                "[1;1;1;2;2;3],@(x) x==max(x));y=bg;"),
            [1.0, 2.0, 3.0])

    def test_bins_timetable_and_types(self):
        # غلام: بازه‌بندی عددی و timetable و نوع گروه سبزند
        self.assertEqual(
            col("t=table([0;2.5;5;7.5;10],[10;20;30;40;50],"
                "'VariableNames',{'v','w'});"
                "u=groupfilter(t,'v',[0 5 10],@(x) x==max(x),"
                "'IncludedEdge','right');y=u.v;"),
            [5.0, 10.0])
        self.assertEqual(
            run("tt=timetable(seconds([1;2;3;4]),[1;1;2;2],"
                "[10;20;30;40],'VariableNames',{'g','v'});"
                "u=groupfilter(tt,'g',@(x) x==max(x));"
                "y=class(u);"),
            "timetable")
        self.assertEqual(
            col("t=table(categorical({'a';'b';'a';'b'}),"
                "[10;20;30;40],'VariableNames',{'g','v'});"
                "u=groupfilter(t,'g',@(x) x==max(x));y=u.v;"),
            [30.0, 40.0])


class TestLogicalSelectorX26(unittest.TestCase):
    # غلام: هر تست یک سطح X26 است تا اصلاح جزئی دیده شود
    def test_logical_groupvars(self):
        self.assertEqual(
            col(T + "u=groupfilter(t,[true false],"
                "@(x) numel(x)>2);y=u.v;"),
            [3.0, 1.0, 2.0])

    def test_logical_datavars(self):
        self.assertEqual(
            col(T + "u=groupfilter(t,'g',@(x) x==max(x),"
                "[false true]);y=u.v;"),
            [3.0, 9.0, 5.0])

    def test_logical_trailing_false_omitted(self):
        self.assertEqual(
            col("t=table([1;1;2],[10;20;30],[5;6;7],"
                "'VariableNames',{'g','v','w'});"
                "u=groupfilter(t,[true false],"
                "@(x) numel(x)>1);y=u.v;"),
            [10.0, 20.0])


class TestTimeGroupingX27(unittest.TestCase):
    # غلام: هر تست یک سطح X27 است تا اصلاح جزئی دیده شود
    def test_datetime_grouping_variable(self):
        # غلام (گام ۱۴۶۴): هر چهار تاریخ یکتاست، پس هر گروه
        # تک‌سطری و numel(x)>1 برای همه نادرست است؛ want
        # نخست فاز (هر چهار سطر) اوراکل غلط بود و اصلاح شد.
        # گروه تکراری با روش اسکالر هر دو سطر را نگه می‌دارد.
        self.assertEqual(
            col("t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
                "[10;30;20;40],'VariableNames',{'d','p'});"
                "u=groupfilter(t,'d',@(x) numel(x)>1);y=u.p;"),
            [])
        self.assertEqual(
            col("t=table(datetime(2017,[3;3;3;4],[4;4;4;14]),"
                "[10;30;20;40],'VariableNames',{'d','p'});"
                "u=groupfilter(t,'d',@(x) numel(x)>1);y=u.p;"),
            [10.0, 30.0, 20.0])

    def test_month_binning(self):
        self.assertEqual(
            col("t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
                "[10;30;20;40],'VariableNames',{'d','p'});"
                "u=groupfilter(t,'d','month',@(x) x==max(x));"
                "y=u.p;"),
            [30.0, 40.0])

    def test_duration_grouping_and_width(self):
        self.assertEqual(
            col("t=table(duration([1;1;2;2],0,0),"
                "[10;20;30;40],'VariableNames',{'d','v'});"
                "u=groupfilter(t,'d',@(x) numel(x)>1);y=u.v;"),
            [10.0, 20.0, 30.0, 40.0])
        self.assertEqual(
            col("t=table(duration([1;2;25;26],0,0),"
                "[10;20;30;40],'VariableNames',{'d','v'});"
                "u=groupfilter(t,'d',hours(24),"
                "@(x) numel(x)>1);y=u.v;"),
            [10.0, 20.0, 30.0, 40.0])


class TestPropertiesDroppedX28(unittest.TestCase):
    # غلام: هر تست یک سطح X28 است تا اصلاح جزئی دیده شود
    def test_variable_units_kept(self):
        self.assertEqual(
            run(T + "t.Properties.VariableUnits={'','m'};"
                "u=groupfilter(t,'g',@(x) numel(x)>2);"
                "y=u.Properties.VariableUnits;").data[0],
            ["", "m"])

    def test_descriptions_kept(self):
        self.assertEqual(
            run(T + "t.Properties.Description='hi';"
                "u=groupfilter(t,'g',@(x) numel(x)>2);"
                "y=u.Properties.Description;"),
            "hi")
        self.assertEqual(
            run(T + "t.Properties.VariableDescriptions="
                "{'grp','val'};"
                "u=groupfilter(t,'g',@(x) numel(x)>2);"
                "y=u.Properties.VariableDescriptions;").data[0],
            ["grp", "val"])

    def test_dimension_names_kept(self):
        self.assertEqual(
            run(T + "t.Properties.DimensionNames={'Obs','Vars'};"
                "u=groupfilter(t,'g',@(x) numel(x)>2);"
                "y=u.Properties.DimensionNames;").data[0],
            ["Obs", "Vars"])


class TestBgCellArrayX29(unittest.TestCase):
    # غلام: هر تست یک سطح X29 است تا اصلاح جزئی دیده شود
    def test_bg_two_numeric_groups_is_cell(self):
        self.assertEqual(
            run("[b,bg]=groupfilter([10;20;30;40],"
                "{[1;1;1;2],[1;1;2;1]},@(x) numel(x)>1);"
                "y=class(bg);"),
            "cell")

    def test_bg_matrix_groups_is_cell(self):
        self.assertEqual(
            run("[b,bg]=groupfilter([10;20;30;40],"
                "[1 1;1 1;1 2;2 1],@(x) numel(x)>1);"
                "y=class(bg);"),
            "cell")


if __name__ == "__main__":
    unittest.main()
