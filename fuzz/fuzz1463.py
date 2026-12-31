#!/usr/bin/env python3
# Gholam: فازینگ هدفمند گام ۱۴۶۳ — سطح جدول مجاور groupfilter
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))))
"""Step 1463 targeted fuzz (Lane 4): groupfilter, the group
filtering surface adjacent to groupsummary.  Why this surface:
sortrows, groupsummary, pivot and timetable retime/synchronize
were already pinned in the deep table passes of steps
1094/1126/1286 (grep this run), as were stack/unstack, the
joins and addvars/removevars; groupfilter only ever appeared
in an exist() list in fuzz1126 and has no guard test and no
note.  No fixes; mr.py and ext untouched, nothing committed
by this lane.

Documented wants (MathWorks groupfilter reference read this
run): G = groupfilter(T,groupvars,method) returns the rows of
table/timetable T satisfying the group-wise condition; method
is a function handle applied to each nongrouping variable (or
to the datavars variables), returning a logical scalar (whole
group in or out) or a logical column vector per group member;
with several variables every returned value for a row must be
true.  groupvars/datavars may be a name, string array, cell
array of names, pattern, index number(s), a logical vector
(trailing false may be omitted), a function handle such as
@isnumeric, or a vartype subscript.  groupbins may bin the
grouping variables first: bin edges, number of bins, "none",
a duration/calendarDuration width, or a time-unit name such
as "month"/"year"/"dayname" for datetime grouping variables
(the reference example bins SaleDate by "year" and timeStamps
by "month" and appends a month_timeStamps variable);
"IncludedEdge" is "left" or "right".  Array form
B = groupfilter(A,groupvars,method) filters rows of a vector
or matrix grouped by column vectors (matrix or cell array),
and [B,BG] also returns the grouping combinations for the
rows in B as a column vector or a cell array of column
vectors.  GNU Octave has no table type in core; the
differential below checks exist() on the binary present this
run and the oracle is the MathWorks documentation.

  E18  green documented surface (144): scalar and vector
       method results, groupvars/datavars by name/string/
       index/cell/string array/vartype/function handle,
       several nongrouping variables (AND), array form and
       BG, numeric binning and IncludedEdge, timetable and
       row names, grouping variable types, two grouping
       variables, order preservation, empty/all-pass results,
       datetime/duration/categorical data variables.
  X26  REAL DEFECT: a logical-vector groupvars or datavars
       (documented, trailing false omittable) is read as
       variable numbers and rejected; groupsummary accepts
       the same selector, so the loss is groupfilter-local.
  X27  REAL DEFECT: datetime/duration grouping variables are
       rejected outright ("not numeric"), with or without
       the documented time binning ("month", "year",
       "dayname", duration width, datetime edges), in table
       and array form; groupsummary bins by "month" fine.
  X28  REAL DEFECT: table Properties are dropped --
       VariableUnits, VariableDescriptions, Description and
       DimensionNames come back empty/default although the
       output is rows of T; plain row indexing and sortrows
       preserve them in Taraz.
  X29  REAL DEFECT: [B,BG] with several numeric grouping
       vectors returns a numeric matrix, not the documented
       cell array of column vectors (mixed string+numeric
       already returns a cell array).
  O19  oracle-uncertain (36, counted, never pinned): missing
       grouping values (NaN/string/categorical), pattern
       groupvars/datavars, empty table, multi-argument
       method, row-vector method result, appended bin
       variable for numeric bins, error hypotheses, BG order
       for unsorted groups.
"""
import shutil
import subprocess
from collections import Counter

import mr

# غلام: تفاضلی Octave؛ هسته‌اش جدول ندارد، فقط exist چک می‌شود
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(exist('groupfilter'))", "0"),
    ("disp(exist('table'))", "0"),
    ("disp(exist('timetable'))", "0"),
]
if OCTAVE:
    ok = 0
    for expr, want in OCTAVE_CASES:
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                            "--eval", expr], cwd="/tmp",
                           capture_output=True, text=True, timeout=60)
        got = " ".join(r.stdout.split())
        ok += got == want
        print(f"octave {expr} got={got!r} want={want!r} "
              f"match={got == want}")
    print("octave differential %d/%d" % (ok, len(OCTAVE_CASES)))
