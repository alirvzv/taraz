#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1443 differential fuzzer: D10/D19 remainder deep (Lane 4).
No fixes; mr.py and ext untouched.

Primary rerun of fuzz1320 (verbatim) after step 1436 retired D17:
D10 (compose multiple array arguments) still 40 and D19 (sscanf
%s-only) still 24 against the step-1320 oracle.  Both verdicts
from earlier lanes stand and are deepened here, not reversed:

D10 is oracle error.  Documented MathWorks compose semantics
(reference read this run, R2026b crawl): output rows = rows of
the first data array, formatSpec applies per row in column
order, operators consumed by one input array become unavailable
to the following arrays, excess columns repeat formatSpec as an
additional output column, fewer columns leave operators
unchanged, zero-column data returns same size with no operator
applied, data types are numeric/logical/char/string only.
So the kind-0 D10 shape compose('%d-%d',[42 96],[97 44]) is
{'42-96','97-44'} (V10 below, green), never the element-paired
{'42-97','96-44'} fuzz1320 wanted.  The other 30 D10 cases
(mixed numeric-row/string-row and scalar-broadcast shapes) hit
the documented repeat-formatSpec rule on the last array, which
re-applies '%d' to text; Taraz errors there.  Whether MATLAB
errors or overrides that conversion is not documented, so those
shapes are oracle-uncertain (O15 samples), never pinned, and the
compat lane must NOT implement element pairing.  Octave has no
compose (exist 0, checked below).

D19 is oracle error.  Documented sscanf rule (MathWorks
reference and Answers read this run): a format containing only
character/string conversions (%s, %c, %[...]) returns a char
row vector with the pieces concatenated and no separators;
mixing in a numeric conversion (even suppressed, %*d%s) makes
the output numeric character codes.  fuzz1320 wanted numeric
codes for %s-only, which is exactly backwards.  V19 below is
the original 24 D19 shapes with corrected wants, all green.
Octave 8.4.0 agrees on every %s-only surface sampled.

Adjacent surfaces, classified:
  V10  kind-0 D10 shapes, corrected wants (10, green).
  V19  original 24 D19 shapes, corrected wants (24, green).
  E14  documented adjacent surface, green (51): compose
       complex real-only, precision/flags/# /width on %s %d %x
       %o, escape translation in txt and formatSpec (\\xN,
       octal, quote, %%), integer-code %s, %bx/%tx subtypes,
       txt string-array escapes, char-vector data as one text
       value, documented operator partition over three arrays,
       zero-row size, rejection of datetime/cell data and of a
       non-scalar formatSpec (documented data types exclude
       them); sscanf %s width cycling, %s/%c mixes staying
       char, suppression, literal and %% matching, %x/%o,
       field width, scanset+%s, sizeA [1 Inf] and %c [2 Inf],
       count/nextindex/errmsg on success, partial match,
       short input and whitespace-only input, string input and
       string formatSpec, Inf/NaN/.5 floats, underscore stop.
  X18  REAL DEFECT, proven: sscanf %i does no base detection.
       Documented %i is signed integer in decimal, octal or
       hexadecimal (MathWorks Answers: '0135' under %i is 93,
       not 135); Octave agrees: 0x1F -> 31, 010 -> 8.  Taraz
       reads 0x1F as 0 and 010 as 10, i.e. plain decimal with
       a leading zero.  Signed forms are excluded: Octave
       itself reads -010 as -10 and +0x10 as 0, so the signed
       oracle is uncertain (O15).
  X19  REAL DEFECT, proven: sscanf rejects single-letter size
       modifiers.  The MATLAB sscanf reference documents a
       letter between % and the conversion character for the
       size of the receiving object (%hd short, %ld long,
       %lg double); Octave accepts %ld %li %lu %lx %lo %hd
       %hu %lf %lg %le.  Taraz errors on every one.  Doubled
       modifiers (%lld, %hhd) are rejected by Octave too and
       stay uncertain (O15).
  O15  oracle-uncertain, counted, never pinned: the 30 mixed
       D10 shapes (sampled 12), sscanf integer saturation/wrap
       (%d huge, %u/%x negative or huge: Octave saturates and
       wraps at 32 bits, no MathWorks witness found), signed
       %i, literal-only and empty sscanf formats (Octave
       returns empty char, Taraz errors), compose(txt) on a
       char matrix (first row only; documented txt types are
       string array / char vector / cellstr), missing string
       data, %u/%x of negative values where compose and
       sprintf disagree with each other in Taraz, zero-column
       multi-argument compose, and non-last-array excess
       columns in compose.
