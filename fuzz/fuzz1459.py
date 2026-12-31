#!/usr/bin/env python3
# Gholam: فازینگ هدفمند گام ۱۴۵۹ — سطح جدول مجاور rows2vars
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))))
"""Step 1459 targeted fuzz (Lane 4): rows2vars, the table
reorientation surface adjacent to the variable-manipulation
family of step 1455.  Why this surface: stack/unstack,
join/innerjoin/outerjoin and addvars/removevars were already
pinned in steps 1094/1126/1286 (grep this run), while rows2vars
only ever appeared in an exist() list in fuzz1126 and has no
guard test and no note.  X22/X23 (step 1455, lane 1 fixing) are
not re-pinned here; char table variables are avoided entirely.
No fixes; mr.py and ext untouched, nothing committed by this
lane.

Documented wants (MathWorks rows2vars reference read this run):
rows2vars(T1) reorients rows into variables, always returns a
table (input may be timetable), copies T1 variable names into a
new first variable OriginalVariableNames, names the data
variables Var1..VarN when T1 has no row names/times, otherwise
row names or row times become the variable names (modified to
valid identifiers by default, e.g. datetime row time
2016-06-09 06:03:00 becomes x2016_06_0906_03_00, preserved
verbatim with 'VariableNamingRule','preserve'); if row contents
can be concatenated the data variables are arrays, otherwise
cell arrays; 'VariableNamesSource' takes the output variable
names from a T1 variable given by name, string scalar, position
or logical vector, and that source variable is not itself data;
'DataVariables' selects which variables become rows, by string
array, character vector, cell array of character vectors,
pattern scalar, position(s), logical vector or subscript object
(e.g. vartype).  GNU Octave has no table type in core; the
differential below checks exist() on the binary present this
run and the oracle is the MathWorks documentation.

  E17  green documented surface (144): default VarN names,
       OriginalVariableNames, row-name names, concatenated
       array vs cell-array data variables, VariableNamesSource
       by name/string/position/logical, DataVariables by cell/
       string array/char/positions/logical/order, combined
       options and Name=Value syntax, timetable input (table
       out, datetime modify/preserve names), preserve rule,
       multicolumn variables.
  X24  REAL DEFECT: 'DataVariables',vartype(...) -- the
       documented subscript-object form -- is rejected: the
       subscript is read as a variable name and reported
       missing from the table.
  X25  REAL DEFECT: concatenated integer/single row contents
       lose their class: two int32 (or single, uint8, ...)
       variables reorient to a double variable, although
       concatenation of same-class contents keeps the class
       (Taraz itself: class([int32(1);int32(2)]) is 'int32'
       and the input variable class is int32).
  O18  oracle-uncertain (36, counted, never pinned):
       categorical variables with different category sets,
       nested-table variables, empty / zero-row tables, exact
       modify-rule spelling for punctuation row names and
       duplicate-name suffixes, pattern-scalar DataVariables,
       error hypotheses (source also in DataVariables, bad
       naming rule, non-table input).
"""
import shutil
import subprocess
from collections import Counter

import mr

# غلام: تفاضلی Octave؛ هسته‌اش جدول ندارد، فقط exist چک می‌شود
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(exist('rows2vars'))", "0"),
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


def names(*ns):  # غلام: want نام‌های متغیر به صورت سلول سطری
    return ("#cell", (tuple(ns),))


def colnames(*ns):  # غلام: want نام‌های اصلی به صورت سلول ستونی
    return ("#cell", tuple((n,) for n in ns))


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


SETS = [("A", "B", "C"), ("X", "Y", "Z"),
        ("Age", "Height", "Weight"), ("a1", "b2", "c3")]


def base(ns):  # غلام: جدول پایهٔ سه‌متغیرهٔ دو سطری
    return ("t=table([10;11],[20;21],[30;31],"
            "'VariableNames',{%s});"
            % ",".join("'%s'" % s for s in ns))


