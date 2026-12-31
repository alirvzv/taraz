#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1360 differential fuzzer: containers.Map + dictionary, deep pass (Lane 4).

Family choice: last fuzzed at step 1089 (4,618 cases, 12 classes D01-D12),
older than every family since (geometry 1314, string 1320-1353,
categorical 1300, polynomial 1293, table 1286, datetime 1271, JSON 1263,
image 1257, graph 1250, sparse 1205).  This pass re-audits the 1089
oracle against current MathWorks documentation and Octave 8.4.0, and
probes documented surface 1089 did not reach (insert/lookup/remove/
types, cell-valued dictionaries and curly-brace access, Map vertcat,
values(d,"cell"), unconfigured-dictionary errors, vectorised shape).

1089 oracle audit (documented semantics, verified this run):
- 1089 D01 (missing-key lookup must return NaN) was an ORACLE ERROR:
  MATLAB dictionary lookup of a missing key throws; the default-value
  route is lookup(d,key,FallbackValue=...) since R2023b.  Taraz throws.
- 1089 D02 (assign missing removes) was an ORACLE ERROR: removal is
  d(key)=[] (or remove(d,key), R2023b); assigning missing stores a
  missing/NaN value.  Taraz does both correctly.
- 1089 D05 (Map ValueType must be 'any') was an ORACLE ERROR: with
  uniform values ValueType is determined by valueSet ('double' here);
  'any' is for empty/heterogeneous.  Taraz is correct.
- 1089 D06 (values(m) must be double under UniformValues) was an
  ORACLE ERROR: values(m) returns a cell array (Octave agrees).
- 1089 D03/D04/D07/D09/D10/D11/D12 are closed (spot-checked green).
- 1089 D08 (exist('lookup')=5) stays oracle-uncertain (O03): lookup is
  a real dictionary function since R2023b; what exist() reports for it
  in MATLAB is not offline-verifiable.

