#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1126 differential fuzzer: table/timetable family (Lane 2).

First fuzz pass over this family (recent lanes: optimization 1120,
signal 1115, graph 1110, datetime 1105, sparse 1099).  Random tables
and timetables are exercised through construction, indexing,
head/tail, sortrows, groupsummary/groupcounts/findgroups/splitapply,
join/innerjoin/outerjoin, varfun/rowfun, addvars/removevars/
renamevars/movevars, stack/unstack, pivot, summary, conversions,
set operations, timetable retime/synchronize/timerange and
readtable/writetable, plus deterministic edge and error cases.

Oracle: pandas 2.1.4 (installed; test oracle only, not a product
dependency) for groupby/merge/sort/melt/pivot semantics, independent
hand computation in this script, and documented MATLAB semantics read
this run from MathWorks pages: table variable names may be any
Unicode (R2019b+); head/tail default 8 rows; timerange is half-open
[start,end) by default; groupsummary method names omit NaN in data
(except nummissing), IncludeMissingGroups defaults true (missing
grouping values form a group), IncludeEmptyGroups includes
unrepresented combinations, groupsummary accepts table or timetable
and vartype datavars; pivot(T,Rows=...,Columns=...,DataVariable=...,
Method=...) since R2023a; readtable VariableNamingRule
'modify' (default, 'Last Name' -> 'LastName') / 'preserve' and the
Range option; array2table default names append the column number to
the input array name; synchronize newTimeBasis includes 'commonrange';
outerjoin FillValues; retime method 'none' and EndValues.