else:
    print("octave: absent on this machine this run; "
          "MathWorks documented oracle used")

CASES = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()
TOTALS = Counter()


def norm(y):  # غلام: نرمال‌سازی خروجی برای مقایسه با want مستند
    if isinstance(y, mr.CellArray):
        return ("#cell", tuple(tuple(norm(v) for v in row)
                                for row in y.data))
    if isinstance(y, mr.StringArray):
        return ("#str", tuple(tuple(v for v in row)
                               for row in y.data))
    if hasattr(y, "tolist"):
        return tuple(tuple(float(v) for v in row)
                     for row in y.tolist())
    return y


def names(*ns):  # غلام: want نام‌ها به صورت سلول سطری
    return ("#cell", (tuple(ns),))


def col(*vs):  # غلام: want ستون عددی
    return tuple((float(v),) for v in vs)


def case(cls, label, src, want):  # غلام: یک مورد با want مستند
    global CASES
    CASES += 1
    TOTALS[cls] += 1
    if cls.startswith("E"):
        GREEN[cls] += 1
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        if want == "#error":
            return
        MISMATCHES.append((cls, label, src,
                           "ERROR: " + str(e)[:90], repr(want)[:90]))
        BY_CLS[cls] += 1
        return
    if want == "#error" or got != want:
        MISMATCHES.append((cls, label, src, repr(got)[:90],
                           repr(want)[:90]))
        BY_CLS[cls] += 1


# غلام: جدول پایهٔ سند: گروه‌های ۱ و ۲ و ۳ با نمونه‌های ۳ ۱ ۲ ۹ ۸ ۵
T = ("t=table([1;1;1;2;2;3],[3;1;2;9;8;5],"
     "'VariableNames',{'g','v'});")

