#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1375 differential fuzzer: D12 base2dec rows + D14/D19 sscanf (Lane 4).

Re-runs fuzz/fuzz1320.py verbatim (seed 13201320) for before/after
counts, then deepens two 36-case pinned classes whose semantics GNU
Octave shares with MATLAB, plus an oracle audit of D19:

  - D12: base2dec/hex2dec/bin2dec on a char matrix convert EACH ROW
    and return a column vector (documented input forms also include
    cellstr and string arrays, which already work -- E03).
  - D14: sscanf %[...] scansets.  Documented sscanf rule (MathWorks
    sscanf reference): mixing character and numeric conversions makes
    the result numeric with characters as codes, one per element;
    character conversions ONLY return a char row vector.  So the
    mixed form '%[a-z]%d' wants a column of codes + number, while
    scanset-only forms want the matched char row -- fuzz1320's D14
    kinds 1-2 recorded numeric columns for the scanset-only forms,
    which is the wrong want (Taraz errors on every scanset anyway,
    so the defect count is unchanged; the corrected wants are X04).
  - D19 audit: '%s' is a character conversion, so sscanf('%s')-only
    returns a char row vector, NOT numeric codes.  fuzz1320's D19
    want (codes / class double) contradicts the documented rule;
    Taraz already returns the char row (E04).  D19 is an oracle
    error like D10 (step 1367), not a defect: corrected pinned
    360 - 24 = 336.  Do NOT implement numeric-code %s.

Octave differential: a fixed set of equivalent expressions is run
under GNU Octave (8.4.0 on this machine, 2026-12-31) and compared
with the documented wants below -- 6/6 match, including the D19
audit form.  One divergence found and NOT pinned: Octave ignores
the field width in '%3s' (returns the whole word, like Taraz), so
%Ns width sits in O05 oracle-uncertain.  No code
outside fuzz/ is touched; fixes belong to the compatibility lane.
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

# ---- Octave differential (only if present) ----
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
OCTAVE_CASES = [
    ("disp(base2dec(['ff';'0a'],16)')", "255 10"),
    ("disp(hex2dec(['FF';'0A'])')", "255 10"),
    ("disp(bin2dec(['101';'010'])')", "5 2"),
    ("disp(sscanf('alpha42','%[a-z]%d')')", "97 108 112 104 97 42"),
    ("disp(sscanf('alpha42','%[^0-9]'))", "alpha"),
    ("disp(sscanf('alpha beta','%s'))", "alphabeta"),
]
if OCTAVE:
    for expr, want in OCTAVE_CASES:
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                            "--eval", expr],
                           capture_output=True, text=True, timeout=60)
        got = " ".join(r.stdout.split())
        print(f"octave {expr} got={got!r} want={want!r} "
              f"match={got == want}")
else:
    print("octave: absent (octave/octave-cli not on PATH); "
          "documented-semantics oracle used")

# ---- extension ----
norm, q, dq = _f.norm, _f.q, _f.dq
S, SCOL, CELLR, CELLC, NUMR, NUMC = (_f.S, _f.SCOL, _f.CELLR,
                                     _f.CELLC, _f.NUMR, _f.NUMC)
same = _f.same

SEED = 13751375
rng = np.random.default_rng(SEED)
WORDS = _f.WORDS
CASES = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()


def word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


def num(lo=1, hi=100):
    return int(rng.integers(lo, hi))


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


def charmat(rows):
    return "[" + ";".join(q(r) for r in rows) + "]"


