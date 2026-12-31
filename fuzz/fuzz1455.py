#!/usr/bin/env python3
# Gholam: فازینگ هدفمند گام ۱۴۵۵ — سطح جدول مجاور convertvars
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))))
"""Step 1455 targeted fuzz (Lane 4): table variable manipulation
adjacent to convertvars -- renamevars / movevars / splitvars /
mergevars / vartype selectors.  Why this family: lane 1 is fixing
X20 string(cell) and X21 convertvars type names this run, so this
lane probes the documented table-variable surface right next to
convertvars without re-pinning X20/X21.  No fixes; mr.py and ext
untouched, nothing committed by this lane.

Documented wants (MathWorks reference read this run): renamevars
(T,vars,newNames) with vars by name / string array / position /
logical; movevars Before/After by name, position, logical or
string array; splitvars splits every multicolumn variable by
default, names A_1, A_2, ..., NewVariableNames flat for one
variable and one cell of names per variable for several, nested
table variables split into their own variable names; mergevars
default merged name VarN at the merged position, NewVariableName,
MergeAsTable true merges into a nested table variable (the
documented route for variables of different types); vartype(type)
selects variables by type in T(:,S) and T{:,S}; a char matrix is
a table variable whose rows are the table rows (documented
example table(['M';'M';'F'],[27;52;31],...,'VariableNames',
{'Gender','Age','Height'}) is 3x3).  GNU Octave has no table
type in core and no octave binary is on this machine this run,
so the differential below reports that plainly and the oracle is
the MathWorks documentation.

  E16  green adjacent surface (144): rename/move/split/merge/
       vartype documented forms, timetable forms, nested-table
       variable construction and split.
  X22  REAL DEFECT: char matrix as a table variable.  Taraz
       counts a char variable as 1 row, so the documented
       Gender/Age example errors and a lone char variable
       reports height 1 instead of its row count; vartype('char')
       is unreachable for the same reason.
  X23  REAL DEFECT: mergevars 'MergeAsTable',true is rejected
       as unsupported although nested table variables exist in
       Taraz (E16) and splitvars already splits them.
  O17  oracle-uncertain (36, counted, never pinned): renamevars
       function-handle form (not in the reference syntax),
       movevars onto its own location, splitvars of categorical
       / cell variables, exact collision-renaming form, class
       of a vartype subscript, error-vs-result hypotheses for
       mixed-type merge without MergeAsTable, flat
       NewVariableNames for several variables, duplicate rename.
"""
import shutil
import subprocess
from collections import Counter

import mr

# غلام: تفاضلی Octave؛ این اجرا باینری Octave روی ماشین نیست
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(exist('renamevars'))", "0"),
    ("disp(exist('movevars'))", "0"),
    ("disp(exist('splitvars'))", "0"),
    ("disp(exist('mergevars'))", "0"),
    ("disp(exist('vartype'))", "0"),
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


SETS = [("A", "B", "C", "D"), ("X", "Y", "Z", "W"),
        ("Age", "Height", "Weight", "Score"),
        ("a1", "b2", "c3", "d4")]


def base(ns, n=4):  # غلام: جدول پایه با نام‌های داده‌شده
    cols = ",".join("[%d;%d]" % (10 * (i + 1), 10 * (i + 1) + 1)
                    for i in range(n))
    return ("t=table(%s,'VariableNames',{%s});"
            % (cols, ",".join("'%s'" % s for s in ns[:n])))


