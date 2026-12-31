#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for groupfilter / table2timetable /
timetable2table / movevars / convertvars / splitvars /
mergevars / vartype / timerange / withtol
(Plan-2 step 213, Lane 1).

Reference values are the MathWorks documented examples /
semantics:
- groupfilter page examples: groupID/sample table,
  numel(x)>2 keeps group 1 only; min/max range keeps
  groups 1 and 3; daynum/temp largest-two-per-day via
  ismember(x,maxk(x,2)); Height/HealthStatus datavars
  examples (min>=60 keeps group 2, all Poor keeps
  group 1).  Method is applied to each nongrouping
  variable and all results must be true; a logical
  scalar keeps/drops the whole group, a logical vector
  keeps matching rows.
- table2timetable page: first datetime/duration
  variable becomes row times, remaining variables stay;
  'RowTimes' names the variable or gives the vector;
  row names become a variable; 'SampleRate'/'TimeStep'
  with 'StartTime' make regular row times.
- timetable2table page example: Time/Temp/Pressure/
  Precip 3x3 timetable -> 3x4 table with Time first;
  'ConvertRowTimes',false -> 3x3.
- movevars page: movevars(T1,'Region','Before','Cause'),
  movevars(T2,4,'After',1), several vars 'Before',1;
  no location moves vars to the end (since R2023a).
- convertvars page: Region/Cause cellstr -> categorical;
  vars as predicate handle (@isdatetime example) and
  dataType as function handle.
- splitvars page example: A/B/C/D table splits B and C
  into B_1..B_3, C_1, C_2; 'NewVariableNames' per
  split variable (cell of cell arrays for several).
- mergevars page example: A/B/C/D merge [2 3] -> A,Var2,D
  (default name VarN at merged position);
  'NewVariableName','BloodPressure'; 'MergeAsTable',true
  nests a table variable.
- vartype page example: LastName/Age/Height/Weight/
  BloodPressure, vartype('numeric') selects the four
  numeric variables, vartype('string') the string one.
  Taraz's interpreter cannot subscript with a vartype
  object yet (mr.py owns subscripting), so here vartype
  is witnessed as a variable selector argument, which
  the groupfilter/convertvars pages also document, and
  the subscript form must fail loudly, never silently.
- timerange/withtol pages: timetable row subscripts;
  at step 213 they rejected by name, step 237 made them
  real subscripts (guarded in test_compat237.py).