# ---- E17 documented rows2vars surface (144, must stay green) ----
for i in range(144):
    kind, turn = i % 12, i // 12
    ns = SETS[turn % 4]
    a, b, c = ns
    if kind == 0:  # غلام: نام پیش‌فرض VarN و OriginalVariableNames و اندازه
        src, want = [
            (base(ns) + "t2=rows2vars(t);"
             "y=t2.Properties.VariableNames;",
             names("OriginalVariableNames", "Var1", "Var2")),
            (base(ns) + "t2=rows2vars(t);"
             "y=t2.OriginalVariableNames;", colnames(a, b, c)),
            (base(ns) + "t2=rows2vars(t);y=size(t2);",
             ((3.0, 3.0),)),
            (base(ns) + "t2=rows2vars(t);"
             "y=class(t2.OriginalVariableNames);", "cell"),
        ][turn % 4]
        case("E17", f"default-{i}", src, want)
    elif kind == 1:  # غلام: مقدار و کلاس متغیر داده‌ای الحاق‌شده
        src, want = [
            (base(ns) + "t2=rows2vars(t);y=t2.Var1;",
             ((10.0,), (20.0,), (30.0,))),
            (base(ns) + "t2=rows2vars(t);y=t2.Var2;",
             ((11.0,), (21.0,), (31.0,))),
            (base(ns) + "t2=rows2vars(t);y=class(t2.Var1);",
             "double"),
            ("t=table([true;false],[true;true],"
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=class(t2.Var1);", "logical"),
        ][turn % 4]
        case("E17", f"concat-values-{i}", src, want)
    elif kind == 2:  # غلام: نوع‌های هم‌خانواده آرایه می‌مانند، آمیخته سلول
        src, want = [
            ('t=table(["a";"b"],["c";"d"],'
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=t2.Var1;", ("#str", (("a",), ("c",)))),
            ("t=table(datetime(2024,1,[1;2]),"
             "datetime(2024,2,[1;2]),'VariableNames',{'A','B'});"
             "t2=rows2vars(t);y=class(t2.Var1);", "datetime"),
            ("t=table(duration([1;2],0,0),duration([3;4],0,0),"
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=class(t2.Var1);", "duration"),
            ("t=table(categorical({'a';'b'}),"
             "categorical({'a';'b'}),'VariableNames',{'A','B'});"
             "t2=rows2vars(t);y=class(t2.Var1);", "categorical"),
        ][turn % 4]
        case("E17", f"concat-classes-{i}", src, want)
    elif kind == 3:  # غلام: محتوای ناهم‌نوع متغیر داده‌ای را سلول می‌کند
        src, want = [
            ("t=table({'x';'y'},[3;4],'VariableNames',{'A','B'});"
             "t2=rows2vars(t);y=class(t2.Var1);", "cell"),
            ('t=table([1;2],["a";"b"],'
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=class(t2.Var2);", "cell"),
            ("t=table({'x';'y'},[3;4],'VariableNames',{'A','B'});"
             "t2=rows2vars(t);y=height(t2.Var1);", ((2.0,),)),
            ("t=table(datetime(2024,1,[1;2]),duration([1;2],0,0),"
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=class(t2.Var1);", "cell"),
        ][turn % 4]
        case("E17", f"mixed-cell-{i}", src, want)
    elif kind == 4:  # غلام: نام سطرها نام متغیرهای خروجی می‌شوند
        src, want = [
            (base(ns) + "t.Properties.RowNames={'Smith','Johnson'};"
             "t2=rows2vars(t);y=t2.Properties.VariableNames;",
             names("OriginalVariableNames", "Smith", "Johnson")),
            ("t=table([1;2],[3;4],'VariableNames',{'A','B'},"
             "'RowNames',{'Smith','Johnson'});t2=rows2vars(t);"
             "y=t2.Smith;", ((1.0,), (3.0,))),
            ("t=table([1;2],[3;4],'VariableNames',{'A','B'},"
             "'RowNames',{'Smith','Johnson'});t2=rows2vars(t);"
             "y=t2.Johnson;", ((2.0,), (4.0,))),
            (base(ns) + "t.Properties.RowNames={'r1','r2'};"
             "t2=rows2vars(t);y=t2.OriginalVariableNames;",
             colnames(a, b, c)),
        ][turn % 4]
        case("E17", f"rownames-{i}", src, want)
    elif kind == 5:  # غلام: VariableNamesSource با نام و رشته و موقعیت و منطقی
        src, want = [
            ("t=table({'Smith';'Johnson'},[3;4],"
             "'VariableNames',{'Name','B'});"
             "t2=rows2vars(t,'VariableNamesSource','Name');"
             "y=t2.Properties.VariableNames;",
             names("OriginalVariableNames", "Smith", "Johnson")),
            ('t=table(["Smith";"Johnson"],[3;4],'
             "'VariableNames',{'Name','B'});"
             't2=rows2vars(t,"VariableNamesSource","Name");'
             "y=t2.OriginalVariableNames;", colnames("B")),
            ("t=table({'Smith';'Johnson'},[3;4],"
             "'VariableNames',{'Name','B'});"
             "t2=rows2vars(t,'VariableNamesSource',1);"
             "y=t2.Smith;", ((3.0,),)),
            ("t=table({'Smith';'Johnson'},[3;4],"
             "'VariableNames',{'Name','B'});"
             "t2=rows2vars(t,'VariableNamesSource',"
             "[true false]);y=t2.Johnson;", ((4.0,),)),
        ][turn % 4]
        case("E17", f"names-source-{i}", src, want)
    elif kind == 6:  # غلام: DataVariables سلول و رشته و نویسه و موقعیت و منطقی
        src, want = [
            (base(ns) + f"t2=rows2vars(t,'DataVariables',"
             f"{{'{a}','{c}'}});y=t2.OriginalVariableNames;",
             colnames(a, c)),
            (base(ns) + f't2=rows2vars(t,"DataVariables",'
             f'["{c}" "{a}"]);y=t2.OriginalVariableNames;',
             colnames(c, a)),
            (base(ns) + "t2=rows2vars(t,'DataVariables',[3 1]);"
             "y=t2.Var1;", ((30.0,), (10.0,))),
            (base(ns) + "t2=rows2vars(t,'DataVariables',"
             "[true false true]);y=size(t2);", ((2.0, 3.0),)),
        ][turn % 4]
        case("E17", f"data-vars-{i}", src, want)
    elif kind == 7:  # غلام: ترکیب گزینه‌ها و نحو Name=Value و تک‌متغیر داده
        src, want = [
            ("t=table({'Smith';'Johnson'},[3;4],[5;6],"
             "'VariableNames',{'Name','B','C'});"
             "t2=rows2vars(t,'VariableNamesSource','Name',"
             "'DataVariables',{'C'});"
             "y=t2.Properties.VariableNames;",
             names("OriginalVariableNames", "Smith", "Johnson")),
            ("t=table({'Smith';'Johnson'},[3;4],"
             "'VariableNames',{'Name','B'});"
             "t2=rows2vars(t,VariableNamesSource='Name');"
             "y=t2.Smith;", ((3.0,),)),
            (base(ns) + f"t2=rows2vars(t,DataVariables='{b}');"
             "y=t2.OriginalVariableNames;", colnames(b)),
            (base(ns) + "t2=rows2vars(t,'DataVariables',2);"
             "y=t2.Var2;", ((21.0,),)),
        ][turn % 4]
        case("E17", f"combined-{i}", src, want)
    elif kind == 8:  # غلام: timetable ورودی، جدول خروجی، نام زمان سطر اصلاح‌شده
        tt = ("tt=timetable(datetime(2016,6,9,6,3,0)+hours([0;6]),"
              "[59.5;63],[0.1;0.2],'VariableNames',"
              "{'Temp','Wind'});")
        src, want = [
            (tt + "t2=rows2vars(tt);y=class(t2);", "table"),
            (tt + "t2=rows2vars(tt);"
             "y=t2.Properties.VariableNames;",
             names("OriginalVariableNames",
                   "x2016_06_0906_03_00", "x2016_06_0912_03_00")),
            (tt + "t2=rows2vars(tt);"
             "y=t2.x2016_06_0906_03_00;", ((59.5,), (0.1,))),
            (tt + "t2=rows2vars(tt);"
             "y=t2.OriginalVariableNames;",
             colnames("Temp", "Wind")),
        ][turn % 4]
        case("E17", f"timetable-{i}", src, want)
    elif kind == 9:  # غلام: VariableNamingRule preserve نام خام را نگه می‌دارد
        src, want = [
            ("tt=timetable(datetime(2016,6,9,6,3,0)+hours([0;6]),"
             "[59.5;63],'VariableNames',{'Temp'});"
             "t2=rows2vars(tt,'VariableNamingRule','preserve');"
             "y=t2.Properties.VariableNames;",
             names("OriginalVariableNames", "2016-06-09 06:03:00",
                   "2016-06-09 12:03:00")),
            ("t=table([1;2],'VariableNames',{'A'},"
             "'RowNames',{'1st row','2nd row'});"
             "t2=rows2vars(t,'VariableNamingRule','preserve');"
             "y=t2.Properties.VariableNames;",
             names("OriginalVariableNames", "1st row", "2nd row")),
            ("t=table([1;2],[3;4],'VariableNames',{'A','B'},"
             "'RowNames',{'Smith','Johnson'});"
             "t2=rows2vars(t,'VariableNamingRule','modify');"
             "y=t2.Properties.VariableNames;",
             names("OriginalVariableNames", "Smith", "Johnson")),
            ("tt=timetable(datetime(2016,6,9,6,3,0)+hours([0;6]),"
             "[59.5;63],'VariableNames',{'Temp'});"
             "t2=rows2vars(tt,VariableNamingRule='preserve');"
             "y=t2.('2016-06-09 06:03:00');", ((59.5,),)),
        ][turn % 4]
        case("E17", f"naming-rule-{i}", src, want)
    elif kind == 10:  # غلام: متغیر چندستونی و سلول‌متنی با رشته
        src, want = [
            ("t=table([1 2;3 4],[5 6;7 8],"
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=t2.Var1;", ((1.0, 2.0), (5.0, 6.0))),
            ("t=table([1 2;3 4],[5;6],'VariableNames',{'A','B'});"
             "t2=rows2vars(t);y=class(t2.Var1);", "cell"),
            ("t=table([1 2;3 4],'VariableNames',{'A'});"
             "t2=rows2vars(t);y=size(t2);", ((1.0, 3.0),)),
            ('t=table({\'a\';\'b\'},["c";"d"],'
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=class(t2.Var1);", "string"),
        ][turn % 4]
        case("E17", f"multicolumn-{i}", src, want)
    else:  # غلام: منبع عددی و تک‌سطر و ارتفاع و پهنای خروجی
        src, want = [
            ("t=table([10;20],[1;2],'VariableNames',{'ID','B'});"
             "t2=rows2vars(t,'VariableNamesSource','ID');"
             "y=t2.Properties.VariableNames;",
             names("OriginalVariableNames", "x10", "x20")),
            ("t=table([1],[3],'VariableNames',{'A','B'});"
             "t2=rows2vars(t);y=size(t2);", ((2.0, 2.0),)),
            (base(ns) + "t2=rows2vars(t);y=height(t2);",
             ((3.0,),)),
            (base(ns) + "t2=rows2vars(t);y=width(t2);",
             ((3.0,),)),
        ][turn % 4]
        case("E17", f"shape-{i}", src, want)

# ---- X24 REAL DEFECT: DataVariables vartype subscript (36) ----
for i in range(36):
    kind, turn = i % 6, i // 6
    ns = SETS[turn % 4]
    a, b, c = ns
    if kind == 0:  # غلام: گزینندهٔ vartype عددی هر سه متغیر را می‌گیرد
        case("X24", f"vartype-numeric-{i}",
             base(ns) + "t2=rows2vars(t,'DataVariables',"
             "vartype('numeric'));y=t2.OriginalVariableNames;",
             colnames(a, b, c))
    elif kind == 1:  # غلام: گزینندهٔ رشته فقط متغیر رشته‌ای را می‌گیرد
        case("X24", f"vartype-string-{i}",
             't=table([1;2],["a";"b"],[true;false],'
             "'VariableNames',{'A','B','C'});"
             "t2=rows2vars(t,'DataVariables',vartype('string'));"
             "y=t2.OriginalVariableNames;", colnames("B"))
    elif kind == 2:  # غلام: گزینندهٔ منطقی و سلول‌متنی
        case("X24", f"vartype-logical-cellstr-{i}",
             ["t=table([1;2],[true;false],"
              "'VariableNames',{'A','B'});"
              "t2=rows2vars(t,'DataVariables',"
              "vartype('logical'));"
              "y=t2.OriginalVariableNames;",
              "t=table([1;2],{'a';'b'},"
              "'VariableNames',{'A','B'});"
              "t2=rows2vars(t,'DataVariables',"
              "vartype('cellstr'));"
              "y=t2.OriginalVariableNames;"][turn % 2],
             colnames("B"))
    elif kind == 3:  # غلام: گزیننده روی timetable و نحو Name=Value
        case("X24", f"vartype-timetable-{i}",
             ["tt=timetable(seconds([1;2]),[1;2],[3;4],"
              "'VariableNames',{'A','B'});"
              "t2=rows2vars(tt,'DataVariables',"
              "vartype('numeric'));y=size(t2);",
              base(ns) + "t2=rows2vars(t,"
              "DataVariables=vartype('numeric'));y=size(t2);"
              ][turn % 2], ((2.0, 3.0),) if turn % 2 == 0
             else ((3.0, 3.0),))
    elif kind == 4:  # غلام: گزیننده همراه VariableNamesSource
        case("X24", f"vartype-with-source-{i}",
             "t=table({'Smith';'Johnson'},[3;4],[5;6],"
             "'VariableNames',{'Name','B','C'});"
             "t2=rows2vars(t,'VariableNamesSource','Name',"
             "'DataVariables',vartype('numeric'));"
             "y=t2.OriginalVariableNames;", colnames("B", "C"))
    else:  # غلام: گزینندهٔ نوع مشخص int32 و datetime
        case("X24", f"vartype-typed-{i}",
             ["t=table(int32([1;2]),[3;4],"
              "'VariableNames',{'A','B'});"
              "t2=rows2vars(t,'DataVariables',vartype('int32'));"
              "y=t2.OriginalVariableNames;",
              "t=table(datetime(2024,1,[1;2]),[3;4],"
              "'VariableNames',{'A','B'});"
              "t2=rows2vars(t,'DataVariables',"
              "vartype('datetime'));"
              "y=t2.OriginalVariableNames;"][turn % 2],
             colnames("A"))

# ---- X25 REAL DEFECT: integer/single class loss (36) ----
TYPES = ["int8", "int16", "int32", "int64", "uint8", "uint16",
         "uint32", "uint64", "single"]
for i in range(36):
    kind, turn = i % 6, i // 6
    ty = TYPES[i % len(TYPES)]
    if kind == 0:  # غلام: کلاس متغیر داده‌ای همان کلاس ورودی‌هاست
        case("X25", f"class-{ty}-{i}",
             f"t=table({ty}([1;2]),{ty}([3;4]),"
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=class(t2.Var1);", ty)
    elif kind == 1:  # غلام: سطر دوم هم همان کلاس را نگه می‌دارد
        case("X25", f"class-row2-{ty}-{i}",
             f"t=table({ty}([1;2]),{ty}([3;4]),"
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=class(t2.Var2);", ty)
    elif kind == 2:  # غلام: سه متغیر هم‌کلاس
        case("X25", f"class-three-{ty}-{i}",
             f"t=table({ty}([1;2]),{ty}([3;4]),{ty}([5;6]),"
             "'VariableNames',{'A','B','C'});t2=rows2vars(t);"
             "y=class(t2.Var1);", ty)
    elif kind == 3:  # غلام: با نام سطر هم کلاس حفظ می‌شود
        case("X25", f"class-rownames-{ty}-{i}",
             f"t=table({ty}([1;2]),{ty}([3;4]),"
             "'VariableNames',{'A','B'},"
             "'RowNames',{'Smith','Johnson'});"
             "t2=rows2vars(t);y=class(t2.Smith);", ty)
    elif kind == 4:  # غلام: متغیر چندستونی هم‌کلاس
        case("X25", f"class-multicol-{ty}-{i}",
             f"t=table({ty}([1 2;3 4]),{ty}([5 6;7 8]),"
             "'VariableNames',{'A','B'});t2=rows2vars(t);"
             "y=class(t2.Var1);", ty)
    else:  # غلام: DataVariables گزینش هم کلاس را نگه می‌دارد
        case("X25", f"class-datavars-{ty}-{i}",
             f"t=table({ty}([1;2]),{ty}([3;4]),[9;9],"
             "'VariableNames',{'A','B','C'});"
             "t2=rows2vars(t,'DataVariables',{'A','B'});"
             "y=class(t2.Var1);", ty)

# ---- O18 oracle-uncertain (36, NOT defects, not pinned) ----
for i in range(36):
    kind, turn = i % 6, i // 6
    if kind == 0:  # غلام: دسته‌ای با مجموعهٔ ردهٔ متفاوت
        case("O18", f"categorical-diff-{i}",
             "t=table(categorical({'a';'b'}),"
             "categorical({'c';'d'}),'VariableNames',{'A','B'});"
             "t2=rows2vars(t);y=class(t2.Var1);", "categorical")
    elif kind == 1:  # غلام: متغیر جدول تودرتو در بازجهت‌گیری
        case("O18", f"nested-{i}",
             ["u=table([1;2],'VariableNames',{'X'});"
              "t=table(u,[3;4],'VariableNames',{'N','B'});"
              "t2=rows2vars(t);y=class(t2.Var1);",
              "u=table([1;2],'VariableNames',{'X'});"
              "v=table([3;4],'VariableNames',{'X'});"
              "t=table(u,v,'VariableNames',{'N','M'});"
              "t2=rows2vars(t);y=class(t2.Var1);"][turn % 2],
             ["cell", "table"][turn % 2])
    elif kind == 2:  # غلام: جدول تهی و صفرسطری
        case("O18", f"empty-{i}",
             ["t=table();t2=rows2vars(t);y=size(t2);",
              "t=table('Size',[0 2],'VariableTypes',"
              "{'double','double'},'VariableNames',{'A','B'});"
              "t2=rows2vars(t);y=size(t2);"][turn % 2],
             [((0.0, 1.0),), ((2.0, 1.0),)][turn % 2])
    elif kind == 3:  # غلام: املای دقیق اصلاح نام‌های نشانه‌دار و تکراری
        case("O18", f"modify-spelling-{i}",
             ["t=table([1;2],'VariableNames',{'A'},"
              "'RowNames',{'a-b','z'});t2=rows2vars(t);"
              "y=t2.Properties.VariableNames;",
              "t=table({'Smith';'Smith'},[3;4],"
              "'VariableNames',{'Name','B'});"
              "t2=rows2vars(t,'VariableNamesSource','Name');"
              "y=t2.Properties.VariableNames;"][turn % 2],
             [names("OriginalVariableNames", "a_b", "z"),
              names("OriginalVariableNames", "Smith",
                    "Smith_1")][turn % 2])
    elif kind == 4:  # غلام: DataVariables با pattern
        case("O18", f"pattern-{i}",
             "t=table([1;2],[3;4],'VariableNames',"
             "{'Alpha','Beta'});"
             "t2=rows2vars(t,'DataVariables',"
             "'A'+wildcardPattern);"
             "y=t2.OriginalVariableNames;", colnames("Alpha"))
    else:  # غلام: فرضیه‌های خطا که شاهد زنده ندارند
        case("O18", f"error-hypotheses-{i}",
             ["t=table({'Smith';'Johnson'},[3;4],"
              "'VariableNames',{'Name','B'});"
              "t2=rows2vars(t,'VariableNamesSource','Name',"
              "'DataVariables',{'Name','B'});y=size(t2);",
              "t=table([1;2],'VariableNames',{'A'});"
              "t2=rows2vars(t,'VariableNamingRule','bogus');"
              "y=size(t2);",
              "y=rows2vars([1 2;3 4]);"][turn % 3],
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
        ("t=table([1;2],[3;4],'VariableNames',{'A','B'});"
         "t2=rows2vars(t,'DataVariables',vartype('numeric'));"
         "y=t2.OriginalVariableNames;",
         "X24 documented subscript object selects A,B; "
         "Taraz errors"),
        ("t=table(int32([1;2]),int32([3;4]),"
         "'VariableNames',{'A','B'});t2=rows2vars(t);"
         "y=class(t2.Var1);",
         "X25 documented concatenation keeps 'int32'; "
         "Taraz gives 'double'"),
        ("y=class([int32(1);int32(2)]);",
         "concatenation itself keeps class in Taraz: 'int32'"),
        ("t=table([1;2],[3;4],'VariableNames',{'A','B'},"
         "'RowNames',{'Smith','Johnson'});t2=rows2vars(t);"
         "y=t2.Properties.VariableNames;",
         "row names become variable names: "
         "OriginalVariableNames, Smith, Johnson")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