# ---- E18 documented groupfilter surface (144, must stay green) ----
for i in range(144):
    kind, turn = i % 12, i // 12
    if kind == 0:  # غلام: روش اسکالر: کل گروه داخل یا بیرون
        src, want = [
            (T + "u=groupfilter(t,'g',@(x) numel(x)>2);y=u.v;",
             col(3, 1, 2)),
            (T + "u=groupfilter(t,'g',@(x) mean(x)>4);y=u.v;",
             col(9, 8, 5)),
            (T + "u=groupfilter(t,'g',@(x) min(x)>0 && "
             "max(x)<6);y=u.v;", col(3, 1, 2, 5)),
            (T + "u=groupfilter(t,'g',@(x) numel(x)>2);"
             "y=height(u);", col(3)),
        ][turn % 4]
        case("E18", f"scalar-method-{i}", src, want)
    elif kind == 1:  # غلام: روش برداری: عضوهای گروه جدا جدا
        src, want = [
            (T + "u=groupfilter(t,'g',@(x) x==max(x));y=u.v;",
             col(3, 9, 5)),
            (T + "u=groupfilter(t,'g',@(x) x==min(x));y=u.v;",
             col(1, 8, 5)),
            ("t=table([1;1;1;1;2;2;2;2],"
             "[67;65;71;55;61;79;58;78],"
             "'VariableNames',{'d','temp'});"
             "u=groupfilter(t,'d',@(x) ismember(x,maxk(x,2)));"
             "y=u.temp;", col(67, 71, 79, 78)),
            (T + "u=groupfilter(t,'g',@(x) x>median(x));y=u.v;",
             col(3, 9)),
        ][turn % 4]
        case("E18", f"vector-method-{i}", src, want)
    elif kind == 2:  # غلام: صورت‌های groupvars: نام و رشته و اندیس و سلول و گزیننده
        src, want = [
            (T + 'u=groupfilter(t,"g",@(x) numel(x)>2);y=u.v;',
             col(3, 1, 2)),
            (T + "u=groupfilter(t,1,@(x) numel(x)>2);y=u.v;",
             col(3, 1, 2)),
            (T + "u=groupfilter(t,{'g'},@(x) numel(x)>2);y=u.v;",
             col(3, 1, 2)),
            ('t=table(["a";"a";"b"],[10;20;30],'
             "'VariableNames',{'g','v'});"
             "u=groupfilter(t,vartype('string'),"
             "@(x) numel(x)>1);y=u.v;", col(10, 20)),
        ][turn % 4]
        case("E18", f"groupvars-forms-{i}", src, want)
    elif kind == 3:  # غلام: صورت‌های datavars و دستگیرهٔ تابع در groupvars
        src, want = [
            (T + "u=groupfilter(t,'g',@(x) x==max(x),'v');y=u.v;",
             col(3, 9, 5)),
            (T + "u=groupfilter(t,'g',@(x) x==max(x),2);y=u.v;",
             col(3, 9, 5)),
            (T + "u=groupfilter(t,'g',@(x) x==max(x),"
             "vartype('numeric'));y=u.v;", col(3, 9, 5)),
            ('t=table(["a";"a";"b"],[10;20;30],'
             "'VariableNames',{'g','v'});"
             "u=groupfilter(t,@isstring,@(x) numel(x)>1);y=u.v;",
             col(10, 20)),
        ][turn % 4]
        case("E18", f"datavars-forms-{i}", src, want)
    elif kind == 4:  # غلام: چند متغیر غیرگروهی یعنی AND و datavars زیرمجموعه
        base = ("t=table([1;1;2;2],[10;20;30;40],"
                "[1;100;2;200],'VariableNames',{'g','a','b'});")
        src, want = [
            (base + "u=groupfilter(t,'g',@(x) x==max(x));y=u.a;",
             col(20, 40)),
            (base + "u=groupfilter(t,'g',@(x) x==max(x),"
             "{'a','b'});y=u.b;", col(100, 200)),
            (base + "u=groupfilter(t,'g',@(x) x==max(x),'a');"
             "y=u.b;", col(100, 200)),
            (base + "u=groupfilter(t,'g',@(x) all(x>15),'a');"
             "y=u.a;", col(30, 40)),
        ][turn % 4]
        case("E18", f"multi-var-and-{i}", src, want)
    elif kind == 5:  # غلام: صورت آرایه‌ای و BG و ورودی ماتریسی
        src, want = [
            ("y=groupfilter([3;1;2;9;8;5],[1;1;1;2;2;3],"
             "@(x) numel(x)>2);", col(3, 1, 2)),
            ("[b,bg]=groupfilter([3;1;2;9;8;5],[1;1;1;2;2;3],"
             "@(x) x==max(x));y=bg;", col(1, 2, 3)),
            ("y=groupfilter([3 30;1 10;2 20;9 90],[1;1;1;2],"
             "@(x) numel(x)>2);",
             ((3.0, 30.0), (1.0, 10.0), (2.0, 20.0))),
            ('y=groupfilter([10;20;30;40],["a";"a";"b";"b"],'
             "@(x) x==max(x));", col(20, 40)),
        ][turn % 4]
        case("E18", f"array-form-{i}", src, want)
    elif kind == 6:  # غلام: بازه‌بندی عددی و IncludedEdge و none
        src, want = [
            ("t=table([1;2;3;4;5;6],[10;20;30;40;50;60],"
             "'VariableNames',{'v','w'});"
             "u=groupfilter(t,'v',[0 2.5 10],"
             "@(x) numel(x)>3);y=u.v;", col(3, 4, 5, 6)),
            ("t=table([0;2.5;5;7.5;10],[10;20;30;40;50],"
             "'VariableNames',{'v','w'});"
             "u=groupfilter(t,'v',[0 5 10],@(x) x==max(x));"
             "y=u.v;", col(2.5, 10)),
            ("t=table([0;2.5;5;7.5;10],[10;20;30;40;50],"
             "'VariableNames',{'v','w'});"
             "u=groupfilter(t,'v',[0 5 10],@(x) x==max(x),"
             "'IncludedEdge','right');y=u.v;", col(5, 10)),
            ("t=table([1;2;3;10],[10;20;30;40],"
             "'VariableNames',{'v','w'});"
             "u=groupfilter(t,'v',2,@(x) numel(x)>2);y=u.v;",
             col(1, 2, 3)),
        ][turn % 4]
        case("E18", f"numeric-bins-{i}", src, want)
    elif kind == 7:  # غلام: timetable و نام سطر و نام و اندازه و کلاس خروجی
        tt = ("tt=timetable(seconds([1;2;3;4]),[1;1;2;2],"
              "[10;20;30;40],'VariableNames',{'g','v'});")
        src, want = [
            (tt + "u=groupfilter(tt,'g',@(x) x==max(x));"
             "y=class(u);", "timetable"),
            (tt + "u=groupfilter(tt,'g',@(x) x==max(x));y=u.v;",
             col(20, 40)),
            ("t=table([1;1;2],[10;20;30],"
             "'VariableNames',{'g','v'},"
             "'RowNames',{'a','b','c'});"
             "u=groupfilter(t,'g',@(x) numel(x)>1);"
             "y=u.Properties.RowNames;",
             ("#cell", (("a",), ("b",)))),
            (T + "u=groupfilter(t,'g',@(x) numel(x)>2);"
             "y=u.Properties.VariableNames;", names("g", "v")),
        ][turn % 4]
        case("E18", f"timetable-shape-{i}", src, want)
    elif kind == 8:  # غلام: نوع‌های متغیر گروه‌بندی
        src, want = [
            ('t=table(["a";"b";"a";"b"],[10;20;30;40],'
             "'VariableNames',{'g','v'});"
             "u=groupfilter(t,'g',@(x) x==max(x));y=u.v;",
             col(30, 40)),
            ("t=table(categorical({'a';'b';'a';'b'}),"
             "[10;20;30;40],'VariableNames',{'g','v'});"
             "u=groupfilter(t,'g',@(x) x==max(x));y=u.v;",
             col(30, 40)),
            ("t=table({'a';'b';'a';'b'},[10;20;30;40],"
             "'VariableNames',{'g','v'});"
             "u=groupfilter(t,'g',@(x) x==max(x));y=u.v;",
             col(30, 40)),
            ("t=table([true;true;false;false],[10;20;30;40],"
             "'VariableNames',{'g','v'});"
             "u=groupfilter(t,'g',@(x) x==max(x));y=u.v;",
             col(20, 40)),
        ][turn % 4]
        case("E18", f"group-types-{i}", src, want)
    elif kind == 9:  # غلام: دو متغیر گروه‌بندی و حفظ ترتیب سطرها
        src, want = [
            ("t=table([1;1;1;2],[1;1;2;1],[10;20;30;40],"
             "'VariableNames',{'g','h','v'});"
             "u=groupfilter(t,{'g','h'},@(x) numel(x)>1);y=u.v;",
             col(10, 20)),
            ("t=table([1;1;1;2],[1;1;2;1],[10;20;30;40],"
             "'VariableNames',{'g','h','v'});"
             'u=groupfilter(t,["g" "h"],@(x) numel(x)>1);y=u.v;',
             col(10, 20)),
            ("t=table([2;1;2;1],[10;20;30;40],"
             "'VariableNames',{'g','v'});"
             "u=groupfilter(t,'g',@(x) x==max(x));y=u.v;",
             col(30, 40)),
            ("y=groupfilter([10;20;30;40],"
             "{[1;1;1;2],[1;1;2;1]},@(x) numel(x)>1);",
             col(10, 20)),
        ][turn % 4]
        case("E18", f"two-groups-order-{i}", src, want)
    elif kind == 10:  # غلام: نتیجهٔ تهی و همه‌عبور و گروه تک‌سطری
        src, want = [
            (T + "u=groupfilter(t,'g',@(x) false);y=size(u);",
             ((0.0, 2.0),)),
            (T + "u=groupfilter(t,'g',@(x) true);y=u.v;",
             col(3, 1, 2, 9, 8, 5)),
            ("t=table([1;2;3],[10;20;30],"
             "'VariableNames',{'g','v'});"
             "u=groupfilter(t,'g',@(x) x==max(x));y=u.v;",
             col(10, 20, 30)),
            ("t=table([1;2],int32([10;20]),"
             "'VariableNames',{'g','v'});"
             "u=groupfilter(t,'g',@(x) false);y=class(u.v);",
             "int32"),
        ][turn % 4]
        case("E18", f"empty-all-{i}", src, want)
    else:  # غلام: متغیر دادهٔ زمانی و دسته‌ای و چندستونی
        src, want = [
            ("t=table([1;1;2;2],datetime(2024,1,[1;3;2;4]),"
             "'VariableNames',{'g','d'});"
             "u=groupfilter(t,'g',@(x) x==max(x),'d');"
             "y=day(u.d);", col(3, 4)),
            ("t=table([1;1;2;2],duration([1;3;2;4],0,0),"
             "'VariableNames',{'g','d'});"
             "u=groupfilter(t,'g',@(x) x==max(x),'d');"
             "y=hours(u.d);", col(3, 4)),
            ("t=table([1;2;3;1;2;3],"
             "categorical({'Poor';'Good';'Fair';'Poor';"
             "'Fair';'Excellent'}),'VariableNames',{'g','s'});"
             "u=groupfilter(t,'g',@(x) all(x=='Poor'),'s');"
             "y=u.g;", col(1, 1)),
            ("t=table([1;1;2;2],[10 1;20 2;30 3;40 4],"
             "'VariableNames',{'g','v'});"
             "u=groupfilter(t,'g',"
             "@(x) x(:,1)==max(x(:,1)));y=u.v;",
             ((20.0, 2.0), (40.0, 4.0))),
        ][turn % 4]
        case("E18", f"data-types-{i}", src, want)

