#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1353 differential fuzzer: extractBetween D04 deep (Lane 4).

Largest remaining pinned classes after step 1347 closed D01 are
40 each (D04, D08, D10); D04 is first in catalogue order.  This
script re-runs fuzz/fuzz1320.py verbatim (seed 13201320, 1,959
cases) for the before/after cluster counts, then fuzzes D04 deep
against documented MathWorks semantics (extractBetween reference
page, crawled 2026-12-31:
https://au.mathworks.com/help/matlab/ref/string.extractbetween.html;
no live MATLAB on this machine, Octave has no string class):

  - newStr is a string array if str is a string array, otherwise
    a cell array of character vectors; the documented char-vector
    example returns a 1x1 cell {'peppers'}, not a plain char.
  - Multiple matches in one text expand in the first dimension
    (the tall-array note says first-dimension expansion is the
    unsupported case there; the official MathWorks web-scraping
    blog builds a list with extractBetween over repeated tags).
    extractBefore, by contrast, documents first occurrence only.
  - Numeric positions are inclusive by default; 'Boundaries'
    forces inclusive/exclusive for either form; per-element
    start/end arrays (string, cell, numeric) are documented.

Oracle discipline after the D05 lesson (step 1338): only documented
forms are pinned.  Multi-match expansion inside a string-array or
cellstr element, no-match output shape, nested delimiters, and
overlapping same-delimiter scanning are oracle-uncertain O03,
counted separately and NOT defects.  The wildcardPattern composed
boundary example from the docs ("<"+wildcardPattern+">") is the
already-pinned D18 root and is not recounted here.

