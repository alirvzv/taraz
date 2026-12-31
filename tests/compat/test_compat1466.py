#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1466: grouptransform table groupbins (X30),
function-handle selectors (X31) and append-mode Properties
(X32), pinned as expected failures by fuzz1465 (276 cases:
X30 48/48, X31 24/24, X32 24/24 failing before).  Reference
values are hand-computed; the dayname/month bin variable names
are the MathWorks reference examples.  One fuzz1465 oracle
value was itself wrong (duration-width group mean 40, not 35)
and is corrected here and in the fuzz script.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def col(src):  # غلام: ستون عددی به صورت فهرست پایتون
    return [row[0] for row in run(src).tolist()]


T = ("t=table([1;1;2;2],[10;20;30;50],"
     "'VariableNames',{'g','v'});")


class TestTableGroupbins1466(unittest.TestCase):
    def test_edges_count_none_included_edge(self):
        # غلام: لبه و شمار و none و IncludedEdge راست
        self.assertEqual(
            col("t=table([1;2;3;10],[10;20;30;40],"
                "'VariableNames',{'v','w'});"
                "u=grouptransform(t,'v',[0 5 15],"
                "'meancenter');y=u.w;"),
            [-10.0, 0.0, 10.0, 0.0])
        self.assertEqual(
            col("t=table([1;2;3;10],[10;20;30;40],"
                "'VariableNames',{'v','w'});"
                "u=grouptransform(t,'v',2,'meancenter');y=u.w;"),
            [-10.0, 0.0, 10.0, 0.0])
        self.assertEqual(
            col(T + "u=grouptransform(t,'g','none',"
                "'meancenter');y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])
        self.assertEqual(
            col("t=table([0;5;10],[10;20;30],"
                "'VariableNames',{'v','w'});"
                "u=grouptransform(t,'v',[0 5 10],'meancenter',"
                "'IncludedEdge','right');y=u.w;"),
            [-5.0, 5.0, 0.0])

    def test_time_unit_bin_variable_appended(self):
        # غلام: متغیر بازهٔ واحد وقت با نام سند افزوده می‌شود
        self.assertEqual(
            run("t=table(datetime(2017,3,[4;2;15;10]),"
                "[10;20;30;40],'VariableNames',"
                "{'timeStamps','profit'});"
                "u=grouptransform(t,'timeStamps','dayname',"
                "'norm');y=u.Properties.VariableNames;").data[0],
            ["timeStamps", "profit", "dayname_timeStamps"])
        self.assertEqual(
            col("t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
                "[10;30;20;40],'VariableNames',{'d','p'});"
                "u=grouptransform(t,'d','month','meancenter');"
                "y=u.p;"),
            [-10.0, 10.0, -10.0, 10.0])
        self.assertEqual(
            col("t=table(datetime([2017;2017;2018;2018],1,1),"
                "[10;20;30;50],'VariableNames',{'d','v'});"
                "u=grouptransform(t,'d','year','rescale');"
                "y=u.v;"),
            [0.0, 1.0, 0.0, 1.0])

    def test_widths_edges_cell_and_timetable(self):
        # غلام: پهنای duration و calendarDuration و لبهٔ
        # datetime و سلول طرح‌ها و timetable
        self.assertEqual(
            col("t=table(duration([1;2;25;26],0,0),"
                "[10;20;30;50],'VariableNames',{'d','v'});"
                "u=grouptransform(t,'d',hours(24),"
                "'meancenter');y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])
        self.assertEqual(
            col("t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
                "[10;30;20;40],'VariableNames',{'d','p'});"
                "u=grouptransform(t,'d',calmonths(1),"
                "'meancenter');y=u.p;"),
            [-10.0, 10.0, -10.0, 10.0])
        self.assertEqual(
            col("t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
                "[10;30;20;40],'VariableNames',{'d','p'});"
                "u=grouptransform(t,'d',"
                "datetime(2017,[3;4;5],1),'meancenter');y=u.p;"),
            [-10.0, 10.0, -10.0, 10.0])
        self.assertEqual(
            col("t=table([1;2;3;10],[1;1;2;2],[10;20;30;40],"
                "'VariableNames',{'v','h','w'});"
                "u=grouptransform(t,{'v','h'},{[0 5 15],'none'},"
                "'meancenter');y=u.w;"),
            [-5.0, 5.0, 0.0, 0.0])
        self.assertEqual(
            col("tt=timetable(seconds([1;2;3;4]),[1;2;3;10],"
                "[10;20;30;40],'VariableNames',{'g','v'});"
                "u=grouptransform(tt,'g',[0 5 15],"
                "'meancenter');y=u.v;"),
            [-10.0, 0.0, 10.0, 0.0])

    def test_bins_with_datavars_and_replace_false(self):
        # غلام: بازه‌بندی همراه datavars و ReplaceValues نادرست
        self.assertEqual(
            col("t=table([1;2;3;10],[10;20;30;40],[1;2;3;4],"
                "'VariableNames',{'v','w','z'});"
                "u=grouptransform(t,'v',[0 5 15],'meancenter',"
                "'w');y=u.w;"),
            [-10.0, 0.0, 10.0, 0.0])
        self.assertEqual(
            col("t=table([1;2;3;10],[10;20;30;40],"
                "'VariableNames',{'v','w'});"
                "u=grouptransform(t,'v',[0 5 15],'meancenter',"
                "'w','ReplaceValues',false);y=u.meancenter_w;"),
            [-10.0, 0.0, 10.0, 0.0])


class TestHandleSelector1466(unittest.TestCase):
    def test_handle_groupvars_and_datavars(self):
        # غلام: دستگیره در هر دو گزیننده
        self.assertEqual(
            col('t=table(["a";"a";"b";"b"],[10;20;30;50],'
                "'VariableNames',{'g','v'});"
                "u=grouptransform(t,@isstring,'meancenter');"
                "y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])
        self.assertEqual(
            col(T + "u=grouptransform(t,'g','meancenter',"
                "@isnumeric);y=u.v;"),
            [-5.0, 5.0, -10.0, 10.0])



class TestAppendProperties1466(unittest.TestCase):
    def test_append_keeps_units_and_descriptions(self):
        # غلام: افزودن، واحد و توضیح موجود را نگه می‌دارد
        self.assertEqual(
            run(T + "t.Properties.VariableUnits={'','m'};"
                "u=grouptransform(t,'g','meancenter','v',"
                "'ReplaceValues',false);"
                "y=u.Properties.VariableUnits{2};"),
            "m")
        self.assertEqual(
            run(T + "t.Properties.VariableDescriptions="
                "{'grp','val'};"
                "u=grouptransform(t,'g','meancenter','v',"
                "'ReplaceValues',false);"
                "y=u.Properties.VariableDescriptions{2};"),
            "val")
        self.assertEqual(
            run(T + "t.Properties.VariableUnits={'','m'};"
                "u=grouptransform(t,'g','meancenter','v',"
                "'ReplaceValues',false);"
                "y=numel(u.Properties.VariableUnits);"),
            3.0)


if __name__ == "__main__":
    unittest.main()
