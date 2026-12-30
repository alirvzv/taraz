#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1094 differential fuzzer: table / timetable family (Lane 2).

Oracle: documented MATLAB semantics (MathWorks table, timetable,
sortrows, join/innerjoin/outerjoin, vartype, retime, synchronize,
fillmissing, isregular, horzcat/vertcat, issorted, isequal pages;
spot-checked against the live docs this run).  Key documented rules
asserted:
  - height/width/size/numel/isempty; multicolumn variable counts as
    one variable; head/tail default 8 rows, clamp at height.
  - sortrows stable, NaN last ascending / first descending,
    MissingPlacement, per-variable directions, index output,
    sortrows(T,'RowNames'), sortrows(TT) by row times.
  - RowNames unique, indexing by row name; VariableNames unique,
    need not be valid identifiers (R2019b+); duplicate input names
    made unique (a, a_1); horzcat requires unique variable names and
    matches rows by row names when present (identical except order);
    vertcat matches variables by name in any order.
  - join requires right keys unique and covering all left keys;
    innerjoin many-to-many; outerjoin fills missing, unmerged keys
    get _Tleft/_Tright suffixes; row labels can be the keys.
  - timetable row times need not be unique, sorted or regular;
    indexing by row time; timerange/withtol subscripts; retime
    aggregation methods (mean/sum/...); synchronize union/
    intersection/regular; isregular(TT); fillmissing on tables.
  - T(:,vartype('numeric')) selector; table('Size',sz,
    'VariableTypes',...) preallocation; T.Variables contents access;
    issorted(T/TT); nested table variable (R2018b+); istabular;
    isequal/isequaln compare table contents; unstack fills missing
    combinations with the missing value.
Not asserted (oracle uncertain / version-dependent offline):
  removevars-all height is asserted only via T(:,[]) size (2x0);
  T.A(end+1) growth; sum(T) table arithmetic (R2023a+); numeric
  timetable row times (recent); TT.Properties.RowTimes assignment;
  groupcounts(T) without groupvars; outerjoin/innerjoin exact row
  order (compared as multisets in the random model; join order is
  asserted, it follows the left table).