Probe finding this run: pattern boundaries already return every
match (alternation boundary gives a 2x1 cell); only the literal
text boundary path stops at the first match, and the char-vector
path returns plain char instead of the documented cell.  The new
single-match char type defect is catalogued as N06 (continuing
N02-N05 from step 1344); X01-X03 deepen D04 itself and must not
be added to the pinned count.  No code outside fuzz/ is touched.
"""
import contextlib
import importlib.util
import io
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

BEFORE = {"D04": 40, "D05": 42, "D06": 36, "D07": 36, "D08": 40,
          "D09": 36, "D10": 40, "D11": 36, "D12": 36, "D13": 36,
          "D14": 36, "D17": 8, "D18": 36, "D19": 24}
after = {cls: _f.BY_CLS.get(cls, 0) for cls in BEFORE}
print("primary rerun fuzz1320: cases=%d elements=%d mismatches=%d"
      % (_f.CASES, _f.ELEMENTS, len(_f.MISMATCHES)))
print("green:", dict(sorted(_f.GREEN.items())),
      "total", sum(_f.GREEN.values()))
for cls in sorted(BEFORE):
    print(cls, "before", BEFORE[cls], "after", after[cls])
print("corrected pinned (D05 oracle error and O01 excluded):",
      sum(BEFORE.values()) - BEFORE["D05"], "O01 oracle-uncertain",
      _f.BY_CLS.get("O01", 0))

# ---- extension ----
norm, q, dq = _f.norm, _f.q, _f.dq
S, SCOL, CELLR, CELLC, NUMR = _f.S, _f.SCOL, _f.CELLR, _f.CELLC, _f.NUMR
same = _f.same

SEED = 13531353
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


# ---- E01 adjacent extractBetween surface (must stay green) ----
for i in range(48):
    kind = i % 8
    a, b, c = word(), word(), word()
    if kind == 0:  # string scalar, single match
        case("E01", f"strsingle-{i}",
             f"y=extractBetween({dq(a + '[' + b + ']' + c)},"
             f"\"[\",\"]\");", S([b]))
    elif kind == 1:  # string array, one match per element
        case("E01", f"strarr-{i}",
             f"y=extractBetween([{dq(a + '[' + b + ']')};"
             f"{dq(c + '[' + a + ']')}],\"[\",\"]\");",
             SCOL([b, a]))
    elif kind == 2:  # cellstr, one match per element
        case("E01", f"cellstr-{i}",
             f"y=extractBetween({{{q(a + '[' + b + ']')},"
             f"{q(c + '[' + a + ']')}}},'[',']');",
             CELLR([b, a]))
    elif kind == 3:  # numeric positions, scalar and per-element
        if (i // 8) % 2 == 0:
            case("E01", f"numpos-{i}",
                 f"y=extractBetween({dq('x' + a + 'y')},2,"
                 f"{len(a) + 1});", S([a]))
        else:
            case("E01", f"numposarr-{i}",
                 "y=extractBetween([\"Edgar Allen Poe\";"
                 "\"Louisa May Alcott\"],[7;8],[11;10]);",
                 SCOL(["Allen", "May"]))
    elif kind == 4:  # Boundaries inclusive/exclusive, string form
        if (i // 8) % 2 == 0:
            case("E01", f"boundincl-{i}",
                 f"y=extractBetween({dq(a + '[' + b + ']' + c)},"
                 f"\"[\",\"]\",'Boundaries','inclusive');",
                 S(["[" + b + "]"]))
        else:
            case("E01", f"boundexclnum-{i}",
                 f"y=extractBetween({dq('x' + a + 'y')},1,"
                 f"{len(a) + 2},'Boundaries','exclusive');", S([a]))
    elif kind == 5:  # pattern boundaries: every match already
        case("E01", f"patmulti-{i}",
             f"y=extractBetween({q(a + '[' + b + ']' + c + '<' + a + '>')},"
             f"\"[\"|\"<\",\"]\"|\">\");", CELLC([b, a]))
    elif kind == 6:  # erase/replaceBetween: every match already
        if (i // 8) % 2 == 0:
            case("E01", f"erasemulti-{i}",
                 f"y=eraseBetween({q(a + '[' + b + ']' + c + '[' + a + ']')},"
                 f"'[',']');", a + "[]" + c + "[]")
        else:
            case("E01", f"replacemulti-{i}",
                 f"y=replaceBetween({dq(a + '[' + b + ']' + c + '[' + a + ']')},"
                 f"\"[\",\"]\",\"X\");", S([a + "[X]" + c + "[X]"]))
    else:  # per-element boundary arrays; extractBefore first only
        if (i // 8) % 2 == 0:
            case("E01", f"boundarr-{i}",
                 f"y=extractBetween([{dq(a + '[' + b + ']' + c)};"
                 f"{dq(c + '<' + a + '>' + b)}],"
                 f"[{dq(a)};{dq(c)}],[{dq(c)};{dq(b)}]);",
                 SCOL(["[" + b + "]", "<" + a + ">"]))
        else:
            case("E01", f"beforefirst-{i}",
                 f"y=extractBefore({q(a + ']' + b + ']' + c)},']');",
                 a)

# ---- X01 D04 deep: multi-match, char vector, literal boundaries ----
for i in range(48):
    kind = i % 8
    a, b, c, d = word(), word(), word(), word()
    if kind == 0:
        case("X01", f"charmulti2-{i}",
             f"y=extractBetween({q(a + '[' + b + ']' + c + '[' + d + ']' + a)},"
             f"'[',']');", CELLC([b, d]))
    elif kind == 1:
        case("X01", f"charmulti3-{i}",
             f"y=extractBetween({q('<' + a + '>x<' + b + '>y<' + c + '>')},"
             f"'<','>');", CELLC([a, b, c]))
    elif kind == 2:
        case("X01", f"charmultiincl-{i}",
             f"y=extractBetween({q(a + '[' + b + ']' + c + '[' + d + ']')},"
             f"'[',']','Boundaries','inclusive');",
             CELLC(["[" + b + "]", "[" + d + "]"]))
    elif kind == 3:
        case("X01", f"charmultiexcl-{i}",
             f"y=extractBetween({q(a + '(' + b + ')' + c + '(' + d + ')')},"
             f"'(',')','Boundaries','exclusive');", CELLC([b, d]))
    elif kind == 4:  # same start/end delimiter, disjoint pairs
        case("X01", f"charsamedelim-{i}",
             f"y=extractBetween({q(a + '--' + b + '--' + c + '--' + d + '--' + a)},"
             f"'--','--');", CELLC([b, d]))
    elif kind == 5:  # empty content between delimiters, twice
        case("X01", f"charempty-{i}",
             f"y=extractBetween({q(a + '[]' + b + '[]' + c)},'[',']');",
             CELLC(["", ""]))
    elif kind == 6:  # multi-character delimiters
        case("X01", f"charmultichar-{i}",
             f"y=extractBetween({q(a + '<<' + b + '>>' + c + '<<' + d + '>>')},"
             f"'<<','>>');", CELLC([b, d]))
    else:
        case("X01", f"charmulticlass-{i}",
             f"y=class(extractBetween({q(a + '[' + b + ']' + c + '[' + d + ']')},"
             f"'[',']'));", "cell")

# ---- X02 D04 deep: multi-match, string scalar ----
for i in range(36):
    kind = i % 6
    a, b, c, d = word(), word(), word(), word()
    s = a + "[" + b + "]" + c + "[" + d + "]" + a
    if kind == 0:
        case("X02", f"strmulti2-{i}",
             f"y=extractBetween({dq(s)},\"[\",\"]\");", SCOL([b, d]))
    elif kind == 1:
        case("X02", f"strmulti3-{i}",
             f"y=extractBetween({dq('<' + a + '>x<' + b + '>y<' + c + '>')},"
             f"\"<\",\">\");", SCOL([a, b, c]))
    elif kind == 2:
        case("X02", f"strmultiincl-{i}",
             f"y=extractBetween({dq(s)},\"[\",\"]\","
             f"'Boundaries','inclusive');",
             SCOL(["[" + b + "]", "[" + d + "]"]))
    elif kind == 3:
        case("X02", f"strmultisize-{i}",
             f"y=size(extractBetween({dq(s)},\"[\",\"]\"));",
             NUMR([2.0, 1.0]))
    elif kind == 4:
        case("X02", f"strsamedelim-{i}",
             f"y=extractBetween({dq(a + '--' + b + '--' + c + '--' + d + '--' + a)},"
             f"\"--\",\"--\");", SCOL([b, d]))
    else:
        case("X02", f"strempty-{i}",
             f"y=extractBetween({dq(a + '[]' + b + '[]' + c)},"
             f"\"[\",\"]\");", SCOL(["", ""]))

# ---- X03 D04 deep: content/delimiter shapes, both text kinds ----
for i in range(36):
    kind = i % 6
    a, b, c = word(), word(), word()
    n1, n2 = int(rng.integers(10, 100)), int(rng.integers(10, 100))
    if kind == 0:  # matches flush with string start and end
        case("X03", f"flush-{i}",
             f"y=extractBetween({q('[' + a + '][' + b + ']')},'[',']');",
             CELLC([a, b]))
    elif kind == 1:  # adjacent matches, empty then filled
        case("X03", f"adjacent-{i}",
             f"y=extractBetween({dq('[][' + a + ']')},\"[\",\"]\");",
             SCOL(["", a]))
    elif kind == 2:  # numeric content
        case("X03", f"numcontent-{i}",
             f"y=extractBetween({q(a + '[' + str(n1) + ']' + b + '[' + str(n2) + ']')},"
             f"'[',']');", CELLC([str(n1), str(n2)]))
    elif kind == 3:  # spaces inside content
        case("X03", f"spacecontent-{i}",
             f"y=extractBetween({dq('[' + a + ' ' + b + '][' + c + ' ' + a + ']')},"
             f"\"[\",\"]\");", SCOL([a + " " + b, c + " " + a]))
    elif kind == 4:  # word delimiters
        case("X03", f"worddelim-{i}",
             f"y=extractBetween({q('BEGIN ' + a + ' END BEGIN ' + b + ' END')},"
             f"'BEGIN ',' END');", CELLC([a, b]))
    else:  # four matches
        case("X03", f"four-{i}",
             f"y=extractBetween({dq('[' + a + '][' + b + '][' + c + '][' + a + ']')},"
             f"\"[\",\"]\");", SCOL([a, b, c, a]))

# ---- N06 new: single-match char vector must return 1x1 cell ----
for i in range(36):
    kind = i % 6
    a, b, c = word(), word(), word()
    if kind == 0:
        case("N06", f"charsingle-{i}",
             f"y=extractBetween({q(a + '[' + b + ']' + c)},'[',']');",
             CELLC([b]))
    elif kind == 1:  # numeric positions, char form (documented cell)
        case("N06", f"charnumpos-{i}",
             f"y=extractBetween({q('x' + a + 'y')},2,{len(a) + 1});",
             CELLC([a]))
    elif kind == 2:
        case("N06", f"charincl-{i}",
             f"y=extractBetween({q(a + '[' + b + ']' + c)},'[',']',"
             f"'Boundaries','inclusive');", CELLC(["[" + b + "]"]))
    elif kind == 3:
        case("N06", f"charclass-{i}",
             f"y=class(extractBetween({q(a + '[' + b + ']' + c)},"
             f"'[',']'));", "cell")
    elif kind == 4:
        case("N06", f"charexclnum-{i}",
             f"y=extractBetween({q('x' + a + 'y')},1,{len(a) + 2},"
             f"'Boundaries','exclusive');", CELLC([a]))
    else:  # documented example shape: 'mushrooms, peppers, and onions'
        case("N06", f"chardoc-{i}",
             f"y=extractBetween({q(a + ', ' + b + ', and ' + c)},"
             f"{q(a + ', ')},', and');", CELLC([b]))

# ---- O03 oracle-uncertain (NOT defects) ----
for i in range(24):
    kind = i % 6
    a, b, c, d = word(), word(), word(), word()
    if kind == 0:  # multi-match inside string-array elements: shape?
        case("O03", f"strarrmulti-{i}",
             f"y=extractBetween([{dq(a + '[' + b + '][' + c + ']')};"
             f"{dq(d + '[' + a + '][' + b + ']')}],\"[\",\"]\");",
             SCOL([b, c, a, b]))
    elif kind == 1:  # multi-match inside cellstr elements: shape?
        case("O03", f"cellmulti-{i}",
             f"y=extractBetween({{{q(a + '[' + b + '][' + c + ']')},"
             f"{q(d + '[' + a + '][' + b + ']')}}},'[',']');",
             CELLR([b, a]))
    elif kind == 2:  # no match, string scalar: empty array or ""?
        case("O03", f"nomatchstr-{i}",
             f"y=extractBetween({dq(a + b)},\"[\",\"]\");", SCOL([]))
    elif kind == 3:  # no match, char vector: empty cell or {''}?
        case("O03", f"nomatchchar-{i}",
             f"y=extractBetween({q(a + b)},'[',']');", CELLC([]))
    elif kind == 4:  # nested delimiters: first end closes?
        case("O03", f"nested-{i}",
             f"y=extractBetween({q(a + '[' + b + '[' + c + ']' + d + ']' + a)},"
             f"'[',']');", CELLC([b + "[" + c]))
    else:  # overlapping same-delimiter scan: _12_34_ pairs?
        case("O03", f"overlap-{i}",
             f"y=extractBetween({q('_' + a + '_' + b + '_')},'_','_');",
             CELLC([a, b]))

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
        ("y=extractBetween('a[x]b[y]c','[',']');", "{'x';'y'}"),
        ("y=extractBetween(\"a[x]b[y]c\",\"[\",\"]\");",
         "[\"x\";\"y\"]"),
        ("y=extractBetween('a[x]b','[',']');", "{'x'} 1x1 cell"),
        ("y=extractBetween('mushrooms, peppers, and onions',12,18);",
         "{'peppers'} 1x1 cell"),
        ("y=extractBetween('a[x]b[y]c',\"[\"|\"<\",\"]\"|\">\");",
         "{'x';'y'} (pattern path, already correct)")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
