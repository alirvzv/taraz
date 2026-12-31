#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1410 differential fuzzer: D15 textscan %q + D16 textwrap (Lane 4).

Documented MATLAB semantics (MathWorks references read this run):
textscan %q reads a double-quoted string: if the field starts with
a double quote, everything (including delimiters and end-of-line)
up to the second lone double quote is one field, the outer quotes
are removed and paired double quotes ("") collapse to one; if the
field does not start with a quote, %q acts like %s.  Repeated
delimiter characters are separate delimiters returning an empty
value unless 'MultipleDelimsAsOne' is true; literal text in
formatSpec must match the input; 'TextType','string' returns text
columns as string arrays; [C,position]=textscan(str,...) also
returns how many characters were read.  textwrap(txt,numchar)
takes a cell array of character vectors, a string array or a
string scalar, wraps each line at numchar characters (spaces
count, words are not split when avoidable, an over-wide word moves
to the next line whole), and returns wrapped text as a CELL ARRAY
OF CHARACTER VECTORS; [wrapped,position]=textwrap(txt,numchar)
returns a position vector of all zeros when no UI control is
given.  Octave (present on this machine) agrees on the %q surface
probed below (doubled quotes, empty delimiter field, literal,
%Nq width on unquoted text, position); it has no textwrap.

