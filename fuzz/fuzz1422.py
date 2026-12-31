#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1422 differential fuzzer: D12/D14 deepened (Lane 4).

Deepens step 1375 (X03/X04) with new documented-semantics angles;
no fixes, no mr.py/ext edits.  Oracle sources read this run:
MathWorks base2dec/hex2dec/bin2dec/sscanf references (R2021b
pages) and a MathWorks Answers sscanf count example, plus GNU
Octave 8.4.0 differential on this machine (fixed expressions
below; Octave diverges where noted and is then NOT the oracle).

Documented semantics used:
  - base2dec/hex2dec/bin2dec: multi-row char array or cell array
    of char vectors -> numeric COLUMN vector, one value per row;
    string array -> same dimensions.  base is an integer 2..36,
    letters either case, baseStr cannot represent a negative
    number.  Since R2020a hex2dec/bin2dec text may carry the
    literal prefixes 0x/0X and 0b/0B and type suffixes (doc
    example bin2dec('0b11111111s8') == -1).  Leading/trailing
    spaces are handled (MathWorks Answers staff reply; Octave
    agrees), embedded spaces are not.
  - sscanf: %[...] is a character (pattern-matching) conversion,
    "read only characters in the brackets up to the first
    nonmatching character or whitespace" (doc example %[mus]
    reads 'summer ' as 'summ').  Character-only formats return a
    char row vector; mixing numeric and character specifiers
    makes A numeric double with each character as its code, even
    when all numeric fields are skipped ('%*d %s' doc note).
    %* suppresses a field, width is a maximum, literal text is
    matched and ignored, formatSpec repeats until end/mismatch,
    a multi-row char input is read in COLUMN order, sizeA n
    reads at most n fields for text, [m n] fills column order.
  - count is the number of successful CONVERSIONS (fields), not
    output elements: MathWorks Answers example
    sscanf('5 strings and 4 spaces','%d%s%s%d%s') gives an
    18-element A with count 5; Octave agrees (scanset-only
    count 1, '%[a-z]%d' count 2, '%s' two words count 2, while
    '%c' counts each character).  Step 1375 X04's count want
    (len(word)+1) was therefore an ORACLE ERROR in that subkind;
    the corrected want is pinned in X15, and Taraz's element
    count for %s (9 for two words) is an adjacent real defect.
  - Oracle errors resolved from step 1375 O05: signed text
    base2dec('-ff',16) must ERROR (documented, Taraz already
    does; Octave returns NaN and diverges), and a symbol-string
    base (Octave extension) must error because base is a
    documented integer 2..36.  Invalid digits error in MATLAB
    (Octave returns NaN per row and diverges); Taraz errors.
  - dec2hex/dec2bin returning cell instead of char matrix is
    already catalogued (step 1026 D1) and is NOT recounted here;
    only the hex2dec(dec2hex(...)) composition is green E11.

