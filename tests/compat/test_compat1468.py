#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1468: groupsummary/groupcounts time bins.

Before (26-case probe): 5 correct, 21 defective -- array-form
time units, datetime edges, duration/calendarDuration widths,
decade/dayname/hourofday, no-method, 'all', handle method,
index groupvars, IncludedEdge, mixed cell schemes and the
timetable no-method form all errored; the table bin variable
was named after the grouping variable instead of
<unit>_<var>, NaT was dropped by default (documented default
IncludeMissingGroups=true) and IncludeEmptyGroups filled no
empty month/year.  The basic table form only worked through
the ext_compat1290 call_named intercept, now removed; the
semantics live in ext_compat189/241.  Reference values are
hand-computed from the MathWorks groupsummary page (bin
variable <unit>_<var>, e.g. monthofyear_Time in the
documented example; IncludedEdge applies to all binning
methods; duration units are second/minute/hour/day/year).
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


T_DAY = ("D=datetime(2024,1,[1;1;2;2],10,0,0); "
         "T=table(D,[10;20;30;40],'VariableNames',{'D','V'}); ")


class TableTimeBins(unittest.TestCase):
    def test_day_name_and_values(self):
        e = env(T_DAY + "G=groupsummary(T,'D','day','mean','V');"
                " n=G.Properties.VariableNames; m=G.mean_V;"
                " c=G.GroupCount; d=day(G.day_D);")
        self.assertEqual(list(e["n"].data[0]),
                         ["day_D", "GroupCount", "mean_V"])
        np.testing.assert_allclose(arr(e, "m"), [[15], [35]])
        np.testing.assert_allclose(arr(e, "c"), [[2], [2]])
        np.testing.assert_allclose(arr(e, "d"), [[1], [2]])

    def test_hour_and_month(self):
        e = env("D=datetime(2024,1,1,[10;10;11;11],30,0);"
                "T=table(D,[10;20;30;40],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','hour','sum','V');"
                "m=G.sum_V; h=hour(G.hour_D);")
        np.testing.assert_allclose(arr(e, "m"), [[30], [70]])
        np.testing.assert_allclose(arr(e, "h"), [[10], [11]])
        e = env("D=datetime(2024,[1;1;2;2],15);"
                "T=table(D,[10;20;30;40],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','month','mean','V');"
                "m=G.mean_V; mo=month(G.month_D);")
        np.testing.assert_allclose(arr(e, "m"), [[15], [35]])
        np.testing.assert_allclose(arr(e, "mo"), [[1], [2]])

    def test_no_method_and_all_and_handle(self):
        e = env(T_DAY + "G=groupsummary(T,'D','day');"
                "c=G.GroupCount;")
        np.testing.assert_allclose(arr(e, "c"), [[2], [2]])
        e = env(T_DAY + "G=groupsummary(T,'D','day','all','V');"
                "n=G.Properties.VariableNames;")
        self.assertEqual(len(e["n"].data[0]), 14)
        e = env(T_DAY + "G=groupsummary(T,'D','day',"
                "@(x) sum(x),'V'); m=G.fun1_V;")
        np.testing.assert_allclose(arr(e, "m"), [[30], [70]])

    def test_index_groupvar_and_mixed_cell(self):
        e = env(T_DAY + "G=groupsummary(T,1,'day','mean','V');"
                "m=G.mean_V;")
        np.testing.assert_allclose(arr(e, "m"), [[15], [35]])
        e = env("D=datetime(2024,1,[1;1;2;2],10,0,0);"
                "T=table(D,string({'a';'a';'b';'b'}),"
                "[10;20;30;40],"
                "'VariableNames',{'D','S','V'});"
                "G=groupsummary(T,{'D','S'},{'day','none'},"
                "'mean','V'); m=G.mean_V;"
                "n=G.Properties.VariableNames;")
        np.testing.assert_allclose(arr(e, "m"), [[15], [35]])
        self.assertEqual(list(e["n"].data[0])[:2],
                         ["day_D", "S"])

    def test_nat_missing_default_and_excluded(self):
        base = ("D=datetime(2024,1,[1;1;2]); D(2)=NaT;"
                "T=table(D,[10;20;30],"
                "'VariableNames',{'D','V'});")
        e = env(base + "G=groupsummary(T,'D','day','mean','V');"
                "m=G.mean_V; c=G.GroupCount;")
        # missing group last, included by default
        np.testing.assert_allclose(arr(e, "m"),
                                   [[10], [30], [20]])
        np.testing.assert_allclose(arr(e, "c"),
                                   [[1], [1], [1]])
        e = env(base + "G=groupsummary(T,'D','day','mean','V',"
                "'IncludeMissingGroups',false); m=G.mean_V;")
        np.testing.assert_allclose(arr(e, "m"), [[10], [30]])

    def test_empty_month_year_and_component(self):
        e = env("D=datetime(2024,[1;1;3;3],15);"
                "T=table(D,[10;20;30;40],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','month','mean','V',"
                "'IncludeEmptyGroups',true);"
                "m=G.mean_V; c=G.GroupCount;")
        np.testing.assert_allclose(arr(e, "c"), [[2], [0], [2]])
        self.assertTrue(np.isnan(arr(e, "m")[1, 0]))
        e = env("D=datetime([2022;2024],6,15);"
                "T=table(D,[10;30],'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','year','mean','V',"
                "'IncludeEmptyGroups',true); c=G.GroupCount;")
        np.testing.assert_allclose(arr(e, "c"), [[1], [0], [1]])
        e = env("D=datetime(2024,1,1,[10;11],0,0);"
                "T=table(D,[10;20],'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','hourofday','mean','V',"
                "'IncludeEmptyGroups',true); c=G.GroupCount;")
        self.assertEqual(arr(e, "c").shape, (24, 1))
        self.assertEqual(arr(e, "c").sum(), 2)

    def test_component_units(self):
        # 2024-01-01 is a Monday, 01-02 Tuesday, 01-08 Monday
        e = env("D=datetime(2024,1,[1;2;8]);"
                "T=table(D,[10;20;30],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','dayname','mean','V');"
                "m=G.mean_V; s=string(G.dayname_D);")
        np.testing.assert_allclose(arr(e, "m"), [[20], [20]])
        self.assertEqual([row[0] for row in e["s"].data],
                         ["Monday", "Tuesday"])
        e = env("D=datetime(2024,[2;5;5],15);"
                "T=table(D,[10;20;30],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','quarter','mean','V');"
                "m=G.mean_V;")
        np.testing.assert_allclose(arr(e, "m"), [[10], [25]])
        e = env("D=datetime([1995;2005;2005],6,15);"
                "T=table(D,[10;20;30],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','decade','mean','V');"
                "m=G.mean_V; y=year(G.decade_D);")
        np.testing.assert_allclose(arr(e, "m"), [[10], [25]])
        np.testing.assert_allclose(arr(e, "y"), [[1990], [2000]])

    def test_edges_width_caldur(self):
        e = env("D=datetime(2024,1,[1;2;3;4]);"
                "T=table(D,[10;20;30;40],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D',datetime(2024,1,[1;3;5]),"
                "'mean','V'); m=G.mean_V;"
                "n=G.Properties.VariableNames;")
        np.testing.assert_allclose(arr(e, "m"), [[15], [35]])
        self.assertEqual(e["n"].data[0][0], "disc_D")
        e = env("T=table(minutes([10;40;70;100]),[1;2;3;4],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D',hours(1),'sum','V');"
                "m=G.sum_V;")
        np.testing.assert_allclose(arr(e, "m"), [[3], [7]])
        e = env("D=datetime(2024,[1;2;3;4],15);"
                "T=table(D,[10;20;30;40],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D',calmonths(2),'mean','V');"
                "m=G.mean_V;")
        np.testing.assert_allclose(arr(e, "m"), [[15], [35]])

    def test_included_edge_right(self):
        # exact midnights belong to the bin ending there
        e = env("D=datetime(2024,1,[1;2;3]);"
                "T=table(D,[10;20;30],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','day','mean','V',"
                "'IncludedEdge','right');"
                "m=G.mean_V; d=day(G.day_D);")
        np.testing.assert_allclose(arr(e, "m"),
                                   [[10], [20], [30]])
        np.testing.assert_allclose(arr(e, "d"),
                                   [[1], [2], [3]])
        e = env("D=datetime(2024,1,[1;2;3]);"
                "T=table(D,[10;20;30],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D',datetime(2024,1,[1;2;3]),"
                "'mean','V','IncludedEdge','right');"
                "m=G.mean_V;")
        # first bin [Jan1, Jan2] closed both ends
        np.testing.assert_allclose(arr(e, "m"), [[15], [30]])

    def test_duration_bins_and_bad_units(self):
        e = env("T=table(minutes([10;40;70;100]),[1;2;3;4],"
                "'VariableNames',{'D','V'});"
                "G=groupsummary(T,'D','hour','sum','V');"
                "m=G.sum_V; h=hours(G.hour_D);")
        np.testing.assert_allclose(arr(e, "m"), [[3], [7]])
        np.testing.assert_allclose(arr(e, "h"), [[0], [1]])
        for unit in ("week", "month", "dayname"):
            with self.assertRaises(EvalError):
                env("T=table(minutes([10;40]),[1;2],"
                    "'VariableNames',{'D','V'});"
                    f"G=groupsummary(T,'D','{unit}','sum','V');")

    def test_datetime_datavar(self):
        e = env("D=datetime(2024,1,[1;1;2],10,0,0);"
                "E=datetime(2024,2,[1;3;5]);"
                "T=table(D,E,'VariableNames',{'D','E'});"
                "G=groupsummary(T,'D','day','mean','E');"
                "c=class(G.mean_E); d=day(G.mean_E);")
        self.assertEqual(e["c"], "datetime")
        np.testing.assert_allclose(arr(e, "d"), [[2], [5]])
        with self.assertRaises(EvalError):
            env("D=datetime(2024,1,[1;1;2],10,0,0);"
                "E=datetime(2024,2,[1;3;5]);"
                "T=table(D,E,'VariableNames',{'D','E'});"
                "G=groupsummary(T,'D','day','sum','E');")


