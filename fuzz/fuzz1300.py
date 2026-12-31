#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1300 differential fuzzer: categorical family, deep pass (Lane 4).

Last dedicated categorical pass was step 1130 (13,438 cases, 17 defect
classes).  Spot-checked this run: the 1130 classes are closed (countcats
row orientation, mode/median/fillmissing/histcounts/crosstab present,
.* cartesian product, unprotected concatenation merging categories,
growth gap undefined, isequal with undefined, flip, summary row Counts,
categories output types present, empty char undefined, ordinal min/max
by category order, logical indexing orientation) and are not recounted.
Recent families: polynomial 1293, table 1286, logical/bitwise 1277,
datetime/duration 1271, JSON 1263, string 1211.  Categorical (1130) is
the oldest uncovered family; it is the grouping type behind table
variables, groupsummary/findgroups and IE survey/operations data.

Oracle: independent Python model (category list + per-element name or
None for undefined) plus documented MATLAB semantics read this run
(MathWorks pages): categorical input types incl. datetime/duration and
undefined conversions (NaN, missing/empty string, empty char, NaT);
categories OutputType name-value since R2024a returning a column list
(example output 3x1); union/intersect/setdiff/setxor return sorted
order, ordinal inputs must have the same categories in the same order,
'rows' supported for categorical; unique TreatMissingAsDistinct since
R2026a; findgroups returns NaN for undefined (green, not a defect);
countcats(A,2) counts along rows giving one row per input row and one
column per category; summary(A,dim) counts along dim; groupcounts /
groupsummary IncludeMissingGroups and IncludeEmptyGroups; discretize
'categorical' returns an ordinal categorical, IncludedEdge; median of
ordinal categorical at the midpoint of central category positions,
half-category tie to the higher category; repelem and numeric casts
(single/integer) apply to categorical codes as double does; char of a
categorical array is a padded character array; splitapply applies the
function to each group's slice of the data, categorical included;
discretize accepts datetime/duration data and edges.
Defect classes:
  D01 union of nominal categoricals is not in sorted order
      (union({'d','b'},{'a','c'}) -> b a d c, categories b d a c).
  D02 set operations on ordinal categoricals with different category
      order do not error (union silently merges, intersect is empty).
  D03 categories OutputType name-value rejected (documented R2024a).
  D04 countcats(A,2) transposed for matrices (column vector is fine).
  D04 summary Counts wrong with dim=2 (transposed for matrices,
      one-hot per element for a row vector) and with the Statistics
      name-value (one-hot).
  D05 categorical(char matrix) collapses to the first row only.
  D06 repelem on categorical errors.
  D07 single/integer casts of categorical error (double works).
  D08 discretize of datetime/duration errors, incl. 'categorical'.
  D09 groupsummary array form with row-vector data/groupvars returns
      the raw data and BC=1 instead of per-group results.
  D10 splitapply with categorical data errors.
  D11 'rows' set operations on categorical error (unique 'rows' works).
  D12 char(categorical) returns a cell array, not a character array.
Oracle-uncertain (counted separately, NOT defects):
  O01 category names from duration values ('0.0416667 days' vs the
      duration text form), O02 addcats of an existing category does
      not error, O03 standardizeMissing keeps the replaced category
      in the category list, O04 fillmissing 'constant' with a new
      category name on an unprotected array adds the category.
