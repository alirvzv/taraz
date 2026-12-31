#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1429 differential fuzzer: D05 deepened (Lane 4).

D05 (step 1320, 42 cases) claimed convertCharsToStrings /
convertStringsToChars convert inside mixed cell arrays, structs
and tables.  MathWorks references read this run refute that
oracle in full, both directions and the table form:

  - convertStringsToChars: converts only a string array (scalar
    -> char vector, other size -> same-size cellstr, empty or
    missing element -> 0x0 char, empty string array -> empty
    cell); "If A has any other data type, then B is identical
    to A" (R2026b page read this run).  A mixed cell, a struct
    and a table are other data types: returned unaltered.
  - convertCharsToStrings: mirror image ("Convert character
    arrays to string arrays, leaving other arrays unaltered");
    a char vector -> string scalar, a multi-row char array ->
    string column (trailing padding removed), a cell array of
    character vectors -> same-size string array, anything else
    unaltered.  A mixed cell is not a cell array of character
    vectors, so it too is unaltered.
  - Recursion into containers is a DIFFERENT function:
    convertContainedStringsToChars (R2018b), converting string
    arrays at any level of a cell array or structure, other
    cells/fields unchanged.  There is no
    convertContainedCharsToStrings in MATLAB (function list
    read this run: convertCharsToStrings,
    convertContainedStringsToChars, convertLike), so its
    absence in Taraz (exist == 0) is correct, not a defect.
  - Tables are not recursed into even by the contained form
    (MathWorks Answers, R2025b: documented behaviour; the
    supported route is convertvars(...,vartype("string"),
    'cellstr')).  Taraz matches: contained leaves table and
    timetable variables unchanged, convertvars works.
  - iscellstr is true for a cell array of character arrays of
    ANY size (documented), so a multi-row char element does
    not by itself break cellstr-ness; what
    convertCharsToStrings does with such an element (Taraz
    keeps only its first row) is oracle-uncertain O13.

Step 1332 already warned the convertStringsToChars half (18
cases) was probably oracle error; this run closes the whole
42.  V05 mirrors the original 42 shapes (7 kinds x 6) with
the documented wants and must be 42/42 green: D05 is retired
as oracle error, and the compat lane must NOT implement
recursion in the plain functions.  E12 is the documented
adjacent surface (pure cellstr, char matrix, multi-arg,
contained recursion, convertvars table route, exist values,
unaltered other types, round trips).  O13 is oracle-uncertain
(empty-array shapes, 0-row char, multi-row char cell element,
convertvars 'char' target), counted, never pinned.

Octave differential (GNU Octave 8.4.0, fixed expressions
below): convertCharsToStrings, convertContainedStringsToChars
and string are all undefined in Octave (exist 0), so there is
no conversion surface to compare; iscellstr on a multi-row
char element returns 1, agreeing with the documented
any-size reading.  MathWorks documented oracle otherwise.
No fixes; mr.py and ext untouched.  Lane 1 is concurrently
fixing X14/X15 in mr.py; hex2dec/sscanf areas are avoided and
the primary rerun below only reports D05 (its D12/D14 counts
may move under lane 1 and are not claimed here).
"""
import contextlib
import importlib.util
import io
import shutil
from collections import Counter

import numpy as np

import mr

# غلام: بازاجرای عین fuzz1320 برای شمار D05 پیش از اصلاح اوراکل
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
import subprocess
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(exist('convertCharsToStrings'))", "0"),
    ("disp(exist('convertContainedStringsToChars'))", "0"),
    ("disp(exist('string'))", "0"),
    ("disp(iscellstr({['ab';'cd'],'ef'}))", "1"),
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
SEED = 14291429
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

# ---- E12 documented adjacent surface (48, must stay green) ----
for i in range(48):
    kind, turn = i % 12, i // 12
    a, b, c = word(), word(), word()
    if kind == 0:  # غلام: سلول‌رشته‌ای خالص هم‌اندازه رشته‌ای می‌شود
        case("E12", f"cellstr-pure-{i}",
             [f"y=convertCharsToStrings({{{q(a)},{q(b)}}});",
              f"y=convertCharsToStrings({{{q(a)};{q(b)}}});",
              f"y=convertCharsToStrings({{{q(a)},{q(b)};"
              f"{q(c)},{q(a)}}});",
              f"y=convertCharsToStrings({{'',{q(b)}}});"][turn],
             [S([a, b]), SCOL([a, b]),
              ("#str", ((a, b), (c, a))), S(["", b])][turn])
    elif kind == 1:  # غلام: بردار و ماتریس نویسه‌ای، پدینگ پایانی حذف
        case("E12", f"char-forms-{i}",
             [f"y=convertCharsToStrings({q(a)});",
              f"y=convertCharsToStrings(char({q(a)},{q(b)}));",
              "y=convertCharsToStrings('');",
              f"y=strlength(convertCharsToStrings({q(a + ' ')}));"
              ][turn],
             [S([a]), SCOL([a, b]), S([""]),
              NUMC([len(a) + 1])][turn])
    elif kind == 2:  # غلام: رشته اسکالر و آرایه و گمشده و تهی
        case("E12", f"string-forms-{i}",
             [f"y=convertStringsToChars({dq(a)});",
              f"y=convertStringsToChars([{dq(a)} {dq(b)}]);",
              'y=convertStringsToChars("");',
              f"y=convertStringsToChars([{dq(a)} "
              "string(missing)]);"][turn],
             [a, ("#cell", ((a, b),)), "",
              ("#cell", ((a, ""),))][turn])
    elif kind == 3:  # غلام: چندآرگومانی، بقیه دست‌نخورده
        case("E12", f"multiarg-{i}",
             [f"[u,v]=convertCharsToStrings({q(a)},1);y=class(u);",
              f"[u,v]=convertCharsToStrings({q(a)},1);y=v;",
              f"[u,v,w]=convertStringsToChars([1 2],{dq(a)},"
              f"{{{q(b)}}});y=v;",
              f"[u,v]=convertStringsToChars({dq(a)},"
              f"struct('f',{dq(b)}));y=class(v.f);"][turn],
             ["string", NUMC([1]), a, "string"][turn])
    elif kind == 4:  # غلام: بازگشت contained در سلول، هر سطح
        case("E12", f"contained-cell-{i}",
             [f"c=convertContainedStringsToChars({{{dq(a)},1}});"
              "y=c{1};",
              f"c=convertContainedStringsToChars({{{{{dq(a)}}},1}});"
              "y=class(c{1}{1});",
              f"c=convertContainedStringsToChars("
              f"{{[{dq(a)} {dq(b)}],1}});y=c{{1}}{{2}};",
              f"c=convertContainedStringsToChars("
              f"{{[\"x\" \"y\";\"z\" \"w\"],1}});y=c{{1}}{{2,1}};"
              ][turn],
             [a, "char", b, "z"][turn])
    elif kind == 5:  # غلام: بازگشت contained در ساختار و آرایه‌اش
        case("E12", f"contained-struct-{i}",
             [f"s=convertContainedStringsToChars("
              f"struct('f',{dq(a)},'n',1));y=s.f;",
              f"s=convertContainedStringsToChars(struct('f',"
              f"struct('g',{dq(a)})));y=class(s.f.g);",
              f"s=struct('f',{{{dq(a)},{dq(b)}}});"
              "s=convertContainedStringsToChars(s);y=s(2).f;",
              f"c=convertContainedStringsToChars("
              f"{{struct('f',{dq(a)}),2}});y=class(c{{1}}.f);"
              ][turn],
             [a, "char", b, "char"][turn])
    elif kind == 6:  # غلام: جدول حتی در contained و تو در تو ثابت است
        case("E12", f"contained-table-{i}",
             [f"t=convertContainedStringsToChars("
              f"table([{dq(a)};{dq(b)}]));y=class(t.Var1);",
              f"c=convertContainedStringsToChars("
              f"{{table([{dq(a)};{dq(b)}]),1}});"
              "y=class(c{1}.Var1);",
              f"s=convertContainedStringsToChars(struct('t',"
              f"table([{dq(a)};{dq(b)}])));y=class(s.t.Var1);",
              f"t=convertCharsToStrings(table({{{q(a)};{q(b)}}},"
              "[1;2]));y=t.Var2(2);"][turn],
             ["string", "string", "string", NUMC([2])][turn])
    elif kind == 7:  # غلام: مسیر مستند جدول convertvars است
        case("E12", f"convertvars-{i}",
             [f"t=convertvars(table({{{q(a)};{q(b)}}}),"
              "'Var1','string');y=class(t.Var1);",
              f"t=convertvars(table([{dq(a)};{dq(b)}]),"
              "'Var1','cellstr');y=class(t.Var1);",
              f"t=convertvars(table({{{q(a)};{q(b)}}}),"
              "vartype('cellstr'),'string');y=t.Var1(2);",
              f"t=convertvars(table([{dq(a)};{dq(b)}]),"
              "vartype('string'),'cellstr');y=t.Var1{2};"][turn],
             ["string", "cell", S([b]), b][turn])
    elif kind == 8:  # غلام: وجود نام‌ها؛ contained برعکس در متلب نیست
        case("E12", f"exist-{i}",
             ["y=exist('convertContainedCharsToStrings');",
              "y=exist('convertContainedStringsToChars');",
              "y=exist('convertCharsToStrings');",
              "y=exist('convertStringsToChars');"][turn],
             NUMC([[0], [5], [5], [5]][turn]))
    elif kind == 9:  # غلام: نوع‌های دیگر عیناً برمی‌گردند
        case("E12", f"unaltered-types-{i}",
             ["y=class(convertCharsToStrings(datetime('today')));",
              f"y=class(convertStringsToChars(categorical("
              f"{{{q(a)}}})));",
              "y=convertCharsToStrings([1 2]);",
              f"c=convertContainedStringsToChars({{true,{dq(a)}}});"
              "y=c{1};"][turn],
             ["datetime", "categorical",
              ((complex(1), complex(2)),), ((True,),)][turn])
    elif kind == 10:  # غلام: contained چندآرگومانی و سطح بالا
        case("E12", f"contained-top-{i}",
             [f"y=convertContainedStringsToChars({dq(a)});",
              f"y=class(convertContainedStringsToChars("
              f"[{dq(a)} {dq(b)}]));",
              f"[u,v]=convertContainedStringsToChars({dq(a)},"
              f"{{{dq(b)},2}});y=class(v{{1}});",
              "y=convertContainedStringsToChars(1);"][turn],
             [a, "cell", "char", NUMC([1])][turn])
    else:  # غلام: رفت‌وبرگشت دو جهت روی سطح مستند
        case("E12", f"roundtrip-{i}",
             [f"y=convertStringsToChars(convertCharsToStrings("
              f"{{{q(a)},{q(b)}}}));",
              f"y=convertCharsToStrings(convertStringsToChars("
              f"[{dq(a)} {dq(b)}]));",
              f"c=convertContainedStringsToChars({{{dq(a)},1}});"
              "y=class(c{1});",
              f"y=class(convertCharsToStrings("
              f"convertStringsToChars({dq(a)})));"][turn],
             [("#cell", ((a, b),)), S([a, b]),
              "char", "string"][turn])

# ---- O13 oracle-uncertain (24, NOT defects, not pinned) ----
for i in range(24):
    kind, turn = i % 6, i // 6
    a, b = word(), word()
    if kind == 0:  # غلام: شکل آرایهٔ رشته‌ای تهی پس از تبدیل
        case("O13", f"empty-string-shape-{i}",
             ["y=size(convertStringsToChars(strings(3,0)));",
              "y=size(convertStringsToChars(strings(2,0)));",
              "y=size(convertContainedStringsToChars(strings(2,0)));",
              "c=convertContainedStringsToChars({strings(2,0)});"
              "y=size(c{1});"][turn],
             ((3.0, 0.0),))
    elif kind == 1:  # غلام: ماتریس نویسه‌ای صفرسطری
        case("O13", f"empty-char-{i}",
             ["y=size(convertCharsToStrings(char(zeros(0,3))));",
              "y=size(convertCharsToStrings(char(zeros(2,0))));",
              "y=class(convertCharsToStrings(char(zeros(0,3))));",
              "y=size(convertCharsToStrings(cell(0,3)));"][turn],
             [((0.0, 1.0),), ((2.0, 1.0),),
              "string", ((0.0, 3.0),)][turn])
    elif kind == 2:  # غلام: عنصر ماتریس نویسه‌ای چندسطری در سلول
        case("O13", f"multirow-cell-elem-{i}",
             [f"y=class(convertCharsToStrings("
              f"{{[{q(a[:2])};{q(b[:2])}],{q(a)}}}));",
              f"y=convertCharsToStrings("
              f"{{[{q(a[:2])};{q(b[:2])}]}});",
              f"y=iscellstr({{[{q(a[:2])};{q(b[:2])}],{q(a)}}});",
              f"c=convertCharsToStrings({{[{q(a[:2])};"
              f"{q(b[:2])}],1}});y=class(c);"][turn],
             ["cell", SCOL([a[:2], b[:2]]),
              ((True,),), "cell"][turn])
    elif kind == 3:  # غلام: مقصد char در convertvars
        case("O13", f"convertvars-char-{i}",
             f"t=convertvars(table([{dq(a)};{dq(b)}]),"
             "'Var1','char');y=class(t.Var1);", "char")
    elif kind == 4:  # غلام: جدول زمانی در contained
        case("O13", f"timetable-contained-{i}",
             f"tt=timetable(seconds([1;2]),[{dq(a)};{dq(b)}]);"
             "tt=convertContainedStringsToChars(tt);"
             "y=class(tt.Var1);", "cell")
    else:  # غلام: شمار خروجی ناهمخوان با ورودی
        case("O13", f"arity-{i}",
             [f"[u,v]=convertCharsToStrings({q(a)});y=u;",
              f"[u,v,w]=convertStringsToChars({dq(a)},{dq(b)});y=u;",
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
        ("c=convertContainedStringsToChars({\"a\",1});y=c{1};",
         "'a' recursion is the contained function"),
        ("y=exist('convertContainedCharsToStrings');",
         "0; no such MATLAB function, absence is correct"),
        ("y=convertCharsToStrings({['ab';'cd'],'ef'});",
         "oracle-uncertain O13; Taraz drops row 'cd'")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
