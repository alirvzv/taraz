#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1344 differential fuzzer: pattern composition D01 (Lane 4).

Next defect family after D17/N01 (step 1338): the largest remaining
pinned classes are 40 each (D01, D04, D08, D10); D01 is first in
catalogue order and continues the pattern family closed in steps
1326 (D02 constructors) and 1332 (D03 pattern boundaries).  This
script re-runs fuzz/fuzz1320.py verbatim (seed 13201320, 1,959
cases) for the before/after cluster counts, then fuzzes D01 deep
against documented MathWorks semantics (pattern reference page,
crawled 2026-12-31: https://ch.mathworks.com/help/matlab/ref/pattern.html
and .../digitboundary.html; no live MATLAB or Octave pattern object
exists on this machine, Octave has no pattern class at all):

  - Patterns compose with literal text and other patterns using
    +, | and ~; documented example pat = "R" + digitsPattern(4)
    + ("a"|"b"), and text-only alternation tld = "com"|"org"|...
    and erase(txt, ","|"]"|"[").
  - Boundary constructors digitBoundary, letterBoundary,
    whitespaceBoundary, alphanumericBoundary exist alongside the
    already-present textBoundary/lineBoundary, take an optional
    'start'/'end'/'either' type, and can be negated with ~;
    documented example replace("123 abc .?!", ~digitBoundary, "|")
    gives "1|2|3 |a|b|c| |.|?|!|".
  - namedPattern, possessivePattern, asFewOfPattern exist
    (maskedPattern was already pinned as P01 in step 1326 and is
    not recounted here).
  - pat = pattern(txt) creates a literal-text pattern.

Oracle discipline after the D05 lesson (step 1338): only documented
forms are pinned as defects.  Char-literal + pattern (documented
examples use string literals), alternation order when a shorter
alternative also matches, ~ on a non-boundary pattern, pattern
arrays, and digitsPattern+digitsPattern greedy splitting are
oracle-uncertain O02, counted separately and NOT defects.

No code outside fuzz/ is touched and nothing is fixed: composition
dies in the struct-operator path of mr.py (Lane 1 owns it) and the
missing constructors belong with the pattern owner.  This run
catalogues minimal repros per subclass for the coordinator.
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

BEFORE = {"D01": 40, "D04": 40, "D06": 36, "D07": 36, "D08": 40,
          "D09": 36, "D10": 40, "D11": 36, "D12": 36, "D13": 36,
          "D14": 36, "D17": 42, "D18": 36, "D19": 24}
after = {cls: _f.BY_CLS.get(cls, 0) for cls in BEFORE}
print("primary rerun fuzz1320: cases=%d elements=%d mismatches=%d"
      % (_f.CASES, _f.ELEMENTS, len(_f.MISMATCHES)))
print("green:", dict(sorted(_f.GREEN.items())),
      "total", sum(_f.GREEN.values()))
for cls in sorted(BEFORE):
    print(cls, "before", BEFORE[cls], "after", after[cls])
print("corrected pinned (D05 oracle error removed in 1338):",
      sum(BEFORE.values()), "O01 oracle-uncertain",
      _f.BY_CLS.get("O01", 0))
lab = Counter(label.rsplit("-", 1)[0]
              for c, label, *_ in _f.MISMATCHES if c == "D01")
print("D01 label split", dict(sorted(lab.items())),
      "total", sum(lab.values()))

# ---- extension ----
norm, q, dq = _f.norm, _f.q, _f.dq
S, SCOL, CELLR, CELLC, NUMR = _f.S, _f.SCOL, _f.CELLR, _f.CELLC, _f.NUMR
same = _f.same

SEED = 13441344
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


