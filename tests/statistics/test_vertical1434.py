#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1434 guard: Statistics vertical depth, chi2gof.

Probe before this step: chi2gof(1:15,'NBins',5) gave O=[6 3 2 4],
E=[6 3 3 3], chi2stat=0.667, df=1 -- pooling stopped as soon as
df would fall below 1, leaving the right tail bin at E=3 < EMin=5
unpooled (documented: tail bins pool until each extreme bin is at
least EMin; df<1 then gives p=NaN).  Also: default NBins was
max(5,min(10,n//5)) (documented/Octave default 10), cell-CDF
NParams default was 0 (documented: number of parameters in the
cell), probability-distribution-object CDF was rejected, Ctrs
edges were [-inf ... inf] (documented example: extrapolated
finite outer edges), Frequency required Ctrs (documented: same
length as x, usable with Edges/NBins), NBins/Edges/Ctrs and
CDF/Expected conflicts were silently resolved, and NBins/NParams/
EMin accepted non-integers (NBins<3 rejected).

Oracles are independent of the implementation path: hand binning
with scipy.stats norm ppf/cdf and chi2 sf in this guard, the
documented MathWorks Poisson Ctrs/Frequency/Expected example
values, and hand arithmetic for Expected/Frequency cases.
Fixes live in ext/statistics/ext_compat1434.py (ext_compat
override mechanism, chi2gof is a core builtin); mr.py untouched.
"""
import unittest

import numpy as np
from scipy import stats as st

import mr

CASES = [0, 0]
FAILURES = []
SECTION = ["?"]
SECTION_COUNTS = {}


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def check(name, src, expected, tol=1e-9):
    CASES[0] += 1
    SECTION_COUNTS.setdefault(SECTION[0], [0, 0])[0] += 1
    # غلام: expected ممکنه اسکالر و بردار قاطی باشه؛ تختش کن
    exp = np.concatenate(
        [np.asarray(v, dtype=float).ravel() for v in expected]) \
        if isinstance(expected, (list, tuple)) \
        else np.asarray(expected, dtype=float).ravel()
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001 - recorded as a case
        FAILURES.append(f"{SECTION[0]} {name}: ERROR {e} :: {src[:120]}")
        return
    if exp.size == got.size:
        exp = exp.reshape(got.shape)
    ok = got.shape == exp.shape and np.allclose(
        got, exp, rtol=0, atol=tol, equal_nan=True)
    if ok:
        CASES[1] += 1
        SECTION_COUNTS[SECTION[0]][1] += 1
    else:
        FAILURES.append(
            f"{SECTION[0]} {name}: got {got.ravel()} want "
            f"{exp.ravel()} :: {src[:120]}")


def check_err(name, src, needle="chi2gof"):
    CASES[0] += 1
    SECTION_COUNTS.setdefault(SECTION[0], [0, 0])[0] += 1
    try:
        run(src)
    except Exception as e:  # noqa: BLE001
        if needle in str(e):
            CASES[1] += 1
            SECTION_COUNTS[SECTION[0]][1] += 1
        else:
            FAILURES.append(
                f"{SECTION[0]} {name}: wrong error {e} :: {src[:120]}")
        return
    FAILURES.append(f"{SECTION[0]} {name}: no error :: {src[:120]}")


def fmt(x):
    return "[" + " ".join(repr(float(v)) for v in np.ravel(x)) + "]"


def oracle_equiprobable(x, nbins, mu, sd, nparams, emin=5.0):
    """Hand oracle: equiprobable normal bins, right-closed,
    both tails pooled until extreme E>=emin (smaller tail first).
    Returns (O, E, stat, df, p)."""
    x = np.asarray(x, dtype=float)
    edges = mu + sd * st.norm.ppf(np.linspace(0, 1, nbins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    idx = np.clip(np.searchsorted(edges, x, side="left") - 1,
                  0, nbins - 1)
    O = np.bincount(idx, minlength=nbins).astype(float)
    E = np.full(nbins, len(x) / nbins)
    while len(O) > 1 and emin > 0 and (E[0] < emin or E[-1] < emin):
        if E[-1] < emin and (E[0] >= emin or E[-1] < E[0]):
            O = np.r_[O[:-2], O[-2] + O[-1]]
            E = np.r_[E[:-2], E[-2] + E[-1]]
        else:
            O = np.r_[O[0] + O[1], O[2:]]
            E = np.r_[E[0] + E[1], E[2:]]
    stat = float(np.sum((O - E) ** 2 / E))
    df = len(O) - 1 - nparams
    p = float(st.chi2.sf(stat, df)) if df >= 1 else np.nan
    return O, E, stat, df, p


def main():
    # ---- S01 pooling both tails + default NBins ----------------
    SECTION[0] = "S01"
    # the probe case: both tails pool, df=0, p=NaN
    check("probe NBins5 pooled both tails",
          "[h,p,s]=chi2gof(1:15,'NBins',5);"
          "y=[h p s.chi2stat s.df s.O s.E];",
          [0, np.nan, 0.0, 0.0, 6, 3, 6, 6, 3, 6])
    check("probe edges after pooling",
          "[h,p,s]=chi2gof(1:15,'NBins',5);y=s.edges(2:3);",
          [8 + np.std(np.arange(1, 16), ddof=1)
           * st.norm.ppf([0.4, 0.6])], tol=1e-9)
    # default NBins=10 (n=30: E=3/bin, tails pool once each)
    x30 = np.arange(1, 31, dtype=float)
    O, E, stat, df, p = oracle_equiprobable(
        x30, 10, x30.mean(), x30.std(ddof=1), 2)
    check("default NBins 10 n=30",
          "[h,p,s]=chi2gof(1:30);y=[p s.chi2stat s.df numel(s.O)];",
          [p, stat, df, len(O)])
    check("default NBins 10 O/E n=30",
          "[h,p,s]=chi2gof(1:30);y=[s.O s.E];", [O, E])
    # n=100 default unchanged from core (10 bins, no pooling)
    x100 = np.arange(1, 101, dtype=float)
    O, E, stat, df, p = oracle_equiprobable(
        x100, 10, x100.mean(), x100.std(ddof=1), 2)
    check("default n=100",
          "[h,p,s]=chi2gof(1:100);y=[h p s.chi2stat s.df];",
          [0, p, stat, df])
    # asymmetric tails: Expected [3 4 5 5 3] pools to 3 bins
    check("pool explicit Expected both tails",
          "x=[1 1 2 2 2 3 3 3 3 4 4 5 5 6 2 3 4 3 2 4]';"
          "[h,p,s]=chi2gof(x,'Edges',[0 1.5 2.5 3.5 4.5 7],"
          "'Expected',[3 4 5 5 3]);y=[h p s.chi2stat s.df s.O s.E];",
          [0, np.exp(-0.325 / 2), 0.325, 2, 7, 6, 7, 7, 5, 8])
    # EMin larger pools further; EMin=0 never pools
    check("EMin 0 no pooling",
          "[h,p,s]=chi2gof(1:15,'NBins',5,'EMin',0);"
          "y=[p s.chi2stat s.df numel(s.O)];",
          [st.chi2.sf(4 / 3, 2), 4 / 3, 2, 5])
    check("EMin 7 pools to one bin",
          "[h,p,s]=chi2gof(1:15,'NBins',5,'EMin',7);"
          "y=[p s.chi2stat s.df numel(s.O) s.O s.E];",
          [np.nan, 0.0, -2.0, 1, 15, 15])
    # NBins 1 and 2 are positive integers: df<=0, p=NaN
    check("NBins 2",
          "[h,p,s]=chi2gof(1:20,'NBins',2,'EMin',0);"
          "y=[h p s.df numel(s.O)];", [0, np.nan, -1, 2])
    check("NBins 1",
          "[h,p,s]=chi2gof(1:20,'NBins',1);y=[h p s.df s.O s.E];",
          [0, np.nan, -2, 20, 20])

    # ---- S02 CDF forms + NParams defaults ----------------------
    SECTION[0] = "S02"
    # cell CDF: NParams defaults to #params in cell (2)
    O, E, stat, df, p = oracle_equiprobable(x100, 10, 50, 29, 2)
    check("CDF cell NParams default 2",
          "[h,p,s]=chi2gof(1:100,'CDF',{@normcdf,50,29});"
          "y=[h p s.chi2stat s.df];", [0, p, stat, df])
    # handle CDF: NParams default 0
    O, E, stat, df, p = oracle_equiprobable(x100, 10, 50.5,
                                            x100.std(ddof=1), 0)
    check("CDF handle NParams default 0",
          "[h,p,s]=chi2gof(1:100,'CDF',@(t)normcdf(t,mean(1:100),"
          "std(1:100)));y=[p s.chi2stat s.df];", [p, stat, df])
    # one-parameter cell
    check("CDF cell one param df",
          "[h,p,s]=chi2gof(1:100,'CDF',{@normcdf,50},'NBins',5,"
          "'EMin',0);y=s.df;", [3])
    # explicit NParams overrides cell default
    check("NParams explicit override",
          "[h,p,s]=chi2gof(1:100,'CDF',{@normcdf,50,29},"
          "'NParams',0);y=s.df;", [9])
    check("NParams explicit fitted",
          "[h,p,s]=chi2gof(1:100,'NParams',0);y=s.df;", [9])
    # pd object from makedist: 0 estimated; fitdist: NumParameters
    O, E, stat, df, p = oracle_equiprobable(x100, 10, 50, 29, 0)
    check("CDF makedist object",
          "pd=makedist('Normal','mu',50,'sigma',29);"
          "[h,p,s]=chi2gof(1:100,'CDF',pd);y=[p s.chi2stat s.df];",
          [p, stat, df])
    O, E, stat, df, p = oracle_equiprobable(
        x100, 10, x100.mean(), x100.std(ddof=1), 2)
    check("CDF fitdist object",
          "pd=fitdist((1:100)','Normal');"
          "[h,p,s]=chi2gof(1:100,'CDF',pd);y=[p s.chi2stat s.df];",
          [p, stat, df])
    # CDF with Edges: E from CDF at edges, cell NParams=2
    edges = np.array([-np.inf, 25, 50, 75, np.inf])
    E = 100 * np.diff(st.norm.cdf(edges, 50, 29))
    O = np.array([25.0, 25, 25, 25])
    stat = float(np.sum((O - E) ** 2 / E))
    check("CDF cell with Edges",
          "[h,p,s]=chi2gof(1:100,'Edges',[-inf 25 50 75 inf],"
          "'CDF',{@normcdf,50,29});y=[p s.chi2stat s.df s.E];",
          [st.chi2.sf(stat, 1), stat, 1, E])
    # Alpha flips h only
    check("Alpha",
          "[h,p]=chi2gof(1:100,'Alpha',0.9);y=[h p];",
          [1, oracle_equiprobable(x100, 10, x100.mean(),
                                  x100.std(ddof=1), 2)[4]])

    # ---- S03 Edges/Ctrs/Expected/Frequency ---------------------
    SECTION[0] = "S03"
    # documented MathWorks Poisson example (values from the doc)
    exp_counts = 50 * st.poisson.pmf(np.arange(6), 1.96)
    # doc lambdaHat = sum(bins.*obs)/n = 98/50 = 1.96
    check("doc Poisson Ctrs/Frequency/Expected",
          "bins=0:5;obs=[6 16 10 12 4 2];n=sum(obs);"
          "ec=n*poisspdf(bins,sum(bins.*obs)/n);"
          "[h,p,s]=chi2gof(bins,'Ctrs',bins,'Frequency',obs,"
          "'Expected',ec,'NParams',1);"
          "y=[h p s.chi2stat s.df s.edges s.O s.E];",
          [0, 0.4654, 2.5550, 3,
           -0.5, 0.5, 1.5, 2.5, 3.5, 5.5,
           6, 16, 10, 12, 6,
           exp_counts[0], exp_counts[1], exp_counts[2],
           exp_counts[3], exp_counts[4] + exp_counts[5]],
          tol=5e-4)
    # Ctrs finite extrapolated outer edges, no pooling
    check("Ctrs edges finite",
          "[h,p,s]=chi2gof(1:10,'Ctrs',[2 5 8],'EMin',0);y=s.edges;",
          [0.5, 3.5, 6.5, 9.5])
    # Frequency with Edges (no Ctrs), weighted counts
    check("Frequency with Edges",
          "[h,p,s]=chi2gof([1 2 3 4],'Edges',[0 2.5 5],"
          "'Frequency',[10 0 0 10],'Expected',[10 10],'EMin',0);"
          "y=[h p s.chi2stat s.df s.O];", [0, 1, 0, 1, 10, 10])
    # Frequency with NBins, fitted normal weighted
    check("Frequency NBins sum",
          "[h,p,s]=chi2gof([1 2 3 4 5 6 7 8 9 10],'NBins',5,"
          "'Frequency',[1 1 1 1 1 1 1 1 1 91],'EMin',0);"
          "y=[sum(s.O) sum(s.E) s.df];", [100, 100, 2])
    # Expected used as given, zero bin with O=0 contributes 0
    check("Expected zero bin O=0",
          "[h,p,s]=chi2gof(51:100,'Edges',[-inf 50 inf],"
          "'Expected',[0 50],'EMin',0);y=[h p s.chi2stat s.df];",
          [0, 1, 0, 1])
    check("Expected zero bin O>0",
          "[h,p,s]=chi2gof(1:100,'Edges',[-inf 50 inf],"
          "'Expected',[0 100],'EMin',0);y=[h p s.chi2stat];",
          [1, 0, np.inf])
    # Expected with NBins (length = NBins)
    check("Expected with NBins",
          "[h,p,s]=chi2gof(1:100,'NBins',4,'Expected',"
          "[25 25 25 25],'EMin',0);y=[s.df s.E];",
          [3, 25, 25, 25, 25])
    # small sample, no invented minimum
    check("small n Expected",
          "[h,p,s]=chi2gof([1 2 3],'Edges',[0 1.5 2.5 4],"
          "'Expected',[1 1 1],'EMin',0);y=[h p s.chi2stat s.df];",
          [0, 1, 0, 2])
    # NaN ignored
    check("NaN ignored",
          "[h,p,s]=chi2gof([1:50 NaN],'NBins',5,'EMin',0);"
          "y=[sum(s.O) s.df];", [50, 2])

    # ---- S04 errors --------------------------------------------
    SECTION[0] = "S04"
    check_err("NBins+Edges conflict",
              "y=chi2gof(1:20,'NBins',5,'Edges',[-inf 5 10 15 inf]);")
    check_err("NBins+Ctrs conflict",
              "y=chi2gof(1:20,'NBins',5,'Ctrs',[5 10 15]);")
    check_err("Edges+Ctrs conflict",
              "y=chi2gof(1:20,'Edges',[-inf 10 inf],'Ctrs',[5 15]);")
    check_err("CDF+Expected conflict",
              "y=chi2gof(1:20,'Edges',[-inf 10 inf],'CDF',@normcdf,"
              "'Expected',[10 10]);")
    check_err("NBins zero", "y=chi2gof(1:20,'NBins',0);")
    check_err("NBins fractional", "y=chi2gof(1:20,'NBins',5.5);")
    check_err("NParams negative", "y=chi2gof(1:20,'NParams',-1);")
    check_err("NParams fractional", "y=chi2gof(1:20,'NParams',1.5);")
    check_err("EMin negative", "y=chi2gof(1:20,'EMin',-1);")
    check_err("EMin fractional", "y=chi2gof(1:20,'EMin',2.5);")
    check_err("Alpha 0", "y=chi2gof(1:20,'Alpha',0);")
    check_err("Alpha 1", "y=chi2gof(1:20,'Alpha',1);")
    check_err("Frequency length",
              "y=chi2gof(1:10,'Frequency',[1 1 1]);")
    check_err("Frequency negative",
              "y=chi2gof(1:4,'Frequency',[1 -1 1 1]);")
    check_err("Expected negative",
              "y=chi2gof(1:20,'Edges',[-inf 10 inf],"
              "'Expected',[-1 21]);")
    check_err("Expected length",
              "y=chi2gof(1:20,'Edges',[-inf 10 inf],"
              "'Expected',[10 5 5]);")
    check_err("matrix x", "y=chi2gof([1 2;3 4;5 6;7 8;9 10]);")
    check_err("constant fitted", "y=chi2gof(5*ones(1,20));")
    check_err("CDF bad type", "y=chi2gof(1:20,'CDF',3);")
    check_err("unknown option", "y=chi2gof(1:20,'Bogus',1);")
    check_err("duplicate option",
              "y=chi2gof(1:20,'NBins',5,'NBins',6);")

    # ---- S05 regression ----------------------------------------
    SECTION[0] = "S05"
    obs = [0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95]
    check("uniform edges CDF handle",
          f"[h,p,s]=chi2gof({fmt(obs)},'cdf',@(x)unifcdf(x,0,1),"
          "'edges',0:0.2:1,'Emin',0);y=[h p s.chi2stat s.df];",
          [0, 1, 0, 4])
    check("skewed uniform",
          "[h,p,s]=chi2gof([0.01 0.02 0.03 0.04 0.05 0.06 0.07 "
          "0.08 0.09 0.1],'cdf',@(x)unifcdf(x,0,1),'edges',0:0.2:1,"
          "'Emin',0);y=[h p s.chi2stat s.df];",
          [1, st.chi2.sf(40, 4), 40, 4])
    check("exist", "y=exist('chi2gof');", [5])
    check("case-insensitive options",
          "[h,p,s]=chi2gof(1:100,'nbins',10,'emin',0);y=s.df;", [7])

    for sec in sorted(SECTION_COUNTS):
        tot, ok = SECTION_COUNTS[sec]
        print(f"{sec}: {ok}/{tot}")
    print(f"TOTAL: {CASES[1]}/{CASES[0]}")
    for f in FAILURES:
        print("FAIL", f)
    return 0 if CASES[1] == CASES[0] else 1


class TestVertical1434(unittest.TestCase):
    def test_all(self):
        self.assertEqual(main(), 0)


if __name__ == "__main__":
    raise SystemExit(main())
