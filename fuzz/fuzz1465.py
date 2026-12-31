#!/usr/bin/env python3
# Gholam: فازینگ هدفمند گام ۱۴۶۵ — عمق grouptransform
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))))
"""Step 1465 targeted fuzz (Lane 4): grouptransform depth, the
group transformation surface adjacent to groupfilter/
groupsummary.  Why this surface: grep this run over notes/fuzz,
tests/fuzz and fuzz/ showed grouptransform least pinned of the
candidates (2 notes / 5 mentions, vs groupcounts 7/15 and
summary/height/width/head/tail 10-23 notes each); it only ever
had a meancenter row in fuzz1286 and the step-361 method-name
pin in test_fuzz358.  No fixes; mr.py and ext untouched,
nothing committed by this lane.

Documented wants (MathWorks grouptransform reference read this
run): G = grouptransform(T,groupvars,method) replaces each
nongrouping variable of table/timetable T with its group-wise
transform; method is "zscore" (mean 0, std 1), "norm" (2-norm),
"meancenter" (mean 0), "rescale" ([0,1]), "meanfill" (fill
missing with group mean), "linearfill" (fill missing by linear
interpolation), or a function handle returning an array whose
first dimension is 1 (repeated) or the group size.  datavars
selects the variables to transform, others pass through.
groupvars/datavars may be a name, string array, cell array of
names, pattern, index number(s), a logical vector (trailing
false omittable), a function handle such as @isnumeric, or a
vartype subscript.  groupbins bins the grouping variables
first (edges, number of bins, "none", duration/calendarDuration
width, time-unit names such as "month"/"year"/"dayname") and
appends the bins to the output table as additional variables
(example: dayname_timeStamps, month_timeStamps);
"IncludedEdge" is "left"/"right" and needs groupbins.
"ReplaceValues" false appends transformed variables named
<method>_<var> (example linearfill_percentComplete) instead of
replacing.  Array form B = grouptransform(A,groupvars,method)
transforms column vectors grouped by column vectors (matrix or
cell array), and [B,BG] also returns the grouping combinations
for the rows in B.  GNU Octave has no table type in core; the
differential below checks exist() on the binary present this
run and the oracle is the MathWorks documentation.

  E19  green documented surface (144): all six methods and
       function handles (scalar repeat and per-row), NaN
       handling in methods, groupvars/datavars by name/string/
       index/cell/string array/logical/vartype, several
       nongrouping variables and datavars pass-through,
       ReplaceValues false naming and values (table, timetable
       and array), array form with BG (single, several and
       binned grouping vectors), array groupbins (edges,
       count, "none", "month", "dayname", duration width,
       IncludedEdge), timetable and row names and Properties
       on replace, grouping variable types (numeric, string,
       categorical, logical, datetime, duration), two grouping
       variables, order preservation, empty table, multi-column
       data variable, documented timetable linearfill example.
  X30  REAL DEFECT: table/timetable groupbins is rejected
       outright for every documented scheme (numeric edges,
       bin count, "none", "month"/"year"/"dayname", duration
       and calendarDuration width, datetime edges, cell of
       schemes, with datavars / ReplaceValues / IncludedEdge),
       although the array form bins fine and the reference
       examples bin table variables and append the bin
       variable (dayname_timeStamps).
  X31  REAL DEFECT: a function-handle groupvars or datavars
       (@isnumeric, @isstring; documented selector) is
       rejected; groupfilter accepts the same selector.
  X32  REAL DEFECT: "ReplaceValues",false drops the table's
       VariableUnits and VariableDescriptions (the existing
       variables' entries vanish), although replace mode keeps
       them and Description/DimensionNames/RowNames survive
       the append.
  O20  oracle-uncertain (36, counted, never pinned): missing
       grouping values, pattern selectors, linearfill
       endpoints (Taraz extrapolates), row-vector handle
       result, multi-argument handle, nongrouping non-numeric
       variable without datavars, duration data variable with
       a named method, datavars naming the grouping variable,
       integer data class, IncludedEdge without groupbins,
       error hypotheses.
"""
import shutil
import subprocess
from collections import Counter

