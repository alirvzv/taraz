#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1397 differential fuzzer: D13 strfind string scalar (Lane 4).

Documented MATLAB semantics (MathWorks strfind reference, read this
run): if str is a character vector or a string scalar, k is a vector
of doubles; if str is a cell array of character vectors or a string
array, k is a cell array of double vectors.  pat may be a string
scalar, character vector or pattern scalar.  Empty pat ('' or "")
returns an empty array; no match returns []; search is
case-sensitive.  'ForceCellOutput',true forces a cell array even for
a character vector (false/0 is the default).

Taraz instead returns a 1x1 cell whenever either argument is a
string (X09, deepening D13: string str, string pat with char str,
1x1 bracketed string, downstream class/isempty/arithmetic all see
the cell), and rejects the documented 'ForceCellOutput' option and
pattern-scalar pat outright (X10).  Adjacent surface stays green
(E07): char/char, string-array and cellstr inputs returning cells.
Octave has no string class ("..." is char there), so it can only
oracle the char surface and overlap/empty/case behaviour.
Oracle-uncertain (O08, not pinned): ForceCellOutput false on array
inputs, missing/empty string array input, non-scalar string pat,
multi-row char matrix str, option-name casing.
"""
import contextlib
import importlib.util
import io
import shutil
import subprocess
from collections import Counter

import numpy as np

import mr

# غلام: بازاجرای عین fuzz1320 برای شمار پیش/پس D13
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)
print("primary rerun fuzz1320: cases=%d mismatches=%d D13 before=36 after=%d"
      % (_f.CASES, len(_f.MISMATCHES), _f.BY_CLS.get("D13", 0)))

# غلام: اوراکل Octave فقط روی سطح char معتبر است
OCTAVE_CASES = [
    ("strfind('aaaa','aa')", "1 2 3"),
    ("strfind('hello','z')", "[](0x0)"),
    ("strfind('hello','')", "[](0x0)"),
    ("strfind('Hello','h')", "[](0x0)"),
    ("class(strfind('hello','ll'))", "double"),
    ("strfind({'hello','world'},'l'){1}", "3 4"),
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
            got = "ERROR: " + " ".join(r.stderr.split())[:70]
        nmatch += got == want
        print(f"octave {expr} got={got!r} want={want!r} match={got == want}")
    print(f"octave agreement {nmatch}/{len(OCTAVE_CASES)} (char surface only)")
else:
    print("octave: absent; documented-semantics oracle used")

norm, q, dq, same = _f.norm, _f.q, _f.dq, _f.same
NUMR, CELLR, CELLC = _f.NUMR, _f.CELLR, _f.CELLC
SEED = 13971397
rng = np.random.default_rng(SEED)
WORDS = _f.WORDS
CASES = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()
TOTALS = Counter()


def word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


def starts(s, p):  # غلام: شروع‌های هم‌پوشان، مدل مستقل پایتون
    if not p:
        return []
    return [i + 1 for i in range(len(s) - len(p) + 1)
            if s[i:i + len(p)] == p]


def NUM(xs):  # غلام: بردار double تهی همان () نرمال‌شده است
    return NUMR(xs) if xs else ()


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


# ---- E07 adjacent documented surface (must stay green) ----
for i in range(24):
    kind = i % 8
    a, b = word().lower(), word().lower()
    s = a + b + a
    if kind == 0:  # غلام: char/char چندتطابقی
        case("E07", f"charchar-{i}",
             f"y=strfind({q(s)},{q(a)});", NUM(starts(s, a)))
    elif kind == 1:  # غلام: هم‌پوشانی char
        case("E07", f"charoverlap-{i}",
             "y=strfind('aaaa','aa');", NUM([1, 2, 3]))
    elif kind == 2:  # غلام: بی‌تطابقی char تهی برمی‌گرداند
        case("E07", f"charnone-{i}",
             f"y=strfind({q(a)},'zz');", ())
    elif kind == 3:  # غلام: الگوی تهی char مستنداً تهی است
        case("E07", f"charempty-{i}",
             f"y=strfind({q(s)},'');", ())
    elif kind == 4:  # غلام: آرایهٔ رشته‌ای ردیفی سلول می‌دهد
        case("E07", f"strarr-{i}",
             f"y=strfind([{dq(s)} {dq(b)}],{dq(a)});",
             CELLR([NUM(starts(s, a)), NUM(starts(b, a))]))
    elif kind == 5:  # غلام: آرایهٔ رشته‌ای ستونی شکل را نگه می‌دارد
        case("E07", f"strcol-{i}",
             f"y=strfind([{dq(s)};{dq(b)}],{q(a)});",
             CELLC([NUM(starts(s, a)), NUM(starts(b, a))]))
    elif kind == 6:  # غلام: سلول char ردیفی
        case("E07", f"cellstr-{i}",
             f"y=strfind({{{q(s)},{q(b)}}},{q(a)});",
             CELLR([NUM(starts(s, a)), NUM(starts(b, a))]))
    else:  # غلام: سلول char ستونی
        case("E07", f"cellcol-{i}",
             f"y=strfind({{{q(s)};{q(b)}}},{q(a)});",
             CELLC([NUM(starts(s, a)), NUM(starts(b, a))]))

# ---- X09 D13 deep: string scalar must return double vector ----
for i in range(36):
    kind = i % 9
    a, b = word().lower(), word().lower()
    s = a + b + a
    if kind == 0:  # غلام: صورت اصلی D13، رشته/رشته
        case("X09", f"strstr-{i}",
             f"y=strfind({dq(s)},{dq(a)});", NUM(starts(s, a)))
    elif kind == 1:  # غلام: رشته با الگوی char هم اسکالر است
        case("X09", f"strchar-{i}",
             f"y=strfind({dq(s)},{q(a)});", NUM(starts(s, a)))
    elif kind == 2:  # غلام: char با الگوی رشته‌ای؛ سند: بردار double
        case("X09", f"charstr-{i}",
             f"y=strfind({q(s)},{dq(a)});", NUM(starts(s, a)))
    elif kind == 3:  # غلام: ["..."] همان اسکالر ۱×۱ رشته‌ای است
        case("X09", f"bracket1x1-{i}",
             f"y=strfind([{dq(s)}],{dq(a)});", NUM(starts(s, a)))
    elif kind == 4:  # غلام: کلاس خروجی double است نه cell
        case("X09", f"class-{i}",
             f"y=class(strfind({dq(s)},{dq(a)}));", "double")
    elif kind == 5:  # غلام: مصرف پایین‌دستی isempty/numel/جمع
        sub = (i // 9) % 3
        if sub == 0:
            case("X09", f"isempty-{i}",
                 f"y=isempty(strfind({dq(a)},\"zz\"));", NUMR([1]))
        elif sub == 1:
            case("X09", f"numel-{i}",
                 f"y=numel(strfind({dq(s)},{dq(a)}));",
                 NUMR([len(starts(s, a))]))
        else:
            case("X09", f"plus-{i}",
                 f"y=strfind({dq(s)},{dq(a)})+1;",
                 NUM([x + 1 for x in starts(s, a)]))
    elif kind == 6:  # غلام: هم‌پوشانی روی اسکالر رشته‌ای
        case("X09", f"overlap-{i}",
             'y=strfind("aaaa","aa");', NUM([1, 2, 3]))
    elif kind == 7:  # غلام: بی‌تطابقی/الگوی تهی/رشتهٔ تهی، هر سه []
        sub = (i // 9) % 3
        src = [f'y=strfind({dq(a)},"zz");',
               f'y=strfind({dq(s)},"");',
               f'y=strfind("",{dq(a)});'][sub]
        case("X09", f"empty-{i}", src, ())
    else:  # غلام: حساسیت به حالت، فاصله و الگوی بلندتر از متن
        sub = (i // 9) % 3
        if sub == 0:
            case("X09", f"case-{i}",
                 f"y=strfind({dq(a.capitalize())},{dq(a)});",
                 NUM(starts(a.capitalize(), a)))
        elif sub == 1:
            t = a + " " + b
            case("X09", f"space-{i}",
                 f'y=strfind({dq(t)}," ");', NUM([len(a) + 1]))
        else:
            case("X09", f"longer-{i}",
                 f"y=strfind({dq(a)},{dq(a + b)});", ())

# ---- X10 documented ForceCellOutput / pattern pat rejected ----
for i in range(12):
    kind = i % 6
    a, b = word().lower(), word().lower()
    s = a + b + a
    cell1 = CELLR([NUM(starts(s, a))])
    if kind == 0:  # غلام: مثال مستند ForceCellOutput روی char
        case("X10", f"fcotruechar-{i}",
             f"y=strfind({q(s)},{q(a)},'ForceCellOutput',true);",
             cell1)
    elif kind == 1:  # غلام: ForceCellOutput true روی اسکالر رشته‌ای
        case("X10", f"fcotruestr-{i}",
             f"y=strfind({dq(s)},{dq(a)},'ForceCellOutput',true);",
             cell1)
    elif kind == 2:  # غلام: false یعنی پیش‌فرض؛ اسکالر بردار می‌دهد
        case("X10", f"fcofalse-{i}",
             f"y=strfind({dq(s)},{dq(a)},'ForceCellOutput',false);",
             NUM(starts(s, a)))
    elif kind == 3:  # غلام: مقدار عددی 1 مستند است
        case("X10", f"fcoone-{i}",
             f"y=strfind({q(s)},{q(a)},'ForceCellOutput',1);",
             cell1)
    elif kind == 4:  # غلام: الگوی pattern روی char (مثال سند)
        case("X10", f"patternchar-{i}",
             f"y=strfind({q(a + '1' + b)},lettersPattern);",
             NUM([j + 1 for j, ch in enumerate(a + "1" + b)
                  if ch.isalpha()]))
    else:  # غلام: الگوی pattern روی اسکالر رشته‌ای
        case("X10", f"patternstr-{i}",
             f"y=strfind({dq(a + '1' + b)},lettersPattern);",
             NUM([j + 1 for j, ch in enumerate(a + "1" + b)
                  if ch.isalpha()]))

# ---- O08 oracle-uncertain (NOT defects, not pinned) ----
for i in range(8):
    kind = i % 8
    a, b = word().lower(), word().lower()
    s = a + b + a
    if kind == 0:  # غلام: false روی آرایهٔ رشته‌ای سلول را برمی‌دارد؟
        case("O08", f"fcofalsearr-{i}",
             f"y=strfind([{dq(s)} {dq(b)}],{dq(a)},"
             f"'ForceCellOutput',false);",
             CELLR([NUM(starts(s, a)), NUM(starts(b, a))]))
    elif kind == 1:  # غلام: false روی سلول char
        case("O08", f"fcofalsecell-{i}",
             f"y=strfind({{{q(s)},{q(b)}}},{q(a)},"
             f"'ForceCellOutput',false);",
             CELLR([NUM(starts(s, a)), NUM(starts(b, a))]))
    elif kind == 2:  # غلام: ورودی missing رشته‌ای
        case("O08", f"missing-{i}",
             f"y=strfind(string(missing),{dq(a)});", ())
    elif kind == 3:  # غلام: آرایهٔ رشته‌ای تهی
        case("O08", f"emptyarr-{i}",
             f"y=strfind(strings(0,0),{dq(a)});", CELLR([]))
    elif kind == 4:  # غلام: الگوی رشته‌ای غیراسکالر
        case("O08", f"patarr-{i}",
             f"y=strfind({dq(s)},[{dq(a)} {dq(b)}]);",
             NUM(starts(s, a)))
    elif kind == 5:  # غلام: ماتریس char چندردیفی
        case("O08", f"charmat-{i}",
             f"y=strfind([{q(a)};{q(b)}],{q(a)});",
             NUM(starts(a, a)))
    elif kind == 6:  # غلام: ForceCellOutput همراه pattern
        case("O08", f"fcopattern-{i}",
             f"y=strfind({q(a)},lettersPattern,"
             f"'ForceCellOutput',true);",
             CELLR([NUM(list(range(1, len(a) + 1)))]))
    else:  # غلام: حساسیت نام گزینه به حالت حروف
        case("O08", f"fcolower-{i}",
             f"y=strfind({q(s)},{q(a)},'forcecelloutput',true);",
             CELLR([NUM(starts(s, a))]))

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
        ('y=strfind("hello","ll");', "[3] double, not 1x1 cell"),
        ("y=strfind('hello',\"ll\");", "[3] double (char str)"),
        ('y=strfind("hello","z");', "[] empty double"),
        ("y=strfind('hello','ll','ForceCellOutput',true);",
         "{[3]} 1x1 cell"),
        ("y=strfind('a1b',lettersPattern);", "[1 3] pattern pat")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
