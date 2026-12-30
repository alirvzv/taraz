#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1130 differential fuzzer: categorical family (Lane 2).

First dedicated fuzz pass over categorical since the combined
table+categorical pass at step 358 (recent lanes: table 1126,
optimization 1120, signal 1115, graph 1110, datetime 1105, sparse
1099; string/text was fuzzed at 1016).  Categorical is the grouping
type behind table variables, groupsummary/findgroups and IE survey /
operations data, so silent category loss or wrong counts hit real
users directly.  12 of 13 probed family names exist in mr.py
(categorical, categories, iscategorical, addcats, removecats,
renamecats, reordercats, mergecats, setcats, summary, countcats,
ordinal); defects, if any, are in form/option/semantics.

Oracle: an independent hand model in this script (category list +
code per element, None = <undefined>) implementing documented
MATLAB semantics read this run from MathWorks pages:
- categorical(A): categories are sorted unique values; valueset order
  is kept; values outside valueset are <undefined>; leading/trailing
  spaces are trimmed; NaN, missing string, empty string "" and empty
  char '' in a cell array become <undefined>; duplicate catnames
  merge values into one category.
- Protected (default true iff Ordinal): assignment of a new category
  and concatenation with different categories error; unprotected
  assignment adds the category and unprotected concatenation merges
  the category sets.
- Nominal arrays compare for equality only; ordinal relational
  operators require the same categories in the same order and return
  false where either side is undefined; undefined == undefined is
  false, undefined ~= undefined is true.
- isequal treats undefined as unequal; isequaln treats it as equal;
  nonordinal isequal compares element names across different category
  sets, ordinal requires identical category sets including order.
- countcats: counts per category; a row vector gives a row of counts,
  a column vector a column, a matrix counts per column by default
  (dim argument selects the operating dimension).
- mode(A[,dim]): most frequent category, ties go to the earliest
  category, undefined ignored like NaN.  median: ordinal only.
- fillmissing: <undefined> is the categorical missing value;
  'constant', 'previous', 'next' fill it.
- histcounts(A) on categorical: counts per category in category
  order.  crosstab rows/columns follow category order.
- times (.*): Cartesian product of categories, names joined with a
  space, undefined if either operand element is undefined.
- addcats appends at the end (Before/After position it; ordinal
  requires Before or After); renamecats new names must be unique and
  not duplicate existing names; mergecats defaults the merged name
  to oldcats(1) and ordinal merges must be consecutive; removecats
  with no argument drops unused categories; reordercats needs a full
  permutation; setcats replaces the category set (elements whose
  category vanishes become undefined).
- summary(A) returns a struct whose Counts are the per-category
  counts (R2024b array summary; categorical summary predates it).
- categories(A, type) since R2024a returns the list as 'string' or
  'categorical' when asked.
- Growing an array by assignment fills the gap with <undefined>.
- flip/fliplr/flipud/rot90/circshift/cat/squeeze act on categorical
  arrays as on any array; squeeze removes singleton dimensions only.