# ---- E01 adjacent single-pattern surface (must stay green) ----
for i in range(48):
    kind = i % 8
    a, b = word(), word()
    n = int(rng.integers(10, 100))
    if kind == 0:
        case("E01", f"singleclass-{i}", "y=class(lettersPattern);",
             "pattern")
    elif kind == 1:
        case("E01", f"singleisa-{i}",
             "y=isa(digitsPattern,'pattern');", NUMR([1.0]))
    elif kind == 2:
        case("E01", f"singleextract-{i}",
             f"y=extract({q(a + str(n) + b)},digitsPattern);",
             CELLC([str(n)]))
    elif kind == 3:
        case("E01", f"singleerase-{i}",
             f"y=erase({q(a + str(n))},digitsPattern);", a)
    elif kind == 4:
        case("E01", f"singlecount-{i}",
             f"y=count({q(a + str(n) + ' ' + b)},lettersPattern);",
             NUMR([2.0]))
    elif kind == 5:
        case("E01", f"singleoptional-{i}",
             "y=matches('',optionalPattern(digitsPattern));",
             NUMR([1.0]))
    elif kind == 6:
        case("E01", f"singlecaseins-{i}",
             f"y=matches({q(a.upper())},"
             f"caseInsensitivePattern({dq(a)}));", NUMR([1.0]))
    else:
        case("E01", f"singleboundary-{i}",
             "y=class(textBoundary('start'));", "pattern")

# ---- X01 concat pat+pat in consumers beyond fuzz1320 ----
for i in range(48):
    kind = i % 8
    a, b = word(), word()
    n = int(rng.integers(10, 100))
    s = f"{a}{n} {b}{n}"
    pat = "lettersPattern+digitsPattern"
    if kind == 0:
        case("X01", f"concatclass-{i}", f"y=class({pat});", "pattern")
    elif kind == 1:
        case("X01", f"concatisa-{i}", f"y=isa({pat},'pattern');",
             NUMR([1.0]))
    elif kind == 2:
        case("X01", f"concatstarts-{i}",
             f"y=startsWith({q(s)},{pat});", NUMR([1.0]))
    elif kind == 3:
        case("X01", f"concatends-{i}",
             f"y=endsWith({q(s)},{pat});", NUMR([1.0]))
    elif kind == 4:
        case("X01", f"concaterase-{i}",
             f"y=erase({q(s)},{pat});", " ")
    elif kind == 5:
        case("X01", f"concatreplace-{i}",
             f"y=replace({q(s)},{pat},'#');", "# #")
    elif kind == 6:
        case("X01", f"concatvar-{i}",
             f"p={pat};y=extract({q(s)},p);",
             CELLC([f"{a}{n}", f"{b}{n}"]))
    else:
        case("X01", f"concatboundary-{i}",
             f"y=extractBefore({q('x' + a + str(n))},{pat});", "x")

# ---- X02 literal text + pattern / pattern + literal text ----
for i in range(36):
    kind = i % 6
    a = word()
    n = int(rng.integers(1000, 10000))
    if kind == 0:
        case("X02", f"textpat-{i}",
             f"y=extract({q('R' + str(n) + 'b')},"
             f"\"R\"+digitsPattern(4)+(\"a\"|\"b\"));",
             CELLC([f"R{n}b"]))
    elif kind == 1:
        case("X02", f"textpatclass-{i}",
             "y=class(\"x\"+digitsPattern);", "pattern")
    elif kind == 2:
        case("X02", f"pattext-{i}",
             f"y=extract({q(str(n) + 'x ' + str(n) + 'y')},"
             f"digitsPattern+\"x\");", CELLC([f"{n}x"]))
    elif kind == 3:
        case("X02", f"textpatmatches-{i}",
             f"y=matches({q(a + '-' + str(n))},"
             f"lettersPattern+\"-\"+digitsPattern);", NUMR([1.0]))
    elif kind == 4:
        case("X02", f"textpatcount-{i}",
             f"y=count({q(a + str(n) + ' ' + a + str(n))},"
             f"{dq(a)}+digitsPattern);", NUMR([2.0]))
    else:
        case("X02", f"textpatstr-{i}",
             f"y=extract({dq('R' + str(n) + 'a')},"
             f"\"R\"+digitsPattern(4)+\"a\");", SCOL([f"R{n}a"]))

