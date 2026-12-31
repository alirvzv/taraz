#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1405 differential fuzzer: D07 mode string (Lane 4).

Documented MATLAB semantics (MathWorks mode reference, read this
run): syntax is only M=mode(A), M=mode(A,dim), [M,F]=mode(___),
[M,F,C]=mode(___) -- there is no 'all' flag; C is a cell array
whose elements are sorted vectors of all values tied at the modal
frequency.  A can be a numeric, categorical, datetime or duration
array; string, char and cellstr are NOT documented inputs (a
MathWorks Answers thread confirms mode does not work for strings
and routes users to categorical).  On ties mode returns the
smallest value (for categorical, the first in category order).
NaN/NaT are ignored and undefined categorical values act like
NaN.  mode([]) is NaN.  M is the same class as A.

Verdict: D07 as catalogued in fuzz1320 (mode on string arrays
returning the modal string) rests on a wrong oracle -- MATLAB
rejects string input too, and Taraz rejecting it is documented
behaviour, not a defect.  The extension therefore pins the
documented surface green (E08: numeric/categorical/datetime/
duration ties, dim, F, C, NaN/undefined ignored, string/char/
cellstr rejection), catalogues one real adjacent defect (X11:
class of M is not preserved -- uint8/int16/single/logical all
come back double), and labels undocumented-but-accepted forms
oracle-uncertain (O09: 'all'/'omitnan'/vecdim silently accepted,
complex tie order, all-NaN F/C, empty-shape corners).  Octave
agrees on the numeric surface and on class preservation
(uint8/logical), and rejects char like MATLAB; it has no string
or categorical class.
"""
import contextlib
import importlib.util
import io
import shutil
import subprocess
from collections import Counter

import numpy as np

import mr

# غلام: بازاجرای عین fuzz1320 برای شمار پیش/پس D07
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)
print("primary rerun fuzz1320: cases=%d mismatches=%d D07 before=36 after=%d"
      % (_f.CASES, len(_f.MISMATCHES), _f.BY_CLS.get("D07", 0)))

# غلام: اوراکل Octave روی سطح عددی و حفظ کلاس
OCTAVE_CASES = [
    ("mode([2 2 1 1])", "1"),
    ("mode([1 NaN NaN 2])", "1"),
    ("mode([NaN NaN])", "NaN"),
    ("class(mode(uint8([2 2 1])))", "uint8"),
    ("class(mode([true true false]))", "logical"),
    ("mode('abca')", "ERROR"),
]
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
if OCTAVE:
    nmatch = 0
    for expr, want in OCTAVE_CASES:
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                            "--eval", "disp(" + expr + ")"],
                           cwd="/tmp", capture_output=True,
                           text=True, timeout=60)
        got = " ".join(r.stdout.split())
        if r.returncode != 0 or not got:
            got = "ERROR"
        nmatch += got == want
        print(f"octave {expr} got={got!r} want={want!r} match={got == want}")
    print(f"octave agreement {nmatch}/{len(OCTAVE_CASES)} (numeric surface)")
else:
    print("octave: absent; documented-semantics oracle used")

norm, q, dq, same = _f.norm, _f.q, _f.dq, _f.same
NUMR, NUMC, S, SCOL = _f.NUMR, _f.NUMC, _f.S, _f.SCOL
SEED = 14051405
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
    MISMATCHES.append((cls, label, src, repr(got)[:90], "ERROR (documented)"))
    BY_CLS[cls] += 1


# ---- E08 documented surface (must stay green) ----
for i in range(36):
    kind = i % 12
    a, b = word().lower(), word().lower()
    if a == b:
        b = b + "x"
    lo, hi = min(a, b), max(a, b)
    if kind == 0:  # غلام: تساوی عددی کوچک‌ترین را می‌دهد
        case("E08", f"numtie-{i}", "y=mode([2 2 1 1]);", NUMR([1]))
    elif kind == 1:  # غلام: بعد پیش‌فرض ستونی و dim=2 ردیفی
        if i % 24 < 12:
            case("E08", f"dimdefault-{i}", "y=mode([1 2;2 2]);",
                 NUMR([1, 2]))
        else:
            case("E08", f"dim2-{i}", "y=mode([1 2;2 2],2);",
                 NUMC([1, 2]))
    elif kind == 2:  # غلام: خروجی دوم بسامد است
        case("E08", f"freq-{i}", "[m,f]=mode([1 2 2 2 3]);y=f;",
             NUMR([3]))
    elif kind == 3:  # غلام: خروجی سوم همهٔ مساوی‌ها، مرتب
        case("E08", f"call-{i}", "[m,f,c]=mode([3 3 1 1 2]);y=c{1};",
             NUMC([1, 3]))
    elif kind == 4:  # غلام: NaN نادیده گرفته می‌شود
        if i % 24 < 12:
            case("E08", f"nan-{i}", "y=mode([1 NaN NaN 2]);", NUMR([1]))
        else:
            case("E08", f"allnan-{i}", "y=mode([NaN NaN]);",
                 NUMR([float("nan")]))
    elif kind == 5:  # غلام: تهی ۰×۰ مستنداً NaN است
        case("E08", f"empty-{i}", "y=mode([]);", NUMR([float("nan")]))
    elif kind == 6:  # غلام: categorical تساوی، نخستین در ترتیب دسته‌ها
        case("E08", f"cattie-{i}",
             f"y=string(mode(categorical({{{dq(hi)},{dq(lo)}}})));",
             S([lo]))
    elif kind == 7:  # غلام: categorical با dim و بسامد
        if i % 24 < 12:
            case("E08", f"catdim-{i}",
                 f"y=string(mode(categorical([{dq(hi)} {dq(lo)};"
                 f"{dq(lo)} {dq(hi)}]),2));", SCOL([lo, lo]))
        else:
            case("E08", f"catfreq-{i}",
                 f"[m,f]=mode(categorical({{{dq(hi)},{dq(lo)},"
                 f"{dq(hi)}}}));y=f;", NUMR([2]))
    elif kind == 8:  # غلام: undefined مثل NaN نادیده است
        case("E08", f"catundef-{i}",
             f"c=categorical({{{dq(hi)},{dq(lo)},{dq(hi)}}});"
             f"c(4)=missing;c(5)=missing;y=string(mode(c));", S([hi]))
    elif kind == 9:  # غلام: datetime و duration مستندند
        if i % 24 < 12:
            case("E08", f"datetime-{i}",
                 "y=string(mode(datetime(2024,1,[2 2 1])));",
                 S(["02-Jan-2024"]))
        else:
            case("E08", f"duration-{i}",
                 "y=hours(mode(hours([2 2 1])));", NUMR([2]))
    elif kind == 10:  # غلام: رشته/char/cellstr ورودی مستند نیستند
        sub = (i // 12) % 3
        src = [f"y=mode([{dq(a)} {dq(b)} {dq(a)}]);",
               f"y=mode({q(a)});",
               f"y=mode({{{q(a)},{q(b)},{q(a)}}});"][sub]
        case_err("E08", f"reject-{i}", src)
    else:  # غلام: کلاس categorical و double حفظ می‌شود
        if i % 24 < 12:
            case("E08", f"catclass-{i}",
                 f"y=class(mode(categorical({{{dq(a)},{dq(b)},"
                 f"{dq(a)}}})));", "categorical")
        else:
            case("E08", f"doubleclass-{i}",
                 "y=class(mode([1 2 2]));", "double")

# ---- X11 real adjacent defect: class of M not preserved ----
for i in range(18):
    kind = i % 6
    clsname, ctor = [("uint8", "uint8"), ("int16", "int16"),
                     ("single", "single")][kind % 3]
    if kind < 3:  # غلام: سند: M هم‌کلاس A است
        case("X11", f"class-{clsname}-{i}",
             f"y=class(mode({ctor}([2 2 1])));", clsname)
    elif kind == 3:  # غلام: logical هم double برمی‌گردد
        case("X11", f"class-logical-{i}",
             "y=class(mode([true true false]));", "logical")
    elif kind == 4:  # غلام: مقدار درست است، فقط کلاس گم است
        case("X11", f"value-{clsname}-{i}",
             f"y=mode({ctor}([2 2 1]));", NUMR([2]))
    else:  # غلام: dim هم کلاس را برنمی‌گرداند
        case("X11", f"dimclass-{clsname}-{i}",
             f"y=class(mode({ctor}([2 1;2 2]),2));", clsname)

# ---- O09 oracle-uncertain (NOT defects, not pinned) ----
for i in range(10):
    kind = i % 10
    if kind == 0:  # غلام: 'all' مستند نیست؛ تراز بی‌صدا می‌پذیرد
        case("O09", f"allflag-{i}", "y=mode([1 1 2 2],'all');",
             NUMR([1]))
    elif kind == 1:  # غلام: "all" رشته‌ای
        case("O09", f"allstr-{i}", 'y=mode([1 2;3 4],"all");',
             NUMR([1]))
    elif kind == 2:  # غلام: 'omitnan' مستند نیست
        case("O09", f"omitnan-{i}", "y=mode([1 2 2],'omitnan');",
             NUMR([2]))
    elif kind == 3:  # غلام: vecdim مستند نیست
        case("O09", f"vecdim-{i}", "y=mode([1 2;3 4],[1 2]);",
             NUMR([1]))
    elif kind == 4:  # غلام: ترتیب تساوی مختلط نامطمئن
        case("O09", f"complextie-{i}", "y=mode([1+1i 1-1i]);",
             NUMR([1 - 1j]))
    elif kind == 5:  # غلام: F برای همه-NaN
        case("O09", f"allnanfreq-{i}", "[m,f]=mode([NaN NaN]);y=f;",
             NUMR([0]))
    elif kind == 6:  # غلام: C برای همه-NaN
        case("O09", f"allnanc-{i}", "[m,f,c]=mode([NaN NaN]);y=c{1};",
             NUMC([]))
    elif kind == 7:  # غلام: شکل تهی غیر ۰×۰
        case("O09", f"empty03-{i}", "y=size(mode(zeros(0,3)));",
             NUMR([1, 3]))
    elif kind == 8:  # غلام: تساوی ordinal با ترتیب سفارشی
        case("O09", f"ordinaltie-{i}",
             'y=string(mode(categorical({"a","b"},{"b","a"},'
             '"Ordinal",true)));', S(["b"]))
    else:  # غلام: رشتهٔ missing هم رد می‌شود؟
        case_err("O09", f"missingstr-{i}", "y=mode(string(missing));")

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
        ('y=mode(["b" "a" "b"]);', "ERROR in MATLAB too (D07 false)"),
        ("y=mode('abca');", "ERROR in MATLAB too"),
        ("y=class(mode(uint8([2 2 1])));", "'uint8', not 'double'"),
        ("y=class(mode([true true false]));", "'logical'"),
        ("[m,f,c]=mode([1 1 2 2]);y=c{1};", "[1;2] all tied (no 'all')")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
