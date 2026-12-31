#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1436 differential fuzzer: D17 remainder + char-matrix
truncation surfaces (Lane 4).  No fixes; mr.py and ext untouched.

Primary rerun of fuzz1320 (verbatim) after step 1426: D17 is down
from 42 to 8, namely reverse 5 and strlength 3, every one a pair
of unequal-length rows.  The other five D17 surfaces (upper,
lower, strtrim, deblank, sprintf %s) are closed.  Verdict on the
8: oracle error in fuzz1320, not a Taraz defect.  Its wants kept
the blank padding as data (reverse(['alpha';'mu   ']) ->
('ahpla','   um'); strlength -> [5;5]).  Documented conversion
semantics say the opposite: MathWorks `string` reference (read
this run) converts a char array row by row to a string column
and trailing padding is not part of a row's text (cellstr and
convertCharsToStrings behave the same, and are green in Taraz);
the text-function family therefore sees deblanked rows, so
reverse re-pads on the right (('ahpla','um   ')) and strlength
counts [5;2].  Corroboration: RunMat's strlength reference
(third party, parity not asserted there) gives exactly
char("cat","giraffe") -> [3;7] with padding excluded and a
single char vector's explicit trailing spaces counted; Taraz
matches both halves.  MathWorks Answers on strlength (R2023b)
lists valid inputs as string array / character vector / cell
array of character vectors, so the multi-row form is an
undocumented extension either way; nothing documents padding
as data for these two functions.  GNU Octave 8.4.0 has neither
reverse nor strlength (exist 0, checked below), so no Octave
differential exists for the 8 themselves.

Adjacent truncation surfaces, classified:
  V17  the original 42 D17 shapes with corrected wants (42).
  E13  documented adjacent char-matrix behaviour, green (48):
       cellstr/string/convertCharsToStrings/char rows,
       base2dec/hex2dec/bin2dec rows, strcmp/strncmp/strcmpi
       rows, count/contains/startsWith/endsWith per row,
       replace/erase/strrep rows, extractBefore/After/Between,
       insertBefore/After, append, split, pad, strip,
       sprintf %s row-wise and %c column-major, double/size,
       elementwise ==, join.
  X16  REAL DEFECT, proven: char matrix as a plain array is
       truncated to its first row or rejected.  flip/fliplr/
       flipud, transpose and ', sort (both dims, descend),
       sortrows (incl. column vector and index output),
       unique/ismember/setdiff/intersect/union with 'rows',
       unique of a char matrix, horzcat/vertcat/cat and [A B],
       two-subscript and linear indexing, a(:), reshape,
       repmat, rot90, circshift, permute, isletter/isspace/
       isstrprop elementwise, max/min per column, strjust
       right, strcat row-wise, strvcat, row assignment.
       Oracle: documented MATLAB array semantics (a char array
       is an array; sortrows reference explicitly sorts
       character arrays in dictionary order) plus the Octave
       differential below, which agrees on every classic
       surface sampled.  Octave differs from MATLAB on
       strcmp char-matrix (scalar 0 there, row-wise in Taraz)
       and sprintf %s (column-major there), so those two are
       NOT taken from Octave.
  X17  REAL DEFECT, proven by sibling inconsistency: text
       functions whose siblings are row-wise in Taraz truncate
       to the first row or reject a char matrix: matches
       (contains/startsWith/count are row-wise),
       eraseBetween/replaceBetween (extractBetween and
       extractBefore/After are row-wise), extract with a
       pattern (rejected) and with a literal (first row),
       splitlines (first row only).
  O14  oracle-uncertain, counted, never pinned: padding as
       data in contains/endsWith/count, regexp/regexprep
       first-row (Octave warns and uses only the first row,
       so MATLAB may too), strfind first-row (Octave flattens
       column-major), compose %s padding, strjoin rejecting
       char, strtok accepting char matrix (Octave rejects),
       strsplit first-row (Octave rejects 2-D), sscanf and
       textscan on a char matrix, validatestring, join
       deblanking, append with char-matrix second argument.
