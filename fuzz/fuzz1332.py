#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1332 differential fuzzer: string/text, D03 closure (Lane 4).

Re-runs fuzz/fuzz1320.py verbatim (same seed 13201320, same
1,959 cases) and reports defect counts per class against the
step-1326 state (598 defects), then extends D03: pattern
boundaries in extractBefore/extractAfter/extractBetween/
eraseBetween/replaceBetween/strip, fixed in
ext/compat/ext_compat1217.py (the PatternObject owner) by
intercepting only calls with a pattern in a boundary slot;
every other form delegates unchanged, and mr.py is untouched.

Extension oracle: Python re models in this script where they
coincide with documented MathWorks semantics (pattern boundary
since R2020b; extractBetween returns a string array for string
input and a cell array of character vectors otherwise, every
boundary pair).  Not asserted: no-match extractBefore/After/
Between result, pattern arrays, zero-width boundary pairs,
extractBetween on a non-scalar whose elements hold several
pairs, strip with a pattern that can match empty.
"""
import contextlib
import importlib.util
import io
import re
from collections import Counter

import numpy as np

import mr

# ---- identical rerun of fuzz1320 (primary before/after) ----
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f1320 = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f1320)

# step-1326 state (notes/fuzz/fuzz1326-fa.md)
BEFORE = {"D01": 40, "D03": 42, "D04": 40, "D05": 42,
          "D06": 36, "D07": 36, "D08": 40, "D09": 36,
          "D10": 40, "D11": 36, "D12": 36, "D13": 36,
          "D14": 36, "D17": 42, "D18": 36, "D19": 24}
after = {cls: _f1320.BY_CLS.get(cls, 0) for cls in BEFORE}
print("primary rerun fuzz1320: cases=%d elements=%d "
      "mismatches=%d" % (_f1320.CASES, _f1320.ELEMENTS,
                         len(_f1320.MISMATCHES)))
print("green:", dict(sorted(_f1320.GREEN.items())),
      "total", sum(_f1320.GREEN.values()))
for cls in sorted(BEFORE):
    print(cls, "before", BEFORE[cls], "after", after[cls])
print("defects before", sum(BEFORE.values()),
      "after", sum(after.values()),
      "oracle-uncertain O01", _f1320.BY_CLS.get("O01", 0))

# ---- extension ----
norm, q, dq = _f1320.norm, _f1320.q, _f1320.dq
S, SCOL = _f1320.S, _f1320.SCOL
CELLR, CELLC = _f1320.CELLR, _f1320.CELLC
str_arr, cell_lit = _f1320.str_arr, _f1320.cell_lit
same = _f1320.same

SEED = 13321332
rng = np.random.default_rng(SEED)
WORDS = _f1320.WORDS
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


# ---- E01 extractBefore/After with pattern, deeper ----
for i in range(48):
    kind = i % 6
    a, b = word(), word()
    n1 = int(rng.integers(1, 100))
    if kind == 0:
        case("E01", f"beforestr-{i}",
             f"y=extractBefore({dq(a + str(n1) + b)},"
             "digitsPattern);", S([a]))
    elif kind == 1:
        case("E01", f"aftercell-{i}",
             f"y=extractAfter({cell_lit([a + str(n1) + b])},"
             "digitsPattern);", CELLR([b]))
    elif kind == 2:
        xs = [a + str(n1), b + str(n1 + 1)]
        case("E01", f"beforearr-{i}",
             f"y=extractBefore({str_arr(xs)},"
             "digitsPattern);", S([a, b]))
    elif kind == 3:
        s = f"{n1} {a}"
        case("E01", f"afterws-{i}",
             f"y=extractAfter({q(s)},whitespacePattern);", a)
    elif kind == 4:
        s = f"{n1}{a}{n1}"
        case("E01", f"beforeletters-{i}",
             f"y=extractBefore({q(s)},lettersPattern);",
             str(n1))
    else:
        s = f"{a}{n1}{b}"
        case("E01", f"afternewctor-{i}",
             f"y=extractAfter({q(s)},"
             "characterListPattern('0123456789'));", b)

# ---- E02 extractBetween with pattern, deeper ----
for i in range(48):
    kind = i % 6
    a, b, c = word(), word(), word()
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    if kind == 0:
        s = f"{a}{n1}[{b}]{n2}{c}{n1}[{a}]{n2}"
        case("E02", f"betweenmulti-{i}",
             f"y=extractBetween({q(s)},digitsPattern,"
             "digitsPattern);",
             CELLC([f"[{b}]", f"[{a}]"]))
    elif kind == 1:
        s = f"{a}{n1}[{b}]{n2}"
        case("E02", f"betweenstr-{i}",
             f"y=extractBetween({dq(s)},digitsPattern,"
             "digitsPattern);", SCOL([f"[{b}]"]))
    elif kind == 2:
        s = f"{a}{n1}[{b}]{n2}"
        case("E02", f"betweenincl-{i}",
             f"y=extractBetween({q(s)},digitsPattern,"
             "digitsPattern,'Boundaries','inclusive');",
             CELLC([f"{n1}[{b}]{n2}"]))
    elif kind == 3:
        s = f"{a}[{b}]{n1}"
        case("E02", f"betweenmixed-{i}",
             f"y=extractBetween({q(s)},'[',digitsPattern);",
             CELLC([f"{b}]"]))
    elif kind == 4:
        xs = [f"{a}{n1}[{b}]{n2}", f"{c}{n2}[{a}]{n1}"]
        case("E02", f"betweenarr-{i}",
             "y=extractBetween([%s;%s],digitsPattern,"
             "digitsPattern);" % (dq(xs[0]), dq(xs[1])),
             SCOL([f"[{b}]", f"[{a}]"]))
    else:
        s = f"{a} {b} {c}"
        case("E02", f"betweenws-{i}",
             f"y=extractBetween({q(s)},whitespacePattern,"
             "whitespacePattern);", CELLC([b]))

# ---- E03 eraseBetween/replaceBetween with pattern ----
for i in range(48):
    kind = i % 6
    a, b, c = word(), word(), word()
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    if kind == 0:
        s = f"{a}{n1}[{b}]{n2}{c}{n1}[{a}]{n2}"
        case("E03", f"erasemulti-{i}",
             f"y=eraseBetween({q(s)},digitsPattern,"
             "digitsPattern);",
             f"{a}{n1}{n2}{c}{n1}{n2}")
    elif kind == 1:
        s = f"{a}{n1}[{b}]{n2}"
        case("E03", f"replacestr-{i}",
             f"y=replaceBetween({dq(s)},digitsPattern,"
             "digitsPattern,\"X\");",
             S([f"{a}{n1}X{n2}"]))
    elif kind == 2:
        s = f"{a}{n1}[{b}]{n2}{c}"
        case("E03", f"eraseincl-{i}",
             f"y=eraseBetween({q(s)},digitsPattern,"
             "digitsPattern,'Boundaries','inclusive');",
             a + c)
    elif kind == 3:
        s = f"{a}[{b}]{n1}"
        case("E03", f"replacemixed-{i}",
             f"y=replaceBetween({q(s)},'[',digitsPattern,"
             "'X');", f"{a}[X{n1}")
    elif kind == 4:
        s = f"{a} {b} {c}"
        case("E03", f"erasews-{i}",
             f"y=eraseBetween({q(s)},whitespacePattern,"
             "whitespacePattern);", f"{a}  {c}")
    else:
        s = f"{a}{n1}{b}{n2}{c}"
        case("E03", f"replacenewctor-{i}",
             f"y=replaceBetween({q(s)},"
             "characterListPattern('0123456789'),"
             "characterListPattern('0123456789'),'X');",
             f"{a}{n1}X{n2}{c}")

# ---- E04 strip with pattern, deeper ----
for i in range(48):
    kind = i % 6
    a, b = word(), word()
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    if kind == 0:
        case("E04", f"stripdigits-{i}",
             f"y=strip({q(str(n1) + a + str(n2))},"
             "digitsPattern);", a)
    elif kind == 1:
        case("E04", f"stripleft-{i}",
             f"y=strip({q(str(n1) + a + str(n2))},'left',"
             "digitsPattern);", a + str(n2))
    elif kind == 2:
        case("E04", f"stripright-{i}",
             f"y=strip({q(str(n1) + a + str(n2))},'right',"
             "digitsPattern);", str(n1) + a)
    elif kind == 3:
        xs = [f"  {a}  ", f" {b} "]
        case("E04", f"stripstrarr-{i}",
             f"y=strip({str_arr(xs)},whitespacePattern);",
             S([a, b]))
    elif kind == 4:
        s = f"{a}{n1}{b}"
        case("E04", f"stripletters-{i}",
             f"y=strip({q(s)},lettersPattern);", str(n1))
    else:
        s = f"xx{a}xx"
        case("E04", f"stripnewctor-{i}",
             f"y=strip({q(s)},characterListPattern('x'));",
             a)

print("extension cases=%d mismatches=%d"
      % (CASES, len(MISMATCHES)))
print("extension green:", dict(sorted(GREEN.items())),
      "total", sum(GREEN.values()))
for cls, label, src, got, want in MISMATCHES[:20]:
    print(cls, label, src, "got", got, "want", want)