# ---- X26 REAL DEFECT: logical-vector selectors (36) ----
for i in range(36):
    kind, turn = i % 6, i // 6
    if kind == 0:  # غلام: groupvars منطقی دومتغیره
        case("X26", f"logical-groupvars-{i}",
             T + "u=groupfilter(t,[true false],"
             "@(x) numel(x)>2);y=u.v;", col(3, 1, 2))
    elif kind == 1:  # غلام: datavars منطقی دومتغیره
        case("X26", f"logical-datavars-{i}",
             T + "u=groupfilter(t,'g',@(x) x==max(x),"
             "[false true]);y=u.v;", col(3, 9, 5))
    elif kind == 2:  # غلام: منطقی سه‌متغیره و false پایانی حذف‌شده
        case("X26", f"logical-three-{i}",
             ["t=table([1;1;2],[10;20;30],[5;6;7],"
              "'VariableNames',{'g','v','w'});"
              "u=groupfilter(t,[true false false],"
              "@(x) numel(x)>1);y=u.v;",
              "t=table([1;1;2],[10;20;30],[5;6;7],"
              "'VariableNames',{'g','v','w'});"
              "u=groupfilter(t,[true false],"
              "@(x) numel(x)>1);y=u.v;"][turn % 2],
             col(10, 20))
    elif kind == 3:  # غلام: منطقی روی timetable
        case("X26", f"logical-timetable-{i}",
             ["tt=timetable(seconds([1;2;3]),[1;1;2],"
              "[10;20;30],'VariableNames',{'g','v'});"
              "u=groupfilter(tt,[true false],"
              "@(x) numel(x)>1);y=u.v;",
              "tt=timetable(seconds([1;2;3]),[1;1;2],"
              "[10;20;30],'VariableNames',{'g','v'});"
              "u=groupfilter(tt,'g',@(x) x==max(x),"
              "[false true]);y=u.v;"][turn % 2],
             [col(10, 20), col(20, 30)][turn % 2])
    elif kind == 4:  # غلام: منطقی همراه بازه‌بندی
        case("X26", f"logical-bins-{i}",
             "t=table([1;2;3;10],[10;20;30;40],"
             "'VariableNames',{'v','w'});"
             "u=groupfilter(t,[true false],[0 5 15],"
             "@(x) numel(x)>2);y=u.v;", col(1, 2, 3))
    else:  # غلام: هر دو گزیننده منطقی و روش برداری
        case("X26", f"logical-both-{i}",
             T + "u=groupfilter(t,[true false],"
             "@(x) x==max(x),[false true]);y=u.v;",
             col(3, 9, 5))