# ---- X03 alternation: pat|pat, text|text, mixed, precedence ----
for i in range(48):
    kind = i % 8
    a, b = word(), word()
    n = int(rng.integers(10, 100))
    if kind == 0:
        case("X03", f"altclass-{i}",
             "y=class(digitsPattern|lettersPattern);", "pattern")
    elif kind == 1:
        case("X03", f"alttext-{i}",
             "y=extract('cat dog bird',\"cat\"|\"dog\");",
             CELLC(["cat", "dog"]))
    elif kind == 2:
        case("X03", f"alttextclass-{i}",
             "y=class(\"com\"|\"org\"|\"net\");", "pattern")
    elif kind == 3:
        case("X03", f"alttextpat-{i}",
             f"y=extract({q(a + ' ' + str(n))},"
             f"{dq(a)}|digitsPattern);", CELLC([a, str(n)]))
    elif kind == 4:
        case("X03", f"altpattext-{i}",
             f"y=count({q(str(n) + ' ' + a)},"
             f"digitsPattern|{dq(a)});", NUMR([2.0]))
    elif kind == 5:
        case("X03", f"alterase-{i}",
             "y=erase('[1,2]',\",\"|\"]\"|\"[\");", "12")
    elif kind == 6:
        case("X03", f"altprec-{i}",
             f"y=extract({q(a + str(n) + ' ' + b)},"
             f"lettersPattern+digitsPattern|lettersPattern);",
             CELLC([f"{a}{n}", b]))
    else:
        case("X03", f"altendswith-{i}",
             f"y=endsWith({q(str(n) + a)},"
             f"digitsPattern|lettersPattern);", NUMR([1.0]))

# ---- X04 wrappers over a composed pattern ----
for i in range(36):
    kind = i % 6
    a, b = word(), word()
    n = int(rng.integers(10, 100))
    if kind == 0:
        case("X04", f"wrapasmany-{i}",
             f"y=extract({q(a + str(n))},"
             f"asManyOfPattern(lettersPattern|digitsPattern));",
             CELLC([f"{a}{n}"]))
    elif kind == 1:
        case("X04", f"wrapoptional-{i}",
             f"y=matches({q(str(n))},"
             f"optionalPattern(lettersPattern)+digitsPattern);",
             NUMR([1.0]))
    elif kind == 2:
        case("X04", f"wrapcaseins-{i}",
             "y=extract('Dad divided',"
             "caseInsensitivePattern(\"d\"+lettersPattern+\"d\"));",
             CELLC(["Dad", "divided"]))
    elif kind == 3:
        case("X04", f"wrapcasesens-{i}",
             f"y=matches({q(a + str(n))},"
             f"caseSensitivePattern(lettersPattern+digitsPattern));",
             NUMR([1.0]))
    elif kind == 4:
        case("X04", f"wraplookahead-{i}",
             f"y=contains({q(a + str(n))},"
             f"lookAheadBoundary(lettersPattern+digitsPattern));",
             NUMR([1.0]))
    else:
        case("X04", f"wrapinsert-{i}",
             f"y=insertBefore({q(a + str(n))},"
             f"lettersPattern+digitsPattern,'X');",
             f"X{a}{n}")