Not asserted: display formatting, exact error text, histogram/bar/pie
graphics, pattern objects in mergecats/removecats (startsWithPattern
undefined in taraz; string-pattern family), legacy ordinal() function
(Statistics Toolbox nominal/ordinal, not recommended; absent here).
"""
import random
from collections import Counter

import mr

SEED = 13001300
rng = random.Random(SEED)
CASES = 0
ELEMENTS = 0
MISMATCHES = []
BY_CLS = Counter()
POOL = ["a", "b", "c", "d", "e"]


def record(cls, label, src, got):
    MISMATCHES.append((cls, label, src, str(got)[:120]))


def run(src):
    return mr.run_source(src).env["y"]


def truthy(v):
    d = getattr(v, "data", v)
    try:
        import numpy as np
        a = np.asarray(d)
        return a.size == 1 and bool(a.ravel()[0])
    except Exception:
        return bool(d)


def check(cls, label, src, elements=1):
    """src must set y to a logical scalar: true iff oracle matches."""
    global CASES, ELEMENTS
    CASES += 1
    BY_CLS[cls] += 1
    ELEMENTS += elements
    try:
        ok = truthy(run(src))
    except Exception as e:
        record(cls, label, src, "ERR " + str(e)[:90])
        return
    if not ok:
        record(cls, label, src, "false")


def check_err(cls, label, expr):
    src = "y=false; try; %s; catch; y=true; end;" % expr
    check(cls, label, src, 1)


def cellrow(names):
    return "{" + ",".join("'%s'" % n for n in names) + "}"


def cellcol(names):
    return "{" + ";".join("'%s'" % n for n in names) + "}"


def cellmat(rows):
    return "{" + ";".join(",".join("'%s'" % n for n in r) for r in rows) + "}"


def strrow(names):
    return "[" + " ".join('"%s"' % n for n in names) + "]"


def strcol(names):
    return "[" + ";".join('"%s"' % n for n in names) + "]"


def strmat(rows):
    return "[" + ";".join(" ".join('"%s"' % n for n in r) for r in rows) + "]"


def numrow(vals):
    return "[" + " ".join(repr(v) for v in vals) + "]"


def numcol(vals):
    return "[" + ";".join(repr(v) for v in vals) + "]"


def nummat(rows):
    return "[" + ";".join(" ".join(repr(v) for v in r) for r in rows) + "]"


def rand_names(n, pool=POOL, undef=0.0):
    out = []
    for _ in range(n):
        out.append("" if rng.random() < undef else rng.choice(pool))
    return out


def cats_of(names):
    return sorted({n for n in names if n})


def codes_of(names, cats):
    return [(cats.index(n) + 1) if n else float("nan") for n in names]


# ---------------------------------------------------------------- S01
# Construction and conversions vs the Python model.
for trial in range(260):
    n = rng.randint(1, 9)
    names = rand_names(n, undef=0.15)
    cats = cats_of(names)
    if not cats:
        continue
    col = rng.random() < 0.5
    lit = cellcol(names) if col else cellrow(names)
    want_str = strcol(names) if col else strrow(names)
    # string() of undefined is <missing>; compare defined mask + names
    # via cellstr (undefined -> '') which is shape-exact.
    want_cell = cellcol(names) if col else cellrow(names)
    src = ("c=categorical(%s); y=isequal(categories(c),%s) && "
           "isequal(cellstr(c),%s) && isequaln(double(c),%s) && "
           "isequal(isundefined(c),%s) && iscategorical(c) && "
           "~isordinal(c) && ~isprotected(c);"
           % (lit, cellcol(cats), want_cell,
              numcol(codes_of(names, cats)) if col
              else numrow(codes_of(names, cats)),
              numcol([1 if not x else 0 for x in names]) if col
              else numrow([1 if not x else 0 for x in names])))
    # isundefined is logical; isequal against numeric 0/1 may differ:
    src = src.replace("isequal(isundefined(c),",
                      "isequal(double(isundefined(c)),")
    check("S01", "construct-cellstr", src, 3 * n + len(cats))

for trial in range(140):
    # explicit valueset order (superset), ordinal and protected flags
    cats = rng.sample(POOL, rng.randint(2, 5))
    n = rng.randint(1, 8)
    names = [rng.choice(cats + ["zz", ""]) for _ in range(n)]
    ordinal = rng.random() < 0.5
    opts = ",'Ordinal',true" if ordinal else ""
    defined = [x if x in cats else "" for x in names]
    src = ("c=categorical(%s,%s%s); y=isequal(categories(c),%s) && "
           "isequal(cellstr(c),%s) && isordinal(c)==%s && "
           "isprotected(c)==%s;"
           % (cellrow(names), cellrow(cats), opts, cellcol(cats),
              cellrow(defined), "true" if ordinal else "false",
              "true" if ordinal else "false"))
    check("S01", "construct-valueset", src, 2 * n + len(cats))

for trial in range(120):
    # numeric / logical / string inputs, catnames merging duplicates
    vals = [rng.randint(1, 4) for _ in range(rng.randint(1, 8))]
    names_map = {1: "one", 2: "two", 3: "two", 4: "four"}
    want = [names_map[v] for v in vals]
    src = ("c=categorical(%s,[1 2 3 4],{'one','two','two','four'}); "
           "y=isequal(cellstr(c),%s) && isequal(categories(c),%s);"
           % (numrow(vals), cellrow(want),
              cellcol(["one", "two", "four"])))
    check("S01", "construct-numeric-catnames", src, len(vals) + 3)
    lv = [rng.randint(0, 1) for _ in range(rng.randint(1, 6))]
    src = ("c=categorical(logical(%s)); y=isequal(cellstr(c),%s) && "
           "isequal(categories(c),{'false';'true'});"
           % (numrow(lv), cellrow(["true" if v else "false" for v in lv])))
    check("S01", "construct-logical", src, len(lv) + 2)
    names = rand_names(rng.randint(1, 7))
    src = ("c=categorical(%s); y=isequal(string(c),%s);"
           % (strrow(names), strrow(names)))
    check("S01", "construct-string", src, len(names))

for trial in range(80):
    # trimming, datetime values, iscategory / ismissing
    names = rand_names(rng.randint(2, 6))
    padded = [" %s " % x for x in names]
    src = ("c=categorical(%s); y=isequal(cellstr(c),%s);"
           % (cellrow(padded), cellrow(names)))
    check("S01", "trim", src, len(names))
    days = [rng.randint(1, 28) for _ in range(rng.randint(1, 5))]
    want = ["%02d-Jan-2024" % d for d in days]
    src = ("c=categorical(datetime(2024,1,%s)); "
           "y=isequal(cellstr(c),%s);"
           % (numrow(days), cellrow(want)))
    check("S01", "construct-datetime", src, len(days))
    cats = rng.sample(POOL, 3)
    probe = [rng.choice(POOL + ["zz"]) for _ in range(4)]
    src = ("c=categorical(%s,%s); y=isequal(iscategory(c,%s),%s) && "
           "isequal(double(ismissing(c)),%s);"
           % (cellrow(cats), cellrow(cats), cellrow(probe),
              numrow([1 if p in cats else 0 for p in probe]),
              numrow([0] * len(cats))))
    src = src.replace("isequal(iscategory(c,%s),%s)" % (cellrow(probe),
              numrow([1 if p in cats else 0 for p in probe])),
              "isequal(double(iscategory(c,%s)),%s)" % (cellrow(probe),
              numrow([1 if p in cats else 0 for p in probe])))
    check("S01", "iscategory-ismissing", src, 4 + len(cats))

# ---------------------------------------------------------------- S02
# Comparisons, sorting, unique, membership, indexing, assignment.
for trial in range(200):
    n = rng.randint(1, 9)
    names = rand_names(n, undef=0.15)
    cats = cats_of(names)
    if not cats:
        continue
    target = rng.choice(POOL)
    src = ("c=categorical(%s); y=isequal(double(c=='%s'),%s) && "
           "isequal(double(c~='%s'),%s) && "
           "isequal(double(c==\"%s\"),%s);"
           % (cellrow(names), target,
              numrow([1 if x == target else 0 for x in names]), target,
              numrow([1 if x != target else 0 for x in names]), target,
              numrow([1 if x == target else 0 for x in names])))
    check("S02", "eq-name", src, 3 * n)
    asc = sorted(names, key=lambda x: (x == "", cats.index(x) if x else 0))
    desc = sorted(names, key=lambda x: (x != "",
                                        -cats.index(x) if x else 0))
    src = ("c=categorical(%s); y=isequal(cellstr(sort(c)),%s) && "
           "isequal(cellstr(sort(c,'descend')),%s);"
           % (cellrow(names), cellrow(asc), cellrow(desc)))
    check("S02", "sort", src, 2 * n)
    uniq = [c for c in cats if c in names] + [""] * names.count("")
    stable = []
    for x in names:
        if not x or x not in stable:
            stable.append(x)
    src = ("c=categorical(%s); y=isequal(cellstr(unique(c)),%s) && "
           "isequal(cellstr(unique(c,'stable')),%s) && "
           "isequal(cellstr(unique(c,'TreatMissingAsDistinct',false)),%s);"
           % (cellrow(names), cellrow(uniq), cellrow(stable),
              cellrow([c for c in cats if c in names]
                      + ([""] if "" in names else []))))
    check("S02", "unique", src, len(uniq) + len(stable) + len(cats))
    probe = rand_names(rng.randint(1, 6), undef=0.2)
    loc = [(names.index(p) + 1) if p and p in names else 0 for p in probe]
    src = ("[tf,lc]=ismember(categorical(%s),categorical(%s)); "
           "y=isequal(double(tf),%s) && isequal(lc,%s);"
           % (cellrow(probe), cellrow(names),
              numrow([1 if v else 0 for v in loc]), numrow(loc)))
    check("S02", "ismember", src, 2 * len(probe))

for trial in range(140):
    # ordinal relational comparisons by category order
    cats = rng.sample(POOL, rng.randint(2, 5))
    n = rng.randint(1, 8)
    names = [rng.choice(cats + [""]) for _ in range(n)]
    defined = [x if x in cats else "" for x in names]
    pivot = rng.choice(cats)
    pi = cats.index(pivot)
    lt = [1 if x and cats.index(x) < pi else 0 for x in defined]
    ge = [1 if x and cats.index(x) >= pi else 0 for x in defined]
    src = ("c=categorical(%s,%s,'Ordinal',true); "
           "y=isequal(double(c<'%s'),%s) && isequal(double(c>='%s'),%s);"
           % (cellrow(names), cellrow(cats), pivot, numrow(lt),
              pivot, numrow(ge)))
    check("S02", "ordinal-relational", src, 2 * n)
    # indexing / transpose / reshape / repmat / flip family
    rows = [rand_names(3) for _ in range(2)]
    flat_colmajor = [rows[0][0], rows[1][0], rows[0][1], rows[1][1],
                     rows[0][2], rows[1][2]]
    src = ("c=categorical(%s); y=isequal(cellstr(c'),%s) && "
           "isequal(cellstr(reshape(c,3,2)),%s) && "
           "isequal(cellstr(flip(c,2)),%s) && "
           "isequal(cellstr(circshift(c,[0 1])),%s);"
           % (cellmat(rows),
              cellmat([[rows[0][j], rows[1][j]] for j in range(3)]),
              cellmat([[flat_colmajor[i], flat_colmajor[i + 3]]
                       for i in range(3)]),
              cellmat([list(reversed(r)) for r in rows]),
              cellmat([[r[-1]] + r[:-1] for r in rows])))
    check("S02", "index-reshape", src, 24)

for trial in range(100):
    names = rand_names(rng.randint(2, 7))
    new = rng.choice(POOL + ["z"])
    grown = names + ["", new]
    src = ("c=categorical(%s); c(numel(c)+2)='%s'; "
           "y=isequal(cellstr(c),%s) && isequal(double(isundefined(c)),%s);"
           % (cellrow(names), new, cellrow(grown),
              numrow([1 if not x else 0 for x in grown])))
    check("S02", "growth-gap", src, 2 * len(grown))
    i = rng.randrange(len(names))
    deleted = names[:i] + names[i + 1:]
    src = ("c=categorical(%s); c(%d)=[]; y=isequal(cellstr(c),%s);"
           % (cellrow(names), i + 1, cellrow(deleted)))
    check("S02", "deletion", src, len(deleted))
    rep = names * 2
    src = ("c=categorical(%s); y=isequal(cellstr(repmat(c,1,2)),%s) && "
           "isequal(cellstr([c c]),%s);"
           % (cellrow(names), cellrow(rep), cellrow(rep)))
    check("S02", "repmat-concat", src, 2 * len(rep))
check_err("S02", "nominal-lt-errors",
          "categorical({'a','b'})<categorical({'b','a'})")
check_err("S02", "protected-assign-errors",
          "c=categorical({'a','b'},'Protected',true); c(1)='z'")
check_err("S02", "ordinal-assign-new-errors",
          "c=categorical({'a','b'},{'a','b'},'Ordinal',true); c(1)='z'")

# ---------------------------------------------------------------- S03
# Category editing.
for trial in range(160):
    cats = rng.sample(POOL, rng.randint(2, 4))
    names = [rng.choice(cats) for _ in range(rng.randint(1, 7))]
    extra = [x for x in POOL + ["z", "y"] if x not in cats][:2]
    pos = rng.randrange(len(cats))
    want_cats = cats[:pos] + extra + cats[pos:]
    src = ("c=addcats(categorical(%s,%s),%s,'Before','%s'); "
           "y=isequal(categories(c),%s) && isequal(cellstr(c),%s);"
           % (cellrow(names), cellrow(cats), cellrow(extra), cats[pos],
              cellcol(want_cats), cellrow(names)))
    check("S03", "addcats-before", src, len(want_cats) + len(names))
    drop = rng.choice(cats)
    want_cats = [c for c in cats if c != drop]
    want_names = [x if x != drop else "" for x in names]
    src = ("c=removecats(categorical(%s,%s),{'%s'}); "
           "y=isequal(categories(c),%s) && isequal(cellstr(c),%s);"
           % (cellrow(names), cellrow(cats), drop, cellcol(want_cats),
              cellrow(want_names)))
    check("S03", "removecats", src, len(want_cats) + len(names))
    perm = cats[:]
    rng.shuffle(perm)
    src = ("c=reordercats(categorical(%s,%s),%s); "
           "y=isequal(categories(c),%s) && isequal(cellstr(c),%s);"
           % (cellrow(names), cellrow(cats), cellrow(perm),
              cellcol(perm), cellrow(names)))
    check("S03", "reordercats", src, len(perm) + len(names))
    newnames = ["n%d" % i for i in range(len(cats))]
    mapping = dict(zip(cats, newnames))
    src = ("c=renamecats(categorical(%s,%s),%s,%s); "
           "y=isequal(categories(c),%s) && isequal(cellstr(c),%s);"
           % (cellrow(names), cellrow(cats), cellrow(cats),
              cellrow(newnames), cellcol(newnames),
              cellrow([mapping[x] for x in names])))
    check("S03", "renamecats", src, len(cats) + len(names))
    if len(cats) >= 2:
        merged = cats[:2]
        want_cats = ["m"] + cats[2:]
        want_names = ["m" if x in merged else x for x in names]
        src = ("c=mergecats(categorical(%s,%s),%s,'m'); "
               "y=isequal(categories(c),%s) && isequal(cellstr(c),%s);"
               % (cellrow(names), cellrow(cats), cellrow(merged),
                  cellcol(want_cats), cellrow(want_names)))
        check("S03", "mergecats", src, len(want_cats) + len(names))
    subset = cats[:rng.randint(1, len(cats))]
    want_names = [x if x in subset else "" for x in names]
    src = ("c=setcats(categorical(%s,%s),%s); "
           "y=isequal(categories(c),%s) && isequal(cellstr(c),%s);"
           % (cellrow(names), cellrow(cats), cellcol(subset),
              cellcol(subset), cellrow(want_names)))
    check("S03", "setcats", src, len(subset) + len(names))
check_err("S03", "ordinal-addcats-no-position",
          "addcats(categorical({'a','b'},{'a','b'},'Ordinal',true),{'c'})")
check_err("S03", "renamecats-to-existing",
          "renamecats(categorical({'a','b'}),'a','b')")
check_err("S03", "mergecats-ordinal-noncontiguous",
          "mergecats(categorical({'a','b','c'},{'a','b','c'},"
          "'Ordinal',true),{'a','c'},'ac')")
check_err("S03", "reordercats-partial",
          "reordercats(categorical({'a','b','c'}),{'a','b'})")

# ---------------------------------------------------------------- S04
# Counts, mode/median/min/max, groups, table integration, discretize,
# missing-value handling, cartesian product.
for trial in range(180):
    cats = rng.sample(POOL, rng.randint(2, 5))
    names = [rng.choice(cats + [""]) for _ in range(rng.randint(1, 10))]
    defined = [x if x in cats else "" for x in names]
    counts = [defined.count(c) for c in cats]
    src = ("c=categorical(%s,%s); y=isequal(countcats(c),%s) && "
           "isequal(histcounts(c),%s);"
           % (cellrow(names), cellrow(cats), numrow(counts),
              numrow(counts)))
    check("S04", "countcats-histcounts", src, 2 * len(cats))
    src = ("c=categorical(%s,%s); y=isequal(countcats(c'),%s);"
           % (cellrow(names), cellrow(cats), numcol(counts)))
    check("S04", "countcats-column", src, len(cats))
    rows = [[rng.choice(cats) for _ in range(3)] for _ in range(2)]
    col_counts = [[sum(1 for r in rows if r[j] == c) for j in range(3)]
                  for c in cats]
    src = ("c=categorical(%s,%s); y=isequal(countcats(c,1),%s);"
           % (cellmat(rows), cellrow(cats), nummat(col_counts)))
    check("S04", "countcats-dim1", src, 3 * len(cats))
    # mode: most frequent defined category, ties to earliest category
    if any(counts):
        best = max(counts)
        mode_name = cats[counts.index(best)]
        src = ("[m,f]=mode(categorical(%s,%s)); "
               "y=isequal(cellstr(m),{'%s'}) && f==%d;"
               % (cellrow(names), cellrow(cats), mode_name, best))
        check("S04", "mode", src, 2)

for trial in range(140):
    cats = rng.sample(POOL, rng.randint(2, 5))
    names = [rng.choice(cats) for _ in range(rng.randint(1, 9))]
    codes = sorted(cats.index(x) for x in names)
    k = len(codes)
    if k % 2:
        med = codes[k // 2]
    else:
        med = int((codes[k // 2 - 1] + codes[k // 2]) / 2 + 0.5)
    src = ("c=categorical(%s,%s,'Ordinal',true); "
           "y=isequal(cellstr(median(c)),{'%s'}) && "
           "isequal(cellstr(min(c)),{'%s'}) && "
           "isequal(cellstr(max(c)),{'%s'});"
           % (cellrow(names), cellrow(cats), cats[med],
              cats[codes[0]], cats[codes[-1]]))
    check("S04", "median-min-max-ordinal", src, 3)
    other = [rng.choice(cats) for _ in range(len(names))]
    table = [[sum(1 for a, b in zip(names, other) if a == ca and b == cb)
              for cb in cats] for ca in cats]
    src = ("y=isequal(crosstab(categorical(%s,%s),categorical(%s,%s)),%s);"
           % (cellrow(names), cellrow(cats), cellrow(other),
              cellrow(cats), nummat(table)))
    check("S04", "crosstab", src, len(cats) ** 2)

for trial in range(160):
    cats = rng.sample(POOL, rng.randint(2, 4))
    n = rng.randint(2, 9)
    names = [rng.choice(cats + [""]) for _ in range(n)]
    defined = [x if x in cats else "" for x in names]
    vals = [rng.randint(0, 20) for _ in range(n)]
    groups = [c for c in cats if c in defined]
    sums = [sum(v for x, v in zip(defined, vals) if x == g) for g in groups]
    cnts = [defined.count(g) for g in groups]
    src = ("T=table(categorical(%s,%s),%s,'VariableNames',{'G','X'}); "
           "G=groupsummary(T,'G','sum','X','IncludeMissingGroups',false); "
           "y=isequal(cellstr(G.G),%s) && isequal(G.sum_X,%s) && "
           "isequal(G.GroupCount,%s);"
           % (cellcol(names), cellrow(cats), numcol(vals),
              cellcol(groups), numcol(sums), numcol(cnts)))
    check("S04", "groupsummary-table", src, 3 * len(groups))
    src = ("T=table(categorical(%s,%s),%s,'VariableNames',{'G','X'}); "
           "G=groupcounts(T,'G','IncludeMissingGroups',false); "
           "y=isequal(G.GroupCount,%s);"
           % (cellcol(names), cellrow(cats), numcol(vals), numcol(cnts)))
    check("S04", "groupcounts-table", src, len(cnts))
    # findgroups: NaN for undefined, ids in category order of present
    present = [c for c in cats if c in defined]
    g = [(present.index(x) + 1) if x else float("nan") for x in defined]
    src = ("[gg,id]=findgroups(categorical(%s,%s)); "
           "y=isequaln(gg,%s) && isequal(cellstr(id),%s);"
           % (cellrow(names), cellrow(cats), numrow(g), cellcol(present)))
    check("S04", "findgroups", src, n + len(present))
    # groupsummary array form, column orientation (green control)
    src = ("[B,BG,BC]=groupsummary(%s,categorical(%s,%s),'sum',"
           "'IncludeMissingGroups',false); y=isequal(B,%s) && "
           "isequal(cellstr(BG),%s) && isequal(BC,%s);"
           % (numcol(vals), cellcol(names), cellrow(cats), numcol(sums),
              cellcol(groups), numcol(cnts)))
    check("S04", "groupsummary-array-column", src, 3 * len(groups))

for trial in range(120):
    # discretize categorical: ordinal, undefined outside, IncludedEdge
    edges = sorted(rng.sample(range(0, 30), 4))
    xs = [rng.randint(-3, 32) for _ in range(rng.randint(1, 8))]
    labels = ["lo", "mid", "hi"]
    want = []
    for x in xs:
        if x < edges[0] or x > edges[-1]:
            want.append("")
        elif x == edges[-1]:
            want.append(labels[-1])
        else:
            b = max(i for i in range(3) if edges[i] <= x)
            want.append(labels[b])
    src = ("d=discretize(%s,%s,'categorical',{'lo','mid','hi'}); "
           "y=isequal(cellstr(d),%s) && isordinal(d) && isprotected(d);"
           % (numrow(xs), numrow(edges), cellrow(want)))
    check("S04", "discretize-categorical", src, len(xs) + 2)
    want_r = []
    for x in xs:
        if x < edges[0] or x > edges[-1]:
            want_r.append("")
        elif x == edges[0]:
            want_r.append(labels[0])
        else:
            b = min(i for i in range(3) if x <= edges[i + 1])
            want_r.append(labels[b])
    src = ("d=discretize(%s,%s,'categorical',{'lo','mid','hi'},"
           "'IncludedEdge','right'); y=isequal(cellstr(d),%s);"
           % (numrow(xs), numrow(edges), cellrow(want_r)))
    check("S04", "discretize-right", src, len(xs))
    # fillmissing / rmmissing / standardizeMissing values
    names = rand_names(rng.randint(2, 8), undef=0.3)
    if not cats_of(names):
        continue
    prev, last = [], ""
    for x in names:
        if x:
            last = x
        prev.append(last)
    src = ("c=categorical(%s); y=isequal(cellstr(fillmissing(c,"
           "'previous')),%s) && isequal(cellstr(rmmissing(c)),%s);"
           % (cellrow(names), cellrow(prev),
              cellrow([x for x in names if x])))
    check("S04", "fillmissing-rmmissing", src, 2 * len(names))
    # cartesian product .*
    a = rand_names(3, pool=["a", "b"])
    b = rand_names(3, pool=["x", "y"])
    want = ["%s %s" % (x, y) for x, y in zip(a, b)]
    src = ("y=isequal(cellstr(categorical(%s).*categorical(%s)),%s);"
           % (cellrow(a), cellrow(b), cellrow(want)))
    check("S04", "cartesian", src, 3)
    # summary plain vector and table column (green controls)
    names = rand_names(rng.randint(1, 8))
    cats = cats_of(names)
    counts = [names.count(c) for c in cats]
    src = ("s=summary(categorical(%s)); y=isequal(s.Counts,%s);"
           % (cellrow(names), numrow(counts)))
    check("S04", "summary-row", src, len(cats))
    src = ("T=table(categorical(%s),'VariableNames',{'G'}); "
           "s=summary(T); y=isequal(s.G.Counts,%s);"
           % (cellcol(names), numcol(counts)))
    check("S04", "summary-table-column", src, len(cats))

# ---------------------------------------------------------------- D01
# union sorted order (nominal, default alphabetical categories).
for trial in range(160):
    a = rand_names(rng.randint(1, 6), undef=0.1)
    b = rand_names(rng.randint(1, 6), undef=0.1)
    want = sorted({x for x in a + b if x})
    want += [""] * (a.count("") + b.count(""))
    src = ("u=union(categorical(%s),categorical(%s)); "
           "y=isequal(cellstr(u),%s);"
           % (cellrow(a), cellrow(b), cellrow(want)))
    check("D01", "union-sorted", src, len(want))
    # intersect/setdiff/setxor sorted controls inside the same class
    inter = sorted({x for x in a if x} & {x for x in b if x})
    if inter:
        src = ("y=isequal(cellstr(intersect(categorical(%s),"
               "categorical(%s))),%s);"
               % (cellrow(a), cellrow(b), cellrow(inter)))
    else:
        src = ("y=isempty(intersect(categorical(%s),categorical(%s)));"
               % (cellrow(a), cellrow(b)))
    check("D01", "intersect-sorted-control", src, len(inter))

# ---------------------------------------------------------------- D02
for trial in range(60):
    cats = rng.sample(POOL, rng.randint(2, 4))
    rev = list(reversed(cats))
    op = rng.choice(["union", "intersect", "setdiff", "setxor"])
    check_err("D02", "ordinal-setop-order-" + op,
              "%s(categorical({%s},%s,'Ordinal',true),"
              "categorical({%s},%s,'Ordinal',true))"
              % (op, "'%s'" % cats[0], cellrow(cats),
                 "'%s'" % cats[-1], cellrow(rev)))

# ---------------------------------------------------------------- D03
for trial in range(80):
    cats = rng.sample(POOL, rng.randint(2, 5))
    names = [rng.choice(cats) for _ in range(rng.randint(1, 6))]
    form = rng.choice(["categorical", "string", "char"])
    if form == "categorical":
        src = ("y=isequal(cellstr(categories(categorical(%s,%s),"
               "'OutputType','categorical')),%s);"
               % (cellrow(names), cellrow(cats), cellcol(cats)))
    elif form == "string":
        src = ("y=isequal(categories(categorical(%s,%s),"
               "'OutputType','string'),%s);"
               % (cellrow(names), cellrow(cats), strcol(cats)))
    else:
        src = ("y=isequal(categories(categorical(%s,%s),"
               "'OutputType','char'),%s);"
               % (cellrow(names), cellrow(cats), cellcol(cats)))
    check("D03", "categories-outputtype-" + form, src, len(cats))

# ------------------------------------------------- S04 (dim2 counts)
for trial in range(120):
    cats = rng.sample(POOL, rng.randint(2, 4))
    ncols = rng.randint(2, 4)
    rows = [[rng.choice(cats) for _ in range(ncols)]
            for _ in range(rng.randint(2, 3))]
    want = [[r.count(c) for c in cats] for r in rows]
    src = ("c=categorical(%s,%s); y=isequal(countcats(c,2),%s);"
           % (cellmat(rows), cellrow(cats), nummat(want)))
    check("S04", "countcats-dim2", src, len(rows) * len(cats))

# ------------------------------------------------- S04 (dim2 counts)
for trial in range(120):
    cats = rng.sample(POOL, rng.randint(2, 4))
    ncols = rng.randint(2, 4)
    rows = [[rng.choice(cats) for _ in range(ncols)]
            for _ in range(rng.randint(2, 3))]
    want = [[r.count(c) for c in cats] for r in rows]
    src = ("s=summary(categorical(%s,%s),2); y=isequal(s.Counts,%s);"
           % (cellmat(rows), cellrow(cats), nummat(want)))
    check("S04", "summary-dim2-matrix", src, len(rows) * len(cats))
    names = [rng.choice(cats) for _ in range(rng.randint(1, 8))]
    counts = [names.count(c) for c in cats]
    src = ("s=summary(categorical(%s,%s),2); y=isequal(s.Counts,%s);"
           % (cellrow(names), cellrow(cats), numrow(counts)))
    check("D04", "summary-dim2-row", src, len(cats))
    src = ("s=summary(categorical(%s,%s),'Statistics','counts'); "
           "y=isequal(s.Counts,%s);"
           % (cellrow(names), cellrow(cats), numrow(counts)))
    check("D04", "summary-statistics", src, len(cats))

# ---------------------------------------------------------------- D05
for trial in range(60):
    words = [rng.choice(["ab", "cd", "ef", "gh", "ij"])
             for _ in range(rng.randint(2, 5))]
    src = ("c=categorical(%s); y=isequal(size(c),[%d 1]) && "
           "isequal(cellstr(c),%s) && isequal(categories(c),%s);"
           % ("[" + ";".join("'%s'" % w for w in words) + "]",
              len(words), cellcol(words), cellcol(sorted(set(words)))))
    check("D05", "categorical-char-matrix", src,
          len(words) + len(set(words)) + 2)

# ---------------------------------------------------------------- D06
for trial in range(80):
    names = rand_names(rng.randint(1, 6), undef=0.15)
    reps = [rng.randint(0, 3) for _ in names]
    want = []
    for x, r in zip(names, reps):
        want += [x] * r
    src = ("y=isequal(cellstr(repelem(categorical(%s),%s)),%s);"
           % (cellrow(names), numrow(reps), cellrow(want)))
    check("D06", "repelem", src, max(len(want), 1))
    k = rng.randint(1, 3)
    src = ("y=isequal(cellstr(repelem(categorical(%s),%d)),%s);"
           % (cellrow(names), k,
              cellrow([x for x in names for _ in range(k)])))
    check("D06", "repelem-scalar", src, k * len(names))

# ---------------------------------------------------------------- D07
for trial in range(80):
    names = rand_names(rng.randint(1, 7), undef=0.2)
    cats = cats_of(names)
    if not cats:
        continue
    cls = rng.choice(["single", "int8", "int32", "uint8", "uint64"])
    defined = [i for i, x in enumerate(names) if x]
    want = [cats.index(names[i]) + 1 for i in defined]
    idx = numrow([i + 1 for i in defined])
    src = ("v=%s(categorical(%s)); y=strcmp(class(v),'%s') && "
           "isequal(double(v(%s)),%s);"
           % (cls, cellrow(names), cls, idx, numrow(want)))
    check("D07", "cast-" + cls, src, len(want) + 1)

# ---------------------------------------------------------------- D08
for trial in range(80):
    kind = rng.choice(["datetime", "duration"])
    if kind == "datetime":
        edges = sorted(rng.sample(range(1, 29), 3))
        xs = [rng.randint(1, 28) for _ in range(rng.randint(1, 6))]
        want = []
        for x in xs:
            if x < edges[0] or x > edges[-1]:
                want.append("")
            elif x == edges[-1]:
                want.append("hi")
            else:
                want.append("lo" if x < edges[1] else "hi")
        src = ("d=discretize(datetime(2024,1,%s),datetime(2024,1,%s),"
               "'categorical',{'lo','hi'}); y=isequal(cellstr(d),%s) && "
               "isordinal(d);"
               % (numrow(xs), numrow(edges), cellrow(want)))
        check("D08", "discretize-datetime", src, len(xs) + 1)
        bins = [1 if x < edges[1] else 2 for x in xs
                if edges[0] <= x <= edges[-1]]
        xs_in = [x for x in xs if edges[0] <= x <= edges[-1]]
        if xs_in:
            src = ("y=isequal(discretize(datetime(2024,1,%s),"
                   "datetime(2024,1,%s)),%s);"
                   % (numrow(xs_in), numrow(edges), numrow(bins)))
            check("D08", "discretize-datetime-numeric", src, len(bins))
    else:
        edges = sorted(rng.sample(range(0, 24), 3))
        xs = [rng.randint(0, 23) for _ in range(rng.randint(1, 6))]
        want = []
        for x in xs:
            if x < edges[0] or x > edges[-1]:
                want.append("")
            elif x == edges[-1]:
                want.append("hi")
            else:
                want.append("lo" if x < edges[1] else "hi")
        src = ("d=discretize(hours(%s),hours(%s),'categorical',"
               "{'lo','hi'}); y=isequal(cellstr(d),%s) && isordinal(d);"
               % (numrow(xs), numrow(edges), cellrow(want)))
        check("D08", "discretize-duration", src, len(xs) + 1)

# ---------------------------------------------------------------- D09
for trial in range(100):
    cats = rng.sample(POOL, rng.randint(2, 4))
    n = rng.randint(2, 9)
    names = [rng.choice(cats) for _ in range(n)]
    vals = [rng.randint(0, 20) for _ in range(n)]
    groups = [c for c in cats if c in names]
    sums = [sum(v for x, v in zip(names, vals) if x == g) for g in groups]
    cnts = [names.count(g) for g in groups]
    method = rng.choice(["sum", "mean", "min", "max"])
    if method == "mean":
        res = [s / c for s, c in zip(sums, cnts)]
    elif method == "min":
        res = [min(v for x, v in zip(names, vals) if x == g)
               for g in groups]
    elif method == "max":
        res = [max(v for x, v in zip(names, vals) if x == g)
               for g in groups]
    else:
        res = sums
    src = ("[B,BG,BC]=groupsummary(%s,categorical(%s,%s),'%s'); "
           "y=isequal(B,%s) && isequal(cellstr(BG),%s) && "
           "isequal(BC,%s);"
           % (numrow(vals), cellrow(names), cellrow(cats), method,
              numcol(res), cellcol(groups), numcol(cnts)))
    check("D09", "groupsummary-array-row-" + method, src, 3 * len(groups))

# ---------------------------------------------------------------- D10
for trial in range(80):
    cats = rng.sample(POOL, rng.randint(2, 3))
    n = rng.randint(2, 9)
    names = [rng.choice(cats) for _ in range(n)]
    groups = [c for c in cats if c in names]
    gnum = [groups.index(x) + 1 for x in names]
    firsts = [names[gnum.index(i + 1)] for i in range(len(groups))]
    src = ("y=isequal(cellstr(splitapply(@(x) x(1),categorical(%s),%s)),"
           "%s);" % (cellrow(names), numrow(gnum), cellcol(firsts)))
    check("D10", "splitapply-categorical-first", src, len(groups))
    lasts = [names[len(names) - 1 - gnum[::-1].index(i + 1)]
             for i in range(len(groups))]
    src = ("y=isequal(cellstr(splitapply(@(x) x(end),categorical(%s),"
           "%s)),%s);" % (cellrow(names), numrow(gnum), cellcol(lasts)))
    check("D10", "splitapply-categorical-last", src, len(groups))

# ---------------------------------------------------------------- D11
for trial in range(100):
    def rand_rows(k):
        return [[rng.choice(POOL[:4]) for _ in range(2)]
                for _ in range(k)]
    a, b = rand_rows(rng.randint(1, 4)), rand_rows(rng.randint(1, 4))
    op = rng.choice(["ismember", "union", "intersect", "setdiff",
                     "setxor"])
    if op == "ismember":
        want = [1 if r in b else 0 for r in a]
        src = ("y=isequal(double(ismember(categorical(%s),"
               "categorical(%s),'rows')),%s);"
               % (cellmat(a), cellmat(b), numcol(want)))
        check("D11", "ismember-rows", src, len(a))
    else:
        sa = {tuple(r) for r in a}
        sb = {tuple(r) for r in b}
        res = {"union": sa | sb, "intersect": sa & sb,
               "setdiff": sa - sb, "setxor": sa ^ sb}[op]
        want = [list(r) for r in sorted(res)]
        if want:
            src = ("y=isequal(cellstr(%s(categorical(%s),"
                   "categorical(%s),'rows')),%s);"
                   % (op, cellmat(a), cellmat(b), cellmat(want)))
        else:
            src = ("y=isempty(%s(categorical(%s),categorical(%s),"
                   "'rows'));" % (op, cellmat(a), cellmat(b)))
        check("D11", op + "-rows", src, max(2 * len(want), 1))

# ---------------------------------------------------------------- D12
for trial in range(60):
    names = [rng.choice(["a", "bb", "ccc", "dd"])
             for _ in range(rng.randint(1, 6))]
    width = max(len(x) for x in names)
    src = ("v=char(categorical(%s)); y=strcmp(class(v),'char') && "
           "isequal(size(v),[%d %d]) && isequal(cellstr(v),%s);"
           % (cellrow(names), len(names), width, cellcol(names)))
    check("D12", "char-categorical", src, len(names) + 2)

# ---------------------------------------------------------------- O01-O04
for trial in range(40):
    hrs = [rng.randint(0, 23) for _ in range(rng.randint(1, 4))]
    want = ["%02d:00:00" % h for h in hrs]
    src = ("y=isequal(cellstr(categorical(hours(%s))),%s);"
           % (numrow(hrs), cellrow(want)))
    check("O01", "duration-category-names", src, len(hrs))
    src = ("c=addcats(categorical({'a','b'}),{'a'}); "
           "y=isequal(categories(c),{'a';'b'});")
    check("O02", "addcats-existing", src, 2)
    src = ("c=standardizeMissing(categorical({'b','NA','a'}),'NA'); "
           "y=isequal(categories(c),{'a';'b'});")
    check("O03", "standardizeMissing-categories", src, 2)
    src = ("c=fillmissing(categorical({'a',''}),'constant','z'); "
           "y=isequal(cellstr(c),{'a','z'});")
    check("O04", "fillmissing-constant-new-category", src, 2)

# ---------------------------------------------------------------- report
if __name__ == "__main__":
    by = Counter(c for c, *_ in MISMATCHES)
    print("cases", CASES, "elements", ELEMENTS,
          "mismatches", len(MISMATCHES))
    for cls in sorted(BY_CLS):
        print(cls, "cases", BY_CLS[cls], "mismatches", by.get(cls, 0))
    seen = set()
    for cls, label, src, got in MISMATCHES:
        if (cls, label) in seen:
            continue
        seen.add((cls, label))
        print("MISMATCH", cls, label, got, "::", src[:200])