# ---- X27 REAL DEFECT: datetime/duration grouping (36) ----
for i in range(36):
    kind, turn = i % 6, i // 6
    if kind == 0:  # غلام: متغیر گروه‌بندی datetime بی‌بازه‌بندی
        case("X27", f"datetime-group-{i}",
             "t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
             "[10;30;20;40],'VariableNames',{'d','p'});"
             "u=groupfilter(t,'d',@(x) numel(x)>1);y=u.p;",
             col())  # غلام ۱۴۶۴: تاریخ‌ها یکتان، خروجی تهی
    elif kind == 1:  # غلام: متغیر گروه‌بندی duration بی‌بازه‌بندی
        case("X27", f"duration-group-{i}",
             "t=table(duration([1;1;2;2],0,0),[10;20;30;40],"
             "'VariableNames',{'d','v'});"
             "u=groupfilter(t,'d',@(x) numel(x)>1);y=u.v;",
             col(10, 20, 30, 40))
    elif kind == 2:  # غلام: بازه‌بندی ماه سند: بیشینهٔ هر ماه
        case("X27", f"month-bins-{i}",
             "t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
             "[10;30;20;40],'VariableNames',{'d','p'});"
             "u=groupfilter(t,'d','month',@(x) x==max(x));"
             "y=u.p;", col(30, 40))
    elif kind == 3:  # غلام: بازه‌بندی سال و نام روز
        case("X27", f"year-dayname-{i}",
             ["t=table(datetime([2017;2017;2018;2018],1,1),"
              "[10;20;30;40],'VariableNames',{'d','v'});"
              "u=groupfilter(t,'d','year',@(x) x==max(x));y=u.v;",
              "[b,bg]=groupfilter([10;20;30;40],"
              "datetime(2017,3,[4;2;15;10]),'dayname',"
              "@(x) x==max(x));y=b;"][turn % 2],
             [col(20, 40), col(10, 20, 30, 40)][turn % 2])
    elif kind == 4:  # غلام: پهنای duration و نام واحد زمان
        case("X27", f"duration-width-{i}",
             ["t=table(duration([1;2;25;26],0,0),"
              "[10;20;30;40],'VariableNames',{'d','v'});"
              "u=groupfilter(t,'d',hours(24),"
              "@(x) numel(x)>1);y=u.v;",
              "t=table(duration([1;2;25;26],0,0),"
              "[10;20;30;40],'VariableNames',{'d','v'});"
              "u=groupfilter(t,'d','day',"
              "@(x) numel(x)>1);y=u.v;"][turn % 2],
             col(10, 20, 30, 40))
    else:  # غلام: صورت آرایه‌ای زمانی و لبه‌های datetime
        case("X27", f"array-time-{i}",
             ["y=groupfilter([10;20;30;40],"
              "datetime(2024,1,[1;1;2;2]),@(x) x==max(x));",
              "y=groupfilter([10;20;30;40],"
              "duration([1;1;2;2],0,0),@(x) x==max(x));",
              "t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
              "[10;30;20;40],'VariableNames',{'d','p'});"
              "u=groupfilter(t,'d',datetime(2017,[3;4;5],1),"
              "@(x) x==max(x));y=u.p;"][turn % 3],
             [col(20, 40), col(20, 40), col(30, 40)][turn % 3])

