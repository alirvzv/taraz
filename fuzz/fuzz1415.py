#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1415 differential fuzzer: D10 compose multi-argument (Lane 4).

D10 as catalogued in fuzz1320 (40/40) claimed compose pairs
corresponding elements of row arguments:
compose('%d-%d',[1 2],[3 4]) -> {'1-3','2-4'}.  Step 1367
audited that oracle against the MathWorks compose reference and
found it WRONG: compose is row-wise.  The output has the same
number of rows as A, formatSpec is applied to each row in column
order, extra operators without values stay unchanged, excess
columns repeat formatSpec as an additional output column, and in
compose(formatSpec,A1,...,AN) operators consumed by one array
become unavailable to the following arrays (documented example:
"%f %f %d %s" with a two-column A1 leaves "%d %s" for the rest;
excess columns in the last array add an output column, fewer
columns leave the last operators unchanged).  A zero-column A
returns str with the same size as A and applies no operators.
Data types include numeric (all integer classes, logical), char
and string, as scalar, vector, matrix or multidimensional array.
formatSpec is a character vector or string scalar; the output is
a cell array of character vectors for char formatSpec and a
string array for string formatSpec.  compose(txt) translates
escape sequences in a string array, character vector or cell
array of character vectors, leaving formatting operators (and
%% and \\\\) unchanged when operators are present.  Numeric
conversions print only the real part of complex values; a
conversion that does not fit the data is overridden with %e
(documented example '%s' on pi, and compose('%d',pi) ->
{'3.141593e+00'} in the MathWorks Loren blog); %s on integer
values converts valid character codes to characters.

Oracle source: MathWorks compose reference and Formatting Text
page, read this run (ch.mathworks.com/help/matlab/ref/
string.compose.html, in.mathworks.com/help/matlab/matlab_prog/
formatting-strings.html), plus the Loren blog example above.
Octave is present on this machine but has NO compose
(exist('compose') == 0, probed below), so no Octave differential
is possible; that is stated, not papered over.  No live MATLAB.