# ---- E16 documented adjacent surface (144, must stay green) ----
for i in range(144):
    kind, turn = i % 12, i // 12
    ns = SETS[turn % 4]
    a, b, c, d = ns
    if kind == 0:  # غلام: renamevars تک‌متغیر با نام و رشته و موقعیت
        src, want = [
            (base(ns) + f"t2=renamevars(t,'{a}','New');"
             "y=t2.Properties.VariableNames;",
             names("New", b, c, d)),
            (base(ns) + f't2=renamevars(t,"{b}","New");'
             "y=t2.Properties.VariableNames;",
             names(a, "New", c, d)),
            (base(ns) + "t2=renamevars(t,3,'New');"
             "y=t2.Properties.VariableNames;",
             names(a, b, "New", d)),
            (base(ns) + f"t2=renamevars(t,'{d}','{d} units');"
             "y=t2.Properties.VariableNames;",
             names(a, b, c, d + " units")),
        ][turn % 4]
        case("E16", f"rename-one-{i}", src, want)
    elif kind == 1:  # غلام: renamevars چندمتغیر سلول و رشته و منطقی
        src, want = [
            (base(ns) + f"t2=renamevars(t,{{'{a}','{c}'}},"
             "{'P','Q'});y=t2.Properties.VariableNames;",
             names("P", b, "Q", d)),
            (base(ns) + f't2=renamevars(t,["{a}" "{b}"],'
             '["P" "Q"]);y=t2.Properties.VariableNames;',
             names("P", "Q", c, d)),
            (base(ns) + "t2=renamevars(t,[true false true false],"
             "{'P','Q'});y=t2.Properties.VariableNames;",
             names("P", b, "Q", d)),
            (base(ns) + "t2=renamevars(t,[2 4],{'P','Q'});"
             "y=t2.Properties.VariableNames;",
             names(a, "P", c, "Q")),
        ][turn % 4]
        case("E16", f"rename-many-{i}", src, want)
    elif kind == 2:  # غلام: movevars با Before و After و گزیننده‌ها
        src, want = [
            (base(ns) + f"t2=movevars(t,'{d}','Before','{a}');"
             "y=t2.Properties.VariableNames;", names(d, a, b, c)),
            (base(ns) + f"t2=movevars(t,'{a}','After','{d}');"
             "y=t2.Properties.VariableNames;", names(b, c, d, a)),
            (base(ns) + "t2=movevars(t,[3 4],'Before',1);"
             "y=t2.Properties.VariableNames;", names(c, d, a, b)),
            (base(ns) + "t2=movevars(t,"
             "[false false true true],'After',1);"
             "y=t2.Properties.VariableNames;", names(a, c, d, b)),
        ][turn % 4]
        case("E16", f"move-{i}", src, want)
    elif kind == 3:  # غلام: splitvars پیش‌فرض و نام‌های A_1 و A_2
        w = 2 + turn % 3
        row = " ".join(str(k + 1) for k in range(w))
        row2 = " ".join(str(k + 11) for k in range(w))
        src, want = [
            (f"t=table([{row};{row2}],'VariableNames',{{'{a}'}});"
             "t2=splitvars(t);y=t2.Properties.VariableNames;",
             names(*["%s_%d" % (a, k + 1) for k in range(w)])),
            (f"t=table([{row};{row2}],[5;6],"
             f"'VariableNames',{{'{a}','{b}'}});"
             f"t2=splitvars(t,'{a}');"
             "y=t2.Properties.VariableNames;",
             names(*(["%s_%d" % (a, k + 1) for k in range(w)]
                     + [b]))),
            (f"t=table([{row};{row2}],[5;6],"
             f"'VariableNames',{{'{a}','{b}'}});"
             "t2=splitvars(t,1);y=t2.Properties.VariableNames;",
             names(*(["%s_%d" % (a, k + 1) for k in range(w)]
                     + [b]))),
            (f"t=table([5;6],[{row};{row2}],"
             f"'VariableNames',{{'{a}','{b}'}});"
             "t2=splitvars(t,[false true]);"
             "y=t2.Properties.VariableNames;",
             names(a, *["%s_%d" % (b, k + 1)
                        for k in range(w)])),
        ][turn % 4]
        case("E16", f"split-default-{i}", src, want)
    elif kind == 4:  # غلام: splitvars با NewVariableNames تخت و تودرتو
        src, want = [
            ("t=table([1 2;3 4],'VariableNames',{'A'});"
             "t2=splitvars(t,'A','NewVariableNames',{'X','Y'});"
             "y=t2.Properties.VariableNames;", names("X", "Y")),
            ('t=table([1 2;3 4],\'VariableNames\',{\'A\'});'
             't2=splitvars(t,\'A\',\'NewVariableNames\',["X" "Y"]);'
             "y=t2.Properties.VariableNames;", names("X", "Y")),
            ("t=table([1 2;3 4],[5 6;7 8],"
             "'VariableNames',{'A','B'});"
             "t2=splitvars(t,{'A','B'},'NewVariableNames',"
             "{{'X','Y'},{'P','Q'}});"
             "y=t2.Properties.VariableNames;",
             names("X", "Y", "P", "Q")),
            ("t=table([1 2;3 4],[5;6],'VariableNames',{'A','B'});"
             "t2=splitvars(t,{'A'},'NewVariableNames',"
             "{{'X','Y'}});y=t2.Properties.VariableNames;",
             names("X", "Y", "B")),
        ][turn % 4]
        case("E16", f"split-names-{i}", src, want)
    elif kind == 5:  # غلام: splitvars روی رشته و تاریخ و جدول تودرتو
        src, want = [
            ('t=table(["a" "b";"c" "d"],\'VariableNames\',{\'A\'});'
             "t2=splitvars(t);y=t2.Properties.VariableNames;",
             names("A_1", "A_2")),
            ("t=table([datetime(2024,1,1) datetime(2024,1,2);"
             "datetime(2024,2,1) datetime(2024,2,2)],"
             "'VariableNames',{'A'});t2=splitvars(t);"
             "y=t2.Properties.VariableNames;",
             names("A_1", "A_2")),
            ("u=table([1;2],[3;4],'VariableNames',{'B','C'});"
             "t=table([9;8],u,'VariableNames',{'A','BC'});"
             "t2=splitvars(t,'BC');"
             "y=t2.Properties.VariableNames;",
             names("A", "B", "C")),
            ("u=table([1;2],[3;4],'VariableNames',{'B','C'});"
             "t=table([9;8],u,'VariableNames',{'A','BC'});"
             "y=class(t.BC);", "table"),
        ][turn % 4]
        case("E16", f"split-types-{i}", src, want)
    elif kind == 6:  # غلام: mergevars نام پیش‌فرض VarN در جای ادغام
        src, want = [
            (base(ns) + f"t2=mergevars(t,{{'{b}','{d}'}});"
             "y=t2.Properties.VariableNames;",
             names(a, "Var2", c)),
            (base(ns) + f"t2=mergevars(t,{{'{a}','{b}'}});"
             "y=t2.Properties.VariableNames;",
             names("Var1", c, d)),
            (base(ns) + "t2=mergevars(t,[2 4]);"
             "y=t2.Properties.VariableNames;",
             names(a, "Var2", c)),
            (base(ns) + "t2=mergevars(t,"
             "[false true false true]);"
             "y=t2.Properties.VariableNames;",
             names(a, "Var2", c)),
        ][turn % 4]
        case("E16", f"merge-default-{i}", src, want)
    elif kind == 7:  # غلام: mergevars نام و مقدار و ترتیب و چندستونی
        src, want = [
            (base(ns) + f"t2=mergevars(t,{{'{b}','{c}'}},"
             "'NewVariableName','BC');"
             "y=t2.Properties.VariableNames;",
             names(a, "BC", d)),
            (base(ns) + f"t2=mergevars(t,{{'{c}','{b}'}});"
             "y=t2.Var2;", ((30.0, 20.0), (31.0, 21.0))),
            ("t=table([1 2;3 4],[5;6],'VariableNames',{'A','B'});"
             "t2=mergevars(t,{'A','B'});y=t2.Var1;",
             ((1.0, 2.0, 5.0), (3.0, 4.0, 6.0))),
            ('t=table(["a";"b"],["c";"d"],'
             "'VariableNames',{'A','B'});"
             "t2=mergevars(t,{'A','B'});y=t2.Var1;",
             ("#str", (("a", "c"), ("b", "d")))),
        ][turn % 4]
        case("E16", f"merge-values-{i}", src, want)
    elif kind == 8:  # غلام: vartype عددی و منطقی و رشته و سلول‌متنی
        big = ("t=table([1;2],int32([3;4]),single([5;6]),"
               "[true;false],{'a';'b'},[\"x\";\"y\"],"
               "categorical({'a';'b'}),datetime(2024,1,[1;2]),"
               "duration([1;2],0,0),'VariableNames',"
               "{'A','B','C','D','E','F','G','H','I'});")
        src, want = [
            (big + "y=t(:,vartype('numeric'))"
             ".Properties.VariableNames;", names("A", "B", "C")),
            (big + "y=t(:,vartype('logical'))"
             ".Properties.VariableNames;", names("D")),
            (big + "y=t(:,vartype('string'))"
             ".Properties.VariableNames;", names("F")),
            (big + "y=t(:,vartype('cellstr'))"
             ".Properties.VariableNames;", names("E")),
        ][turn % 4]
        case("E16", f"vartype-basic-{i}", src, want)
    elif kind == 9:  # غلام: vartype نوع‌های مشخص و استخراج آکولادی
        big = ("t=table([1;2],int32([3;4]),single([5;6]),"
               "categorical({'a';'b'}),datetime(2024,1,[1;2]),"
               "duration([1;2],0,0),"
               "calendarDuration([1;2],0,0),'VariableNames',"
               "{'A','B','C','D','E','F','G'});")
        src, want = [
            (big + "y=t(:,vartype('categorical'))"
             ".Properties.VariableNames;", names("D")),
            (big + "y=t(:,vartype('datetime'))"
             ".Properties.VariableNames;", names("E")),
            (big + "y=t(:,vartype('int32'))"
             ".Properties.VariableNames;", names("B")),
            (base(ns, 2) + "y=t{:,vartype('numeric')};",
             ((10.0, 20.0), (11.0, 21.0))),
        ][turn % 4]
        case("E16", f"vartype-types-{i}", src, want)
    elif kind == 10:  # غلام: صورت‌های timetable همین خانواده
        tt = ("tt=timetable(seconds([1;2]),[1;2],[3;4],"
              "'VariableNames',{'A','B'});")
        src, want = [
            (tt + "tt2=renamevars(tt,'A','X');"
             "y=tt2.Properties.VariableNames;", names("X", "B")),
            (tt + "tt2=movevars(tt,'B','Before','A');"
             "y=tt2.Properties.VariableNames;", names("B", "A")),
            ("tt=timetable(seconds([1;2]),[1 2;3 4],"
             "'VariableNames',{'A'});tt2=splitvars(tt,'A');"
             "y=tt2.Properties.VariableNames;",
             names("A_1", "A_2")),
            (tt + "tt2=mergevars(tt,{'A','B'});"
             "y=tt2.Properties.VariableNames;", names("Var1")),
        ][turn % 4]
        case("E16", f"timetable-{i}", src, want)
    else:  # غلام: رفت‌وبرگشت split و merge و MergeAsTable نادرست
        src, want = [
            (base(ns) + f"t2=mergevars(t,{{'{b}','{c}'}},"
             "'MergeAsTable',false);"
             "y=t2.Properties.VariableNames;",
             names(a, "Var2", d)),
            ("t=table([1 2;3 4],[5;6],'VariableNames',{'A','B'});"
             "t2=splitvars(t,'A');"
             "t3=mergevars(t2,{'A_1','A_2'},"
             "'NewVariableName','A');y=t3.A;",
             ((1.0, 2.0), (3.0, 4.0))),
            (base(ns) + f't2=movevars(t,["{c}" "{d}"],'
             f'"Before","{a}");y=t2.Properties.VariableNames;',
             names(c, d, a, b)),
            (base(ns) + f"t2=renamevars(t,'{a}','1st');"
             "y=t2.Properties.VariableNames;",
             names("1st", b, c, d)),
        ][turn % 4]
        case("E16", f"roundtrip-{i}", src, want)