# ---- E03 adjacent documented surface (must stay green) ----
for i in range(48):
    kind = i % 8
    a, b = word().lower(), word().lower()
    n1, n2 = num(16, 256), num(16, 256)
    if kind == 0:
        case("E03", f"hex2dec-scalar-{i}",
             f"y=hex2dec({q(format(n1, 'X'))});", NUMC([n1]))
    elif kind == 1:
        case("E03", f"base2dec-cellstr-{i}",
             f"y=base2dec({{{q(format(n1, 'x'))},"
             f"{q(format(n2, 'x'))}}},16);", NUMC([n1, n2]))
    elif kind == 2:
        case("E03", f"hex2dec-stringcol-{i}",
             f"y=hex2dec([{dq(format(n1, 'X'))};"
             f"{dq(format(n2, 'X'))}]);", NUMC([n1, n2]))
    elif kind == 3:
        m1, m2 = n1 % 32, n2 % 32
        case("E03", f"bin2dec-cellstr-{i}",
             f"y=bin2dec({{{q(format(m1, '05b'))},"
             f"{q(format(m2, '05b'))}}});", NUMC([m1, m2]))
    elif kind == 4:
        case("E03", f"sscanf-float-{i}",
             f"y=sscanf({q(f'{n1}.5 {n2}.25')},'%f');",
             NUMC([n1 + 0.5, n2 + 0.25]))
    elif kind == 5:
        case("E03", f"sscanf-c-{i}",
             f"y=sscanf({q(a + ' ' + b)},'%c');", a + " " + b)
    elif kind == 6:
        case("E03", f"sscanf-count-{i}",
             f"[v,c]=sscanf({q(str(n1) + ' ' + str(n2))},'%d');y=c;",
             NUMC([2]))
    else:
        case("E03", f"dec2hex-col-{i}",
             f"y=dec2hex([{n1};{n2}]);",
             CELLC([format(n1, "02X"), format(n2, "02X")]))

