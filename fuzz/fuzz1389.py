#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1389 differential fuzzer: D09 regexprep dynamic ${...} (Lane 4).

Re-runs fuzz/fuzz1320.py verbatim (seed 13201320) for before/after
counts, then deepens the 36-case pinned class D09 and audits its
oracle against the documented MathWorks regexprep semantics
(help/matlab/ref/regexprep.html, read this run):

  Replacement operators documented: $& or $0 (whole match), $`
  (text before match), $' (text after match), $N (Nth token),
  $<name> (named token), ${cmd} (output of executing MATLAB
  command cmd).  Escape operators in replacement: \\n etc. and
  \\char for a literal special character.  Options documented:
  'all'/'once'/N (Nth occurrence), 'matchcase' (default) /
  'ignorecase' / 'preservecase' (ignore case while matching,
  preserve case structure of matched text), 'noemptymatch' /
  'emptymatch', 'dotall'/'dotexceptnewline', 'stringanchors' /
  'lineanchors', 'literalspacing'/'freespacing',
  'nowarnings'/'warnings'.  Worked dynamic example in the doc:
  regexprep('here are two sentences. neither is capitalized.',
  '(^|\\.)\\s*.', '${upper($0)}') capitalises sentence starts.

Oracle audit findings (classification in the note):
  - D09 want was right: ${cmd} is documented and Taraz reads the
    whole ${...} as a named group and errors.  Real defect (X06).
  - fuzz1320 S04 green used ${name} for named tokens; that form is
    NOT in the documented operator table (named is $<name>), so
    S04 green was oracle error masking a real defect: Taraz leaves
    $<name> literal.  ${name} itself is oracle-uncertain (O07):
    as a dynamic command it would execute the bare name.
  - Adjacent documented operators $&, $`, $', \\$, \\n are left
    literal by Taraz (X07, real defects); $$ is undocumented
    (O07, Taraz expands it to $, Octave leaves $$).
  - Case options: 'matchcase' is rejected as unknown and
    'preservecase' alone does not ignore case while matching
    (documented example 'may'->'april' fails); 'all', numeric N,
    'freespacing', 'literalspacing', 'nowarnings' are also
    rejected (X08, real defects).  'ignorecase', 'once',
    'emptymatch' work (E06 green).