Classes: E11 documented adjacent surface (must stay green),
X14 D12 deep defects, X15 D14 deep defects (incl. corrected
count and adjacent %s-count / char-matrix column order),
O12 oracle-uncertain (counted, never pinned).
"""
import contextlib
import importlib.util
import io
import shutil
import subprocess
from collections import Counter

import numpy as np

import mr

# غلام: بازاجرای عین fuzz1320 برای شمار پیش/پس D12 و D14
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)
print("primary rerun fuzz1320: cases=%d elements=%d mismatches=%d"
      % (_f.CASES, _f.ELEMENTS, len(_f.MISMATCHES)))
for cls in ("D12", "D14", "D17", "D19"):  # غلام: شمار پیش/پس رده‌ها
    print(cls, "after", _f.BY_CLS.get(cls, 0))

# غلام: تفاضلی Octave روی عبارت‌های ثابت؛ واگرایی‌ها در یادداشت‌اند
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(hex2dec(char('FF','0A'))')", "255 10"),
    ("disp(hex2dec(char('FF','A'))')", "255 10"),
    ("disp(hex2dec([' FF';' 0A'])')", "255 10"),
    ("disp(base2dec(['1B';'10'],12)')", "23 12"),
    ("disp(sscanf('summer ','%[mus]'))", "summ"),
    ("disp(sscanf('alpha42','%*[a-z]%d'))", "42"),
    ("disp(sscanf('42alpha','%*d%[a-z]')')", "97 108 112 104 97"),
    ("disp(sscanf('ABCdef','%[A-Z]%[a-z]'))", "ABCdef"),
    ("[v,c]=sscanf('alpha42','%[a-z]%d');disp(c)", "2"),
    ("[v,c]=sscanf('alpha beta','%s');disp(c)", "2"),
    ("[v,c,e,nx]=sscanf('42alpha','%[a-z]');disp([c nx])", "0 1"),
    ("disp(sscanf(['ab';'cd'],'%s'))", "acbd"),
    ("disp(sscanf('alpha42','%[a-z]',2))", "alpha"),
    ("disp(sscanf('a=1;b=2;','%[a-z]=%d;')')", "97 1 98 2"),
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
NUMR, NUMC = _f.NUMR, _f.NUMC
SEED = 14221422
rng = np.random.default_rng(SEED)
WORDS = _f.WORDS
CASES = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()
TOTALS = Counter()


def word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


def num(lo=1, hi=100):
    return int(rng.integers(lo, hi))


def case(cls, label, src, want):  # غلام: یک مورد با want مستند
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


def charmat(rows):  # غلام: لفظ ماتریس نویسه‌ای با سطرهای هم‌طول
    return "[" + ";".join(q(r) for r in rows) + "]"


def codes(s):  # غلام: کد نویسه‌ها برای خروجی عددی آمیخته
    return [ord(c) for c in s]


# ---- E11 documented adjacent surface (must stay green) ----
for i in range(48):
    kind, turn = i % 12, i // 12
    a, b = word().lower(), word().lower()
    n1, n2, n3, n4 = num(16, 256), num(16, 256), num(16, 256), num(16, 256)
    if kind == 0:  # غلام: آرایهٔ رشته‌ای هم‌اندازه برمی‌گردد
        case("E11", f"hex-stringmat-{i}",
             f"y=hex2dec([{dq(format(n1,'X'))} {dq(format(n2,'X'))};"
             f"{dq(format(n3,'X'))} {dq(format(n4,'X'))}]);",
             ((float(n1), float(n2)), (float(n3), float(n4))))
    elif kind == 1:  # غلام: مثال مستند base2dec رشته‌ای مبنای ۸
        case("E11", f"base8-stringrow-{i}",
             'y=base2dec(["1777" "172" "16"],8);',
             ((1023.0, 122.0, 14.0),))
    elif kind == 2:  # غلام: سلول دوبعدی ستون‌محور به ستون می‌ریزد
        case("E11", f"hex-cell2d-{i}",
             f"y=hex2dec({{{q(format(n1,'X'))},{q(format(n2,'X'))};"
             f"{q(format(n3,'X'))},{q(format(n4,'X'))}}});",
             NUMC([n1, n3, n2, n4]))
    elif kind == 3:  # غلام: ترکیب hex2dec روی dec2hex (مسیر سلولی)
        case("E11", f"hex-dec2hex-{i}",
             f"y=hex2dec(dec2hex([{n1};{n2}]));", NUMC([n1, n2]))
    elif kind == 4:  # غلام: ترکیب bin2dec روی dec2bin
        m1, m2 = n1 % 64, n2 % 64
        case("E11", f"bin-dec2bin-{i}",
             f"y=bin2dec(dec2bin([{m1};{m2}]));", NUMC([m1, m2]))
    elif kind == 5:  # غلام: حرف در مبنای بالای ۱۰، تک‌سطر
        case("E11", f"base-letters-{i}",
             ["y=base2dec('1B',12);", "y=base2dec('zz',36);",
              "y=base2dec('1b',12);", "y=base2dec('ZZ',36);"][turn],
             NUMC([[23], [1295], [23], [1295]][turn]))
    elif kind == 6:  # غلام: منفی مستنداً خطاست؛ want منفی O05 باطل بود
        case_err("E11", f"base-negative-{i}",
                 f"y=base2dec({q('-' + format(n1, 'x'))},16);")
    elif kind == 7:  # غلام: رقم نامعتبر و مبنای بیرون بازه و مبنای نمادی
        case_err("E11", f"base-invalid-{i}",
                 [f"y=hex2dec({charmat([format(n1,'02X'),'GG'])});",
                  "y=base2dec('ff',1);", "y=base2dec('ff',37);",
                  "y=base2dec('yyyzx','xyz');"][turn])
    elif kind == 8:  # غلام: متن لفظی در قالب sscanf
        case("E11", f"sscanf-literal-{i}",
             [f"y=sscanf({q('Level' + str(n1))},'Level%u');",
              f"y=sscanf({q(str(n1) + 'Step')},'%uStep');"][turn % 2],
             NUMC([n1]))
    elif kind == 9:  # غلام: آمیختهٔ %s و عدد کد می‌شود؛ شمارش %c نویسه‌ای
        if turn % 2 == 0:
            case("E11", f"sscanf-s-mixed-{i}",
                 f"y=sscanf({q(a + ' ' + str(n1))},'%s%d');",
                 NUMC(codes(a) + [n1]))
        else:
            case("E11", f"sscanf-c-count-{i}",
                 f"[v,c]=sscanf({q(a)},'%c');y=c;", NUMC([len(a)]))
    elif kind == 10:  # غلام: سرکوب میدان عددی و رشته‌ای
        if turn % 2 == 0:
            case("E11", f"sscanf-suppress-num-{i}",
                 f"y=sscanf({q(str(n1) + a)},'%*d%s');", a)
        else:
            case("E11", f"sscanf-suppress-s-{i}",
                 f"y=sscanf({q(a + ' ' + str(n1))},'%*s%d');",
                 NUMC([n1]))
    else:  # غلام: رشتهٔ اسکالر و errmsg تهی و nextindex
        if turn == 0:
            case("E11", f"sscanf-string-in-{i}",
                 f"y=sscanf({dq(a + str(n1))},'%s');", a + str(n1))
        elif turn == 1:
            case("E11", f"sscanf-string-fmt-{i}",
                 f"y=sscanf({q(a + str(n1))},{dq('%s')});",
                 a + str(n1))
        elif turn == 2:
            case("E11", f"sscanf-errmsg-empty-{i}",
                 f"[v,c,e]=sscanf({q(str(n1))},'%d');y=isempty(e);",
                 NUMC([1]))
        else:
            case("E11", f"sscanf-nextindex-{i}",
                 f"[v,c,e,nx]=sscanf({q(str(n1) + 'x')},'%d');y=nx;",
                 NUMC([len(str(n1)) + 1]))

# ---- X14 D12 deep: char-matrix rows, new angles ----
for i in range(48):
    kind, turn = i % 12, i // 12
    n1, n2, n3, n4, n5 = (num(16, 256) for _ in range(5))
    if kind == 0:  # غلام: ساخت ماتریس با char() نه لفظ ماتریسی
        case("X14", f"hex-char-ctor-{i}",
             f"y=hex2dec(char({q(format(n1,'02X'))},"
             f"{q(format(n2,'02X'))}));", NUMC([n1, n2]))
    elif kind == 1:  # غلام: سطر نابرابر با پدینگ فاصلهٔ char()
        case("X14", f"padded-char-{i}",
             [f"y=hex2dec(char({q(format(n1,'02X'))},'A'));",
              f"y=bin2dec(char('101','10'));",
              f"y=base2dec(char({q(format(n1,'02x'))},'a'),16);",
              f"y=hex2dec(char('FF',{q(format(n2 % 16,'X'))}));"][turn],
             NUMC([[n1, 10], [5, 2], [n1, 10], [255, n2 % 16]][turn]))
    elif kind == 2:  # غلام: فاصلهٔ پیشرو در هر سطر
        case("X14", f"leading-space-{i}",
             f"y=hex2dec({charmat([' ' + format(n1,'02X'), ' ' + format(n2,'02X')])});",
             NUMC([n1, n2]))
    elif kind == 3:  # غلام: فاصلهٔ پسرو در هر سطر
        case("X14", f"trailing-space-{i}",
             f"y=hex2dec({charmat([format(n1,'02X') + ' ', format(n2,'02X') + ' '])});",
             NUMC([n1, n2]))
    elif kind == 4:  # غلام: پنج سطر، ترتیب سطر حفظ شود
        ns = [n1, n2, n3, n4, n5]
        case("X14", f"hex-rows5-{i}",
             f"y=hex2dec({charmat([format(n,'02X') for n in ns])});",
             NUMC(ns))
    elif kind == 5:  # غلام: سطر پهن هشت‌رقمی هگز
        m1, m2 = n1 * 65536 + n2, n3 * 65536 + n4
        case("X14", f"hex-wide-{i}",
             f"y=hex2dec({charmat([format(m1,'08X'), format(m2,'08X')])});",
             NUMC([m1, m2]))
    elif kind == 6:  # غلام: اندازهٔ خروجی ستونی [n 1]
        case("X14", f"hex-size-{i}",
             f"y=size(hex2dec({charmat([format(n1,'02X'), format(n2,'02X'), format(n3,'02X')])}));",
             ((3.0, 1.0),))
    elif kind == 7:  # غلام: ترکیب با sum و ترانهاده روی ستون کامل
        if turn % 2 == 0:
            case("X14", f"hex-sum-{i}",
                 f"y=sum(hex2dec({charmat([format(n1,'02X'), format(n2,'02X')])}));",
                 NUMC([n1 + n2]))
        else:
            case("X14", f"hex-transpose-{i}",
                 f"y=hex2dec({charmat([format(n1,'02X'), format(n2,'02X')])})';",
                 ((float(n1), float(n2)),))
    elif kind == 8:  # غلام: پیشوند 0x مستند از R2020a
        case("X14", f"hex-prefix-{i}",
             [f"y=hex2dec({q('0x' + format(n1,'02X'))});",
              f"y=hex2dec({charmat(['0x' + format(n1,'02X'), '0x' + format(n2,'02X')])});",
              f"y=hex2dec({q('0X' + format(n1,'02x'))});",
              f"y=hex2dec({dq('0x' + format(n1,'02X'))});"][turn],
             NUMC([[n1], [n1, n2], [n1], [n1]][turn]))
    elif kind == 9:  # غلام: پیشوند 0b و پسوند نوع مستند
        case("X14", f"bin-prefix-{i}",
             ["y=bin2dec('0b101');",
              f"y=bin2dec({charmat(['0b101','0b010'])});",
              "y=bin2dec('0b11111111s8');",
              "y=bin2dec('0B111');"][turn],
             NUMC([[5], [5, 2], [-1], [7]][turn]))
    elif kind == 10:  # غلام: بزرگی/کوچکی آمیخته و سطر تکراری
        case("X14", f"hex-mixedcase-{i}",
             f"y=hex2dec({charmat([format(n1,'02X'), format(n1,'02x'), format(n2,'02X')])});",
             NUMC([n1, n1, n2]))
    else:  # غلام: مبنای فرد و مبنای حرفی چندسطری
        if turn % 2 == 0:
            ms = [n % 27 for n in (n1, n2, n3)]
            def b3(n):  # غلام: سه رقم مبنای ۳
                return f"{n // 9}{(n // 3) % 3}{n % 3}"
            case("X14", f"base3-rows-{i}",
                 f"y=base2dec({charmat([b3(m) for m in ms])},3);",
                 NUMC(ms))
        else:
            case("X14", f"base12-rows-{i}",
                 "y=base2dec(['1B';'10';'0A'],12);",
                 NUMC([23, 12, 10]))

# ---- X15 D14 deep: scansets, corrected count, adjacent ----
for i in range(48):
    kind, turn = i % 12, i // 12
    a, b = word().lower(), word().lower()
    n1, n2 = num(), num()
    if kind == 0:  # غلام: مثال مستند مجموعهٔ صریح بی‌بازه
        case("X15", f"scanset-doc-{i}",
             ["y=sscanf('summer ','%[mus]');",
              f"y=sscanf({q(a + str(n1))},'%[abcdefghijklmnopqrstuvwxyz]');",
              "y=sscanf('aabbaa','%[ab]');",
              "y=sscanf('xyzx','%[xyz]');"][turn],
             ["summ", a, "aabbaa", "xyzx"][turn])
    elif kind == 1:  # غلام: لبه‌های نحو مجموعه: ] و - و ^ لفظی
        case("X15", f"scanset-syntax-{i}",
             ["y=sscanf(']a]b','%[]a]');",
              "y=sscanf('a-b-c','%[a-]');",
              "y=sscanf('a^b','%[a^]');",
              "y=sscanf('abc]def','%[^]]');"][turn],
             ["]a]", "a-", "a^", "abc"][turn])
    elif kind == 2:  # غلام: سرکوب خود scanset
        case("X15", f"scanset-suppress-{i}",
             [f"y=sscanf({q(a + str(n1))},'%*[a-z]%d');",
              f"y=sscanf({q(a + str(n1))},'%*3[a-z]%s');",
              f"y=sscanf({q(str(n1) + a)},'%*[0-9]%s');",
              f"y=sscanf({q(a + ' ' + b)},'%*[a-z] %s');"][turn],
             [NUMC([n1]), a[3:] + str(n1), a, b][turn])
    elif kind == 3:  # غلام: عدد سرکوب‌شده باز خروجی را عددی می‌کند
        case("X15", f"scanset-supnum-{i}",
             [f"y=sscanf({q(str(n1) + a)},'%*d%[a-z]');",
              f"y=sscanf({q(str(n1) + ' ' + a)},'%*d %[a-z]');",
              f"y=sscanf({q(a + str(n1))},'%[a-z]%*d');",
              f"y=sscanf({q(str(n1) + a)},'%*d%s');"][turn],
             [NUMC(codes(a)), NUMC(codes(a)),
              NUMC(codes(a)), NUMC(codes(a))][turn])
    elif kind == 4:  # غلام: متن لفظی و جداکننده در چرخهٔ قالب
        if turn % 2 == 0:
            case("X15", f"scanset-literal-{i}",
                 f"y=sscanf({q('Level' + a[0].upper())},'Level%[A-Z]');",
                 a[0].upper())
        else:
            case("X15", f"scanset-cycle-sep-{i}",
                 f"y=sscanf({q(a[0] + '=' + str(n1 % 10) + ';' + b[0] + '=' + str(n2 % 10) + ';')},'%[a-z]=%d;');",
                 NUMC([ord(a[0]), n1 % 10, ord(b[0]), n2 % 10]))
    elif kind == 5:  # غلام: دو scanset پشت هم، فقط نویسه‌ای
        case("X15", f"scanset-two-{i}",
             [f"y=sscanf({q(a.upper() + b)},'%[A-Z]%[a-z]');",
              f"y=sscanf({q(str(n1) + a)},'%[0-9]%[a-z]');",
              f"y=sscanf({q(a + str(n1))},'%[a-z]%[0-9]');",
              f"y=sscanf({q(a + '-' + b)},'%[a-z-]%[a-z]');"][turn],
             [a.upper() + b, str(n1) + a,
              a + str(n1), a + "-" + b][turn])
    elif kind == 6:  # غلام: scanset منفی در چرخهٔ آمیخته
        case("X15", f"scanset-neg-cycle-{i}",
             f"y=sscanf({q(a + str(n1) + b)},'%[^0-9]%d%[^0-9]');",
             NUMC(codes(a) + [n1] + codes(b)))
    elif kind == 7:  # غلام: scanset با %f و عرض یک
        if turn % 2 == 0:
            case("X15", f"scanset-float-{i}",
                 f"y=sscanf({q(a + str(n1) + '.5')},'%[a-z]%f');",
                 NUMC(codes(a) + [n1 + 0.5]))
        else:
            case("X15", f"scanset-width1-{i}",
                 f"y=sscanf({q(a[0] + str(n1 % 10) + b[0] + str(n2 % 10))},'%1[a-z]%d');",
                 NUMC([ord(a[0]), n1 % 10, ord(b[0]), n2 % 10]))
    elif kind == 8:  # غلام: شمارش اصلاح‌شده: تبدیل نه عنصر
        case("X15", f"count-fields-{i}",
             [f"[v,c]=sscanf({q(a + str(n1))},'%[a-z]%d');y=c;",
              f"[v,c]=sscanf({q(a)},'%[a-z]');y=c;",
              f"[v,c]=sscanf({q(a + ' ' + b)},'%s');y=c;",
              "[v,c]=sscanf('5 strings and 4 spaces',"
              "'%d%s%s%d%s');y=c;"][turn],
             NUMC([[2], [1], [2], [5]][turn]))
    elif kind == 9:  # غلام: بی‌تطابق در آغاز: تهی و شمارش صفر
        case("X15", f"scanset-nomatch-{i}",
             [f"y=sscanf({q(str(n1) + a)},'%[a-z]');",
              f"[v,c]=sscanf({q(str(n1) + a)},'%[a-z]');y=c;",
              f"[v,c,e,nx]=sscanf({q(str(n1) + a)},'%[a-z]');y=nx;",
              f"[v,c,e]=sscanf({q(a + str(n1))},'%[a-z]');"
              "y=isempty(e);"][turn],
             ["", NUMC([0]), NUMC([1]), NUMC([0])][turn])
    elif kind == 10:  # غلام: sizeA برای متن و آمیخته
        if turn == 0:
            case("X15", f"scanset-sizeA-n-{i}",
                 f"y=sscanf({q(a + str(n1))},'%[a-z]',2);", a)
        elif turn == 1:
            case("X15", f"scanset-sizeA-mn-{i}",
                 f"y=sscanf({q(a[:3] + str(n1 % 10))},'%[a-z]%d',[2 2]);",
                 ((float(ord(a[0])), float(ord(a[2]))),
                  (float(ord(a[1])), float(n1 % 10))))
        elif turn == 2:
            case("X15", f"scanset-sizeA-inf-{i}",
                 f"y=sscanf({q(a + str(n1))},'%[a-z]%d',Inf);",
                 NUMC(codes(a) + [n1]))
        else:
            case("X15", f"scanset-sizeA-1-{i}",
                 f"y=sscanf({q(a + str(n1))},'%[a-z]%d',1);",
                 NUMC(codes(a)))
    else:  # غلام: ورودی ماتریس نویسه‌ای ستون‌محور و scanset با %c
        if turn % 2 == 0:
            r1, r2 = a[:2], b[:2]
            case("X15", f"sscanf-charmat-colorder-{i}",
                 f"y=sscanf({charmat([r1, r2])},'%s');",
                 r1[0] + r2[0] + r1[1] + r2[1])
        else:
            case("X15", f"scanset-c-{i}",
                 f"y=sscanf({q(a + str(n1))},'%[a-z]%c');",
                 a + str(n1)[0])

# ---- O12 oracle-uncertain (NOT defects, not pinned) ----
for i in range(24):
    kind, turn = i % 6, i // 6
    a, b = word().lower(), word().lower()
    n1 = num(16, 256)
    if kind == 0:  # غلام: فاصله در مجموعه؛ سند توقف و Octave شمول
        case("O12", f"scanset-space-{i}",
             f"y=sscanf({q(a + ' ' + b)},'%[a-z ]');", a)
    elif kind == 1:  # غلام: ورودی تهی hex2dec
        case("O12", f"hex-empty-{i}", "y=hex2dec('');", NUMC([0]))
    elif kind == 2:  # غلام: عرض %3s؛ Octave و تراز نادیده می‌گیرند
        case("O12", f"s-width-{i}",
             f"y=sscanf({q(a)},'%3s');", a[:3])
    elif kind == 3:  # غلام: فاصلهٔ میانی در سطر هگز
        case("O12", f"hex-embedded-space-{i}",
             f"y=hex2dec({q(format(n1, '02X')[0] + ' ' + format(n1, '02X')[1])});",
             NUMC([n1]))
    elif kind == 4:  # غلام: بازهٔ وارونه و مجموعهٔ تهی
        case("O12", f"scanset-reversed-{i}",
             ["y=sscanf('abc','%[z-a]');",
              "y=sscanf('abc','%[]');"][turn % 2],
             ["abc", ""][turn % 2])
    else:  # غلام: sizeA متنی [m n] با پدینگ نال
        case("O12", f"scanset-sizeA-textmn-{i}",
             f"y=size(sscanf({q(a)},'%[a-z]',[2 3]));",
             ((2.0, 3.0),))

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
        ("y=hex2dec(char('FF','0A'));", "[255;10] each row"),
        ("y=hex2dec(char('FF','A'));", "[255;10] space-padded row"),
        ("y=hex2dec('0xFF');", "255 documented 0x prefix R2020a"),
        ("y=bin2dec('0b11111111s8');", "-1 documented suffix"),
        ("y=sscanf('summer ','%[mus]');", "'summ' doc example"),
        ("y=sscanf('alpha42','%*[a-z]%d');", "42 suppressed scanset"),
        ("[v,c]=sscanf('alpha beta','%s');y=c;",
         "2 conversions, not 9 elements (1375 count want wrong)"),
        ("y=sscanf(['ab';'cd'],'%s');",
         "'acbd' column order documented"),
        ("y=base2dec('-ff',16);",
         "ERROR documented; negative want was oracle error")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