import mr

# غلام: تفاضلی Octave؛ هسته‌اش جدول ندارد، فقط exist چک می‌شود
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(exist('grouptransform'))", "0"),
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


# غلام: جدول پایه: دو گروه با مقدارهای ۱۰ ۲۰ و ۳۰ ۵۰
T = ("t=table([1;1;2;2],[10;20;30;50],"
     "'VariableNames',{'g','v'});")
Z = 0.7071067812  # غلام: zscore گروه دومقداری، گرد شده به ۱۰ رقم

# ---- E19 documented grouptransform surface (144, must stay green) ----
for i in range(144):
    kind, turn = i % 12, i // 12
    if kind == 0:  # غلام: روش‌های نام‌دار اصلی
        src, want = [
            (T + "u=grouptransform(t,'g','meancenter');y=u.v;",
             col(-5, 5, -10, 10)),
            (T + "u=grouptransform(t,'g','rescale');y=u.v;",
             col(0, 1, 0, 1)),
            (T + "u=grouptransform(t,'g','zscore');"
             "y=round(u.v,10);", col(-Z, Z, -Z, Z)),
            ("t=table([1;1;2;2],[3;4;6;8],"
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','norm');y=u.v;",
             col(0.6, 0.8, 0.6, 0.8)),
        ][turn % 4]
        case("E19", f"named-methods-{i}", src, want)
    elif kind == 1:  # غلام: meanfill و linearfill و مثال سند timetable
        src, want = [
            ("t=table([1;1;1;2;2],[10;NaN;30;40;NaN],"
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','meanfill');y=u.v;",
             col(10, 20, 30, 40, 40)),
            ("t=table([1;1;1;2;2;2],[10;NaN;30;40;NaN;80],"
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','linearfill');y=u.v;",
             col(10, 20, 30, 40, 60, 80)),
            ("tt=timetable(days([1;1;1;2;2;2;3;3;3]),"
             "[1;2;3;1;2;3;1;2;3],"
             "[14.2;28.1;11.5;NaN;NaN;19.3;46.1;51.2;30.3],"
             "'VariableNames',{'team','pct'});"
             "u=grouptransform(tt,'team','linearfill','pct');"
             "y=round(u.pct,10);",
             col(14.2, 28.1, 11.5, 30.15, 39.65, 19.3,
                 46.1, 51.2, 30.3)),
            ("t=table([1;1;2;2],[NaN;NaN;30;50],"
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','meanfill');"
             "y=isnan(u.v);",
             ((1.0,), (1.0,), (0.0,), (0.0,))),
        ][turn % 4]
        case("E19", f"fill-methods-{i}", src, want)
    elif kind == 2:  # غلام: دستگیرهٔ تابع: تکرار اسکالر و سطر‌به‌سطر
        src, want = [
            (T + "u=grouptransform(t,'g',@mean);y=u.v;",
             col(15, 15, 40, 40)),
            (T + "u=grouptransform(t,'g',@(x) x-mean(x));y=u.v;",
             col(-5, 5, -10, 10)),
            (T + "u=grouptransform(t,'g',@(x) 7);y=u.v;",
             col(7, 7, 7, 7)),
            (T + "u=grouptransform(t,'g',@(x) x./max(x));y=u.v;",
             col(0.5, 1, 0.6, 1)),
        ][turn % 4]
        case("E19", f"handle-method-{i}", src, want)
    elif kind == 3:  # غلام: صورت‌های groupvars
        src, want = [
            (T + 'u=grouptransform(t,"g","meancenter");y=u.v;',
             col(-5, 5, -10, 10)),
            (T + "u=grouptransform(t,1,'meancenter');y=u.v;",
             col(-5, 5, -10, 10)),
            (T + "u=grouptransform(t,{'g'},'meancenter');y=u.v;",
             col(-5, 5, -10, 10)),
            (T + "u=grouptransform(t,[true false],"
             "'meancenter');y=u.v;", col(-5, 5, -10, 10)),
        ][turn % 4]
        case("E19", f"groupvars-forms-{i}", src, want)
    elif kind == 4:  # غلام: صورت‌های datavars و عبور متغیر انتخاب‌نشده
        base = ("t=table([1;1;2;2],[10;20;30;50],[1;3;2;6],"
                "'VariableNames',{'g','a','b'});")
        src, want = [
            (base + "u=grouptransform(t,'g','meancenter','a');"
             "y=u.b;", col(1, 3, 2, 6)),
            (base + "u=grouptransform(t,'g','meancenter',"
             "{'a','b'});y=u.b;", col(-1, 1, -2, 2)),
            (base + "u=grouptransform(t,'g','meancenter',[2 3]);"
             "y=u.a;", col(-5, 5, -10, 10)),
            (base + "u=grouptransform(t,'g','meancenter',"
             "vartype('numeric'));y=u.b;", col(-1, 1, -2, 2)),
        ][turn % 4]
        case("E19", f"datavars-forms-{i}", src, want)
    elif kind == 5:  # غلام: ReplaceValues نادرست: نام و مقدار افزوده
        src, want = [
            (T + "u=grouptransform(t,'g','meancenter','v',"
             "'ReplaceValues',false);"
             "y=u.Properties.VariableNames;",
             names("g", "v", "meancenter_v")),
            (T + "u=grouptransform(t,'g','meancenter','v',"
             "'ReplaceValues',false);y=u.meancenter_v;",
             col(-5, 5, -10, 10)),
            (T + "u=grouptransform(t,'g','meancenter','v',"
             "'ReplaceValues',false);y=u.v;",
             col(10, 20, 30, 50)),
            ("t=table([1;1;2;2],[10;20;30;50],[1;3;2;6],"
             "'VariableNames',{'g','a','b'});"
             "u=grouptransform(t,'g','zscore',{'a','b'},"
             "'ReplaceValues',false);"
             "y=u.Properties.VariableNames;",
             names("g", "a", "b", "zscore_a", "zscore_b")),
        ][turn % 4]
        case("E19", f"replace-values-{i}", src, want)
    elif kind == 6:  # غلام: صورت آرایه‌ای و BG و ReplaceValues آرایه‌ای
        src, want = [
            ("y=grouptransform([10;20;30;50],[1;1;2;2],"
             "'meancenter');", col(-5, 5, -10, 10)),
            ("[b,bg]=grouptransform([10;20;30;50],[1;1;2;2],"
             "'meancenter');y=bg;", col(1, 1, 2, 2)),
            ("[b,bg]=grouptransform([10;20;30;40],"
             "{[1;1;1;2],[1;1;2;1]},'meancenter');"
             "y=class(bg);", "cell"),
            ("y=grouptransform([10;20;30;50],[1;1;2;2],"
             "'meancenter','ReplaceValues',false);",
             ((10.0, -5.0), (20.0, 5.0), (30.0, -10.0),
              (50.0, 10.0))),
        ][turn % 4]
        case("E19", f"array-form-{i}", src, want)
    elif kind == 7:  # غلام: بازه‌بندی صورت آرایه‌ای
        src, want = [
            ("y=grouptransform([10;20;30;40],[1;2;3;10],"
             "[0 5 15],'meancenter');", col(-10, 0, 10, 0)),
            ("y=grouptransform([10;20;30;50],[1;1;2;2],"
             "'none','meancenter');", col(-5, 5, -10, 10)),
            ("[b,bg]=grouptransform([10;30;20;40],"
             "datetime(2017,[3;3;4;4],[4;2;10;14]),'month',"
             "'meancenter');y=b;", col(-10, 10, -10, 10)),
            ("y=grouptransform([10;20;30],[0;5;10],[0 5 10],"
             "'meancenter','IncludedEdge','right');",
             col(-5, 5, 0)),
        ][turn % 4]
        case("E19", f"array-bins-{i}", src, want)
    elif kind == 8:  # غلام: timetable و نام سطر و Properties در جایگزینی
        tt = ("tt=timetable(seconds([1;2;3;4]),[1;1;2;2],"
              "[10;20;30;50],'VariableNames',{'g','v'});")
        src, want = [
            (tt + "u=grouptransform(tt,'g','meancenter');"
             "y=class(u);", "timetable"),
            (tt + "u=grouptransform(tt,'g','meancenter','v',"
             "'ReplaceValues',false);"
             "y=u.Properties.VariableNames;",
             names("g", "v", "meancenter_v")),
            ("t=table([1;1;2],[10;20;30],"
             "'VariableNames',{'g','v'},"
             "'RowNames',{'a','b','c'});"
             "u=grouptransform(t,'g','meancenter');"
             "y=u.Properties.RowNames;",
             ("#cell", (("a",), ("b",), ("c",)))),
            (T + "t.Properties.VariableUnits={'','m'};"
             "u=grouptransform(t,'g','meancenter');"
             "y=u.Properties.VariableUnits;", names("", "m")),
        ][turn % 4]
        case("E19", f"timetable-props-{i}", src, want)
    elif kind == 9:  # غلام: نوع‌های متغیر گروه‌بندی
        src, want = [
            ('t=table(["a";"a";"b";"b"],[10;20;30;50],'
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','meancenter');y=u.v;",
             col(-5, 5, -10, 10)),
            ("t=table(categorical({'a';'a';'b';'b'}),"
             "[10;20;30;50],'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','meancenter');y=u.v;",
             col(-5, 5, -10, 10)),
            ("t=table(datetime(2024,1,[1;1;2;2]),"
             "[10;20;30;50],'VariableNames',{'d','v'});"
             "u=grouptransform(t,'d','meancenter');y=u.v;",
             col(-5, 5, -10, 10)),
            ("t=table(duration([1;1;2;2],0,0),[10;20;30;50],"
             "'VariableNames',{'d','v'});"
             "u=grouptransform(t,'d','meancenter');y=u.v;",
             col(-5, 5, -10, 10)),
        ][turn % 4]
        case("E19", f"group-types-{i}", src, want)
    elif kind == 10:  # غلام: دو گروه‌بندی و حفظ ترتیب و جدول تهی
        src, want = [
            ("t=table([1;1;1;2],[1;1;2;1],[10;20;30;40],"
             "'VariableNames',{'g','h','v'});"
             "u=grouptransform(t,{'g','h'},'meancenter');y=u.v;",
             col(-5, 5, 0, 0)),
            ("t=table([2;1;2;1],[10;20;30;50],"
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','meancenter');y=u.v;",
             col(-10, -15, 10, 15)),
            ("t=table('Size',[0 2],'VariableTypes',"
             "{'double','double'},'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','meancenter');y=size(u);",
             ((0.0, 2.0),)),
            ("y=grouptransform([10 1;20 3;30 2;50 6],"
             "[1;1;2;2],'meancenter');",
             ((-5.0, -1.0), (5.0, 1.0), (-10.0, -2.0),
              (10.0, 2.0))),
        ][turn % 4]
        case("E19", f"two-groups-order-{i}", src, want)
    else:  # غلام: NaN در روش‌ها و متغیر چندستونی و ثابت
        src, want = [
            ("t=table([1;1;1;2;2],[10;NaN;30;40;60],"
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','meancenter');"
             "y=u.v([1 3 4 5]);", col(-10, 10, -10, 10)),
            ("t=table([1;1;1;2;2],[3;NaN;4;6;8],"
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','norm');"
             "y=u.v([1 3 4 5]);", col(0.6, 0.8, 0.6, 0.8)),
            ("t=table([1;1;2;2],[10 1;20 3;30 2;50 6],"
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','meancenter');y=u.v;",
             ((-5.0, -1.0), (5.0, 1.0), (-10.0, -2.0),
              (10.0, 2.0))),
            ("t=table([1;1;2;2],[10;10;30;50],"
             "'VariableNames',{'g','v'});"
             "u=grouptransform(t,'g','rescale');y=u.v;",
             col(0, 0, 0, 1)),
        ][turn % 4]
        case("E19", f"nan-multicol-{i}", src, want)