Octave differential: GNU Octave 8.4.0 regexprep does NOT evaluate
${cmd} (it substitutes $0 inside the braces and leaves the rest
literal), leaves $<name>/${name}/$&/$`/$' literal, and rejects
'preservecase' and numeric N; it agrees with MATLAB on $0, $N,
\\$ escape, 'matchcase', and emptymatch default/explicit.  So
Octave divergence on dynamic replacement is expected and is not
evidence against the documented MATLAB want.  No code outside
fuzz/ is touched; the fix belongs to the compatibility lane.
"""
import contextlib
import importlib.util
import io
import re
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
# (MATLAB expression, documented MATLAB want as disp() text)
OCTAVE_CASES = [
    (r"regexprep('a1b2','\d+','${num2str(str2double($0)*2)}')",
     "a2b4"),                                     # dynamic: diverges
    (r"regexprep('abc def','[a-z]+','${upper($0)}')",
     "ABC DEF"),                                  # dynamic: diverges
    (r"regexprep('a1b2','\d+','[$0]')", "a[1]b[2]"),
    (r"regexprep('a1b2','([a-z])(\d)','$2$1')", "1a2b"),
    (r"regexprep('a1','(?<L>[a-z])(?<D>\d)','$<D>-$<L>')",
     "1-a"),                                      # named: diverges
    (r"regexprep('a1b2','\d+','[$&]')", "a[1]b[2]"),   # diverges
    (r"regexprep('a1','\d','\$')", "a$"),
    (r"regexprep('HELLO hello Hello','hello','bye','preservecase')",
     "BYE bye Bye"),                              # diverges (error)
    (r"regexprep('HELLO hello','hello','bye','matchcase')",
     "HELLO bye"),
    (r"regexprep('a1b2c3','\d','#',2)", "a1b#c3"),     # diverges
    (r"regexprep('abc','^','__')", "abc"),
    (r"regexprep('abc','^','__','emptymatch')", "__abc"),
    (r"double(regexprep('a1','\d','\n'))", "97 10"),
]
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
if OCTAVE:
    nmatch = 0
    for expr, want in OCTAVE_CASES:
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                            "--eval", "disp(" + expr + ")"],
                           cwd="/tmp", capture_output=True,
                           text=True, timeout=60)
        got = " ".join(r.stdout.split())
        if r.returncode != 0 or not got:
            got = "ERROR: " + " ".join(r.stderr.split())[:70]
        ok = got == want
        nmatch += ok
        print(f"octave {expr} got={got!r} want={want!r} match={ok}")
    print(f"octave agreement {nmatch}/{len(OCTAVE_CASES)} "
          "(divergence on dynamic/named/preservecase expected)")
else:
    print("octave: absent (octave/octave-cli not on PATH); "
          "documented-semantics oracle used")

# ---- extension ----
norm, q, dq = _f.norm, _f.q, _f.dq
S, CELLR = _f.S, _f.CELLR
same = _f.same

SEED = 13891389
rng = np.random.default_rng(SEED)
WORDS = _f.WORDS
CASES = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()
TOTALS = Counter()


def word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


def case(cls, label, src, want):
    global CASES
    CASES += 1
    TOTALS[cls] += 1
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


# ---- E06 adjacent documented surface (must stay green) ----
for i in range(48):
    kind = i % 8
    a, b = word().lower(), word().lower()
    n1, n2 = int(rng.integers(1, 99)), int(rng.integers(1, 99))
    s = f"{a}{n1} {b}{n2}"
    if kind == 0:  # $0 whole match
        case("E06", f"dollar0-{i}",
             f"y=regexprep({q(s)},'\\d+','[$0]');",
             re.sub(r"\d+", lambda m: "[" + m.group(0) + "]", s))
    elif kind == 1:  # $1/$2 token swap
        case("E06", f"tokens-{i}",
             f"y=regexprep({q(s)},'([a-z]+)(\\d+)','$2$1');",
             re.sub(r"([a-z]+)(\d+)", r"\2\1", s))
    elif kind == 2:  # once
        case("E06", f"once-{i}",
             f"y=regexprep({q(s)},'\\d+','#','once');",
             re.sub(r"\d+", "#", s, count=1))
    elif kind == 3:  # ignorecase
        case("E06", f"ignorecase-{i}",
             f"y=regexprep({q(a.upper() + ' ' + a)},{q(a)},'x',"
             f"'ignorecase');", "x x")
    elif kind == 4:  # explicit emptymatch
        case("E06", f"emptymatch-{i}",
             f"y=regexprep({q(a)},'^','__','emptymatch');",
             "__" + a)
    elif kind == 5:  # cell input with $1
        xs = [f"{a}{n1}", f"{b}{n2}"]
        case("E06", f"cell-{i}",
             "y=regexprep({" + ",".join(q(x) for x in xs) +
             "},'([a-z]+)(\\d+)','$1');",
             CELLR([a, b]))
    elif kind == 6:  # string array input, shape kept
        case("E06", f"strarr-{i}",
             f"y=regexprep([{dq(a + str(n1))} {dq(b + str(n2))}],"
             f"'\\d+','#');", S([a + "#", b + "#"]))
    else:  # no match is identity
        case("E06", f"nomatch-{i}",
             f"y=regexprep({q(a)},'\\d+','#');", a)

# ---- X06 D09 deep: dynamic ${cmd} replacement ----
for i in range(48):
    kind = i % 8
    a, b = word().lower(), word().lower()
    n1, n2 = int(rng.integers(1, 50)), int(rng.integers(1, 50))
    s = f"{a}{n1} {b}{n2}"
    if kind == 0:  # original D09 form: arithmetic on $0
        case("X06", f"dyn-arith-{i}",
             f"y=regexprep({q(s)},'\\d+',"
             f"'${{num2str(str2double($0)*2)}}');",
             re.sub(r"\d+", lambda m: str(int(m.group(0)) * 2), s))
    elif kind == 1:  # upper($0)
        case("X06", f"dyn-upper-{i}",
             f"y=regexprep({q(a + ' ' + b)},'[a-z]+',"
             f"'${{upper($0)}}');", (a + " " + b).upper())
    elif kind == 2:  # length($0)
        case("X06", f"dyn-len-{i}",
             f"y=regexprep({q(s)},'[a-z]+',"
             f"'${{num2str(length($0))}}');",
             re.sub(r"[a-z]+", lambda m: str(len(m.group(0))), s))
    elif kind == 3:  # documented sentence-capitalise example
        t = f"{a} runs. {b} walks."
        case("X06", f"dyn-sentence-{i}",
             f"y=regexprep({q(t)},'(^|\\.)\\s*.',"
             f"'${{upper($0)}}');",
             re.sub(r"(^|\.)\s*.", lambda m: m.group(0).upper(), t))
    elif kind == 4:  # $1 inside cmd, $2 outside it
        case("X06", f"dyn-token-{i}",
             f"y=regexprep({q(s)},'([a-z]+)(\\d+)',"
             f"'${{upper($1)}}-$2');",
             re.sub(r"([a-z]+)(\d+)",
                    lambda m: m.group(1).upper() + "-" + m.group(2),
                    s))
    elif kind == 5:  # $<name> inside cmd
        case("X06", f"dyn-named-{i}",
             f"y=regexprep({q(s)},'(?<L>[a-z]+)(?<D>\\d+)',"
             f"'${{upper($<L>)}}');",
             re.sub(r"([a-z]+)(\d+)",
                    lambda m: m.group(1).upper(), s))
    elif kind == 6:  # ${$0} identity / fliplr($0), alternating
        if (i // 8) % 2 == 0:
            case("X06", f"dyn-identity-{i}",
                 f"y=regexprep({q(s)},'\\d+','${{$0}}');", s)
        else:
            case("X06", f"dyn-fliplr-{i}",
                 f"y=regexprep({q(s)},'\\d+','${{fliplr($0)}}');",
                 re.sub(r"\d+", lambda m: m.group(0)[::-1], s))
    else:  # cell / string-array input, alternating
        if (i // 8) % 2 == 0:
            xs = [f"{a}{n1}", f"{b}{n2}"]
            case("X06", f"dyn-cell-{i}",
                 "y=regexprep({" + ",".join(q(x) for x in xs) +
                 "},'\\d+','${num2str(str2double($0)*2)}');",
                 CELLR([a + str(n1 * 2), b + str(n2 * 2)]))
        else:
            case("X06", f"dyn-strarr-{i}",
                 f"y=regexprep([{dq(a + str(n1))} "
                 f"{dq(b + str(n2))}],'\\d+',"
                 f"'${{num2str(str2double($0)*2)}}');",
                 S([a + str(n1 * 2), b + str(n2 * 2)]))

# ---- X07 adjacent documented replacement operators ----
for i in range(36):
    kind = i % 6
    a, b = word().lower(), word().lower()
    n1 = int(rng.integers(1, 99))
    s = f"{a}{n1}{b}"
    if kind == 0:  # $& whole match
        case("X07", f"dollaramp-{i}",
             f"y=regexprep({q(s)},'\\d+','[$&]');",
             f"{a}[{n1}]{b}")
    elif kind == 1:  # $` text before match
        case("X07", f"dollarpre-{i}",
             f"y=regexprep({q(s)},'\\d+','<$`>');",
             f"{a}<{a}>{b}")
    elif kind == 2:  # $' text after match ('' quotes the ')
        case("X07", f"dollarpost-{i}",
             f"y=regexprep({q(s)},'\\d+','<$''>');",
             f"{a}<{b}>{b}")
    elif kind == 3:  # $<name> named token (documented form)
        case("X07", f"namedangle-{i}",
             f"y=regexprep({q(s)},'(?<L>[a-z]+)(?<D>\\d+)',"
             f"'$<D>-$<L>');", f"{n1}-{a}{b}")
    elif kind == 4:  # \$ literal dollar via escape operator
        case("X07", f"escapedollar-{i}",
             f"y=regexprep({q(s)},'\\d+','\\$');", f"{a}${b}")
    else:  # \n newline in replacement
        case("X07", f"escapenewline-{i}",
             f"y=regexprep({q(s)},'\\d+','\\n');", f"{a}\n{b}")

