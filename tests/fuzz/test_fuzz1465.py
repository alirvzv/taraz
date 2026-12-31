#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1465 guard: grouptransform depth (Lane 4).

Witness: fuzz/fuzz1465.py -- 276 cases: E19 documented surface
144/144 green, X30 table/timetable groupbins 48/48 failing,
X31 function-handle selectors 24/24 failing, X32 append drops
VariableUnits/VariableDescriptions 24/24 failing, O20
oracle-uncertain 22/36 mismatching their hypotheses, not
pinned.  GNU Octave has no table type in core (exist() 0/0/0
on the binary present this run); the oracle is the MathWorks
grouptransform reference read this run.  grouptransform was
the least pinned candidate by grep (2 notes / 5 mentions vs
groupcounts 7/15 and summary/height/width/head/tail 10-23
notes each).

Defect verdicts:
  - X30 is a proven real defect: table/timetable groupbins is
    rejected for every documented scheme (edges, bin count,
    "none", "month"/"year"/"dayname", duration and
    calendarDuration width, datetime edges, cell of schemes),
    although the array form bins fine and the reference
    examples bin table variables and append the bin variable
    (dayname_timeStamps).
  - X31 is a proven real defect: groupvars/datavars accept a
    function handle such as @isnumeric in the reference, but
    Taraz rejects it; groupfilter accepts the same selector.
  - X32 is a proven real defect: "ReplaceValues",false drops
    VariableUnits and VariableDescriptions although replace
    mode keeps them and Description/DimensionNames/RowNames
    survive the append.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def col(src):  # غلام: ستون عددی به صورت فهرست پایتون
    return [row[0] for row in run(src).tolist()]


T = ("t=table([1;1;2;2],[10;20;30;50],"
     "'VariableNames',{'g','v'});")


class TestGrouptransformGreen1465(unittest.TestCase):
    def test_named_methods_and_handle(self):
        # غلام: روش‌های نام‌دار و دستگیره سبزند
        self.assertEqual(
            col(T + "u=grouptransform(t,'g','meancenter');y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])
        self.assertEqual(
            col(T + "u=grouptransform(t,'g','rescale');y=u.v;"),
            [0.0, 1.0, 0.0, 1.0])
        self.assertEqual(
            col(T + "u=grouptransform(t,'g',@mean);y=u.v;"),
            [15.0, 15.0, 40.0, 40.0])
        self.assertEqual(
            col("t=table([1;1;1;2;2;2],[10;NaN;30;40;NaN;80],"
                "'VariableNames',{'g','v'});"
                "u=grouptransform(t,'g','linearfill');y=u.v;"),
            [10.0, 20.0, 30.0, 40.0, 60.0, 80.0])

    def test_selectors_and_replace_values(self):
        # غلام: گزیننده‌ها و ReplaceValues نادرست سبزند
        self.assertEqual(
            col(T + "u=grouptransform(t,[true false],"
                "'meancenter');y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])
        self.assertEqual(
            run(T + "u=grouptransform(t,'g','meancenter','v',"
                "'ReplaceValues',false);"
                "y=u.Properties.VariableNames;").data[0],
            ["g", "v", "meancenter_v"])
        self.assertEqual(
            col(T + "u=grouptransform(t,'g','meancenter','v',"
                "'ReplaceValues',false);y=u.meancenter_v;"),
            [-5.0, 5.0, -10.0, 10.0])

    def test_array_bins_and_timetable(self):
        # غلام: بازه‌بندی آرایه‌ای و timetable سبزند
        self.assertEqual(
            col("y=grouptransform([10;20;30;40],[1;2;3;10],"
                "[0 5 15],'meancenter');"),
            [-10.0, 0.0, 10.0, 0.0])
        self.assertEqual(
            col("[b,bg]=grouptransform([10;30;20;40],"
                "datetime(2017,[3;3;4;4],[4;2;10;14]),'month',"
                "'meancenter');y=b;"),
            [-10.0, 10.0, -10.0, 10.0])
        self.assertEqual(
            run("tt=timetable(seconds([1;2;3;4]),[1;1;2;2],"
                "[10;20;30;50],'VariableNames',{'g','v'});"
                "u=grouptransform(tt,'g','meancenter');"
                "y=class(u);"),
            "timetable")


class TestTableGroupbinsX30(unittest.TestCase):
    # غلام: هر تست یک سطح X30 است تا اصلاح جزئی دیده شود
    def test_numeric_edges_and_count(self):
        self.assertEqual(
            col("t=table([1;2;3;10],[10;20;30;40],"
                "'VariableNames',{'v','w'});"
                "u=grouptransform(t,'v',[0 5 15],"
                "'meancenter');y=u.w;"),
            [-10.0, 0.0, 10.0, 0.0])
        self.assertEqual(
            col(T + "u=grouptransform(t,'g','none',"
                "'meancenter');y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])

    def test_month_binning_appends_bin_variable(self):
        self.assertEqual(
            col("t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
                "[10;30;20;40],'VariableNames',{'d','p'});"
                "u=grouptransform(t,'d','month','meancenter');"
                "y=u.p;"),
            [-10.0, 10.0, -10.0, 10.0])
        self.assertEqual(
            run("t=table(datetime(2017,3,[4;2;15;10]),"
                "[10;20;30;40],'VariableNames',"
                "{'timeStamps','profit'});"
                "u=grouptransform(t,'timeStamps','dayname',"
                "'norm');y=u.Properties.VariableNames;").data[0],
            ["timeStamps", "profit", "dayname_timeStamps"])

    def test_duration_width_and_timetable_bins(self):
        self.assertEqual(
            col("t=table(duration([1;2;25;26],0,0),"
                "[10;20;30;50],'VariableNames',{'d','v'});"
                "u=grouptransform(t,'d',hours(24),"
                "'meancenter');y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])
        self.assertEqual(
            col("tt=timetable(seconds([1;2;3;4]),[1;2;3;10],"
                "[10;20;30;40],'VariableNames',{'g','v'});"
                "u=grouptransform(tt,'g',[0 5 15],"
                "'meancenter');y=u.v;"),
            [-10.0, 0.0, 10.0, 0.0])


class TestHandleSelectorX31(unittest.TestCase):
    # غلام: هر تست یک سطح X31 است تا اصلاح جزئی دیده شود
    def test_handle_groupvars(self):
        self.assertEqual(
            col('t=table(["a";"a";"b";"b"],[10;20;30;50],'
                "'VariableNames',{'g','v'});"
                "u=grouptransform(t,@isstring,'meancenter');"
                "y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])

    def test_handle_datavars(self):
        self.assertEqual(
            col(T + "u=grouptransform(t,'g','meancenter',"
                "@isnumeric);y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])


class TestAppendPropertiesX32(unittest.TestCase):
    # غلام: هر تست یک سطح X32 است تا اصلاح جزئی دیده شود
    def test_append_keeps_variable_units(self):
        self.assertEqual(
            run(T + "t.Properties.VariableUnits={'','m'};"
                "u=grouptransform(t,'g','meancenter','v',"
                "'ReplaceValues',false);"
                "y=u.Properties.VariableUnits{2};"),
            "m")

    def test_append_keeps_variable_descriptions(self):
        self.assertEqual(
            run(T + "t.Properties.VariableDescriptions="
                "{'grp','val'};"
                "u=grouptransform(t,'g','meancenter','v',"
                "'ReplaceValues',false);"
                "y=u.Properties.VariableDescriptions{2};"),
            "val")


if __name__ == "__main__":
    unittest.main()