Verdict: D10 is an oracle error, not a defect (confirming step
1367); the primary rerun below still counts 40 against the old
fuzz1320 oracle and that number must not be read as 40 defects.
The deep extension pins the documented surface green (E10,
including the exact D10 row form and same-type string rows,
which resolve part of step 1367's O04) and catalogues real
adjacent defects (X13): char-matrix data collapses to its first
row (single argument and in both multi-argument positions),
multidimensional data is rejected although documented,
zero-column data loses its row count, NaN/Inf under integer
conversions raise a raw Python error instead of printing
NaN/Inf, int64/uint64 values above flintmax print rounded
through double, and numeric conversions on char data are
rejected although char codes are numeric (sprintf('%d','a')
is '97' in Taraz itself).  Oracle-uncertain forms (O11) are
counted, not pinned: mixed-type row arguments (the remaining
O04 core), scalar and one-row broadcast across rows, numeric
identifiers and star width/precision (the general Formatting
Text page lists compose among the functions supporting
formatting operators with those fields, but their interaction
with compose's operator partitioning is undocumented),
non-scalar formatSpec, compose(txt) on a char matrix, %s on a
numeric row vector (documented '%s' converts [65 66 67] to ABC
vs row-repeat {'A','B','C'}), %c on a char vector, missing
string data, %u on negative values, and %d on a large
integer-valued double.
"""
import contextlib
import importlib.util
import io
import shutil
import subprocess
from collections import Counter

import numpy as np

import mr

# غلام: بازاجرای عین fuzz1320 برای شمار پیش/پس D10 با اوراکل قدیمی
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)
print("primary rerun fuzz1320: cases=%d mismatches=%d "
      "D10 before=40 after=%d (old oracle; step 1367 verdict: "
      "oracle error, not defect)"
      % (_f.CASES, len(_f.MISMATCHES), _f.BY_CLS.get("D10", 0)))

# غلام: اوراکل Octave؛ compose در Octave پیاده نشده است
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
if OCTAVE:
    r = subprocess.run([OCTAVE, "--no-gui", "--quiet", "--eval",
                        "disp(exist('compose'))"],
                       cwd="/tmp", capture_output=True, text=True,
                       timeout=60)
    print("octave exist('compose')=%s (0 = not implemented; "
          "MathWorks documented oracle used)"
          % " ".join(r.stdout.split()))
else:
    print("octave: absent; MathWorks documented oracle used")

norm, q, dq, same = _f.norm, _f.q, _f.dq, _f.same
NUMR, S, SCOL, CELLR, CELLC = _f.NUMR, _f.S, _f.SCOL, _f.CELLR, _f.CELLC
SEED = 14151415
rng = np.random.default_rng(SEED)
WORDS = _f.WORDS
CASES = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()
TOTALS = Counter()


def word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


def case(cls, label, src, want):
    global CASES
    CASES += 1
    TOTALS[cls] += 1
    if cls.startswith("E"):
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


def case_err(cls, label, src):  # غلام: رد مستند ورودی؛ خطا یعنی سبز
    global CASES
    CASES += 1
    TOTALS[cls] += 1
    if cls.startswith("E"):
        GREEN[cls] += 1
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception:
        return
    MISMATCHES.append((cls, label, src, repr(got)[:90],
                       "ERROR (documented)"))
    BY_CLS[cls] += 1


def cellmat(rows):  # غلام: سلول ماتریسی از سطرهای متن
    return ("#cell", tuple(tuple(r) for r in rows))


def charmat(rows):  # غلام: لفظ ماتریس نویسه‌ای با سطرهای هم‌طول
    return "[" + ";".join(q(r) for r in rows) + "]"


# ---- E10 documented surface (must stay green) ----
for i in range(72):
    kind = i % 12
    a, b, c, d = word(), word(), word(), word()
    n1, n2, n3, n4 = (int(rng.integers(1, 100)) for _ in range(4))
    if kind == 0:  # غلام: چندآرگومانی ستونی عدد و رشته، مثال مستند
        case("E10", f"colmulti-{i}",
             f"y=compose('%d-%s',[{n1};{n2}],[{dq(a)};{dq(b)}]);",
             CELLC([f"{n1}-{a}", f"{n2}-{b}"]))
    elif kind == 1:  # غلام: صورت عین D10 سطری است، نه جفت عنصری
        case("E10", f"d10row-{i}",
             f"y=compose('%d-%d',[{n1} {n2}],[{n3} {n4}]);",
             CELLR([f"{n1}-{n2}", f"{n3}-{n4}"]))
    elif kind == 2:  # غلام: سطر رشته‌ای هم‌نوع هم سطری مصرف می‌شود
        case("E10", f"strrow-{i}",
             f"y=compose('%s-%s',[{dq(a)} {dq(b)}],"
             f"[{dq(c)} {dq(d)}]);",
             CELLR([f"{a}-{b}", f"{c}-{d}"]))
    elif kind == 3:  # غلام: مثال سند، A1 دوستونی دو عملگر نخست
        x, z = n1 + 0.5, n2 + 0.5
        case("E10", f"docpartition-{i}",
             f"y=compose('%f %f %d %s',[{x} {z}],[{n3}],{dq(a)});",
             CELLR([f"{x:.6f} {z:.6f} {n3} {a}"]))
    elif kind == 4:  # غلام: ستون اضافی تک‌آرگومان قالب را تکرار می‌کند
        case("E10", f"excesscols-{i}",
             f"y=compose('T %d:%d',[{n1} {n2} {n3} {n4};"
             f"{n4} {n3} {n2} {n1}]);",
             cellmat([[f"T {n1}:{n2}", f"T {n3}:{n4}"],
                      [f"T {n4}:{n3}", f"T {n2}:{n1}"]]))
    elif kind == 5:  # غلام: عملگر بی‌مقدار دست‌نخورده می‌ماند
        case("E10", f"leftover-{i}",
             f"y=compose('%d:%d; %d:%d',[{n1} {n2};{n3} {n4}]);",
             CELLC([f"{n1}:{n2}; %d:%d", f"{n3}:{n4}; %d:%d"]))
    elif kind == 6:  # غلام: ستون اضافی آرایهٔ آخر ستون خروجی می‌سازد
        case("E10", f"lastexcess-{i}",
             f"y=compose('%d-%d',[{n1};{n2}],"
             f"[{n3} {n4};{n4} {n3}]);",
             cellmat([[f"{n1}-{n3}", f"{n4}-%d"],
                      [f"{n2}-{n4}", f"{n3}-%d"]]))
    elif kind == 7:  # غلام: آرایهٔ آخر کم‌ستون، عملگر آخر می‌ماند
        case("E10", f"lastfewer-{i}",
             f"y=compose('%d-%d-%d',[{n1};{n2}],[{n3};{n4}]);",
             CELLC([f"{n1}-{n3}-%d", f"{n2}-{n4}-%d"]))
    elif kind == 8:  # غلام: گریزها در formatSpec با داده ترجمه می‌شوند
        case("E10", f"escapes-{i}",
             f"y=compose('%d\\t%d\\n%%',{n1},{n2});",
             CELLR([f"{n1}\t{n2}\n%"]))
    elif kind == 9:  # غلام: compose(txt) سلولی و رشته‌ای و عملگر مانده
        sub = (i // 12) % 3
        if sub == 0:
            case("E10", f"txtcell-{i}",
                 f"y=compose({{{q(a + chr(92) + 't' + b)};"
                 f"{q(c + chr(92) + 'n' + d)}}});",
                 CELLC([a + "\t" + b, c + "\n" + d]))
        elif sub == 1:
            case("E10", f"txtstring-{i}",
                 f"y=compose([{dq(a + chr(92) + 't' + b)};"
                 f"{dq(c + chr(92) + 'n' + d)}]);",
                 SCOL([a + "\t" + b, c + "\n" + d]))
        else:
            case("E10", f"txtoperator-{i}",
                 "y=compose('\\n %s');", CELLR(["\n %s"]))
    elif kind == 10:  # غلام: کلاس خروجی از نوع formatSpec و شکل سطر/ستون
        sub = (i // 12) % 4
        if sub == 0:
            case("E10", f"classcell-{i}",
                 f"y=class(compose('%d',{n1}));", "cell")
        elif sub == 1:
            case("E10", f"classstring-{i}",
                 f"y=class(compose(\"%d\",{n1}));", "string")
        elif sub == 2:
            case("E10", f"sizerow-{i}",
                 f"y=size(compose('%d',[{n1} {n2}]));", NUMR([1, 2]))
        else:
            case("E10", f"sizecol-{i}",
                 f"y=size(compose('%d',[{n1};{n2}]));", NUMR([2, 1]))
    else:  # غلام: بازنویسی تبدیل، زیرنوع، پرچم و ردهای مستند
        sub = (i // 12) % 6
        if sub == 0:
            case("E10", f"overridepi-{i}", "y=compose('%d',pi);",
                 CELLR(["3.141593e+00"]))
        elif sub == 1:
            case("E10", f"overrides-{i}", "y=compose('%s',pi);",
                 CELLR(["3.141593e+00"]))
        elif sub == 2:
            case("E10", f"subtype-{i}", "y=compose('%bx',pi);",
                 CELLR(["400921fb54442d18"]))
        elif sub == 3:
            x = n1 + 0.25
            case("E10", f"flags-{i}",
                 f"y=compose('%5.2f|%-6s|',[{x}],{dq(a[:3])});",
                 CELLR([f"{x:5.2f}|{a[:3]:<6}|"]))
        elif sub == 4:  # غلام: سطر نابرابر چندآرگومانی رد می‌شود
            case_err("E10", f"rowmismatch-{i}",
                     f"y=compose('%d-%d',[{n1};{n2};{n3}],"
                     f"[{n4};{n1}]);")
        else:  # غلام: formatSpec با داده دست‌کم یک عملگر می‌خواهد
            case_err("E10", f"nooperator-{i}",
                     f"y=compose({q(a)},{n1});")

# ---- X13 real adjacent defects ----
for i in range(36):
    kind = i % 9
    a, b = word(), word()
    r1, r2 = a[:3].ljust(3, "x"), b[:3].ljust(3, "y")
    if r1 == r2:
        r2 = r2[:2] + "z"
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    if kind == 0:  # غلام: ماتریس نویسه‌ای تک‌آرگومان به سطر نخست می‌ریزد
        case("X13", f"charmat-{i}",
             f"y=compose('%s',{charmat([r1, r2])});",
             CELLC([r1, r2]))
    elif kind == 1:  # غلام: ماتریس نویسه‌ای آرگومان نخست چندآرگومانی
        case("X13", f"charmatfirst-{i}",
             f"y=compose('%s-%d',{charmat([r1, r2])},[{n1};{n2}]);",
             CELLC([f"{r1}-{n1}", f"{r2}-{n2}"]))
    elif kind == 2:  # غلام: ماتریس نویسه‌ای آرگومان دوم چندآرگومانی
        case("X13", f"charmatsecond-{i}",
             f"y=compose('%d-%s',[{n1};{n2}],{charmat([r1, r2])});",
             CELLC([f"{n1}-{r1}", f"{n2}-{r2}"]))
    elif kind == 3:  # غلام: دادهٔ چندبعدی مستند است و رد می‌شود
        case("X13", f"ndnumeric-{i}",
             "y=class(compose('%d-%d',reshape(1:8,2,2,2)));",
             "cell")
    elif kind == 4:  # غلام: چندبعدی رشته‌ای و چندآرگومانی هم رد می‌شود
        if (i // 9) % 2 == 0:
            case("X13", f"ndstring-{i}",
                 'y=class(compose("%s",reshape('
                 '["a" "b";"c" "d"],2,1,2)));', "string")
        else:
            case("X13", f"ndmulti-{i}",
                 "y=class(compose('%d-%d',reshape(1:8,2,2,2),"
                 "reshape(9:16,2,2,2)));", "cell")
    elif kind == 5:  # غلام: دادهٔ صفرستونی هم‌اندازهٔ خودش برمی‌گردد
        n = 2 + (i // 9)
        if (i // 9) % 2 == 0:
            case("X13", f"zerocol-{i}",
                 f"y=size(compose('%d',zeros({n},0)));",
                 NUMR([n, 0]))
        else:
            case("X13", f"zerocolstr-{i}",
                 f"y=size(compose('%s',strings({n},0)));",
                 NUMR([n, 0]))
    elif kind == 6:  # غلام: NaN و Inf زیر تبدیل عدد صحیح چاپ می‌شوند
        src, want = [
            ("y=compose('%d',NaN);", "NaN"),
            ("y=compose('%d',Inf);", "Inf"),
            ("y=compose('%d',-Inf);", "-Inf"),
            ("y=compose('%u',NaN);", "NaN"),
        ][(i // 9) % 4]
        case("X13", f"naninf-{i}", src, CELLR([want]))
    elif kind == 7:  # غلام: int64 و uint64 بالای flintmax دقیق چاپ می‌شوند
        src, want = [
            ("y=compose('%d',intmax('int64'));",
             "9223372036854775807"),
            ("y=compose('%d',intmax('uint64'));",
             "18446744073709551615"),
            ("y=compose('%x',intmax('uint64'));",
             "ffffffffffffffff"),
            ("y=compose('%d-%d',intmax('int64'),1);",
             "9223372036854775807-1"),
        ][(i // 9) % 4]
        case("X13", f"int64exact-{i}", src, CELLR([want]))
    else:  # غلام: تبدیل عددی روی نویسه کد نویسه را می‌خواند
        src, want = [
            ("y=compose('%d','a');", CELLR(["97"])),
            ("y=compose('%f','a');", CELLR(["97.000000"])),
            ("y=compose('%d-%d','ab');", CELLR(["97-98"])),
            ("y=compose('%d-%d','a','b');", CELLR(["97-98"])),
        ][(i // 9) % 4]
        case("X13", f"charcode-{i}", src, want)

# ---- O11 oracle-uncertain (NOT defects, not pinned) ----
for i in range(24):
    kind = i % 12
    a, b = word(), word()
    n1, n2, n3, n4 = (int(rng.integers(1, 100)) for _ in range(4))
    if kind == 0:  # غلام: سطر آمیختهٔ عدد و رشته، هستهٔ ماندهٔ O04
        case("O11", f"mixedrow-{i}",
             f"y=compose('%d-%s',[{n1} {n2}],[{dq(a)} {dq(b)}]);",
             CELLR([f"{n1}-{a}", f"{n2}-{b}"]))
    elif kind == 1:  # غلام: پخش اسکالر روی سطرها مستند صریح ندارد
        case_err("O11", f"scalarbroadcast-{i}",
                 f"y=compose('%d-%d',[{n1};{n2}],{n3});")
    elif kind == 2:  # غلام: پخش یک‌سطری روی چند سطر هم نامطمئن است
        case_err("O11", f"rowbroadcast-{i}",
                 f"y=compose('%d-%d',[{n1} {n2}],[{n3};{n4}]);")
    elif kind == 3:  # غلام: شناسهٔ عددی در compose و تقسیم عملگر نامطمئن
        case("O11", f"identifier-{i}",
             f"y=compose('%2$d %1$d',{n1},{n2});",
             CELLR([f"{n2} {n1}"]))
    elif kind == 4:  # غلام: پهنای ستاره‌ای در compose نامطمئن است
        case("O11", f"starwidth-{i}",
             f"y=compose('%*d',6,{n1});",
             CELLR([f"{n1:6d}"]))
    elif kind == 5:  # غلام: formatSpec غیراسکالر رشته‌ای نامطمئن است
        case("O11", f"specarray-{i}",
             f"y=compose([\"%d\" \"%s\"],{n1},{dq(a)});",
             S([str(n1), a]))
    elif kind == 6:  # غلام: compose(txt) روی ماتریس نویسه‌ای نامطمئن است
        r1, r2 = a[:3].ljust(3, "x"), b[:3].ljust(3, "y")
        case("O11", f"txtcharmat-{i}",
             f"y=compose({charmat([r1, r2])});",
             CELLC([r1, r2]))
    elif kind == 7:  # غلام: %s روی بردار عددی، ABC یا تکرار سطری
        case("O11", f"snumrow-{i}",
             "y=compose('%s',[65 66 67]);", CELLR(["ABC"]))
    elif kind == 8:  # غلام: %c روی بردار نویسه‌ای نامطمئن است
        case("O11", f"ccharvec-{i}",
             f"y=compose('%c',{q(a[:2])});",
             CELLR([a[0], a[1]]))
    elif kind == 9:  # غلام: دادهٔ رشته‌ای گمشده نامطمئن است
        case("O11", f"missing-{i}",
             "y=compose('%s',string(missing));",
             CELLR(["<missing>"]))
    elif kind == 10:  # غلام: %u روی منفی، پیچش ۳۲بیتی یا علامت‌دار
        case("O11", f"unegative-{i}",
             f"y=compose('%u',-{n1});",
             CELLR([str(2 ** 32 - n1)]))
    else:  # غلام: %d روی double صحیح بزرگ، کامل یا نمایی
        case("O11", f"bigdouble-{i}",
             "y=compose('%d',1e20);", CELLR(["1.000000e+20"]))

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
for src, want in [  # غلام: کمینه‌های بازتولید برای لاین سازگاری
        ("y=compose('%d-%d',[1 2],[3 4]);",
         "{'1-2','3-4'} documented row form (D10 oracle was wrong)"),
        ("y=compose('%s',['ab';'cd']);", "{'ab';'cd'}"),
        ("y=compose('%s-%d',['ab';'cd'],[1;2]);",
         "{'ab-1';'cd-2'}"),
        ("y=compose('%d-%s',[1;2],['a';'b']);", "{'1-a';'2-b'}"),
        ("y=class(compose('%d-%d',reshape(1:8,2,2,2)));", "'cell'"),
        ("y=size(compose('%d',zeros(2,0)));", "[2 0]"),
        ("y=compose('%d',NaN);", "{'NaN'}"),
        ("y=compose('%d',intmax('int64'));",
         "{'9223372036854775807'}"),
        ("y=compose('%d','a');", "{'97'}")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
