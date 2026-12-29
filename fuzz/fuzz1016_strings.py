#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1016 differential fuzzer: string/text functions (Lane 2).

Family: strfind / strrep / replace / erase / count, strcmp / strcmpi /
strncmp / strncmpi, startsWith / endsWith / contains (+IgnoreCase),
extractBefore / extractAfter, split / strsplit, join / strjoin,
upper / lower / strtrim / deblank / strcat / strlength, sprintf formats,
cellstr broadcasting, error cases.

Oracle: documented MATLAB semantics implemented independently in Python:
  - strfind finds OVERLAPPING occurrences, 1-based row vector, [] if none;
    cellstr input -> cell array of index vectors, same shape.
  - strrep/replace/erase: non-overlapping left-to-right; count likewise
    non-overlapping.
  - strcmp family: exact (trailing spaces significant), case variants;
    strncmp compares first n chars, false if either string shorter than n
    unless both equal within n... (both shorter and equal -> true only if
    lengths equal; MATLAB: strncmp('ab','ab',5)=true, ('ab','abc',5)=false).
  - startsWith/endsWith/contains: pattern may be cellstr (any-match);
    IgnoreCase name-value; empty pattern matches (starts/contains true).
  - extractBefore/After: first occurrence of boundary; not found -> '';
    numeric position k: before = chars 1..k-1, after = chars k+1..end.
  - split: delimiter kept as separator, consecutive delimiters yield ''
    pieces, column cellstr for char input; default whitespace delimiter
    collapses runs and drops leading/trailing empties.
  - strsplit: CollapseDelimiters=true by default (runs collapse, no
    empty pieces); false keeps empties; row cellstr.
  - join/strjoin: delimiter between elements; join default delimiter is
    a space; strjoin default is a space too.
  - strcat: trailing spaces of CHAR inputs are removed; trailing spaces
    of STRING inputs are preserved (documented distinction).
  - strtrim: both ends, all whitespace; deblank: trailing blanks only.
  - sprintf: C-style conversions, format recycled over vector args in
    column-major order, %% literal, \\n \\t escapes in format, Inf/NaN
    spelled 'Inf'/'NaN' for %f/%e/%g.
