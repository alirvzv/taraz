#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1382 differential fuzzer: D11 string curly-brace indexing (Lane 4).

Re-runs fuzz/fuzz1320.py verbatim (seed 13201320) for before/after
counts, then deepens one remaining 36-case pinned class:

  - D11: curly-brace indexing into a string array returns the text
    of the indexed element(s) as char vector(s) -- the documented
    MathWorks string-array behaviour (added so cellstr code that
    reads c{k} keeps working when c becomes a string array; the
    MathWorks blog "Working with Text in MATLAB" states it in so
    many words, and MATLAB Answers 360397 shows x{1}(2) chained
    character access).  Taraz rejects every {} index on a string
    array with "curly index only sits on cell array and table",
    while the adjacent surfaces are green: () indexing returns a
    string (E05), cellstr {} returns char, char(s) converts.
    So the defect is exactly the missing {} read path on
    StringArray, not string storage or conversion.  Multiple
    indexed elements form a comma-separated list, as with cells:
    [u,v] = s{1:2}.

Octave differential: GNU Octave 8.4.0 has no string class (double
quotes make a char vector, class "alpha" is char, and 'alpha'{1}
errors "sq_string cannot be indexed with {"), so Octave cannot
oracle D11 directly and its rejection is NOT evidence against the
documented MATLAB semantics.  The equivalent cellstr forms -- the
surface curly indexing was designed to mirror -- are run under
Octave instead: 6/6 match the documented wants (element, end,
chained char index, class, char concatenation, comma-separated
list).  Oracle-uncertain O06 (missing/empty element extraction,
curly assignment) is not pinned: the documented result there is
not established from the sources at hand.  No code outside fuzz/
is touched; the fix belongs to the compatibility lane.
"""
import contextlib
import importlib.util
import io
import shutil
import subprocess
from collections import Counter

import numpy as np

import mr

# ---- identical rerun of fuzz1320 (primary before/after) ----
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)

BEFORE = {"D05": 42, "D06": 36, "D07": 36, "D08": 40, "D09": 36,
          "D10": 40, "D11": 36, "D12": 36, "D13": 36, "D14": 36,
          "D17": 8, "D18": 36, "D19": 24}
after = {cls: _f.BY_CLS.get(cls, 0) for cls in BEFORE}
print("primary rerun fuzz1320: cases=%d elements=%d mismatches=%d"
      % (_f.CASES, _f.ELEMENTS, len(_f.MISMATCHES)))
print("green:", dict(sorted(_f.GREEN.items())),
      "total", sum(_f.GREEN.values()))
for cls in sorted(BEFORE):
    print(cls, "before", BEFORE[cls], "after", after[cls])
print("O01 oracle-uncertain", _f.BY_CLS.get("O01", 0))

# ---- Octave differential: cellstr equivalents (only if present) ----
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("c={'alpha','beta'};disp(c{2})", "beta"),
    ("c={'alpha','beta'};disp(c{end})", "beta"),
    ("c={'alpha','beta'};disp(c{1}(2))", "l"),
    ("c={'alpha','beta'};disp(class(c{1}))", "char"),
    ("c={'alpha','beta'};disp([c{1} '-' c{2}])", "alpha-beta"),
    ("c={'alpha','beta'};[u,v]=c{1:2};disp(v)", "beta"),
]
if OCTAVE:
    for expr, want in OCTAVE_CASES:
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                            "--eval", expr], cwd="/tmp",
                           capture_output=True, text=True, timeout=60)
        got = " ".join(r.stdout.split())
        print(f"octave {expr} got={got!r} want={want!r} "
              f"match={got == want}")
    # why Octave cannot oracle D11 itself: no string class
    r = subprocess.run([OCTAVE, "--no-gui", "--quiet", "--eval",
                        'disp(class("alpha"))'], cwd="/tmp",
                       capture_output=True, text=True, timeout=60)
    print("octave class(\"alpha\") =", " ".join(r.stdout.split()),
          "(no string class; D11 want is documented MATLAB)")
else:
    print("octave: absent (octave/octave-cli not on PATH); "
          "documented-semantics oracle used")

# ---- extension ----
norm, q, dq = _f.norm, _f.q, _f.dq
S, SCOL, CELLR, CELLC, NUMR, NUMC = (_f.S, _f.SCOL, _f.CELLR,
                                     _f.CELLC, _f.NUMR, _f.NUMC)
same = _f.same

SEED = 13821382
rng = np.random.default_rng(SEED)
WORDS = _f.WORDS
CASES = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()


def word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


def case(cls, label, src, want):
    global CASES
    CASES += 1
    if cls.startswith("E"):
        GREEN[cls] += 1
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        MISMATCHES.append((cls, label, src,
                           "ERROR: " + str(e)[:90],
                           repr(want)[:90]))
        BY_CLS[cls] += 1
        return
    if not same(got, want):
        MISMATCHES.append((cls, label, src, repr(got)[:90],
                           repr(want)[:90]))
        BY_CLS[cls] += 1


def sarr(xs):
    return "[" + " ".join(dq(x) for x in xs) + "]"


def scol(xs):
    return "[" + ";".join(dq(x) for x in xs) + "]"


def cell(xs):
    return "{" + ",".join(q(x) for x in xs) + "}"


# ---- E05 adjacent documented surface (must stay green) ----
for i in range(48):
    kind = i % 8
    a, b, c, d = word(), word(), word(), word()
    if kind == 0:  # () indexing returns a string element
        case("E05", f"paren-elem-{i}",
             f"s={sarr([a, b])};y=s(2);", S([b]))
    elif kind == 1:  # class of () element is string
        case("E05", f"paren-class-{i}",
             f"s={sarr([a, b])};y=class(s(1));", "string")
    elif kind == 2:  # cellstr {} returns char (the mirrored surface)
        case("E05", f"cell-curly-{i}",
             f"s={cell([a, b])};y=s{{2}};", b)
    elif kind == 3:  # char(scalar) conversion
        case("E05", f"char-scalar-{i}",
             f"s={dq(a)};y=char(s);", a)
    elif kind == 4:  # cellstr(string array) then {} on the cell
        case("E05", f"cellstr-curly-{i}",
             f"s={sarr([a, b])};t=cellstr(s);y=t{{2}};", b)
    elif kind == 5:  # 2-D () subscript
        case("E05", f"paren-2d-{i}",
             f"s=[{dq(a)} {dq(b)};{dq(c)} {dq(d)}];y=s(2,2);",
             S([d]))
    elif kind == 6:  # column () subscript
        case("E05", f"paren-col-{i}",
             f"s={scol([a, b])};y=s(2,1);", S([b]))
    else:  # strlength over the array
        case("E05", f"strlength-{i}",
             f"s={sarr([a, b])};y=strlength(s);",
             NUMR([len(a), len(b)]))

# ---- X05 D11 deep: {} on string arrays returns char ----
for i in range(48):
    kind = i % 8
    a, b, c, d = word(), word(), word(), word()
    if kind == 0:  # scalar
        case("X05", f"curly-scalar-{i}",
             f"s={dq(a)};y=s{{1}};", a)
    elif kind == 1:  # row / column element, alternating
        if (i // 8) % 2 == 0:
            case("X05", f"curly-row-{i}",
                 f"s={sarr([a, b])};y=s{{2}};", b)
        else:
            case("X05", f"curly-col-{i}",
                 f"s={scol([a, b])};y=s{{2,1}};", b)
    elif kind == 2:  # 2-D subscript / linear index, alternating
        if (i // 8) % 2 == 0:
            case("X05", f"curly-2d-{i}",
                 f"s=[{dq(a)} {dq(b)};{dq(c)} {dq(d)}];y=s{{2,2}};",
                 d)
        else:
            case("X05", f"curly-linear-{i}",
                 f"s=[{dq(a)} {dq(b)};{dq(c)} {dq(d)}];y=s{{3}};",
                 b)  # column-major: element 3 is row1 col2
    elif kind == 3:  # result class is char, not string
        case("X05", f"curly-class-{i}",
             f"s={sarr([a, b])};y=class(s{{1}});", "char")
    elif kind == 4:  # end index
        case("X05", f"curly-end-{i}",
             f"s={sarr([a, b, c])};y=s{{end}};", c)
    elif kind == 5:  # chained character access s{1}(2)
        case("X05", f"curly-chain-{i}",
             f"s={sarr([a, b])};y=s{{1}}(2);", a[1])
    elif kind == 6:  # char concatenation of two extractions
        case("X05", f"curly-concat-{i}",
             f"s={sarr([a, b])};y=[s{{1}} '-' s{{2}}];",
             a + "-" + b)
    else:  # comma-separated list into multiple outputs
        case("X05", f"curly-multiout-{i}",
             f"s={sarr([a, b])};[u,v]=s{{1:2}};y=v;", b)

# ---- O06 oracle-uncertain (NOT defects, not pinned) ----
for i in range(24):
    kind = i % 4
    a, b = word(), word()
    if kind == 0:  # missing element extraction: result undocumented
        case("O06", f"curly-missing-{i}",
             "s=string(missing);y=s{1};", "")
    elif kind == 1:  # empty string element: char shape uncertain
        case("O06", f"curly-empty-{i}", 's="";y=s{1};', "")
    elif kind == 2:  # curly assignment of char
        case("O06", f"curly-assign-char-{i}",
             f"s={sarr([a, b])};s{{1}}='zz';y=s;", S(["zz", b]))
    else:  # curly assignment of string scalar
        case("O06", f"curly-assign-str-{i}",
             f"s={sarr([a, b])};s{{1}}=\"zz\";y=s;", S(["zz", b]))

print("extension cases=%d mismatches=%d" % (CASES, len(MISMATCHES)))
print("extension green:", dict(sorted(GREEN.items())),
      "total", sum(GREEN.values()))
for cls in sorted(BY_CLS):
    print("extension", cls, BY_CLS[cls])
seen = set()
for cls, label, src, got, want in MISMATCHES:
    key = (cls, label.rsplit("-", 1)[0])
    if key not in seen:
        seen.add(key)
        print(f"first {cls}/{key[1]}: {src} got={got} want={want}")

print("minimal repros (got vs documented want):")
for src, want in [
        ('s="alpha";y=s{1};', "'alpha' char vector"),
        ('s=["alpha" "beta"];y=s{2};', "'beta' char vector"),
        ('s=["alpha" "beta"];y=class(s{1});', "'char'"),
        ('s=["alpha" "beta"];y=s{1}(2);', "'l' chained char"),
        ('s=["alpha" "beta"];[u,v]=s{1:2};y=v;',
         "'beta' comma-separated list")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