class TimetableAndArray(unittest.TestCase):
    def test_timetable_hour_returns_table(self):
        e = env("TT=timetable(datetime(2024,1,1,[10;10;11],"
                "30,0),[10;20;30],'VariableNames',{'V'});"
                "G=groupsummary(TT,'Time','hour','mean','V');"
                "m=G.mean_V; h=hour(G.hour_Time);"
                "t=istimetable(G);")
        np.testing.assert_allclose(arr(e, "m"), [[15], [30]])
        np.testing.assert_allclose(arr(e, "h"), [[10], [11]])
        np.testing.assert_allclose(arr(e, "t"), [[0]])

    def test_timetable_no_method_and_empty(self):
        e = env("TT=timetable(datetime(2024,1,[1;1;3],10,0,0),"
                "[10;20;30],'VariableNames',{'V'});"
                "G=groupsummary(TT,'Time','day','mean','V',"
                "'IncludeEmptyGroups',true);"
                "m=G.mean_V; c=G.GroupCount;")
        np.testing.assert_allclose(arr(e, "c"), [[2], [0], [1]])
        e = env("TT=timetable(datetime(2024,1,1,[10;10;11],"
                "30,0),[10;20;30],'VariableNames',{'V'});"
                "G=groupsummary(TT,'Time','hour');"
                "c=G.GroupCount;")
        np.testing.assert_allclose(arr(e, "c"), [[2], [1]])

    def test_array_forms(self):
        e = env("[B,BG,BC]=groupsummary([10;20;30;40],"
                "datetime(2024,[1;1;2;2],15),'month','mean');"
                "mo=month(BG);")
        np.testing.assert_allclose(arr(e, "B"), [[15], [35]])
        np.testing.assert_allclose(arr(e, "BC"), [[2], [2]])
        np.testing.assert_allclose(arr(e, "mo"), [[1], [2]])
        e = env("[B,BG,BC]=groupsummary([10;20;30;40],"
                "minutes([10;40;70;100]),'hour','sum');"
                "h=hours(BG);")
        np.testing.assert_allclose(arr(e, "B"), [[30], [70]])
        np.testing.assert_allclose(arr(e, "h"), [[0], [1]])
        e = env("[B,BG,BC]=groupsummary([10;20;30;40],"
                "datetime(2024,1,[1;2;3;4]),"
                "datetime(2024,1,[1;3;5]),'mean');")
        np.testing.assert_allclose(arr(e, "B"), [[15], [35]])