"""
import math
import random
from collections import Counter

import numpy as np

import mr

SEED = 10941094
CASES = 0
MISMATCHES = []  # (class, repro, got, want)


def norm(v):
    if isinstance(v, mr.CellArray):
        return ("cell", [[norm(x) for x in row] for row in v.data])
    if isinstance(v, mr.StringArray):
        return ("string", [[x for x in row] for row in v.data])
    if isinstance(v, np.ndarray):
        if v.dtype == object:
            return ("obj", [[norm(x) for x in row] for row in v.tolist()])
        rows = []
        for row in np.atleast_2d(v).tolist():
            rows.append([("NaN" if isinstance(x, float) and math.isnan(x)
                          else bool(x) if v.dtype.kind == "b" else float(x))
                         for x in row])
        return ("arr", v.dtype.kind, rows)
    if isinstance(v, float) and math.isnan(v):
        return "NaN"
    return v


def run(src):
    return mr.run_source(src).env


def check(cls, src, want, var="y"):
    global CASES
    CASES += 1
    try:
        got = norm(run(src)[var])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, f"{type(e).__name__}: {e}", want))
        return
    if got != want:
        MISMATCHES.append((cls, src, got, want))


def check_error(cls, src):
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


def col(*xs):
    return ("arr", "f", [[("NaN" if isinstance(x, float) and math.isnan(x)
                            else float(x))] for x in xs])


def row(*xs):
    return ("arr", "f", [[float(x) for x in xs]])


def logi(x):
    return ("arr", "b", [[bool(x)]])


def cellrow(*xs):
    return ("cell", [[x for x in xs]])


def cellcol(*xs):
    return ("cell", [[x] for x in xs])


NAN = float("nan")

# ---------------------------------------------------------------- probes
def probes():
    g = "green"
    # construction / shape / access
    check(g, "T=table([1;2],[3;4]); y=size(T);", row(2, 2))
    check(g, "T=table([1;2],[3;4]); y=numel(T);", num(4))
    check(g, "T=table(); y=[height(T) width(T) isempty(T)];", row(0, 0, 1))
    check(g, "T=table(zeros(0,1)); y=[height(T) width(T) isempty(T)];",
          row(0, 1, 1))
    check(g, "T=table([1 2;3 4]); y=[height(T) width(T)];", row(2, 1))
    check(g, "T=table([1 2;3 4]); y=T.Var1;",
          ("arr", "f", [[1.0, 2.0], [3.0, 4.0]]))
    check(g, "a=[1;2]; T=table(a); y=T.a;", col(1, 2))
    check(g, "a=[1;2]; T=table(a,a); y=T.Properties.VariableNames;",
          cellrow("a", "a_1"))
    check(g, "T=table([1;2],'VariableNames',{'1A'}); "
             "y=T.Properties.VariableNames;", cellrow("1A"))
    check(g, "T=table([1;2],'VariableNames',\"A\"); y=T.A;", col(1, 2))
    check(g, "T=table(int32([1;2])); y=class(T.Var1);", "int32")
    check(g, "T=table(single([1;2])); y=class(T.Var1);", "single")
    check(g, "T=table([\"x\";\"y\"]); y=class(T.Var1);", "string")
    check(g, "T=table([1;2],{'x';'y'}); y=class(T.Var2);", "cell")
    check_error(g, "T=table([1;2],[3;4],'VariableNames',{'A','A'});")
    check_error(g, "T=table([1;2],'RowNames',{'r','r'});")
    check_error(g, "T=table([1;2],[3;4;5]);")
    check(g, "y=exist('table');", num(5))
    check(g, "y=exist('timetable');", num(5))
    check(g, "T=table([1;2]); y=class(T);", "table")
    check(g, "T=table([1;2]); y=istable(T);", logi(True))
    check(g, "T=table([1;2]); y=istimetable(T);", logi(False))
    check(g, "T=table([1;2;3]); y=length(T);", num(3))
    # head/tail
    check(g, "T=table((1:20)'); y=height(head(T));", num(8))
    check(g, "T=table((1:20)'); y=tail(T,3).Var1;", col(18, 19, 20))
    check(g, "T=table([1;2]); y=height(head(T,10));", num(2))
    check(g, "T=table([1;2]); y=size(head(T,0));", row(0, 1))
    check_error(g, "T=table([1;2]); y=head(T,-1);")
    check(g, "T=table([1;2],'RowNames',{'a','b'}); "
             "y=head(T,1).Properties.RowNames;", cellcol("a"))
    # indexing / assignment
    check(g, "T=table([1;2],'VariableNames',{'A'}); y=T(1,'A').A;", num(1))
    check(g, "T=table([1;2;3]); y=T{2,1};", num(2))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "y=T{:,{'B','A'}};", ("arr", "f", [[3.0, 1.0], [4.0, 2.0]]))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'},"
             "'RowNames',{'r1','r2'}); y=T{'r2','B'};", num(4))
    check(g, "T=table([1;2],'VariableNames',{'A'},'RowNames',{'r1','r2'});"
             " y=T('r2',:).A;", num(2))
    check(g, "T=table([1;2;3],'VariableNames',{'A'}); y=T(T.A>1,:).A;",
          col(2, 3))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); y=T(:,end).B;",
          col(3, 4))
    check(g, "T=table([1;2]); y=T([2 2],:).Var1;", col(2, 2))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "y=T(:,[true false]).A;", col(1, 2))
    check_error(g, "T=table([1;2]); y=T{5,1};")
    check_error(g, "T=table([1;2]); y=T.Nope;")
    check(g, "T=table([1;2;3],'VariableNames',{'A'}); T.B=5; y=T.B;",
          col(5, 5, 5))
    check(g, "T=table([1;2],'VariableNames',{'A'}); T.B=[5;6]; y=T.B;",
          col(5, 6))
    check(g, "T=table([1;2;3],'VariableNames',{'A'}); T(2,:)=[]; y=T.A;",
          col(1, 3))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); T.B=[]; "
             "y=width(T);", num(1))
    check(g, "T=table([1;2;3],'VariableNames',{'A'}); "
             "T(5,:)=table(9,'VariableNames',{'A'}); y=T.A;",
          col(1, 2, 3, NAN, 9))
    check(g, "T=table([1;2]); U=T; U.Var1(1)=9; y=T.Var1;", col(1, 2))
    check_error(g, "T=table([1;2],'VariableNames',{'A'}); T.A=[1;2;3];")
    # sortrows
    check(g, "T=table([2;1],[9;8],'VariableNames',{'A','B'}); "
             "[S,i]=sortrows(T,'A','descend'); y=[S.A i];",
          ("arr", "f", [[2.0, 1.0], [1.0, 2.0]]))
    check(g, "T=table([1;1;2],[3;1;2]); S=sortrows(T); y=[S.Var1 S.Var2];",
          ("arr", "f", [[1.0, 1.0], [1.0, 3.0], [2.0, 2.0]]))
    check(g, "T=table([NaN;1;2]); y=sortrows(T).Var1;", col(1, 2, NAN))
    check(g, "T=table([NaN;1;2]); y=sortrows(T,1,'descend').Var1;",
          col(NAN, 2, 1))
    check(g, "T=table([NaN;1;2]); "
             "y=sortrows(T,1,'MissingPlacement','first').Var1;",
          col(NAN, 1, 2))
    check(g, "T=table([1;1;1],[3;1;2],'VariableNames',{'A','B'}); "
             "y=sortrows(T,'A').B;", col(3, 1, 2))  # stable
    check(g, "T=table({'b';'a'},[2;1],'VariableNames',{'S','V'}); "
             "y=sortrows(T,'S').V;", col(1, 2))
    check(g, "T=table([\"b\";\"a\"],[2;1],'VariableNames',{'S','V'}); "
             "y=sortrows(T,'S').V;", col(1, 2))
    check(g, "T=table(categorical({'b';'a'}),[2;1],"
             "'VariableNames',{'C','V'}); y=sortrows(T,'C').V;", col(1, 2))
    check(g, "T=table([true;false],[2;1],'VariableNames',{'L','V'}); "
             "y=sortrows(T,'L').V;", col(1, 2))
    check(g, "T=table(datetime(2024,1,[2;1]),[20;10],"
             "'VariableNames',{'D','V'}); y=sortrows(T,'D').V;", col(10, 20))
    check(g, "T=table([2;1],'RowNames',{'b','a'}); "
             "y=sortrows(T).Properties.RowNames;", cellcol("a", "b"))
    # concat / set ops
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "U=table([5;6],[7;8],'VariableNames',{'B','A'}); V=[T;U]; "
             "y=[V.A V.B];",
          ("arr", "f", [[1., 3.], [2., 4.], [7., 5.], [8., 6.]]))
    check(g, "T=table([1;2],'VariableNames',{'A'}); "
             "U=table([3;4],'VariableNames',{'B'}); V=[T U]; y=[V.A V.B];",
          ("arr", "f", [[1., 3.], [2., 4.]]))
    check_error(g, "T=table([1;2]); U=[T T];")  # unique names required
    check_error(g, "T=table([1;2]); U=table([3;4],'VariableNames',{'Z'});"
                   " V=[T;U];")
    check(g, "T=table([1;2;2],[3;4;4]); y=height(unique(T));", num(2))
    check(g, "T=table([2;1;2],[5;6;5]); y=unique(T,'stable').Var1;",
          col(2, 1))
    check(g, "T=table([NaN;NaN;1]); y=height(unique(T));", num(3))
    check(g, "T=table([1;2;3]); U=table([2;4]); y=ismember(T,U);",
          ("arr", "b", [[False], [True], [False]]))
    check(g, "T=table([1;2;3]); U=table([2;4]); y=setdiff(T,U).Var1;",
          col(1, 3))
    check(g, "T=table([1;2;3]); U=table([2;4]); y=intersect(T,U).Var1;",
          col(2))
    check(g, "T=table([1;2]); U=table([2;3]); y=union(T,U).Var1;",
          col(1, 2, 3))
    # joins
    check(g, "T=table([1;2;3]); U=table([2;3;4]); "
             "y=innerjoin(T,U).Var1;", col(2, 3))
    check(g, "T=table([1;1;2],[10;11;20],'VariableNames',{'K','A'}); "
             "U=table([1;1],[100;101],'VariableNames',{'K','B'}); "
             "y=height(innerjoin(T,U,'Keys','K'));", num(4))
    check(g, "T=table([1;2;3],[10;20;30],'VariableNames',{'K','A'}); "
             "U=table([2;3;4],[200;300;400],'VariableNames',{'K','B'}); "
             "V=outerjoin(T,U,'Keys','K','MergeKeys',true); "
             "y=[V.K V.A V.B];",
          ("arr", "f", [[1., 10., "NaN"], [2., 20., 200.],
                        [3., 30., 300.], [4., "NaN", 400.]]))
    check(g, "T=table([1;2],[10;20],'VariableNames',{'K','A'}); "
             "U=table([2;3],[200;300],'VariableNames',{'K','B'}); "
             "y=outerjoin(T,U,'Keys','K').Properties.VariableNames;",
          cellrow("K_Tleft", "A", "K_Tright", "B"))
    check(g, "T=table([1;2],[10;20],'VariableNames',{'K','A'}); "
             "U=table([2;3],[200;300],'VariableNames',{'K','B'}); "
             "V=outerjoin(T,U,'Keys','K','Type','left','MergeKeys',true); "
             "y=[V.K V.B];", ("arr", "f", [[1., "NaN"], [2., 200.]]))
    check_error(g, "T=table([1;2],[10;20],'VariableNames',{'K','A'}); "
                   "U=table([1;1],[100;200],'VariableNames',{'K','B'}); "
                   "V=join(T,U,'Keys','K');")  # right keys unique
    check_error(g, "T=table([1;2],[10;20],'VariableNames',{'K','A'}); "
                   "U=table([2;3],[200;300],'VariableNames',{'K','B'}); "
                   "V=join(T,U,'Keys','K');")  # right covers left
    check(g, "T=table([1;2],[10;20],'VariableNames',{'K','A'}); "
             "U=table([1;2],[100;200],'VariableNames',{'J','B'}); "
             "y=join(T,U,'LeftKeys','K','RightKeys','J').B;", col(100, 200))
    check(g, "T=table([1;2;3],[10;20;30],'VariableNames',{'K','A'}); "
             "U=table([3;2;1],[300;200;100],'VariableNames',{'K','B'}); "
             "[V,ib]=join(T,U,'Keys','K'); y=ib;", col(3, 2, 1))
    check(g, "T=table([1;2],[10;20],'VariableNames',{'K','A'}); "
             "U=table([2;3],[200;300],'VariableNames',{'K','B'}); "
             "[V,il,ir]=outerjoin(T,U,'Keys','K','MergeKeys',true); "
             "y=[il ir];", ("arr", "f", [[1., 0.], [2., 1.], [0., 2.]]))
    # rearrange / convert / missing
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "y=removevars(T,'B').A;", col(1, 2))
    check(g, "T=table([1;2],'VariableNames',{'A'}); "
             "y=renamevars(T,'A','Z').Z;", col(1, 2))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "y=movevars(T,'B','Before','A').Properties.VariableNames;",
          cellrow("B", "A"))
    check(g, "T=table([1 2;3 4],'VariableNames',{'A'}); "
             "y=splitvars(T,'A').Properties.VariableNames;",
          cellrow("A_1", "A_2"))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "y=mergevars(T,{'A','B'}).Properties.VariableNames;",
          cellrow("Var1"))
    check(g, "T=table([1;2],'VariableNames',{'A'}); "
             "y=addvars(T,[9;9],'Before','A','NewVariableNames','C')"
             ".Properties.VariableNames;", cellrow("C", "A"))
    check(g, "T=table([1;2],'VariableNames',{'A'}); "
             "y=class(convertvars(T,'A','string').A);", "string")
    check(g, "T=table([1;2],{'x';'y'},'VariableNames',{'A','B'}); "
             "y=class(convertvars(T,'B','categorical').B);", "categorical")
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "y=class(convertvars(T,@isnumeric,'string').A);", "string")
    check(g, "T=table([1;2],{'x';'y'},'VariableNames',{'A','B'}); "
             "y=movevars(T,vartype('cellstr'),'Before','A')"
             ".Properties.VariableNames;", cellrow("B", "A"))
    check(g, "T=table([1;NaN;3]); y=rmmissing(T).Var1;", col(1, 3))
    check(g, "T=table([1;NaN],[NaN;2],'VariableNames',{'A','B'}); "
             "y=height(rmmissing(T,'DataVariables','A'));", num(1))
    check(g, "T=table([1;NaN]); y=ismissing(T);",
          ("arr", "b", [[False], [True]]))
    check(g, "T=table([1;-999;3]); "
             "y=ismissing(standardizeMissing(T,-999).Var1);",
          ("arr", "b", [[False], [True], [False]]))
    check(g, "T=table([1;1;2],[10;20;30],'VariableNames',{'G','V'}); "
             "U=groupsummary(T,'G','mean','V'); y=[U.G U.GroupCount U.mean_V];",
          ("arr", "f", [[1., 2., 15.], [2., 1., 30.]]))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "y=stack(T,{'A','B'}).Properties.VariableNames;",
          cellrow("A_B_Indicator", "A_B"))
    check(g, "T=table([1;1;2],{'x';'y';'x'},[10;20;30],"
             "'VariableNames',{'G','S','V'}); "
             "y=unstack(T,'V','S').Properties.VariableNames;",
          cellrow("G", "x", "y"))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "y=table2array(T);", ("arr", "f", [[1., 3.], [2., 4.]]))
    check(g, "T=array2table([1 2;3 4],'VariableNames',{'X','Y'}); y=T.Y;",
          col(2, 4))
    check(g, "S=struct('A',{1,2},'B',{3,4}); y=struct2table(S).B;",
          col(3, 4))
    check(g, "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
             "S=table2struct(T); y=S(2).B;", num(4))
    # timetable green
    check(g, "TT=timetable(seconds([0;1]),[10;20]); y=height(TT);", num(2))
    check(g, "TT=timetable(seconds([0;0]),[10;20]); y=height(TT);", num(2))
    check(g, "TT=timetable(seconds([0;1]),[10;20]); y=istimetable(TT);",
          logi(True))
    check(g, "TT=timetable(seconds([0;10]),[1;2]); "
             "y=seconds(TT.Properties.RowTimes);", col(0, 10))
    check(g, "TT=timetable(seconds([0;10;20]),[0;100;200]); "
             "y=retime(TT,seconds([5;15]),'linear').Var1;", col(50, 150))
    check(g, "TT=timetable(seconds([0;10;20]),[0;100;200]); "
             "y=retime(TT,'regular','linear','TimeStep',seconds(5)).Var1;",
          col(0, 50, 100, 150, 200))
    check(g, "TT1=timetable(seconds([0;10]),[1;2],'VariableNames',{'A'});"
             " TT2=timetable(seconds([0;10]),[3;4],'VariableNames',{'B'});"
             " U=synchronize(TT1,TT2,'intersection'); y=[U.A U.B];",
          ("arr", "f", [[1., 3.], [2., 4.]]))
    check(g, "TT=timetable(seconds([0;10;20]),[1;2;3]); "
             "y=TT(timerange(seconds(5),seconds(15)),:).Var1;", col(2))
    check(g, "TT=timetable(seconds([0;10;20]),[1;2;3]); "
             "y=TT(withtol(seconds(10),seconds(1)),:).Var1;", col(2))
    check(g, "T=table(seconds([0;10]),[1;2],'VariableNames',{'Time','A'});"
             " y=istimetable(table2timetable(T));", logi(True))
    check(g, "TT=timetable(seconds([0;10]),[1;2]); "
             "y=timetable2table(TT).Properties.VariableNames;",
          cellrow("Time", "Var1"))
    check(g, "TT=timetable(datetime(2024,1,1)+days([0;1]),[10;20]); "
             "y=TT.Var1;", col(10, 20))
    check(g, "TT=timetable(seconds([0;10]),[1;2]); y=class(tail(TT,1));",
          "timetable")

    # ---- defect classes
    # D01 vartype subscript / removevars selector broken
    check("D01", "T=table([1;2],{'x';'y'},'VariableNames',{'A','B'}); "
                 "y=T(:,vartype('numeric')).Properties.VariableNames;",
          cellrow("A"))
    check("D01", "T=table([1;2],{'x';'y'},'VariableNames',{'A','B'}); "
                 "y=width(T(:,vartype('cellstr')));", num(1))
    check("D01", "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
                 "y=width(removevars(T,vartype('numeric')));", num(0))
    # D02 Size/VariableTypes preallocation constructor
    check("D02", "T=table('Size',[3 2],'VariableTypes',{'double','string'},"
                 "'VariableNames',{'A','B'}); y=[height(T) width(T)];",
          row(3, 2))
    check("D02", "T=table('Size',[2 1],'VariableTypes',{'double'}); "
                 "y=T.Var1;", col(NAN, NAN))
    check("D02", "TT=timetable('Size',[2 1],'VariableTypes',{'double'},"
                 "'RowTimes',seconds([0;10])); y=height(TT);", num(2))
    # D03 unsorted timetable row times rejected (docs: need not be sorted)
    check("D03", "TT=timetable(seconds([1;0]),[20;10]); y=TT.Var1;",
          col(20, 10))
    check("D03", "TT=timetable(seconds([10;0;20]),[2;1;3]); "
                 "y=sortrows(TT).Var1;", col(1, 2, 3))
    # D04 sortrows by row names
    check("D04", "T=table([2;1],'RowNames',{'b','a'}); "
                 "y=sortrows(T,'RowNames').Var1;", col(1, 2))
    check("D04", "T=table([2;1],'RowNames',{'b','a'}); "
                 "y=sortrows(T,'RowNames','descend').Var1;", col(2, 1))
    # D05 fillmissing on table/timetable
    check("D05", "T=table([1;NaN;3]); y=fillmissing(T,'previous').Var1;",
          col(1, 1, 3))
    check("D05", "T=table([1;NaN],[3;4],'VariableNames',{'A','B'}); "
                 "y=fillmissing(T,'constant',0).A;", col(1, 0))
    check("D05", "TT=timetable(seconds([0;10;20]),[1;NaN;3]); "
                 "y=fillmissing(TT,'linear').Var1;", col(1, 2, 3))
    # D06 retime aggregation methods
    check("D06", "TT=timetable(datetime(2024,1,1,0,0,0)+minutes([0;30;60]),"
                 "[10;20;30]); y=retime(TT,'hourly','mean').Var1;",
          col(15, 30))
    check("D06", "TT=timetable(datetime(2024,1,1)+hours([0;1;2]),"
                 "[10;20;30]); y=retime(TT,'daily','sum').Var1;", col(60))
    # D07 isregular(timetable)
    check("D07", "TT=timetable(seconds([0;10;20]),[1;2;3]); "
                 "y=isregular(TT);", logi(True))
    check("D07", "TT=timetable(seconds([0;10;25]),[1;2;3]); "
                 "y=isregular(TT);", logi(False))
    # D08 joins keyed by row names
    check("D08", "T=table([1;2],'RowNames',{'a','b'}); "
                 "U=table([3;4;5],'RowNames',{'b','a','c'}); "
                 "V=join(T,U); y=[V.Var1 V.Var2];",
          ("arr", "f", [[1., 4.], [2., 3.]]))
    check("D08", "T=table([1;2],'RowNames',{'a','b'}); "
                 "U=table([3;4],'RowNames',{'b','c'}); "
                 "V=innerjoin(T,U); y=[V.Var1 V.Var2];",
          ("arr", "f", [[2., 3.]]))
    check("D08", "T=table([1;2],'RowNames',{'a','b'}); "
                 "U=table([3;4],'RowNames',{'b','c'}); "
                 "y=height(outerjoin(T,U));", num(3))
    # D09 T.Variables contents access
    check("D09", "T=table([1;2],[3;4]); y=T.Variables;",
          ("arr", "f", [[1., 3.], [2., 4.]]))
    check("D09", "T=table([1;2],'VariableNames',{'A'}); "
                 "T.Variables=[9;9]; y=[width(T) T.A(1)];", row(1, 9))
    # D10 issorted on table/timetable
    check("D10", "T=table([1;2;3]); y=issorted(T);", logi(True))
    check("D10", "T=table([3;1;2]); y=issorted(T);", logi(False))
    check("D10", "TT=timetable(seconds([0;10]),[1;2]); y=issorted(TT);",
          logi(True))
    # D11 nested table variable / addvars with table
    check("D11", "U=table([1;2],'VariableNames',{'A'}); "
                 "T=table(U,[3;4],'VariableNames',{'N','B'}); y=height(T);",
          num(2))
    check("D11", "T=table([1;2],[3;4],'VariableNames',{'A','B'}); "
                 "y=addvars(T,table([9;9],'VariableNames',{'C'})).C;",
          col(9, 9))
    # D12 horzcat row-name matching
    check("D12", "T=table([1;2],'VariableNames',{'A'},'RowNames',{'a','b'});"
                 " U=table([3;4],'VariableNames',{'B'},'RowNames',{'b','a'});"
                 " y=[T U].B;", col(4, 3))
    check_error("D12", "T=table([1;2],'VariableNames',{'A'},"
                       "'RowNames',{'a','b'}); "
                       "U=table([3;4],'VariableNames',{'B'},"
                       "'RowNames',{'c','d'}); V=[T U];")
    # D13 vertcat duplicate row names
    check_error("D13", "T=table([1;2],'RowNames',{'a','b'}); "
                       "U=table([3;4],'RowNames',{'b','c'}); V=[T;U];")
    # D14 timetable row-time subscript
    check("D14", "TT=timetable(seconds([0;10;20]),[1;2;3]); "
                 "y=TT(seconds(10),:).Var1;", col(2))
    check("D14", "TT=timetable(datetime(2024,1,[1;2;3]),[1;2;3]); "
                 "y=TT(datetime(2024,1,2),:).Var1;", col(2))
    # D15 isequal/isequaln on tables
    check("D15", "T=table([1;2],'VariableNames',{'A'}); "
                 "U=table([1;2],'VariableNames',{'A'}); y=isequal(T,U);",
          logi(True))
    check("D15", "T=table([1;NaN],'VariableNames',{'A'}); "
                 "U=table([1;NaN],'VariableNames',{'A'}); y=isequaln(T,U);",
          logi(True))
    # D16 zero-variable subtable keeps height
    check("D16", "T=table([1;2],[3;4]); y=size(T(:,[]));", row(2, 0))
    check("D16", "T=table([1;2],'VariableNames',{'A'}); "
                 "y=size(removevars(T,'A'));", row(2, 0))
    # D17 istabular
    check("D17", "T=table([1;2]); y=istabular(T);", logi(True))
    check("D17", "TT=timetable(seconds([0;10]),[1;2]); y=istabular(TT);",
          logi(True))
    # D18 synchronize regular
    check("D18", "TT=timetable(seconds([0;10]),[0;100]); "
                 "y=synchronize(TT,TT,'regular','TimeStep',seconds(5),"
                 "'linear').Var1;", col(0, 50, 100))
    # D20 join with 0x0 ([]) key variable; zeros(0,1) form works
    check("D20", "L=table([],[],'VariableNames',{'K','A'}); "
                 "R=table([1;2],[10;20],'VariableNames',{'K','B'}); "
                 "y=height(innerjoin(L,R,'Keys','K'));", num(0))
    check("D20", "L=table([],[],'VariableNames',{'K','A'}); "
                 "R=table([1;2],[10;20],'VariableNames',{'K','B'}); "
                 "y=height(outerjoin(L,R,'Keys','K','MergeKeys',true));",
          num(2))
    # D19 unstack missing combination fill
    check("D19", "T=table([1;1;2],{'x';'y';'x'},[10;20;30],"
                 "'VariableNames',{'G','S','V'}); U=unstack(T,'V','S'); "
                 "y=[U.G U.x U.y];",
          ("arr", "f", [[1., 10., 20.], [2., 30., "NaN"]]))


# ------------------------------------------------------- random models
def lit_col(xs):
    return "[" + ";".join("NaN" if isinstance(x, float) and math.isnan(x)
                           else repr(x) for x in xs) + "]"


def rand_sortrows(rng):
    global CASES
    n = rng.randint(0, 14)
    a = [rng.choice([0, 1, 2, 3, NAN]) for _ in range(n)]
    b = [rng.choice([0, 1, 2]) for _ in range(n)]
    da, db = rng.choice(["ascend", "descend"]), rng.choice(
        ["ascend", "descend"])
    src = (f"T=table({lit_col(a)},{lit_col(b)},(1:{n})',"
           f"'VariableNames',{{'A','B','P'}}); "
           f"S=sortrows(T,{{'A','B'}},{{'{da}','{db}'}}); y=S.P;")
    CASES += max(n, 1)
    def key(i):
        if isinstance(a[i], float):  # NaN: last ascend, first descend
            ka = (1, 0) if da == "ascend" else (0, 0)
        elif da == "ascend":
            ka = (0, a[i])
        else:
            ka = (1, -a[i])
        kb = (0, b[i]) if db == "ascend" else (0, -b[i])
        return (ka, kb)
    want = col(*[i + 1 for i in sorted(range(n), key=key)]) if n \
        else ("arr", "f", [])
    try:
        got = norm(run(src)["y"])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-SORT", src, f"{type(e).__name__}: {e}",
                           want))
        return
    if got != want:
        MISMATCHES.append(("RAND-SORT", src, got, want))


def rand_index(rng):
    global CASES
    n = rng.randint(1, 15)
    vals = [rng.randint(-50, 50) for _ in range(n)]
    k = rng.randint(0, n + 3)
    rows = [rng.randint(1, n) for _ in range(rng.randint(0, 6))]
    src = (f"T=table({lit_col(vals)},'VariableNames',{{'A'}}); "
           f"y=[head(T,{k}).A; tail(T,{k}).A];")
    CASES += 2 * min(k, n) + 1
    want = col(*(vals[:k] + vals[n - k:] if k else [])) \
        if (k and n) else ("arr", "f", [])
    if k > n:
        want = col(*(vals + vals))
    try:
        got = norm(run(src)["y"])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-IDX", src, f"{type(e).__name__}: {e}",
                           want))
        return
    if got != want:
        MISMATCHES.append(("RAND-IDX", src, got, want))
    if rows:
        src2 = (f"T=table({lit_col(vals)},'VariableNames',{{'A'}}); "
                f"y=T([{ ' '.join(map(str, rows))}],:).A;")
        CASES += len(rows)
        want2 = col(*[vals[r - 1] for r in rows])
        try:
            got2 = norm(run(src2)["y"])
        except Exception as e:  # noqa: BLE001
            MISMATCHES.append(("RAND-IDX", src2,
                               f"{type(e).__name__}: {e}", want2))
            return
        if got2 != want2:
            MISMATCHES.append(("RAND-IDX", src2, got2, want2))


def rand_join(rng):
    global CASES
    nl, nr = rng.randint(0, 8), rng.randint(0, 8)
    lk = [rng.randint(0, 4) for _ in range(nl)]
    rk = [rng.randint(0, 4) for _ in range(nr)]
    la = [100 + i for i in range(nl)]
    rb = [200 + i for i in range(nr)]
    def lc(xs):
        return lit_col(xs) if xs else "zeros(0,1)"
    base = (f"L=table({lc(lk)},{lc(la)},"
            f"'VariableNames',{{'K','A'}}); "
            f"R=table({lc(rk)},{lc(rb)},"
            f"'VariableNames',{{'K','B'}}); ")
    # innerjoin: multiset of (K,A,B)
    CASES += max(nl * nr, 1)
    want = Counter((lk[i], la[i], rb[j]) for i in range(nl)
                   for j in range(nr) if lk[i] == rk[j])
    try:
        env = run(base + "V=innerjoin(L,R,'Keys','K'); "
                         "y=[V.K V.A V.B];")
        got = Counter(tuple(r) for r in norm(env["y"])[2]) \
            if norm(env["y"])[2] else Counter()
        got = Counter({(int(k[0]), int(k[1]), int(k[2])): c
                       for k, c in got.items()})
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-JOIN", base, f"{type(e).__name__}: {e}",
                           dict(want)))
        got = None
    if got is not None and got != want:
        MISMATCHES.append(("RAND-JOIN", base, dict(got), dict(want)))
    # outerjoin mergekeys: multiset with NaN fills
    CASES += max(nl + nr, 1)
    want2 = Counter()
    for i in range(nl):
        ms = [j for j in range(nr) if rk[j] == lk[i]]
        if ms:
            for j in ms:
                want2[(lk[i], la[i], rb[j])] += 1
        else:
            want2[(lk[i], la[i], "NaN")] += 1
    for j in range(nr):
        if rk[j] not in lk:
            want2[(rk[j], "NaN", rb[j])] += 1
    try:
        env = run(base + "V=outerjoin(L,R,'Keys','K','MergeKeys',true); "
                         "y=[V.K V.A V.B];")
        rows = norm(env["y"])[2]
        got2 = Counter(tuple(int(x) if x != "NaN" else x for x in r)
                       for r in rows)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-JOIN", base, f"{type(e).__name__}: {e}",
                           dict(want2)))
        return
    if got2 != want2:
        MISMATCHES.append(("RAND-JOIN", base, dict(got2), dict(want2)))


def rand_setops(rng):
    global CASES
    n = rng.randint(0, 12)
    vals = [(rng.randint(0, 3), rng.randint(0, 2)) for _ in range(n)]
    src = (f"T=table({lit_col([v[0] for v in vals])},"
           f"{lit_col([v[1] for v in vals])}); U=unique(T); "
           f"y=[U.Var1 U.Var2];")
    CASES += max(n, 1)
    want = ("arr", "f", [[float(a), float(b)]
                         for a, b in sorted(set(vals))])
    try:
        got = norm(run(src)["y"])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-SET", src, f"{type(e).__name__}: {e}",
                           want))
        return
    if got != want:
        MISMATCHES.append(("RAND-SET", src, got, want))


def rand_timetable(rng):
    global CASES
    n = rng.randint(2, 9)
    times = sorted(rng.sample(range(0, 100, 5), n))
    vals = [rng.randint(-50, 50) for _ in range(n)]
    qs = sorted(rng.sample(range(times[0], times[-1] + 1), 4))
    src = (f"TT=timetable(seconds({lit_col(times)}),{lit_col(vals)}); "
           f"y=retime(TT,seconds({lit_col(qs)}),'linear').Var1;")
    CASES += len(qs)
    def interp(q):
        for i in range(n - 1):
            if times[i] <= q <= times[i + 1]:
                f = (q - times[i]) / (times[i + 1] - times[i])
                return vals[i] + f * (vals[i + 1] - vals[i])
        return float(vals[-1])
    want = col(*[interp(q) for q in qs])
    try:
        got = norm(run(src)["y"])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append(("RAND-TT", src, f"{type(e).__name__}: {e}",
                           want))
        return
    ok = len(got[2]) == len(want[2]) and all(
        abs(gr[0] - wr[0]) < 1e-9 for gr, wr in zip(got[2], want[2]))
    if not ok:
        MISMATCHES.append(("RAND-TT", src, got, want))


def main():
    probes()
    rng = random.Random(SEED)
    for _ in range(220):
        rand_sortrows(rng)
    for _ in range(160):
        rand_index(rng)
    for _ in range(160):
        rand_join(rng)
    for _ in range(120):
        rand_setops(rng)
    for _ in range(120):
        rand_timetable(rng)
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