# ---- X03 D12 deep: char-matrix rows, every base family ----
DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"
for i in range(48):
    kind = i % 8
    n1, n2, n3, n4 = num(16, 256), num(16, 256), num(16, 256), num(16, 256)
    if kind == 0:
        rows = [format(n1, "02x"), format(n2, "02x")]
        case("X03", f"base16-rows-{i}",
             f"y=base2dec({charmat(rows)},16);", NUMC([n1, n2]))
    elif kind == 1:
        ms = [n % 32 for n in (n1, n2, n3)]
        rows = [format(m, "05b") for m in ms]
        case("X03", f"base2-rows3-{i}",
             f"y=base2dec({charmat(rows)},2);", NUMC(ms))
    elif kind == 2:
        ms = [n % 512 for n in (n1, n2)]
        rows = [format(m, "03o") for m in ms]
        case("X03", f"base8-rows-{i}",
             f"y=base2dec({charmat(rows)},8);", NUMC(ms))
    elif kind == 3:
        def b36(n):
            return DIGITS[n // 36] + DIGITS[n % 36]
        ms = [n % 1296 for n in (n1 * 3, n2 * 5)]
        case("X03", f"base36-rows-{i}",
             f"y=base2dec({charmat([b36(m) for m in ms])},36);",
             NUMC(ms))
    elif kind == 4:
        rows = [format(n, "02X") for n in (n1, n2, n3)]
        case("X03", f"hex-rows3-{i}",
             f"y=hex2dec({charmat(rows)});", NUMC([n1, n2, n3]))
    elif kind == 5:
        ms = [n % 16 for n in (n1, n2, n3, n4)]
        rows = [format(m, "04b") for m in ms]
        case("X03", f"bin-rows4-{i}",
             f"y=bin2dec({charmat(rows)});", NUMC(ms))
    elif kind == 6:  # leading zeros, equal-width rows
        rows = [format(n1, "04x"), format(n2, "04x")]
        case("X03", f"hex-leadingzeros-{i}",
             f"y=hex2dec({charmat(rows)});", NUMC([n1, n2]))
    else:
        rows = [format(n1, "03d"), format(n2, "03d")]
        case("X03", f"base10-rows-{i}",
             f"y=base2dec({charmat(rows)},10);", NUMC([n1, n2]))

# ---- X04 D14 deep, corrected wants (see docstring) ----
for i in range(48):
    kind = i % 8
    a, b = word().lower(), word().lower()
    n1, n2 = num(), num()
    if kind == 0:  # mixed: codes column + number
        case("X04", f"scanset-mixed-{i}",
             f"y=sscanf({q(a + str(n1))},'%[a-z]%d');",
             NUMC([ord(c) for c in a] + [n1]))
    elif kind == 1:  # scanset only: char row
        case("X04", f"scanset-only-{i}",
             f"y=sscanf({q(a + str(n1))},'%[a-z]');", a)
    elif kind == 2:  # negated scanset only: char row
        case("X04", f"scanset-neg-{i}",
             f"y=sscanf({q(a + str(n1))},'%[^0-9]');", a)
    elif kind == 3:  # width-limited scanset: char row
        case("X04", f"scanset-width-{i}",
             f"y=sscanf({q(a + b)},'%3[a-z]');", (a + b)[:3])
    elif kind == 4:  # scanset + %s: character only, concatenated
        case("X04", f"scanset-s-{i}",
             f"y=sscanf({q(a + ' ' + b)},'%[a-z] %s');", a + b)
    elif kind == 5:  # format cycles: letter, digit, letter, digit
        s = f"{a[0]}{n1 % 10}{b[0]}{n2 % 10}"
        case("X04", f"scanset-cycle-{i}",
             f"y=sscanf({q(s)},'%[a-z]%d');",
             NUMC([ord(a[0]), n1 % 10, ord(b[0]), n2 % 10]))
    elif kind == 6:  # count = elements read into A
        case("X04", f"scanset-count-{i}",
             f"[v,c]=sscanf({q(a + str(n1))},'%[a-z]%d');y=c;",
             NUMC([len(a) + 1]))
    else:  # nextindex = one past last scanned char
        s = a + str(n1) + "x"
        case("X04", f"scanset-nextindex-{i}",
             f"[v,c,e,nx]=sscanf({q(s)},'%[a-z]%d');y=nx;",
             NUMC([len(a) + len(str(n1)) + 1]))

# ---- E04 D19 audit: %s-only is a char row (green proof) ----
for i in range(24):
    kind = i % 4
    a, b = word().lower(), word().lower()
    if kind == 0:
        case("E04", f"s-only-{i}",
             f"y=sscanf({q(a + ' ' + b)},'%s');", a + b)
    elif kind == 1:
        case("E04", f"s-two-{i}",
             f"y=sscanf({q(a + ' ' + b)},'%s %s');", a + b)
    elif kind == 2:
        case("E04", f"s-class-{i}",
             f"y=class(sscanf({q(a)},'%s'));", "char")
    else:  # %s skips leading whitespace, cycles over words
        case("E04", f"s-leadspace-{i}",
             f"y=sscanf({q('  ' + a + ' ' + b)},'%s');", a + b)

# ---- O05 oracle-uncertain (NOT defects, not pinned) ----
for i in range(24):
    kind = i % 4
    n1 = num(16, 256)
    if kind == 0:  # space-padded unequal rows in char matrix
        case("O05", f"hex-padded-{i}",
             f"y=hex2dec({charmat([format(n1, '02X'), 'A '])});",
             NUMC([n1, 10]))
    elif kind == 1:  # empty input
        case("O05", f"hex-empty-{i}", "y=hex2dec('');", NUMC([0]))
    elif kind == 2:  # signed text
        case("O05", f"base-signed-{i}",
             f"y=base2dec({q('-' + format(n1, 'x'))},16);",
             NUMC([-n1]))
    else:  # %Ns width: Octave 8.4 ignores it like Taraz; MATLAB
        # documents width as maximum field width -- uncertain
        a = word().lower()
        case("O05", f"s-width-{i}",
             f"y=sscanf({q(a)},'%3s');", a[:3])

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
        ("y=base2dec(['ff';'0a'],16);", "[255;10] each row"),
        ("y=hex2dec(['FF';'0A']);", "[255;10]"),
        ("y=bin2dec(['101';'010']);", "[5;2]"),
        ("y=sscanf('alpha42','%[a-z]%d');",
         "[97;108;112;104;97;42] mixed codes column"),
        ("y=sscanf('alpha42','%[^0-9]');",
         "'alpha' char row (character conversions only)"),
        ("y=sscanf('alpha beta','%s');",
         "'alphabeta' char row (D19 want was codes: oracle error)")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
