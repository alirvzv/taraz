#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1326 differential fuzzer: string/text, closure pass (Lane 4).

Re-runs fuzz/fuzz1320.py verbatim (same seed 13201320, same
1,959 cases) and reports defect counts per class before/after,
then extends the three classes this lane could close without
touching mr.py or another owner's module:

- D02 nine missing pattern constructors, added as new names in
  ext/fuzz/ext_fuzz1326.py (plus caseInsensitivePattern, equally
  absent but not in the D02 list);
- D15 textscan %q, fixed in ext/fuzz/ext_fuzz374.py where
  textscan lives;
- D16 textwrap, added as a new name in ext/fuzz/ext_fuzz1326.py.

Every other D01-D19 class lives in mr.py core, ext/compat or
ext/phase, so it stays pinned here with its owner named in
notes/fuzz/fuzz1326-fa.md; P01 sharpens a few pins with new
forms (pattern+text, wildcardPattern(n), maskedPattern).
Extension oracle: Python re/str models in this script where
they coincide with documented MathWorks semantics (no live
MATLAB on this machine).  Not asserted: textwrap long-word
breaking, characterListPattern range notation, maskedPattern
semantics beyond existence, pattern IgnoreCase options.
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

BEFORE = {"D01": 40, "D02": 45, "D03": 42, "D04": 40, "D05": 42,
          "D06": 36, "D07": 36, "D08": 40, "D09": 36, "D10": 40,
          "D11": 36, "D12": 36, "D13": 36, "D14": 36, "D15": 36,
          "D16": 36, "D17": 42, "D18": 36, "D19": 24}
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
NUMR, NUMC = _f1320.NUMR, _f1320.NUMC
str_arr, cell_lit = _f1320.str_arr, _f1320.cell_lit
same = _f1320.same

SEED = 13261326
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


