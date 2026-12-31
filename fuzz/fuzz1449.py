#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1449 differential fuzzer: D05 re-adjudicated (Lane 4).

No fixes; mr.py and ext untouched.  Lane 1 is concurrently fixing
X18/X19 in mr.py, so the primary rerun below only claims the D05
count; its total may move under lane 1.

D05 (step 1320, 42 cases) claimed convertCharsToStrings /
convertStringsToChars convert inside mixed cell arrays, structs
and tables.  Step 1429 already retired it as oracle error; this
run re-adjudicates independently, like D10/D19 in step 1443, and
the verdict stands.  Documented MathWorks semantics (references
read this run, R2026b): convertStringsToChars converts only a
string array, "If A has any other data type, then B is identical
to A"; convertCharsToStrings is the mirror (char vector -> string
scalar, multi-row char -> string column, cell array of character
vectors -> same-size string array, anything else unaltered).  A
mixed cell, a struct and a table are other data types.  Recursion
into containers is convertContainedStringsToChars only; tables
are not recursed into even by that form (MathWorks Answers
R2025b), the table route is convertvars.  There is no plain
convertLike function in MATLAB either: the name in the function
list is the matlab.net.http.HeaderField method, so exist == 0 in
Taraz is correct.  Octave 8.4.0 has none of the convert* string
functions (exist 0) and agrees iscellstr accepts a multi-row
char element.

V05 is the original 42 D05 shapes with documented wants and must
be 42/42 green.  Adjacent documented surface probed fresh:
  E15  green (48): char of string/cellstr/categorical arrays is
       a padded multi-row char matrix (checked by size/double/
       row access, not display), cellstr of char matrix/string
       array with missing/categorical, string of numeric/
       logical/categorical/datetime directly, contained missing
       string -> 1x0 char in cell and struct, unaltered other
       types (logical/duration/string/Map), convertvars working
       names (double/logical/string/categorical/datetime from
       text/cellstr) and selectors (position, logical, @iscell,
       vartype) and the @int32 handle route, iscellstr/
       isStringScalar, exist('convertLike') == 0, cast 'like'.
  X20  REAL DEFECT, proven: string(cell) rejects every non-text
       element.  Documented: "Every element of a cell array must
       be convertible to a 1-by-1 string" and {137,'foo'} ->
       ["137","foo"]; Taraz errors for numeric, logical,
       datetime, duration, categorical and integer elements,
       although string() of each directly works (E15).
  X21  REAL DEFECT, proven: convertvars rejects documented
       dataType names.  The reference table lists "single",
       "int8".."int64", "uint8".."uint64", "cell",
       "calendarDuration" and the text adds "char" (example:
       convertvars(T1,@isnumeric,"int32")); Taraz rejects all
       twelve names although every class exists in Taraz and
       the @int32 handle route works.  Only double/logical/
       string/cellstr/categorical/datetime/duration names work.
  O16  oracle-uncertain (24, counted, never pinned): convertvars
       with a cell array of per-variable types (documented
       route for differing types is VariableTypes since R2024b,
       not convertvars), string of a cell holding a numeric
       vector / [] / a nested cell, multi-row char element in
       convertCharsToStrings (O13), empty string-array shape
       after conversion (O13).