Not asserted: display formatting, exact error text, histogram/bar/pie
graphics objects, pattern matching in mergecats, tall arrays,
datetime/duration input construction beyond existence.
"""
from collections import Counter

import numpy as np

import mr

SEED = 11301130
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)

POOL = ["alpha", "beta", "gamma", "delta", "epsilon"]


def cell(names):
    return "{" + ",".join("'%s'" % n for n in names) + "}"


def cell_col(names):
    return "{" + ";".join("'%s'" % n for n in names) + "}"


def val_of(v):
    if isinstance(v, np.ndarray):
        return v
    data = getattr(v, "data", None)
    return data if isinstance(data, list) else v


def num_eq(got, want):
    """Shape-sensitive numeric/logical comparison, NaN == NaN."""
    try:
        g = np.asarray(got, dtype=float)
        w = np.asarray(want, dtype=float)
    except Exception:  # noqa: BLE001
        return False
    if g.shape != w.shape:
        return False
    return bool(np.all((g == w) | (np.isnan(g) & np.isnan(w))))


def names_eq(got, want):
    """Shape-sensitive nested-name comparison; None = <undefined>."""
    if not isinstance(got, list) or len(got) != len(want):
        return False
    for grow, wrow in zip(got, want):
        if not isinstance(grow, list) or len(grow) != len(wrow):
            return False
        for g, w in zip(grow, wrow):
            if g != w:
                return False
    return True


def check_num(cls, src, want):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want, dtype=float).size)
    try:
        got = val_of(mr.run_source(src).env["y"])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:100], repr(want)[:100]))
        return
    if not num_eq(got, want):
        g = got.tolist() if isinstance(got, np.ndarray) else got
        MISMATCHES.append((cls, src, repr(g)[:110], repr(want)[:110]))


def check_names(cls, src, want):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += sum(len(r) for r in want)
    try:
        got = val_of(mr.run_source(src).env["y"])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:100], repr(want)[:100]))
        return
    if not names_eq(got, want):
        MISMATCHES.append((cls, src, repr(got)[:110], repr(want)[:110]))


def check_err(cls, src):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    MISMATCHES.append((cls, src, "no error", "error"))


def make(rng, ordinal=False, protected=None, n=None, allow_undef=True):
    """Random categorical: returns (src_assign_c, cats, data list)."""
    k = int(rng.integers(2, 5))
    cats = list(rng.choice(POOL, size=k, replace=False))
    if n is None:
        n = int(rng.integers(1, 10))
    data = []
    for _ in range(n):
        if allow_undef and rng.random() < 0.15:
            data.append(None)
        else:
            data.append(cats[int(rng.integers(0, k))])
    raw = [d if d is not None else "zz_out" for d in data]
    src = "c=categorical(%s,%s" % (cell(raw), cell(cats))
    if ordinal:
        src += ",'Ordinal',true"
    if protected is not None:
        src += ",'Protected',%s" % ("true" if protected else "false")
    src += ");"
    return src, cats, data


def codes(cats, data):
    return [float(cats.index(d) + 1) if d is not None else float("nan")
            for d in data]


def counts(cats, data):
    c = Counter(d for d in data if d is not None)
    return [float(c.get(cat, 0)) for cat in cats]


# ---------------------------------------------------------------- green core
for _ in range(220):
    src, cats, data = make(rng)
    check_names("green-construct", src + " y=categories(c);",
                [[c] for c in cats])
    check_num("green-construct", src + " y=double(c);", [codes(cats, data)])
    check_names("green-construct", src + " y=string(c);", [data])
    check_names("green-construct", src + " y=cellstr(c);",
                [[d if d is not None else "" for d in data]])
    check_num("green-construct", src + " y=isundefined(c);",
              [[d is None for d in data]])
    check_num("green-construct", src + " y=ismissing(c);",
              [[d is None for d in data]])
    check_num("green-construct", src + " y=iscategorical(c);", [[True]])
    check_num("green-construct", src + " y=isordinal(c);", [[False]])
    probe = cats[int(rng.integers(0, len(cats)))]
    check_num("green-compare", src + " y=c=='%s';" % probe,
              [[d == probe for d in data]])
    check_num("green-compare", src + " y=c~='%s';" % probe,
              [[d != probe for d in data]])
    check_num("green-compare", src + " y=c==c;",
              [[d is not None for d in data]])
    check_num("green-compare", src + " y=c~=c;",
              [[d is None for d in data]])
    subset = list(rng.choice(cats + ["zz_out"],
                              size=int(rng.integers(1, 4)), replace=False))
    check_num("green-compare",
              src + " y=ismember(c,%s);" % cell(subset),
              [[d in subset for d in data]])
    check_num("green-compare",
              src + " y=iscategory(c,%s);" % cell(subset),
              [[s in cats for s in subset]])
    # sort / unique by category order, undefined last asc, first desc
    order = sorted(data, key=lambda d: (d is None,
                                        cats.index(d) if d else 0))
    check_names("green-sort", src + " y=string(sort(c));", [order])
    check_names("green-sort", src + " y=string(sort(c,'descend'));",
                [list(reversed(order))])
    uniq = [c for c in cats if c in data] + [None] * data.count(None)
    check_names("green-sort", src + " y=string(unique(c));", [uniq])
    stable = []
    for d in data:
        if d is None or d not in stable:
            stable.append(d)
    check_names("green-sort", src + " y=string(unique(c,'stable'));",
                [stable])
    present = [c for c in cats if c in data]
    check_num("green-group", src + " y=findgroups(c);",
              [[float(present.index(d) + 1) if d is not None
                else float("nan") for d in data]])
    gc = [v for v in counts(cats, data) if v > 0]
    if None in data:  # undefined forms its own group, listed last
        gc = gc + [float(data.count(None))]
    check_num("green-group", src + " y=groupcounts(c);",
              [[v] for v in gc])

# construction forms: sorted unique, numeric, logical, trim, duplicates
for _ in range(160):
    n = int(rng.integers(1, 9))
    data = [POOL[int(rng.integers(0, 4))] for _ in range(n)]
    check_names("green-construct",
                "c=categorical(%s); y=categories(c);" % cell(data),
                [[c] for c in sorted(set(data))])
    vals = sorted(rng.choice(np.arange(1, 30), size=3, replace=False))
    names = list(rng.choice(POOL, size=3, replace=False))
    pick = [int(rng.integers(0, 4)) for _ in range(n)]  # 3 = outside
    raw = [int(vals[p]) if p < 3 else 99 for p in pick]
    want = [names[p] if p < 3 else None for p in pick]
    check_names("green-construct",
                "c=categorical([%s],[%s],%s); y=string(c);"
                % (" ".join(map(str, raw)),
                   " ".join(str(int(v)) for v in vals), cell(names)),
                [want])
    bits = [bool(rng.integers(0, 2)) for _ in range(n)]
    check_names("green-construct",
                "c=categorical([%s]); y=categories(c);"
                % " ".join("true" if b else "false" for b in bits),
                [["false"], ["true"]])
    spaced = [" %s " % d for d in data]
    check_names("green-construct",
                "c=categorical(%s); y=string(c);" % cell(spaced), [data])
    check_num("green-construct",
              "c=categorical([1 NaN 2 NaN]); y=isundefined(c);",
              [[False, True, False, True]])
    # duplicate catnames merge
    check_num("green-construct",
              "c=categorical([1 2 3 1],[1 2 3],{'lo','lo','hi'});"
              " y=countcats(c');", [[3.0], [1.0]])

# category editing: add/remove/rename/merge/reorder/set
for _ in range(200):
    src, cats, data = make(rng)
    new = "zeta"
    check_names("green-edit", src + " c=addcats(c,'%s'); y=categories(c);"
                % new, [[c] for c in cats + [new]])
    pos = int(rng.integers(0, len(cats)))
    check_names("green-edit",
                src + " c=addcats(c,'%s','Before','%s'); y=categories(c);"
                % (new, cats[pos]),
                [[c] for c in cats[:pos] + [new] + cats[pos:]])
    check_names("green-edit",
                src + " c=addcats(c,'%s','After','%s'); y=categories(c);"
                % (new, cats[pos]),
                [[c] for c in cats[:pos + 1] + [new] + cats[pos + 1:]])
    used = [c for c in cats if c in data]
    check_names("green-edit", src + " c=removecats(c); y=categories(c);",
                [[c] for c in used])
    victim = cats[int(rng.integers(0, len(cats)))]
    check_names("green-edit",
                src + " c=removecats(c,'%s'); y=string(c);" % victim,
                [[None if d == victim else d for d in data]])
    check_names("green-edit",
                src + " c=renamecats(c,'%s','renamed'); y=string(c);"
                % victim,
                [["renamed" if d == victim else d for d in data]])
    renamed_all = ["r%d" % i for i in range(len(cats))]
    check_names("green-edit",
                src + " c=renamecats(c,%s); y=categories(c);"
                % cell(renamed_all), [[c] for c in renamed_all])
    if len(cats) >= 2:
        pair = cats[:2]
        merged = ["merged"] + cats[2:]
        check_names("green-edit",
                    src + " c=mergecats(c,%s,'merged'); y=categories(c);"
                    % cell(pair), [[c] for c in merged])
        check_names("green-edit",
                    src + " c=mergecats(c,%s); y=string(c);" % cell(pair),
                    [[pair[0] if d in pair else d for d in data]])
    perm = list(rng.permutation(cats))
    check_names("green-edit",
                src + " c=reordercats(c,%s); y=categories(c);" % cell(perm),
                [[c] for c in perm])
    check_num("green-edit",
              src + " c=reordercats(c,%s); y=double(c);" % cell(perm),
              [codes(perm, data)])
    subset = cats[1:] + ["zeta"]
    check_names("green-edit",
                src + " c=setcats(c,%s); y=string(c);" % cell(subset),
                [[d if d in subset else None for d in data]])

# ordinal comparisons and extremes
for _ in range(160):
    src, cats, data = make(rng, ordinal=True)
    probe = cats[int(rng.integers(0, len(cats)))]
    pi = cats.index(probe)
    for op, fn in [("<", lambda i: i < pi), ("<=", lambda i: i <= pi),
                   (">", lambda i: i > pi), (">=", lambda i: i >= pi)]:
        check_num("green-ordinal",
                  src + " y=c%s'%s';" % (op, probe),
                  [[bool(d is not None and fn(cats.index(d)))
                    for d in data]])
    present = [cats.index(d) for d in data if d is not None]
    if present:
        check_names("D16-minmax-ordinal", src + " y=string(min(c));",
                    [[cats[min(present)]]])
        check_names("D16-minmax-ordinal", src + " y=string(max(c));",
                    [[cats[max(present)]]])
    check_err("D16-minmax-ordinal",
              src.replace("'Ordinal',true", "'Ordinal',false")
              + " y=min(c);")
    check_err("D16-minmax-ordinal",
              src.replace("'Ordinal',true", "'Ordinal',false")
              + " y=max(c);")
    check_num("green-ordinal", src + " y=isordinal(c);", [[True]])
    check_err("green-ordinal",
              src.replace("'Ordinal',true", "'Ordinal',false")
              + " y=c<'%s';" % probe)

# matrix shape: countcats per column / dim, indexing, transpose, reshape
for _ in range(120):
    src, cats, data = make(rng, n=6)
    raw = [d if d is not None else "zz_out" for d in data]
    mat = "c=categorical({%s;%s},%s);" % (
        ",".join("'%s'" % x for x in raw[:3]),
        ",".join("'%s'" % x for x in raw[3:]), cell(cats))
    col_counts = [[counts(cats, [data[j], data[j + 3]])[i]
                   for j in range(3)] for i in range(len(cats))]
    check_num("green-matrix", mat + " y=countcats(c);", col_counts)
    row_counts = [counts(cats, data[:3]), counts(cats, data[3:])]
    check_num("green-matrix", mat + " y=countcats(c,2);", row_counts)
    check_names("green-matrix", mat + " y=string(c(2,:));", [data[3:]])
    check_names("green-matrix", mat + " y=string(c(:,2));",
                [[data[1]], [data[4]]])
    check_names("green-matrix", mat + " y=string(c');",
                [[data[0], data[3]], [data[1], data[4]],
                 [data[2], data[5]]])
    seq = [data[0], data[3], data[1], data[4], data[2], data[5]]
    check_names("green-matrix", mat + " y=string(reshape(c,3,2));",
                [[seq[0], seq[3]], [seq[1], seq[4]], [seq[2], seq[5]]])
    check_num("green-matrix", mat + " y=size(c);", [[2.0, 3.0]])

# discretize / table grouping stay green (witnessed at 146/1126, rechecked)
for _ in range(60):
    x = [float(v) for v in rng.integers(0, 13, size=5)]
    want = []
    for v in x:
        if v < 4:
            want.append("[0, 4)")
        elif v < 8:
            want.append("[4, 8)")
        elif v <= 12:
            want.append("[8, 12]")
        else:
            want.append(None)
    check_names("green-discretize",
                "y=string(discretize([%s],[0 4 8 12],'categorical'));"
                % " ".join(str(v) for v in x), [want])

# ------------------------------------------------------- suspected defects
# D01 countcats orientation for a row vector (row in -> row counts out)
for _ in range(120):
    src, cats, data = make(rng)
    check_num("D01-countcats-row", src + " y=countcats(c);",
              [counts(cats, data)])
    col_src = src.replace("categorical({", "categorical({", 1)
    check_num("D01-countcats-row", src + " y=countcats(c');",
              [[v] for v in counts(cats, data)])

# D02 mode (nominal and ordinal, ties to earliest category, undef ignored)
for _ in range(120):
    src, cats, data = make(rng, ordinal=bool(rng.integers(0, 2)))
    cnt = counts(cats, data)
    if max(cnt) == 0:
        continue
    best = cats[int(np.argmax(cnt))]
    check_names("D02-mode", src + " y=string(mode(c));", [[best]])
    check_num("D02-mode", src + " [m,y]=mode(c);", [[max(cnt)]])

# D03 median of ordinal (odd count of defined elements: exact middle)
for _ in range(120):
    src, cats, data = make(rng, ordinal=True, n=7, allow_undef=False)
    idx = sorted(cats.index(d) for d in data)
    check_names("D03-median-ordinal", src + " y=string(median(c));",
                [[cats[idx[3]]]])

# D04 fillmissing constant / previous / next
for _ in range(120):
    src, cats, data = make(rng)
    fill = cats[0]
    check_names("D04-fillmissing",
                src + " y=string(fillmissing(c,'constant','%s'));" % fill,
                [[d if d is not None else fill for d in data]])
    prev, out = None, []
    for d in data:
        if d is not None:
            prev = d
        out.append(d if d is not None else prev)
    check_names("D04-fillmissing",
                src + " y=string(fillmissing(c,'previous'));", [out])
    nxt, out = None, [None] * len(data)
    for i in range(len(data) - 1, -1, -1):
        if data[i] is not None:
            nxt = data[i]
        out[i] = data[i] if data[i] is not None else nxt
    check_names("D04-fillmissing",
                src + " y=string(fillmissing(c,'next'));", [out])

# D05 histcounts on categorical: counts per category, category order
for _ in range(100):
    src, cats, data = make(rng)
    check_num("D05-histcounts", src + " y=histcounts(c);",
              [counts(cats, data)])

# D06 crosstab category-order count matrix
for _ in range(100):
    src, cats, data = make(rng, n=8)
    cats2 = list(rng.choice(POOL, size=3, replace=False))
    data2 = [cats2[int(rng.integers(0, 3))] for _ in range(8)]
    want = [[float(sum(1 for a, b in zip(data, data2)
                        if a == ca and b == cb)) for cb in cats2]
            for ca in cats]
    check_num("D06-crosstab",
              src + " d=categorical(%s,%s); y=crosstab(c,d);"
              % (cell(data2), cell(cats2)), want)

# D07 times: Cartesian product, space-joined names, undefined propagates
for _ in range(100):
    src, cats, data = make(rng, n=6)
    cats2 = list(rng.choice(POOL, size=3, replace=False))
    data2 = [cats2[int(rng.integers(0, 3))] if rng.random() > 0.15 else None
             for _ in range(6)]
    raw2 = [d if d is not None else "zz_out" for d in data2]
    want = ["%s %s" % (a, b) if a is not None and b is not None else None
            for a, b in zip(data, data2)]
    check_names("D07-times",
                src + " d=categorical(%s,%s); y=string(c.*d);"
                % (cell(raw2), cell(cats2)), [want])

# D08 unprotected concatenation merges the category sets
for _ in range(120):
    src, cats, data = make(rng, n=3)
    extra = [c for c in POOL if c not in cats]
    cats2 = cats[1:] + extra[:1]
    data2 = [cats2[int(rng.integers(0, len(cats2)))] for _ in range(2)]
    merged = cats + [c for c in cats2 if c not in cats]
    base = src + " d=categorical(%s,%s);" % (cell(data2), cell(cats2))
    check_names("D08-concat-merge", base + " e=[c d]; y=categories(e);",
                [[c] for c in merged])
    check_names("D08-concat-merge", base + " e=[c';d']; y=categories(e);",
                [[c] for c in merged])
    check_num("D08-concat-merge", base + " e=[c d]; y=countcats(e');",
              [[v] for v in counts(merged, data + data2)])
    # protected / ordinal concatenation with different categories errors
    check_err("green-concat-err",
              src.replace(");", ",'Protected',true);", 1)
              + " d=categorical(%s,%s,'Protected',true); y=[c d];"
              % (cell(data2), cell(cats2)))

# D09 growth by assignment fills the gap with <undefined>
for _ in range(80):
    src, cats, data = make(rng, n=2, allow_undef=False)
    gap = int(rng.integers(1, 4))
    pos = 2 + gap + 1
    check_num("D09-growth-gap",
              src + " c(%d)='%s'; y=isundefined(c);" % (pos, cats[0]),
              [[False, False] + [True] * gap + [False]])
    check_names("D09-growth-gap",
                src + " c(%d)='%s'; y=string(c);" % (pos, cats[0]),
                [data + [None] * gap + [cats[0]]])

# D10 isequal / isequaln with undefined; ordinal category order matters
for _ in range(80):
    src, cats, data = make(rng)
    has_undef = None in data
    check_num("D10-isequal-undef", src + " y=isequal(c,c);",
              [[not has_undef]])
    check_num("D10-isequal-undef", src + " y=isequaln(c,c);", [[True]])
    if len(cats) >= 2:
        rev = list(reversed(cats))
        raw = [d if d is not None else "zz_out" for d in data]
        check_num("D10-isequal-undef",
                  src + " d=categorical(%s,%s,'Ordinal',true);"
                  " e=categorical(%s,%s,'Ordinal',true); y=isequal(d,e);"
                  % (cell(raw), cell(cats), cell(raw), cell(rev)),
                  [[False]])

# D11 ordinal comparison across different category order must error
for _ in range(60):
    src, cats, data = make(rng, ordinal=True, n=3)
    if len(cats) < 2:
        continue
    rev = list(reversed(cats))
    raw = [d if d is not None else "zz_out" for d in data]
    check_err("D11-ordinal-compare-cats",
              src + " d=categorical(%s,%s,'Ordinal',true); y=c<d;"
              % (cell(raw), cell(rev)))
    check_err("D11-ordinal-compare-cats",
              src + " d=categorical(%s,%s,'Ordinal',true); y=c==d;"
              % (cell(raw), cell(rev)))

# D12 array manipulation: flip family, circshift, cat dim 3, squeeze shape
for _ in range(80):
    src, cats, data = make(rng, n=4, allow_undef=False)
    check_names("D12-array-manip", src + " y=string(flip(c));",
                [list(reversed(data))])
    check_names("D12-array-manip", src + " y=string(fliplr(c));",
                [list(reversed(data))])
    check_names("D12-array-manip", src + " y=string(flipud(c'));",
                [[d] for d in reversed(data)])
    check_names("D12-array-manip", src + " y=string(circshift(c,1));",
                [[data[-1]] + data[:-1]])
    check_num("D12-array-manip", src + " e=cat(3,c,c); y=size(e);",
              [[1.0, 4.0, 2.0]])
    check_num("D12-array-manip", src + " y=size(squeeze(c));",
              [[1.0, 4.0]])
    check_num("D12-array-manip", src + " y=size(squeeze(c'));", [[4.0, 1.0]])

# D13 summary Counts for a row vector
for _ in range(80):
    src, cats, data = make(rng)
    check_num("D13-summary-row", src + " s=summary(c); y=s.Counts;",
              [counts(cats, data)])
    check_num("D13-summary-row", src + " s=summary(c'); y=s.Counts;",
              [[v] for v in counts(cats, data)])

# D14 categories(A,'string'/'categorical') output-type form (R2024a)
for _ in range(40):
    src, cats, data = make(rng)
    check_names("D14-categories-type",
                src + " y=categories(c,'string');", [[c] for c in cats])
    check_names("D14-categories-type",
                src + " y=string(categories(c,'categorical'));", [cats])

# D15 empty char '' (and blank after trim) in a cell array is undefined
for _ in range(60):
    src, cats, data = make(rng, n=3, allow_undef=False)
    raw = data + [""]
    check_num("D15-empty-undef",
              "c=categorical(%s); y=isundefined(c);" % cell(raw),
              [[False, False, False, True]])
    check_names("D15-empty-undef",
                "c=categorical(%s); y=categories(c);" % cell(raw),
                [[c] for c in sorted(set(data))])

# deterministic edge / error cases
check_err("green-err",
          "c=categorical({'b','a'},{'a','b'},'Ordinal',true);"
          " c=addcats(c,'z');")
check_err("green-err", "c=categorical({'b','a'}); c=renamecats(c,'a','b');")
check_err("green-err", "c=categorical({'b','a'}); c=removecats(c,'z');")
check_err("green-err",
          "c=categorical({'b','a','c'}); c=reordercats(c,{'c','a'});")
check_err("green-err",
          "c=categorical({'b','a','c'},{'a','b','c'},'Ordinal',true);"
          " c=mergecats(c,{'a','c'},'ac');")
check_err("green-err",
          "c=categorical({'b','a'},{'a','b'},'Protected',true); c(1)='z';")
check_err("green-err", "c=categorical({'b','a'}); y=c+1;")
check_num("green-err", "y=size(categorical(zeros(0,3)));", [[0.0, 3.0]])
check_num("green-err", "c=categorical({'b','a'}); y=length(c);", [[2.0]])
check_names("D17-logical-index-orient",
            "c=categorical({'b','a','b'}); y=string(c(c=='b'));", [["b", "b"]])
check_names("D17-logical-index-orient",
            "c=categorical({'b';'a';'b'}); y=string(c(c=='b'));",
            [["b"], ["b"]])
check_names("green-err",
            "c=categorical({'b','a'}); c(end+1)='z'; y=categories(c);",
            [["a"], ["b"], ["z"]])

if __name__ == "__main__":
    by = Counter(cls for cls, *_ in MISMATCHES)
    print("seed=%d cases=%d elements=%d mismatches=%d classes=%d"
          % (SEED, CASES, ELEMENTS, len(MISMATCHES), len(by)))
    for cls, n in sorted(by.items()):
        print("  %s: %d" % (cls, n))
        seen = [m for m in MISMATCHES if m[0] == cls][:3]
        for _, repro, got, want in seen:
            print("    repro: %s\n      got %s want %s" % (repro, got, want))