# ---- E01 pattern constructors, deeper ----
for i in range(140):
    kind = i % 14
    a, b = word(), word()
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    s = f"{a}{n1} {b}{n2}"
    if kind == 0:
        chars = "".join(sorted(set(a.lower())))
        rx = "[" + chars + "]+"
        case("E01", f"charlist-extract-{i}",
             f"y=extract({q(s)},characterListPattern({q(chars)}));",
             CELLC(re.findall(rx, s)))
    elif kind == 1:
        n = int(rng.integers(1, 4))
        case("E01", f"charlist-exact-{i}",
             f"y=count({q(s)},characterListPattern('aeiou',{n}));",
             NUMR([len(re.findall("[aeiou]{%d}" % n, s))]))
    elif kind == 2:
        lo, hi = 1, int(rng.integers(2, 5))
        case("E01", f"charlist-range-{i}",
             f"y=extract({q(s)},"
             f"characterListPattern('0123456789',{lo},{hi}));",
             CELLC(re.findall(r"[0-9]{%d,%d}" % (lo, hi), s)))
    elif kind == 3:
        case("E01", f"asmany-exact-{i}",
             f"y=extract({q(s)},asManyOfPattern(digitsPattern,1));",
             CELLC(re.findall(r"(?:[0-9]+){1}", s)))
    elif kind == 4:
        case("E01", f"asmany-range-{i}",
             f"y=extract({q('x' + str(n1 * 10) + 'y' + str(n2))},"
             f"asManyOfPattern(characterListPattern('0123456789',1),2,3));",
             CELLC(re.findall(r"(?:[0-9]){2,3}",
                              "x" + str(n1 * 10) + "y" + str(n2))))
    elif kind == 5:
        t = [a, str(n1), "", a + str(n1)][i % 4]
        case("E01", f"optional-matches-{i}",
             f"y=matches({q(t)},optionalPattern(lettersPattern));",
             NUMR([1.0 if re.fullmatch(r"(?:[^\W\d_]+)?", t)
                   else 0.0]))
    elif kind == 6:
        case("E01", f"lookahead-contains-{i}",
             f"y=contains({q(s)},lookAheadBoundary(digitsPattern));",
             NUMR([1.0]))
    elif kind == 7:
        t = f"{n1}{a}"
        case("E01", f"lookbehind-contains-{i}",
             f"y=contains({q(t)},lookBehindBoundary(digitsPattern));",
             NUMR([1.0]))
    elif kind == 8:
        side = ["start", "end"][i % 2]
        case("E01", f"textboundary-{i}",
             f"y=contains({q(a)},textBoundary({q(side)}));",
             NUMR([1.0]))
    elif kind == 9:
        t = a + chr(10) + b
        src = (f"y=count(sprintf({q(a + chr(92) + 'n' + b)}),"
               f"lineBoundary('start'));")
        case("E01", f"lineboundary-count-{i}", src, NUMR([2.0]))
    elif kind == 10:
        case("E01", f"regexp-pattern-{i}",
             f"y=extract({q(s)},regexpPattern('[0-9]+'));",
             CELLC(re.findall(r"[0-9]+", s)))
    elif kind == 11:
        if i % 28 < 14:
            case("E01", f"caseinsensitive-{i}",
                 f"y=matches({q(a.upper())},"
                 f"caseInsensitivePattern("
                 f"characterListPattern({q(a.lower())})));",
                 NUMR([1.0]))
        else:
            case("E01", f"casesensitive-{i}",
                 f"y=matches({q(a.upper())},"
                 f"caseSensitivePattern("
                 f"characterListPattern({q(a.lower())})));",
                 NUMR([0.0]))
    elif kind == 12:
        ctor = ["characterListPattern('abc')",
                "optionalPattern(digitsPattern)",
                "textBoundary('end')", "lineBoundary",
                "regexpPattern('x+')"][i % 5]
        if i % 28 < 14:
            case("E01", f"ctorclass-{i}", f"y=class({ctor});",
                 "pattern")
        else:
            case("E01", f"ctorisa-{i}",
                 f"y=isa({ctor},'pattern');", NUMR([1.0]))
    else:
        sub = (i // 14) % 4
        pat = "characterListPattern('0123456789')"
        if sub == 0:
            case("E01", f"ctor-erase-{i}",
                 f"y=erase({q(s)},{pat});",
                 re.sub(r"[0-9]+", "", s))
        elif sub == 1:
            case("E01", f"ctor-replace-{i}",
                 f"y=replace({q(s)},{pat},'#');",
                 re.sub(r"[0-9]+", "#", s))
        elif sub == 2:
            case("E01", f"ctor-insertbefore-{i}",
                 f"y=insertBefore({q(s)},{pat},'#');",
                 re.sub(r"[0-9]+", lambda m: "#" + m.group(0), s))
        else:
            case("E01", f"ctor-split-{i}",
                 f"y=split({dq(s)},{pat});",
                 SCOL(re.split(r"[0-9]+", s)))

# ---- E02 textscan %q, deeper ----
for i in range(60):
    kind = i % 6
    a, b = word(), word()
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    if kind == 0:
        src = f'"{a} {b}" {n1}'
        case("E02", f"textscanq-{i}",
             f"y=textscan({q(src)},'%q %d');",
             ("#cell", ((CELLC([a + " " + b]), NUMC([n1])),)))
    elif kind == 1:
        src = f'"{a},{b}",{n1} "{b},{a}",{n2}'
        case("E02", f"textscanqdelim-{i}",
             f"y=textscan({q(src)},'%q %d','Delimiter',',');",
             ("#cell", ((CELLC([a + "," + b, b + "," + a]),
                         NUMC([n1, n2])),)))
    elif kind == 2:
        src = f'{n1} "{a} {b}" {n2} "{b} {a}"'
        case("E02", f"textscanqmid-{i}",
             f"y=textscan({q(src)},'%d %q');",
             ("#cell", ((NUMC([n1, n2]),
                         CELLC([a + " " + b, b + " " + a])),)))
    elif kind == 3:
        src = f'"{a} {b}" {n1} "{b}" {n2}'
        case("E02", f"textscanqsuppress-{i}",
             f"y=textscan({q(src)},'%*q %d');",
             ("#cell", ((NUMC([n1, n2]),),)))
    elif kind == 4:
        src = f'"" {n1}'
        case("E02", f"textscanqempty-{i}",
             f"y=textscan({q(src)},'%q %d');",
             ("#cell", ((CELLC([""]), NUMC([n1])),)))
    else:
        src = f'"{a} {b}" {a} {n1}'
        case("E02", f"textscanqmixs-{i}",
             f"y=textscan({q(src)},'%q %s %d');",
             ("#cell", ((CELLC([a + " " + b]), CELLC([a]),
                         NUMC([n1])),)))

# ---- E03 textwrap, deeper ----
def wrap_oracle(s, width):
    lines = []
    for para in s.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            if len(cur) + 1 + len(w) > width:
                lines.append(cur)
                cur = w
            else:
                cur = cur + " " + w
        lines.append(cur)
    return lines


for i in range(48):
    kind = i % 4
    a, b, c = word(), word(), word()
    width = max(len(a), len(b), len(c)) + int(rng.integers(0, 6))
    if kind == 0:
        t = f"{a} {b} {c}"
        case("E03", f"textwrapcell-{i}",
             f"y=textwrap({cell_lit([t])},{width});",
             CELLC(wrap_oracle(t, width)))
    elif kind == 1:
        t = f"{a} {b} {c}"
        case("E03", f"textwrapstr-{i}",
             f"y=textwrap({dq(t)},{width});",
             SCOL(wrap_oracle(t, width)))
    elif kind == 2:
        t1, t2 = f"{a} {b}", f"{c} {a} {b}"
        case("E03", f"textwrapmulti-{i}",
             f"y=textwrap({cell_lit([t1, t2])},{width});",
             CELLC(wrap_oracle(t1, width)
                   + wrap_oracle(t2, width)))
    else:
        t = f"{a} {b}"
        case("E03", f"textwrapwide-{i}",
             f"y=textwrap({cell_lit([t])},{len(t) + 5});",
             CELLC([t]))

# ---- P01 pinned sharpening (expected to fail, not in 715) ----
for i in range(24):
    kind = i % 6
    a, b = word(), word()
    n1 = int(rng.integers(1, 100))
    if kind == 0:
        case("P01", f"patplustext-{i}",
             f"y=extract({q(a + str(n1))},{dq(a)}+digitsPattern);",
             CELLC([a + str(n1)]))
    elif kind == 1:
        case("P01", f"patplusnewctor-{i}",
             f"y=extract({q(a + str(n1))},"
             f"lettersPattern+characterListPattern('0123456789'));",
             CELLC([a + str(n1)]))
    elif kind == 2:
        case("P01", f"extractbeforenewpat-{i}",
             f"y=extractBefore({q(a + str(n1))},"
             f"characterListPattern('0123456789'));",
             a)
    elif kind == 3:
        case("P01", f"wildcardn-{i}",
             f"y=extract({q(a + b)},wildcardPattern(2));",
             CELLC([ (a + b)[j:j + 2]
                     for j in range(0, len(a + b) - 1, 2)]))
    elif kind == 4:
        case("P01", f"wildcardcount1-{i}",
             f"y=count({q(a)},wildcardPattern(1));",
             NUMR([len(a)]))
    else:
        case("P01", f"maskedpattern-{i}",
             "y=class(maskedPattern(digitsPattern));", "pattern")

print("extension cases=%d mismatches=%d"
      % (CASES, len(MISMATCHES)))
print("extension green:", dict(sorted(GREEN.items())),
      "total", sum(GREEN.values()))
for cls in sorted(BY_CLS):
    print(cls, BY_CLS[cls])
seen = set()
for cls, label, src, got, want in MISMATCHES:
    if cls not in seen:
        seen.add(cls)
        print(f"first {cls}: {src} got={got} want={want}")