# ---- X30 REAL DEFECT: table/timetable groupbins (48) ----
for i in range(48):
    kind, turn = i % 8, i // 8
    if kind == 0:  # غلام: لبه‌های عددی روی جدول
        case("X30", f"table-edges-{i}",
             "t=table([1;2;3;10],[10;20;30;40],"
             "'VariableNames',{'v','w'});"
             "u=grouptransform(t,'v',[0 5 15],'meancenter');"
             "y=u.w;", col(-10, 0, 10, 0))
    elif kind == 1:  # غلام: شمار بازه و none روی جدول
        case("X30", f"table-count-none-{i}",
             ["t=table([1;2;3;10],[10;20;30;40],"
              "'VariableNames',{'v','w'});"
              "u=grouptransform(t,'v',2,'meancenter');y=u.w;",
              T + "u=grouptransform(t,'g','none',"
              "'meancenter');y=u.v;"][turn % 2],
             [col(-10, 0, 10, 0), col(-5, 5, -10, 10)][turn % 2])
    elif kind == 2:  # غلام: بازه‌بندی ماه و متغیر بازهٔ افزودهٔ سند
        case("X30", f"table-month-{i}",
             ["t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
              "[10;30;20;40],'VariableNames',{'d','p'});"
              "u=grouptransform(t,'d','month','meancenter');"
              "y=u.p;",
              "t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
              "[10;30;20;40],'VariableNames',{'d','p'});"
              "u=grouptransform(t,'d','month','meancenter');"
              "y=u.Properties.VariableNames;"][turn % 2],
             [col(-10, 10, -10, 10),
              names("d", "p", "month_d")][turn % 2])
    elif kind == 3:  # غلام: سال و نام روز مثال سند
        case("X30", f"table-year-dayname-{i}",
             ["t=table(datetime([2017;2017;2018;2018],1,1),"
              "[10;20;30;50],'VariableNames',{'d','v'});"
              "u=grouptransform(t,'d','year','rescale');y=u.v;",
              "t=table(datetime(2017,3,[4;2;15;10]),"
              "[10;20;30;40],'VariableNames',"
              "{'timeStamps','profit'});"
              "u=grouptransform(t,'timeStamps','dayname',"
              "'norm');y=u.Properties.VariableNames;"
              ][turn % 2],
             [col(0, 1, 0, 1),
              names("timeStamps", "profit",
                    "dayname_timeStamps")][turn % 2])
    elif kind == 4:  # غلام: پهنای duration و calendarDuration و لبهٔ datetime
        case("X30", f"table-width-edges-{i}",
             ["t=table(duration([1;2;25;26],0,0),"
              "[10;20;30;50],'VariableNames',{'d','v'});"
              "u=grouptransform(t,'d',hours(24),"
              "'meancenter');y=u.v;",
              "t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
              "[10;30;20;40],'VariableNames',{'d','p'});"
              "u=grouptransform(t,'d',calmonths(1),"
              "'meancenter');y=u.p;",
              "t=table(datetime(2017,[3;3;4;4],[4;2;10;14]),"
              "[10;30;20;40],'VariableNames',{'d','p'});"
              "u=grouptransform(t,'d',"
              "datetime(2017,[3;4;5],1),'meancenter');y=u.p;"
              ][turn % 3],
             [col(-5, 5, -10, 10), col(-10, 10, -10, 10),
              col(-10, 10, -10, 10)][turn % 3])
    elif kind == 5:  # غلام: بازه‌بندی روی timetable و با datavars
        case("X30", f"timetable-datavars-bins-{i}",
             ["tt=timetable(seconds([1;2;3;4]),[1;2;3;10],"
              "[10;20;30;40],'VariableNames',{'g','v'});"
              "u=grouptransform(tt,'g',[0 5 15],"
              "'meancenter');y=u.v;",
              "t=table([1;2;3;10],[10;20;30;40],[1;2;3;4],"
              "'VariableNames',{'v','w','z'});"
              "u=grouptransform(t,'v',[0 5 15],'meancenter',"
              "'w');y=u.w;"][turn % 2],
             col(-10, 0, 10, 0))
    elif kind == 6:  # غلام: بازه‌بندی با IncludedEdge و ReplaceValues
        case("X30", f"bins-options-{i}",
             ["t=table([0;5;10],[10;20;30],"
              "'VariableNames',{'v','w'});"
              "u=grouptransform(t,'v',[0 5 10],'meancenter',"
              "'IncludedEdge','right');y=u.w;",
              "t=table([1;2;3;10],[10;20;30;40],"
              "'VariableNames',{'v','w'});"
              "u=grouptransform(t,'v',[0 5 15],'meancenter',"
              "'w','ReplaceValues',false);"
              "y=u.meancenter_w;"][turn % 2],
             [col(-5, 5, 0), col(-10, 0, 10, 0)][turn % 2])
    else:  # غلام: سلول طرح‌ها برای چند متغیر گروه‌بندی
        case("X30", f"bins-cell-{i}",
             "t=table([1;2;3;10],[1;1;2;2],[10;20;30;40],"
             "'VariableNames',{'v','h','w'});"
             "u=grouptransform(t,{'v','h'},{[0 5 15],'none'},"
             "'meancenter');y=u.w;", col(-5, 5, 0, 0))