Unverified (probed, not counted): sprintf %d of non-integer (round vs
truncate), %u of negative, positional %n$, strncmp n=0, empty-pattern
strfind/strrep, join cellstr result type, deblank of trailing tab.
Octave is not on this machine; no Octave oracle this step.
"""
import random

import numpy as np

import mr

SEED = 10161016
rng = random.Random(SEED)
stats = {}
mismatches = []
unverified = []


def rec(section, cases, bad):
    c, b = stats.get(section, (0, 0))
    stats[section] = (c + cases, b + bad)


def run(src):
    return mr.run_source(src).env


def lit(s):
    return "'" + s.replace("'", "''") + "'"


def slit(s):
    return '"' + s.replace('"', '""') + '"'


def cell_lit(items):
    return "{" + ",".join(lit(x) for x in items) + "}"


def norm(v):
    """Normalize an env value to a comparable Python structure."""
    if isinstance(v, str):
        return ("char", v)
    if isinstance(v, bool):
        return ("bool", v)
    if isinstance(v, (int, float)):
        return ("num", float(v))
    if isinstance(v, np.ndarray):
        if v.size == 0:
            return ("empty", v.shape)
        if v.dtype == bool:
            return ("bools", v.shape, tuple(bool(x) for x in v.ravel(order="F")))
        return ("nums", v.shape, tuple(float(x) for x in v.ravel(order="F")))
    name = type(v).__name__
    if name in ("CellArray", "StringArray"):
        data = v.data
        rows = []
        for row in data:
            if isinstance(row, list):
                rows.append(tuple(norm(x) for x in row))
            else:
                rows.append((norm(row),))
        return (name, tuple(rows))
    return ("other:" + name, repr(v)[:80])


def check(section, src, expected):
    """expected: normalized structure, or ('error',) if MATLAB errors."""
    try:
        got = norm(run(src).get("a"))
    except Exception as e:
        got = ("error", type(e).__name__)
    if expected == ("error",):
        ok = got[0] == "error"
    else:
        ok = got == expected
    rec(section, 1, 0 if ok else 1)
    if not ok:
        mismatches.append((section, src, expected, got))
    return ok


def probe(src, note):
    try:
        got = norm(run(src).get("a"))
    except Exception as e:
        got = ("error", type(e).__name__, str(e)[:80])
    unverified.append((src, note, got))


ALPHA = "abABcC ,;-_xX09"


def rstr(maxlen=10, alpha=ALPHA):
    return "".join(rng.choice(alpha) for _ in range(rng.randrange(maxlen + 1)))


def rpat(s=None):
    if s and rng.random() < 0.6 and len(s) >= 1:
        i = rng.randrange(len(s))
        return s[i:i + rng.randrange(1, 4)]
    return "".join(rng.choice("abABc ,x") for _ in range(rng.randrange(1, 4)))


# ---------- strfind / count / strrep / replace / erase ----------
for _ in range(70):
    s, p = rstr(12), None
    p = rpat(s)
    idx = []
    start = 0
    while True:
        j = s.find(p, start)
        if j < 0:
            break
        idx.append(float(j + 1))
        start = j + 1  # overlapping
    exp = ("nums", (1, len(idx)), tuple(idx)) if idx else ("empty", (0, 0))
    check("strfind", f"a=strfind({lit(s)},{lit(p)})", exp)
    # count: non-overlapping
    check("count", f"a=count({lit(s)},{lit(p)})", ("nums", (1, 1), (float(s.count(p)),)))
    new = rstr(3, "abXY ")
    check("strrep", f"a=strrep({lit(s)},{lit(p)},{lit(new)})",
          ("char", s.replace(p, new)))
    check("replace", f"a=replace({lit(s)},{lit(p)},{lit(new)})",
          ("char", s.replace(p, new)))
    check("erase", f"a=erase({lit(s)},{lit(p)})", ("char", s.replace(p, "")))

# overlapping fixed witnesses
check("strfind", "a=strfind('aaa','aa')", ("nums", (1, 2), (1.0, 2.0)))
check("count", "a=count('aaa','aa')", ("nums", (1, 1), (1.0,)))

# ---------- strcmp family ----------
for _ in range(60):
    s = rstr(8)
    t = s if rng.random() < 0.3 else (s.swapcase() if rng.random() < 0.3 else rstr(8))
    check("strcmp", f"a=strcmp({lit(s)},{lit(t)})",
          ("bools", (1, 1), (s == t,)))
    check("strcmpi", f"a=strcmpi({lit(s)},{lit(t)})",
          ("bools", (1, 1), (s.lower() == t.lower(),)))
    n = rng.randrange(1, 10)
    exp = s[:n] == t[:n] and not (len(s) < n or len(t) < n) or (s == t)
    # MATLAB: true iff first n equal and (both len>=n or strings identical)
    exp = (s[:n] == t[:n]) and (min(len(s), len(t)) >= n or s == t)
    check("strncmp", f"a=strncmp({lit(s)},{lit(t)},{n})",
          ("bools", (1, 1), (bool(exp),)))
    expl = (s.lower()[:n] == t.lower()[:n]) and \
        (min(len(s), len(t)) >= n or s.lower() == t.lower())
    check("strncmpi", f"a=strncmpi({lit(s)},{lit(t)},{n})",
          ("bools", (1, 1), (bool(expl),)))
check("strcmp", "a=strcmp('a ','a')", ("bools", (1, 1), (False,)))
check("strncmp", "a=strncmp('ab','ab',5)", ("bools", (1, 1), (True,)))
check("strncmp", "a=strncmp('ab','abc',5)", ("bools", (1, 1), (False,)))

# ---------- startsWith / endsWith / contains ----------
for _ in range(60):
    s = rstr(10)
    p = rpat(s)
    ic = rng.random() < 0.4
    opt = ",'IgnoreCase',true" if ic else ""
    ss, pp = (s.lower(), p.lower()) if ic else (s, p)
    check("startsWith", f"a=startsWith({lit(s)},{lit(p)}{opt})",
          ("bools", (1, 1), (ss.startswith(pp),)))
    check("endsWith", f"a=endsWith({lit(s)},{lit(p)}{opt})",
          ("bools", (1, 1), (ss.endswith(pp),)))
    check("contains", f"a=contains({lit(s)},{lit(p)}{opt})",
          ("bools", (1, 1), (pp in ss,)))
# cellstr pattern = any-match
for _ in range(25):
    s = rstr(10)
    pats = [rpat(s) for _ in range(rng.randrange(1, 4))]
    check("contains-cellpat",
          f"a=contains({lit(s)},{cell_lit(pats)})",
          ("bools", (1, 1), (any(p in s for p in pats),)))
    check("startsWith-cellpat",
          f"a=startsWith({lit(s)},{cell_lit(pats)})",
          ("bools", (1, 1), (any(s.startswith(p) for p in pats),)))
check("startsWith", "a=startsWith('abc','')", ("bools", (1, 1), (True,)))
check("contains", "a=contains('abc','')", ("bools", (1, 1), (True,)))

# ---------- extractBefore / extractAfter ----------
for _ in range(50):
    s = rstr(10, "abcXYZ ,")
    p = rpat(s)
    j = s.find(p)
    check("extractBefore", f"a=extractBefore({lit(s)},{lit(p)})",
          ("char", s[:j] if j >= 0 else ""))
    check("extractAfter", f"a=extractAfter({lit(s)},{lit(p)})",
          ("char", s[j + len(p):] if j >= 0 else ""))
for _ in range(20):
    s = rstr(8, "abcdef")
    if not s:
        continue
    k = rng.randrange(1, len(s) + 1)
    check("extractBefore-pos", f"a=extractBefore({lit(s)},{k})",
          ("char", s[:k - 1]))
    check("extractAfter-pos", f"a=extractAfter({lit(s)},{k})",
          ("char", s[k:]))

# ---------- split / strsplit ----------
for _ in range(50):
    parts = [rstr(4, "abcXY") for _ in range(rng.randrange(1, 5))]
    d = rng.choice([",", ";", "-", "ab"])
    s = d.join(parts)
    if rng.random() < 0.3:
        s = d + s
    if rng.random() < 0.3:
        s = s + d
    exp_pieces = s.split(d)
    check("split", f"a=split({lit(s)},{lit(d)})",
          ("CellArray", tuple((("char", x),) for x in exp_pieces)))
    # strsplit default CollapseDelimiters=true: runs of the delimiter
    # count as ONE separator (interior empties vanish).  Whether a
    # leading/trailing delimiter leaves an empty end piece is NOT
    # verified against MATLAB here; oracle keeps end pieces (literal
    # reading of the documented definition) and notes flag it.
    import re as _re
    collapsed = _re.split('(?:' + _re.escape(d) + ')+', s)
    check("strsplit", f"a=strsplit({lit(s)},{lit(d)})",
          ("CellArray", (tuple(("char", x) for x in collapsed),)))
    check("strsplit-nocollapse",
          f"a=strsplit({lit(s)},{lit(d)},'CollapseDelimiters',false)",
          ("CellArray", (tuple(("char", x) for x in exp_pieces),)))
for _ in range(25):
    words = [rstr(4, "abcXY") or "q" for _ in range(rng.randrange(1, 4))]
    s = (" " * rng.randrange(1, 3)).join(words)
    if rng.random() < 0.4:
        s = "  " + s + " "
    check("split-ws", f"a=split({lit(s)})",
          ("CellArray", tuple((("char", x),) for x in words)))
    ws_pieces = words[:]
    if s.startswith(" "):
        ws_pieces = [""] + ws_pieces
    if s.endswith(" "):
        ws_pieces = ws_pieces + [""]
    check("strsplit-ws", f"a=strsplit({lit(s)})",
          ("CellArray", (tuple(("char", x) for x in ws_pieces),)))

# ---------- join / strjoin ----------
for _ in range(40):
    items = [rstr(4, "abcXY ") for _ in range(rng.randrange(1, 5))]
    d = rng.choice(["-", ",", " ", "", "--"])
    check("strjoin", f"a=strjoin({cell_lit(items)},{lit(d)})",
          ("char", d.join(items)))
    check("join-string",
          "a=join([" + " ".join(slit(x) for x in items) + f"],{lit(d)})",
          ("StringArray", ((("char", d.join(items)),),)))
check("strjoin", "a=strjoin({'a','b'})", ("char", "a b"))
check("join-string", 'a=join(["a" "b"])', ("StringArray", ((("char", "a b"),),)))

# ---------- upper/lower/strtrim/deblank/strcat/strlength ----------
for _ in range(50):
    s = rstr(10)
    check("upper", f"a=upper({lit(s)})", ("char", s.upper()))
    check("lower", f"a=lower({lit(s)})", ("char", s.lower()))
    check("strlength", f"a=strlength({lit(s)})",
          ("nums", (1, 1), (float(len(s)),)))
    padded = " " * rng.randrange(3) + s + " " * rng.randrange(3)
    check("strtrim", f"a=strtrim({lit(padded)})", ("char", padded.strip()))
    check("deblank", f"a=deblank({lit(padded)})", ("char", padded.rstrip(" ")))
for _ in range(30):
    a, b = rstr(5), rstr(5)
    check("strcat-char", f"a=strcat({lit(a)},{lit(b)})",
          ("char", a.rstrip(" ") + b.rstrip(" ")))
    check("strcat-string", f"a=strcat({slit(a)},{slit(b)})",
          ("StringArray", ((("char", a + b),),)))
check("strtrim", "a=strtrim(sprintf('\\t x \\n'))", ("char", "x"))
# strcat cellstr: documented input class; trailing spaces of char
# elements removed elementwise, char scalar broadcasts.
for _ in range(10):
    xs = [rstr(4) for _ in range(rng.randrange(1, 4))]
    ys = [rstr(4) for _ in range(len(xs))]
    check("strcat-cell",
          f"a=strcat({cell_lit(xs)},{cell_lit(ys)})",
          ("CellArray", (tuple(("char", x.rstrip(" ") + y.rstrip(" "))
                                for x, y in zip(xs, ys)),)))

# ---------- cellstr broadcasting ----------
for _ in range(30):
    items = [rstr(8) for _ in range(rng.randrange(1, 5))]
    p = rpat(items[0])
    check("upper-cell", f"a=upper({cell_lit(items)})",
          ("CellArray", (tuple(("char", x.upper()) for x in items),)))
    check("strcmp-cell", f"a=strcmp({cell_lit(items)},{lit(p)})",
          ("bools", (1, len(items)), tuple(x == p for x in items)))
    check("contains-cell", f"a=contains({cell_lit(items)},{lit(p)})",
          ("bools", (1, len(items)), tuple(p in x for x in items)))
    check("strrep-cell",
          f"a=strrep({cell_lit(items)},{lit(p)},'Z')",
          ("CellArray", (tuple(("char", x.replace(p, "Z")) for x in items),)))
    exp_cells = []
    for x in items:
        idx, start = [], 0
        while True:
            j = x.find(p, start)
            if j < 0:
                break
            idx.append(float(j + 1))
            start = j + 1
        exp_cells.append(("nums", (1, len(idx)), tuple(idx)) if idx
                         else ("empty", (0, 0)))
    check("strfind-cell", f"a=strfind({cell_lit(items)},{lit(p)})",
          ("CellArray", (tuple(exp_cells),)))

# ---------- sprintf ----------
sprintf_cases = [
    ("a=sprintf('%d',42)", "42"),
    ("a=sprintf('%5d|',42)", "   42|"),
    ("a=sprintf('%-5d|',42)", "42   |"),
    ("a=sprintf('%05d',42)", "00042"),
    ("a=sprintf('%+d',42)", "+42"),
    ("a=sprintf('% d',42)", " 42"),
    ("a=sprintf('%x',255)", "ff"),
    ("a=sprintf('%X',255)", "FF"),
    ("a=sprintf('%#x',255)", "0xff"),
    ("a=sprintf('%o',8)", "10"),
    ("a=sprintf('%f',1.5)", "1.500000"),
    ("a=sprintf('%.2f',1.005)", "1.00"),  # binary repr rounds down in C too
    ("a=sprintf('%e',12345.678)", "1.234568e+04"),
    ("a=sprintf('%E',12345.678)", "1.234568E+04"),
    ("a=sprintf('%g',0.00001234)", "1.234e-05"),
    ("a=sprintf('%g',100000)", "100000"),
    ("a=sprintf('%g',1000000)", "1e+06"),
    ("a=sprintf('%.3g',3.14159)", "3.14"),
    ("a=sprintf('%s','hi')", "hi"),
    ("a=sprintf('%10s|','hi')", "        hi|"),
    ("a=sprintf('%-10s|','hi')", "hi        |"),
    ("a=sprintf('%.2s','hello')", "he"),
    ("a=sprintf('%c',65)", "A"),
    ("a=sprintf('100%%')", "100%"),
    ("a=sprintf('%d-%s-%0.1f',3,'x',2.25)", "3-x-2.2"),
    ("a=sprintf('%d ',[1 2 3])", "1 2 3 "),
    ("a=sprintf('%d ',[1 2;3 4])", "1 3 2 4 "),  # column-major recycling
    ("a=sprintf('%f',Inf)", "Inf"),
    ("a=sprintf('%f',-Inf)", "-Inf"),
    ("a=sprintf('%f',NaN)", "NaN"),
    ("a=sprintf('%e',Inf)", "Inf"),
    ("a=sprintf('%E',Inf)", "Inf"),
    ("a=sprintf('%g',NaN)", "NaN"),
    ("a=sprintf('%10f|',Inf)", "       Inf|"),
    ("a=sprintf('%-10f|',-Inf)", "-Inf      |"),
    ("a=sprintf('a\\nb')", "a\nb"),
    ("a=sprintf('a\\tb')", "a\tb"),
    ("a=sprintf('%i',-7)", "-7"),
    ("a=sprintf('%u',7)", "7"),
    ("a=sprintf('%5.2f|',3.14159)", " 3.14|"),
    ("a=sprintf('%08.3f',-1.5)", "-001.500"),
    ("a=sprintf('%s %s','a','b')", "a b"),
    ("a=sprintf('%d',true)", "1"),
]
for src, exp in sprintf_cases:
    check("sprintf", src, ("char", exp))
for _ in range(40):
    v = rng.randrange(-10**6, 10**6)
    fmt = rng.choice(["%d", "%8d", "%-8d", "%08d", "%+d", "%x", "%X", "%o"])
    py = {"%d": "%d", "%8d": "%8d", "%-8d": "%-8d", "%08d": "%08d",
          "%+d": "%+d", "%x": "%x", "%X": "%X", "%o": "%o"}[fmt]
    if fmt in ("%x", "%X", "%o") and v < 0:
        continue  # MATLAB %x of negative: two's complement, unverified here
    check("sprintf-rand", f"a=sprintf('{fmt}',{v})", ("char", py % v))
for _ in range(40):
    v = rng.uniform(-1000, 1000)
    fmt = rng.choice(["%f", "%.2f", "%10.3f", "%e", "%.4e", "%g", "%.6g"])
    check("sprintf-randf", f"a=sprintf('{fmt}',{v!r})", ("char", fmt % v))

# ---------- error cases (MATLAB errors) ----------
for src in [
    "a=strcmp('a',1)",
    "a=strfind(1,'a')",
    "a=upper(1)",
    "a=split(1,',')",
    "a=strncmp('a','a',-1)",
    "a=startsWith('a',1)",
    "a=contains('abc',1)",
    "a=strrep('abc',1,'x')",
    "a=join([1 2],'-')",
    "a=extractBefore('abc',0)",
    "a=extractBefore('abc',10)",
]:
    check("errors", src, ("error",))

# ---------- unverified probes (not counted) ----------
for src, note in [
    ("a=sprintf('%d',3.7)", "%d non-integer round vs truncate"),
    ("a=sprintf('%d',3.5)", "%d .5 rounding mode"),
    ("a=sprintf('%u',-1)", "%u negative"),
    ("a=sprintf('%x',-1)", "%x negative"),
    ("a=sprintf('%2$s %1$s','a','b')", "positional specifiers"),
    ("a=strncmp('a','b',0)", "strncmp n=0"),
    ("a=strfind('abc','')", "strfind empty pattern"),
    ("a=strrep('abc','','x')", "strrep empty old"),
    ("a=join({'a','b'},'-')", "join cellstr result type"),
    ("a=deblank(sprintf('x\\t'))", "deblank trailing tab"),
    ("a=sprintf('%d','a')", "sprintf %d of char"),
    ("a=split('a,b',',')", "split char result type (counted as cell above)"),
    ("a=extractBefore(\"hello\",\"x\")", "extractBefore string not-found"),
    ("a=strlength({'ab','c'})", "strlength cellstr"),
    ("a=count('abc','')", "count empty pattern"),
    ("a=erase('abc','')", "erase empty pattern"),
    ("a=strsplit(',a,',',')", "strsplit end pieces (oracle keeps)"),
    ("a=strsplit(' a b ')", "strsplit whitespace end pieces"),
]:
    probe(src, note)

if __name__ == "__main__":
    total = sum(c for c, _ in stats.values())
    bad = sum(b for _, b in stats.values())
    print(f"seed={SEED} cases={total} mismatches={bad}")
    for sec in sorted(stats):
        c, b = stats[sec]
        print(f"  {sec}: {c} cases, {b} mismatches")
    print("\n--- mismatches ---")
    for sec, src, exp, got in mismatches:
        print(f"[{sec}] {src}\n    expected {exp}\n    got      {got}")
    print("\n--- unverified probes ---")
    for src, note, got in unverified:
        print(f"{src}  ({note}) => {got}")
