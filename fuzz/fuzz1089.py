#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1089 differential fuzzer: containers.Map / dictionary (Lane 2).

Family never fuzzed before (checked notes/fuzz titles: categorical
was step 358, datetime 1057; Map/dictionary appear only as mentions
in toolbox notes 578/895).

Oracle: documented MATLAB semantics (MathWorks containers.Map,
dictionary, configureDictionary, keys/values/isKey/remove/entries/
numEntries/isConfigured pages).  Key documented rules asserted:
  - Map: handle semantics, keys sorted ascending, keys/values row
    cell arrays, missing-key lookup errors, default ValueType 'any'
    (heterogeneous values allowed), 'UniformValues',true makes
    values() return an array of the value type (not a cell), KeyType
    one of char/double/single/int32/int64/uint32/uint64.
  - dictionary: value semantics, keys keep insertion order (update
    keeps position, remove+reinsert goes to the end), keys/values
    column vectors, missing-key lookup returns the missing value of
    the value type (NaN for double, <missing> for string, false for
    logical), assigning missing removes the entry, pairs syntax
    dictionary(k1,v1,...,kN,vN), char keys become string keys, key
    types include logical/single/datetime/duration/categorical,
    isequal compares entries, no lookup() function exists.
Not asserted (oracle uncertain offline): remove of a missing key
(silent in Taraz for both; model assumes silent), shape of
d(keyArray)/isKey(d,keyArray) results (order asserted, shape not),
string-array keys into containers.Map (Taraz: KeyType char, keys
cellstr), duplicate keys in constructors (Taraz: last wins, both;
counted green as observed-consistent, flagged here), m.keys/d.keys
property-style access (Taraz allows; MATLAB methods, dot access
undocumented).
"""
import random

import numpy as np

import mr

SEED = 10891089
CASES = 0
MISMATCHES = []  # (class, repro, got, want)


def norm(v):
    """Normalize a Taraz env value to a comparable Python object."""
    if isinstance(v, mr.CellArray):
        return ("cell", [[norm(x) for x in row] for row in v.data])
    if isinstance(v, mr.StringArray):
        return ("string", [[x for x in row] for row in v.data])
    if isinstance(v, np.ndarray):
        if v.dtype == object:
            return ("obj", [[norm(x) for x in row] for row in v.tolist()])
        return ("arr", v.dtype.kind, [[float(x) if v.dtype.kind != "b"
                                        else bool(x) for x in row]
                                       for row in np.atleast_2d(v).tolist()])
    return v


def run(src):
    return mr.run_source(src).env


def check(cls, src, want, var="y"):
    """One case: src must leave var == want (normalized)."""
    global CASES
    CASES += 1
    try:
        got = norm(run(src)[var])
    except Exception as e:  # noqa: BLE001 - any error is data here
        MISMATCHES.append((cls, src, f"{type(e).__name__}: {e}", want))
        return
    if got != want:
        MISMATCHES.append((cls, src, got, want))


def check_error(cls, src):
    """One case: src must raise a Taraz EvalError (not crash, not pass)."""
    global CASES
    CASES += 1
    try:
        run(src)
    except mr.EvalError:
        return
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, f"crash {type(e).__name__}: {e}",
                           "EvalError"))
        return
    MISMATCHES.append((cls, src, "no error", "EvalError"))


def num(x):
    return ("arr", "f", [[float(x)]])


def logi(x):
    return ("arr", "b", [[bool(x)]])


# ---------------------------------------------------------------- probes
def probes():
    # --- Map: documented green surface
    check("green", "m=containers.Map({'b','a'},{2,1}); y=keys(m);",
          ("cell", [["a", "b"]]))
    check("green", "m=containers.Map({'b','A','a'},{1,2,3}); y=keys(m);",
          ("cell", [["A", "a", "b"]]))
    check("green", "m=containers.Map({'a10','a2','a1'},{1,2,3}); y=keys(m);",
          ("cell", [["a1", "a10", "a2"]]))
    check("green", "m=containers.Map({'b','a'},{2,1}); y=values(m);",
          ("cell", [[num(1), num(2)]]))
    check("green", "m=containers.Map({'a','b'},{1,2}); y=values(m,{'b','a'});",
          ("cell", [[num(2), num(1)]]))
    check("green", "m=containers.Map({'a','b'},{1,2}); y=m.Count;", num(2))
    check("green", "m=containers.Map({'a','b'},{1,2}); y=length(m);", num(2))
    check("green", "m=containers.Map(); y=isempty(m);", logi(True))
    check("green", "m=containers.Map({'a'},{1}); y=isempty(m);", logi(False))
    check("green", "m=containers.Map({'a','b'},{1,2}); y=size(m);",
          ("arr", "f", [[1.0, 1.0]]))
    check("green", "m=containers.Map({'a','b'},{1,2}); y=numel(m);", num(1))
    check("green", "m=containers.Map({'a','b'},{1,2}); y=class(m);",
          "containers.Map")
    check("green", "m=containers.Map({'a','b'},{1,2}); y=m.KeyType;", "char")
    check("green", "m=containers.Map(); y=m.ValueType;", "any")
    check("green", "m=containers.Map(); m('a')=1; m('b')='x'; y=m.Count;",
          num(2))
    check("green", "m=containers.Map({'a','b'},{1,2}); m2=m; m2('c')=3; "
                   "y=m.Count;", num(3))  # handle semantics
    check("green", "m=containers.Map({'a','b'},{1,2}); remove(m,'a'); "
                   "y=m.Count;", num(1))
    check("green", "m=containers.Map({'a','b'},{1,2}); remove(m,{'a','b'}); "
                   "y=m.Count;", num(0))
    check("green", "m=containers.Map({'a','b'},{1,2}); y=isKey(m,'a');",
          logi(True))
    check("green", "m=containers.Map({'a','b'},{1,2}); y=class(isKey(m,'a'));",
          "logical")
    check("green", "m=containers.Map({'a','b'},{1,2}); y=isKey(m,{'a','z'});",
          ("arr", "b", [[True, False]]))
    check_error("green", "m=containers.Map({'a','b'},{1,2}); y=m('zz');")
    check_error("green", "m=containers.Map({'a','b'},{1,2}); "
                         "y=values(m,{'b','zz'});")
    check("green", "m=containers.Map({'a','b'},{1,2}); m('a')=[]; y=m.Count;",
          num(2))
    check("green", "m=containers.Map([3 1],{'c','a'}); y=keys(m);",
          ("cell", [[1.0, 3.0]]))
    check("green", "m=containers.Map([3 1],{'c','a'}); y=values(m);",
          ("cell", [["a", "c"]]))
    check("green", "m=containers.Map('KeyType','double','ValueType','char');"
                   " m(2)='b'; m(1)='a'; y=keys(m);", ("cell", [[1.0, 2.0]]))
    check_error("green", "m=containers.Map([NaN 1],{10,20}); y=m.Count;")
    check("green", "m=containers.Map({'a','a'},{1,2}); y=m('a');", num(2))
    check("green", "y=exist('containers.Map');", num(8))
    check("green", "m1=containers.Map({'a'},{1}); "
                   "m2=containers.Map({'a'},{1}); y=isequal(m1,m2);",
          logi(False))  # handle identity
    check("green", "m=containers.Map({'a','b'},{1,2},'UniformValues',true);"
                   " y=m.ValueType;", "double")
    check_error("green", "m=containers.Map('KeyType','char',"
                         "'ValueType','double'); m('a')='text';")

    # --- Map defect classes
    # D05 default ValueType must stay 'any' for cell values
    check("D05", "m=containers.Map({'a','b'},{1,2}); y=m.ValueType;", "any")
    check("D05", "m=containers.Map({'a','b'},{1,2}); m('c')='text'; "
                 "y=m('c');", "text")
    check("D05", "m=containers.Map({'a','b'},{'x','y'}); y=m.ValueType;",
          "any")
    # D06 UniformValues values() returns array, not cell
    check("D06", "m=containers.Map({'a','b'},[1 2],'UniformValues',true);"
                 " y=class(values(m));", "double")
    check("D06", "m=containers.Map({'a','b'},{true,false},"
                 "'UniformValues',true); y=class(values(m));", "logical")
    check("D06", "m=containers.Map({'a','b'},[1 2],'UniformValues',true);"
                 " y=values(m);", ("arr", "f", [[1.0, 2.0]]))
    # D07 integer/single KeyType documented
    for kt in ("single", "int32", "int64", "uint32", "uint64"):
        check("D07", f"m=containers.Map('KeyType','{kt}',"
                     f"'ValueType','double'); y=m.KeyType;", kt)

    # --- dictionary: documented green surface
    check("green", 'd=dictionary(["b";"a"],[2;1]); y=keys(d);',
          ("string", [["b"], ["a"]]))
    check("green", 'd=dictionary(["b";"a"],[2;1]); y=values(d);',
          ("arr", "f", [[2.0], [1.0]]))
    check("green", 'd=dictionary(["b";"a"],[2;1]); d("b")=20; y=keys(d);',
          ("string", [["b"], ["a"]]))  # update keeps position
    check("green", 'd=dictionary(["b";"a"],[2;1]); d=remove(d,"b"); '
                   'd("b")=5; y=keys(d);',
          ("string", [["a"], ["b"]]))  # reinsert at end
    check("green", 'd=dictionary(["a";"b"],[1;2]); d2=d; d2("c")=3; '
                   'y=numEntries(d);', num(2))  # value semantics
    check("green", 'd=dictionary(["a";"b"],[1;2]); y=d("b");', num(2))
    check("green", 'd=dictionary(["a";"b"],[1;2]); y=isKey(d,"a");',
          logi(True))
    check("green", 'd=dictionary(["a";"b"],[1;2]); y=class(isKey(d,"a"));',
          "logical")
    check("green", 'd=dictionary(["a";"b"],[1;2]); d=remove(d,"a"); '
                   'y=numEntries(d);', num(1))
    check("green", 'd=dictionary(["a";"b";"c"],[1;2;3]); '
                   'd=remove(d,["a","c"]); y=keys(d);', ("string", [["b"]]))
    check("green", 'd=dictionary(["a";"b"],[1;2]); y=class(d);', "dictionary")
    check("green", 'd=dictionary(["a";"b"],[1;2]); y=class(keys(d));',
          "string")
    check("green", 'd=dictionary(); y=isConfigured(d);', logi(False))
    check("green", 'd=configureDictionary("string","double"); '
                   'y=isConfigured(d);', logi(True))
    check("green", 'd=configureDictionary("double","string"); d(1)="x"; '
                   'y=d(1);', ("string", [["x"]]))
    check("green", 'd=dictionary(); d("a")=1; y=d("a");', num(1))
    check("green", 'd=dictionary([1;2],[10;20]); y=d(2);', num(20))
    check("green", 'd=dictionary(["a";"b"],[1;2]); e=entries(d); y=e.Key;',
          ("string", [["a"], ["b"]]))
    check("green", 'd=dictionary(["a";"b"],[1;2]); e=entries(d); y=e.Value;',
          ("arr", "f", [[1.0], [2.0]]))
    check("green", 'd=dictionary(datetime(2024,1,[1;2]),[10;20]); '
                   'y=d(datetime(2024,1,2));', num(20))
    check("green", "d=dictionary(categorical({'a';'b'}),[1;2]); "
                   "y=d(categorical({'b'}));", num(2))
    check_error("green", 'd=dictionary([NaN;1],[10;20]); y=numEntries(d);')
    check_error("green", 'd=configureDictionary("foo","double");')
    check_error("green", 'd=dictionary(["a";"b"],[1;2]); d("c")="text";')
    check("green", 'd=dictionary(["a";"b"],[1;2]); d("a")=NaN; '
                   'y=isnan(d("a"));', logi(True))
    check("green", 'y=exist("dictionary");', num(5))
    check("green", 'd=dictionary(["a";"b"],[1;2]); y=numel(d);', num(1))
    check("green", 'd=dictionary(["a";"a"],[1;2]); y=numEntries(d);', num(1))

    # --- dictionary defect classes
    # D01 missing-key lookup returns missing, does not error
    check("D01", 'd=dictionary(["a";"b"],[1;2]); y=isnan(d("zz"));',
          logi(True))
    check("D01", 'd=dictionary([1;2],[10;20]); y=isnan(d(9));', logi(True))
    check("D01", 'd=dictionary(["a";"b"],["x";"y"]); y=ismissing(d("zz"));',
          logi(True))
    check("D01", 'd=dictionary(["a";"b"],[true;false]); y=d("zz");',
          logi(False))  # missing logical is false
    # D02 assigning missing removes the entry
    check("D02", 'd=dictionary(["a";"b"],[1;2]); d("a")=missing; '
                 'y=numEntries(d);', num(1))
    check("D02", 'd=dictionary(["a";"b"],["x";"y"]); d("a")=missing; '
                 'y=keys(d);', ("string", [["b"]]))
    # D03 pairs syntax
    check("D03", 'd=dictionary("a",1,"b",2); y=numEntries(d);', num(2))
    check("D03", "d=dictionary('a',1,'b',2); y=d(\"b\");", num(2))
    check("D03", 'd=dictionary(1,"x",2,"y"); y=d(2);', ("string", [["y"]]))
    # D04 char key becomes string key
    check("D04", "d=dictionary('a',1); y=class(keys(d));", "string")
    check("D04", "d=dictionary('a',1); y=keys(d);", ("string", [["a"]]))
    # D08 no lookup() in MATLAB
    check("D08", "y=exist('lookup');", num(0))
    # D09 isequal compares entries
    check("D09", 'd1=dictionary(["a"],[1]); d2=dictionary(["a"],[1]); '
                 'y=isequal(d1,d2);', logi(True))
    check("D09", 'd1=dictionary(["a";"b"],[1;2]); '
                 'd2=dictionary(["b";"a"],[2;1]); y=isequal(d1,d2);',
          logi(True))
    # D10 logical keys keep logical type
    check("D10", 'd=dictionary([true;false],[1;2]); y=class(keys(d));',
          "logical")
    check("D10", 'd=dictionary([true;false],[1;2]); y=d(true);', num(1))
    # D11 single keys keep single type
    check("D11", 'd=dictionary(single([1;2]),[10;20]); y=class(keys(d));',
          "single")
    check("D11", 'd=dictionary([1;2],single([10;20])); y=class(values(d));',
          "single")
    # D12 categorical values in constructor
    check("D12", "d=dictionary([\"a\";\"b\"],categorical({'x';'y'})); "
                 "y=numEntries(d);", num(2))


# ------------------------------------------------------- random model fuzz
WORDS = ["a", "b", "c", "d", "e", "f", "aa", "ab", "ba", "x1", "x2", "z"]


def seq_char_map(rng):
    """One random op sequence vs sorted-key model. Returns op count."""
    global CASES
    model = {}
    lines = ["m=containers.Map();"]
    ops = rng.randint(15, 30)
    n = 0
    for _ in range(ops):
        n += 1
        k = rng.choice(WORDS)
        r = rng.random()
        if r < 0.55:
            v = rng.randint(-99, 99)
            lines.append(f"m('{k}')={v};")
            model[k] = v
        elif r < 0.75:
            lines.append(f"remove(m,'{k}');")
            model.pop(k, None)
        elif r < 0.9:
            lines.append(f"probe_{n}=isKey(m,'{k}');")
            lines.append(f"want_{n}={str(k in model).lower()};")
        else:
            lines.append(f"probe_{n}=m.Count;")
            lines.append(f"want_{n}={len(model)};")
    lines.append("y=keys(m); z=values(m);")
    src = " ".join(lines)
    CASES += ops + 1
    try:
        env = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-MAP", src, f"{type(e).__name__}: {e}",
                           "clean run"))
        return
    want_keys = ("cell", [[k for k in sorted(model)]]) if model \
        else ("cell", [[]])
    if norm(env["y"]) != want_keys:
        MISMATCHES.append(("RAND-MAP", src, norm(env["y"]), want_keys))
    want_vals = ("cell", [[num(model[k]) for k in sorted(model)]]) \
        if model else ("cell", [[]])
    if norm(env["z"]) != want_vals:
        MISMATCHES.append(("RAND-MAP", src, norm(env["z"]), want_vals))
    for name, v in env.items():
        if name.startswith("probe_"):
            w = env["want_" + name[6:]]
            if norm(v) != norm(w):
                MISMATCHES.append(("RAND-MAP", src, (name, norm(v)),
                                   norm(w)))


def seq_string_dict(rng):
    """Random ops vs insertion-order model."""
    global CASES
    model = {}  # insertion ordered
    lines = ["d=dictionary();"]
    ops = rng.randint(15, 30)
    n = 0
    for _ in range(ops):
        n += 1
        k = rng.choice(WORDS)
        r = rng.random()
        if r < 0.55:
            v = rng.randint(-99, 99)
            lines.append(f'd("{k}")={v};')
            model[k] = v
        elif r < 0.75:
            lines.append(f'd=remove(d,"{k}");')
            model.pop(k, None)
        elif r < 0.9 and model:
            kk = rng.choice(list(model))
            lines.append(f"probe_{n}=d(\"{kk}\");")
            lines.append(f"want_{n}={model[kk]};")
        else:
            lines.append(f"probe_{n}=numEntries(d);")
            lines.append(f"want_{n}={len(model)};")
    lines.append("y=keys(d); z=values(d);")
    src = " ".join(lines)
    CASES += ops + 1
    try:
        env = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-DICT", src, f"{type(e).__name__}: {e}",
                           "clean run"))
        return
    want_keys = ("string", [[k] for k in model]) if model \
        else ("string", [])
    if norm(env["y"]) != want_keys:
        MISMATCHES.append(("RAND-DICT", src, norm(env["y"]), want_keys))
    want_vals = ("arr", "f", [[float(v)] for v in model.values()]) \
        if model else None
    if want_vals is not None and norm(env["z"]) != want_vals:
        MISMATCHES.append(("RAND-DICT", src, norm(env["z"]), want_vals))
    for name, v in env.items():
        if name.startswith("probe_"):
            w = env["want_" + name[6:]]
            if norm(v) != norm(w):
                MISMATCHES.append(("RAND-DICT", src, (name, norm(v)),
                                   norm(w)))


def seq_double_dict(rng):
    global CASES
    model = {}
    lines = ["d=configureDictionary(\"double\",\"double\");"]
    ops = rng.randint(15, 30)
    n = 0
    for _ in range(ops):
        n += 1
        k = rng.randint(-20, 40)
        r = rng.random()
        if r < 0.55:
            v = rng.randint(-99, 99)
            lines.append(f"d({k})={v};")
            model[k] = v
        elif r < 0.75:
            lines.append(f"d=remove(d,{k});")
            model.pop(k, None)
        elif r < 0.9:
            lines.append(f"probe_{n}=isKey(d,{k});")
            lines.append(f"want_{n}={str(k in model).lower()};")
        else:
            lines.append(f"probe_{n}=numEntries(d);")
            lines.append(f"want_{n}={len(model)};")
    lines.append("y=keys(d); z=values(d);")
    src = " ".join(lines)
    CASES += ops + 1
    try:
        env = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-DDICT", src, f"{type(e).__name__}: {e}",
                           "clean run"))
        return
    if model:
        if norm(env["y"]) != ("arr", "f", [[float(k)] for k in model]):
            MISMATCHES.append(("RAND-DDICT", src, norm(env["y"]),
                               list(model)))
        if norm(env["z"]) != ("arr", "f",
                              [[float(v)] for v in model.values()]):
            MISMATCHES.append(("RAND-DDICT", src, norm(env["z"]),
                               list(model.values())))
    for name, v in env.items():
        if name.startswith("probe_"):
            w = env["want_" + name[6:]]
            if norm(v) != norm(w):
                MISMATCHES.append(("RAND-DDICT", src, (name, norm(v)),
                                   norm(w)))


def seq_double_map(rng):
    global CASES
    model = {}
    lines = ["m=containers.Map('KeyType','double','ValueType','double');"]
    ops = rng.randint(15, 30)
    n = 0
    for _ in range(ops):
        n += 1
        k = rng.randint(-20, 40)
        r = rng.random()
        if r < 0.55:
            v = rng.randint(-99, 99)
            lines.append(f"m({k})={v};")
            model[k] = v
        elif r < 0.75:
            lines.append(f"remove(m,{k});")
            model.pop(k, None)
        elif r < 0.9:
            lines.append(f"probe_{n}=isKey(m,{k});")
            lines.append(f"want_{n}={str(k in model).lower()};")
        else:
            lines.append(f"probe_{n}=m.Count;")
            lines.append(f"want_{n}={len(model)};")
    lines.append("y=keys(m); z=values(m);")
    src = " ".join(lines)
    CASES += ops + 1
    try:
        env = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-DMAP", src, f"{type(e).__name__}: {e}",
                           "clean run"))
        return
    want_keys = ("cell", [[float(k) for k in sorted(model)]]) if model \
        else ("cell", [[]])
    if norm(env["y"]) != want_keys:
        MISMATCHES.append(("RAND-DMAP", src, norm(env["y"]), want_keys))
    for name, v in env.items():
        if name.startswith("probe_"):
            w = env["want_" + name[6:]]
            if norm(v) != norm(w):
                MISMATCHES.append(("RAND-DMAP", src, (name, norm(v)),
                                   norm(w)))


def main():
    probes()
    rng = random.Random(SEED)
    for _ in range(60):
        seq_char_map(rng)
    for _ in range(60):
        seq_string_dict(rng)
    for _ in range(40):
        seq_double_dict(rng)
    for _ in range(40):
        seq_double_map(rng)
    from collections import Counter
    counts = Counter(c for c, *_ in MISMATCHES)
    print(f"cases={CASES} mismatches={len(MISMATCHES)} "
          f"classes={len([c for c in counts if c != 'green'])}")
    for cls in sorted(counts):
        print(f"  {cls}: {counts[cls]}")
        shown = 0
        for c, src, got, want in MISMATCHES:
            if c == cls and shown < 2:
                print(f"    repro: {src[:110]}")
                print(f"      got={str(got)[:110]} want={str(want)[:80]}")
                shown += 1


if __name__ == "__main__":
    main()