# ---- X31 REAL DEFECT: function-handle selectors (24) ----
for i in range(24):
    kind, turn = i % 4, i // 4
    if kind == 0:  # غلام: groupvars با دستگیرهٔ تابع
        case("X31", f"handle-groupvars-{i}",
             ['t=table(["a";"a";"b";"b"],[10;20;30;50],'
              "'VariableNames',{'g','v'});"
              "u=grouptransform(t,@isstring,'meancenter');"
              "y=u.v;",
              "t=table([1;1;2;2],['a';'a';'b';'b'],"
              "[10;20;30;50],'VariableNames',{'g','s','v'});"
              "u=grouptransform(t,@isnumeric,'meancenter','v');"
              "y=u.v;"][turn % 2],
             col(-5, 5, -10, 10))
    elif kind == 1:  # غلام: datavars با دستگیرهٔ تابع
        case("X31", f"handle-datavars-{i}",
             T + "u=grouptransform(t,'g','meancenter',"
             "@isnumeric);y=u.v;", col(-5, 5, -10, 10))
    elif kind == 2:  # غلام: دستگیره روی timetable
        case("X31", f"handle-timetable-{i}",
             ["tt=timetable(seconds([1;2;3;4]),[1;1;2;2],"
              "[10;20;30;50],'VariableNames',{'g','v'});"
              "u=grouptransform(tt,'g','meancenter',"
              "@isnumeric);y=u.v;",
              'tt=timetable(seconds([1;2;3;4]),'
              '["a";"a";"b";"b"],[10;20;30;50],'
              "'VariableNames',{'g','v'});"
              "u=grouptransform(tt,@isstring,'meancenter');"
              "y=u.v;"][turn % 2],
             col(-5, 5, -10, 10))
    else:  # غلام: دستگیره همراه ReplaceValues نادرست
        case("X31", f"handle-replace-{i}",
             T + "u=grouptransform(t,'g','meancenter',"
             "@isnumeric,'ReplaceValues',false);"
             "y=u.meancenter_v;", col(-5, 5, -10, 10))