# ---- X28 REAL DEFECT: table Properties dropped (24) ----
for i in range(24):
    kind, turn = i % 6, i // 6
    if kind == 0:  # غلام: VariableUnits باید بماند
        case("X28", f"units-{i}",
             T + "t.Properties.VariableUnits={'','m'};"
             "u=groupfilter(t,'g',@(x) numel(x)>2);"
             "y=u.Properties.VariableUnits;", names("", "m"))
    elif kind == 1:  # غلام: VariableDescriptions باید بماند
        case("X28", f"var-descriptions-{i}",
             T + "t.Properties.VariableDescriptions="
             "{'grp','val'};"
             "u=groupfilter(t,'g',@(x) numel(x)>2);"
             "y=u.Properties.VariableDescriptions;",
             names("grp", "val"))
    elif kind == 2:  # غلام: Description جدول باید بماند
        case("X28", f"description-{i}",
             T + "t.Properties.Description='hi';"
             "u=groupfilter(t,'g',@(x) numel(x)>2);"
             "y=u.Properties.Description;", "hi")
    elif kind == 3:  # غلام: DimensionNames باید بماند
        case("X28", f"dimension-names-{i}",
             T + "t.Properties.DimensionNames={'Obs','Vars'};"
             "u=groupfilter(t,'g',@(x) numel(x)>2);"
             "y=u.Properties.DimensionNames;",
             names("Obs", "Vars"))
    elif kind == 4:  # غلام: Properties روی timetable و بازه‌بندی
        case("X28", f"timetable-bins-props-{i}",
             ["tt=timetable(seconds([1;2;3]),[1;1;2],"
              "[10;20;30],'VariableNames',{'g','v'});"
              "tt.Properties.VariableUnits={'','m'};"
              "u=groupfilter(tt,'g',@(x) numel(x)>1);"
              "y=u.Properties.VariableUnits;",
              "t=table([1;2;3;10],[10;20;30;40],"
              "'VariableNames',{'v','w'});"
              "t.Properties.VariableUnits={'','m'};"
              "u=groupfilter(t,'v',[0 5 15],"
              "@(x) numel(x)>2);"
              "y=u.Properties.VariableUnits;"][turn % 2],
             names("", "m"))
    else:  # غلام: Properties با datavars و نتیجهٔ تهی هم می‌ماند
        case("X28", f"datavars-empty-props-{i}",
             [T + "t.Properties.Description='hi';"
              "u=groupfilter(t,'g',@(x) x==max(x),'v');"
              "y=u.Properties.Description;",
              T + "t.Properties.VariableUnits={'','m'};"
              "u=groupfilter(t,'g',@(x) false);"
              "y=u.Properties.VariableUnits;"][turn % 2],
             ["hi", names("", "m")][turn % 2])

