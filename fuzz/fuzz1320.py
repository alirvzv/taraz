#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1320 differential fuzzer: string/text family, deep pass (Lane 4).

Family choice: string/text was last fuzzed at step 1211, older than
polynomial 1218, descriptive 1224, interpolation 1231, signal 1238,
dense linalg 1244, graph 1250, image 1257, JSON 1263, datetime 1271,
logical/bitwise 1277, table 1286, polynomial 1293, categorical 1300,
optimization 1307, geometry 1314.  Spot-checked this run: step 1211
classes D01 (insertBefore/insertAfter every occurrence), D02
(str2double complex/thousands), D04 (append text) and D05 (pattern
constructors digitsPattern etc., unicode2native/native2unicode) are
closed and not recounted; D03 (char matrix construction) is closed
for char(s1,s2,...), char(cellstr) and char(string array).

Oracle: Python str/re models in this script where they coincide with
documented MATLAB semantics, plus documented MathWorks signatures for
the defect classes (no live MATLAB on this machine): pattern objects
compose with + (concatenation) and | (alternation); constructors
characterListPattern, asManyOfPattern, optionalPattern,
lookAheadBoundary, lookBehindBoundary, textBoundary, lineBoundary,
regexpPattern, caseSensitivePattern exist; extractBefore/extractAfter/
extractBetween/eraseBetween/replaceBetween/strip accept a pattern
boundary; extractBetween returns every substring between boundary
pairs; convertCharsToStrings/convertStringsToChars convert inside
cell arrays, structs and tables; fillmissing supports string
arrays; mode rejects string arrays (D07 retired step 1409: the
documented mode inputs are numeric/categorical/datetime/duration
only, so rejection is green S07, not a defect);
[start,end] and [start,end,tokens] are documented regexp
output forms without an output option; regexprep supports dynamic
${expression} replacement; compose pairs corresponding elements of
multiple array arguments; string arrays support curly-brace indexing
returning char vectors; base2dec/hex2dec/bin2dec read each row of a
char matrix; strfind on a string scalar returns a double vector;
sscanf supports %[...] scansets; textscan supports %q; textwrap
exists; reverse/upper/lower/strtrim/deblank act per row on char
matrices and sprintf %s consumes each row; wildcardPattern matches
a single character; sscanf %s returns numeric character codes unless
the format contains %c.
Oracle-uncertain (counted separately, NOT defects): pad width array,
insertBefore position vector, contains pattern+IgnoreCase,
string(pattern), extract position vector, unique with duplicate
missing strings, sort descend missing placement, splitlines trailing
newline, upper of sharp s, str2double hex/underscore text, regexp
empty matches, num2str matrix column padding, formattedDisplayText
struct layout, fillmissing 'previous' on string arrays, mode on
cellstr, compose char format with string argument.
Not asserted: exact error text, display formatting, Unicode case
folding beyond simple mappings, grapheme clusters.
"""
import re
from collections import Counter

import numpy as np

import mr

SEED = 13201320
rng = np.random.default_rng(SEED)
CASES = 0
ELEMENTS = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()

WORDS = ["alpha", "beta", "gamma", "delta", "omega", "kappa", "sigma",
         "theta", "lambda", "mu", "nu", "xi", "pi", "rho", "tau",
         "Apple", "banana", "Cherry", "date", "fig", "grape", "kiwi"]


def q(s):
    return "'" + s.replace("'", "''") + "'"


def dq(s):
    return '"' + s.replace('"', '""') + '"'


def word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


def words(n):
    return [word() for _ in range(n)]


def str_arr(xs):
    return "[" + " ".join(dq(x) for x in xs) + "]"


def str_col(xs):
    return "[" + ";".join(dq(x) for x in xs) + "]"


def cell_lit(xs):
    return "{" + ",".join(q(x) for x in xs) + "}"


def norm(v):
    if isinstance(v, mr.CharArray):
        return ("#char", tuple(v.rows))
    if isinstance(v, str):
        return v
    if isinstance(v, mr.StringArray):
        return ("#str", tuple(tuple(x for x in row) for row in v.data))
    if isinstance(v, mr.CellArray):
        return ("#cell", tuple(tuple(norm(x) for x in row)
                                for row in v.data))
    if isinstance(v, mr.StructArray):
        return ("#struct", tuple(
            tuple(tuple((k, norm(val)) for k, val in sorted(d.items()))
                  for d in row) for row in v.data))
    if isinstance(v, np.ndarray):
        if v.size == 0:
            return ()
        return tuple(tuple(complex(x) for x in row)
                     for row in np.atleast_2d(v))
    if isinstance(v, (bool, int, float, complex, np.number)):
        return complex(v)
    return repr(v)


def S(xs):      # string row
    return ("#str", (tuple(xs),))


def SCOL(xs):   # string column
    return ("#str", tuple((x,) for x in xs))


def CELLR(xs):
    return ("#cell", (tuple(xs),))


def CELLC(xs):
    return ("#cell", tuple((x,) for x in xs))


def CHARMAT(rows):
    w = max(len(r) for r in rows)
    return ("#char", tuple(r.ljust(w) for r in rows))


def NUMR(xs):
    return (tuple(complex(x) for x in xs),)


def NUMC(xs):
    return tuple((complex(x),) for x in xs)


def same(got, want):
    global ELEMENTS
    if isinstance(got, tuple) and isinstance(want, tuple):
        return len(got) == len(want) and all(same(g, w)
                                             for g, w in zip(got, want))
    ELEMENTS += 1
    if isinstance(got, complex) and isinstance(want, (complex, int, float)):
        w = complex(want)
        if np.isnan(got.real) or np.isnan(w.real):
            return np.isnan(got.real) and np.isnan(w.real)
        if np.isinf(got.real) or np.isinf(w.real):
            return got == w
        return abs(got - w) <= 1e-9 * max(1.0, abs(w))
    return got == want


def case(cls, label, src, want):
    global CASES
    CASES += 1
    if cls.startswith("S"):
        GREEN[cls] += 1
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        MISMATCHES.append((cls, label, src, "ERROR: " + str(e)[:90],
                           repr(want)[:90]))
        BY_CLS[cls] += 1
        return
    if not same(got, want):
        MISMATCHES.append((cls, label, src, repr(got)[:90],
                           repr(want)[:90]))
        BY_CLS[cls] += 1


# ---- S01 string-array algebra ----
for i in range(220):
    kind = i % 16
    a, b, c = words(3)
    if kind == 0:
        case("S01", f"plus-{i}", f"y={dq(a)}+{dq(b)};", S([a + b]))
    elif kind == 1:
        n = int(rng.integers(0, 100))
        if i % 32 < 16:
            case("S01", f"plusnum-{i}", f"y={dq(a)}+{n};",
                 S([a + str(n)]))
        else:
            case("S01", f"numplus-{i}", f"y={n}+{dq(a)};",
                 S([str(n) + a]))
    elif kind == 2:
        xs = words(3)
        if i % 32 < 16:
            case("S01", f"plusarr-{i}", f"y={str_arr(xs)}+\"!\";",
                 S([x + "!" for x in xs]))
        else:
            case("S01", f"plusvec-{i}", f"y={dq(a)}+[1 2 3];",
                 S([a + "1", a + "2", a + "3"]))
    elif kind == 3:
        if i % 32 < 16:
            case("S01", f"append-{i}",
                 f"y=append({dq(a)},{q(b)},{dq(c)});", S([a + b + c]))
        else:
            case("S01", f"appendchar-{i}", f"y=append({q(a)},{q(b)});",
                 a + b)
    elif kind == 4:
        xs = words(3)
        case("S01", f"strcat-{i}", f"y=strcat({str_arr(xs)},\"!\");",
             S([x + "!" for x in xs]))
    elif kind == 5:
        op = ["==", "~=", "<", ">", "<=", ">="][i % 6]
        want = {"==": a == b, "~=": a != b, "<": a < b, ">": a > b,
                "<=": a <= b, ">=": a >= b}[op]
        case("S01", f"cmp-{i}", f"y={dq(a)}{op}{dq(b)};",
             NUMR([1.0 if want else 0.0]))
    elif kind == 6:
        xs = words(5)
        if i % 32 < 16:
            case("S01", f"sort-{i}", f"y=sort({str_arr(xs)});",
                 S(sorted(xs)))
        else:
            case("S01", f"sortdesc-{i}",
                 f"y=sort({str_arr(xs)},'descend');",
                 S(sorted(xs, reverse=True)))
    elif kind == 7:
        xs = [a, b, a, c, b]
        sub = (i // 16) % 4
        if sub == 0:
            case("S01", f"unique-{i}", f"y=unique({str_arr(xs)});",
                 S(sorted(set(xs))))
        elif sub == 1:
            seen = []
            for x in xs:
                if x not in seen:
                    seen.append(x)
            case("S01", f"uniquestable-{i}",
                 f"y=unique({str_arr(xs)},'stable');", S(seen))
        elif sub == 2:
            u = sorted(set(xs))
            case("S01", f"uniqueic-{i}",
                 f"[u,ia,ic]=unique({str_arr(xs)});y=ic;",
                 NUMC([u.index(x) + 1 for x in xs]))
        else:
            u = sorted(set(xs))
            case("S01", f"uniqueia-{i}",
                 f"[u,ia,ic]=unique({str_arr(xs)});y=ia;",
                 NUMC([min(j for j, x in enumerate(xs) if x == v) + 1
                       for v in u]))
    elif kind == 8:
        xs, ys = words(3), words(4)
        if i % 32 < 16:
            case("S01", f"ismember-{i}",
                 f"y=ismember({str_arr(xs)},{str_arr(ys)});",
                 NUMR([1.0 if x in ys else 0.0 for x in xs]))
        else:
            case("S01", f"ismemberloc-{i}",
                 f"[tf,loc]=ismember({str_arr(xs)},{str_arr(ys)});y=loc;",
                 NUMR([ys.index(x) + 1 if x in ys else 0 for x in xs]))
    elif kind == 9:
        xs, ys = words(4), words(4)
        fn = ["intersect", "union", "setdiff", "setxor"][(i // 16) % 4]
        sx, sy = set(xs), set(ys)
        want = {"intersect": sx & sy, "union": sx | sy,
                "setdiff": sx - sy, "setxor": sx ^ sy}[fn]
        case("S01", f"{fn}-{i}", f"y={fn}({str_arr(xs)},{str_arr(ys)});",
             S(sorted(want)))
    elif kind == 10:
        xs = words(4)
        fn = "max" if i % 32 < 16 else "min"
        case("S01", f"{fn}-{i}", f"y={fn}({str_arr(xs)});",
             S([max(xs) if fn == "max" else min(xs)]))
    elif kind == 11:
        rows = [words(2) for _ in range(3)]
        lit = "[" + ";".join(" ".join(dq(x) for x in r) for r in rows) + "]"
        if i % 32 < 16:
            want = sorted(rows)
            case("S01", f"sortrows-{i}", f"y=sortrows({lit});",
                 ("#str", tuple(tuple(r) for r in want)))
        else:
            rows2 = rows + [rows[0]]
            lit2 = ("[" + ";".join(" ".join(dq(x) for x in r)
                                   for r in rows2) + "]")
            want = sorted({tuple(r) for r in rows2})
            case("S01", f"uniquerows-{i}", f"y=unique({lit2},'rows');",
                 ("#str", tuple(want)))
    elif kind == 12:
        xs = [a, b, a, c, a, b]
        u = sorted(set(xs))
        if i % 32 < 16:
            case("S01", f"groupcounts-{i}",
                 f"y=groupcounts({str_arr(xs)});",
                 NUMC([xs.count(v) for v in u]))
        else:
            case("S01", f"groupgr-{i}",
                 f"[gc,gr]=groupcounts({str_arr(xs)});y=gr;", SCOL(u))
    elif kind == 13:
        xs, ys = words(3), words(3)
        case("S01", f"cmparr-{i}", f"y={str_arr(xs)}=={str_arr(ys)};",
             NUMR([1.0 if x == y else 0.0 for x, y in zip(xs, ys)]))
    elif kind == 14:
        if i % 32 < 16:
            case("S01", f"horzcat-{i}", f"y=[{dq(a)} {q(b)}];", S([a, b]))
        else:
            case("S01", f"vertcat-{i}", f"y=[{dq(a)};{dq(b)}];",
                 SCOL([a, b]))
    else:
        fn = ["strcmp", "strcmpi"][i % 2]
        want = (a == b) if fn == "strcmp" else (a.lower() == b.lower())
        case("S01", f"{fn}str-{i}", f"y={fn}({dq(a)},{dq(b)});",
             NUMR([1.0 if want else 0.0]))

# ---- S02 missing-string semantics ----
for i in range(160):
    kind = i % 14
    a, b = words(2)
    if kind == 0:
        case("S02", f"ismissing-{i}",
             f"y=ismissing([{dq(a)} string(missing) {dq(b)}]);",
             NUMR([0, 1, 0]))
    elif kind == 1:
        case("S02", f"strlengthmiss-{i}",
             "y=strlength(string(missing));", NUMR([float("nan")]))
    elif kind == 2:
        fn = ["upper", "lower", "reverse"][i % 3]
        want = {"upper": a.upper(), "lower": a.lower(),
                "reverse": a[::-1]}[fn]
        case("S02", f"{fn}miss-{i}",
             f"y={fn}([{dq(a)} string(missing)]);", S([want, None]))
    elif kind == 3:
        case("S02", f"joinmiss-{i}",
             f"y=join([{dq(a)} string(missing)],'-');", S([None]))
    elif kind == 4:
        case("S02", f"plusmiss-{i}", f"y={dq(a)}+string(missing);",
             S([None]))
    elif kind == 5:
        op = "==" if i % 28 < 14 else "~="
        case("S02", f"eqmiss-{i}", f"y={dq(a)}{op}string(missing);",
             NUMR([0.0 if op == "==" else 1.0]))
    elif kind == 6:
        case("S02", f"containsmiss-{i}",
             f"y=contains(string(missing),{dq(a)});", NUMR([0.0]))
    elif kind == 7:
        xs = [b, a]
        case("S02", f"sortmiss-{i}",
             f"y=sort([{dq(b)} string(missing) {dq(a)}]);",
             S(sorted(xs) + [None]))
    elif kind == 8:
        case("S02", f"rmmissing-{i}",
             f"y=rmmissing([{dq(a)} string(missing) {dq(b)}]);",
             S([a, b]))
    elif kind == 9:
        case("S02", f"standardize-{i}",
             f"y=standardizeMissing([{dq(a)} {dq(b)}],{dq(a)});",
             S([None, b]))
    elif kind == 10:
        sub = (i // 14) % 3
        if sub == 0:
            case("S02", f"isstringscalar-{i}",
                 f"y=isStringScalar({dq(a)});", NUMR([1.0]))
        elif sub == 1:
            case("S02", f"isstringscalararr-{i}",
                 f"y=isStringScalar([{dq(a)} {dq(b)}]);", NUMR([0.0]))
        else:
            case("S02", f"isstringscalarchar-{i}",
                 f"y=isStringScalar({q(a)});", NUMR([0.0]))
    elif kind == 11:
        case("S02", f"classmissing-{i}", "y=class(string(missing));",
             "string")
    elif kind == 12:
        case("S02", f"fillmissingnum-{i}",
             "y=fillmissing([1 NaN 3],'constant',9);", NUMR([1, 9, 3]))
    else:
        case("S02", f"uniquemiss-{i}",
             f"y=unique([{dq(b)} string(missing) {dq(a)}]);",
             S(sorted([a, b]) + [None]))

# ---- S03 pattern basics (existing constructors) ----
PATTERNS = [("digitsPattern", r"\d+"), ("lettersPattern", r"[A-Za-z]+"),
            ("whitespacePattern", r"\s+"),
            ("alphanumericsPattern", r"[A-Za-z0-9]+")]


def mixed_str():
    parts = []
    for _ in range(int(rng.integers(2, 5))):
        parts.append(word())
        parts.append(str(int(rng.integers(0, 1000))))
        if rng.random() < 0.5:
            parts.append(" ")
    return "".join(parts)


for i in range(200):
    kind = i % 12
    s = mixed_str()
    pname, pre = PATTERNS[i % len(PATTERNS)]
    if kind == 0:
        case("S03", f"extractpat-{i}", f"y=extract({q(s)},{pname});",
             CELLC(re.findall(pre, s)))
    elif kind == 1:
        case("S03", f"extractpatstr-{i}", f"y=extract({dq(s)},{pname});",
             SCOL(re.findall(pre, s)))
    elif kind == 2:
        case("S03", f"countpat-{i}", f"y=count({q(s)},{pname});",
             NUMR([len(re.findall(pre, s))]))
    elif kind == 3:
        case("S03", f"containspat-{i}", f"y=contains({q(s)},{pname});",
             NUMR([1.0 if re.search(pre, s) else 0.0]))
    elif kind == 4:
        t = [word(), str(int(rng.integers(0, 100))), "a1 b2"][i % 3]
        case("S03", f"matchespat-{i}", f"y=matches({q(t)},{pname});",
             NUMR([1.0 if re.fullmatch(pre, t) else 0.0]))
    elif kind == 5:
        fn = "startsWith" if i % 24 < 12 else "endsWith"
        rx = pre + r"\Z" if fn == "endsWith" else r"\A(?:" + pre + ")"
        want = bool(re.search(rx, s)) if fn == "endsWith" else \
            bool(re.match(pre, s))
        case("S03", f"{fn}pat-{i}", f"y={fn}({q(s)},{pname});",
             NUMR([1.0 if want else 0.0]))
    elif kind == 6:
        case("S03", f"erasepat-{i}", f"y=erase({q(s)},{pname});",
             re.sub(pre, "", s))
    elif kind == 7:
        case("S03", f"replacepat-{i}", f"y=replace({q(s)},{pname},'#');",
             re.sub(pre, "#", s))
    elif kind == 8:
        case("S03", f"splitpat-{i}", f"y=split({dq(s)},{pname});",
             SCOL(re.split(pre, s)))
    elif kind == 9:
        fn = "insertBefore" if i % 24 < 12 else "insertAfter"
        if fn == "insertBefore":
            want = re.sub(pre, lambda m: "#" + m.group(0), s)
        else:
            want = re.sub(pre, lambda m: m.group(0) + "#", s)
        case("S03", f"{fn}pat-{i}", f"y={fn}({q(s)},{pname},'#');", want)
    elif kind == 10:
        n = int(rng.integers(1, 4))
        base = ["digitsPattern", "lettersPattern"][i % 2]
        ch = r"\d" if base == "digitsPattern" else r"[A-Za-z]"
        if i % 24 < 12:
            case("S03", f"patexact-{i}",
                 f"y=extract({q(s)},{base}({n}));",
                 CELLC(re.findall(ch + "{%d}" % n, s)))
        else:
            m = n + int(rng.integers(1, 3))
            case("S03", f"patrange-{i}",
                 f"y=count({q(s)},{base}({n},{m}));",
                 NUMR([len(re.findall(ch + "{%d,%d}" % (n, m), s))]))
    else:
        if i % 24 < 12:
            case("S03", f"classpat-{i}", f"y=class({pname});", "pattern")
        else:
            case("S03", f"isapat-{i}", f"y=isa({pname},'pattern');",
                 NUMR([1.0]))

# ---- S04 regexp deep ----
for i in range(200):
    kind = i % 14
    a, b = words(2)
    n1, n2 = int(rng.integers(0, 100)), int(rng.integers(0, 100))
    s = f"{a}{n1} {b}{n2}"
    if kind == 0:
        case("S04", f"names-{i}",
             f"y=regexp({q(s)},'(?<L>[a-zA-Z]+)(?<D>\\d+)','names');",
             ("#struct", ((tuple((("D", str(n1)), ("L", a))),
                           tuple((("D", str(n2)), ("L", b)))),)))
    elif kind == 1:
        ms = list(re.finditer(r"\d+", s))
        case("S04", f"tokenextents-{i}",
             f"y=regexp({q(s)},'(\\d+)','tokenExtents');",
             ("#cell", (tuple(NUMR([m.start() + 1, m.end()])
                              for m in ms),)))
    elif kind == 2:
        case("S04", f"lookahead-{i}",
             f"y=regexp({q(s)},'[a-zA-Z]+(?=\\d)','match');",
             CELLR(re.findall(r"[A-Za-z]+(?=\d)", s)))
    elif kind == 3:
        case("S04", f"lookbehind-{i}",
             f"y=regexp({q(s)},'(?<=[a-zA-Z])\\d+','match');",
             CELLR(re.findall(r"(?<=[A-Za-z])\d+", s)))
    elif kind == 4:
        xs = [f"{a}{n1}", f"{b}{n2}"]
        case("S04", f"regexpcell-{i}",
             f"y=regexp({cell_lit(xs)},'\\d+','match');",
             ("#cell", (tuple(CELLR(re.findall(r"\d+", x))
                              for x in xs),)))
    elif kind == 5:
        sub = (i // 14) % 4
        if sub == 0:
            case("S04", f"regexprepgrp-{i}",
                 f"y=regexprep({q(s)},'([a-zA-Z]+)(\\d+)','$2$1');",
                 re.sub(r"([A-Za-z]+)(\d+)", r"\2\1", s))
        elif sub == 1:
            case("S04", f"regexprepnamed-{i}",
                 f"y=regexprep({q(s)},"
                 f"'(?<L>[a-zA-Z]+)(?<D>\\d+)','${{D}}-${{L}}');",
                 re.sub(r"(?P<L>[A-Za-z]+)(?P<D>\d+)", r"\g<D>-\g<L>", s))
        elif sub == 2:
            case("S04", f"regexprepwhole-{i}",
                 f"y=regexprep({q(s)},'\\d+','[$0]');",
                 re.sub(r"\d+", lambda m: "[" + m.group(0) + "]", s))
        else:
            case("S04", f"regexpreponce-{i}",
                 f"y=regexprep({q(s)},'\\d+','#','once');",
                 re.sub(r"\d+", "#", s, count=1))
    elif kind == 6:
        if i % 28 < 14:
            case("S04", f"regexponce-{i}",
                 f"y=regexp({q(s)},'\\d+','match','once');",
                 re.search(r"\d+", s).group(0))
        else:
            m = re.search(r"\d+", s)
            case("S04", f"regexpstartonce-{i}",
                 f"y=regexp({q(s)},'\\d+','start','once');",
                 NUMR([m.start() + 1]))
    elif kind == 7:
        case("S04", f"regexpsplit-{i}",
             f"y=regexp({q(s)},'\\s+','split');",
             CELLR(re.split(r"\s+", s)))
    elif kind == 8:
        t = a.upper()
        case("S04", f"regexpignorecase-{i}",
             f"y=regexp({q(t)},{q(a[:2])},'match','ignorecase');",
             CELLR([t[:2]]))
    elif kind == 9:
        case("S04", f"regexplineanchors-{i}",
             f"y=regexp(sprintf({q(a + chr(92) + 'n' + b)}),"
             f"{q('^' + b[:2])},'match','lineanchors');",
             CELLR([b[:2]]))
    elif kind == 10:
        t = f"{a}.{b}"
        case("S04", f"regexpdot-{i}",
             f"y=regexp({q(t)},{q(a + '.' + b)},'match',"
             f"'dotexceptnewline');",
             CELLR([t]))
    elif kind == 11:
        case("S04", f"regexptokens-{i}",
             f"y=regexp({q(s)},'([a-zA-Z]+)(\\d+)','tokens');",
             ("#cell", (tuple(CELLR([x, y]) for x, y in
                              re.findall(r"([A-Za-z]+)(\d+)", s)),)))
    elif kind == 12:
        ms = list(re.finditer(r"\d+", s))
        if i % 28 < 14:
            case("S04", f"regexpstartend-{i}",
                 f"[st,en]=regexp({q(s)},'\\d+','start','end');y=en;",
                 NUMR([m.end() for m in ms]))
        else:
            case("S04", f"regexpstartend2-{i}",
                 f"[st,en]=regexp({q(s)},'\\d+','start','end');y=st;",
                 NUMR([m.start() + 1 for m in ms]))
    else:
        t = a + " " + b
        if i % 28 < 14:
            case("S04", f"regexpnomatch-{i}",
                 f"y=regexp({q(t)},'\\d+','match');",
                 ("#cell", ((),)))
        else:
            case("S04", f"regexpnamesnomatch-{i}",
                 f"y=regexp({q(t)},'(?<D>\\d+)','names');",
                 ("#struct", ((),)))

# ---- S05 parsing and formatting ----
for i in range(200):
    kind = i % 14
    a, b = words(2)
    n1, n2 = int(rng.integers(0, 500)), int(rng.integers(0, 500))
    x = float(rng.uniform(0, 100))
    if kind == 0:
        case("S05", f"sscanf-{i}",
             f"y=sscanf({q(f'{n1} {x:.2f} {n2}')},'%d %f %d');",
             NUMC([n1, float(f"{x:.2f}"), n2]))
    elif kind == 1:
        case("S05", f"sscanfsize-{i}",
             f"y=sscanf({q(f'{n1} {n2} {n1+1} {n2+1}')},'%d',[2 2]);",
             ((complex(n1), complex(n1 + 1)),
              (complex(n2), complex(n2 + 1))))
    elif kind == 2:
        case("S05", f"sscanfsuppress-{i}",
             f"y=sscanf({q(f'{n1} {n2} {n1+7} {n2+9}')},'%*d %d');",
             NUMC([n2, n2 + 9]))
    elif kind == 3:
        if i % 28 < 14:
            case("S05", f"sscanfc-{i}", f"y=sscanf({q(a)},'%c');", a)
        else:
            case("S05", f"sscanfs-{i}",
                 f"y=sscanf({q(str(n1) + ' ' + a)},'%d %s');",
                 NUMC([n1] + [ord(ch) for ch in a]))
    elif kind == 4:
        sub = (i // 14) % 5
        if sub == 0:
            case("S05", f"sprintfpad-{i}", f"y=sprintf('%05d',{n1});",
                 "%05d" % n1)
        elif sub == 1:
            case("S05", f"sprintfwidth-{i}",
                 f"y=sprintf('%7.2f|',{x:.4f});", "%7.2f|" % float(f"{x:.4f}"))
        elif sub == 2:
            case("S05", f"sprintfhex-{i}",
                 f"y=sprintf('%x %o',{n1},{n2});",
                 "%x %o" % (n1, n2))
        elif sub == 3:
            case("S05", f"sprintfe-{i}", f"y=sprintf('%e',{x:.4f});",
                 "%e" % float(f"{x:.4f}"))
        else:
            case("S05", f"sprintfg-{i}", f"y=sprintf('%g',{x:.4f});",
                 "%g" % float(f"{x:.4f}"))
    elif kind == 5:
        if i % 28 < 14:
            case("S05", f"sprintfc-{i}",
                 f"y=sprintf('%c%c',{65 + n1 % 26},{97 + n2 % 26});",
                 chr(65 + n1 % 26) + chr(97 + n2 % 26))
        else:
            case("S05", f"sprintfpct-{i}",
                 f"y=sprintf('%%-%d',{n1});", "%%-%d" % n1)
    elif kind == 6:
        case("S05", f"sprintfcell-{i}",
             f"y=sprintf('%s|',{cell_lit([a, b])});", a + "|" + b + "|")
    elif kind == 7:
        if i % 28 < 14:
            case("S05", f"num2strfmt-{i}",
                 f"y=num2str({x:.4f},'%.2f');", "%.2f" % float(f"{x:.4f}"))
        else:
            case("S05", f"int2str-{i}", f"y=int2str({n1});", str(n1))
    elif kind == 8:
        if i % 28 < 14:
            case("S05", f"mat2strprec-{i}",
                 f"y=mat2str({x:.6f},3);",
                 ("%.3g" % float(f"{x:.6f}")).replace("e+0", "e+").replace("e-0", "e-"))
        else:
            case("S05", f"mat2strclass-{i}",
                 f"y=mat2str([{n1} {n2}],'class');",
                 f"double([{n1} {n2}])")
    elif kind == 9:
        sub = (i // 14) % 3
        if sub == 0:
            case("S05", f"str2num-{i}",
                 f"y=str2num({q(f'[{n1} {n2};{n2} {n1}]')});",
                 ((complex(n1), complex(n2)),
                  (complex(n2), complex(n1))))
        elif sub == 1:
            case("S05", f"str2numeval-{i}",
                 f"y=str2num({q(f'{n1}+{n2}')});", NUMR([n1 + n2]))
        else:
            case("S05", f"str2doubleclosed-{i}",
                 f"y=str2double({q(f'{n1} + {n2}i')});",
                 NUMR([complex(n1, n2)]))
    elif kind == 10:
        case("S05", f"textscan-{i}",
             f"y=textscan({q(f'{n1} {a} {n2} {b}')},'%d %s');",
             ("#cell", ((NUMC([n1, n2]), CELLC([a, b])),)))
    elif kind == 11:
        while b.startswith(a) or a.startswith(b):
            b = word()
        opts = [a + "x", b + "y"]
        case("S05", f"validatestring-{i}",
             f"y=validatestring({q(a)},{cell_lit(opts)});", a + "x")
    elif kind == 12:
        if i % 28 < 14:
            case("S05", f"compose-{i}",
                 f"y=compose('%05d',[{n1} {n2}]);",
                 CELLR(["%05d" % n1, "%05d" % n2]))
        else:
            case("S05", f"composestr-{i}",
                 f"y=compose(\"%d\",[{n1};{n2}]);",
                 SCOL([str(n1), str(n2)]))
    else:
        sub = (i // 14) % 4
        if sub == 0:
            case("S05", f"blanks-{i}", f"y=blanks({n1 % 6});",
                 " " * (n1 % 6))
        elif sub == 1:
            case("S05", f"newline-{i}", f"y={dq(a)}+newline+{dq(b)};",
                 S([a + "\n" + b]))
        elif sub == 2:
            case("S05", f"dec2hex-{i}", f"y=dec2hex({n1},4);",
                 "%04X" % n1)
        else:
            case("S05", f"hex2deccell-{i}",
                 f"y=hex2dec({cell_lit([format(n1, 'x'), format(n2, 'x')])});",
                 NUMC([n1, n2]))

# ---- S06 conversions and misc ----
for i in range(200):
    kind = i % 14
    a, b, c = words(3)
    if kind == 0:
        case("S06", f"cellstr-{i}", f"y=cellstr({str_arr([a, b])});",
             CELLR([a, b]))
    elif kind == 1:
        case("S06", f"stringcharmat-{i}",
             f"y=string([{q(a)};{q(b)}]);",
             SCOL([a.rstrip(), b.rstrip()]))
    elif kind == 2:
        case("S06", f"charstrarr-{i}", f"y=char({str_arr([a, b])});",
             CHARMAT([a, b]))
    elif kind == 3:
        case("S06", f"charcellstr-{i}",
             f"y=char({cell_lit([a, b])});", CHARMAT([a, b]))
    elif kind == 4:
        sub = (i // 14) % 4
        if sub == 0:
            case("S06", f"convertchars-{i}",
                 f"y=convertCharsToStrings({q(a)});", S([a]))
        elif sub == 1:
            case("S06", f"convertstrings-{i}",
                 f"y=convertStringsToChars({dq(a)});", a)
        elif sub == 2:
            case("S06", f"convertstringsarr-{i}",
                 f"y=convertStringsToChars({str_arr([a, b])});",
                 CELLR([a, b]))
        else:
            case("S06", f"convertmissing-{i}",
                 "y=convertStringsToChars(string(missing));", "")
    elif kind == 5:
        sub = (i // 14) % 3
        if sub == 0:
            case("S06", f"iscellstr-{i}",
                 f"y=iscellstr({cell_lit([a, b])});", NUMR([1.0]))
        elif sub == 1:
            case("S06", f"iscellstrstr-{i}",
                 f"y=iscellstr({str_arr([a, b])});", NUMR([0.0]))
        else:
            case("S06", f"isstring-{i}", f"y=isstring({dq(a)});",
                 NUMR([1.0]))
    elif kind == 6:
        if i % 28 < 14:
            case("S06", f"splitlinescrlf-{i}",
                 f"y=splitlines(sprintf({q(a + chr(92) + 'r' + chr(92) + 'n' + b)}));",
                 CELLC([a, b]))
        else:
            case("S06", f"splitlinesstr-{i}",
                 f"y=splitlines({dq(a)}+newline+{dq(b)});",
                 SCOL([a, b]))
    elif kind == 7:
        s = f"{a}12{b}345{c}"
        case("S06", f"strsplitregexp-{i}",
             f"y=strsplit({q(s)},'\\d+','DelimiterType',"
             f"'RegularExpression');",
             CELLR([a, b, c]))
    elif kind == 8:
        s = f"{a}-{b},{c}"
        case("S06", f"splitdelimarr-{i}",
             f"y=split({dq(s)},[\"-\" \",\"]);", SCOL([a, b, c]))
    elif kind == 9:
        sub = (i // 14) % 3
        if sub == 0:
            case("S06", f"joindelimarr-{i}",
                 f"y=join({str_arr([a, b, c])},[\"-\" \"+\"]);",
                 S([a + "-" + b + "+" + c]))
        elif sub == 1:
            case("S06", f"joindim-{i}",
                 f"y=join([{dq(a)} {dq(b)};{dq(c)} {dq(a)}],'-',1);",
                 S([a + "-" + c, b + "-" + a]))
        else:
            case("S06", f"joindefault-{i}",
                 f"y=join({str_arr([a, b])});", S([a + " " + b]))
    elif kind == 10:
        case("S06", f"extractbeforearr-{i}",
             f"y=extractBefore([{dq(a + '-' + b)} {dq(c + '-' + a)}],\"-\");",
             S([a, c]))
    elif kind == 11:
        sub = (i // 14) % 4
        s = a + b
        if sub == 0:
            case("S06", f"erasestrarr-{i}",
                 f"y=erase({dq(s)},{str_arr([a[:2], b[:2]])});",
                 S([s.replace(a[:2], "").replace(b[:2], "")]))
        elif sub == 1:
            case("S06", f"replacestrarr-{i}",
                 f"y=replace({str_arr([a + a, b + b])},"
                 f"{str_arr([a, b])},{str_arr(['x', 'y'])});",
                 S(["xx", "yy"]))
        elif sub == 2:
            case("S06", f"containsstrarr-{i}",
                 f"y=contains({dq(s)},{str_arr(['zz', a[:2]])});",
                 NUMR([1.0]))
        else:
            case("S06", f"matchesstrarr-{i}",
                 f"y=matches({dq(a)},{str_arr([a, b])});", NUMR([1.0]))
    elif kind == 12:
        sub = (i // 14) % 4
        if sub == 0:
            t = a.upper() + a
            case("S06", f"countignorecase-{i}",
                 f"y=count({q(t)},{q(a[:2].lower())},'IgnoreCase',true);",
                 NUMR([t.lower().count(a[:2].lower())]))
        elif sub == 1:
            w = len(a) + 3
            case("S06", f"padboth-{i}",
                 f"y=pad({dq(a)},{w},'both','*');",
                 S(["*" + a + "**"]))
        elif sub == 2:
            case("S06", f"unicode-{i}",
                 "y=upper('caf\\u00e9');".replace("\\u00e9", "é"),
                 "CAFÉ")
        else:
            case("S06", f"unicodenative-{i}",
                 "y=unicode2native('é','UTF-8');",
                 NUMR([0xC3, 0xA9]))
    else:
        sub = (i // 14) % 4
        if sub == 0:
            s = a + "x" + b + "x" + c
            case("S06", f"insertbeforeclosed-{i}",
                 f"y=insertBefore({q(s)},'x','Q');",
                 s.replace("x", "Qx"))
        elif sub == 1:
            case("S06", f"uppercell-{i}",
                 f"y=upper({cell_lit([a, b])});",
                 CELLR([a.upper(), b.upper()]))
        elif sub == 2:
            case("S06", f"sortcelldesc-{i}",
                 f"y=sort({cell_lit([a, b, c])},'descend');",
                 CELLR(sorted([a, b, c], reverse=True)))
        else:
            case("S06", f"reversestrarr-{i}",
                 f"y=reverse({str_arr([a, b])});",
                 S([a[::-1], b[::-1]]))

# ---- D01 pattern composition with + and | ----
for i in range(40):
    kind = i % 5
    a, b = words(2)
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    s = f"{a}{n1} {b}{n2}"
    if kind == 0:
        case("D01", f"patconcat-extract-{i}",
             f"y=extract({q(s)},lettersPattern+digitsPattern);",
             CELLC(re.findall(r"[A-Za-z]+\d+", s)))
    elif kind == 1:
        case("D01", f"patconcat-matches-{i}",
             f"y=matches({q(a + str(n1))},"
             f"lettersPattern+digitsPattern);", NUMR([1.0]))
    elif kind == 2:
        case("D01", f"patalt-count-{i}",
             f"y=count({q(s)},digitsPattern|lettersPattern);",
             NUMR([len(re.findall(r"\d+|[A-Za-z]+", s))]))
    elif kind == 3:
        case("D01", f"patalt-contains-{i}",
             f"y=contains({q(str(n1))},lettersPattern|digitsPattern);",
             NUMR([1.0]))
    else:
        case("D01", f"patconcat3-{i}",
             f"y=extract({q(s)},digitsPattern+whitespacePattern"
             f"+lettersPattern);",
             CELLC(re.findall(r"\d+\s+[A-Za-z]+", s)))

# ---- D02 missing pattern constructors ----
MISSING_CTORS = [
    ("characterListPattern('abc')", "matches('b',%s)", 1.0),
    ("asManyOfPattern(digitsPattern,2,3)", "extract('a123b4',%s)",
     CELLC(["123"])),
    ("optionalPattern(digitsPattern)", "matches('12',%s)", 1.0),
    ("lookAheadBoundary(digitsPattern)", "contains('a1',%s)", 1.0),
    ("lookBehindBoundary(digitsPattern)", "contains('1a',%s)", 1.0),
    ("textBoundary('start')", "contains('abc',%s)", 1.0),
    ("lineBoundary", "contains('abc',%s)", 1.0),
    ("regexpPattern('\\d+')", "extract('a12b3',%s)",
     CELLC(["12", "3"])),
    ("caseSensitivePattern(lettersPattern)", "matches('Ab',%s)", 1.0),
]
for i in range(45):
    ctor, use, want = MISSING_CTORS[i % len(MISSING_CTORS)]
    if i % 9 < 5 and (i // 9) % 2 == 0:
        case("D02", f"ctorclass-{i}", f"y=class({ctor});", "pattern")
    else:
        src = "y=" + (use % ctor) + ";"
        w = NUMR([want]) if isinstance(want, float) else want
        case("D02", f"ctoruse-{i}", src, w)

# ---- D03 pattern boundary rejected ----
for i in range(42):
    kind = i % 7
    a, b = words(2)
    n1 = int(rng.integers(1, 100))
    if kind == 0:
        case("D03", f"extractbeforepat-{i}",
             f"y=extractBefore({q(a + str(n1) + b)},digitsPattern);", a)
    elif kind == 1:
        case("D03", f"extractafterpat-{i}",
             f"y=extractAfter({q(a + str(n1) + b)},digitsPattern);", b)
    elif kind == 2:
        case("D03", f"extractbetweenpat-{i}",
             f"y=extractBetween({q(a + str(n1) + '[' + b + ']' + str(n1))},"
             f"digitsPattern,digitsPattern);",
             CELLC(["[" + b + "]"]))
    elif kind == 3:
        s = f"{a}{n1}[{b}]{n1}"
        case("D03", f"erasebetweenpat-{i}",
             f"y=eraseBetween({q(s)},digitsPattern,digitsPattern);",
             f"{a}{n1}{n1}")
    elif kind == 4:
        s = f"{a}{n1}[{b}]{n1}"
        case("D03", f"replacebetweenpat-{i}",
             f"y=replaceBetween({q(s)},digitsPattern,digitsPattern,'X');",
             f"{a}{n1}X{n1}")
    elif kind == 5:
        case("D03", f"strippat-{i}",
             f"y=strip({q('  ' + a + '  ')},whitespacePattern);", a)
    else:
        if i % 14 < 7:
            case("D03", f"stripdigpat-{i}",
                 f"y=strip({q(str(n1) + a + str(n1))},digitsPattern);", a)
        else:
            case("D03", f"stripsidepat-{i}",
                 f"y=strip({q('  ' + a + '  ')},'left',"
                 f"whitespacePattern);", a + "  ")

# ---- D04 extractBetween returns only first match ----
for i in range(40):
    kind = i % 4
    xs = words(4)
    s = f"{xs[0]}[{xs[1]}]{xs[2]}[{xs[3]}]{xs[0]}"
    if kind == 0:
        case("D04", f"extractbetweenmulti-{i}",
             f"y=extractBetween({q(s)},'[',']');", CELLC([xs[1], xs[3]]))
    elif kind == 1:
        case("D04", f"extractbetweenmultistr-{i}",
             f"y=extractBetween({dq(s)},\"[\",\"]\");",
             SCOL([xs[1], xs[3]]))
    elif kind == 2:
        case("D04", f"extractbetweenincl-{i}",
             f"y=extractBetween({q(s)},'[',']','Boundaries',"
             f"'inclusive');",
             CELLC(["[" + xs[1] + "]", "[" + xs[3] + "]"]))
    else:
        t = f"<{xs[1]}>x<{xs[2]}>y<{xs[3]}>"
        case("D04", f"extractbetweenthree-{i}",
             f"y=extractBetween({q(t)},'<','>');",
             CELLC([xs[1], xs[2], xs[3]]))

# ---- D05 convert inside cell/struct/table ----
for i in range(42):
    kind = i % 7
    a, b = words(2)
    if kind == 0:
        case("D05", f"convertcellclass-{i}",
             f"c=convertCharsToStrings({{{q(a)},1}});y=class(c{{1}});",
             "string")
    elif kind == 1:
        case("D05", f"convertcellval-{i}",
             f"c=convertCharsToStrings({{{q(a)},1}});y=c{{1}};", S([a]))
    elif kind == 2:
        case("D05", f"convertnestedcell-{i}",
             f"c=convertCharsToStrings({{{{{q(a)}}},1}});"
             f"y=class(c{{1}}{{1}});", "string")
    elif kind == 3:
        case("D05", f"convertstruct-{i}",
             f"s=convertCharsToStrings(struct('f',{q(a)},'n',1));"
             f"y=class(s.f);", "string")
    elif kind == 4:
        case("D05", f"convertcellchars-{i}",
             f"c=convertStringsToChars({{{dq(a)},1}});y=c{{1}};", a)
    elif kind == 5:
        case("D05", f"convertstructchars-{i}",
             f"s=convertStringsToChars(struct('f',{dq(a)}));"
             f"y=class(s.f);", "char")
    else:
        case("D05", f"converttablechars-{i}",
             f"t=convertStringsToChars(table([{dq(a)};{dq(b)}]));"
             f"y=class(t.Var1);", "cell")

# ---- D06 fillmissing on string arrays ----
for i in range(36):
    kind = i % 3
    a, b, c = words(3)
    if kind == 0:
        case("D06", f"fillmissingstr-{i}",
             f"y=fillmissing([{dq(a)} string(missing) {dq(b)}],"
             f"'constant',{dq(c)});", S([a, c, b]))
    elif kind == 1:
        case("D06", f"fillmissingstrcol-{i}",
             f"y=fillmissing([{dq(a)};string(missing)],'constant',"
             f"{dq(c)});", SCOL([a, c]))
    else:
        case("D06", f"fillmissingstrnone-{i}",
             f"y=fillmissing({str_arr([a, b])},'constant',{dq(c)});",
             S([a, b]))

# ---- S07 mode rejects string arrays (D07 retired step 1409) ----
# غلام: D07 نقص کاذب بود؛ mode رشته‌ای مستند نیست و ردش سبز است
def case_err(cls, label, src):
    global CASES
    CASES += 1
    if cls.startswith("S"):
        GREEN[cls] += 1
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception:
        return
    MISMATCHES.append((cls, label, src, repr(got)[:90],
                       "ERROR (documented)"))
    BY_CLS[cls] += 1


for i in range(36):
    kind = i % 3
    a, b = words(2)
    if a == b:
        b = b + "x"
    if kind == 0:
        case_err("S07", f"modestr-{i}",
                 f"y=mode({str_arr([a, b, a])});")
    elif kind == 1:
        case_err("S07", f"modestrfreq-{i}",
                 f"[m,f]=mode({str_arr([b, a, b, b, a])});y=f;")
    else:
        case_err("S07", f"modestrtie-{i}",
                 f"y=mode({str_arr([a, b])});")

# ---- D08 regexp multiple outputs without output option ----
for i in range(40):
    kind = i % 4
    a, b = words(2)
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    s = f"{a}{n1} {b}{n2}"
    ms = list(re.finditer(r"\d+", s))
    if kind == 0:
        case("D08", f"regexpse-{i}",
             f"[st,en]=regexp({q(s)},'\\d+');y=st;",
             NUMR([m.start() + 1 for m in ms]))
    elif kind == 1:
        case("D08", f"regexpse2-{i}",
             f"[st,en]=regexp({q(s)},'\\d+');y=en;",
             NUMR([m.end() for m in ms]))
    elif kind == 2:
        case("D08", f"regexpset-{i}",
             f"[st,en,tok]=regexp({q(s)},'([a-zA-Z]+)(\\d+)');y=en;",
             NUMR([m.end() for m in
                   re.finditer(r"[A-Za-z]+\d+", s)]))
    else:
        m = ms[0]
        case("D08", f"regexpseonce-{i}",
             f"[st,en]=regexp({q(s)},'\\d+','once');y=[st en];",
             NUMR([m.start() + 1, m.end()]))

# ---- D09 regexprep dynamic ${expression} ----
for i in range(36):
    kind = i % 3
    a, b = words(2)
    n1, n2 = int(rng.integers(1, 50)), int(rng.integers(1, 50))
    s = f"{a}{n1} {b}{n2}"
    if kind == 0:
        case("D09", f"regexprepdyn-{i}",
             f"y=regexprep({q(s)},'\\d+',"
             f"'${{num2str(str2double($0)*2)}}');",
             re.sub(r"\d+", lambda m: str(int(m.group(0)) * 2), s))
    elif kind == 1:
        case("D09", f"regexprepdynupper-{i}",
             f"y=regexprep({q(s)},'[a-z]+','${{upper($0)}}');",
             re.sub(r"[a-z]+", lambda m: m.group(0).upper(), s))
    else:
        case("D09", f"regexprepdynlen-{i}",
             f"y=regexprep({q(s)},'[a-zA-Z]+',"
             f"'${{num2str(length($0))}}');",
             re.sub(r"[A-Za-z]+", lambda m: str(len(m.group(0))), s))

# ---- D10 compose multiple array arguments ----
for i in range(40):
    kind = i % 4
    a, b = words(2)
    n1, n2 = int(rng.integers(0, 100)), int(rng.integers(0, 100))
    if kind == 0:
        case("D10", f"composemulti-{i}",
             f"y=compose('%d-%d',[{n1} {n2}],[{n2+1} {n1+2}]);",
             CELLR([f"{n1}-{n2+1}", f"{n2}-{n1+2}"]))
    elif kind == 1:
        case("D10", f"composemultistr-{i}",
             f"y=compose('%d-%s',[{n1} {n2}],{str_arr([a, b])});",
             CELLR([f"{n1}-{a}", f"{n2}-{b}"]))
    elif kind == 2:
        case("D10", f"composemultiformatstr-{i}",
             f"y=compose(\"%d-%s\",[{n1} {n2}],{str_arr([a, b])});",
             S([f"{n1}-{a}", f"{n2}-{b}"]))
    else:
        case("D10", f"composescalarbc-{i}",
             f"y=compose('%d-%s',{n1},{str_arr([a, b])});",
             CELLR([f"{n1}-{a}", f"{n1}-{b}"]))

# ---- D11 string curly-brace indexing ----
for i in range(36):
    kind = i % 3
    a, b = words(2)
    if kind == 0:
        case("D11", f"curlyscalar-{i}", f"s={dq(a)};y=s{{1}};", a)
    elif kind == 1:
        case("D11", f"curlyarr-{i}",
             f"s={str_arr([a, b])};y=s{{2}};", b)
    else:
        case("D11", f"curlyclass-{i}",
             f"s={str_arr([a, b])};y=class(s{{1}});", "char")

# ---- D12 base2dec/hex2dec/bin2dec char-matrix rows ----
for i in range(36):
    kind = i % 3
    n1, n2 = int(rng.integers(16, 256)), int(rng.integers(16, 256))
    if kind == 0:
        case("D12", f"base2decrows-{i}",
             f"y=base2dec([{q(format(n1, 'x'))};"
             f"{q(format(n2, 'x'))}],16);", NUMC([n1, n2]))
    elif kind == 1:
        case("D12", f"hex2decrows-{i}",
             f"y=hex2dec([{q(format(n1, 'X'))};"
             f"{q(format(n2, 'X'))}]);", NUMC([n1, n2]))
    else:
        m1, m2 = n1 % 32, n2 % 32
        case("D12", f"bin2decrows-{i}",
             f"y=bin2dec([{q(format(m1, '05b'))};"
             f"{q(format(m2, '05b'))}]);", NUMC([m1, m2]))

# ---- D13 strfind on string scalar returns cell ----
for i in range(36):
    kind = i % 3
    a, b = words(2)
    s = a + b + a
    if kind == 0:
        starts = [m.start() + 1 for m in re.finditer("(?=" + a + ")", s)]
        case("D13", f"strfindstr-{i}",
             f"y=strfind({dq(s)},{dq(a)});", NUMR(starts))
    elif kind == 1:
        case("D13", f"strfindstrclass-{i}",
             f"y=class(strfind({dq(s)},{dq(a)}));", "double")
    else:
        case("D13", f"strfindstrnone-{i}",
             f"y=strfind({dq(a)},\"zz\");", ())

# ---- D14 sscanf %[...] scanset ----
for i in range(36):
    kind = i % 3
    a, b = words(2)
    n1 = int(rng.integers(1, 100))
    if kind == 0:
        case("D14", f"sscanfscanset-{i}",
             f"y=sscanf({q(a.lower() + str(n1))},'%[a-z]%d');",
             NUMC([ord(ch) for ch in a.lower()] + [n1]))
    elif kind == 1:
        case("D14", f"sscanfscansetneg-{i}",
             f"y=sscanf({q(a.lower() + str(n1))},'%[^0-9]');",
             NUMC([ord(ch) for ch in a.lower()]))
    else:
        case("D14", f"sscanfscansetwidth-{i}",
             f"y=sscanf({q(a.lower() + b.lower())},'%3[a-z]');",
             NUMC([ord(ch) for ch in (a.lower() + b.lower())[:3]]))

# ---- D15 textscan %q ----
for i in range(36):
    kind = i % 3
    a, b = words(2)
    n1, n2 = int(rng.integers(1, 100)), int(rng.integers(1, 100))
    if kind == 0:
        case("D15", f"textscanq-{i}",
             f"y=textscan({q(chr(34) + a + ' ' + b + chr(34) + ' ' + str(n1))},'%q %d');",
             ("#cell", ((CELLC([a + " " + b]), NUMC([n1])),)))
    elif kind == 1:
        src = (f'"{a} {b}" {n1} "{b} {a}" {n2}')
        case("D15", f"textscanq2-{i}",
             f"y=textscan({q(src)},'%q %d');",
             ("#cell", ((CELLC([a + " " + b, b + " " + a]),
                         NUMC([n1, n2])),)))
    else:
        case("D15", f"textscanqonly-{i}",
             f"y=textscan({q(chr(34) + a + chr(34))},'%q');",
             ("#cell", ((CELLC([a]),),)))

# ---- D16 textwrap undefined ----
for i in range(36):
    a, b, c = words(3)
    width = max(len(a), len(b), len(c)) + 1
    lines, cur = [], ""
    for w in (a, b, c):
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    case("D16", f"textwrap-{i}",
         f"y=textwrap({cell_lit([a + ' ' + b + ' ' + c])},{width});",
         CELLC(lines))

# ---- D17 char-matrix row-wise collapse ----
for i in range(42):
    kind = i % 7
    a, b = words(2)
    lit = f"[{q(a)};{q(b)}]"
    if kind == 0:
        w = max(len(a), len(b))
        case("D17", f"reversecharmat-{i}", f"y=reverse({lit});",
             ("#char", (a.ljust(w)[::-1], b.ljust(w)[::-1])))
    elif kind == 1:
        case("D17", f"uppercharmat-{i}", f"y=upper({lit});",
             CHARMAT([a.upper(), b.upper()]))
    elif kind == 2:
        case("D17", f"lowercharmat-{i}",
             f"y=lower([{q(a.upper())};{q(b.upper())}]);",
             CHARMAT([a.lower(), b.lower()]))
    elif kind == 3:
        case("D17", f"strtrimcharmat-{i}",
             f"y=strtrim([{q(' ' + a + ' ')};{q(' ' + b + ' ')}]);",
             CHARMAT([a, b]))
    elif kind == 4:
        case("D17", f"deblankcharmat-{i}",
             f"y=deblank([{q(a + '  ')};{q(b + ' ')}]);",
             CHARMAT([a, b]))
    elif kind == 5:
        case("D17", f"sprintfcharmat-{i}",
             f"y=sprintf('%s|',{lit});", a + "|" + b + "|")
    else:
        case("D17", f"strlengthcharmat-{i}",
             f"y=strlength({lit});",
             NUMC([max(len(a), len(b))] * 2))

# ---- O01 oracle-uncertain (not defects, not pinned) ----
for i in range(64):
    kind = i % 16
    a, b = words(2)
    if kind == 0:
        case("O01", f"padwidtharr-{i}",
             f"y=pad({str_arr([a, b])},[{len(a)+2} {len(b)+3}]);",
             S([a + "  ", b + "   "]))
    elif kind == 1:
        case("O01", f"insertbeforeposvec-{i}",
             f"y=insertBefore({q(a)},[2 4],'Q');",
             a[:1] + "Q" + a[1:3] + "Q" + a[3:])
    elif kind == 2:
        case("O01", f"containspatignorecase-{i}",
             f"y=contains({q(a.upper())},lettersPattern,"
             f"'IgnoreCase',true);", NUMR([1.0]))
    elif kind == 3:
        case("O01", f"stringpattern-{i}", "y=class(string(digitsPattern));",
             "string")
    elif kind == 4:
        t = a + "xyz"
        case("O01", f"extractposvec-{i}",
             f"y=extract({dq(t)},[1 3]);", S([t[0], t[2]]))
    elif kind == 5:
        case("O01", f"uniquemissdup-{i}",
             f"y=unique([{dq(a)} string(missing) string(missing)]);",
             S([a, None]))
    elif kind == 6:
        case("O01", f"sortdescmiss-{i}",
             f"y=sort([{dq(b)} string(missing) {dq(a)}],'descend');",
             S([None] + sorted([a, b], reverse=True)))
    elif kind == 7:
        case("O01", f"splitlinestrailing-{i}",
             f"y=splitlines({dq(a)}+newline+{dq(b)}+newline);",
             SCOL([a, b]))
    elif kind == 8:
        case("O01", f"uppersharps-{i}", "y=upper('ß');", "SS")
    elif kind == 9:
        case("O01", f"str2doublehex-{i}", "y=str2double('0x10');",
             NUMR([16.0]))
    elif kind == 10:
        case("O01", f"str2doubleunderscore-{i}",
             "y=str2double('1_000');", NUMR([1000.0]))
    elif kind == 11:
        case("O01", f"regexpempty-{i}",
             f"y=regexp({q(a)},'z*','match');", CELLR([""]))
    elif kind == 12:
        case("O01", f"num2strmatpad-{i}", "y=num2str([1 22;333 4]);",
             CHARMAT(["  1  22", "333   4"]))
    elif kind == 13:
        case("O01", f"formattedstruct-{i}",
             "y=contains(formattedDisplayText(struct('a',1)),newline);",
             NUMR([1.0]))
    elif kind == 14:
        case("O01", f"fillmissingprev-{i}",
             f"y=fillmissing([{dq(a)} string(missing)],'previous');",
             S([a, a]))
    else:
        if i % 32 < 16:
            case("O01", f"modecellstr-{i}",
                 f"y=mode({cell_lit([a, b, a])});", CELLR([a]))
        else:
            case("O01", f"composecharformatstrarg-{i}",
                 f"y=compose('%s',{dq(a)});", CELLR([a]))

# ---- D18 wildcardPattern is zero-or-more, not single character ----
for i in range(36):
    kind = i % 6
    a, b = words(2)
    s = a + b
    if kind == 0:
        case("D18", f"wildcardextract-{i}",
             f"y=extract({q(s)},wildcardPattern);",
             CELLC(list(s)))
    elif kind == 1:
        case("D18", f"wildcardcount-{i}",
             f"y=count({q(s)},wildcardPattern);", NUMR([len(s)]))
    elif kind == 2:
        case("D18", f"wildcardmatches-{i}",
             f"y=matches({q(s)},wildcardPattern);", NUMR([0.0]))
    elif kind == 3:
        case("D18", f"wildcardsplit-{i}",
             f"y=split({q(s)},wildcardPattern);",
             CELLC(re.split(".", s)))
    elif kind == 4:
        case("D18", f"wildcardreplace-{i}",
             f"y=replace({q(s)},wildcardPattern,'#');", "#" * len(s))
    else:
        case("D18", f"wildcardmatchesempty-{i}",
             "y=matches('',wildcardPattern);", NUMR([0.0]))

print("by label prefix:")
lab = Counter()
for cls, label, src_, got, want in MISMATCHES:
    lab[(cls, label.rsplit("-", 1)[0])] += 1
for k in sorted(lab):
    print(k, lab[k])

# ---- D19 sscanf %s-only returns char, not numeric codes ----
for i in range(24):
    kind = i % 3
    a, b = words(2)
    if kind == 0:
        case("D19", f"sscanfsonly-{i}",
             f"y=sscanf({q(a + ' ' + b)},'%s');",
             NUMC([ord(ch) for ch in a + b]))
    elif kind == 1:
        case("D19", f"sscanfs2-{i}",
             f"y=sscanf({q(a + ' ' + b)},'%s %s');",
             NUMC([ord(ch) for ch in a + b]))
    else:
        case("D19", f"sscanfsclass-{i}",
             f"y=class(sscanf({q(a)},'%s'));",
             "double")

print(f"cases={CASES} elements={ELEMENTS} mismatches={len(MISMATCHES)}")
print("green:", dict(sorted(GREEN.items())),
      "total", sum(GREEN.values()))
for cls in sorted(BY_CLS):
    print(cls, BY_CLS[cls])
seen = set()
for cls, label, src, got, want in MISMATCHES:
    if cls not in seen:
        seen.add(cls)
        print(f"first {cls}: {src} got={got} want={want}")