# ---- X22 REAL DEFECT: char matrix table variable (36) ----
for i in range(36):
    kind, turn = i % 6, i // 6
    g = ["['M';'F']", "['M';'M';'F']", "['ab';'cd']",
         "['ab';'cd';'ef']", "['a';'b']", "['xy';'zw']"][turn]
    rows = g.count(";") + 1
    nums = "[" + ";".join(str(k + 1) for k in range(rows)) + "]"
    if kind == 0:  # غلام: مثال مستند Gender و Age
        case("X22", f"char-construct-{i}",
             f"t=table({g},{nums},'VariableNames',"
             "{'Gender','Age'});y=size(t);",
             ((float(rows), 2.0),))
    elif kind == 1:  # غلام: ترتیب برعکس هم باید بسازد
        case("X22", f"char-construct-rev-{i}",
             f"t=table({nums},{g},'VariableNames',"
             "{'Age','Gender'});y=t.Properties.VariableNames;",
             names("Age", "Gender"))
    elif kind == 2:  # غلام: متغیر char تنها ارتفاعش شمار سطرهاست
        case("X22", f"char-height-{i}",
             f"t=table({g},'VariableNames',{{'ID'}});y=height(t);",
             ((float(rows),),))
    elif kind == 3:  # غلام: کلاس و اندازهٔ متغیر char
        case("X22", f"char-class-{i}",
             f"t=table({g},{nums},'VariableNames',"
             "{'ID','A'});y=class(t.ID);", "char")
    elif kind == 4:  # غلام: vartype char باید همان متغیر را بدهد
        case("X22", f"char-vartype-{i}",
             f"t=table({nums},{g},'VariableNames',"
             "{'A','ID'});y=t(:,vartype('char'))"
             ".Properties.VariableNames;", names("ID"))
    else:  # غلام: rename و move روی جدول دارای متغیر char
        case("X22", f"char-rename-move-{i}",
             f"t=table({g},{nums},'VariableNames',"
             "{'Gender','Age'});"
             "t2=movevars(renamevars(t,'Gender','Sex'),"
             "'Age','Before','Sex');"
             "y=t2.Properties.VariableNames;",
             names("Age", "Sex"))

