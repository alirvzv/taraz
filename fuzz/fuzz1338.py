#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1338 differential fuzzer: string/text, D05 oracle audit (Lane 4).

Re-runs fuzz/fuzz1320.py verbatim (seed 13201320, 1,959 cases) and
reports the pinned breakdown at the step-1332 state (556 defects),
then audits the joint-largest pinned class D05 (42) against the
documented MathWorks semantics flagged in notes/fuzz/fuzz1332-fa.md:

  convertStringsToChars converts a string array and otherwise
  returns its input unaltered ("If A has any other data type, then
  B is identical to A"); convertCharsToStrings likewise converts
  character arrays / cell arrays of character vectors and leaves
  other arrays unaltered.  Recursive conversion inside containers
  is a different documented function, convertContainedStringsToChars
  (cell array or structure, any level; tables are not recursed).

So every D05 case in fuzz1320 (mixed cell, nested cell, struct,
table passed to the non-recursive converters) asserted behaviour
MATLAB does not have: D05 is an oracle error, not a defect.  This
script proves it three ways: (1) D05 mismatch labels split by kind,
(2) the same seven shapes re-asserted with the documented identity
oracle (E01, 42 cases), (3) the adjacent documented surface probed
green (E02 convertContainedStringsToChars, E03 documented
converting forms).  The probe also catalogues one genuine new
defect class N01: convertCharsToStrings on a multirow character
array collapses to the first row instead of returning one string
per row -- the same first-row collapse root as pinned D17, whose
label split and minimal repros are printed for the coordinator.
No code outside fuzz/ is touched; N01/D17 fixes need the char-matrix
owner (mr.py or its ext), so they are catalogued, not applied.

Not asserted: trailing-space handling in multirow conversion,
empty-cell conversion, exact error text.
"""
import contextlib
import importlib.util
import io
from collections import Counter

import numpy as np

import mr

# ---- identical rerun of fuzz1320 (primary before) ----
_spec = importlib.util.spec_from_file_location(
    "fuzz1320", _os.path.join(_os.path.dirname(
        _os.path.abspath(__file__)), "fuzz1320.py"))
_f = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(_f)

BEFORE = {"D01": 40, "D04": 40, "D05": 42, "D06": 36, "D07": 36,
          "D08": 40, "D09": 36, "D10": 40, "D11": 36, "D12": 36,
          "D13": 36, "D14": 36, "D17": 42, "D18": 36, "D19": 24}
after = {cls: _f.BY_CLS.get(cls, 0) for cls in BEFORE}
print("primary rerun fuzz1320: cases=%d elements=%d mismatches=%d"
      % (_f.CASES, _f.ELEMENTS, len(_f.MISMATCHES)))
print("green:", dict(sorted(_f.GREEN.items())),
      "total", sum(_f.GREEN.values()))
for cls in sorted(BEFORE):
    print(cls, "before", BEFORE[cls], "after", after[cls])
print("defects before", sum(BEFORE.values()),
      "after", sum(after.values()),
      "oracle-uncertain O01", _f.BY_CLS.get("O01", 0))

# ---- D05 / D17 label splits from the actual mismatches ----
for cls in ("D05", "D17"):
    lab = Counter(label.rsplit("-", 1)[0]
                  for c, label, *_ in _f.MISMATCHES if c == cls)
    print(cls, "label split", dict(sorted(lab.items())),
          "total", sum(lab.values()))

# ---- extension ----
norm, q, dq = _f.norm, _f.q, _f.dq
S, SCOL, CELLR, CELLC = _f.S, _f.SCOL, _f.CELLR, _f.CELLC
str_arr, str_col, cell_lit, same = (_f.str_arr, _f.str_col,
                                    _f.cell_lit, _f.same)
NUMR = _f.NUMR

SEED = 13381338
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


# ---- E01 D05 shapes under the documented identity oracle ----
for i in range(42):
    kind = i % 7
    a, b = word(), word()
    if kind == 0:
        case("E01", f"idcellclass-{i}",
             f"c=convertCharsToStrings({{{q(a)},1}});y=class(c{{1}});",
             "char")
    elif kind == 1:
        case("E01", f"idcellval-{i}",
             f"c=convertCharsToStrings({{{q(a)},1}});y=c{{1}};", a)
    elif kind == 2:
        case("E01", f"idnested-{i}",
             f"c=convertCharsToStrings({{{{{q(a)}}},1}});"
             f"y=class(c{{1}}{{1}});", "char")
    elif kind == 3:
        case("E01", f"idstruct-{i}",
             f"s=convertCharsToStrings(struct('f',{q(a)},'n',1));"
             f"y=class(s.f);", "char")
    elif kind == 4:
        case("E01", f"idcellchars-{i}",
             f"c=convertStringsToChars({{{dq(a)},1}});"
             f"y=class(c{{1}});", "string")
    elif kind == 5:
        case("E01", f"idstructchars-{i}",
             f"s=convertStringsToChars(struct('f',{dq(a)}));"
             f"y=class(s.f);", "string")
    else:
        case("E01", f"idtablechars-{i}",
             f"t=convertStringsToChars(table([{dq(a)};{dq(b)}]));"
             f"y=class(t.Var1);", "string")

# ---- E02 convertContainedStringsToChars (recursive owner) ----
for i in range(36):
    kind = i % 6
    a, b = word(), word()
    if kind == 0:
        case("E02", f"containedcell-{i}",
             f"c=convertContainedStringsToChars({{{dq(a)},1}});"
             f"y=c{{1}};", a)
    elif kind == 1:
        case("E02", f"containednested-{i}",
             f"c=convertContainedStringsToChars({{{{{dq(a)}}},1}});"
             f"y=c{{1}}{{1}};", a)
    elif kind == 2:
        case("E02", f"containedstruct-{i}",
             f"s=convertContainedStringsToChars(struct('f',{dq(a)}));"
             f"y=s.f;", a)
    elif kind == 3:
        case("E02", f"containedstructarr-{i}",
             f"s=convertContainedStringsToChars("
             f"struct('f',{{{dq(a)},{dq(b)}}}));y=s(2).f;", b)
    elif kind == 4:
        case("E02", f"containedcellarr-{i}",
             f"c=convertContainedStringsToChars("
             f"{{{str_arr([a, b])},1}});y=c{{1}}{{2}};", b)
    else:
        case("E02", f"containedtable-{i}",
             f"t=convertContainedStringsToChars("
             f"table([{dq(a)};{dq(b)}]));y=class(t.Var1);", "string")

# ---- E03 documented converting forms ----
for i in range(36):
    kind = i % 6
    a, b = word(), word()
    if kind == 0:
        case("E03", f"charsvec-{i}",
             f"y=convertCharsToStrings({q(a)});", S([a]))
    elif kind == 1:
        case("E03", f"cellstrrow-{i}",
             f"y=convertCharsToStrings({cell_lit([a, b])});",
             S([a, b]))
    elif kind == 2:
        case("E03", f"cellstrcol-{i}",
             f"y=convertCharsToStrings({{{q(a)};{q(b)}}});",
             SCOL([a, b]))
    elif kind == 3:
        case("E03", f"strscalar-{i}",
             f"y=convertStringsToChars({dq(a)});", a)
    elif kind == 4:
        case("E03", f"strarr-{i}",
             f"y=convertStringsToChars({str_arr([a, b])});",
             CELLR([a, b]))
    else:
        if i % 12 < 6:
            case("E03", f"multiargchars-{i}",
                 f"[u,v]=convertCharsToStrings({q(a)},1);y=u;",
                 S([a]))
        else:
            case("E03", f"multiargstr-{i}",
                 f"[u,v]=convertStringsToChars({dq(a)},1);y=v;",
                 NUMR([1.0]))

# ---- N01 convertCharsToStrings multirow char collapse ----
for i in range(24):
    kind = i % 4
    a = "".join(chr(97 + int(rng.integers(0, 26))) for _ in range(4))
    b = "".join(chr(97 + int(rng.integers(0, 26))) for _ in range(4))
    lit = f"[{q(a)};{q(b)}]"
    if kind == 0:
        case("N01", f"multirowval-{i}",
             f"y=convertCharsToStrings({lit});", SCOL([a, b]))
    elif kind == 1:
        case("N01", f"multirowsize-{i}",
             f"y=size(convertCharsToStrings({lit}));",
             NUMR([2.0, 1.0]))
    elif kind == 2:
        case("N01", f"multirowsecond-{i}",
             f"s=convertCharsToStrings({lit});y=s(2);", S([b]))
    else:
        case("N01", f"multirowcharfn-{i}",
             f"y=convertCharsToStrings(char({q(a)},{q(b)}));",
             SCOL([a, b]))

print("extension cases=%d mismatches=%d" % (CASES, len(MISMATCHES)))
print("extension green:", dict(sorted(GREEN.items())),
      "total", sum(GREEN.values()))
for cls in sorted(BY_CLS):
    print("extension", cls, BY_CLS[cls])
seen = set()
for cls, label, src, got, want in MISMATCHES:
    if cls not in seen:
        seen.add(cls)
        print(f"first {cls}: {src} got={got} want={want}")

# ---- minimal repros: D17 subclasses + N01 (catalogue) ----
print("minimal repros (got vs documented want):")
for src, want in [
        ("y=reverse(['ab';'cd']);", "char rows ba/dc"),
        ("y=upper(['ab';'cd']);", "char rows AB/CD"),
        ("y=lower(['AB';'CD']);", "char rows ab/cd"),
        ("y=strtrim([' a';' b']);", "char rows a/b"),
        ("y=deblank(['a ';'b ']);", "char rows a/b"),
        ("y=sprintf('%s|',['ab';'cd']);", "'ab|cd|'"),
        ("y=strlength(['ab';'cd']);", "[2;2] (oracle per fuzz1320)"),
        ("y=convertCharsToStrings(['ab';'cd']);", '["ab";"cd"]')]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")

corrected = sum(after.values()) - after.get("D05", 0)
print("corrected pinned defects (D05 oracle error removed):",
      corrected, "largest remaining class D17", after.get("D17", 0))