"""
import unittest

import numpy as np

from mr import EvalError, run_source
import mr  # step 361 pin update


def env(src):
    return run_source(src).env


def numcol(table, i):
    return np.asarray(table.cols[i], dtype=float).tolist()


class TestGroupfilter213(unittest.TestCase):
    def test_groupfilter_documented_numel_and_range(self):
        e = env("groupID = [1 1 1 2 2 3]';"
                "sample = [3 1 2 9 8 5]';"
                "T = table(groupID,sample);"
                "G = groupfilter(T,'groupID',"
                "@(x) numel(x) > 2);"
                "H = groupfilter(T,'groupID',"
                "@(x) min(x) > 0 && max(x) < 6);")
        self.assertEqual(e["G"].names, ["groupID", "sample"])
        self.assertEqual(numcol(e["G"], 1),
                         [[3.0], [1.0], [2.0]])
        self.assertEqual(numcol(e["H"], 0),
                         [[1.0], [1.0], [1.0], [3.0]])
        self.assertEqual(numcol(e["H"], 1),
                         [[3.0], [1.0], [2.0], [5.0]])

    def test_groupfilter_documented_largest_two(self):
        e = env("daynum = [1 1 1 1 2 2 2 2]';"
                "temp = [67 65 71 55 61 79 58 78]';"
                "T = table(daynum,temp);"
                "G = groupfilter(T,'daynum',"
                "@(x) ismember(x,maxk(x,2)));")
        self.assertEqual(numcol(e["G"], 0),
                         [[1.0], [1.0], [2.0], [2.0]])
        self.assertEqual(numcol(e["G"], 1),
                         [[67.0], [71.0], [79.0], [78.0]])

    def test_groupfilter_documented_datavars(self):
        e = env("groupID = [1 2 3 1 2 3 1 2 3]';"
                "Height = [62 61 59 66 70 72 57 67 71]';"
                "HealthStatus = categorical({'Poor';'Good';"
                "'Fair';'Poor';'Fair';'Excellent';'Poor';"
                "'Excellent';'Fair'});"
                "T = table(groupID,Height,HealthStatus);"
                "G1 = groupfilter(T,'groupID',"
                "@(x) min(x) >= 60,'Height');"
                "G2 = groupfilter(T,'groupID',"
                "@(x) all(x == 'Poor'),'HealthStatus');")
        self.assertEqual(numcol(e["G1"], 1),
                         [[61.0], [70.0], [67.0]])
        self.assertEqual(numcol(e["G2"], 1),
                         [[62.0], [66.0], [57.0]])

    def test_groupfilter_max_per_group_and_timetable(self):
        # documented description example: x == max(x)
        # keeps the maximum row of each group
        e = env("T = table([1;1;2;2],[10;30;20;40],"
                "'VariableNames',{'Trial','Height'});"
                "G = groupfilter(T,'Trial',"
                "@(x) x == max(x),'Height');"
                "TT = timetable(hours([1;2;3;4]),"
                "[1;1;2;2],[10;30;20;40],'VariableNames',"
                "{'Trial','Height'});"
                "H = groupfilter(TT,'Trial',"
                "@(x) numel(x) > 1,'Height');")
        self.assertEqual(numcol(e["G"], 1), [[30.0], [40.0]])
        self.assertTrue(e["H"].is_timetable)
        self.assertEqual(e["H"].height, 4)

    def test_groupfilter_array_form(self):
        e = env("[B,BG] = groupfilter([10;20;30;40],"
                "[1;1;2;2],@(x) x == max(x));")
        self.assertTrue(np.allclose(e["B"], [[20], [40]]))
        self.assertTrue(np.allclose(e["BG"], [[1], [2]]))

    def test_groupfilter_errors(self):
        # غلام (گام ۱۴۶۴، X27): بازه‌بندی 'month' روی
        # datetime دیگر خطا نیست؛ هر دو سطر یک ماه‌اند و
        # بیشینهٔ V می‌ماند
        e = env("T = table(datetime(2017,3,[4;2]),[1;2],"
                "'VariableNames',{'D','V'});"
                "G = groupfilter(T,'D','month',"
                "@(x) x == max(x));")
        self.assertEqual(numcol(e["G"], 1), [[2.0]])
        with self.assertRaises(EvalError):  # not a handle
            env("T = table([1;1],[2;3]);"
                "G = groupfilter(T,1,'mean');")
        with self.assertRaises(EvalError):  # bad output size
            env("T = table([1;1;2],[2;3;4],"
                "'VariableNames',{'G','V'});"
                "H = groupfilter(T,'G',"
                "@(x) [true;true;true],'V');")
        with self.assertRaises(EvalError):  # unknown var
            env("T = table([1;1],[2;3]);"
                "G = groupfilter(T,'Nope',@(x) true);")


class TestTableTimetable213(unittest.TestCase):
    def test_timetable2table_documented(self):
        e = env("Time = datetime({'2015-12-18';"
                "'2015-12-19';'2015-12-20'});"
                "Temp = [37.3;39.1;42.3];"
                "Pressure = [29.4;29.6;30.0];"
                "Precip = [0.1;0.9;0.0];"
                "TT = timetable(Time,Temp,Pressure,Precip);"
                "T = timetable2table(TT);"
                "U = timetable2table(TT,"
                "'ConvertRowTimes',false);")
        self.assertFalse(e["T"].is_timetable)
        self.assertEqual(e["T"].names,
                         ["Time", "Temp", "Pressure",
                          "Precip"])
        self.assertEqual(numcol(e["T"], 1),
                         [[37.3], [39.1], [42.3]])
        self.assertEqual(e["U"].names,
                         ["Temp", "Pressure", "Precip"])

    def test_table2timetable_first_time_variable(self):
        e = env("T = table([10;20],"
                "datetime(2020,1,[2;1]),[1;2],"
                "'VariableNames',{'V','When','W'});"
                "TT = table2timetable(T);")
        self.assertTrue(e["TT"].is_timetable)
        self.assertEqual(e["TT"].names, ["V", "W"])
        self.assertEqual(e["TT"].time_name, "When")
        # order is preserved, not sorted (documented
        # numeric-time example keeps 16,5,9,4 order)
        self.assertEqual(numcol(e["TT"], 0),
                         [[10.0], [20.0]])

    def test_table2timetable_rowtimes_name_and_vector(self):
        e = env("T = table(hours([2;1]),[10;20],"
                "'VariableNames',{'H','V'});"
                "A = table2timetable(T,'RowTimes','H');"
                "B = table2timetable(T,'RowTimes',"
                "hours([3;4]));")
        self.assertEqual(e["A"].names, ["V"])
        self.assertEqual(e["A"].time_name, "H")
        self.assertEqual([r[0] for r in e["A"].rowtimes.data],
                         [2 / 24, 1 / 24])
        self.assertEqual(e["B"].names, ["H", "V"])
        self.assertEqual([r[0] for r in e["B"].rowtimes.data],
                         [3 / 24, 4 / 24])

    def test_table2timetable_rownames_and_regular(self):
        e = env("T = table(datetime(2020,1,[1;2]),[10;20],"
                "'VariableNames',{'When','V'},"
                "'RowNames',{'r1','r2'});"
                "TT = table2timetable(T);"
                "U = table([10;20;30],'VariableNames',{'V'});"
                "A = table2timetable(U,'SampleRate',2);"
                "B = table2timetable(U,'TimeStep',hours(1),"
                "'StartTime',datetime(2020,1,1));")
        self.assertEqual(e["TT"].names, ["V", "Row"])
        self.assertEqual(e["TT"].cols[1].data,
                         [["r1"], ["r2"]])
        self.assertEqual([r[0] for r in e["A"].rowtimes.data],
                         [0.0, 0.5 / 86400, 1 / 86400])
        self.assertAlmostEqual(e["B"].rowtimes.data[1][0]
                               - e["B"].rowtimes.data[0][0],
                               1 / 24, places=9)

    def test_table_timetable_errors(self):
        with self.assertRaises(EvalError):  # no time var
            env("TT = table2timetable(table([1;2]));")
        with self.assertRaises(EvalError):  # not timetable
            env("T = timetable2table(table([1;2]));")
        with self.assertRaises(EvalError):  # wrong length
            env("T = table([1;2;3]);"
                "TT = table2timetable(T,'RowTimes',"
                "hours([1;2]));")
        with self.assertRaises(EvalError):  # unknown option
            env("TT = timetable(hours([1;2]),[3;4]);"
                "T = timetable2table(TT,'Bogus',1);")


class TestMovevars213(unittest.TestCase):
    def test_movevars_documented(self):
        e = env("T1 = table([1;2],[3;4],[5;6],[7;8],"
                "[9;10],[11;12],'VariableNames',"
                "{'Region','OutageTime','Loss','Customers',"
                "'RestorationTime','Cause'});"
                "T2 = movevars(T1,'Region','Before','Cause');"
                "T3 = movevars(T2,4,'After',1);"
                "T4 = movevars(T1,{'Loss','Customers',"
                "'Cause'},'Before',1);"
                "T5 = movevars(T1,'Region');")
        self.assertEqual(
            e["T2"].names,
            ["OutageTime", "Loss", "Customers",
             "RestorationTime", "Region", "Cause"])
        self.assertEqual(
            e["T3"].names,
            ["OutageTime", "RestorationTime", "Loss",
             "Customers", "Region", "Cause"])
        self.assertEqual(
            e["T4"].names,
            ["Loss", "Customers", "Cause", "Region",
             "OutageTime", "RestorationTime"])
        self.assertEqual(e["T5"].names[-1], "Region")
        self.assertEqual(numcol(e["T2"], 4), [[1.0], [2.0]])

    def test_movevars_timetable_and_errors(self):
        e = env("TT = timetable(hours([1;2]),[1;2],[3;4],"
                "'VariableNames',{'A','B'});"
                "U = movevars(TT,'A','After','B');")
        self.assertTrue(e["U"].is_timetable)
        self.assertEqual(e["U"].names, ["B", "A"])
        with self.assertRaises(EvalError):  # both locations
            env("T = table([1],[2]);"
                "U = movevars(T,1,'Before',2,'After',2);")
        with self.assertRaises(EvalError):  # unknown var
            env("T = table([1],[2]);"
                "U = movevars(T,'Nope','Before',1);")
        with self.assertRaises(EvalError):  # location in vars
            env("T = table([1],[2],[3]);"
                "U = movevars(T,[1 2],'Before',2);")


class TestConvertvars213(unittest.TestCase):
    def test_convertvars_documented_categorical(self):
        e = env("T1 = table({'SouthWest';'SouthEast'},"
                "[458.98;530.14],{'winter storm';"
                "'winter storm'},'VariableNames',"
                "{'Region','Loss','Cause'});"
                "T2 = convertvars(T1,{'Region','Cause'},"
                "'categorical');")
        self.assertTrue(issubclass(type(e["T2"].cols[0]),
                                   mr.CategoricalArray))  # step 361: ProtectedCat subclass
        self.assertEqual(e["T2"].cols[0].cats,
                         ("SouthEast", "SouthWest"))
        self.assertEqual([r[0] for r in e["T2"].cols[0].data],
                         ["SouthWest", "SouthEast"])
        self.assertEqual(numcol(e["T2"], 1),
                         [[458.98], [530.14]])

    def test_convertvars_types(self):
        e = env("T = table({'1';'2'},[1;0],"
                "categorical({'a';'b'}),{'x';'y'},"
                "'VariableNames',{'A','B','C','D'});"
                "U = convertvars(T,'A','double');"
                "V = convertvars(T,'B','logical');"
                "W = convertvars(T,'C','string');"
                "X = convertvars(T,'D','string');"
                "Y = convertvars(T,{'A','D'},'cellstr');")
        self.assertEqual(numcol(e["U"], 0), [[1.0], [2.0]])
        self.assertEqual(e["V"].cols[1].dtype, bool)
        self.assertEqual(e["V"].cols[1].tolist(),
                         [[True], [False]])
        self.assertEqual(e["W"].cols[2].data, [["a"], ["b"]])
        self.assertEqual(e["X"].cols[3].data, [["x"], ["y"]])
        self.assertEqual(e["Y"].cols[0].data, [["1"], ["2"]])

    def test_convertvars_predicate_and_handle(self):
        # documented: vars as @isdatetime predicate,
        # dataType as a function handle
        e = env("T = table(datetime(2020,1,[1;2]),[10;20],"
                "'VariableNames',{'When','V'});"
                "U = convertvars(T,@isdatetime,"
                "@(x) x + days(1));"
                "V = convertvars(T,'V',@(x) x * 2);")
        self.assertEqual(e["U"].cols[0].data[0][0],
                         e["T"].cols[0].data[0][0] + 1)
        self.assertEqual(numcol(e["V"], 1), [[20.0], [40.0]])

    def test_convertvars_datetime_and_errors(self):
        e = env("T = table({'2020-01-01';'2020-01-03'},"
                "'VariableNames',{'D'});"
                "U = convertvars(T,'D','datetime');")
        self.assertEqual(type(e["U"].cols[0]).__name__,
                         "DateTimeArray")
        self.assertEqual(e["U"].cols[0].data[1][0]
                         - e["U"].cols[0].data[0][0], 2.0)
        # Gholam: step 1452 (fuzz1449 X21) -- 'int32' is a
        # documented convertvars name and now converts; it
        # used to reject as unrepresented here.
        e = env("T = table([1;2]);"
                "U = convertvars(T,1,'int32');")
        self.assertEqual(e["U"].cols[0].dtype.name, "int32")
        with self.assertRaises(EvalError):  # unknown type
            env("T = table([1;2]);"
                "U = convertvars(T,1,'bogus');")
        with self.assertRaises(EvalError):  # bad conversion
            env("T = table(categorical({'a';'b'}),"
                "'VariableNames',{'A'});"
                "U = convertvars(T,'A','duration');")


class TestSplitMerge213(unittest.TestCase):
    def test_splitvars_documented(self):
        e = env("A = (1:3)';"
                "B = [5 11 12; 20 30 50; 0.1 3.4 5.9]';"
                "C = {'a','XX';'b','YY';'c','ZZ'};"
                "D = [128 256 512]';"
                "T1 = table(A,B,C,D);"
                "T2 = splitvars(T1);")
        self.assertEqual(e["T2"].names,
                         ["A", "B_1", "B_2", "B_3", "C_1",
                          "C_2", "D"])
        self.assertEqual(numcol(e["T2"], 1),
                         [[5.0], [11.0], [12.0]])
        self.assertEqual(numcol(e["T2"], 3),
                         [[0.1], [3.4], [5.9]])
        self.assertEqual(e["T2"].cols[5].data,
                         [["XX"], ["YY"], ["ZZ"]])

    def test_splitvars_new_names(self):
        e = env("T1 = table({'Smith';'Johnson'},"
                "[71 176;69 163],[124 93;109 77],"
                "'VariableNames',{'LastName','BMI_Data',"
                "'BloodPressure'});"
                "T2 = splitvars(T1,'BloodPressure',"
                "'NewVariableNames',"
                "{'Systolic','Diastolic'});"
                "T3 = splitvars(T1,{'BMI_Data',"
                "'BloodPressure'},'NewVariableNames',"
                "{{'Height','Weight'},"
                "{'Systolic','Diastolic'}});")
        self.assertEqual(e["T2"].names,
                         ["LastName", "BMI_Data", "Systolic",
                          "Diastolic"])
        self.assertEqual(numcol(e["T2"], 2),
                         [[124.0], [109.0]])
        self.assertEqual(e["T3"].names,
                         ["LastName", "Height", "Weight",
                          "Systolic", "Diastolic"])

    def test_mergevars_documented(self):
        e = env("A = [1:3]'; B = [5 11 12]';"
                "C = [3.14 2.72 1.37]';"
                "D = {'a';'b';'c'};"
                "T1 = table(A,B,C,D);"
                "T2 = mergevars(T1,[2 3]);"
                "T3 = mergevars(T1,{'B','C'},"
                "'NewVariableName','BloodPressure');")
        self.assertEqual(e["T2"].names, ["A", "Var2", "D"])
        self.assertEqual(numcol(e["T2"], 1),
                         [[5.0, 3.14], [11.0, 2.72],
                          [12.0, 1.37]])
        self.assertEqual(e["T3"].names,
                         ["A", "BloodPressure", "D"])

    def test_mergevars_as_table_rejected_and_roundtrip(self):
        # Gholam (step1464): 'MergeAsTable',true was
        # implemented in step1458 (X23), so the old
        # rejection expectation is stale; assert the
        # documented nested table variable instead.
        e0 = env("T1 = table({'a';'b'},[1;2],"
                 "datetime(2020,1,[1;2]),'VariableNames',"
                 "{'Cause','Loss','RestorationTime'});"
                 "T2 = mergevars(T1,{'Cause','Loss',"
                 "'RestorationTime'},'NewVariableName',"
                 "'LossData','MergeAsTable',true);")
        self.assertEqual(e0["T2"].names, ["LossData"])
        e = env("U = table([1;2],[3;4],[5;6],"
                "'VariableNames',{'A','B','C'});"
                "W = splitvars(mergevars(U,{'B','C'},"
                "'NewVariableName','BC'),'BC',"
                "'NewVariableNames',{'B','C'});")
        self.assertEqual(e["W"].names, ["A", "B", "C"])
        self.assertEqual(numcol(e["W"], 2), [[5.0], [6.0]])

    def test_split_merge_errors(self):
        with self.assertRaises(EvalError):  # mixed kinds
            env("T = table([1;2],{'a';'b'},"
                "'VariableNames',{'A','B'});"
                "U = mergevars(T,{'A','B'});")
        with self.assertRaises(EvalError):  # wrong name count
            env("T = table([1 2;3 4],'VariableNames',{'A'});"
                "U = splitvars(T,'A','NewVariableNames',"
                "{'Only'});")
        with self.assertRaises(EvalError):  # unknown var
            env("T = table([1;2]); U = splitvars(T,'Nope');")
        with self.assertRaises(EvalError):  # name clash
            env("T = table([1;2],[3;4],[5;6],"
                "'VariableNames',{'A','B','C'});"
                "U = mergevars(T,{'A','B'},"
                "'NewVariableName','C');")


class TestVartype213(unittest.TestCase):
    def test_vartype_documented_selector(self):
        # documented LastName/Age/Height/Weight/
        # BloodPressure table; numeric selects four,
        # string selects LastName (witnessed through
        # convertvars/movevars selectors, see docstring)
        e = env("LastName = {'Smith';'Johnson'};"
                "Age = [38;43]; Height = [71;69];"
                "Weight = [176;163];"
                "BloodPressure = [124 93;109 77];"
                "T = table(LastName,Age,Height,Weight,"
                "BloodPressure);"
                "U = convertvars(T,vartype('cellstr'),"
                "'categorical');"
                "V = movevars(T,vartype('numeric'),"
                "'Before',1);")
        self.assertTrue(issubclass(type(e["U"].cols[0]),
                                   mr.CategoricalArray))  # step 361: ProtectedCat subclass
        self.assertEqual(e["V"].names,
                         ["Age", "Height", "Weight",
                          "BloodPressure", "LastName"])

    def test_vartype_groupfilter_datavars(self):
        e = env("T = table([1;1;2],[10;30;20],{'a';'b';'c'},"
                "'VariableNames',{'G','V','S'});"
                "H = groupfilter(T,'G',@(x) x == max(x),"
                "vartype('numeric'));")
        # numeric datavars are G and V; both must pass:
        # G == max(G) per group is always true, V picks max
        self.assertEqual(numcol(e["H"], 1), [[30.0], [20.0]])

    def test_vartype_errors(self):
        with self.assertRaises(EvalError):  # unknown type
            env("S = vartype('bogus');")
        # subscript form: closed step 1098 (documented MATLAB);
        # numeric variable only, cellstr variable dropped
        e = env("T = table([1;2],{'a';'b'});"
                "U = T(:,vartype('numeric'));")
        self.assertEqual(numcol(e["U"], 0), [[1.0], [2.0]])


class TestTimerangeWithtol213(unittest.TestCase):
    # step 237 closed this gap: timerange/withtol are
    # real timetable row subscripts now (guarded in
    # test_compat237.py); construction alone must work
    def test_timerange_withtol_construct(self):
        e = env("S = timerange('2015-12-18 08:00:00',"
                "'2015-12-18 12:00:00');"
                "W = withtol(datetime(2015,12,18),"
                "seconds(5));")
        self.assertIn("S", e)
        self.assertIn("W", e)


if __name__ == "__main__":
    unittest.main(verbosity=2)