# ---- X08 documented options Taraz rejects / mishandles ----
for i in range(36):
    kind = i % 6
    a = word().lower()
    if kind == 0:  # 'matchcase' is the documented default option
        case("X08", f"matchcase-{i}",
             f"y=regexprep({q(a.upper() + ' ' + a)},{q(a)},'x',"
             f"'matchcase');", a.upper() + " x")
    elif kind == 1:  # preservecase alone ignores case matching
        t = f"{a.upper()} {a} {a.capitalize()}"
        case("X08", f"preservecase-{i}",
             f"y=regexprep({q(t)},{q(a)},'bye','preservecase');",
             "BYE bye Bye")
    elif kind == 2:  # 'all' documented default
        case("X08", f"all-{i}",
             f"y=regexprep({q(a + '1' + a + '2')},'\\d','#',"
             f"'all');", a + "#" + a + "#")
    elif kind == 3:  # numeric N: Nth occurrence only
        case("X08", f"nth-{i}",
             f"y=regexprep({q(a + '1' + a + '2' + a + '3')},"
             f"'\\d','#',2);", a + "1" + a + "#" + a + "3")
    elif kind == 4:  # freespacing ignores pattern spaces
        case("X08", f"freespacing-{i}",
             f"y=regexprep({q(a + '1')},{q(a + ' 1')},'#',"
             f"'freespacing');", "#")
    else:  # nowarnings documented default
        case("X08", f"nowarnings-{i}",
             f"y=regexprep({q(a + '1')},'\\d','#','nowarnings');",
             a + "#")