# ---- X23 REAL DEFECT: mergevars MergeAsTable true (36) ----
for i in range(36):
    kind, turn = i % 6, i // 6
    ns = SETS[turn % 4]
    a, b, c, d = ns
    if kind == 0:  # غلام: کلاس متغیر ادغام‌شده جدول تودرتو است
        case("X23", f"mergeastable-class-{i}",
             base(ns) + f"t2=mergevars(t,{{'{b}','{c}'}},"
             "'MergeAsTable',true);y=class(t2.Var2);", "table")
    elif kind == 1:  # غلام: نام‌های داخلی جدول تودرتو حفظ می‌شوند
        case("X23", f"mergeastable-names-{i}",
             base(ns) + f"t2=mergevars(t,{{'{b}','{c}'}},"
             "'MergeAsTable',true,'NewVariableName','BC');"
             "y=t2.BC.Properties.VariableNames;", names(b, c))
    elif kind == 2:  # غلام: مقدارهای داخلی جدول تودرتو
        case("X23", f"mergeastable-values-{i}",
             base(ns) + f"t2=mergevars(t,{{'{b}','{c}'}},"
             "'MergeAsTable',true,'NewVariableName','BC');"
             f"y=t2.BC.{c};", ((30.0,), (31.0,)))
    elif kind == 3:  # غلام: نوع‌های متفاوت، کاربرد مستند اصلی
        case("X23", f"mergeastable-mixed-{i}",
             "t=table([1;2],[\"a\";\"b\"],[true;false],"
             "'VariableNames',{'A','B','C'});"
             "t2=mergevars(t,{'A','B'},'MergeAsTable',true,"
             "'NewVariableName','AB');"
             "y=t2.AB.Properties.VariableNames;",
             names("A", "B"))
    elif kind == 4:  # غلام: صورت Name=Value و timetable
        case("X23", f"mergeastable-syntax-{i}",
             [base(ns) + f"t2=mergevars(t,{{'{a}','{b}'}},"
              "MergeAsTable=true);y=class(t2.Var1);",
              "tt=timetable(seconds([1;2]),[1;2],[3;4],"
              "'VariableNames',{'A','B'});"
              "tt2=mergevars(tt,{'A','B'},'MergeAsTable',true);"
              "y=class(tt2.Var1);"][turn % 2], "table")
    else:  # غلام: رفت‌وبرگشت با splitvars نام‌های داخلی را برگرداند
        case("X23", f"mergeastable-roundtrip-{i}",
             base(ns) + f"t2=mergevars(t,{{'{b}','{c}'}},"
             "'MergeAsTable',true,'NewVariableName','BC');"
             "t3=splitvars(t2,'BC');"
             "y=t3.Properties.VariableNames;", names(a, b, c, d))