# ---- N02 missing boundary constructors ----
BOUNDARIES = [
    ("digitBoundary", "a1", "a|1|"),
    ("letterBoundary", "a1", "|a|1"),
    ("whitespaceBoundary", "a b", "a| |b"),
    ("alphanumericBoundary", "a1 !", "|a1| !"),
]
for i in range(36):
    ctor, txt, replaced = BOUNDARIES[i % 4]
    kind = (i // 4) % 3
    if kind == 0:
        case("N02", f"boundaryclass-{i}", f"y=class({ctor});",
             "pattern")
    elif kind == 1:
        case("N02", f"boundaryreplace-{i}",
             f"y=replace({q(txt)},{ctor},'|');", replaced)
    else:
        case("N02", f"boundarytype-{i}",
             f"y=class({ctor}('start'));", "pattern")

# ---- N03 ~ negation of boundary patterns ----
for i in range(24):
    kind = i % 4
    if kind == 0:
        case("N03", f"negdigit-{i}",
             "y=replace('123 abc .?!',~digitBoundary,'|');",
             "1|2|3 |a|b|c| |.|?|!|")
    elif kind == 1:
        case("N03", f"negtextclass-{i}",
             "y=class(~textBoundary('start'));", "pattern")
    elif kind == 2:
        case("N03", f"neglineclass-{i}",
             "y=class(~lineBoundary);", "pattern")
    else:
        case("N03", f"neglettercontains-{i}",
             "y=contains('ab',~letterBoundary);", NUMR([1.0]))

# ---- N04 missing named/possessive/asFew constructors ----
for i in range(24):
    kind = i % 6
    a = word()
    n = int(rng.integers(100, 1000))
    if kind == 0:
        case("N04", f"namedclass-{i}",
             "y=class(namedPattern(digitsPattern,'num'));",
             "pattern")
    elif kind == 1:
        case("N04", f"namedextract-{i}",
             f"y=extract({q(a + str(n))},"
             f"namedPattern(digitsPattern,'num'));",
             CELLC([str(n)]))
    elif kind == 2:
        case("N04", f"possessiveclass-{i}",
             "y=class(possessivePattern(digitsPattern));",
             "pattern")
    elif kind == 3:
        case("N04", f"possessiveextract-{i}",
             f"y=extract({q(a + str(n) + a)},"
             f"possessivePattern(digitsPattern));",
             CELLC([str(n)]))
    elif kind == 4:
        case("N04", f"asfewclass-{i}",
             "y=class(asFewOfPattern(digitsPattern));", "pattern")
    else:
        case("N04", f"asfewmatches-{i}",
             "y=matches('7',asFewOfPattern(digitsPattern));",
             NUMR([1.0]))

# ---- N05 pattern(txt) literal constructor ----
for i in range(18):
    kind = i % 3
    a = word()
    if kind == 0:
        case("N05", f"patterntxtclass-{i}",
             f"y=class(pattern({q(a)}));", "pattern")
    elif kind == 1:
        case("N05", f"patterntxtextract-{i}",
             f"y=extract({q(a + ' ' + a)},pattern({q(a)}));",
             CELLC([a, a]))
    else:
        case("N05", f"patterntxtmatches-{i}",
             f"y=matches({q(a)},pattern({dq(a)}));", NUMR([1.0]))

# ---- O02 oracle-uncertain (NOT defects) ----
for i in range(24):
    kind = i % 6
    a = word()
    n = int(rng.integers(10, 100))
    if kind == 0:  # char literal + pattern (docs show string literal)
        case("O02", f"charlitpat-{i}",
             f"y=extract({q('x' + str(n))},'x'+digitsPattern);",
             CELLC([f"x{n}"]))
    elif kind == 1:  # alternation order: shorter alternative first
        case("O02", f"altorder-{i}",
             f"y=extract({q(a + str(n))},"
             f"lettersPattern|lettersPattern+digitsPattern);",
             CELLC([a]))
    elif kind == 2:  # ~ on non-boundary pattern
        case("O02", f"negnonboundary-{i}",
             "y=class(~lettersPattern);", "pattern")
    elif kind == 3:  # pattern array
        case("O02", f"patternarray-{i}",
             "y=class([lettersPattern digitsPattern]);", "pattern")
    elif kind == 4:  # greedy split of digits+digits
        case("O02", f"digitsdigits-{i}",
             f"y=extract({q(str(n))},digitsPattern+digitsPattern);",
             CELLC([str(n)]))
    else:  # composed pattern display via disp capture is unasserted;
        # class of text|text|text triple is documented, kept here as
        # a control that should agree with X03 if X03 ever closes
        case("O02", f"tripletextalt-{i}",
             "y=count('a,b;c',\",\"|\";\"|\".\");", NUMR([2.0]))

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
        ("y=extract('a1 b22',lettersPattern+digitsPattern);",
         "{'a1';'b22'}"),
        ("y=count('a1 b2',digitsPattern|lettersPattern);", "4"),
        ("y=extract('R2020b',\"R\"+digitsPattern(4)+(\"a\"|\"b\"));",
         "{'R2020b'}"),
        ("y=extract('cat dog',\"cat\"|\"dog\");", "{'cat';'dog'}"),
        ("y=class(digitBoundary);", "'pattern'"),
        ("y=replace('123 abc .?!',~digitBoundary,'|');",
         "'1|2|3 |a|b|c| |.|?|!|'"),
        ("y=class(namedPattern(digitsPattern,'num'));", "'pattern'"),
        ("y=class(pattern('abc'));", "'pattern'")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