# ---- O07 oracle-uncertain (NOT defects, not pinned) ----
for i in range(24):
    kind = i % 6
    a = word().lower()
    n1 = int(rng.integers(1, 99))
    s = f"{a}{n1}"
    if kind == 0:  # ${name} bare: undocumented; cmd would run name
        case("O07", f"brace-name-{i}",
             f"y=regexprep({q(s)},'(?<L>[a-z]+)(?<D>\\d+)',"
             f"'${{D}}-${{L}}');", f"{n1}-{a}")
    elif kind == 1:  # $$ undocumented (escape is \$)
        case("O07", f"doubledollar-{i}",
             f"y=regexprep({q(s)},'\\d+','$$');", a + "$")
    elif kind == 2:  # dynamic cmd returning numeric, not char
        case("O07", f"dyn-numeric-{i}",
             f"y=regexprep({q(s)},'\\d+',"
             f"'${{str2double($0)*2}}');", a + str(n1 * 2))
    elif kind == 3:  # dynamic cmd reading a workspace variable
        case("O07", f"dyn-workspace-{i}",
             f"k=3;y=regexprep({q(s)},'\\d+',"
             f"'${{num2str(str2double($0)*k)}}');",
             a + str(n1 * 3))
    elif kind == 4:  # empty dynamic command
        case("O07", f"dyn-empty-{i}",
             f"y=regexprep({q(s)},'\\d+','${{}}');", a)
    else:  # cmd containing a } inside a string literal
        case("O07", f"dyn-brace-in-string-{i}",
             "y=regexprep(" + q(s) + ",'\\d+',\"${'}'}\");",
             a + "}")

print("extension cases=%d mismatches=%d" % (CASES, len(MISMATCHES)))
print("extension totals:", dict(sorted(TOTALS.items())))
print("extension green:", dict(sorted(GREEN.items())),
      "total", sum(GREEN.values()))
for cls in sorted(BY_CLS):
    print("extension", cls, BY_CLS[cls], "of", TOTALS[cls])
seen = set()
for cls, label, src, got, want in MISMATCHES:
    key = (cls, label.rsplit("-", 1)[0])
    if key not in seen:
        seen.add(key)
        print(f"first {cls}/{key[1]}: {src} got={got} want={want}")

print("minimal repros (got vs documented want):")
for src, want in [
        (r"y=regexprep('a1b2','\d+','${num2str(str2double($0)*2)}');",
         "'a2b4' dynamic ${cmd}"),
        (r"y=regexprep('here are two. neither is.','(^|\.)\s*.',"
         r"'${upper($0)}');", "documented sentence example"),
        (r"y=regexprep('a1','(?<L>[a-z])(?<D>\d)','$<D>-$<L>');",
         "'1-a' named $<name>"),
        (r"y=regexprep('a1b2','\d+','[$&]');", "'a[1]b[2]' $&"),
        (r"y=regexprep('HELLO hello Hello','hello','bye',"
         r"'preservecase');", "'BYE bye Bye' preservecase"),
        (r"y=regexprep('HELLO hello','hello','bye','matchcase');",
         "'HELLO bye' matchcase option")]:
    try:
        got = norm(mr.run_source(src).env["y"])
    except Exception as e:
        got = "ERROR: " + str(e)[:90]
    print(f"  {src} got={got!r} want={want}")
