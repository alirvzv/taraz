#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1184 (Lane 1, compat): multcompare on kruskalwallis and
friedman stats, the 'hsd' CType and the 'Display' option --
defect class D15 of fuzz1178 (notes/fuzz/fuzz1178-fa.md), the
heaviest class at 42 of 136 mismatches. Before this step
multcompare(st) on either rank-test stats struct, CType 'hsd'
and 'Display','off' all died with an option/stats error.

Oracle: closed-form Dunn (Kruskal-Wallis, tie-corrected) and
Nemenyi-scale (Friedman) standard errors computed here from
the raw data, with SciPy studentized-range / normal / chi-square
critical values and p-values at df = Inf; the anova 'hsd' form
must equal 'tukey-kramer' bit for bit. Names and stats fields
(source, sumt) are the documented MathWorks forms (doc-assumed,
no live MATLAB on this machine, as fuzz1178 recorded).
Negative pins: bad Display/CType/Alpha, unknown and duplicated
options, and a meanranks struct whose sumt contradicts its
sample size are EvalError.
"""
import numpy as np
from scipy import stats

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


def mat(m):
    return "[" + ";".join(" ".join("%.17g" % v for v in row)
                          for row in np.asarray(m, float)) + "]"


def oracle_c(means, ses, alpha, ctype):
    """Pairwise c matrix from estimates and per-estimate SEs at
    df = Inf, by the documented critical-value definitions."""
    k = len(means)
    pairs = [(i, j) for i in range(k) for j in range(i + 1, k)]
    n_pairs = len(pairs)
    if ctype in ("tukey-kramer", "hsd"):
        crit = stats.studentized_range.ppf(
            1 - alpha, k, np.inf) / np.sqrt(2)
    elif ctype == "bonferroni":
        crit = stats.norm.ppf(1 - alpha / (2 * n_pairs))
    elif ctype == "dunn-sidak":
        crit = stats.norm.ppf(
            1 - (1 - (1 - alpha) ** (1 / n_pairs)) / 2)
    elif ctype == "lsd":
        crit = stats.norm.ppf(1 - alpha / 2)
    else:  # scheffe
        crit = np.sqrt(stats.chi2.ppf(1 - alpha, k - 1))
    rows = []
    for i, j in pairs:
        diff = means[i] - means[j]
        se = np.hypot(ses[i], ses[j])
        if ctype in ("tukey-kramer", "hsd"):
            p = 1 - stats.studentized_range.cdf(
                np.sqrt(2) * abs(diff) / se, k, np.inf)
        elif ctype == "scheffe":
            p = stats.chi2.sf((diff / se) ** 2, k - 1)
        else:
            p_raw = 2 * stats.norm.sf(abs(diff) / se)
            if ctype == "bonferroni":
                p = min(1.0, n_pairs * p_raw)
            elif ctype == "dunn-sidak":
                p = 1 - (1 - p_raw) ** n_pairs
            else:
                p = p_raw
        rows.append([i + 1, j + 1, diff - crit * se, diff,
                     diff + crit * se, p])
    return np.array(rows)


CTYPES = ["tukey-kramer", "hsd", "bonferroni", "dunn-sidak",
          "lsd", "scheffe"]

# --- Kruskal-Wallis: tied data, Dunn oracle --------------------
rng = np.random.default_rng(1184)
groups = [np.round(rng.normal(j, 1.0, 9 + 2 * j)) for j in range(4)]
ns = np.array([len(g) for g in groups], float)
pooled = np.concatenate(groups)
ranks = stats.rankdata(pooled)
meanranks = np.array([ranks[int(ns[:j].sum()):
                             int(ns[:j + 1].sum())].mean()
                      for j in range(4)])
_, counts = np.unique(pooled, return_counts=True)
sumt = float(np.sum(counts ** 3 - counts))
assert sumt > 0  # the tie correction is really exercised
n_total = ns.sum()
var_factor = n_total * (n_total + 1) / 12 \
    - sumt / (12 * (n_total - 1))
ses = np.sqrt(var_factor / ns)
# matrix form needs equal column lengths: pad the shorter groups
# with NaN, which kruskalwallis ignores column-wise
width = int(ns.max())
xmat = np.full((width, 4), np.nan)
for j, g in enumerate(groups):
    xmat[:len(g), j] = g
base = f"[p,tbl,st]=kruskalwallis({mat(xmat)}); "
env = ok(base + "mr2=st.meanranks; nn=st.n; sm=st.sumt; "
                "fn=fieldnames(st);").env
assert np.allclose(env["mr2"].ravel(), meanranks, atol=1e-12)
assert np.allclose(env["nn"].ravel(), ns)
assert abs(float(env["sm"].ravel()[0]) - sumt) < 1e-9
assert [c for c in env["fn"].data] == [
    ["gnames"], ["n"], ["source"], ["meanranks"], ["sumt"],
    ["df"]], env["fn"].data
for ctype in CTYPES:
    env = ok(base + f"[c,m,h,gn]=multcompare(st,'CType',"
                    f"'{ctype}','Display','off');").env
    want = oracle_c(meanranks, ses, 0.05, ctype)
    assert np.allclose(env["c"], want, atol=1e-9), ctype
    assert np.allclose(env["m"],
                       np.column_stack([meanranks, ses]),
                       atol=1e-12), ctype
    assert np.allclose(env["h"].ravel(),
                       ((want[:, 2] > 0)
                        | (want[:, 4] < 0)).astype(float)), ctype
    assert np.allclose(np.asarray(env["gn"], float).ravel(),
                       [1, 2, 3, 4]), ctype
env = ok(base + "c=multcompare(st,'Alpha',0.01);").env
assert np.allclose(env["c"],
                   oracle_c(meanranks, ses, 0.01, "tukey-kramer"),
                   atol=1e-9)
# Estimate is documented as ignored for the rank sources
env = ok(base + "c=multcompare(st,'Estimate','row');").env
assert np.allclose(env["c"],
                   oracle_c(meanranks, ses, 0.05, "tukey-kramer"),
                   atol=1e-9)

# --- Friedman: Nemenyi-scale oracle ----------------------------
x = np.round(rng.normal(0, 1, (12, 4)) + np.arange(4) * 0.8)
block_ranks = np.apply_along_axis(stats.rankdata, 1, x)
f_means = block_ranks.mean(0)
n_blocks, k = x.shape
f_ses = np.full(k, np.sqrt(k * (k + 1) / 12 / n_blocks))
fbase = f"[p,tbl,st]=friedman({mat(x)},1,'off'); "
env = ok(fbase + "mr2=st.meanranks; sg=st.sigma; "
                 "fn=fieldnames(st);").env
assert np.allclose(env["mr2"].ravel(), f_means, atol=1e-12)
assert abs(float(env["sg"].ravel()[0])
           - np.sqrt(n_blocks * k * (k + 1) / 12)) < 1e-12
assert [c for c in env["fn"].data] == [
    ["source"], ["meanranks"], ["n"], ["sigma"]], env["fn"].data
for ctype in CTYPES:
    env = ok(fbase + f"c=multcompare(st,'CType','{ctype}');").env
    assert np.allclose(env["c"],
                       oracle_c(f_means, f_ses, 0.05, ctype),
                       atol=1e-9), ctype

# --- anova forms: hsd alias, Display, CriticalValueType --------
abase = ("[p,tbl,st]=anova1([1 5 9;2 6 10;3 7 11;4 8 12],"
         "[],'off'); ")
env = ok(abase + "c1=multcompare(st); "
                 "c2=multcompare(st,'CType','hsd'); "
                 "c3=multcompare(st,'Display','off'); "
                 "c4=multcompare(st,'CriticalValueType',"
                 "'bonferroni','Display','on'); "
                 "c5=multcompare(st,'CType','bonferroni');").env
assert np.array_equal(env["c1"], env["c2"])
assert np.array_equal(env["c1"], env["c3"])
assert np.array_equal(env["c4"], env["c5"])
assert not np.array_equal(env["c1"], env["c5"])

# --- negative pins ----------------------------------------------
bad(abase + "c=multcompare(st,'Display','maybe');")
bad(abase + "c=multcompare(st,'CType','dunnett');")
bad(abase + "c=multcompare(st,'CType','tukey');")
bad(abase + "c=multcompare(st,'Alpha',1.5);")
bad(abase + "c=multcompare(st,'Bogus',1);")
bad(abase + "c=multcompare(st,'CType','hsd',"
            "'CriticalValueType','lsd');")
bad(abase + "c=multcompare(st,'Display','off','Display','on');")
bad("st=struct('meanranks',[2 5 8],'n',[3 3 3],'sumt',1e9); "
    "c=multcompare(st);")
bad("st=struct('meanranks',[2 5 8],'n',[3 3],'sumt',0); "
    "c=multcompare(st);")
bad("c=multcompare();")

print(f"test_compat1184: {PASS} checks passed")