# ---- X29 REAL DEFECT: BG cell array for numeric groups (24) ----
for i in range(24):
    kind, turn = i % 4, i // 4
    if kind == 0:  # غلام: دو بردار گروه‌بندی عددی در سلول
        case("X29", f"bg-two-cell-{i}",
             "[b,bg]=groupfilter([10;20;30;40],"
             "{[1;1;1;2],[1;1;2;1]},@(x) numel(x)>1);"
             "y=class(bg);", "cell")
    elif kind == 1:  # غلام: ماتریس گروه‌بندی هم سلول می‌دهد
        case("X29", f"bg-matrix-{i}",
             "[b,bg]=groupfilter([10;20;30;40],"
             "[1 1;1 1;1 2;2 1],@(x) numel(x)>1);"
             "y=class(bg);", "cell")
    elif kind == 2:  # غلام: سه بردار گروه‌بندی عددی
        case("X29", f"bg-three-{i}",
             "[b,bg]=groupfilter([10;20;30;40],"
             "{[1;1;1;2],[1;1;2;1],[5;5;5;5]},"
             "@(x) numel(x)>1);y=class(bg);", "cell")
    else:  # غلام: محتوای سلول نخست BG همان ترکیب گروه است
        case("X29", f"bg-content-{i}",
             "[b,bg]=groupfilter([10;20;30;40],"
             "{[1;1;1;2],[1;1;2;1]},@(x) numel(x)>1);"
             "y=bg{1};", col(1, 1))