# ---- O17 oracle-uncertain (36, NOT defects, not pinned) ----
for i in range(36):
    kind, turn = i % 6, i // 6
    ns = SETS[turn % 4]
    a, b, c, d = ns
    if kind == 0:  # غلام: renamevars با دستگیرهٔ تابع در مرجع نیست
        case("O17", f"rename-fun-{i}",
             base(ns) + "t2=renamevars(t,@(x) upper(x));"
             "y=t2.Properties.VariableNames;",
             names(a.upper(), b.upper(), c.upper(), d.upper()))
    elif kind == 1:  # غلام: movevars روی جای خودش
        case("O17", f"move-self-{i}",
             base(ns) + f"t2=movevars(t,'{b}','Before','{b}');"
             "y=t2.Properties.VariableNames;", names(a, b, c, d))
    elif kind == 2:  # غلام: splitvars متغیر دسته‌ای چندستونی
        case("O17", f"split-categorical-{i}",
             "t=table(categorical({'a','b';'c','d'}),"
             "'VariableNames',{'A'});t2=splitvars(t);"
             "y=t2.Properties.VariableNames;",
             names("A_1", "A_2"))
    elif kind == 3:  # غلام: splitvars متغیر سلولی و برخورد نام دقیق
        case("O17", f"split-cell-collision-{i}",
             ["t=table({[1 2];[3 4]},'VariableNames',{'A'});"
              "t2=splitvars(t);y=t2.Properties.VariableNames;",
              "t=table([1 2;3 4],[5;6],"
              "'VariableNames',{'A','A_1'});"
              "t2=splitvars(t,'A');"
              "y=t2.Properties.VariableNames;"][turn % 2],
             [names("A_1", "A_2"),
              names("A_1_1", "A_2", "A_1")][turn % 2])
    elif kind == 4:  # غلام: کلاس گزینندهٔ vartype
        case("O17", f"vartype-class-{i}",
             "y=class(vartype('numeric'));",
             "matlab.internal.tabular.DataTypeSubscript")
    else:  # غلام: فرضیه‌های خطا که شاهد زنده ندارند
        case("O17", f"error-hypotheses-{i}",
             ["t=table([1;2],[\"a\";\"b\"],"
              "'VariableNames',{'A','B'});"
              "t2=mergevars(t,{'A','B'});y=class(t2.Var1);",
              "t=table([1 2;3 4],[5 6;7 8],"
              "'VariableNames',{'A','B'});"
              "t2=splitvars(t,{'A','B'},'NewVariableNames',"
              "{'X','Y','P','Q'});"
              "y=t2.Properties.VariableNames;",
              base(ns) + f"t2=renamevars(t,'{a}','{b}');"
              "y=t2.Properties.VariableNames;"][turn % 3],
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
        ("t=table(['M';'F'],[27;31],'VariableNames',"
         "{'Gender','Age'});y=size(t);",
         "X22 documented 2x2 table; Taraz errors (char=1 row)"),
        ("t=table(['ab';'cd'],'VariableNames',{'ID'});"
         "y=height(t);",
         "X22 documented height 2; Taraz gives 1"),
        ("t=table([1;2],[3;4],'VariableNames',{'A','B'});"
         "t2=mergevars(t,{'A','B'},'MergeAsTable',true);"
         "y=class(t2.Var1);",
         "X23 documented nested 'table'; Taraz rejects"),
        ("u=table([1;2],[3;4],'VariableNames',{'B','C'});"
         "t=table([9;8],u,'VariableNames',{'A','BC'});"
         "y=class(t.BC);",
         "nested table variable exists in Taraz: 'table'")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