"""
import contextlib
import importlib.util
import io
import shutil
import subprocess
from collections import Counter

import numpy as np

import mr

# غلام: بازاجرای عین fuzz1320 برای شمار ماندهٔ D17 پس از گام ۱۴۲۶
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)
print("primary rerun fuzz1320: cases=%d elements=%d mismatches=%d"
      % (_f.CASES, _f.ELEMENTS, len(_f.MISMATCHES)))
print("D17 with step-1320 oracle:", _f.BY_CLS.get("D17", 0))
_lab = Counter(label.rsplit("-", 1)[0]
               for cls, label, *_ in _f.MISMATCHES if cls == "D17")
print("D17 breakdown:", dict(sorted(_lab.items())))

# غلام: تفاضلی Octave روی سطح‌های کلاسیک ماتریس نویسه‌ای
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(exist('reverse'))", "0"),
    ("disp(exist('strlength'))", "0"),
    ("disp(upper(['ab';'c ']))", "AB C"),
    ("disp(sortrows(['ba';'ab']))", "ab ba"),
    ("disp(sort(['ba';'ab']))", "aa bb"),
    ("disp(fliplr(['ab';'c ']))", "ba c"),
    ("disp(flipud(['ab';'cd']))", "cd ab"),
    ("disp(transpose(['ab';'cd']))", "ac bd"),
    ("disp(unique(['ab';'ab';'cd'],'rows'))", "ab cd"),
    ("disp(isletter(['a1';'b ']))", "1 0 1 0"),
    ("disp(strcat(['ab';'c '],'X'))", "abX cX"),
    ("disp(strjust(['ab';'c '],'right'))", "ab c"),
    ("disp(cellstr(['ab';'c ']))", "{ [1,1] = ab [2,1] = c }"),
    ("disp(reshape(['ab';'cd'],1,4))", "acbd"),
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
NUMC, NUMR, S, SCOL = _f.NUMC, _f.NUMR, _f.S, _f.SCOL
CHARMAT, CELLR, CELLC = _f.CHARMAT, _f.CELLR, _f.CELLC
SEED = 14361436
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


def mat(rows):  # غلام: لفظ ماتریس نویسه‌ای با پدینگ راست
    w = max(len(r) for r in rows)
    return "[" + ";".join(q(r.ljust(w)) for r in rows) + "]"


# ---- V17: original D17 shapes, corrected wants (42) ----
for i in range(42):
    kind = i % 7
    a, b = word(), word()
    lit = mat([a, b])
    w = max(len(a), len(b))
    if kind == 0:  # غلام: reverse روی ردیف دی‌بلنک‌شده، پدینگ راست
        case("V17", f"reverse-{i}", f"y=reverse({lit});",
             CHARMAT([a[::-1], b[::-1]]))
    elif kind == 1:
        case("V17", f"upper-{i}", f"y=upper({lit});",
             CHARMAT([a.upper(), b.upper()]))
    elif kind == 2:
        case("V17", f"lower-{i}",
             f"y=lower({mat([a.upper(), b.upper()])});",
             CHARMAT([a.lower(), b.lower()]))
    elif kind == 3:
        case("V17", f"strtrim-{i}",
             f"y=strtrim({mat([' ' + a + ' ', ' ' + b + ' '])});",
             CHARMAT([a, b]))
    elif kind == 4:
        case("V17", f"deblank-{i}",
             f"y=deblank({mat([a + '  ', b + ' '])});",
             CHARMAT([a, b]))
    elif kind == 5:  # غلام: sprintf ‏%s هر ردیف را دی‌بلنک می‌خورد
        case("V17", f"sprintf-{i}", f"y=sprintf('%s|',{lit});",
             a + "|" + b + "|")
    else:  # غلام: strlength پدینگ را نمی‌شمارد، بردار ستونی
        case("V17", f"strlength-{i}", f"y=strlength({lit});",
             NUMC([len(a), len(b)]))

# ---- E13 documented adjacent surface (48, must stay green) ----
for i in range(48):
    kind, turn = i % 12, i // 12
    a, b, c = word(), word(), word()
    lit = mat([a, b])
    if kind == 0:  # غلام: تبدیل ردیفی به سلول و رشته
        case("E13", f"convert-rows-{i}",
             [f"y=cellstr({lit});", f"y=string({lit});",
              f"y=convertCharsToStrings({lit});",
              f"y=char({q(a)},{q(b)},{q(c)});"][turn],
             [CELLC([a, b]), SCOL([a, b]), SCOL([a, b]),
              CHARMAT([a, b, c])][turn])
    elif kind == 1:  # غلام: مبنای عددی هر ردیف جدا خوانده می‌شود
        n1, n2 = int(rng.integers(16, 256)), int(rng.integers(16, 256))
        case("E13", f"base-rows-{i}",
             [f"y=hex2dec({mat([format(n1, 'X'), format(n2, 'X')])});",
              f"y=base2dec({mat([format(n1, 'x'), format(n2, 'x')])},16);",
              f"y=bin2dec({mat([format(n1 % 32, '05b'), format(n2 % 32, '05b')])});",
              f"y=dec2hex({n1});"][turn],
             [NUMC([n1, n2]), NUMC([n1, n2]),
              NUMC([n1 % 32, n2 % 32]),
              format(n1, "X")][turn])
    elif kind == 2:  # غلام: مقایسهٔ ردیفی strcmp و خویشاوندانش
        case("E13", f"strcmp-rows-{i}",
             [f"y=strcmp({lit},{q(a)});",
              f"y=strncmp({lit},{q(a[:2])},2);",
              f"y=strcmpi({mat([a.upper(), b.upper()])},{q(a)});",
              f"y=strncmpi({lit},{q(a[:2].upper())},2);"][turn],
             [NUMC([1, a == b]), NUMC([1, b[:2] == a[:2]]),
              NUMC([1, a.lower() == b.lower()]),
              NUMC([1, b[:2].lower() == a[:2].lower()])][turn])
    elif kind == 3:  # غلام: جست‌وجوی ردیفی count و contains و جهت‌ها
        case("E13", f"search-rows-{i}",
             [f"y=count({mat([a + a, b])},{q(a)});",
              f"y=contains({lit},{q(a)});",
              f"y=startsWith({lit},{q(a[:1])});",
              f"y=endsWith({mat([a, a[::-1]])},{q(a[-1:])});"][turn],
             [NUMC([2, b.count(a)]), NUMC([1, a in b]),
              NUMC([1, b[:1] == a[:1]]),
              NUMC([1, a[0] == a[-1]])][turn])
    elif kind == 4:  # غلام: جایگزینی ردیفی replace و erase و strrep
        case("E13", f"replace-rows-{i}",
             [f"y=replace({mat([a + a, b + b])},{q(a)},'X');",
              f"y=erase({mat([a + b, b + a])},{q(a)});",
              f"y=strrep({mat([a + a, b])},{q(a)},'XY');",
              f"y=replace({lit},{q(a[:1])},'#');"][turn],
             [CHARMAT(["XX", (b + b).replace(a, "X")]),
              CHARMAT([b, (b + a).replace(a, "")]),
              CHARMAT(["XYXY", b.replace(a, "XY")]),
              CHARMAT([a.replace(a[:1], "#"),
                       b.replace(a[:1], "#")])][turn])
    elif kind == 5:  # غلام: استخراج ردیفی extractBefore و خویشاوندان
        case("E13", f"extract-rows-{i}",
             [f"y=extractBefore({mat([a + '-' + b, c + '-' + a])},'-');",
              f"y=extractAfter({mat([a + '-' + b, c + '-' + a])},'-');",
              f"y=extractBetween({mat(['[' + a + ']', '[' + b + ']'])},'[',']');",
              f"y=insertBefore({lit},{q(a[:1])},'Q');"][turn],
             [CHARMAT([a, c]), CHARMAT([b, a]), CHARMAT([a, b]),
              CHARMAT(["Q" + a, b.replace(a[:1], "Q" + a[:1])])][turn])
    elif kind == 6:  # غلام: چسباندن و شکافتن ردیفی append و split
        case("E13", f"append-split-{i}",
             [f"y=append([{dq(a)} {dq(b)}],'X');",
              f"y=split({mat([a + '-' + b, b + '-' + a])},'-');",
              f"y=insertAfter({lit},{q(a[-1:])},'Q');",
              f"y=join([{dq(a)} {dq(b)}],'-');"][turn],
             [S([a + "X", b + "X"]),
              ("#cell", ((a, b), (b, a))),
              CHARMAT([a.replace(a[-1:], a[-1:] + "Q"),
                       b.replace(a[-1:], a[-1:] + "Q")]),
              S([a + "-" + b])][turn])
    elif kind == 7:  # غلام: ویرایش ردیفی pad و strip و upper
        wdt = max(len(a), len(b)) + 2
        case("E13", f"edit-rows-{i}",
             [f"y=pad({lit},{wdt});",
              f"y=strip({mat([' ' + a + ' ', ' ' + b + ' '])});",
              f"y=upper({lit});",
              f"y=deblank({mat([a + ' ', b + '  '])});"][turn],
             [CHARMAT([a.ljust(wdt), b.ljust(wdt)]),
              CHARMAT([a, b]), CHARMAT([a.upper(), b.upper()]),
              CHARMAT([a, b])][turn])
    elif kind == 8:  # غلام: sprintf ردیفی و ستونی و compose
        case("E13", f"format-rows-{i}",
             [f"y=sprintf('%s|',{lit});",
              "y=sprintf('%c','ab');",
              f"y=compose('%s',[{dq(a)} {dq(b)}]);",
              f"y=sprintf('%s-%s',{q(a)},{q(b)});"][turn],
             [a + "|" + b + "|", "ab",
              CELLR([a, b]),
              a + "-" + b][turn])
    elif kind == 9:  # غلام: اندازه و کد و برابری عنصری ماتریس
        case("E13", f"array-props-{i}",
             [f"y=size({lit});", "y=double(['ab';'c ']);",
              "y=['ab';'cd']=='ab';", f"y=numel({lit});"][turn],
             [NUMR([2, max(len(a), len(b))]),
              ((97.0, 98.0), (99.0, 32.0)),
              NUMR([1, 1]) if False else
              ((1.0, 1.0), (0.0, 0.0)),
              NUMR([2 * max(len(a), len(b))])][turn])
    elif kind == 10:  # غلام: reverse و strlength روی سلول و رشته
        case("E13", f"reverse-forms-{i}",
             [f"y=reverse({{{q(a)},{q(b)}}});",
              f"y=reverse([{dq(a)} {dq(b)}]);",
              f"y=strlength({{{q(a)},{q(b)}}});",
              f"y=strlength({q(a + ' ')});"][turn],
             [CELLR([a[::-1], b[::-1]]), S([a[::-1], b[::-1]]),
              NUMR([len(a), len(b)]), NUMR([len(a) + 1])][turn])
    else:  # غلام: نوع و شکل ماتریس نویسه‌ای
        case("E13", f"type-props-{i}",
             [f"y=ischar({lit});", f"y=class({lit});",
              "y=iscolumn(['a';'b']);", f"y=length({lit});"][turn],
             [NUMR([1]), "char", NUMR([1]),
              NUMR([max(len(a), len(b))])][turn])

# ---- X16 char matrix as plain array: truncation (60) ----
# غلام: هر قالب با دو حرف متمایز ساخته می‌شود تا برش سطر نخست دیده شود
for i in range(60):
    kind = i % 20
    x, yv = "bcdefghj"[i % 8], "klmnprst"[(i // 8) % 8]
    r1, r2 = x + "a", yv + "z"          # ردیف‌ها: xa و yz
    lit = mat([r1, r2])
    if kind == 0:
        case("X16", f"flipud-{i}", f"y=flipud({lit});",
             CHARMAT([r2, r1]))
    elif kind == 1:
        case("X16", f"fliplr-{i}", f"y=fliplr({lit});",
             CHARMAT([r1[::-1], r2[::-1]]))
    elif kind == 2:
        case("X16", f"flip-dim-{i}",
             f"y=flip({lit},{1 + (i // 20) % 2});",
             CHARMAT([r2, r1]) if (i // 20) % 2 == 0
             else CHARMAT([r1[::-1], r2[::-1]]))
    elif kind == 3:
        case("X16", f"transpose-{i}",
             f"y=transpose({lit});" if i % 40 < 20
             else f"y={lit}';",
             CHARMAT([r1[0] + r2[0], r1[1] + r2[1]]))
    elif kind == 4:  # غلام: sort پیش‌فرض هر ستون را جدا مرتب می‌کند
        case("X16", f"sort-dim1-{i}", f"y=sort({lit});",
             CHARMAT(["".join(sorted(col))
                      for col in zip(r1, r2)][0:1] +
                     ["".join(sorted(col))
                      for col in zip(r1, r2)][1:2])
             if False else
             ("#char", tuple("".join(s) for s in
                             zip(*[sorted(c) for c in zip(r1, r2)]))))
    elif kind == 5:
        case("X16", f"sort-dim2-{i}", f"y=sort({lit},2);",
             CHARMAT(["".join(sorted(r1)), "".join(sorted(r2))]))
    elif kind == 6:
        case("X16", f"sortrows-{i}",
             f"y=sortrows({mat([r2, r1])});",
             CHARMAT(sorted([r1, r2])))
    elif kind == 7:
        case("X16", f"sortrows-col-{i}",
             f"y=sortrows({lit},2);",
             CHARMAT(sorted([r1, r2], key=lambda r: r[1])))
    elif kind == 8:
        case("X16", f"unique-rows-{i}",
             f"y=unique({mat([r1, r1, r2])},'rows');",
             CHARMAT(sorted({r1, r2})))
    elif kind == 9:
        case("X16", f"set-rows-{i}",
             [f"y=ismember({lit},{mat([r2, 'qq'])} ,'rows');",
              f"y=setdiff({lit},{mat([r2, 'qq'])},'rows');",
              f"y=intersect({lit},{mat([r2, 'qq'])},'rows');"][i % 3],
             [NUMC([0, 1]), r1, r2][i % 3])
    elif kind == 10:
        case("X16", f"cat-{i}",
             [f"y=horzcat({lit},['x';'y']);",
              f"y=vertcat({q(r1)},{q(r2)});",
              f"y=cat(2,['a';'b'],['c';'d']);",
              f"y=[{lit} ['x';'y']];"][i % 4],
             [CHARMAT([r1 + "x", r2 + "y"]), CHARMAT([r1, r2]),
              CHARMAT(["ac", "bd"]),
              CHARMAT([r1 + "x", r2 + "y"])][i % 4])
    elif kind == 11:
        case("X16", f"index2-{i}",
             [f"a={lit};y=a(2,:);", f"a={lit};y=a(:,2);",
              f"a={lit};y=a(end,:);", f"a={lit};y=a(:,end);"][i % 4],
             [r2, CHARMAT([r1[1], r2[1]]), r2,
              CHARMAT([r1[1], r2[1]])][i % 4])
    elif kind == 12:  # غلام: اندیس خطی ستون‌محور است
        case("X16", f"index-linear-{i}",
             [f"a={lit};y=a(2);", f"a={lit};y=a(:);",
              f"a={lit};y=a(3);"][i % 3],
             [r2[0], CHARMAT([r1[0], r2[0], r1[1], r2[1]]),
              r1[1]][i % 3])
    elif kind == 13:
        case("X16", f"reshape-{i}",
             [f"y=reshape({lit},1,4);", f"y=reshape({lit},4,1);",
              f"y=permute({lit},[2 1]);"][i % 3],
             [r1[0] + r2[0] + r1[1] + r2[1],
              CHARMAT([r1[0], r2[0], r1[1], r2[1]]),
              CHARMAT([r1[0] + r2[0], r1[1] + r2[1]])][i % 3])
    elif kind == 14:
        case("X16", f"repmat-{i}",
             [f"y=repmat({q(r1)},2,1);", f"y=repmat({lit},1,2);",
              f"y=repmat({lit},2,1);"][i % 3],
             [CHARMAT([r1, r1]), CHARMAT([r1 + r1, r2 + r2]),
              CHARMAT([r1, r2, r1, r2])][i % 3])
    elif kind == 15:
        case("X16", f"rot-circ-{i}",
             [f"y=rot90({lit});", f"y=circshift({lit},1);",
              f"y=circshift({lit},[0 1]);"][i % 3],
             [CHARMAT([r1[1] + r2[1], r1[0] + r2[0]]),
              CHARMAT([r2, r1]),
              CHARMAT([r1[::-1], r2[::-1]])][i % 3])
    elif kind == 16:  # غلام: آزمون عنصری روی همهٔ ماتریس
        case("X16", f"elementwise-{i}",
             ["y=isletter(['a1';'b ']);", "y=isspace(['a ';' b']);",
              "y=isstrprop(['a1';'b2'],'digit');"][i % 3],
             [((1.0, 0.0), (1.0, 0.0)), ((0.0, 1.0), (1.0, 0.0)),
              ((0.0, 1.0), (0.0, 1.0))][i % 3])
    elif kind == 17:
        case("X16", f"maxmin-{i}",
             [f"y=max({lit});", f"y=min({lit});",
              f"y=max({lit},[],2);"][i % 3],
             ["".join(max(c) for c in zip(r1, r2)),
              "".join(min(c) for c in zip(r1, r2)),
              CHARMAT([max(r1), max(r2)])][i % 3])
    elif kind == 18:  # غلام: strjust و strcat و strvcat کلاسیک ردیفی‌اند
        case("X16", f"classic-rows-{i}",
             ["y=strjust(['ab';'c '],'right');",
              f"y=strcat({mat([r1, 'c '])},'X');",
              f"y=strvcat({q(r1)},'c');",
              f"y=strcat({lit},['x';'y']);",
              "y=dec2hex([250;232]);",
              "y=sprintf('%c',['ab';'cd']);"][i % 6],
             [CHARMAT(["ab", " c"]),
              CHARMAT([r1 + "X", "cX "]),
              CHARMAT([r1, "c "]),
              CHARMAT([r1 + "x", r2 + "y"]),
              CHARMAT(["FA", "E8"]), "acbd"][i % 6])
    else:
        case("X16", f"assign-row-{i}",
             f"a={lit};a(2,:)='xy';y=a;",
             CHARMAT([r1, "xy"]))

# ---- X17 text functions truncating to first row (36) ----
for i in range(36):
    kind = i % 6
    a, b = word(), word()
    lit = mat([a, b])
    if kind == 0:  # غلام: matches خواهر contains است و ردیفی باید باشد
        case("X17", f"matches-rows-{i}",
             f"y=matches({lit},{q(a)});", NUMC([1, a == b]))
    elif kind == 1:
        case("X17", f"erasebetween-rows-{i}",
             f"y=eraseBetween({mat(['[' + a + ']', '[' + b + ']'])},'[',']');",
             CHARMAT(["[]", "[]"]))
    elif kind == 2:
        case("X17", f"replacebetween-rows-{i}",
             f"y=replaceBetween({mat(['[' + a + ']', '[' + b + ']'])},'[',']','Z');",
             CHARMAT(["[Z]", "[Z]"]))
    elif kind == 3:
        case("X17", f"extract-pattern-rows-{i}",
             f"y=extract({mat([a + '1', b + '22'])},digitsPattern);",
             ("#cell", ((("1",),), (("22",),))))
    elif kind == 4:
        case("X17", f"extract-literal-rows-{i}",
             f"y=extract({mat([a + 'x', b + 'x'])},'x');",
             CELLC(["x", "x"]))
    else:
        case("X17", f"splitlines-rows-{i}",
             f"y=splitlines({lit});", CELLC([a, b]))

# ---- O14 oracle-uncertain (24, NOT defects, not pinned) ----
for i in range(24):
    kind = i % 8
    a, b = word(), word()
    lit = mat([a, b])
    if kind == 0:  # غلام: پدینگ در contains و endsWith و append داده است یا نه
        case("O14", f"padding-search-{i}",
             [f"y=contains({lit},' ');",
              f"y=endsWith({lit},{q(a[-1:])});",
              f"y=append({lit},'X');",
              f"y=join({lit},'-');"][i % 4],
             [NUMC([0, 0]), NUMC([1, b[-1:] == a[-1:]]),
              CHARMAT([a + "X", b + "X"]), a + "-" + b][i % 4])
    elif kind == 1:
        case("O14", f"regexp-rows-{i}",
             "y=regexp(['a1';'b2'],'\\d','match');",
             ("#cell", ((("1",),), (("2",),))))
    elif kind == 2:
        case("O14", f"strfind-rows-{i}",
             "y=strfind(['aba';'bab'],'a');",
             ("#cell", ((NUMR([1, 3]),), (NUMR([2]),))))
    elif kind == 3:
        case("O14", f"compose-padding-{i}",
             f"y=compose('%s',{lit});", CELLC([a, b]))
    elif kind == 4:
        case("O14", f"strjoin-char-{i}",
             f"y=strjoin({lit},'-');", a + "-" + b)
    elif kind == 5:
        case("O14", f"strsplit-rows-{i}",
             "y=strsplit(['a b';'c d']);",
             ("#cell", (("a", "b"), ("c", "d"))))
    elif kind == 6:
        case("O14", f"sscanf-char-{i}",
             "y=sscanf(['12';'34'],'%d %d');", NUMC([12, 34]))
    else:
        case("O14", f"regexprep-rows-{i}",
             "y=regexprep(['a1';'b2'],'\\d','#');",
             CHARMAT(["a#", "b#"]))

print("extension cases=%d mismatches=%d" % (CASES, len(MISMATCHES)))
print("extension totals:", dict(sorted(TOTALS.items())))
print("extension green:", dict(sorted(GREEN.items())),
      "total", sum(GREEN.values()))
for cls in sorted(BY_CLS):
    print("extension", cls, BY_CLS[cls], "of", TOTALS[cls])
_lab2 = Counter((cls, label.rsplit("-", 1)[0])
                for cls, label, *_ in MISMATCHES)
print("by label:", dict(sorted(_lab2.items())))
seen = set()
for cls, label, src, got, want in MISMATCHES:
    key = (cls, label.rsplit("-", 1)[0])
    if key not in seen:
        seen.add(key)
        print(f"first {cls}/{key[1]}: {src} got={got} want={want}")

print("minimal repros (got vs documented want):")
for src, want in [
        ("y=reverse(['alpha';'mu   ']);",
         "('ahpla','um   ') deblanked rows; D17 want was oracle error"),
        ("y=strlength(['alpha';'mu   ']);",
         "[5;2] padding excluded; D17 want [5;5] was oracle error"),
        ("y=flipud(['ab';'cd']);", "('cd','ab') array flip"),
        ("y=sortrows(['ba';'ab']);", "('ab','ba') dictionary rows"),
        ("y=transpose(['ab';'cd']);", "('ac','bd')"),
        ("a=['ab';'cd'];y=a(2,:);", "'cd' row indexing"),
        ("y=matches(['ab';'cd'],'ab');", "[1;0] row-wise like contains"),
        ("y=eraseBetween(['a[x]b';'c[y]d'],'[',']');",
         "('a[]b','c[]d') row-wise like extractBetween")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