Oracle: documented MATLAB semantics (MathWorks dictionary /
containers.Map / insert / values pages) + Octave 8.4.0 for the Map
subset (vertcat works, Count is uint64, ValueType 'double', values
cell, uniform nonscalar insert errors) + Python insertion-order /
sorted-order models for random operation sequences.
Oracle-uncertain (counted separately, NOT defects): O01 heterogeneous
Map values without 'UniformValues',false (Octave accepts as 'any');
O02 Map with only one of KeyType/ValueType pair (Octave accepts);
O03 exist() of lookup/insert/types; O04 keys(d,"cell"); O05 dictionary
concatenation [d1;d2]; O06 remove(d,missingKey) silence; O07
readdictionary/writedictionary presence (R2024b file IO).
Not asserted: exact error text, display formatting, hash order beyond
documented insertion (dictionary) / sorted (Map) order.
"""
from collections import Counter

import numpy as np

import warnings
warnings.filterwarnings('ignore')
import mr

SEED = 13601360
rng = np.random.default_rng(SEED)
CASES = 0
ELEMENTS = 0
BY_CLS = Counter()      # mismatches per class
TOT_CLS = Counter()     # cases per class
EXAMPLES = {}


def record(cls, ok, src, detail=""):
    global CASES, ELEMENTS
    CASES += 1
    TOT_CLS[cls] += 1
    if not ok:
        BY_CLS[cls] += 1
        EXAMPLES.setdefault(cls, (src, detail))


def run_y(src):
    """Return ('ok', y) or ('err', message)."""
    try:
        return 'ok', mr.run_source(src).env.get('y')
    except Exception as ex:  # noqa: BLE001 - any Taraz error counts
        return 'err', str(ex)[:140]


def as_list(y):
    if isinstance(y, np.ndarray):
        return [float(v) for v in np.asarray(y, dtype=float).ravel()]
    if isinstance(y, (int, float)):
        return [float(y)]
    return None


def check_val(cls, src, expected):
    """y must be numeric/logical with exactly these values (row-major)."""
    global ELEMENTS
    st, y = run_y(src)
    got = as_list(y) if st == 'ok' else None
    exp = [float(v) for v in np.atleast_1d(expected)]
    ELEMENTS += len(exp)
    ok = got is not None and len(got) == len(exp) and all(
        (np.isnan(g) and np.isnan(e)) or abs(g - e) < 1e-12
        for g, e in zip(got, exp))
    record(cls, ok, src, f"expected {exp} got {st}:{y!r:.120}")


def check_shape(cls, src, shape, expected):
    global ELEMENTS
    st, y = run_y(src)
    exp = [float(v) for v in np.atleast_1d(expected)]
    ELEMENTS += len(exp) + 2
    ok = (st == 'ok' and isinstance(y, np.ndarray)
          and tuple(y.shape) == tuple(shape)
          and as_list(y) == exp)
    record(cls, ok, src, f"expected shape {shape} {exp} got {st}:{y!r:.120}")


def check_str(cls, src, expected):
    global ELEMENTS
    ELEMENTS += 1
    st, y = run_y(src)
    record(cls, st == 'ok' and y == expected, src,
           f"expected {expected!r} got {st}:{y!r:.120}")


def check_err(cls, src):
    global ELEMENTS
    ELEMENTS += 1
    st, y = run_y(src)
    record(cls, st == 'err', src, f"expected error got {y!r:.120}")


# ---------------------------------------------------------------- green
G = 'GREEN'
words = ['alpha', 'beta', 'gamma', 'delta', 'eps', 'zeta', 'eta', 'theta',
         'iota', 'kappa', 'lam', 'mu', 'nu', 'xi', 'omikron', 'pi']

# random constructor + lookup, dictionary string->double / double->double
for _ in range(500):
    n = int(rng.integers(1, 9))
    ks = list(rng.choice(words, size=n, replace=False))
    vs = [int(v) for v in rng.integers(-50, 50, size=n)]
    ksrc = '[' + ';'.join(f'"{k}"' for k in ks) + ']'
    vsrc = '[' + ';'.join(str(v) for v in vs) + ']'
    i = int(rng.integers(0, n))
    check_val(G, f'd=dictionary({ksrc},{vsrc}); y=[d("{ks[i]}") numEntries(d)];',
              [vs[i], n])
for _ in range(300):
    n = int(rng.integers(1, 9))
    ks = [int(v) for v in rng.choice(np.arange(-20, 40), size=n, replace=False)]
    vs = [int(v) for v in rng.integers(-50, 50, size=n)]
    ksrc = '[' + ';'.join(str(k) for k in ks) + ']'
    vsrc = '[' + ';'.join(str(v) for v in vs) + ']'
    check_val(G, f'd=dictionary({ksrc},{vsrc}); y=[isequal(keys(d),{ksrc}) '
                 f'isequal(values(d),{vsrc})];', [1, 1])
# random Map constructor + sorted keys / values(keySet)
for _ in range(400):
    n = int(rng.integers(1, 9))
    ks = list(rng.choice(words, size=n, replace=False))
    vs = [int(v) for v in rng.integers(-50, 50, size=n)]
    ksrc = '{' + ','.join(f"'{k}'" for k in ks) + '}'
    vsrc = '{' + ','.join(str(v) for v in vs) + '}'
    order = sorted(range(n), key=lambda i: ks[i])
    sk = '{' + ','.join(f"'{ks[i]}'" for i in order) + '}'
    sv = [vs[i] for i in order]
    check_val(G, f"m=containers.Map({ksrc},{vsrc}); k=keys(m); v=values(m); "
                 f"y=[isequal(k,{sk}) v{{1}} v{{end}} m.Count];",
              [1, sv[0], sv[-1], n])

# documented green probes (each with generated variants where natural)
for a, b in [('a', 'b'), ('x', 'y'), ('k1', 'k2'), ('aa', 'zz')]:
    check_val(G, f'd=dictionary(["{a}";"{b}"],[1;2]); d("{a}")=[]; y=numEntries(d);', [1])
    check_val(G, f'd=dictionary(["{a}";"{b}"],[1;2]); y=lookup(d,"zz9",FallbackValue=99);', [99])
    check_val(G, f'd=dictionary(["{a}"],[1]); d=insert(d,"{b}",2); y=[numEntries(d) d("{b}")];', [2, 2])
    check_val(G, f'd=dictionary(["{a}";"{b}"],[1;2]); d=remove(d,"{a}"); y=[numEntries(d) d("{b}")];', [1, 2])
    check_err(G, f'd=dictionary(["{a}"],[1]); y=d("zz9");')          # 1089 D01 oracle fix
    check_val(G, f'd=dictionary(["{a}";"{b}"],[1;2]); d("{a}")=missing; y=isnan(d("{a}"));', [1])
    check_str(G, f"m=containers.Map({{'{a}','{b}'}},{{1,2}}); y=m.ValueType;", 'double')
    check_str(G, f"m=containers.Map({{'{a}','{b}'}},{{1,2}}); y=class(values(m));", 'cell')
    check_val(G, f'd=dictionary("{a}",1,"{b}",2); y=numEntries(d);', [2])   # 1089 D03 closed
    check_str(G, f"d=dictionary('{a}',1); y=class(keys(d));", 'string')     # D04 closed
    check_val(G, f'y=isequal(dictionary(["{a}"],[1]),dictionary(["{a}"],[1]));', [1])  # D09
    check_val(G, 'd=dictionary([true;false],[1;2]); y=d(true);', [1])       # D10 closed
    check_str(G, 'y=class(keys(dictionary(single([1;2]),[10;20])));', 'single')  # D11
    check_val(G, f'd=dictionary(["{a}";"{b}"],categorical({{"x";"y"}})); y=numEntries(d);', [2])  # D12
    check_val(G, f"d=containers.Map('KeyType','int32','ValueType','double'); "
                 f"m=containers.Map('KeyType','int32','ValueType','double'); m(int32(3))=9; y=m(int32(3));", [9])  # D07
    # scalar expansion, duplicate last-wins, insertion order kept on update
    check_val(G, f'd=dictionary(["{a}";"{b}"],7); y=[d("{a}") d("{b}")];', [7, 7])
    check_val(G, f'd=dictionary(["{a}";"{a}"],[1;2]); y=[d("{a}") numEntries(d)];', [2, 1])
    check_val(G, f'd=dictionary(["{b}";"{a}"],[2;1]); d("{b}")=9; y=isequal(keys(d),["{b}";"{a}"]);', [1])
    check_val(G, f'd=dictionary(["{a}"],[1]); d2=d; d2("{a}")=99; y=d("{a}");', [1])   # value semantics
    check_val(G, f"m=containers.Map({{'{a}'}},{{1}}); m2=m; m2('{a}')=99; y=m('{a}');", [99])  # handle
    check_val(G, f'd=configureDictionary("string","double"); y=[isConfigured(d) numEntries(d)];', [1, 0])
    check_val(G, 'd=dictionary; y=[isConfigured(d) numEntries(d) isempty(d)];', [0, 0, 1])
    check_val(G, f'd=dictionary(["{a}";"{b}"],[1;2]); e=entries(d); y=[height(e) e.Value(2)];', [2, 2])
    check_val(G, f'd=dictionary(["{a}";"{b}"],{{[1 2];[3 4]}}); v=values(d); y=v{{2}};', [3, 4])
    check_val(G, f"m=containers.Map({{'{a}','{b}'}},{{1,'txt'}},'UniformValues',false); y=m.Count;", [2])
    check_str(G, f"m=containers.Map({{'{a}','{b}'}},{{1,'txt'}},'UniformValues',false); y=m.ValueType;", 'any')
    check_val(G, f'm=containers.Map(["{a}","{b}"],{{1,2}}); y=m("{b}");', [2])  # string keySet
    check_err(G, f"m=containers.Map({{'{a}'}},{{1}}); y=m('zz9');")
    check_err(G, 'd=dictionary([1;2],[10;20]); y=d(NaN);')
    check_val(G, f'd=dictionary(["{a}"],[1]); y=[length(d) size(d)];', [1, 1, 1])
    check_str(G, f'd=dictionary(["{a}"],[1]); y=class(d);', 'dictionary')
    check_str(G, f"m=containers.Map({{'{a}'}},{{1}}); y=class(m);", 'containers.Map')
    check_val(G, 'd=dictionary(datetime(2020,1,[1;2]),[10;20]); y=d(datetime(2020,1,2));', [20])
    check_val(G, 'd=dictionary(duration([1;2],0,0),[10;20]); y=d(duration(1,0,0));', [10])
    check_val(G, f'd=dictionary(["{a}";"{b}"],[1;2]); d(["c";"d"])=[3;4]; y=numEntries(d);', [4])
    check_val(G, f"m=containers.Map({{'{b}','{a}'}},{{2,1}}); k=keys(m); y=strcmp(k{{1}},'{a}');", [1])

# random operation sequences vs Python models (insertion / sorted order)
def seq_dict_string(nseq=350, nops=24):
    global ELEMENTS
    for _ in range(nseq):
        model = {}   # insertion-ordered
        lines = ['d=dictionary; y=[];']
        exp = []
        for _ in range(nops):
            k = words[int(rng.integers(0, 10))]
            op = int(rng.integers(0, 5))
            if op in (0, 1):        # insert/update
                v = int(rng.integers(-99, 99))
                lines.append(f'd("{k}")={v};')
                model[k] = v
                exp.append(len(model))
                lines.append('y(end+1)=numEntries(d);')
            elif op == 2:           # delete via []
                lines.append(f'd("{k}")=[];')
                model.pop(k, None)
                exp.append(len(model))
                lines.append('y(end+1)=numEntries(d);')
            elif op == 3:           # lookup-or-error
                lines.append(f'try; y(end+1)=d("{k}"); catch; y(end+1)=-777; end;')
                exp.append(model.get(k, -777))
            else:                   # isKey
                lines.append(f'y(end+1)=isKey(d,"{k}");')
                exp.append(1 if k in model else 0)
        if model:
            kk = '[' + ';'.join(f'"{k}"' for k in model) + ']'
            vv = '[' + ';'.join(str(v) for v in model.values()) + ']'
            lines.append(f'y(end+1)=isequal(keys(d),{kk}); y(end+1)=isequal(values(d),{vv});')
            exp += [1, 1]
        else:
            lines.append('y(end+1)=numEntries(d);')
            exp.append(0)
        ELEMENTS += len(exp)
        st, y = run_y(' '.join(lines))
        got = as_list(y) if st == 'ok' else None
        record('SEQ_DICT', got == [float(e) for e in exp],
               ' '.join(lines), f"exp {exp} got {st}:{got} {y if st=='err' else '' }")


def seq_map_char(nseq=350, nops=24):
    global ELEMENTS
    for _ in range(nseq):
        model = {}
        lines = ["m=containers.Map('KeyType','char','ValueType','double'); y=[];"]
        exp = []
        for _ in range(nops):
            k = words[int(rng.integers(0, 10))]
            op = int(rng.integers(0, 5))
            if op in (0, 1):
                v = int(rng.integers(-99, 99))
                lines.append(f"m('{k}')={v};")
                model[k] = v
                exp.append(len(model))
                lines.append('y(end+1)=m.Count;')
            elif op == 2:
                lines.append(f"try; remove(m,'{k}'); catch; end;")
                model.pop(k, None)
                exp.append(len(model))
                lines.append('y(end+1)=m.Count;')
            elif op == 3:
                lines.append(f"try; y(end+1)=m('{k}'); catch; y(end+1)=-777; end;")
                exp.append(model.get(k, -777))
            else:
                lines.append(f"y(end+1)=isKey(m,'{k}');")
                exp.append(1 if k in model else 0)
        if model:
            sk = '{' + ','.join(f"'{k}'" for k in sorted(model)) + '}'
            lines.append(f'y(end+1)=isequal(keys(m),{sk});')
            exp.append(1)
        else:
            lines.append('y(end+1)=m.Count;')
            exp.append(0)
        ELEMENTS += len(exp)
        st, y = run_y(' '.join(lines))
        got = as_list(y) if st == 'ok' else None
        record('SEQ_MAP', got == [float(e) for e in exp],
               ' '.join(lines), f"exp {exp} got {st}:{got} {y if st=='err' else '' }")


seq_dict_string()
seq_map_char()

# ---------------------------------------------------------------- defects
# D01 Map vertcat [m1;m2] errors (documented: single Map, dup keys dropped)
for i in range(40):
    a, b, c = words[i % 16], words[(i + 5) % 16], words[(i + 9) % 16]
    if i % 4 == 0:
        src = (f"m1=containers.Map({{'{a}','{b}'}},{{1,2}}); "
               f"m2=containers.Map({{'{c}'}},{{3}}); m=[m1;m2]; y=m.Count;")
        exp = [3]
    elif i % 4 == 1:   # duplicate key: MATLAB drops the later duplicate
        src = (f"m1=containers.Map({{'{a}'}},{{1}}); "
               f"m2=containers.Map({{'{a}','{c}'}},{{9,3}}); m=[m1;m2]; y=[m.Count m('{a}')];")
        exp = [2, 1]
    elif i % 4 == 2:   # numeric keys
        src = ("m1=containers.Map({1,2},{10,20}); m2=containers.Map({3},{30}); "
               "m=[m1;m2]; y=m.Count;")
        exp = [3]
    else:              # three maps / empty
        src = (f"m1=containers.Map({{'{a}'}},{{1}}); m2=containers.Map; "
               f"m3=containers.Map({{'{b}'}},{{2}}); m=[m1;m2;m3]; y=m.Count;")
        exp = [2]
    check_val('D01', src, exp)

# D02 insert(...,Overwrite=tf) rejected (documented R2023b)
for i in range(40):
    a, b = words[i % 16], words[(i + 3) % 16]
    if i % 2 == 0:     # Overwrite=false keeps existing
        check_val('D02', f'd=dictionary(["{a}"],[1]); d=insert(d,"{a}",99,Overwrite=false); y=d("{a}");', [1])
    else:              # Overwrite=true replaces / inserts new
        check_val('D02', f'd=dictionary(["{a}"],[1]); d=insert(d,"{b}",2,Overwrite=true); y=[numEntries(d) d("{b}")];', [2, 2])

# D03 values(d,"cell") misparsed as key lookup (documented form)
for i in range(40):
    a, b = words[i % 16], words[(i + 7) % 16]
    if i % 2 == 0:
        check_str('D03', f'd=dictionary(["{a}";"{b}"],[1;2]); v=values(d,"cell"); y=class(v);', 'cell')
    else:
        check_val('D03', f'd=dictionary(["{a}";"{b}"],[1;2]); v=values(d,"cell"); y=v{{2}};', [2])

# D04 unconfigured dictionary: keys/values/isKey/entries/lookup must throw
for i in range(40):
    src = ['d=dictionary; k=keys(d); y=numel(k);',
           'd=dictionary; v=values(d); y=numel(v);',
           'd=dictionary; y=isKey(d,"a");',
           'd=dictionary; e=entries(d); y=height(e);',
           'd=dictionary; y=lookup(d,"a",FallbackValue=1);'][i % 5]
    check_err('D04', src)

# D05 cell-valued dictionary: heterogeneous cell values + curly access
for i in range(40):
    a, b = words[i % 16], words[(i + 4) % 16]
    if i % 4 == 0:     # heterogeneous cell constructor (documented)
        check_val('D05', f'd=dictionary(["{a}";"{b}"],{{[1 2];"txt"}}); y=numEntries(d);', [2])
    elif i % 4 == 1:   # curly lookup of cell contents (R2023a)
        check_val('D05', f'd=dictionary(["{a}";"{b}"],{{[1 2];[3 4]}}); y=d{{"{a}"}};', [1, 2])
    elif i % 4 == 2:   # curly assignment into cell dictionary
        check_val('D05', f'd=dictionary(["{a}"],{{[1 2]}}); d{{"{b}"}}="txt"; y=numEntries(d);', [2])
    else:              # configureDictionary cell + curly assign
        check_val('D05', f'd=configureDictionary("string","cell"); d{{"{a}"}}=[1 2]; y=numEntries(d);', [1])

# D06 Map Count class is double, documented uint64
for i in range(40):
    a = words[i % 16]
    if i % 2 == 0:
        check_str('D06', f"m=containers.Map({{'{a}'}},{{1}}); y=class(m.Count);", 'uint64')
    else:
        check_str('D06', "m=containers.Map('KeyType','double','ValueType','any'); y=class(m.Count);", 'uint64')

# D07 vectorised dictionary lookup/isKey loses row shape (elementwise)
for i in range(40):
    a, b = words[i % 16], words[(i + 6) % 16]
    if i % 2 == 0:
        check_shape('D07', f'd=dictionary(["{a}";"{b}"],[1;2]); y=d(["{b}","{a}"]);',
                    (1, 2), [2, 1])
    else:
        check_shape('D07', f'd=dictionary(["{a}"],[1]); y=isKey(d,["{a}","zz9"]);',
                    (1, 2), [1, 0])

# D08 nonscalar value into scalar-typed container silently accepted/retyped
for i in range(40):
    a, b = words[i % 16], words[(i + 8) % 16]
    if i % 2 == 0:     # dictionary double values, [1 2] assignment
        check_err('D08', f'd=dictionary(["{a}"],[1]); d("{b}")=[1 2]; y=numEntries(d);')
    else:              # Map ValueType double, nonscalar insert (Octave errors)
        check_err('D08', f"m=containers.Map({{'{a}'}},{{1}}); m('{b}')=[1 2]; y=m.Count;")

# D09 types(d) undefined (documented object function)
for i in range(40):
    a = words[i % 16]
    if i % 2 == 0:
        check_str('D09', f'd=dictionary(["{a}"],[1]); [kt,vt]=types(d); y=kt;', 'string')
    else:
        check_str('D09', f'd=dictionary([1;2],["x";"y"]); [kt,vt]=types(d); y=vt;', 'string')

# ---------------------------------------------------------------- oracle-uncertain
for i in range(20):    # O01 hetero Map without UniformValues=false
    a, b = words[i % 16], words[(i + 2) % 16]
    check_err('O01', f"m=containers.Map({{'{a}','{b}'}},{{1,'txt'}}); y=m.Count;")
for i in range(20):    # O02 single KeyType/ValueType pair
    check_err('O02', "m=containers.Map('KeyType','char'); y=m.Count;")
for i, fn in enumerate(['lookup', 'insert', 'types'] * 7):   # O03 exist()
    if i < 20:
        check_val('O03', f"y=exist('{fn}');", [0])
for i in range(20):    # O04 keys(d,"cell")
    a = words[i % 16]
    check_str('O04', f'd=dictionary(["{a}"],[1]); k=keys(d,"cell"); y=class(k);', 'cell')
for i in range(20):    # O05 dictionary concatenation
    a, b = words[i % 16], words[(i + 5) % 16]
    check_val('O05', f'd1=dictionary(["{a}"],[1]); d2=dictionary(["{b}"],[2]); d=[d1;d2]; y=numEntries(d);', [2])
for i in range(20):    # O06 remove(d, missing) silence
    a = words[i % 16]
    check_err('O06', f'd=dictionary(["{a}"],[1]); d=remove(d,"zz9"); y=numEntries(d);')
for i, fn in enumerate(['readdictionary', 'writedictionary'] * 10):  # O07
    check_val('O07', f"y=exist('{fn}');", [5])

# ---------------------------------------------------------------- report
print(f"seed={SEED} cases={CASES} elements={ELEMENTS}")
for cls in sorted(TOT_CLS):
    print(f"{cls}: {TOT_CLS[cls] - BY_CLS[cls]}/{TOT_CLS[cls]} green, "
          f"{BY_CLS[cls]} mismatches")
    if cls in EXAMPLES:
        print(f"  e.g. {EXAMPLES[cls][0]}")
        print(f"       {EXAMPLES[cls][1]}")
defects = sum(BY_CLS[c] for c in BY_CLS if c.startswith('D'))
uncertain = sum(BY_CLS[c] for c in BY_CLS if c.startswith('O'))
print(f"defect mismatches={defects} oracle-uncertain mismatches={uncertain}")