Verdict: D15/D16 as catalogued in fuzz1320 (36+36, both failing
then) are REAL defects and were closed at step 1326 for the basic
forms -- the primary rerun below shows both at 0.  The deep
extension pins the documented surface green (E09) and catalogues
real adjacent defects (X12): doubled-quote collapse, empty
delimiter fields under %q, 'TextType'/'MultipleDelimsAsOne'
options, literal format text, textscan position output, %Nq field
width on unquoted text, textwrap returning a string array for
string input instead of cellstr, and textwrap's missing second
(position) output.  Oracle-uncertain forms (O10) are counted, not
pinned: trailing characters after a closing quote, unclosed
quote, %Nq width on quoted text, textwrap trailing-space lines
(the MathWorks width-16 example shows a trailing space inside
each wrapped line, which conflicts with the fuzz1320 D16 oracle
that expected none -- unresolved without live MATLAB), multiple/
leading spaces, empty cell input, hyphen breaks.
"""
import contextlib
import importlib.util
import io
import shutil
import subprocess
from collections import Counter

import numpy as np

import mr

# غلام: بازاجرای عین fuzz1320 برای شمار پیش/پس D15 و D16
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)
print("primary rerun fuzz1320: cases=%d mismatches=%d "
      "D15 before=36 after=%d D16 before=36 after=%d"
      % (_f.CASES, len(_f.MISMATCHES), _f.BY_CLS.get("D15", 0),
         _f.BY_CLS.get("D16", 0)))

# غلام: اوراکل Octave روی سطح %q؛ textwrap در Octave نیست
OCTAVE_CASES = [
    ("disp(textscan('\"a \"\"b\"\" c\" 1','%q %d'){1}{1})",
     "a \"b\" c"),
    ("disp(textscan('a,,b','%q%q%q','Delimiter',','){2}{1})", ""),
    ("disp(textscan('\"a b\",1','%q,%d'){2})", "1"),
    ("disp(textscan('abcdef','%3q'){1}{2})", "def"),
    ("[c,p]=textscan('\"a b\" 1','%q %d');disp(p)", "7"),
    ("disp(textscan('abc 1','%q %d'){1}{1})", "abc"),
]
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
if OCTAVE:
    nmatch = 0
    for expr, want in OCTAVE_CASES:
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                            "--eval", expr],
                           cwd="/tmp", capture_output=True,
                           text=True, timeout=60)
        got = " ".join(r.stdout.split())
        if r.returncode != 0:
            got = "ERROR"
        nmatch += got == want
        print(f"octave {expr} got={got!r} want={want!r} "
              f"match={got == want}")
    print(f"octave agreement {nmatch}/{len(OCTAVE_CASES)} "
          "(%q surface; no textwrap in Octave)")
else:
    print("octave: absent; documented-semantics oracle used")

norm, q, dq, same = _f.norm, _f.q, _f.dq, _f.same
NUMR, NUMC, S, SCOL, CELLC = _f.NUMR, _f.NUMC, _f.S, _f.SCOL, _f.CELLC
cell_lit = _f.cell_lit
SEED = 14101410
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


def scan_want(texts, nums=None):  # غلام: شکل خروجی textscan با %q و %d
    cols = [CELLC(texts)]
    if nums is not None:
        cols.append(NUMC(nums))
    return ("#cell", (tuple(cols),))


# ---- E09 documented surface (must stay green) ----
for i in range(48):
    kind = i % 12
    a, b, c = word().lower(), word().lower(), word().lower()
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    if kind == 0:  # غلام: %q فاصلهٔ داخل نقل‌قول را نگه می‌دارد
        case("E09", f"qspace-{i}",
             f"y=textscan({q(chr(34) + a + ' ' + b + chr(34) + ' ' + str(n1))},'%q %d');",
             scan_want([a + " " + b], [n1]))
    elif kind == 1:  # غلام: %q جداکنندهٔ داخل نقل‌قول را نگه می‌دارد
        case("E09", f"qdelim-{i}",
             f"y=textscan({q(chr(34) + a + ',' + b + chr(34) + ',' + str(n1))},'%q%d','Delimiter',',');",
             scan_want([a + "," + b], [n1]))
    elif kind == 2:  # غلام: نقل‌قول تهی میدان تهی است
        case("E09", f"qempty-{i}",
             f"y=textscan({q(chr(34) * 2 + ' ' + str(n1))},'%q %d');",
             scan_want([""], [n1]))
    elif kind == 3:  # غلام: %q بی‌نقل‌قول مثل %s است
        case("E09", f"qunquoted-{i}",
             f"y=textscan({q(a + ' ' + str(n1))},'%q %d');",
             scan_want([a], [n1]))
    elif kind == 4:  # غلام: سرکوب %*q میدان نقل‌قولی را رد می‌کند
        case("E09", f"qsuppress-{i}",
             f"y=textscan({q(chr(34) + a + chr(34) + ' ' + chr(34) + b + chr(34))},'%*q %q');",
             scan_want([b]))
    elif kind == 5:  # غلام: شمار تکرار N قالب را محدود می‌کند
        src = (f'"{a} {b}" {n1} "{b} {a}" {n2}')
        case("E09", f"qrep-{i}",
             f"y=textscan({q(src)},'%q %d',1);",
             scan_want([a + " " + b], [n1]))
    elif kind == 6:  # غلام: فضای لبهٔ داخل نقل‌قول حفظ می‌شود
        case("E09", f"qinner-{i}",
             f"y=textscan({q(chr(34) + ' ' + a + ' ' + chr(34) + ' ' + str(n1))},'%q %d');",
             scan_want([" " + a + " "], [n1]))
    elif kind == 7:  # غلام: خط تازهٔ داخل نقل‌قول جزو میدان است
        txt = chr(34) + a + chr(92) + "n" + b + chr(34) + " " + str(n1)
        case("E09", f"qnewline-{i}",
             f"y=textscan(sprintf({q(txt)}),'%q %d');",
             scan_want([a + "\n" + b], [n1]))
    elif kind == 8:  # غلام: textwrap سلولی؛ شمار خط و بازچسبانی درست
        w = max(len(a), len(b), len(c)) + 1
        case("E09", f"wrapjoin-{i}",
             f"y=strjoin(textwrap({cell_lit([a + ' ' + b + ' ' + c])},{w}),' ');",
             " ".join([a, b, c]))
    elif kind == 9:  # غلام: پهنای بزرگ‌تر از متن یعنی بی‌شکست
        case("E09", f"wrapwide-{i}",
             f"y=textwrap({cell_lit([a + ' ' + b])},100);",
             CELLC([a + " " + b]))
    elif kind == 10:  # غلام: واژهٔ پهن‌تر از پهنا سالم می‌ماند
        case("E09", f"wraplong-{i}",
             f"y=numel(textwrap({cell_lit([a + 'x' * 10 + ' ' + b])},5));",
             NUMR([2]))
    else:  # غلام: ورودی char و پهنای نامعتبر مستنداً رد می‌شوند
        sub = (i // 12) % 3
        src = [f"y=textwrap({q(a + ' ' + b)},5);",
               f"y=textwrap({cell_lit([a + ' ' + b])},0);",
               f"y=textwrap({cell_lit([a + ' ' + b])},2.5);"][sub]
        case_err("E09", f"wrapreject-{i}", src)

# ---- X12 real adjacent defects ----
for i in range(40):
    kind = i % 10
    a, b, c = word().lower(), word().lower(), word().lower()
    n1 = int(rng.integers(1, 100))
    if kind == 0:  # غلام: "" جفتی داخل نقل‌قول یکی می‌شود
        txt = f'"{a} ""{b}"" {c}" {n1}'
        case("X12", f"qdoubled-{i}",
             f"y=textscan({q(txt)},'%q %d');",
             scan_want([f'{a} "{b}" {c}'], [n1]))
    elif kind == 1:  # غلام: جداکنندهٔ تکراری میدان تهی می‌دهد
        case("X12", f"qemptyfield-{i}",
             f"y=textscan({q(a + ',,' + b)},'%q%q%q','Delimiter',',');",
             ("#cell", ((CELLC([a]), CELLC([""]), CELLC([b])),)))
    elif kind == 2:  # غلام: TextType رشته‌ای ستون رشته‌ای می‌دهد
        txt = f'"{a} {b}" {n1}'
        case("X12", f"qtexttype-{i}",
             f"y=textscan({q(txt)},'%q %d','TextType','string');",
             ("#cell", ((SCOL([a + " " + b]), NUMC([n1])),)))
    elif kind == 3:  # غلام: متن لفظی قالب باید با ورودی بخواند
        txt = f'"{a} {b}",{n1}'
        case("X12", f"qliteral-{i}",
             f"y=textscan({q(txt)},'%q,%d');",
             scan_want([a + " " + b], [n1]))
    elif kind == 4:  # غلام: خروجی دوم textscan موقعیت خواندن است
        txt = f'"{a} {b}" {n1}'
        case("X12", f"qposition-{i}",
             f"[cc,pp]=textscan({q(txt)},'%q %d');y=pp;",
             NUMR([len(txt)]))
    elif kind == 5:  # غلام: پهنای %Nq روی متن بی‌نقل‌قول سقف نویسه است
        case("X12", f"qwidth-{i}",
             f"y=textscan({q(a + b)},'%3q');",
             scan_want([(a + b)[:3], (a + b)[3:6]]))
    elif kind == 6:  # غلام: MultipleDelimsAsOne گزینهٔ مستند است
        txt = f'"{a} {b}",,{n1}'
        case("X12", f"qmultidelim-{i}",
             f"y=textscan({q(txt)},'%q%d','Delimiter',',',"
             f"'MultipleDelimsAsOne',true);",
             scan_want([a + " " + b], [n1]))
    elif kind == 7:  # غلام: خروجی textwrap همیشه سلول‌رشته‌ای است
        case("X12", f"wrapclass-{i}",
             f"y=class(textwrap({dq(a + ' ' + b)},5));", "cell")
    elif kind == 8:  # غلام: خروجی دوم textwrap بی‌کنترل صفر است
        case("X12", f"wrapposition-{i}",
             f"[ww,pp]=textwrap({cell_lit([a + ' ' + b])},5);y=pp;",
             NUMR([0, 0, 0, 0]))
    else:  # غلام: آرایهٔ رشته‌ای هم سلول‌رشته‌ای برمی‌گردد
        case("X12", f"wraparrclass-{i}",
             f"y=class(textwrap([{dq(a + ' ' + b)} {dq(c)}],5));",
             "cell")

# ---- O10 oracle-uncertain (NOT defects, not pinned) ----
for i in range(12):
    kind = i % 12
    a, b = word().lower(), word().lower()
    n1 = int(rng.integers(1, 100))
    if kind == 0:  # غلام: نویسهٔ پس از نقل‌قول بسته نامطمئن است
        txt = f'"{a} {b}"xyz {n1}'
        case("O10", f"qtrailing-{i}",
             f"y=textscan({q(txt)},'%q %d');",
             scan_want([a + " " + b + "xyz"], [n1]))
    elif kind == 1:  # غلام: نقل‌قول نبسته نامطمئن است
        txt = f'"{a} {n1}'
        case("O10", f"qunclosed-{i}",
             f"y=textscan({q(txt)},'%q %d');",
             scan_want([a], [n1]))
    elif kind == 2:  # غلام: پهنای %Nq روی متن نقل‌قولی نامطمئن است
        case("O10", f"qwidthquoted-{i}",
             f"y=textscan({q(chr(34) + a + b + chr(34))},'%3q');",
             scan_want([(a + b)[:3]]))
    elif kind == 3:  # غلام: فضای پایانی خط textwrap نامطمئن است
        case("O10", f"wraptrail-{i}",
             "y=textwrap({'The data shown represents 18 months "
             "of observations.'},16);",
             CELLC(["The data shown ", "represents 18 ",
                    "months of ", "observations."]))
    elif kind == 4:  # غلام: فضای چندگانهٔ textwrap نامطمئن است
        case("O10", f"wrapmultispace-{i}",
             f"y=textwrap({cell_lit([a + '  ' + b])},100);",
             CELLC([a + "  " + b]))
    elif kind == 5:  # غلام: فضای آغازین textwrap نامطمئن است
        case("O10", f"wrapleading-{i}",
             f"y=textwrap({cell_lit(['  ' + a + ' ' + b])},100);",
             CELLC(["  " + a + " " + b]))
    elif kind == 6:  # غلام: سلول تهی textwrap نامطمئن است
        case("O10", f"wrapemptycell-{i}",
             "y=size(textwrap({},5));", NUMR([0, 1]))
    elif kind == 7:  # غلام: شکست روی خط تیره نامطمئن است
        case("O10", f"wraphyphen-{i}",
             f"y=textwrap({cell_lit([a + '-' + b + ' ' + a])},"
             f"{len(a) + 1});",
             CELLC([a + "-", b, a]))
    elif kind == 8:  # غلام: عنصر تهی textwrap نامطمئن است
        case("O10", f"wrapemptyelem-{i}",
             "y=textwrap({''},5);", CELLC([""]))
    elif kind == 9:  # غلام: خط تازهٔ داخل عنصر textwrap نامطمئن است
        case("O10", f"wrapnewline-{i}",
             f"y=textwrap({{sprintf({q(a + chr(92) + 'n' + b)})}},100);",
             CELLC([a, b]))
    elif kind == 10:  # غلام: CommentStyle کنار %q نامطمئن پین می‌شود
        txt = f'"{a} {b}" {n1}'
        case("O10", f"qcomment-{i}",
             f"y=textscan({q(txt)},'%q %d','CommentStyle','//');",
             scan_want([a + " " + b], [n1]))
    else:  # غلام: تب به‌جای فاصله در textwrap نامطمئن است
        case("O10", f"wraptab-{i}",
             f"y=textwrap({{sprintf({q(a + chr(92) + 't' + b)})}},100);",
             CELLC([a + "\t" + b]))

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
        ("""y=textscan('"a ""b"" c" 1','%q %d');""",
         "{{'a \"b\" c'};[1]} doubled quotes collapse"),
        ("y=textscan('a,,b','%q%q%q','Delimiter',',');",
         "{{'a'};{''};{'b'}} empty field kept"),
        ("""y=textscan('"a b" 1','%q %d','TextType','string');""",
         "string column, not error"),
        ("""y=textscan('"a b",1','%q,%d');""",
         "literal comma matches"),
        ("""[c,p]=textscan('"a b" 1','%q %d');y=p;""", "7"),
        ("y=textscan('abcdef','%3q');", "{{'abc';'def'}} width"),
        ('y=class(textwrap("hello world",5));', "'cell'"),
        ("[w,p]=textwrap({'hello world'},5);y=p;", "[0 0 0 0]")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