Not asserted: display formatting, exact error message text, warning
text, categorical display order beyond group order, spreadsheet
(.xlsx) import, tall arrays, pattern objects, nested tables beyond
existence of the documented MergeAsTable option.
"""
import csv
import os
import tempfile
from collections import Counter

import numpy as np
import pandas as pd

import mr

SEED = 11261126
CASES = 0
ELEMENTS = 0
MISMATCHES = []  # (class, repro, got, want)
rng = np.random.default_rng(SEED)
TMP = tempfile.mkdtemp(prefix="taraz1126_")


def val_of(v):
    if isinstance(v, np.ndarray):
        return v
    data = getattr(v, "data", None)
    return data if isinstance(data, list) else v


def arr_eq(got, want, tol=1e-9):
    if isinstance(want, str):
        return got == want
    try:
        g = np.asarray(got, dtype=float)
        w = np.asarray(want, dtype=float)
    except Exception:  # noqa: BLE001
        return repr(got) == repr(want)
    if g.size != w.size:
        return False
    g, w = g.ravel(), w.ravel()
    both_nan = np.isnan(g) & np.isnan(w)
    close = np.isclose(g, w, rtol=1e-7, atol=tol, equal_nan=False)
    inf_eq = (g == w) & np.isinf(g)
    return bool(np.all(close | both_nan | inf_eq))


def record(cls, repro, got, want):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    if not arr_eq(got, want):
        MISMATCHES.append((cls, repro, repr(val_of(got))[:110],
                           repr(want)[:110]))


def check(cls, src, want, var="y"):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    try:
        got = val_of(mr.run_source(src).env[var])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:100], repr(want)[:100]))
        return
    if not arr_eq(got, want):
        MISMATCHES.append((cls, src, repr(got)[:110], repr(want)[:110]))


def check_names(cls, src, want):
    """src sets y to a cell array of names (VariableNames/RowNames)."""
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += len(want)
    try:
        got = val_of(mr.run_source(src).env["y"])
        flat = [str(x) for row in got for x in (row if isinstance(row, list)
                                               else [row])]
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:100], repr(want)[:100]))
        return
    if flat != list(want):
        MISMATCHES.append((cls, src, repr(flat)[:110], repr(want)[:110]))


def check_err(cls, src):
    global CASES
    CASES += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    MISMATCHES.append((cls, src, "no error", "error"))


# ---- MATLAB source formatting -------------------------------------------
def num(v):
    return "nan" if isinstance(v, float) and np.isnan(v) else repr(float(v))


def col(v):
    return "[" + ";".join(num(x) for x in np.ravel(v)) + "]"


def cellstr(items):
    return "{" + ";".join("'%s'" % s for s in items) + "}"


def names_cell(items):
    return "{" + ",".join("'%s'" % s for s in items) + "}"


LETTERS = ["a", "b", "c", "d"]


def rand_table_src(n, nvars=3):
    """Table T with numeric A, B and cellstr C; returns (src, df)."""
    a = rng.integers(0, 5, n).astype(float)
    b = rng.normal(size=n) * 10
    c = [LETTERS[i] for i in rng.integers(0, 3, n)]
    src = (f"T=table({col(a)},{col(b)},{cellstr(c)},"
           "'VariableNames',{'A','B','C'}); ")
    df = pd.DataFrame({"A": a, "B": b, "C": c})
    return src, df


# ---- 1. construction, indexing, head/tail, sortrows ----------------------
for _ in range(120):
    n = int(rng.integers(1, 25))
    src, df = rand_table_src(n)
    k = int(rng.integers(0, n + 3))
    check("G-head", src + f"U=head(T,{k}); y=[height(U) width(U)];",
          np.array([[min(k, n), 3.0]]))
    check("G-tail", src + f"U=tail(T,{k}); y=height(U);",
          np.array([[min(k, n)]]))
    check("G-head-default", src + "U=head(T); y=height(U);",
          np.array([[min(8, n)]]))
    idx = rng.permutation(n)[:max(1, n // 2)] + 1
    check("G-index-rows", src + f"U=T([{ ' '.join(str(i) for i in idx)}],:);"
          " y=U.B;", df["B"].to_numpy()[idx - 1].reshape(-1, 1))
    thr = float(rng.integers(0, 5))
    check("G-index-logical", src + f"U=T(T.A>{num(thr)},:); y=sum(U.B);",
          np.array([[df.loc[df.A > thr, "B"].sum()]]))
    check("G-brace", src + "y=T{:,{'A','B'}};",
          df[["A", "B"]].to_numpy())
    check("G-dot-new-var", src + "T.D=T.A+T.B; y=T.D;",
          (df.A + df.B).to_numpy().reshape(-1, 1))
for _ in range(200):  # sortrows vs pandas stable sort; NaN last ascend
    n = int(rng.integers(2, 20))
    src, df = rand_table_src(n)
    desc = rng.random() < 0.5
    direction = "descend" if desc else "ascend"
    sdf = df.sort_values(["A", "B"], ascending=[not desc, True],
                         kind="stable")
    check("G-sortrows", src + "U=sortrows(T,{'A','B'},"
          f"{{'{direction}','ascend'}}); y=[U.A U.B];",
          sdf[["A", "B"]].to_numpy())
    sdf = df.sort_values("C", ascending=not desc, kind="stable")
    check("G-sortrows-string", src + f"U=sortrows(T,'C','{direction}'); y=U.B;",
          sdf["B"].to_numpy().reshape(-1, 1))
for _ in range(60):  # NaN placement: last ascending, first descending
    n = int(rng.integers(3, 12))
    a = rng.integers(0, 5, n).astype(float)
    a[rng.random(n) < 0.3] = np.nan
    if np.all(np.isnan(a)):
        a[0] = 1.0
    b = np.arange(n, dtype=float)
    src = (f"T=table({col(a)},{col(b)},'VariableNames',{{'A','B'}}); ")
    order = sorted(range(n), key=lambda i: (np.isnan(a[i]), a[i]))
    check("G-sortrows-nan", src + "U=sortrows(T,'A'); y=U.B;",
          b[order].reshape(-1, 1))
    order = sorted(range(n), key=lambda i: (not np.isnan(a[i]), -a[i]
                                            if not np.isnan(a[i]) else 0))
    check("G-sortrows-nan-desc", src + "U=sortrows(T,'A','descend'); y=U.B;",
          b[order].reshape(-1, 1))
    check("G-sortrows-missingplacement",
          src + "U=sortrows(T,'A','MissingPlacement','first'); y=isnan(U.A(1));",
          np.array([[1.0 if np.any(np.isnan(a)) else 0.0]]))
check_names("G-varnames-space",
            "T=table([1;2],'VariableNames',{'A B'});"
            " y=T.Properties.VariableNames;", ["A B"])
check("G-dot-paren-space",
      "T=table([1;2],'VariableNames',{'A B'}); y=T.('A B');",
      np.array([[1.0], [2.0]]))
check_err("G-err-dup-names",
          "T=table([1;2],[3;4],'VariableNames',{'A','A'}); y=1;")
check_err("G-err-height-mismatch", "T=table([1;2],[10;20;30]); y=1;")
check_err("G-err-head-negative",
          "T=table([1;2],'VariableNames',{'A'}); U=head(T,-1); y=1;")
check("G-rownames-index",
      "T=table([10;20;30],'VariableNames',{'V'},'RowNames',{'a','b','c'});"
      " U=T({'c','a'},:); y=U.V;", np.array([[30.0], [10.0]]))
check_names("G-sortrows-rownames",
            "T=table([30;10;20],'VariableNames',{'V'},"
            "'RowNames',{'a','b','c'}); U=sortrows(T,'V');"
            " y=U.Properties.RowNames;", ["b", "c", "a"])
check("G-size-height-width",
      "T=table([1;2;3],[10;20;30],'VariableNames',{'A','B'});"
      " y=[size(T) height(T) width(T)];", np.array([[3.0, 2.0, 3.0, 2.0]]))
check("G-delete-var-dot",
      "T=table([1;2],[10;20],'VariableNames',{'A','B'}); T.B=[];"
      " y=width(T);", np.array([[1.0]]))
check("G-delete-rows",
      "T=table([1;2;3],'VariableNames',{'A'}); T(2,:)=[]; y=T.A;",
      np.array([[1.0], [3.0]]))
for _ in range(30):  # brace assignment into one element (documented)
    v = float(rng.integers(50, 99))
    check("D03", "T=table([1;2;3],[10;20;30],'VariableNames',{'A','B'});"
          f" T{{2,'B'}}={num(v)}; y=T.B;",
          np.array([[10.0], [v], [30.0]]))

# ---- 2. groupsummary / groupcounts / findgroups / splitapply -------------
METHODS = {"mean": lambda s: s.mean(), "sum": lambda s: s.sum(),
           "median": lambda s: s.median(), "min": lambda s: s.min(),
           "max": lambda s: s.max(), "std": lambda s: s.std(ddof=1) if s.count() > 1 else 0.0,
           "var": lambda s: s.var(ddof=1) if s.count() > 1 else 0.0}
for _ in range(250):
    n = int(rng.integers(3, 30))
    g = rng.integers(0, 4, n).astype(float)
    v = rng.normal(size=n) * 10
    if rng.random() < 0.4:  # NaN in data var: method names omit it
        v[rng.random(n) < 0.2] = np.nan
    method = list(METHODS)[int(rng.integers(0, len(METHODS)))]
    df = pd.DataFrame({"G": g, "V": v})
    agg = df.groupby("G")["V"].agg(METHODS[method])
    cnt = df.groupby("G").size()
    src = (f"T=table({col(g)},{col(v)},'VariableNames',{{'G','V'}}); ")
    check("G-groupsummary", src + f"U=groupsummary(T,'G','{method}','V');"
          f" y=[U.G U.GroupCount U.{method}_V];",
          np.c_[agg.index.to_numpy(), cnt.to_numpy(), agg.to_numpy()])
for _ in range(100):  # string grouping var, two methods, two data vars
    n = int(rng.integers(3, 25))
    src, df = rand_table_src(n)
    agg = df.groupby("C").agg(mean_B=("B", "mean"), sum_A=("A", "sum"),
                              cnt=("B", "size"))
    check("G-groupsummary-multi", src + "U=groupsummary(T,'C',"
          "{'mean','sum'},{'B','A'});"
          " y=[U.GroupCount U.mean_B U.sum_B U.mean_A U.sum_A];",
          np.c_[agg.cnt, agg.mean_B, df.groupby("C").B.sum(),
                df.groupby("C").A.mean(), agg.sum_A])
    check("G-groupcounts", src + "U=groupcounts(T,'C');"
          " y=[U.GroupCount U.Percent];",
          np.c_[agg.cnt, agg.cnt / n * 100])
    codes, _ = pd.factorize(df.C, sort=True)
    check("G-findgroups", src + "y=findgroups(T.C);",
          (codes + 1).reshape(-1, 1).astype(float))
    check("G-splitapply", src + "y=splitapply(@mean,T.B,findgroups(T.C));",
          agg.mean_B.to_numpy().reshape(-1, 1))
for _ in range(60):  # two grouping variables
    n = int(rng.integers(5, 30))
    g = rng.integers(0, 3, n).astype(float)
    h = rng.integers(0, 2, n).astype(float)
    v = rng.normal(size=n)
    df = pd.DataFrame({"G": g, "H": h, "V": v})
    agg = df.groupby(["G", "H"])["V"].mean()
    cnt = df.groupby(["G", "H"]).size()
    src = (f"T=table({col(g)},{col(h)},{col(v)},"
           "'VariableNames',{'G','H','V'}); ")
    check("G-groupsummary-2vars", src + "U=groupsummary(T,{'G','H'},"
          "'mean','V'); y=[U.G U.H U.GroupCount U.mean_V];",
          np.c_[[i[0] for i in agg.index], [i[1] for i in agg.index],
                cnt.to_numpy(), agg.to_numpy()])
    # IncludeEmptyGroups: all combinations, empty count 0, mean NaN
    full = df.groupby(["G", "H"])["V"].mean().reindex(
        pd.MultiIndex.from_product([sorted(df.G.unique()),
                                    sorted(df.H.unique())]))
    full_cnt = df.groupby(["G", "H"]).size().reindex(full.index,
                                                    fill_value=0)
    check("G-groupsummary-empty-groups", src + "U=groupsummary(T,{'G','H'},'mean','V',"
          "'IncludeEmptyGroups',true); y=[U.G U.H U.GroupCount U.mean_V];",
          np.c_[[i[0] for i in full.index], [i[1] for i in full.index],
                full_cnt.to_numpy(), full.to_numpy()])
for _ in range(60):  # NaN grouping value: missing group included by default
    n = int(rng.integers(4, 20))
    g = rng.integers(0, 3, n).astype(float)
    g[rng.random(n) < 0.3] = np.nan
    if not np.any(np.isnan(g)):
        g[0] = np.nan
    v = rng.normal(size=n)
    df = pd.DataFrame({"G": g, "V": v})
    agg = df.groupby("G", dropna=False)["V"].mean()
    cnt = df.groupby("G", dropna=False).size()
    src = (f"T=table({col(g)},{col(v)},'VariableNames',{{'G','V'}}); ")
    check("G-groupsummary-nan-group", src + "U=groupsummary(T,'G','mean','V');"
          " y=[U.GroupCount U.mean_V];",
          np.c_[cnt.to_numpy(), agg.to_numpy()])
    agg2 = df.groupby("G", dropna=True)["V"].mean()
    check("G-groupsummary-missing-excluded", src + "U=groupsummary(T,'G',"
          "'mean','V','IncludeMissingGroups',false); y=U.mean_V;",
          agg2.to_numpy().reshape(-1, 1))
for _ in range(40):  # binning by edges
    n = int(rng.integers(5, 30))
    a = rng.uniform(0, 20, n)
    v = rng.normal(size=n)
    bins = pd.cut(a, [0, 10, 20], right=False, include_lowest=True)
    df = pd.DataFrame({"A": a, "V": v, "bin": bins})
    agg = df.groupby("bin", observed=True)["V"].mean()
    cnt = df.groupby("bin", observed=True).size()
    src = (f"T=table({col(a)},{col(v)},'VariableNames',{{'A','V'}}); ")
    check("G-groupsummary-bins", src + "U=groupsummary(T,'A',[0 10 20],"
          "'mean','V'); y=[U.GroupCount U.mean_V];",
          np.c_[cnt.to_numpy(), agg.to_numpy()])
check_names("G-groupsummary-all-method",
            "T=table([1;1;2],[10;20;30],'VariableNames',{'G','V'});"
            " U=groupsummary(T,'G','all','V');"
            " y=U.Properties.VariableNames;",
            ["G", "GroupCount", "sum_V", "mean_V", "median_V", "mode_V",
             "var_V", "std_V", "min_V", "max_V", "range_V", "nummissing_V",
             "numunique_V", "nnz_V"])
check("G-groupsummary-array",
      "[B,BG,BC]=groupsummary([10;20;30;40],[1;1;2;2],'mean');"
      " y=[B BG BC];", np.array([[15.0, 1.0, 2.0], [35.0, 2.0, 2.0]]))
check("G-findgroups-nan",
      "y=findgroups([1;nan;nan;2]);",
      np.array([[1.0], [np.nan], [np.nan], [2.0]]))
for _ in range(30):  # vartype selector as datavars (documented)
    n = int(rng.integers(3, 15))
    src, df = rand_table_src(n)
    agg = df.groupby("C")[["A", "B"]].mean()
    check("D04", src + "U=groupsummary(T,'C','mean',vartype('numeric'));"
          " y=[U.mean_A U.mean_B];", agg.to_numpy())
    check("D04", src + "U=varfun(@mean,T,'InputVariables',"
          "vartype('numeric')); y=table2array(U);",
          np.array([[df.A.mean(), df.B.mean()]]))
    check("D04", src + "U=rowfun(@(a,b)a+b,T,'InputVariables',"
          "vartype('numeric'),'OutputVariableNames','S'); y=U.S;",
          (df.A + df.B).to_numpy().reshape(-1, 1))

# ---- 3. joins --------------------------------------------------------------
for _ in range(200):
    nl = int(rng.integers(1, 12))
    nr = int(rng.integers(1, 12))
    kl = rng.integers(0, 6, nl).astype(float)
    kr = rng.integers(0, 6, nr).astype(float)
    a = rng.normal(size=nl)
    b = rng.normal(size=nr)
    left = pd.DataFrame({"K": kl, "A": a})
    right = pd.DataFrame({"K": kr, "B": b})
    src = (f"L=table({col(kl)},{col(a)},'VariableNames',{{'K','A'}}); "
           f"R=table({col(kr)},{col(b)},'VariableNames',{{'K','B'}}); ")
    for how, fn, extra in (("inner", "innerjoin", ""),
                           ("left", "outerjoin", ",'Type','left'"),
                           ("right", "outerjoin", ",'Type','right'"),
                           ("outer", "outerjoin", "")):
        rows = []
        for key in sorted(set(kl) | set(kr)):
            li = [i for i in range(nl) if kl[i] == key]
            ri = [j for j in range(nr) if kr[j] == key]
            if li and ri:
                rows += [(key, a[i], b[j]) for i in li for j in ri]
            elif li and how in ("left", "outer"):
                rows += [(key, a[i], np.nan) for i in li]
            elif ri and how in ("right", "outer"):
                rows += [(key, np.nan, b[j]) for j in ri]
        merge_keys = ",'MergeKeys',true" if fn == "outerjoin" else ""
        check(f"G-{fn}-{how}", src + f"U={fn}(L,R{extra}{merge_keys});"
              " y=[U.K U.A U.B];",
              np.array(rows, dtype=float).reshape(-1, 3))
for _ in range(60):  # join(): left order preserved, right key unique
    keys = rng.permutation(6)[:4].astype(float)
    a = rng.normal(size=4)
    kr = np.arange(6, dtype=float)
    b = rng.normal(size=6)
    src = (f"L=table({col(keys)},{col(a)},'VariableNames',{{'K','A'}}); "
           f"R=table({col(kr)},{col(b)},'VariableNames',{{'K','B'}}); ")
    check("G-join", src + "U=join(L,R); y=[U.K U.A U.B];",
          np.c_[keys, a, b[keys.astype(int)]])
    check("G-innerjoin-idx", src + "[U,il,ir]=innerjoin(L,R); y=[il ir];",
          np.c_[np.argsort(keys) + 1, np.sort(keys) + 1].astype(float))
check_err("G-err-join-unmatched",
          "L=table([1;9],[10;90],'VariableNames',{'K','A'});"
          " R=table([1;2],[100;200],'VariableNames',{'K','B'});"
          " U=join(L,R); y=1;")
check_err("G-err-join-dup-right",
          "L=table([1],[10],'VariableNames',{'K','A'});"
          " R=table([1;1],[100;200],'VariableNames',{'K','B'});"
          " U=join(L,R); y=1;")
for _ in range(30):  # outerjoin FillValues (documented)
    v = float(rng.integers(-5, 6))
    check("D05", "L=table([1;2],[10;20],'VariableNames',{'K','A'});"
          " R=table([2;3],[200;300],'VariableNames',{'K','B'});"
          f" U=outerjoin(L,R,'MergeKeys',true,'FillValues',{num(v)});"
          " y=[U.K U.A U.B];",
          np.array([[1.0, 10.0, v], [2.0, 20.0, 200.0], [3.0, v, 300.0]]))
for _ in range(20):  # innerjoin on row names when no common variables
    check("D06", "L=table([10;20],'VariableNames',{'A'},"
          "'RowNames',{'a','b'}); R=table([100;200],"
          "'VariableNames',{'B'},'RowNames',{'b','c'});"
          " U=innerjoin(L,R); y=[U.A U.B];", np.array([[20.0, 100.0]]))

# ---- 4. varfun / rowfun ----------------------------------------------------
for _ in range(120):
    n = int(rng.integers(2, 20))
    src, df = rand_table_src(n)
    check("G-varfun", src + "U=varfun(@mean,T,'InputVariables',{'A','B'});"
          " y=table2array(U);", np.array([[df.A.mean(), df.B.mean()]]))
    check("G-varfun-uniform", src + "y=varfun(@sum,T,'InputVariables',"
          "{'A','B'},'OutputFormat','uniform');",
          np.array([[df.A.sum(), df.B.sum()]]))
    check("G-rowfun", src + "U=rowfun(@(a,b)a+b,T,'InputVariables',"
          "{'A','B'},'OutputVariableNames','S'); y=U.S;",
          (df.A + df.B).to_numpy().reshape(-1, 1))
    check("G-rowfun-multi-out", src + "U=rowfun(@(a,b)deal(a+b,a-b),T,"
          "'InputVariables',{'A','B'},'OutputVariableNames',{'S','D'});"
          " y=[U.S U.D];", np.c_[df.A + df.B, df.A - df.B])
    agg = df.groupby("C").B.mean()
    check("G-varfun-grouping", src + "U=varfun(@mean,T,'InputVariables',"
          "'B','GroupingVariables','C'); y=[U.GroupCount U.mean_B];",
          np.c_[df.groupby("C").size(), agg])

# ---- 5. addvars / removevars / renamevars / movevars -----------------------
for _ in range(80):
    n = int(rng.integers(2, 15))
    src, df = rand_table_src(n)
    d = rng.normal(size=n)
    pos = int(rng.integers(0, 3))
    names = ["A", "B", "C"]
    want = names[:pos] + ["D"] + names[pos:]
    anchor = f"'Before','{names[pos]}'" if pos < 3 else "'After','C'"
    if pos == 3:
        want = names + ["D"]
    check_names("G-addvars-position",
                src + f"U=addvars(T,{col(d)},{anchor},"
                "'NewVariableNames','D'); y=U.Properties.VariableNames;",
                want)
    check_names("G-removevars",
                src + "U=removevars(T,'B'); y=U.Properties.VariableNames;",
                ["A", "C"])
    check_names("G-renamevars",
                src + "U=renamevars(T,{'A','B'},{'X','Y'});"
                " y=U.Properties.VariableNames;", ["X", "Y", "C"])
    check_names("G-movevars",
                src + "U=movevars(T,'C','Before','A');"
                " y=U.Properties.VariableNames;", ["C", "A", "B"])
check_err("G-err-removevars-missing",
          "T=table([1;2],'VariableNames',{'A'}); U=removevars(T,'Z'); y=1;")
check_err("G-err-renamevars-dup",
          "T=table([1;2],[3;4],'VariableNames',{'A','B'});"
          " U=renamevars(T,'A','B'); y=1;")
for _ in range(20):  # growing an empty table (documented pattern)
    check("D07", "T=table(); T.A=[1;2]; y=[height(T) T.A(2)];",
          np.array([[2.0, 2.0]]))
    check("D07", "T=table(zeros(0,1),zeros(0,1),"
          "'VariableNames',{'G','V'}); U=groupsummary(T,'G','mean','V');"
          " y=height(U);", np.array([[0.0]]))

# ---- 6. stack / unstack / pivot ---------------------------------------------
for _ in range(100):
    n = int(rng.integers(2, 12))
    ident = np.arange(1, n + 1, dtype=float)
    x = rng.normal(size=n)
    yv = rng.normal(size=n)
    src = (f"T=table({col(ident)},{col(x)},{col(yv)},"
           "'VariableNames',{'ID','X','Y'}); ")
    melted = pd.DataFrame({"ID": ident, "X": x, "Y": yv}).melt(
        id_vars="ID", value_vars=["X", "Y"], var_name="Var",
        value_name="V")
    # MATLAB stack order: row-major (each input row, then its variables)
    order = np.lexsort((melted.Var.map({"X": 0, "Y": 1}), melted.ID))
    melted = melted.iloc[order]
    check("G-stack", src + "U=stack(T,{'X','Y'},'NewDataVariableName','V',"
          "'IndexVariableName','Var'); y=[U.ID U.V];",
          melted[["ID", "V"]].to_numpy())
    check("G-unstack-roundtrip", src + "U=stack(T,{'X','Y'},"
          "'NewDataVariableName','V','IndexVariableName','Var');"
          " W=unstack(U,'V','Var'); y=[W.ID W.X W.Y];",
          np.c_[ident, x, yv])
for _ in range(40):  # unstack with aggregation and missing combinations
    check("G-unstack-agg",
          "T=table([1;1;1;2],{'X';'X';'Y';'X'},[10;30;100;40],"
          "'VariableNames',{'ID','Var','V'});"
          " U=unstack(T,'V','Var','AggregationFunction',@mean);"
          " y=[U.ID U.X U.Y];",
          np.array([[1.0, 20.0, 100.0], [2.0, 40.0, np.nan]]))
for _ in range(80):  # pivot table form (documented since R2023a)
    n = int(rng.integers(4, 25))
    g = [LETTERS[i] for i in rng.integers(0, 3, n)]
    h = [["x", "y"][i] for i in rng.integers(0, 2, n)]
    v = rng.normal(size=n)
    df = pd.DataFrame({"G": g, "H": h, "V": v})
    piv = df.pivot_table(index="G", columns="H", values="V",
                         aggfunc="mean")
    src = (f"T=table({cellstr(g)},{cellstr(h)},{col(v)},"
           "'VariableNames',{'G','H','V'}); ")
    check("D01", src + "U=pivot(T,'Rows','G','Columns','H',"
          "'DataVariable','V','Method','mean');"
          " y=[height(U) width(U)];",
          np.array([[len(piv), 1 + piv.shape[1]]], dtype=float))
    check("D01", src + "U=pivot(T,'Rows','G','DataVariable','V',"
          "'Method','mean'); y=height(U);",
          np.array([[df.G.nunique()]], dtype=float))

# ---- 7. summary and conversions ----------------------------------------------
for _ in range(80):
    n = int(rng.integers(2, 25))
    a = rng.normal(size=n) * 5
    if rng.random() < 0.5:
        a[rng.random(n) < 0.2] = np.nan
    s = pd.Series(a)
    src = f"T=table({col(a)},'VariableNames',{{'A'}}); S=summary(T); "
    check("G-summary", src + "y=[S.A.Min S.A.Median S.A.Max S.A.Mean"
          " S.A.Std S.A.NumMissing];",
          np.array([[s.min(), s.median(), s.max(), s.mean(),
                     (s.std(ddof=1) if s.count() > 1 else (0.0 if s.count() == 1 else np.nan)), float(s.isna().sum())]]))
for _ in range(60):
    m = rng.normal(size=(int(rng.integers(2, 8)), 3))
    src = "X=[" + ";".join(" ".join(num(x) for x in row) for row in m) + "]; "
    check("G-array2table", src + "T=array2table(X,'VariableNames',"
          "{'A','B','C'}); y=table2array(T);", m)
    check_names("D08", src + "T=array2table(X);"
                " y=T.Properties.VariableNames;", ["X1", "X2", "X3"])
    check("G-table2cell-struct", src + "T=array2table(X,'VariableNames',"
          "{'A','B','C'}); S=table2struct(T,'ToScalar',true); y=S.B;",
          m[:, 1].reshape(-1, 1))
check("G-struct2table",
      "S=struct('A',{1,2},'B',{10,20}); T=struct2table(S); y=T.B;",
      np.array([[10.0], [20.0]]))
check("G-cell2table",
      "T=cell2table({1,10;2,20},'VariableNames',{'A','B'}); y=T.B;",
      np.array([[10.0], [20.0]]))
check("G-vertcat-horzcat",
      "T=table([1;2],[10;20],'VariableNames',{'A','B'});"
      " U=[T;T]; W=[T table([7;8],'VariableNames',{'C'})];"
      " y=[height(U) width(W)];", np.array([[4.0, 3.0]]))
for _ in range(40):  # set operations on multi-variable tables
    a = rng.integers(0, 4, (6, 2)).astype(float)
    b = rng.integers(0, 4, (5, 2)).astype(float)
    sa = {tuple(r) for r in a}
    sb = {tuple(r) for r in b}
    src = (f"L=table({col(a[:,0])},{col(a[:,1])},"
           "'VariableNames',{'K','A'}); "
           f"R=table({col(b[:,0])},{col(b[:,1])},"
           "'VariableNames',{'K','A'}); ")
    check("G-setops-multivar", src + "y=ismember(L,R);",
          np.array([[1.0 if tuple(r) in sb else 0.0] for r in a]))
    check("G-setops-multivar", src + "U=setdiff(L,R); y=height(U);",
          np.array([[len(sa - sb)]]))
    check("G-setops-multivar", src + "U=intersect(L,R); y=height(U);",
          np.array([[len(sa & sb)]]))
    check("G-setops-multivar", src + "U=union(L,R); y=height(U);",
          np.array([[len(sa | sb)]]))
check("G-unique-stable",
      "T=table([2;1;2],[20;10;20],'VariableNames',{'A','B'});"
      " U=unique(T,'stable'); y=U.A;", np.array([[2.0], [1.0]]))
for _ in range(20):  # unique with ia/ic on a cellstr variable
    check("G-unique-cellstr-idx", "T=table({'b';'a';'b'},'VariableNames',{'C'});"
          " [U,ia,ic]=unique(T); y=[ia;ic];",
          np.array([[2.0], [1.0], [2.0], [1.0], [2.0]]))

# ---- 8. timetable --------------------------------------------------------------
for _ in range(100):
    n = int(rng.integers(3, 15))
    t = np.sort(rng.choice(np.arange(0, 1800, 60), size=n, replace=False))
    v = rng.normal(size=n)
    src = (f"TT=timetable(seconds({col(t)}),{col(v)},"
           "'VariableNames',{'V'}); ")
    check("G-timetable-head", src + "U=head(TT,2);"
          " y=[istimetable(U); U.V];",
          np.array([[1.0], [v[0]], [v[1]]]))
    lo, hi = float(t[0]), float(t[-1])
    keep = v[(t >= lo) & (t < hi)]
    check("G-timerange", src + f"U=TT(timerange(seconds({num(lo)}),"
          f"seconds({num(hi)})),:); y=U.V;", keep.reshape(-1, 1))
    check("G-timetable-sortrows", src + "U=sortrows(TT,'V','descend');"
          " y=U.V;", np.sort(v)[::-1].reshape(-1, 1))
for _ in range(80):  # retime aggregation and interpolation
    t = np.array([0, 30, 70, 110, 150], dtype=float)
    v = rng.normal(size=5) * 10
    src = (f"TT=timetable(seconds({col(t)}),{col(v)},"
           "'VariableNames',{'V'}); ")
    s = pd.Series(v, index=pd.to_timedelta(t, unit="s"))
    agg = s.resample("60s").mean()
    check("G-retime-mean", src + "U=retime(TT,'minutely','mean'); y=U.V;",
          agg.to_numpy().reshape(-1, 1))
    grid = np.arange(0, 151, 60, dtype=float)
    check("G-retime-linear", src + "U=retime(TT,'regular','linear',"
          "'TimeStep',seconds(60)); y=U.V;",
          np.interp(grid, t, v, left=np.nan, right=np.nan).reshape(-1, 1))
for _ in range(60):  # synchronize union/intersection/regular
    ta = np.array([0, 60, 120], dtype=float)
    tb = np.array([60, 120, 180], dtype=float)
    x = rng.normal(size=3)
    yv = rng.normal(size=3)
    src = (f"A=timetable(seconds({col(ta)}),{col(x)},"
           "'VariableNames',{'X'}); "
           f"B=timetable(seconds({col(tb)}),{col(yv)},"
           "'VariableNames',{'Y'}); ")
    check("G-synchronize-union", src + "U=synchronize(A,B); y=[U.X U.Y];",
          np.array([[x[0], np.nan], [x[1], yv[0]], [x[2], yv[1]],
                    [np.nan, yv[2]]]))
    check("G-synchronize-intersection",
          src + "U=synchronize(A,B,'intersection'); y=[U.X U.Y];",
          np.c_[x[1:], yv[:2]])
    check("D09", src + "U=synchronize(A,B,'commonrange');"
          " y=seconds(U.Time);", np.array([[60.0], [120.0]]))
for _ in range(40):  # groupsummary / rowfun / join on timetables
    g = rng.integers(0, 3, 6).astype(float)
    v = rng.normal(size=6)
    df = pd.DataFrame({"G": g, "V": v})
    agg = df.groupby("G").V.mean()
    src = (f"TT=timetable(seconds({col(np.arange(6)*60)}),{col(g)},"
           f"{col(v)},'VariableNames',{{'G','V'}}); ")
    check("D02", src + "U=groupsummary(TT,'G','mean','V'); y=U.mean_V;",
          agg.to_numpy().reshape(-1, 1))
    check("G-rowfun-timetable", src + "U=rowfun(@(a,b)a+b,TT,'InputVariables',"
          "{'G','V'},'OutputVariableNames','S'); y=U.S;",
          (g + v).reshape(-1, 1))
    check("G-join-timetable", "A=timetable(seconds([0;60]),[10;20],"
          "'VariableNames',{'X'}); B=timetable(seconds([0;60;120]),"
          "[100;200;300],'VariableNames',{'Y'}); U=join(A,B); y=U.Y;",
          np.array([[100.0], [200.0]]))
check("G-table2timetable",
      "T=table(seconds([0;60]),[10;20],'VariableNames',{'Time','V'});"
      " TT=table2timetable(T); y=[istimetable(TT) TT.V(2)];",
      np.array([[1.0, 20.0]]))
check_names("G-timetable2table",
            "TT=timetable(seconds([0;60]),[10;20],'VariableNames',{'V'});"
            " T=timetable2table(TT); y=T.Properties.VariableNames;",
            ["Time", "V"])
for _ in range(20):  # retime 'none' and EndValues (documented)
    check("D10", "TT=timetable(seconds([0;120]),[10;30],"
          "'VariableNames',{'V'}); U=retime(TT,'regular','none',"
          "'TimeStep',seconds(60)); y=U.V;",
          np.array([[10.0], [np.nan], [30.0]]))
    check("D10", "TT=timetable(seconds([0;60]),[10;20],"
          "'VariableNames',{'V'}); U=retime(TT,seconds([0;60;120]),"
          "'linear','EndValues',0); y=U.V;",
          np.array([[10.0], [20.0], [0.0]]))

# ---- 9. readtable / writetable --------------------------------------------------
for _ in range(60):
    n = int(rng.integers(2, 12))
    a = rng.integers(0, 100, n).astype(float)
    b = rng.normal(size=n)
    b[rng.random(n) < 0.2] = np.nan
    c = [LETTERS[i] for i in rng.integers(0, 3, n)]
    path = os.path.join(TMP, "data.csv")
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["A", "B", "C"])
        for i in range(n):
            w.writerow([int(a[i]), "" if np.isnan(b[i]) else repr(b[i]),
                        c[i]])
    check("G-readtable", f"U=readtable('{path}'); y=[U.A U.B];",
          np.c_[a, b])
    check_names("G-readtable-names", f"U=readtable('{path}');"
                " y=U.Properties.VariableNames;", ["A", "B", "C"])
    out = os.path.join(TMP, "round.csv")
    check("G-writetable-roundtrip",
          f"T=readtable('{path}'); writetable(T,'{out}');"
          f" U=readtable('{out}'); y=[U.A U.B];", np.c_[a, b])
path = os.path.join(TMP, "names.csv")
with open(path, "w", newline="") as fh:
    fh.write("Last Name,Age,Smoker (1 or 0)\nSmith,38,1\n")
for _ in range(20):
    check_names("D11", f"U=readtable('{path}');"
                " y=U.Properties.VariableNames;",
                ["LastName", "Age", "Smoker_1or0_"])
    check_names("D11", f"U=readtable('{path}','VariableNamingRule',"
                "'preserve'); y=U.Properties.VariableNames;",
                ["Last Name", "Age", "Smoker (1 or 0)"])
    check("D12", f"U=readtable('{path}','Range','A1'); y=U.Age;",
          np.array([[38.0]]))
check("G-readtable-no-header",
      "fid=fopen('%s','w'); fprintf(fid,'1,10\\n2,20\\n'); fclose(fid);"
      " U=readtable('%s','ReadVariableNames',false); y=U.Var2;"
      % (os.path.join(TMP, "nh.csv"), os.path.join(TMP, "nh.csv")),
      np.array([[10.0], [20.0]]))

# ---- 10. presence of documented functions -----------------------------------------
PRESENT = ["table", "timetable", "readtable", "writetable", "join",
           "innerjoin", "outerjoin", "sortrows", "groupsummary",
           "groupcounts", "groupfilter", "grouptransform", "varfun",
           "rowfun", "head", "tail", "summary", "addvars", "removevars",
           "renamevars", "movevars", "stack", "unstack", "pivot",
           "array2table", "cell2table", "struct2table", "table2array",
           "table2cell", "table2struct", "table2timetable",
           "timetable2table", "istable", "istimetable", "synchronize",
           "retime", "timerange", "withtol", "vartype", "findgroups",
           "splitapply", "height", "width", "readtimetable",
           "detectImportOptions", "convertvars", "splitvars",
           "mergevars", "rows2vars"]
for name in PRESENT:
    env = mr.run_source(f"y=exist('{name}');").env
    record("G-present", f"exist('{name}') nonzero",
           np.array([[1.0 if float(np.asarray(env["y"]).ravel()[0]) else 0.0]]),
           np.array([[1.0]]))

if __name__ == "__main__":
    counts = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)} classes={len(counts)}")
    for cls, cnt in sorted(counts.items()):
        print(f"  {cls}: {cnt}")
    shown = Counter()
    for cls, repro, got, want in MISMATCHES:
        if shown[cls] < 3:
            print(f"[{cls}] {repro[:130]}\n    got={got}\n    want={want}")
            shown[cls] += 1