class GroupcountsTimeBins(unittest.TestCase):
    def test_table_name_and_duration_minute(self):
        e = env(T_DAY + "G=groupcounts(T,'D','day');"
                "n=G.Properties.VariableNames; c=G.GroupCount;"
                "p=G.Percent;")
        self.assertEqual(list(e["n"].data[0]),
                         ["day_D", "GroupCount", "Percent"])
        np.testing.assert_allclose(arr(e, "c"), [[2], [2]])
        np.testing.assert_allclose(arr(e, "p"), [[50], [50]])
        e = env("T=table(seconds([0;30;70;130]),[1;2;3;4],"
                "'VariableNames',{'D','V'});"
                "G=groupcounts(T,'D','minute'); c=G.GroupCount;")
        np.testing.assert_allclose(arr(e, "c"), [[2], [1], [1]])

    def test_timetable_and_empty_month(self):
        e = env("TT=timetable(datetime(2024,1,1,[10;10;11],"
                "30,0),[10;20;30],'VariableNames',{'V'});"
                "G=groupcounts(TT,'Time','hour');"
                "c=G.GroupCount; h=hour(G.hour_Time);")
        np.testing.assert_allclose(arr(e, "c"), [[2], [1]])
        np.testing.assert_allclose(arr(e, "h"), [[10], [11]])
        e = env("D=datetime(2024,[1;3],15);"
                "T=table(D,[10;30],'VariableNames',{'D','V'});"
                "G=groupcounts(T,'D','month',"
                "'IncludeEmptyGroups',true); c=G.GroupCount;")
        np.testing.assert_allclose(arr(e, "c"), [[1], [0], [1]])


if __name__ == "__main__":
    unittest.main()
