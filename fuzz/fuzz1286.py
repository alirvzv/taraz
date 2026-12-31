#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1286 differential fuzzer: table/timetable family, deep pass.

Last dedicated table fuzz was step 1126 (6,353 cases, 12 defect
classes; spot-checked this run: pivot table form, empty-table growth,
array2table default names, brace single-cell assignment, outerjoin
FillValues, innerjoin row-name keys, synchronize 'commonrange' all
now work, so 1126 classes are not recounted).  This pass re-fuzzes
construction/variable types, row/column ops, sortrows, joins,
groupsummary/groupcounts, stack/unstack/pivot, varfun/rowfun and
timetable retime/synchronize against an independent Python oracle,
and probes documented surfaces 1126 left thin.

Oracle: hand computation in this script plus documented MATLAB
semantics read this run from MathWorks pages: table (direct
calculations +, .*, mean on tables since R2023a; preallocation
initial values: double/single 0, doublenan/singlenan NaN, duration
0 seconds, string <missing>, categorical <undefined>, datetime
NaT; row names have leading/trailing whitespace removed; dimension
names give dot access T.Row / T.Variables; VariableDescriptions and
VariableUnits default {}), groupsummary (groupbins incl. time bins
'day'/'hour' for datetime/duration grouping variables),
removevars (vars by name/position/logical only), unstack
(AggregationFunction default @sum numeric / @unique nonnumeric).

Defect classes (documented MATLAB semantics, fresh this pass):
  D01 direct calculations on table/timetable rejected: T+1, T.*2,
      T+T, mean(T), sum(T), TT+1 all error (documented since
      R2023a, incl. through a vartype subscript).
  D02 rowfilter unusable: exist('rowfilter') is 5 but
      rowfilter('A')>1 errors as a struct operation, so
      T(rowfilter('A')>1,:) cannot be written.
  D03 preallocation initial values wrong: 'double'/'single'
      variables start as NaN instead of documented 0,
      'doublenan'/'singlenan' types are rejected, 'duration'
      starts as NaN seconds instead of 0.
  D04 groupsummary/groupcounts time bins rejected: grouping a
      datetime variable by 'day'/'hour' (or a duration variable
      by 'minute') errors instead of binning.
  D05 metadata surface gaps: addprop/rmprop do not exist
      (exist 0), Properties.CustomProperties,
      Properties.VariableContinuity (timetable) and
      Properties.VariableTypes are missing fields, and
      VariableDescriptions/VariableUnits default to {''} instead
      of documented {}.
  D06 first dimension name gives no dot access: T.Row errors
      although T.Variables works; same for a custom DimensionNames
      first name.
  D07 row names are not trimmed: ' a ' keeps its whitespace
      instead of documented removal of leading/trailing space.
  D08 surplus arguments silently accepted: istable(T,T) and
      istimetable(T,T) return a value instead of erroring
      (height/width already error correctly).
Oracle-uncertain (counted separately, NOT defects):
  O01 renamevars(T,@fun) form, head(T,-1), growing a variable by
      T.A(end+1)=v, unsorted timetable row-time order,
      groupsummary(T,[],method,datavars), outerjoin unmerged key
      suffix names (K_Tleft vs K_left), pivot without Columns,
      removevars vartype subscript, unstack AggregationFunction
      given as a string name.
