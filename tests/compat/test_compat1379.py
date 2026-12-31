#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1379 (Lane 1, compat): close fuzz1367 D08 + N07 regexp.

Before this step [st,en]=regexp('a1b22','\\d+') errored (default
multi-output not distributed) and 'forceCellOutput' was an unknown
option.  Oracles: the documented default order (start, end,
tokenExtents, match, tokens, names, split) from
notes/fuzz/fuzz1367-fa.md, values/shapes verified differentially
against GNU Octave 8.4.0 on this machine for X01/X02 (Octave
rejects 'forceCellOutput' as unrecognized, so N07 rests on the
documented semantics in that note: each output wrapped in a 1x1
cell).  Default outputs must carry the same shapes the explicit
outkeys give; single-output and explicit-outkey behaviour is
unchanged, and asking for more outputs than exist still errors.
"""
import numpy as np

import mr
from mr import EvalError, run_source

PASS = 0


def ok(src):
    global PASS
    res = run_source(src)
    PASS += 1
    return res


def bad(src):
    global PASS
    try:
        run_source(src)
    except EvalError:
        PASS += 1
        return
    raise AssertionError(f"expected EvalError: {src!r}")


# --- X01: two outputs, no outkey (Octave: st=[2 4], en=[2 5]) ---
env = ok(r"[st,en]=regexp('a1b22','\d+');").env
assert env["st"].tolist() == [[2.0, 4.0]]
assert env["en"].tolist() == [[2.0, 5.0]]
env = ok(r"[st,en]=regexp('a1b22','\d+','once');").env
assert env["st"].tolist() == [[2.0]] and env["en"].tolist() == [[2.0]]
env = ok(r"[st,en]=regexp('A1a2','a\d','ignorecase');").env
assert env["st"].tolist() == [[1.0, 3.0]]
assert env["en"].tolist() == [[2.0, 4.0]]
env = ok(r"[st,en]=regexpi('A1a2','a\d');").env
assert env["st"].tolist() == [[1.0, 3.0]]
assert env["en"].tolist() == [[2.0, 4.0]]
# cell and string-array input: per-element cells, Octave cell case
# st={[2],[2]} en={[2],[3]}
env = ok(r"[st,en]=regexp({'a1','b22'},'\d+');").env
assert env["st"].shape == (1, 2) and env["en"].shape == (1, 2)
assert env["st"].data[0][0].tolist() == [[2.0]]
assert env["en"].data[0][1].tolist() == [[3.0]]
env = ok('[st,en]=regexp(["a1" "b22"],\'\\d+\');').env
assert env["st"].data[0][1].tolist() == [[2.0]]
assert env["en"].data[0][1].tolist() == [[3.0]]
# no match: empty start/end, same shape explicit outkeys give
env = ok(r"[st,en]=regexp('xyz','\d+');").env
assert env["st"].size == 0 and env["en"].size == 0
env = ok(r"[~,en]=regexp('a1b22','\d+');").env
assert env["en"].tolist() == [[2.0, 5.0]]

# --- X02: positions 3..7 of the default order -------------------
env = ok(r"[st,en,te]=regexp('a1 b22','([a-z]+)(\d+)');").env
assert env["te"].shape == (1, 2)
assert env["te"].data[0][0].tolist() == [[1.0, 1.0], [2.0, 2.0]]
assert env["te"].data[0][1].tolist() == [[4.0, 4.0], [5.0, 6.0]]
env = ok(r"[st,en,te,m,t,n,sp]="
         r"regexp('a1 b22','(?<w>[a-z]+)(?<d>\d+)');").env
assert env["st"].tolist() == [[1.0, 4.0]]
assert env["en"].tolist() == [[2.0, 6.0]]
assert env["m"].data == [["a1", "b22"]]
assert env["t"].data[0][0].data == [["a", "1"]]
assert env["t"].data[0][1].data == [["b", "22"]]
assert env["n"].data == [[{"w": "a", "d": "1"},
                          {"w": "b", "d": "22"}]]
assert env["sp"].data == [["", " ", ""]]
# once: tokenExtents is the numeric m-by-2 matrix, match is char
env = ok(r"[st,en,te,m]=regexp('a1b22','(\d+)','once');").env
assert isinstance(env["te"], np.ndarray)
assert env["te"].tolist() == [[2.0, 2.0]]
assert env["m"] == "1"
# default 7 == explicit 7, value for value
dflt = ok(r"[a,b,c,d,e,f,g]="
          r"regexp('a1 b22','(?<w>[a-z]+)(?<d>\d+)');").env
expl = ok(r"[a,b,c,d,e,f,g]=regexp('a1 b22',"
          r"'(?<w>[a-z]+)(?<d>\d+)','start','end',"
          r"'tokenExtents','match','tokens','names','split');").env
for key in "abcdefg":
    dv, ev = dflt[key], expl[key]
    assert type(dv) is type(ev) and dv.shape == ev.shape, key
    if isinstance(dv, np.ndarray):
        assert dv.tolist() == ev.tolist(), key

# --- N07: 'forceCellOutput' wraps each output in a 1x1 cell -----
env = ok(r"y=regexp('a1b22','\d+','forceCellOutput');").env
assert env["y"].shape == (1, 1)
assert env["y"].data[0][0].tolist() == [[2.0, 4.0]]
env = ok(r"[a,b]=regexp('a1b22','\d+','match','split',"
         r"'forceCellOutput');").env
assert env["a"].shape == (1, 1) and env["b"].shape == (1, 1)
assert env["a"].data[0][0].data == [["1", "22"]]
assert env["b"].data[0][0].data == [["a", "b", ""]]
env = ok(r"y=regexpi('A1B22','[a-z]+','forceCellOutput');").env
assert env["y"].data[0][0].tolist() == [[1.0, 3.0]]
env = ok(r"[a,b]=regexp('a1b22','\d+','forceCellOutput');").env
assert env["a"].data[0][0].tolist() == [[2.0, 4.0]]
assert env["b"].data[0][0].tolist() == [[2.0, 5.0]]
env = ok(r"[a,b]=regexp('a1b22','\d+','start','end',"
         r"'forceCellOutput');").env
assert env["a"].shape == (1, 1) and env["b"].shape == (1, 1)
assert env["b"].data[0][0].tolist() == [[2.0, 5.0]]

# --- unchanged surfaces and negative pins -----------------------
env = ok(r"y=regexp('a1b22','\d+');").env
assert env["y"].tolist() == [[2.0, 4.0]]
env = ok(r"[a,b]=regexp('a1b22','\d+','start','end');").env
assert env["a"].tolist() == [[2.0, 4.0]]
assert env["b"].tolist() == [[2.0, 5.0]]
bad(r"[a,b,c,d,e,f,g,h]=regexp('a1','\d+');")   # only 7 defaults
bad(r"[a,b]=regexp('a1b22','\d+','match');")    # 1 outkey, 2 asked
bad(r"y=regexp('a1','\d+','bogusOption');")     # still unknown

print(f"test_compat1379: {PASS} checks PASS")