# ---- X32 REAL DEFECT: append drops units/descriptions (24) ----
for i in range(24):
    kind, turn = i % 4, i // 4
    if kind == 0:  # غلام: واحد متغیر موجود پس از افزودن می‌ماند
        case("X32", f"append-units-{i}",
             T + "t.Properties.VariableUnits={'','m'};"
             "u=grouptransform(t,'g','meancenter','v',"
             "'ReplaceValues',false);"
             "y=u.Properties.VariableUnits{2};", "m")
    elif kind == 1:  # غلام: توضیح متغیر موجود پس از افزودن می‌ماند
        case("X32", f"append-vardesc-{i}",
             T + "t.Properties.VariableDescriptions="
             "{'grp','val'};"
             "u=grouptransform(t,'g','meancenter','v',"
             "'ReplaceValues',false);"
             "y=u.Properties.VariableDescriptions{2};", "val")
    elif kind == 2:  # غلام: افزودن روی timetable و چند متغیر
        case("X32", f"append-tt-multi-{i}",
             ["tt=timetable(seconds([1;2;3;4]),[1;1;2;2],"
              "[10;20;30;50],'VariableNames',{'g','v'});"
              "tt.Properties.VariableUnits={'','m'};"
              "u=grouptransform(tt,'g','meancenter','v',"
              "'ReplaceValues',false);"
              "y=u.Properties.VariableUnits{2};",
              "t=table([1;1;2;2],[10;20;30;50],[1;3;2;6],"
              "'VariableNames',{'g','a','b'});"
              "t.Properties.VariableUnits={'','m','s'};"
              "u=grouptransform(t,'g','zscore',{'a','b'},"
              "'ReplaceValues',false);"
              "y=u.Properties.VariableUnits{3};"][turn % 2],
             ["m", "s"][turn % 2])
    else:  # غلام: افزودن با دستگیره و روش دیگر
        case("X32", f"append-handle-method-{i}",
             [T + "t.Properties.VariableUnits={'','m'};"
              "u=grouptransform(t,'g',@(x) x-mean(x),'v',"
              "'ReplaceValues',false);"
              "y=u.Properties.VariableUnits{2};",
              T + "t.Properties.VariableDescriptions="
              "{'grp','val'};"
              "u=grouptransform(t,'g','linearfill','v',"
              "'ReplaceValues',false);"
              "y=u.Properties.VariableDescriptions{1};"
              ][turn % 2],
             ["m", "grp"][turn % 2])