"""
import contextlib
import importlib.util
import io
import shutil
import subprocess
from collections import Counter

import numpy as np

import mr

# غلام: بازاجرای عین fuzz1320 برای شمار ماندهٔ D10 و D19
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)
print("primary rerun fuzz1320: cases=%d elements=%d mismatches=%d"
      % (_f.CASES, _f.ELEMENTS, len(_f.MISMATCHES)))
for cls in ("D10", "D19"):
    print(cls, "with step-1320 oracle:", _f.BY_CLS.get(cls, 0))
    _lab = Counter(label.rsplit("-", 1)[0]
                   for c, label, *_ in _f.MISMATCHES if c == cls)
    print(cls, "breakdown:", dict(sorted(_lab.items())))

# غلام: تفاضلی Octave روی sscanf و نبود compose
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(exist('compose'))", "0"),
    ("disp(sscanf('mu lambda','%s'))", "mulambda"),
    ("disp(class(sscanf('mu','%s')))", "char"),
    ("disp(sscanf('abcdef','%2s'))", "abcdef"),
    ("disp(sscanf('ab cd','%s%c'))", "ab cd"),
    ("disp(sscanf('mu lambda','%*s %s'))", "lambda"),
    ("disp(sscanf('0x1F','%i'))", "31"),
    ("disp(sscanf('010','%i'))", "8"),
    ("disp(sscanf('0135','%i'))", "93"),
    ("disp(sscanf('42','%ld'))", "42"),
    ("disp(sscanf('3.5','%lf'))", "3.5000"),
    ("disp(sscanf('ff','%lx'))", "255"),
    ("[a,c,e,n]=sscanf('mu lambda','%s');disp([c n])", "2 10"),
    ("disp(sscanf('12 abc','%*d %s'))", "97 98 99"),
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
SEED = 14431443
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


def case_err(cls, label, src):  # غلام: رد مستند باید خطا بدهد
    global CASES
    CASES += 1
    TOTALS[cls] += 1
    GREEN[cls] += 1
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception:
        return
    MISMATCHES.append((cls, label, src, repr(got)[:90], "ERROR"))
    BY_CLS[cls] += 1


# ---- V10: kind-0 D10 shapes, corrected row-wise wants (10) ----
for i in range(10):
    n1, n2 = int(rng.integers(0, 100)), int(rng.integers(0, 100))
    # غلام: سطر نخست هر دو عملگر را می‌خورد، آرایهٔ دوم ستون تازه است
    case("V10", f"composemulti-{i}",
         f"y=compose('%d-%d',[{n1} {n2}],[{n2+1} {n1+2}]);",
         CELLR([f"{n1}-{n2}", f"{n2+1}-{n1+2}"]))

# ---- V19: original D19 shapes, corrected char wants (24) ----
for i in range(24):
    kind = i % 3
    a, b = word(), word()
    if kind == 0:  # غلام: ‏%s فقط‌نویسه‌ای چسبیده و بی‌جداکننده برمی‌گردد
        case("V19", f"sscanfsonly-{i}",
             f"y=sscanf({q(a + ' ' + b)},'%s');", a + b)
    elif kind == 1:
        case("V19", f"sscanfs2-{i}",
             f"y=sscanf({q(a + ' ' + b)},'%s %s');", a + b)
    else:
        case("V19", f"sscanfsclass-{i}",
             f"y=class(sscanf({q(a)},'%s'));", "char")

# ---- E14 documented adjacent surface (51, must stay green) ----
E14 = [
    # غلام: compose مستند — مختلط فقط بخش حقیقی چاپ می‌شود
    ("compose-complex", "y=compose('%d',3+4i);", CELLR(["3"])),
    ("compose-precision-s", "y=compose('%.2s',\"alpha\");",
     CELLR(["al"])),
    ("compose-left-s", "y=compose('%-6s|',\"ab\");",
     CELLR(["ab    |"])),
    ("compose-plus-s", "y=compose('%+6s|',\"ab\");",
     CELLR(["    ab|"])),
    ("compose-hash-x", "y=compose('%#x',255);", CELLR(["0xff"])),
    ("compose-hash-o", "y=compose('%#o',8);", CELLR(["010"])),
    ("compose-zero-pad", "y=compose('%05d',-3);", CELLR(["-0003"])),
    ("compose-space-flag", "y=compose('% d',3);", CELLR([" 3"])),
    ("compose-escape-hex", "y=compose('\\x5A');", CELLR(["Z"])),
    ("compose-escape-oct", "y=compose('\\132');", CELLR(["Z"])),
    ("compose-escape-fmt", "y=compose('%d\\x41',1);", CELLR(["1A"])),
    ("compose-quote", "y=compose('it''s %d',1);",
     CELLR(["it's 1"])),
    ("compose-pct", "y=compose('100%% %d',1);", CELLR(["100% 1"])),
    ("compose-uint8-s", "y=compose('%s',uint8(65));", CELLR(["A"])),
    ("compose-bx", "y=compose('%bx',pi);",
     CELLR(["400921fb54442d18"])),
    ("compose-tx", "y=compose('%tx',single(pi));",
     CELLR(["40490fdb"])),
    ("compose-txt-array",
     "y=compose([\"a\\tb\" \"c\\nd\";\"e\" \"f\"]);",
     ("#str", (("a\tb", "c\nd"), ("e", "f")))),
    ("compose-char-data", "y=compose('%s','ab');", CELLR(["ab"])),
    ("compose-width-c", "y=compose('%3c',65);", CELLR(["  A"])),
    ("compose-precision-d", "y=compose('%.3d',5);", CELLR(["005"])),
    ("compose-partition3",
     "y=compose('%f %f %d %s',[1.5 2.5],[3],\"x\");",
     CELLR(["1.500000 2.500000 3 x"])),
    ("compose-zero-row", "y=size(compose('%d',zeros(0,3)));",
     NUMR([0, 3])),
    # غلام: sscanf مستند — خانوادهٔ فقط‌نویسه‌ای و خروجی‌هایش
    ("sscanf-width-s", "y=sscanf('abcdef ghi','%2s');",
     "abcdefghi"),
    ("sscanf-sc-mix", "y=sscanf('ab cd','%s%c');", "ab cd"),
    ("sscanf-cs-mix", "y=sscanf('ab cd','%c%s');", "ab cd"),
    ("sscanf-suppress-s", "y=sscanf('mu lambda','%*s %s');",
     "lambda"),
    ("sscanf-literal", "y=sscanf('x=42','x=%d');", NUMC([42])),
    ("sscanf-pct", "y=sscanf('50%','%d%%');", NUMC([50])),
    ("sscanf-hex-x", "y=sscanf('ff','%x');", NUMC([255])),
    ("sscanf-oct-o", "y=sscanf('17','%o');", NUMC([15])),
    ("sscanf-width-d", "y=sscanf('12345','%2d');",
     NUMC([12, 34, 5])),
    ("sscanf-scanset-s", "y=sscanf('abc123','%[a-z]%s');",
     "abc123"),
    ("sscanf-sizeA-inf-s", "y=sscanf('mu lambda','%s',[1 Inf]);",
     "mulambda"),
    ("sscanf-sizeA-c", "y=sscanf('abcd','%c',[2 Inf]);",
     CHARMAT(["ac", "bd"])),
    ("sscanf-count-next",
     "[a,c,e,n]=sscanf('mu lambda','%s');y=[c n length(e)];",
     NUMR([2, 10, 0])),
    ("sscanf-partial",
     "[a,c,e,n]=sscanf('42 abc','%d %d');y=[a' c n];",
     NUMR([42, 1, 4])),
    ("sscanf-empty-class", "y=class(sscanf('','%s'));", "char"),
    ("sscanf-string-in", "y=sscanf(\"mu lambda\",'%s');",
     "mulambda"),
    ("sscanf-string-fmt", "y=sscanf('42',\"%d\");", NUMC([42])),
    ("sscanf-inf", "y=sscanf('Inf','%f');", NUMC([float("inf")])),
    ("sscanf-dot5", "y=sscanf('.5','%f');", NUMC([0.5])),
    ("sscanf-underscore", "y=sscanf('1_000','%d');", NUMC([1])),
    ("sscanf-cap-count",
     "[a,c,e,n]=sscanf('1 2 3','%d',2);y=[c n];", NUMR([2, 4])),
    ("sscanf-ws-only",
     "[a,c,e,n]=sscanf('  ','%d');y=[c n];", NUMR([0, 3])),
    ("sscanf-short-fmt",
     "[a,c,e,n]=sscanf('42','%d %d');y=[c n length(e)];",
     NUMR([1, 3, 0])),
    ("sscanf-suppress-c", "y=sscanf('abcd','%*2c%s');", "cd"),
    ("sscanf-mixed-codes", "y=sscanf('12 abc','%*d %s');",
     NUMC([97, 98, 99])),
    ("sscanf-nan-class", "y=isnan(sscanf('NaN','%f'));", NUMR([1])),
]
for label, src, want in E14:
    case("E14", label, src, want)
# غلام: رد مستند نوع داده و formatSpec غیراسکالر در compose
case_err("E14", "compose-datetime-reject",
         "y=compose('%s',datetime(2024,1,2));")
case_err("E14", "compose-cell-reject", "y=compose('%d',{[1]});")
case_err("E14", "compose-fmt-array-reject",
         "y=compose([\"%d\" \"%s\"],1);")

# ---- X18 sscanf %i base detection missing (24) ----
for i in range(24):
    kind, turn = i % 6, i // 6
    n = int(rng.integers(16, 256))
    if kind == 0:  # غلام: پیشوند 0x هگز است، نه صفر دهدهی
        case("X18", f"i-hex-{i}",
             f"y=sscanf({q('0x' + format(n, 'X'))},'%i');",
             NUMC([n]))
    elif kind == 1:
        case("X18", f"i-hex-lower-{i}",
             f"y=sscanf({q('0X' + format(n, 'x'))},'%i');",
             NUMC([n]))
    elif kind == 2:  # غلام: صفر پیشرو اکتال است
        m = int(rng.integers(8, 64))
        case("X18", f"i-octal-{i}",
             f"y=sscanf({q('0' + format(m, 'o'))},'%i');",
             NUMC([m]))
    elif kind == 3:
        case("X18", f"i-mixed-cycle-{i}",
             f"y=sscanf('0x10 010 42','%i %i %i');",
             NUMC([16, 8, 42]))
    elif kind == 4:  # غلام: رقم ۸ بعد از صفر اکتال چرخهٔ تازه می‌سازد
        case("X18", f"i-octal-stop-{i}",
             "y=sscanf('08','%i');", NUMC([0, 8]))
    else:
        case("X18", f"i-decimal-plain-{i}",
             f"y=sscanf({q(str(n))},'%i');", NUMC([n]))

# ---- X19 sscanf size modifiers rejected (20) ----
MODS = [("%ld", "42", 42), ("%li", "42", 42), ("%lu", "42", 42),
        ("%lx", "ff", 255), ("%lo", "17", 15), ("%hd", "42", 42),
        ("%hu", "42", 42), ("%lf", "3.5", 3.5),
        ("%lg", "3.5", 3.5), ("%le", "3.5", 3.5)]
for i in range(20):
    fmt, txt, val = MODS[i % 10]
    # غلام: حرف اندازهٔ مستند بین % و تبدیل می‌نشیند
    case("X19", f"modifier-{fmt[1:]}-{i}",
         f"y=sscanf({q(txt)},{q(fmt)});", NUMC([val]))

# ---- O15 oracle-uncertain (24, NOT defects, not pinned) ----
for i in range(24):
    kind = i % 8
    a, b = word(), word()
    n1, n2 = int(rng.integers(0, 100)), int(rng.integers(0, 100))
    if kind == 0:  # غلام: شکل آمیختهٔ D10، want قدیمی عنصرجفت
        case("O15", f"d10-mixed-{i}",
             f"y=compose('%d-%s',[{n1} {n2}],"
             f"[{dq(a)} {dq(b)}]);",
             CELLR([f"{n1}-{a}", f"{n2}-{b}"]))
    elif kind == 1:
        case("O15", f"d10-mixed-fmtstr-{i}",
             f"y=compose(\"%d-%s\",[{n1} {n2}],"
             f"[{dq(a)} {dq(b)}]);",
             S([f"{n1}-{a}", f"{n2}-{b}"]))
    elif kind == 2:
        case("O15", f"d10-scalar-bc-{i}",
             f"y=compose('%d-%s',{n1},[{dq(a)} {dq(b)}]);",
             CELLR([f"{n1}-{a}", f"{n1}-{b}"]))
    elif kind == 3:  # غلام: اشباع و پیچش ۳۲بیتی sscanf شاهد متلب ندارد
        case("O15", f"sscanf-saturate-{i}",
             ["y=sscanf('9999999999999999999','%d');",
              "y=sscanf('-1','%u');",
              "y=sscanf('-ff','%x');",
              "y=sscanf('9999999999','%u');"][i % 4],
             [NUMC([2147483647]), NUMC([4294967295]),
              NUMC([4294967041]), NUMC([4294967295])][i % 4])
    elif kind == 4:  # غلام: قالب بی‌تبدیل و %i علامت‌دار نامطمئن‌اند
        case("O15", f"sscanf-noconv-{i}",
             ["y=sscanf('abc','abc');", "y=sscanf('42','');",
              "y=sscanf('-010','%i');",
              "y=sscanf('42','%lld');"][i % 4],
             [CHARMAT([""]), CHARMAT([""]), NUMC([-8]),
              NUMC([42])][i % 4])
    elif kind == 5:  # غلام: txt ماتریس نویسه‌ای و دادهٔ گمشده
        case("O15", f"compose-txt-charmat-{i}",
             ["y=compose(['ab';'cd']);",
              "y=compose('%s',[\"a\" missing]);"][i % 2],
             [CELLC(["ab", "cd"]), CELLR(["a", "<missing>"])][i % 2])
    elif kind == 6:  # غلام: منفی زیر %u و %x بین compose و sprintf
        case("O15", f"neg-unsigned-{i}",
             ["y=compose('%u',-1);", "y=compose('%x',-1);",
              "y=sprintf('%u',-1);", "y=sprintf('%x',-1);"][i % 4],
             [CELLR(["4294967295"]), CELLR(["ffffffff"]),
              "4294967295", "ffffffff"][i % 4])
    else:  # غلام: صفرستونی چندآرگومانی و ستون اضافی غیرآخر
        case("O15", f"compose-partition-edge-{i}",
             ["y=compose('%d-%d',zeros(2,0),[1;2]);",
              "y=compose('%d-%d',[1 2 3],[4]);"][i % 2],
             [CELLC(["%d-%d", "%d-%d"]),
              CELLR(["1-2", "3-%d", "4"])][i % 2])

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
        ("y=compose('%d-%d',[42 96],[97 44]);",
         "{'42-96','97-44'} row-wise; D10 want was oracle error"),
        ("y=sscanf('mu lambda','%s');",
         "'mulambda' char; D19 want numeric codes was oracle error"),
        ("y=class(sscanf('mu','%s'));",
         "'char' for %s-only format"),
        ("y=sscanf('0x1F','%i');", "31 hex under %i (X18)"),
        ("y=sscanf('010','%i');", "8 octal under %i (X18)"),
        ("y=sscanf('42','%ld');", "42 long modifier (X19)"),
        ("y=sscanf('3.5','%lf');", "3.5 double modifier (X19)")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
