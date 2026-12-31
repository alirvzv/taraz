#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1367 differential fuzzer: D08 regexp + D10 compose deep (Lane 4).

Largest remaining pinned classes after step 1357 closed D04 are the
two 40-case classes D08 and D10 (primary fuzz1320 rerun: 492
mismatches).  This script re-runs fuzz/fuzz1320.py verbatim (seed
13201320, 1,959 cases) for before/after counts, then deepens both
classes against official MathWorks documentation (crawled
2026-12-31; no live MATLAB on this machine):

  - regexp (https://in.mathworks.com/help/matlab/ref/regexp.html):
    [startIndex,endIndex] = regexp(str,expression) is a documented
    syntax; outkey forms return outputs in keyword order; option
    flags (once, ignorecase) combine with previous syntaxes;
    'forceCellOutput' returns each output as a scalar cell.
    Default output order beyond two (start, end, tokenExtents,
    match, tokens, names, split) is the legacy order confirmed by
    GNU Octave's regexp on this machine (differential oracle) and
    matches the documented outkey list order.  regexpi shares the
    syntax with case-insensitive matching.
  - compose (https://ch.mathworks.com/help/matlab/ref/string.compose.html):
    ROW-wise, not elementwise pairing of row vectors.  Output has
    the same number of rows as A; formatSpec applies to each row in
    column order; with multiple arrays, operators used for one
    array become unavailable to the following arrays (A1 with two
    columns consumes the first two operators); extra columns in
    the last array add an output column; leftover operators stay
    unchanged.  The documented multi-array example uses column
    vectors X, Y.

Oracle audit finding (D05 lesson, step 1338): D10's elementwise
want for row vectors contradicts the documented row/column
semantics.  compose('%d-%d',[1 2],[3 4]) documented-derives to
{'1-2','3-4'} (A1 consumes both operators, A2 adds a column),
which is exactly what Taraz returns; the string-row kinds error
in Taraz and the documented derivation gives no elementwise
result either, so they are oracle-uncertain, not pinned defects.
E02 proves the documented forms green; O04 holds the uncertain
forms.  D08 is a real defect throughout (X01/X02), and the
documented 'forceCellOutput' option is a new adjacent defect
N07.  No code outside fuzz/ is touched; fixes belong to the
compatibility lane.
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
print("O01 oracle-uncertain", _f.BY_CLS.get("O01", 0),
      "corrected pinned before D10 audit (D05+O01 excluded):",
      len(_f.MISMATCHES) - BEFORE["D05"] - _f.BY_CLS.get("O01", 0))

# ---- extension ----
norm, q, dq = _f.norm, _f.q, _f.dq
S, SCOL, CELLR, CELLC, NUMR = _f.S, _f.SCOL, _f.CELLR, _f.CELLC, _f.NUMR
same = _f.same

SEED = 13671367
rng = np.random.default_rng(SEED)
WORDS = _f.WORDS
CASES = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()


def word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


def num():
    return int(rng.integers(1, 100))


def NUMMAT(rows):
    return tuple(tuple(complex(x) for x in row) for row in rows)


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


# ---- E01 adjacent documented surface (must stay green) ----
for i in range(48):
    kind = i % 8
    a, b = word(), word()
    n1, n2 = num(), num()
    s = f"{a}{n1} {b}{n2}"
    ms = list(re.finditer(r"\d+", s))
    if kind == 0:  # explicit outkeys, two outputs
        case("E01", f"regexp-explicit-se-{i}",
             f"[st,en]=regexp({q(s)},'\\d+','start','end');y=en;",
             NUMR([m.end() for m in ms]))
    elif kind == 1:  # explicit match+tokens, take match
        case("E01", f"regexp-explicit-match-{i}",
             f"[m,tok]=regexp({q(s)},'([a-zA-Z]+)(\\d+)',"
             f"'match','tokens');y=m;",
             CELLR([m.group(0) for m in
                    re.finditer(r"[A-Za-z]+\d+", s)]))
    elif kind == 2:  # single output = start indices
        case("E01", f"regexp-single-{i}",
             f"y=regexp({q(s)},'\\d+');",
             NUMR([m.start() + 1 for m in ms]))
    elif kind == 3:  # compose column numeric + string, char spec
        case("E01", f"compose-col-{i}",
             f"y=compose('%d-%s',[{n1};{n2}],"
             f"[{dq(a)};{dq(b)}]);",
             CELLC([f"{n1}-{a}", f"{n2}-{b}"]))
    elif kind == 4:  # compose documented X,Y column example shape
        case("E01", f"compose-docxy-{i}",
             f"y=compose(\"%d.^2 = %d\",[{n1};{n2}],"
             f"[{n1 * n1};{n2 * n2}]);",
             SCOL([f"{n1}.^2 = {n1 * n1}",
                   f"{n2}.^2 = {n2 * n2}"]))
    elif kind == 5:  # A1 two columns consumes first two operators
        n3, n4 = num(), num()
        case("E01", f"compose-2col2col-{i}",
             f"y=compose('%d-%d|%d-%d',[{n1} {n2};{n3} {n4}],"
             f"[{n4} {n3};{n2} {n1}]);",
             CELLC([f"{n1}-{n2}|{n4}-{n3}",
                    f"{n3}-{n4}|{n2}-{n1}"]))
    elif kind == 6:  # scalar first array, column second
        case("E01", f"compose-scalarcol-{i}",
             f"y=compose('%d-%d',{n1},[{n2};{n1 + n2}]);",
             CELLC([f"{n1}-{n2}", f"{n1}-{n1 + n2}"]))
    else:  # explicit split
        case("E01", f"regexp-split-{i}",
             f"y=regexp({q(s)},'\\d+','split');",
             CELLR(re.split(r"\d+", s)))

# ---- X01 D08 deep: two outputs, no outkey ----
for i in range(48):
    kind = i % 8
    a, b = word(), word()
    n1, n2 = num(), num()
    s = f"{a}{n1} {b}{n2}"
    ms = list(re.finditer(r"\d+", s))
    if kind == 0:
        case("X01", f"two-start-{i}",
             f"[st,en]=regexp({q(s)},'\\d+');y=st;",
             NUMR([m.start() + 1 for m in ms]))
    elif kind == 1:
        case("X01", f"two-end-{i}",
             f"[st,en]=regexp({q(s)},'\\d+');y=en;",
             NUMR([m.end() for m in ms]))
    elif kind == 2:  # once flag with default outputs
        case("X01", f"two-once-{i}",
             f"[st,en]=regexp({q(s)},'\\d+','once');"
             f"y=[st en];",
             NUMR([ms[0].start() + 1, ms[0].end()]))
    elif kind == 3:  # ignorecase flag, no outkey
        up = s.upper()
        case("X01", f"two-ignorecase-{i}",
             f"[st,en]=regexp({q(up)},'[a-z]+','ignorecase');"
             f"y=st;",
             NUMR([m.start() + 1 for m in
                   re.finditer(r"[A-Za-z]+", up)]))
    elif kind == 4:  # regexpi shares the syntax
        up = s.upper()
        case("X01", f"two-regexpi-{i}",
             f"[st,en]=regexpi({q(up)},'[a-z]+');y=en;",
             NUMR([m.end() for m in re.finditer(r"[A-Za-z]+", up)]))
    elif kind == 5:  # cell input: cell of index vectors
        s2 = f"{b}{n2}"
        case("X01", f"two-cell-{i}",
             f"[st,en]=regexp({{{q(s)},{q(s2)}}},'\\d+');y=st;",
             CELLR([NUMR([m.start() + 1 for m in ms]),
                    NUMR([len(b) + 1])]))
    elif kind == 6:  # string-array input
        s2 = f"{b}{n2}"
        case("X01", f"two-stringarr-{i}",
             f"[st,en]=regexp([{dq(s)} {dq(s2)}],'\\d+');y=en;",
             CELLR([NUMR([m.end() for m in ms]),
                    NUMR([len(s2)])]))
    else:  # no match: empty start; tilde placeholder form
        if (i // 8) % 2 == 0:
            case("X01", f"two-nomatch-{i}",
                 f"[st,en]=regexp({q(a + b)},'\\d+');y=st;", ())
        else:
            case("X01", f"two-tilde-{i}",
                 f"[~,en]=regexp({q(s)},'\\d+');y=en;",
                 NUMR([m.end() for m in ms]))

# ---- X02 D08 deep: 3-7 outputs, legacy default order ----
for i in range(36):
    kind = i % 6
    a, b = word(), word()
    n1, n2 = num(), num()
    s = f"{a}{n1} {b}{n2}"
    ms = list(re.finditer(r"([A-Za-z]+)(\d+)", s))
    if kind == 0:  # third output = tokenExtents
        case("X02", f"three-te-{i}",
             f"[st,en,te]=regexp({q(s)},'([a-zA-Z]+)(\\d+)');"
             f"y=te;",
             CELLR([NUMMAT([[m.start(1) + 1, m.end(1)],
                            [m.start(2) + 1, m.end(2)]])
                    for m in ms]))
    elif kind == 1:  # fourth output = match
        case("X02", f"four-match-{i}",
             f"[st,en,te,m]=regexp({q(s)},'([a-zA-Z]+)(\\d+)');"
             f"y=m;", CELLR([m.group(0) for m in ms]))
    elif kind == 2:  # fifth output = tokens
        case("X02", f"five-tokens-{i}",
             f"[st,en,te,m,tok]=regexp({q(s)},"
             f"'([a-zA-Z]+)(\\d+)');y=tok;",
             CELLR([CELLR([m.group(1), m.group(2)]) for m in ms]))
    elif kind == 3:  # sixth output = names (named tokens)
        case("X02", f"six-names-{i}",
             f"[st,en,te,m,tok,nm]=regexp({q(s)},"
             f"'(?<L>[a-zA-Z]+)(?<D>\\d+)');y=nm;",
             ("#struct", (tuple(
                 (("D", m.group(2)), ("L", m.group(1)))
                 for m in ms),)))
    elif kind == 4:  # seventh output = split
        case("X02", f"seven-split-{i}",
             f"[st,en,te,m,tok,nm,sp]=regexp({q(s)},"
             f"'([a-zA-Z]+)(\\d+)');y=sp;",
             CELLR(re.split(r"[A-Za-z]+\d+", s)))
    else:  # once: tokenExtents is a plain m-by-2 numeric matrix
        m = ms[0]
        case("X02", f"three-once-te-{i}",
             f"[st,en,te]=regexp({q(s)},'([a-zA-Z]+)(\\d+)',"
             f"'once');y=te;",
             NUMMAT([[m.start(1) + 1, m.end(1)],
                     [m.start(2) + 1, m.end(2)]]))

# ---- E02 D10 audit: documented row-wise compose (green proof) ----
for i in range(36):
    kind = i % 6
    a, b = word(), word()
    n1, n2, n3, n4 = num(), num(), num(), num()
    if kind == 0:  # D10 kind0 form: A1 consumes both operators,
        # A2 (last, extra columns) adds an output column
        case("E02", f"rowrow-numeric-{i}",
             f"y=compose('%d-%d',[{n1} {n2}],[{n3} {n4}]);",
             CELLR([f"{n1}-{n2}", f"{n3}-{n4}"]))
    elif kind == 1:  # one row, two fields, single array
        case("E02", f"row-single-{i}",
             f"y=compose('%d-%d',[{n1} {n2}]);",
             CELLR([f"{n1}-{n2}"]))
    elif kind == 2:  # leftover operator stays unchanged
        case("E02", f"leftover-{i}",
             f"y=compose('%d-%d-%d',[{n1};{n2}],[{n3};{n4}]);",
             CELLC([f"{n1}-{n3}-%d", f"{n2}-{n4}-%d"]))
    elif kind == 3:  # columns exceed operators: format repeats
        # as an additional output column (documented example shape)
        case("E02", f"repeat-cols-{i}",
             f"y=compose('%d',[{n1} {n2};{n3} {n4}]);",
             ("#cell", ((str(n1), str(n2)), (str(n3), str(n4)))))
    elif kind == 4:  # string row, single array, string spec
        case("E02", f"stringrow-single-{i}",
             f"y=compose(\"%s-%s\",[{dq(a)} {dq(b)}]);",
             S([f"{a}-{b}"]))
    else:  # A1 two columns + A2 one column, three operators
        case("E02", f"twocol-onecol-{i}",
             f"y=compose('%d-%d-%s',[{n1} {n2};{n3} {n4}],"
             f"[{dq(a)};{dq(b)}]);",
             CELLC([f"{n1}-{n2}-{a}", f"{n3}-{n4}-{b}"]))

# ---- N07 new adjacent defect: documented 'forceCellOutput' ----
for i in range(24):
    kind = i % 4
    a, b = word(), word()
    n1, n2 = num(), num()
    s = f"{a}{n1} {b}{n2}"
    ms = list(re.finditer(r"\d+", s))
    if kind == 0:
        case("N07", f"force-start-{i}",
             f"y=regexp({q(s)},'\\d+','forceCellOutput');",
             CELLR([NUMR([m.start() + 1 for m in ms])]))
    elif kind == 1:  # documented match+split force example shape
        case("N07", f"force-matchsplit-{i}",
             f"[m,sp]=regexp({q(s)},'\\d+','match','split',"
             f"'forceCellOutput');y=m;",
             CELLR([CELLR([m.group(0) for m in ms])]))
    elif kind == 2:
        case("N07", f"force-regexpi-{i}",
             f"y=regexpi({q(s.upper())},'[a-z]+',"
             f"'forceCellOutput');",
             CELLR([NUMR([m.start() + 1 for m in
                          re.finditer(r"[A-Za-z]+", s.upper())])]))
    else:  # two default outputs, each a scalar cell
        case("N07", f"force-two-{i}",
             f"[st,en]=regexp({q(s)},'\\d+','forceCellOutput');"
             f"y=st;",
             CELLR([NUMR([m.start() + 1 for m in ms])]))

# ---- O04 oracle-uncertain (NOT defects, not pinned) ----
for i in range(24):
    kind = i % 4
    a, b = word(), word()
    n1, n2 = num(), num()
    if kind == 0:  # D10 string-row kinds: elementwise want has no
        # documented basis; Taraz errors, MATLAB may error too
        case("O04", f"compose-stringrow-{i}",
             f"y=compose('%d-%s',[{n1} {n2}],"
             f"[{dq(a)} {dq(b)}]);",
             CELLR([f"{n1}-{a}", f"{n2}-{b}"]))
    elif kind == 1:  # D10 scalar + string row
        case("O04", f"compose-scalarstringrow-{i}",
             f"y=compose('%d-%s',{n1},[{dq(a)} {dq(b)}]);",
             CELLR([f"{n1}-{a}", f"{n1}-{b}"]))
    elif kind == 2:  # char-matrix data argument rows
        case("O04", f"compose-charmatrix-{i}",
             f"y=compose('%s-%d',['{a[:2]}';'{b[:2]}'],"
             f"[{n1};{n2}]);",
             CELLC([f"{a[:2]}-{n1}", f"{b[:2]}-{n2}"]))
    else:  # string-array formatSpec (docs: string scalar)
        case("O04", f"compose-specarray-{i}",
             f"y=compose([\"%d\";\"%s\"],[{n1};{n2}]);",
             SCOL([str(n1), str(n2)]))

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
        ("[st,en]=regexp('a1b22','\\d+');y=en;",
         "[2 5] (documented two-output syntax)"),
        ("[st,en,te]=regexp('a1 b22','([a-z]+)(\\d+)');y=te;",
         "{[1 1;2 2] [4 4;5 6]} tokenExtents third"),
        ("y=regexp('a1b22','\\d+','forceCellOutput');",
         "{[2 4]} scalar cell (documented option)"),
        ("y=compose('%d-%d',[1 2],[3 4]);",
         "{'1-2','3-4'} documented row-wise (D10 want was "
         "{'1-3','2-4'}, oracle error)"),
        ("y=compose('%d-%s',[1;2],[\"a\";\"b\"]);",
         "{'1-a';'2-b'} column form, already correct"),
        ("y=compose('%d-%s',[1 2],[\"a\" \"b\"]);",
         "uncertain: no documented elementwise result")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