# ---- O20 oracle-uncertain (36, NOT defects, not pinned) ----
for i in range(36):
    kind, turn = i % 6, i // 6
    if kind == 0:  # غلام: مقدار گمشدهٔ گروه‌بندی
        case("O20", f"missing-group-{i}",
             ["t=table([1;1;NaN;NaN],[10;20;30;50],"
              "'VariableNames',{'g','v'});"
              "u=grouptransform(t,'g','meancenter');y=u.v;",
              't=table(["a";"a";missing;missing],'
              "[10;20;30;50],'VariableNames',{'g','v'});"
              "u=grouptransform(t,'g','meancenter');y=u.v;",
              "t=table(categorical({'a';'a';'';''}),"
              "[10;20;30;50],'VariableNames',{'g','v'});"
              "u=grouptransform(t,'g','meancenter');y=u.v;"
              ][turn % 3], col(-5, 5, -10, 10))
    elif kind == 1:  # غلام: pattern در groupvars و datavars
        case("O20", f"pattern-{i}",
             [T + "u=grouptransform(t,'g'+wildcardPattern,"
              "'meancenter');y=u.v;",
              T + "u=grouptransform(t,'g','meancenter',"
              "'v'+wildcardPattern);y=u.v;"][turn % 2],
             col(-5, 5, -10, 10))
    elif kind == 2:  # غلام: سرهای linearfill و خروجی سطری دستگیره
        case("O20", f"linearfill-ends-row-{i}",
             ["t=table([1;1;1;1],[NaN;10;30;NaN],"
              "'VariableNames',{'g','v'});"
              "u=grouptransform(t,'g','linearfill');y=u.v;",
              T + "u=grouptransform(t,'g',"
              "@(x) [mean(x) max(x)]);y=u.v;"][turn % 2],
             [((float("nan"),), (10.0,), (30.0,),
               (float("nan"),)),
              ((15.0, 20.0), (15.0, 20.0), (40.0, 50.0),
               (40.0, 50.0))][turn % 2])
    elif kind == 3:  # غلام: دستگیرهٔ چندورودی و متغیر غیرعددی بی‌datavars
        case("O20", f"multiarg-nonnum-{i}",
             ["t=table([1;1;2;2],[10;20;30;50],[1;3;2;6],"
              "'VariableNames',{'g','a','b'});"
              "u=grouptransform(t,'g',@(x,y) x+y,{'a','b'});"
              "y=u.a;",
              "t=table([1;1;2;2],[10;20;30;50],"
              "['a';'b';'c';'d'],'VariableNames',"
              "{'g','v','s'});"
              "u=grouptransform(t,'g','meancenter');y=u.v;"
              ][turn % 2],
             [col(11, 23, 32, 56),
              col(-5, 5, -10, 10)][turn % 2])
    elif kind == 4:  # غلام: دادهٔ duration و datavars همان گروه و کلاس int
        case("O20", f"duration-dvgroup-int-{i}",
             ["t=table([1;1;2;2],duration([1;3;2;6],0,0),"
              "'VariableNames',{'g','d'});"
              "u=grouptransform(t,'g','meancenter');"
              "y=hours(u.d);",
              T + "u=grouptransform(t,'g','meancenter','g');"
              "y=u.g;",
              "t=table([1;1;2;2],int32([10;20;30;50]),"
              "'VariableNames',{'g','v'});"
              "u=grouptransform(t,'g','meancenter');"
              "y=class(u.v);"][turn % 3],
             [col(-1, 1, -2, 2), col(0, 0, 0, 0),
              "int32"][turn % 3])
    else:  # غلام: IncludedEdge بی‌بازه‌بندی و فرضیه‌های خطا
        case("O20", f"included-errors-{i}",
             [T + "u=grouptransform(t,'g','meancenter',"
              "'IncludedEdge','right');y=u.v;",
              T + "u=grouptransform(t,'g','mean');y=u.v;",
              T + "u=grouptransform(t,'g',"
              "@(x) [1;2;3]);y=u.v;"][turn % 3],
             "#error")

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
        ("t=table(datetime(2017,3,[4;2;15;10]),"
         "[10;20;30;40],'VariableNames',"
         "{'timeStamps','profit'});"
         "u=grouptransform(t,'timeStamps','dayname','norm');"
         "y=u.Properties.VariableNames;",
         "X30 documented dayname binning appends "
         "dayname_timeStamps; Taraz errors"),
        ("t=table([1;2;3;10],[10;20;30;40],"
         "'VariableNames',{'v','w'});"
         "u=grouptransform(t,'v',[0 5 15],'meancenter');y=u.w;",
         "X30 documented numeric edges give -10,0,10,0; "
         "Taraz errors (array form works)"),
        ("t=table([1;1;2;2],[10;20;30;50],"
         "'VariableNames',{'g','v'});"
         "u=grouptransform(t,'g','meancenter',@isnumeric);"
         "y=u.v;",
         "X31 documented handle datavars gives -5,5,-10,10; "
         "Taraz errors"),
        ("t=table([1;1;2;2],[10;20;30;50],"
         "'VariableNames',{'g','v'});"
         "t.Properties.VariableUnits={'','m'};"
         "u=grouptransform(t,'g','meancenter','v',"
         "'ReplaceValues',false);"
         "y=u.Properties.VariableUnits{2};",
         "X32 existing unit 'm' survives the append; "
         "Taraz gives {}"),
        ('t=table(["a";"a";"b"],[10;20;30],'
         "'VariableNames',{'g','v'});"
         "u=groupfilter(t,@isstring,@(x) numel(x)>1);y=u.v;",
         "groupfilter accepts the handle selector: 10,20")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