Not asserted: display formatting, exact error text, readtable/
writetable file formats (1126), tall arrays, pattern objects.
"""
import random
import statistics
from collections import Counter

import numpy as np

import mr

SEED = 12861286
CASES = 0
ELEMENTS = 0
MISMATCHES = []
CASES_BY_CLS = Counter()
rng = random.Random(SEED)


def record(cls, label, src, got, want):
    MISMATCHES.append((cls, label, src, str(got)[:110], str(want)[:110]))


def norm(got):
    data = getattr(got, "data", got)
    if isinstance(data, memoryview):
        data = np.asarray(data)
    if isinstance(data, str):
        return data.rstrip()
    a = np.asarray(data, dtype=object)
    if a.dtype.kind in "US" or (a.size and isinstance(a.flat[0], str)):
        return [str(x).rstrip() for x in a.ravel()]
    return np.asarray(data, dtype=float)


def same(got, want):
    global ELEMENTS
    g = norm(got)
    if isinstance(want, str) or (isinstance(want, list) and want
                                  and all(isinstance(x, str)
                                          for x in want)):
        w = [want] if isinstance(want, str) else want
        ELEMENTS += len(w)
        return ([g] if isinstance(g, str) else g) == w
    w = np.asarray(want, dtype=float)
    ELEMENTS += int(w.size)
    if not isinstance(g, np.ndarray) or g.shape != w.shape:
        return False
    return bool(np.all(np.isclose(g, w, rtol=1e-9, atol=1e-7,
                                  equal_nan=True)))


def check(cls, label, src, want, var="y"):
    global CASES
    CASES += 1
    CASES_BY_CLS[cls] += 1
    try:
        got = mr.run_source(src).env[var]
    except Exception as e:  # noqa: BLE001
        record(cls, label, src, "ERR " + str(e)[:90], want)
        return
    if not same(got, want):
        record(cls, label, src, repr(norm(got))[:110], want)


def check_err(cls, label, src):
    global CASES
    CASES += 1
    CASES_BY_CLS[cls] += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    record(cls, label, src, "no error", "error expected")


def col(vals):
    return "[" + ";".join(repr(float(v)) for v in vals) + "]"


def cellstr(vals):
    return "{" + ";".join("'%s'" % v for v in vals) + "}"


def rints(n, lo=0, hi=9):
    return [rng.randint(lo, hi) for _ in range(n)]


# ------------------------------------------------- S01 construction/types
for i in range(160):
    n = rng.randint(1, 6)
    a, b = rints(n), rints(n)
    s = [rng.choice(["x", "yy", "z"]) for _ in range(n)]
    src = (f"T=table({col(a)},{col(b)},{cellstr(s)},"
           f"'VariableNames',{{'A','B','S'}});")
    check("S01", f"height-{i}", src + "y=[height(T) width(T)];", [[n, 3]])
    check("S01", f"dot-{i}", src + "y=T.A+T.B;",
          [[float(x + y)] for x, y in zip(a, b)])
    check("S01", f"names-{i}", src + "y=T.Properties.VariableNames;",
          ["A", "B", "S"])
    check("S01", f"brace-{i}", src + "y=T{:,{'B','A'}};",
          [[float(y), float(x)] for x, y in zip(a, b)])
    check("S01", f"class-{i}", src + "y=class(T);", "table")
    check("S01", f"istable-{i}", src + "y=istable(T);", [[1]])
for i in range(60):  # workspace-variable names, multicolumn var, types
    n = rng.randint(2, 5)
    a = rints(n)
    m = [rints(2) for _ in range(n)]
    ms = "[" + ";".join(f"{r[0]} {r[1]}" for r in m) + "]"
    src = f"Alpha={col(a)}; T=table(Alpha,{ms});"
    check("S01", f"wsname-{i}", src + "y=T.Properties.VariableNames;",
          ["Alpha", "Var2"])
    check("S01", f"width-{i}", src + "y=[width(T) size(T.Var2,2)];",
          [[2, 2]])
    check("S01", f"multicol-{i}", src + "y=T.Var2(:,2);",
          [[float(r[1])] for r in m])
    lg = [rng.randint(0, 1) for _ in range(n)]
    src2 = (f"T=table(logical({col(lg)}),uint8({col(a)}),"
            f"'VariableNames',{{'L','U'}});")
    check("S01", f"typed-{i}", src2 + "y=[sum(T.L) sum(double(T.U))];",
          [[sum(lg), sum(a)]])
    check("S01", f"typedcls-{i}", src2 + "y=class(T.U);", "uint8")
for i in range(40):  # errors: height mismatch, dup names, dup rownames
    check_err("S01", f"height-err-{i}",
              f"y=table({col(rints(2))},{col(rints(3))});")
    check_err("S01", f"dup-err-{i}",
              "y=table([1;2],[3;4],'VariableNames',{'A','A'});")
    check_err("S01", f"duprow-err-{i}",
              "y=table([1;2],'VariableNames',{'A'},"
              "'RowNames',{'r','r'});")
    check_err("S01", f"namecount-err-{i}",
              "y=table([1;2],[3;4],'VariableNames',{'A'});")

# ------------------------------------------------- S02 row/column ops
for i in range(140):
    n = rng.randint(3, 7)
    a, b = rints(n), rints(n)
    base = (f"T=table({col(a)},{col(b)},'VariableNames',{{'A','B'}});")
    k = rng.randint(1, n)
    check("S02", f"head-{i}", base + f"y=head(T,{k}).A;",
          [[float(v)] for v in a[:k]])
    check("S02", f"tail-{i}", base + f"y=tail(T,{k}).B;",
          [[float(v)] for v in b[n - k:]])
    mask = [rng.randint(0, 1) for _ in range(n)]
    if not any(mask):
        mask[0] = 1
    msrc = "logical(" + col(mask) + ")"
    check("S02", f"mask-{i}", base + f"y=T({msrc},'A').A;",
          [[float(v)] for v, m in zip(a, mask) if m])
    rows = rng.sample(range(n), rng.randint(1, n))
    rsrc = "[" + " ".join(str(r + 1) for r in rows) + "]"
    check("S02", f"rows-{i}", base + f"y=T({rsrc},:).B;",
          [[float(b[r])] for r in rows])
    check("S02", f"vartype-{i}",
          base + "y=T(:,vartype('numeric')).Properties.VariableNames;",
          ["A", "B"])
    check("S02", f"end-{i}", base + "y=T(end,:).A;", [[float(a[-1])]])
    check("S02", f"addvar-{i}",
          base + f"T.C={col(rints(n))}; y=width(T);", [[3]])
    check("S02", f"delrow-{i}",
          base + f"T({k},:)=[]; y=[height(T) sum(T.A)];",
          [[n - 1, sum(a) - a[k - 1]]])
    check("S02", f"delvar-{i}", base + "T.B=[]; y=width(T);", [[1]])
    check("S02", f"assign-{i}",
          base + f"T{{2,'A'}}=99; y=T.A(2);", [[99]])
    u = rints(n)
    check("S02", f"vertcat-{i}",
          base + f"U=table({col(u)},{col(u)},'VariableNames',"
          f"{{'B','A'}}); y=[T;U].A;",
          [[float(v)] for v in a] + [[float(v)] for v in u])
    check("S02", f"horzcat-{i}",
          base + f"U=table({col(u)},'VariableNames',{{'C'}});"
          "y=[T U].C;", [[float(v)] for v in u])

# ------------------------------------------------- S03 sortrows/topkrows
for i in range(160):
    n = rng.randint(2, 8)
    a = [rng.choice([1, 2, 3, float("nan")]) for _ in range(n)]
    b = rints(n)
    astr = "[" + ";".join("NaN" if v != v else repr(float(v))
                          for v in a) + "]"
    base = f"T=table({astr},{col(b)},'VariableNames',{{'A','B'}});"
    order = sorted(range(n), key=lambda r: (a[r] != a[r],
                                            a[r] if a[r] == a[r] else 0))
    check("S03", f"asc-{i}", base + "[S,I]=sortrows(T,'A'); y=I;",
          [[float(r + 1)] for r in order])
    # descend: MissingPlacement 'auto' puts missing first, ties stable
    order_d = sorted(range(n), key=lambda r: (a[r] == a[r],
                                              -a[r] if a[r] == a[r] else 0))
    check("S03", f"desc-{i}", base + "[S,I]=sortrows(T,'A','descend'); y=I;",
          [[float(r + 1)] for r in order_d])
    check("S03", f"missingfirst-{i}",
          base + "S=sortrows(T,'A','MissingPlacement','first');"
          "y=ismissing(S.A(1));",
          [[1.0 if any(v != v for v in a) else 0.0]])
    c = rints(n, 0, 2)
    base2 = (f"T=table({col(c)},{col(b)},'VariableNames',{{'A','B'}});")
    order2 = sorted(range(n), key=lambda r: (c[r], -b[r]))
    check("S03", f"multi-{i}",
          base2 + "[S,I]=sortrows(T,{'A','B'},{'ascend','descend'}); y=I;",
          [[float(r + 1)] for r in order2])
    k = rng.randint(1, n)
    top = sorted(range(n), key=lambda r: -b[r])[:k]
    check("S03", f"topk-{i}", base2 + f"y=topkrows(T,{k},'B').B;",
          [[float(b[r])] for r in top])
for i in range(40):  # string / categorical sort keys
    s = [rng.choice(["b", "a", "c"]) for _ in range(5)]
    b = rints(5)
    order = sorted(range(5), key=lambda r: s[r])
    check("S03", f"strsort-{i}",
          f"T=table({cellstr(s)},{col(b)},'VariableNames',{{'S','B'}});"
          "[S,I]=sortrows(T,'S'); y=I;",
          [[float(r + 1)] for r in order])
    check("S03", f"catsort-{i}",
          f"T=table(categorical({cellstr(s)}),{col(b)},"
          "'VariableNames',{'S','B'}); [S,I]=sortrows(T,'S'); y=I;",
          [[float(r + 1)] for r in order])

# ------------------------------------------------- S04 joins
for i in range(140):
    lk = rng.sample(range(1, 8), rng.randint(1, 5))
    rk = rng.sample(range(1, 8), rng.randint(1, 5))
    la, rb = rints(len(lk)), rints(len(rk))
    base = (f"L=table({col(lk)},{col(la)},'VariableNames',{{'K','A'}});"
            f"R=table({col(rk)},{col(rb)},'VariableNames',{{'K','B'}});")
    inner = sorted(set(lk) & set(rk))
    check("S04", f"inner-{i}", base + "y=innerjoin(L,R).K;",
          [[float(k)] for k in inner] or np.empty((0, 1)))
    check("S04", f"innerA-{i}", base + "y=innerjoin(L,R).A;",
          [[float(la[lk.index(k)])] for k in inner] or np.empty((0, 1)))
    full = sorted(set(lk) | set(rk))
    check("S04", f"outer-{i}",
          base + "y=outerjoin(L,R,'MergeKeys',true).K;",
          [[float(k)] for k in full])
    check("S04", f"outerfill-{i}",
          base + "J=outerjoin(L,R,'MergeKeys',true,'FillValues',-1);"
          "y=[J.A J.B];",
          [[float(la[lk.index(k)]) if k in lk else -1.0,
            float(rb[rk.index(k)]) if k in rk else -1.0] for k in full])
    check("S04", f"left-{i}",
          base + "y=outerjoin(L,R,'Type','left','MergeKeys',true).K;",
          [[float(k)] for k in sorted(lk)])
    sub = [k for k in lk if k in rk] or [rk[0]]
    check("S04", f"join-{i}",
          f"L=table({col(sub)},{col(rints(len(sub)))},"
          f"'VariableNames',{{'K','A'}});"
          f"R=table({col(rk)},{col(rb)},'VariableNames',{{'K','B'}});"
          "y=height(join(L,R));", [[len(sub)]])
for i in range(40):  # duplicate keys many-to-many, row-name keys
    lk = [rng.randint(1, 2) for _ in range(4)]
    rk = [rng.randint(1, 2) for _ in range(3)]
    want = sum(lk.count(k) * rk.count(k) for k in (1, 2))
    check("S04", f"many-{i}",
          f"L=table({col(lk)},'VariableNames',{{'K'}});"
          f"R=table({col(rk)},'VariableNames',{{'K'}});"
          "y=height(innerjoin(L,R));", [[want]])
    check("S04", f"rownamekey-{i}",
          "L=table([5;6],'VariableNames',{'A'},'RowNames',{'a','b'});"
          "R=table([7;8],'VariableNames',{'B'},'RowNames',{'b','c'});"
          "y=innerjoin(L,R).B;", [[7]])

# ------------------------------------------------- S05 groupsummary/counts
METHODS = {
    "mean": lambda v: sum(v) / len(v),
    "sum": lambda v: float(sum(v)),
    "min": lambda v: float(min(v)),
    "max": lambda v: float(max(v)),
    "median": lambda v: float(statistics.median(v)),
    "range": lambda v: float(max(v) - min(v)),
    "nummissing": lambda v: 0.0,
    "nnz": lambda v: float(sum(1 for x in v if x != 0)),
    "numunique": lambda v: float(len(set(v))),
}
for i in range(160):
    n = rng.randint(2, 9)
    g = [rng.randint(1, 3) for _ in range(n)]
    v = rints(n, 0, 20)
    base = f"T=table({col(g)},{col(v)},'VariableNames',{{'G','V'}});"
    meth = rng.choice(list(METHODS))
    groups = sorted(set(g))
    want = [[float(METHODS[meth]([v[r] for r in range(n) if g[r] == k]))]
            for k in groups]
    check("S05", f"gs-{meth}-{i}",
          base + f"y=groupsummary(T,'G','{meth}','V').{meth}_V;", want)
    check("S05", f"gc-{i}", base + "y=groupcounts(T,'G').GroupCount;",
          [[float(g.count(k))] for k in groups])
    check("S05", f"gcpct-{i}", base + "y=groupcounts(T,'G').Percent;",
          [[100.0 * g.count(k) / n] for k in groups])
    check("S05", f"findgroups-{i}", base + "y=findgroups(T.G);",
          [[float(groups.index(k) + 1)] for k in g])
    check("S05", f"splitapply-{i}",
          base + "y=splitapply(@mean,T.V,findgroups(T.G));",
          [[sum(v[r] for r in range(n) if g[r] == k) / g.count(k)]
           for k in groups])
for i in range(60):  # NaN data omitted, missing group, two group vars
    n = 6
    g = [rng.randint(1, 2) for _ in range(n)]
    v = [rng.choice([2.0, 4.0, float("nan")]) for _ in range(n)]
    vstr = "[" + ";".join("NaN" if x != x else repr(x) for x in v) + "]"
    base = f"T=table({col(g)},{vstr},'VariableNames',{{'G','V'}});"
    want = []
    for k in sorted(set(g)):
        vals = [v[r] for r in range(n) if g[r] == k and v[r] == v[r]]
        want.append([sum(vals) / len(vals) if vals else float("nan")])
    check("S05", f"nanomit-{i}",
          base + "y=groupsummary(T,'G','mean','V').mean_V;", want)
    h = [rng.randint(1, 2) for _ in range(n)]
    base2 = (f"T=table({col(g)},{col(h)},{col(rints(n))},"
             "'VariableNames',{'G','H','V'});")
    combos = sorted(set(zip(g, h)))
    check("S05", f"twovar-{i}",
          base2 + "y=groupcounts(T,{'G','H'}).GroupCount;",
          [[float(sum(1 for r in range(n) if (g[r], h[r]) == c))]
           for c in combos])
    check("S05", f"emptygroups-{i}",
          base2 + "y=height(groupsummary(T,{'G','H'},'mean','V',"
          "'IncludeEmptyGroups',true));",
          [[len(set(g)) * len(set(h))]])

# ------------------------------------------------- S06 var ops / reshape
for i in range(120):
    n = rng.randint(2, 6)
    a, b, c = rints(n), rints(n), rints(n)
    base = (f"T=table({col(a)},{col(b)},{col(c)},"
            "'VariableNames',{'A','B','C'});")
    check("S06", f"addvars-{i}",
          base + f"y=addvars(T,{col(rints(n))},'NewVariableNames','D',"
          "'Before','B').Properties.VariableNames;",
          ["A", "D", "B", "C"])
    check("S06", f"removevars-{i}",
          base + "y=removevars(T,'B').Properties.VariableNames;",
          ["A", "C"])
    check("S06", f"renamevars-{i}",
          base + "y=renamevars(T,{'A','C'},{'X','Y'})"
          ".Properties.VariableNames;", ["X", "B", "Y"])
    check("S06", f"movevars-{i}",
          base + "y=movevars(T,'C','Before','A')"
          ".Properties.VariableNames;", ["C", "A", "B"])
    check("S06", f"stack-{i}",
          base + "S=stack(T,{'A','B'}); y=[height(S) sum(S.A_B)];",
          [[2 * n, sum(a) + sum(b)]])
    check("S06", f"varfun-{i}",
          base + "y=varfun(@mean,T).mean_A;", [[sum(a) / n]])
    check("S06", f"rowfun-{i}",
          base + "y=rowfun(@(x,y,z)x+y+z,T,'OutputFormat','uniform');",
          [[float(a[r] + b[r] + c[r])] for r in range(n)])
    check("S06", f"convertvars-{i}",
          base + "y=class(convertvars(T,'A','string').A);", "string")
    check("S06", f"mergevars-{i}",
          base + "y=mergevars(T,{'A','B'}).Var1;",
          [[float(a[r]), float(b[r])] for r in range(n)])
for i in range(50):  # unstack / pivot / grouptransform
    rows = ["a", "a", "b", "b"]
    cols_ = ["x", "y", "x", "y"]
    v = rints(4)
    base = (f"T=table({cellstr(rows)},{cellstr(cols_)},{col(v)},"
            "'VariableNames',{'R','C','V'});")
    check("S06", f"unstack-{i}", base + "y=unstack(T,'V','C').x;",
          [[float(v[0])], [float(v[2])]])
    check("S06", f"pivot-{i}",
          base + "y=pivot(T,'Rows','R','Columns','C',"
          "'DataVariable','V','Method','sum').x;",
          [[float(v[0])], [float(v[2])]])
    g = [1, 1, 2, 2]
    check("S06", f"grouptransform-{i}",
          f"T=table({col(g)},{col(v)},'VariableNames',{{'G','V'}});"
          "y=grouptransform(T,'G','meancenter','V').V;",
          [[v[r] - (v[0] + v[1]) / 2] if r < 2
           else [v[r] - (v[2] + v[3]) / 2] for r in range(4)])

# ------------------------------------------------- S07 timetable
for i in range(120):
    n = rng.randint(3, 7)
    times = sorted(rng.sample(range(0, 600, 60), n))
    v = rints(n, 0, 20)
    base = (f"TT=timetable(seconds({col(times)}),{col(v)},"
            "'VariableNames',{'V'});")
    check("S07", f"height-{i}", base + "y=[height(TT) istimetable(TT)];",
          [[n, 1]])
    check("S07", f"timerange-{i}",
          base + f"y=height(TT(timerange(seconds({times[0]}),"
          f"seconds({times[-1]})),:));", [[n - 1]])
    mid = (times[0] + times[-1]) / 2
    check("S07", f"retime-linear-{i}",
          base + f"y=retime(TT,seconds({mid}),'linear').V;",
          [[float(np.interp(mid, times, v))]])
    check("S07", f"retime-prev-{i}",
          base + f"y=retime(TT,seconds({mid}),'previous').V;",
          [[float(v[max(r for r in range(n) if times[r] <= mid)])]])
    check("S07", f"sortrows-tt-{i}",
          base + "y=sortrows(TT,'descend').V(1);", [[float(v[-1])]])
    t2 = sorted(rng.sample(range(0, 600, 60), 3))
    w = rints(3)
    check("S07", f"sync-union-{i}",
          base + f"B=timetable(seconds({col(t2)}),{col(w)},"
          "'VariableNames',{'W'});"
          "y=height(synchronize(TT,B,'union','linear'));",
          [[len(set(times) | set(t2))]])
    check("S07", f"sync-inter-{i}",
          base + f"B=timetable(seconds({col(t2)}),{col(w)},"
          "'VariableNames',{'W'});"
          "y=height(synchronize(TT,B,'intersection','linear'));",
          [[len(set(times) & set(t2))]])
for i in range(40):  # aggregation retime, conversions
    v = rints(4)
    check("S07", f"retime-agg-{i}",
          f"TT=timetable(seconds([0;60;120;180]),{col(v)},"
          "'VariableNames',{'V'});"
          "y=retime(TT,'regular','mean','TimeStep',seconds(120)).V;",
          [[(v[0] + v[1]) / 2], [(v[2] + v[3]) / 2]])
    check("S07", f"tt2table-{i}",
          f"TT=timetable(seconds([0;60]),{col(v[:2])},"
          "'VariableNames',{'V'});"
          "y=timetable2table(TT).Properties.VariableNames;",
          ["Time", "V"])
    check("S07", f"table2tt-{i}",
          f"T=table({col(v[:2])},'VariableNames',{{'V'}});"
          "y=istimetable(table2timetable(T,'RowTimes',seconds([0;60])));",
          [[1]])

# ------------------------------------------------- S08 conversions/setops
for i in range(100):
    n = rng.randint(2, 6)
    a, b = rints(n, 0, 5), rints(n, 0, 5)
    base = f"T=table({col(a)},{col(b)},'VariableNames',{{'A','B'}});"
    check("S08", f"table2array-{i}", base + "y=table2array(T);",
          [[float(a[r]), float(b[r])] for r in range(n)])
    check("S08", f"array2table-{i}",
          f"X=[{a[0]} {b[0]};{a[1]} {b[1]}];"
          "y=array2table(X).Properties.VariableNames;", ["X1", "X2"])
    uniq = sorted(set(zip(a, b)))
    check("S08", f"unique-{i}", base + "y=height(unique(T));",
          [[len(uniq)]])
    other = rints(3, 0, 5)
    check("S08", f"setdiff-{i}",
          f"A=table({col(a)},'VariableNames',{{'A'}});"
          f"B=table({col(other)},'VariableNames',{{'A'}});"
          "y=sort(setdiff(A,B).A);",
          [[float(x)] for x in sorted(set(a) - set(other))]
          or np.empty((0, 1)))
    check("S08", f"ismember-{i}",
          f"A=table({col(a)},'VariableNames',{{'A'}});"
          f"B=table({col(other)},'VariableNames',{{'A'}});"
          "y=ismember(A,B);",
          [[1.0 if x in other else 0.0] for x in a])
    check("S08", f"summary-{i}", base + "y=summary(T).A.Mean;",
          [[sum(a) / n]])
    check("S08", f"struct-{i}",
          base + "y=table2struct(T,'ToScalar',true).A;",
          [[float(x)] for x in a])
for i in range(50):  # missing handling
    v = [rng.choice([1.0, float("nan"), 3.0]) for _ in range(5)]
    vstr = "[" + ";".join("NaN" if x != x else repr(x) for x in v) + "]"
    base = f"T=table({vstr},'VariableNames',{{'A'}});"
    check("S08", f"ismissing-{i}", base + "y=sum(ismissing(T));",
          [[float(sum(1 for x in v if x != x))]])
    check("S08", f"rmmissing-{i}", base + "y=height(rmmissing(T));",
          [[sum(1 for x in v if x == x)]])
    check("S08", f"fillmissing-{i}",
          base + "y=fillmissing(T,'constant',0).A;",
          [[0.0 if x != x else x] for x in v])

# ------------------------------------------------- D01 direct calculations
for i in range(30):
    n = rng.randint(2, 5)
    a, b = rints(n), rints(n)
    base = f"T=table({col(a)},{col(b)},'VariableNames',{{'A','B'}});"
    check("D01", f"plus-scalar-{i}", base + "y=(T+1).A;",
          [[float(x + 1)] for x in a])
    check("D01", f"times-scalar-{i}", base + "y=(T.*2).B;",
          [[float(x * 2)] for x in b])
    check("D01", f"plus-table-{i}", base + "y=(T+T).A;",
          [[float(2 * x)] for x in a])
    check("D01", f"mean-{i}", base + "y=mean(T).A;", [[sum(a) / n]])
    check("D01", f"sum-{i}", base + "y=sum(T).B;", [[float(sum(b))]])
    check("D01", f"vartype-calc-{i}",
          base + "y=(T(:,vartype('numeric'))+1).A;",
          [[float(x + 1)] for x in a])
    check("D01", f"tt-calc-{i}",
          f"TT=timetable(seconds({col([60 * r for r in range(n)])}),"
          f"{col(a)},'VariableNames',{{'V'}}); y=(TT+1).V;",
          [[float(x + 1)] for x in a])

# ------------------------------------------------- D02 rowfilter
for i in range(30):
    n = rng.randint(3, 6)
    a = rints(n, 0, 9)
    base = f"T=table({col(a)},'VariableNames',{{'A'}});"
    thr = rng.randint(2, 7)
    check("D02", f"gt-{i}",
          base + f"y=T(rowfilter('A')>{thr},:).A;",
          [[float(x)] for x in a if x > thr] or np.empty((0, 1)))
    check("D02", f"ne-{i}",
          base + f"y=height(T(rowfilter('A')~={thr},:));",
          [[sum(1 for x in a if x != thr)]])
    check("D02", f"and-{i}",
          base + f"y=height(T(rowfilter('A')>{thr} & "
          f"rowfilter('A')<9,:));",
          [[sum(1 for x in a if thr < x < 9)]])

# ------------------------------------------------- D03 preallocation
for i in range(20):
    check("D03", f"double-{i}",
          "T=table('Size',[3 1],'VariableTypes',{'double'},"
          "'VariableNames',{'B'}); y=T.B;", [[0], [0], [0]])
    check("D03", f"single-{i}",
          "T=table('Size',[2 1],'VariableTypes',{'single'},"
          "'VariableNames',{'B'}); y=double(T.B);", [[0], [0]])
    check("D03", f"doublenan-{i}",
          "T=table('Size',[2 1],'VariableTypes',{'doublenan'},"
          "'VariableNames',{'B'}); y=isnan(T.B);", [[1], [1]])
    check("D03", f"duration-{i}",
          "T=table('Size',[2 1],'VariableTypes',{'duration'},"
          "'VariableNames',{'B'}); y=seconds(T.B);", [[0], [0]])
    check("D03", f"string-missing-{i}",  # documented <missing>: green
          "T=table('Size',[2 1],'VariableTypes',{'string'},"
          "'VariableNames',{'B'}); y=ismissing(T.B);", [[1], [1]])

# ------------------------------------------------- D04 time bins
for i in range(30):
    days = [rng.randint(1, 3) for _ in range(6)]
    v = rints(6)
    want = []
    for d in sorted(set(days)):
        vals = [v[r] for r in range(6) if days[r] == d]
        want.append([sum(vals) / len(vals)])
    check("D04", f"day-{i}",
          f"T=table(datetime(2024,1,{col(days)}),{col(v)},"
          "'VariableNames',{'D','V'});"
          "y=groupsummary(T,'D','day','mean','V').mean_V;", want)
    hours_ = [rng.choice([0, 1, 25, 26]) for _ in range(6)]
    want_h = []
    for h in sorted(set(hours_)):
        vals = [v[r] for r in range(6) if hours_[r] == h]
        want_h.append([float(sum(vals))])
    check("D04", f"hour-tt-{i}",
          f"TT=timetable(datetime(2024,1,1)+hours({col(hours_)}),"
          f"{col(v)},'VariableNames',{{'V'}});"
          "y=groupsummary(TT,'Time','hour','sum','V').sum_V;", want_h)
    secs = [rng.choice([0, 30, 70, 130]) for _ in range(6)]
    bins = sorted(set(s // 60 for s in secs))
    want_m = [[float(sum(1 for s in secs if s // 60 == b))] for b in bins]
    check("D04", f"minute-dur-{i}",
          f"T=table(seconds({col(secs)}),{col(v)},"
          "'VariableNames',{'D','V'});"
          "y=groupcounts(T,'D','minute').GroupCount;", want_m)

# ------------------------------------------------- D05 metadata surface
for i in range(15):
    base = "T=table([1;2],'VariableNames',{'A'});"
    check("D05", f"addprop-exist-{i}", "y=exist('addprop');", [[5]])
    check("D05", f"rmprop-exist-{i}", "y=exist('rmprop');", [[5]])
    check("D05", f"customprops-{i}",
          base + "y=isempty(T.Properties.CustomProperties);", [[1]])
    check("D05", f"vartypes-{i}",
          base + "y=T.Properties.VariableTypes;", ["double"])
    check("D05", f"vardesc-default-{i}",
          base + "y=isempty(T.Properties.VariableDescriptions);", [[1]])
    check("D05", f"varunits-default-{i}",
          base + "y=isempty(T.Properties.VariableUnits);", [[1]])
    check("D05", f"continuity-{i}",
          "TT=timetable(seconds([0;60]),[1;2],'VariableNames',{'V'});"
          "y=isempty(TT.Properties.VariableContinuity);", [[0]])

# ------------------------------------------------- D06 dimension-name access
for i in range(20):
    n = rng.randint(2, 4)
    a = rints(n)
    names = [f"r{r}" for r in range(n)]
    base = (f"T=table({col(a)},'VariableNames',{{'A'}},"
            f"'RowNames',{cellstr(names)});")
    check("D06", f"row-{i}", base + "y=T.Row;", names)
    check("D06", f"variables-{i}", base + "y=T.Variables;",
          [[float(x)] for x in a])
    check("D06", f"custom-dim-{i}",
          base + "T.Properties.DimensionNames={'Obs','Data'};"
          "y=T.Obs;", names)

# ------------------------------------------------- D07 row-name trimming
for i in range(20):
    check("D07", f"trim-{i}",
          "T=table([1;2],'VariableNames',{'A'},"
          "'RowNames',{' a ','b'}); y=T.Properties.RowNames;",
          ["a", "b"])
    check("D07", f"trim-index-{i}",
          "T=table([1;2],'VariableNames',{'A'},"
          "'RowNames',{' a ','b'}); y=T('a',:).A;", [[1]])

# ------------------------------------------------- D08 surplus arguments
for i in range(15):
    check_err("D08", f"istable-extra-{i}",
              "T=table([1;2],'VariableNames',{'A'}); y=istable(T,T);")
    check_err("D08", f"istimetable-extra-{i}",
              "T=table([1;2],'VariableNames',{'A'});"
              "y=istimetable(T,T);")

# ------------------------------------------------- O01 oracle-uncertain
check("O01", "renamevars-fun",
      "T=table([1;2],'VariableNames',{'a'});"
      "y=renamevars(T,@upper).Properties.VariableNames;", ["A"])
check("O01", "head-negative",
      "T=table([1;2;3],'VariableNames',{'A'}); y=head(T,-1).A;",
      [[1], [2]])
check("O01", "grow-var",
      "T=table([1;2],'VariableNames',{'A'}); T.A(3)=5; y=T.A;",
      [[1], [2], [5]])
check("O01", "tt-unsorted",
      "TT=timetable(seconds([60;0]),[2;1],'VariableNames',{'V'});"
      "y=TT.V;", [[1], [2]])
check("O01", "groupsummary-empty-groupvars",
      "T=table([1;1;2],[10;20;30],'VariableNames',{'G','V'});"
      "y=groupsummary(T,[],'mean','V').mean_V;", [[20]])
check("O01", "outerjoin-suffix",
      "L=table([1;2],[5;6],'VariableNames',{'K','A'});"
      "R=table([2;3],[7;8],'VariableNames',{'K','B'});"
      "y=outerjoin(L,R,'Type','full')"
      ".Properties.VariableNames;",
      ["K_left", "A", "K_right", "B"])
check("O01", "pivot-no-columns",
      "T=table({'a';'b'},[1;2],'VariableNames',{'G','V'});"
      "y=pivot(T,'Rows','G','DataVariable','V','Method','sum').V;",
      [[1], [2]])
check("O01", "removevars-vartype",
      "T=table([1;2],{'x';'y'},'VariableNames',{'A','B'});"
      "y=removevars(T,vartype('numeric'))"
      ".Properties.VariableNames;", ["B"])
check("O01", "unstack-agg-string",
      "T=table({'a';'a'},{'x';'x'},[1;2],"
      "'VariableNames',{'R','C','V'});"
      "y=unstack(T,'V','C','AggregationFunction','sum').x;", [[3]])

if __name__ == "__main__":
    by_cls = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)}")
    for cls in sorted(CASES_BY_CLS):
        print(f"{cls}: cases={CASES_BY_CLS[cls]} "
              f"mismatches={by_cls.get(cls, 0)}")
    for cls, label, src, got, want in MISMATCHES[:40]:
        print(f"[{cls}] {label}: {src} got={got} want={want}")