"""
import contextlib
import importlib.util
import io
import shutil
import subprocess
from collections import Counter

import numpy as np

import mr

# غلام: بازاجرای عین fuzz1320 برای شمار D05 با اوراکل قدیمی
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)
print("primary rerun fuzz1320: cases=%d elements=%d mismatches=%d"
      % (_f.CASES, _f.ELEMENTS, len(_f.MISMATCHES)))
print("D05 with step-1320 oracle:", _f.BY_CLS.get("D05", 0))
# غلام: تفاضلی Octave؛ سطح تبدیل رشته‌ای در Octave نیست
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(exist('convertCharsToStrings'))", "0"),
    ("disp(exist('convertStringsToChars'))", "0"),
    ("disp(exist('convertContainedStringsToChars'))", "0"),
    ("disp(iscellstr({['ab';'cd'],'ef'}))", "1"),
    ("disp(size(char({'ab','c'})))", "2 2"),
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
    print("octave: absent; MathWorks documented oracle used")

norm, q, dq, same = _f.norm, _f.q, _f.dq, _f.same
NUMC, S, SCOL = _f.NUMC, _f.S, _f.SCOL
SEED = 14491449
rng = np.random.default_rng(SEED)
WORDS = _f.WORDS
CASES = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()
TOTALS = Counter()


def word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


def case(cls, label, src, want):  # غلام: یک مورد با want مستند
    global CASES
    CASES += 1
    TOTALS[cls] += 1
    if cls.startswith(("E", "V")):
        GREEN[cls] += 1
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        MISMATCHES.append((cls, label, src,
                           "ERROR: " + str(e)[:90], repr(want)[:90]))
        BY_CLS[cls] += 1
        return
    if not same(got, want):
        MISMATCHES.append((cls, label, src, repr(got)[:90],
                           repr(want)[:90]))
        BY_CLS[cls] += 1


# ---- V05: original D05 shapes, documented wants (42) ----
for i in range(42):
    kind = i % 7
    a, b = word(), word()
    if kind == 0:  # غلام: سلول آمیخته دست‌نخورده می‌ماند
        case("V05", f"mixedcell-class-{i}",
             f"c=convertCharsToStrings({{{q(a)},1}});y=class(c{{1}});",
             "char")
    elif kind == 1:
        case("V05", f"mixedcell-val-{i}",
             f"c=convertCharsToStrings({{{q(a)},1}});y=c{{1}};", a)
    elif kind == 2:  # غلام: سلول تو در تو هم تبدیل نمی‌شود
        case("V05", f"nestedcell-{i}",
             f"c=convertCharsToStrings({{{{{q(a)}}},1}});"
             "y=class(c{1}{1});", "char")
    elif kind == 3:  # غلام: ساختار نوع دیگر است، عیناً برمی‌گردد
        case("V05", f"struct-{i}",
             f"s=convertCharsToStrings(struct('f',{q(a)},'n',1));"
             "y=class(s.f);", "char")
    elif kind == 4:  # غلام: جهت برعکس هم سلول آمیخته را نمی‌چرخاند
        case("V05", f"mixedcell-chars-{i}",
             f"c=convertStringsToChars({{{dq(a)},1}});"
             "y=class(c{1});", "string")
    elif kind == 5:
        case("V05", f"struct-chars-{i}",
             f"s=convertStringsToChars(struct('f',{dq(a)}));"
             "y=class(s.f);", "string")
    else:  # غلام: جدول هم دست‌نخورده؛ مسیر درست convertvars است
        case("V05", f"table-chars-{i}",
             f"t=convertStringsToChars(table([{dq(a)};{dq(b)}]));"
             "y=class(t.Var1);", "string")

# ---- E15 documented adjacent surface (48, must stay green) ----
for i in range(48):
    kind, turn = i % 12, i // 12
    a, b = word(), word()
    if kind == 0:  # غلام: ‏char آرایهٔ رشته‌ای ماتریس پددار چندسطری است
        case("E15", f"char-stringarr-{i}",
             [f"y=double(char([{dq(a[:2])} {dq(b[:1])}]));",
              f"c=char({{{q(a[:2])},{q(b[:1])}}});y=c(2,:);",
              f"y=size(char({q(a[:2])},{q(b[:1])}));",
              "y=char([72 105]);"][turn],
             [((ord(a[0]), ord(a[1])), (ord(b[0]), 32)),
              b[:1] + " ", ((2.0, 2.0),), "Hi"][turn])
    elif kind == 1:  # غلام: ‏cellstr از ماتریس و رشتهٔ گمشده و دسته‌ای
        case("E15", f"cellstr-forms-{i}",
             ["y=cellstr(['ab ';'c  ']);",
              f"c=cellstr([{dq(a)} string(missing)]);y=c{{2}};",
              f"y=cellstr(categorical({{{q(a)},{q(b)}}}));",
              f"y=cellstr({dq(a)});"][turn],
             [("#cell", (("ab",), ("c",))), "",
              ("#cell", ((a, b),)), ("#cell", ((a,),))][turn])
    elif kind == 2:  # غلام: ‏string مستقیم روی نوع‌های دیگر کار می‌کند
        case("E15", f"string-direct-{i}",
             ["y=string([1 2.5]);", "y=string(true);",
              f"y=string(categorical({{{q(a)},{q(b)}}}));",
              "y=string(datetime(2024,1,2));"][turn],
             [S(["1", "2.5"]), S(["true"]), S([a, b]),
              S(["02-Jan-2024"])][turn])
    elif kind == 3:  # غلام: رشتهٔ گمشدهٔ contained نویسهٔ ۱×۰ می‌شود
        case("E15", f"contained-missing-{i}",
             ["c=convertContainedStringsToChars("
              "{string(missing),1});y=size(c{1});",
              "s=convertContainedStringsToChars("
              "struct('f',string(missing)));y=size(s.f);",
              f"c=convertContainedStringsToChars("
              f"{{[{dq(a)} string(missing)],1}});y=c{{1}}{{2}};",
              "y=size(convertStringsToChars(string(missing)));"
              ][turn],
             [((1.0, 0.0),), ((1.0, 0.0),), "",
              ((1.0, 0.0),)][turn])
    elif kind == 4:  # غلام: نوع‌های دیگر در هر سه تابع عیناً برمی‌گردند
        case("E15", f"unaltered-{i}",
             ["y=class(convertCharsToStrings(true));",
              "y=class(convertStringsToChars(duration(1,0,0)));",
              f"y=convertCharsToStrings({dq(a)});",
              f"y=class(convertContainedStringsToChars("
              f"containers.Map('k',{dq(a)})));"][turn],
             ["logical", "duration", S([a]),
              "containers.Map"][turn])
    elif kind == 5:  # غلام: نام‌های کاری convertvars و مسیر دستگیره
        case("E15", f"convertvars-ok-{i}",
             ["t=convertvars(table([1;2]),'Var1','double');"
              "y=class(t.Var1);",
              "t=convertvars(table([1;0]),'Var1','logical');"
              "y=t.Var1;",
              "t=convertvars(table([1;2]),'Var1',@int32);"
              "y=class(t.Var1);",
              "t=convertvars(table({'2024-01-01';'2024-01-02'}),"
              "'Var1','datetime');y=class(t.Var1);"][turn],
             ["double", ((True,), (False,)), "int32",
              "datetime"][turn])
    elif kind == 6:  # غلام: گزیننده‌های vars در convertvars
        case("E15", f"convertvars-vars-{i}",
             [f"t=convertvars(table({{{q(a)};{q(b)}}}),1,'string');"
              "y=class(t.Var1);",
              f"t=convertvars(table({{{q(a)};{q(b)}}},[1;2]),"
              "[true false],'string');y=class(t.Var1);",
              f"t=convertvars(table({{{q(a)};{q(b)}}},[1;2]),"
              "@iscell,'string');y=class(t.Var1);",
              f"t=convertvars(table([{dq(a)};{dq(b)}]),"
              "vartype('string'),'categorical');y=class(t.Var1);"
              ][turn],
             ["string", "string", "string", "categorical"][turn])
    elif kind == 7:  # غلام: شناسایی نوع و نبود convertLike ساده
        case("E15", f"identify-{i}",
             [f"y=iscellstr({{{q(a)},''}});",
              f"y=isStringScalar({dq(a)});",
              "y=exist('convertLike');",
              "y=class(cast(1.5,'like',int8(0)));"][turn],
             [((True,),), ((True,),), NUMC([0]), "int8"][turn])
    elif kind == 8:  # غلام: سلول متنی خالص در string سبز است
        case("E15", f"string-textcell-{i}",
             [f"y=string({{{q(a)},{q(b)}}});",
              f"y=string({{{dq(a)},{q(b)}}});",
              f"y=ismissing(string({{string(missing),{q(a)}}}));",
              f"y=string({{{q(a)};{q(b)}}});"][turn],
             [S([a, b]), S([a, b]), ((True, False),),
              SCOL([a, b])][turn])
    elif kind == 9:  # غلام: ‏contained چندآرگومانی و تو در توی ساختار
        case("E15", f"contained-deep-{i}",
             [f"[u,v]=convertContainedStringsToChars({{{dq(a)}}},"
              f"struct('f',{dq(b)}));y=v.f;",
              f"s=struct('f',{{{{struct('g',{dq(a)})}}}});"
              "s=convertContainedStringsToChars(s);y=s.f{1}.g;",
              f"c=convertContainedStringsToChars("
              f"{{struct('f',{{{{{dq(a)},{dq(b)}}}}}),1}});"
              "y=c{1}.f{2};",
              f"c=convertContainedStringsToChars("
              f"{{[{dq(a[:2])};{dq(b[:1])}],1}});y=size(c{{1}});"
              ][turn],
             [b, a, b, ((2.0, 1.0),)][turn])
    elif kind == 10:  # غلام: ‏char و cellstr تهی و اسکالر
        case("E15", f"empty-scalar-{i}",
             ['y=size(char(""));', "y=class(char(''));",
              f"c=cellstr({dq(a)});y=size(c);",
              "y=size(char(''));"][turn],
             [((1.0, 0.0),), "char", ((1.0, 1.0),),
              ((1.0, 0.0),)][turn])
    else:  # غلام: رفت‌وبرگشت و کلاس خروجی‌های مستند
        case("E15", f"roundtrip-{i}",
             [f"y=convertStringsToChars(convertCharsToStrings("
              f"{{{q(a)},{q(b)}}}));",
              f"y=class(convertCharsToStrings({{{q(a)},{q(b)}}}));",
              f"t=convertvars(table([{dq(a)};{dq(b)}]),'Var1',"
              "'cellstr');y=t.Var1{2};",
              f"y=class(convertStringsToChars([{dq(a)} {dq(b)}]));"
              ][turn],
             [("#cell", ((a, b),)), "string", b, "cell"][turn])

# ---- X20 REAL DEFECT: string(cell) rejects non-text elements (24) ----
for i in range(24):
    kind, turn = i % 6, i // 6
    a = word()
    n = 100 + i
    if kind == 0:  # غلام: عنصر عددی در سلول، مثال خود سند
        case("X20", f"stringcell-numeric-{i}",
             [f"y=string({{{n},{q(a)}}});",
              f"y=string({{{n},2,3}});",
              f"s=string({{{n},{q(a)}}});y=s(1);",
              "y=size(string({" + str(n) + "," + q(a)
              + ";true," + q(a) + "}));"
              ][turn],
             [S([str(n), a]), S([str(n), "2", "3"]), S([str(n)]),
              ((2.0, 2.0),)][turn])
    elif kind == 1:  # غلام: عنصر منطقی و اعشاری
        case("X20", f"stringcell-logical-{i}",
             [f"y=string({{true,{q(a)}}});",
              f"y=string({{false,{q(a)}}});",
              f"y=string({{1.5,{q(a)}}});",
              f"y=string({{true,false}});"][turn],
             [S(["true", a]), S(["false", a]), S(["1.5", a]),
              S(["true", "false"])][turn])
    elif kind == 2:  # غلام: عنصر تاریخ و مدت
        case("X20", f"stringcell-datetime-{i}",
             ["y=string({datetime(2024,1,2),'x'});",
              "y=string({duration(1,0,0),'x'});",
              "y=string({datetime(2024,1,2)});",
              "y=string({duration(0,30,0)});"][turn],
             [S(["02-Jan-2024", "x"]), S(["01:00:00", "x"]),
              S(["02-Jan-2024"]), S(["00:30:00"])][turn])
    elif kind == 3:  # غلام: عنصر دسته‌ای و صحیح تایپ‌دار
        case("X20", f"stringcell-categorical-{i}",
             [f"y=string({{categorical({{{q(a)}}}),{q(a)}}});",
              f"y=string({{int8(3),{q(a)}}});",
              f"y=string({{uint16(7),{q(a)}}});",
              f"y=string({{single(2),{q(a)}}});"][turn],
             [S([a, a]), S(["3", a]), S(["7", a]),
              S(["2", a])][turn])
    elif kind == 4:  # غلام: آمیختهٔ چندنوعی در یک سلول
        case("X20", f"stringcell-mixed-{i}",
             [f"y=string({{{n},{q(a)},true}});",
              f"y=string({{true,{n},{dq(a)}}});",
              f"y=class(string({{{n},{q(a)}}}));",
              f"y=string({{{n};{q(a)}}});"][turn],
             [S([str(n), a, "true"]), S(["true", str(n), a]),
              "string", SCOL([str(n), a])][turn])
    else:  # غلام: عنصر عددی تنها و کنار گمشده
        case("X20", f"stringcell-solo-{i}",
             [f"y=string({{{n}}});",
              f"y=string({{string(missing),{n}}});",
              f"y=ismissing(string({{string(missing),{n}}}));",
              f"y=strlength(string({{{n},{q(a)}}}));"][turn],
             [S([str(n)]), ("#str", ((None, str(n)),)),
              ((True, False),),
              ((float(len(str(n))), float(len(a))),)][turn])

# ---- X21 REAL DEFECT: convertvars rejects documented names (24) ----
# غلام: دوازده نام مستند جدول مرجع، هر یک دو صورت
X21_NAMES = ["single", "int8", "int16", "int32", "int64", "uint8",
             "uint16", "uint32", "uint64", "char",
             "calendarDuration", "cell"]
for i, name in enumerate(X21_NAMES):
    for turn in range(2):
        if name == "char":
            src = ("t=convertvars(table([\"ab\";\"c\"]),'Var1',"
                   f"{q(name) if turn == 0 else dq(name)});"
                   "y=class(t.Var1);")
        elif name == "cell":
            src = ("t=convertvars(table({'a';'b'}),'Var1',"
                   f"{q(name) if turn == 0 else dq(name)});"
                   "y=class(t.Var1);")
        elif turn == 0:
            src = ("t=convertvars(table([1.6;-1.6]),'Var1',"
                   f"{q(name)});y=class(t.Var1);")
        else:  # غلام: مثال خود سند با گزینندهٔ isnumeric
            src = ("t=convertvars(table([1;2]),@isnumeric,"
                   f"{dq(name)});y=class(t.Var1);")
        case("X21", f"convertvars-name-{name}-{turn}", src, name)

# ---- O16 oracle-uncertain (24, NOT defects, not pinned) ----
for i in range(24):
    kind, turn = i % 6, i // 6
    a, b = word(), word()
    if kind == 0:  # غلام: نوع جدا برای هر متغیر در convertvars مستند نیست
        case("O16", f"convertvars-multitype-{i}",
             [f"t=convertvars(table({{{q(a)};{q(b)}}},[1;2]),"
              "[1 2],{'string','categorical'});y=class(t.Var2);",
              f"t=convertvars(table([{dq(a)};{dq(b)}],[1;2]),"
              "{'Var1','Var2'},{'cellstr','string'});"
              "y=class(t.Var1);",
              f"t=convertvars(table([1;2],[3;4]),[1 2],"
              "{'int32','single'});y=class(t.Var1);",
              f"t=convertvars(table([1;2]),'Var1',{{'int32'}});"
              "y=class(t.Var1);"][turn],
             ["categorical", "cell", "int32", "int32"][turn])
    elif kind == 1:  # غلام: عنصر برداری در سلول string
        case("O16", f"stringcell-vector-{i}",
             [f"y=string({{[1 2],{q(a)}}});",
              f"y=string({{[],{q(a)}}});",
              f"y=string({{{{{q(a)}}},{q(b)}}});",
              f"y=string({{['ab';'cd'],{q(a)}}});"][turn],
             [S(["1 2", a]), S(["", a]), S([a, b]),
              S(["ab", a])][turn])
    elif kind == 2:  # غلام: عنصر ماتریس نویسه‌ای چندسطری در سلول
        case("O16", f"multirow-cell-elem-{i}",
             [f"y=convertCharsToStrings("
              f"{{[{q(a[:2])};{q(b[:2])}],{q(a)}}});",
              f"y=class(convertCharsToStrings("
              f"{{[{q(a[:2])};{q(b[:2])}]}}));",
              f"c=convertCharsToStrings({{[{q(a[:2])};"
              f"{q(b[:2])}],1}});y=class(c);",
              f"y=iscellstr({{[{q(a[:2])};{q(b[:2])}],{q(a)}}});"
              ][turn],
             [S([a[:2], a]), "string", "cell",
              ((True,),)][turn])
    elif kind == 3:  # غلام: شکل آرایهٔ رشته‌ای تهی پس از تبدیل
        case("O16", f"empty-string-shape-{i}",
             ["y=size(convertStringsToChars(strings(3,0)));",
              "y=size(convertStringsToChars(strings(2,0)));",
              "y=size(convertContainedStringsToChars("
              "strings(2,0)));",
              "y=size(convertCharsToStrings(cell(0,3)));"][turn],
             [((3.0, 0.0),), ((2.0, 0.0),), ((2.0, 0.0),),
              ((0.0, 3.0),)][turn])
    elif kind == 4:  # غلام: جدول زمانی در contained
        case("O16", f"timetable-contained-{i}",
             f"tt=timetable(seconds([1;2]),[{dq(a)};{dq(b)}]);"
             "tt=convertContainedStringsToChars(tt);"
             "y=class(tt.Var1);", "cell")
    else:  # غلام: شمار خروجی ناهمخوان با ورودی
        case("O16", f"arity-{i}",
             [f"[u,v]=convertCharsToStrings({q(a)});y=u;",
              f"[u,v,w]=convertStringsToChars({dq(a)},{dq(b)});"
              "y=u;",
              "y=convertCharsToStrings();",
              "y=convertContainedStringsToChars();"][turn],
             [S([a]), a, S([""]), ""][turn])

print("extension cases=%d mismatches=%d" % (CASES, len(MISMATCHES)))
print("extension totals:", dict(sorted(TOTALS.items())))
print("extension green:", dict(sorted(GREEN.items())),
      "total", sum(GREEN.values()))
for cls in sorted(BY_CLS):
    print("extension", cls, BY_CLS[cls], "of", TOTALS[cls])
seen = set()
for cls, label, src, got, want in MISMATCHES:
    key = (cls, label.rsplit("-", 1)[0])
    if key not in seen:
        seen.add(key)
        print(f"first {cls}/{key[1]}: {src} got={got} want={want}")

print("minimal repros (got vs documented want):")
for src, want in [
        ("c=convertCharsToStrings({'a',1});y=class(c{1});",
         "'char' unaltered; D05 want 'string' was oracle error"),
        ("s=convertStringsToChars(struct('f',\"a\"));y=class(s.f);",
         "'string' unaltered; D05 want 'char' was oracle error"),
        ("t=convertStringsToChars(table([\"a\";\"b\"]));"
         "y=class(t.Var1);",
         "'string' unaltered; table route is convertvars"),
        ("y=string({137,'foo'});",
         "X20 documented [\"137\",\"foo\"]; Taraz errors"),
        ("t=convertvars(table([1;2]),@isnumeric,\"int32\");"
         "y=class(t.Var1);",
         "X21 documented example 'int32'; Taraz rejects name"),
        ("y=exist('convertLike');",
         "0 correct; convertLike is a HeaderField method only")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