# ---- O19 oracle-uncertain (36, NOT defects, not pinned) ----
for i in range(36):
    kind, turn = i % 6, i // 6
    if kind == 0:  # غلام: مقدار گمشدهٔ گروه‌بندی
        case("O19", f"missing-group-{i}",
             ["t=table([1;1;NaN;NaN],[10;20;30;40],"
              "'VariableNames',{'g','v'});"
              "u=groupfilter(t,'g',@(x) numel(x)>1);y=u.v;",
              't=table(["a";"a";missing;missing],'
              "[10;20;30;40],'VariableNames',{'g','v'});"
              "u=groupfilter(t,'g',@(x) numel(x)>1);y=u.v;",
              "t=table(categorical({'a';'a';'';''}),"
              "[10;20;30;40],'VariableNames',{'g','v'});"
              "u=groupfilter(t,'g',@(x) numel(x)>1);y=u.v;"
              ][turn % 3], col(10, 20, 30, 40))
    elif kind == 1:  # غلام: pattern در groupvars و datavars
        case("O19", f"pattern-{i}",
             [T + "u=groupfilter(t,'g'+wildcardPattern,"
              "@(x) numel(x)>2);y=u.v;",
              T + "u=groupfilter(t,'g',@(x) x==max(x),"
              "'v'+wildcardPattern);y=u.v;"][turn % 2],
             [col(3, 1, 2), col(3, 9, 5)][turn % 2])
    elif kind == 2:  # غلام: جدول تهی و روش چندورودی
        case("O19", f"empty-multiarg-{i}",
             ["t=table('Size',[0 2],'VariableTypes',"
              "{'double','double'},'VariableNames',{'g','v'});"
              "u=groupfilter(t,'g',@(x) numel(x)>0);y=size(u);",
              "t=table([1;1;2;2],[10;20;30;40],[1;2;3;4],"
              "'VariableNames',{'g','a','b'});"
              "u=groupfilter(t,'g',@(x,y) x>y*5,{'a','b'});"
              "y=u.a;"][turn % 2],
             [((0.0, 2.0),), col(10, 20, 30, 40)][turn % 2])
    elif kind == 3:  # غلام: خروجی سطری روش
        case("O19", f"row-method-{i}",
             T + "u=groupfilter(t,'g',@(x) x'==max(x));y=u.v;",
             "#error")
    elif kind == 4:  # غلام: متغیر بازهٔ افزوده برای بازه‌بندی عددی
        case("O19", f"numeric-bin-var-{i}",
             "t=table([1;2;3;10],[10;20;30;40],"
             "'VariableNames',{'v','w'});"
             "u=groupfilter(t,'v',[0 5 15],@(x) numel(x)>0);"
             "y=width(u);", col(3))
    else:  # غلام: فرضیه‌های خطا و ترتیب BG نامرتب
        case("O19", f"errors-bg-order-{i}",
             [T + "u=groupfilter(t,'g',@(x) 1);y=height(u);",
              T + "u=groupfilter(t,'g',"
              "@(x) [true;false]);y=height(u);",
              "[b,bg]=groupfilter([10;20;30;40],[2;1;2;1],"
              "@(x) x==max(x));y=bg;"][turn % 3],
             ["#error", "#error", col(1, 2)][turn % 3])

print("cases=%d mismatches=%d" % (CASES, len(MISMATCHES)))
print("totals:", dict(sorted(TOTALS.items())))
print("green:", dict(sorted(GREEN.items())), "total",
      sum(GREEN.values()))
for cls in sorted(BY_CLS):
    print(cls, BY_CLS[cls], "of", TOTALS[cls])
seen = set()
for cls, label, src, got, want in MISMATCHES:
    key = (cls, label.rsplit("-", 1)[0])
    if key not in seen:
        seen.add(key)
        print(f"first {cls}/{key[1]}: {src} got={got} want={want}")

print("minimal repros (got vs documented want):")
for src, want in [
        ("t=table([1;1;1;2;2;3],[3;1;2;9;8;5],"
         "'VariableNames',{'g','v'});"
         "u=groupfilter(t,[true false],@(x) numel(x)>2);y=u.v;",
         "X26 documented logical groupvars keeps 3,1,2; "
         "Taraz errors"),
        ("t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
         "[10;30;20;40],'VariableNames',{'d','p'});"
         "u=groupfilter(t,'d','month',@(x) x==max(x));y=u.p;",
         "X27 documented month binning keeps 30,40; "
         "Taraz errors"),
        ("t=table([1;1;2],[10;20;30],"
         "'VariableNames',{'g','v'});"
         "t.Properties.VariableUnits={'','m'};"
         "u=groupfilter(t,'g',@(x) numel(x)>1);"
         "y=u.Properties.VariableUnits;",
         "X28 row subset keeps units {'','m'}; Taraz gives {}"),
        ("[b,bg]=groupfilter([10;20;30;40],"
         "{[1;1;1;2],[1;1;2;1]},@(x) numel(x)>1);"
         "y=class(bg);",
         "X29 documented BG is a cell array; Taraz gives "
         "'double'"),
        ("t=table([1;1;1;2;2;3],[3;1;2;9;8;5],"
         "'VariableNames',{'g','v'});"
         "u=groupsummary(t,[true false],'mean','v');"
         "y=u.mean_v;",
         "groupsummary accepts the logical selector: "
         "2, 8.5, 5")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
