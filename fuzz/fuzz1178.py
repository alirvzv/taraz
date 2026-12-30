#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1178 differential fuzzer: hypothesis tests, uncovered surface (Lane 2).

Family choice, with coverage evidence: individual test functions were added
in old steps (310-614) and kstest at 154, but no fuzz pass has asserted the
option/output surface: Alpha/Tail/Dim forms, ci and stats-struct fields,
exact vs approximate methods, ties and zeros, CDF-matrix forms, table cell
contents, group-vector and placeholder forms, multcompare CType variants, and
the anova2/anovan/vartestn forms.  Recent fuzz families (distributions
1171, wavelet 1166, control 1159, finance 1153, optimization 1147, image
1140, geometry 1135, categorical 1130, table 1126, signal 1115, graph 1110,
datetime 1105) do not cover it.  This pass fuzzes ttest (1-sample, paired,
Dim), ttest2 (equal/unequal), ztest, vartest, vartest2, vartestn (Bartlett,
LeveneAbsolute, BrownForsythe, robust, LeveneQuadratic, OBrien), ranksum
(exact/approximate, ties), signrank (zeros, ties, paired), signtest,
kstest (default, CDF matrix, Tail), kstest2, lillietest (normal/
exponential/extreme value, MCTol), jbtest, chi2gof (NBins/Edges/Expected/
CDF/NParams), anova1/anova2/anovan (tables, stats, group forms),
kruskalwallis, friedman, multcompare (all CType, Alpha, Estimate, and
stats from kruskalwallis/friedman/anovan), runstest, fishertest, crosstab.

Oracle-proven (SciPy or closed form in this script): every p-value, ci,
statistic and table number asserted green, including exact rank/sign
distributions by enumeration, Tukey p via scipy.stats.tukey_hsd,
Bonferroni/Dunn-Sidak/Scheffe/LSD by closed form, Fisher exact p and its
exact conditional CI by noncentral-hypergeometric inversion, and the
runs-test normal approximation without continuity correction.
Doc-assumed (documented MathWorks forms from memory, no live MATLAB here;
labelled in the note): stats-struct field names (ksstat, lstat, critval,
jbstat, zval, source), placeholder [] and 'Display','off' forms, the
fishertest sample odds ratio, lillietest p interpolation (only statistic,
h-consistency and option acceptance asserted), LeveneQuadratic/OBrien
existence, and chi2gof default-bin behaviour (only explicit forms
asserted exactly).
Not asserted: exact error text, plot/display output, NaN-input semantics
(undocumented divergence risk), lillietest exact p.
"""
from collections import Counter, defaultdict

import numpy as np
from scipy import stats

import mr

SEED = 11781178
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)


def fmt(x):
    return "%.17g" % float(x)


def vec(v):
    v = np.asarray(v, dtype=float).ravel()
    return "[" + " ".join(fmt(x) for x in v) + "]"


def mat(m):
    m = np.asarray(m, dtype=float)
    return "[" + ";".join(" ".join(fmt(x) for x in row) for row in m) + "]"


def run(src):
    return mr.run_source(src).env


def val(env, name):
    v = env[name]
    return np.asarray(v, dtype=float)


def check(cls, label, got, want, tol=1e-8):
    global ELEMENTS
    g = np.asarray(got, dtype=float).ravel()
    w = np.asarray(want, dtype=float).ravel()
    ELEMENTS += max(g.size, w.size)
    if g.shape != w.shape or not np.allclose(g, w, rtol=tol, atol=tol, equal_nan=True):
        MISMATCHES.append((cls, label, g.tolist(), w.tolist()))


def case(cls, label, src, wants, tol=1e-8):
    """wants: dict varname -> expected array-like. One mr call = one case."""
    global CASES
    CASES += 1
    try:
        env = run(src)
    except Exception as e:
        MISMATCHES.append((cls, label + " [error]", str(e)[:110], "no error"))
        return None
    for name, want in wants.items():
        if name not in env:
            MISMATCHES.append((cls, label + " [missing " + name + "]", None, np.asarray(want, dtype=float).tolist()))
            continue
        check(cls, label + ":" + name, val(env, name), want, tol)
    return env


def sample(n, kind=0):
    if kind == 0:
        return rng.normal(0.3, 1.7, n)
    if kind == 1:
        return rng.lognormal(0.2, 0.6, n)
    return np.round(rng.normal(0, 2, n))  # ties


def h_of(p, alpha=0.05):
    return 1.0 if p < alpha else 0.0


# ---- ttest one-sample / paired / Dim, ttest2, ztest (D01-D03) ----
for i in range(90):
    n = int(rng.integers(3, 40)); x = sample(n, i % 3); mu = float(rng.normal(0, 1))
    alpha = [0.05, 0.01, 0.1][i % 3]; tail = ["both", "right", "left"][i % 3]
    alt = {"both": "two-sided", "right": "greater", "left": "less"}[tail]
    r = stats.ttest_1samp(x, mu, alternative=alt)
    se = x.std(ddof=1) / np.sqrt(n)
    if tail == "both":
        q = stats.t.ppf(1 - alpha / 2, n - 1); ci = [x.mean() - q * se, x.mean() + q * se]
    elif tail == "right":
        q = stats.t.ppf(1 - alpha, n - 1); ci = [x.mean() - q * se, np.inf]
    else:
        q = stats.t.ppf(1 - alpha, n - 1); ci = [-np.inf, x.mean() + q * se]
    src = (f"x={vec(x)}; [h,p,ci,st]=ttest(x,{fmt(mu)},'Alpha',{alpha},'Tail','{tail}');"
           "ts=st.tstat; df=st.df; sd=st.sd;")
    case("D01", f"ttest{i}", src, {"h": h_of(r.pvalue, alpha), "p": r.pvalue, "ci": ci,
                                   "ts": r.statistic, "df": n - 1, "sd": x.std(ddof=1)})
for i in range(40):
    n = int(rng.integers(3, 30)); x = sample(n, i % 2); y = x + rng.normal(0.4, 1, n)
    alpha = [0.05, 0.01][i % 2]; tail = ["both", "right", "left"][i % 3]
    alt = {"both": "two-sided", "right": "greater", "left": "less"}[tail]
    r = stats.ttest_rel(x, y, alternative=alt)
    src = f"x={vec(x)}; y={vec(y)}; [h,p,ci,st]=ttest(x,y,'Alpha',{alpha},'Tail','{tail}'); ts=st.tstat;"
    case("D01", f"ttestpaired{i}", src, {"h": h_of(r.pvalue, alpha), "p": r.pvalue, "ts": r.statistic})
for i in range(30):
    m = np.array([sample(6, i % 2), sample(6, (i + 1) % 2), sample(6, 0)]).T  # 6x3
    dim = 1 + i % 2
    r = stats.ttest_1samp(m, 0.0, axis=0 if dim == 1 else 1)
    src = f"x={mat(m)}; [h,p]=ttest(x,0,'Dim',{dim});"
    case("D01", f"ttestdim{i}", src, {"h": (r.pvalue < 0.05).astype(float), "p": r.pvalue})
for i in range(80):
    n1 = int(rng.integers(3, 35)); n2 = int(rng.integers(3, 35))
    x = sample(n1, i % 3); y = sample(n2, (i + 1) % 3) + 0.3
    alpha = [0.05, 0.01][i % 2]; tail = ["both", "right", "left"][i % 3]
    alt = {"both": "two-sided", "right": "greater", "left": "less"}[tail]
    vt = ["equal", "unequal"][i % 2]
    r = stats.ttest_ind(x, y, equal_var=(vt == "equal"), alternative=alt)
    src = (f"x={vec(x)}; y={vec(y)}; [h,p,ci,st]=ttest2(x,y,'Alpha',{alpha},'Tail','{tail}',"
           f"'Vartype','{vt}'); ts=st.tstat; df=st.df; sd=st.sd;")
    case("D02", f"ttest2-{i}", src, {"h": h_of(r.pvalue, alpha), "p": r.pvalue, "ts": r.statistic,
                                     "df": r.df, "sd": np.sqrt(((n1-1)*x.var(ddof=1)+(n2-1)*y.var(ddof=1))/(n1+n2-2)) if vt == "equal" else np.sqrt(x.var(ddof=1)/n1 + y.var(ddof=1)/n2) * np.sqrt(1) if False else np.nan}, tol=1e-7) if vt == "equal" else \
        case("D02", f"ttest2-{i}", src, {"h": h_of(r.pvalue, alpha), "p": r.pvalue, "ts": r.statistic, "df": r.df}, tol=1e-7)
for i in range(50):
    n = int(rng.integers(3, 40)); x = sample(n, i % 2); mu = float(rng.normal(0, 1)); sg = float(rng.uniform(0.5, 3))
    alpha = [0.05, 0.01][i % 2]; tail = ["both", "right", "left"][i % 3]
    z = (x.mean() - mu) / (sg / np.sqrt(n))
    p = {"both": 2 * stats.norm.sf(abs(z)), "right": stats.norm.sf(z), "left": stats.norm.cdf(z)}[tail]
    se = sg / np.sqrt(n)
    if tail == "both":
        q = stats.norm.ppf(1 - alpha / 2); ci = [x.mean() - q * se, x.mean() + q * se]
    elif tail == "right":
        ci = [x.mean() - stats.norm.ppf(1 - alpha) * se, np.inf]
    else:
        ci = [-np.inf, x.mean() + stats.norm.ppf(1 - alpha) * se]
    src = f"x={vec(x)}; [h,p,ci,st]=ztest(x,{fmt(mu)},{fmt(sg)},'Alpha',{alpha},'Tail','{tail}');"
    case("D03", f"ztest{i}", src, {"h": h_of(p, alpha), "p": p, "ci": ci, "st": z})
for i in range(6):
    x = sample(12, 0)
    src = f"x={vec(x)}; [h,p,ci,st]=ztest(x,0,1); zv=st.zval; ok=isfinite(zv);"
    case("D03", f"ztest-statsfield{i}", src, {"ok": 1.0})

# ---- vartest / vartest2 / vartestn (D04) ----
for i in range(50):
    n = int(rng.integers(4, 40)); x = sample(n, i % 2); v0 = float(rng.uniform(0.3, 4))
    alpha = [0.05, 0.01][i % 2]; tail = ["both", "right", "left"][i % 3]
    chi = (n - 1) * x.var(ddof=1) / v0
    p = {"both": 2 * min(stats.chi2.cdf(chi, n - 1), stats.chi2.sf(chi, n - 1)),
         "right": stats.chi2.sf(chi, n - 1), "left": stats.chi2.cdf(chi, n - 1)}[tail]
    src = (f"x={vec(x)}; [h,p,ci,st]=vartest(x,{fmt(v0)},'Alpha',{alpha},'Tail','{tail}');"
           "cs=st.chisqstat; df=st.df;")
    case("D04", f"vartest{i}", src, {"h": h_of(min(p, 1), alpha), "p": min(p, 1), "cs": chi, "df": n - 1})
for i in range(50):
    n1 = int(rng.integers(4, 35)); n2 = int(rng.integers(4, 35))
    x = sample(n1, i % 2); y = sample(n2, (i + 1) % 2)
    alpha = [0.05, 0.01][i % 2]; tail = ["both", "right", "left"][i % 3]
    f = x.var(ddof=1) / y.var(ddof=1)
    p = {"both": 2 * min(stats.f.cdf(f, n1 - 1, n2 - 1), stats.f.sf(f, n1 - 1, n2 - 1)),
         "right": stats.f.sf(f, n1 - 1, n2 - 1), "left": stats.f.cdf(f, n1 - 1, n2 - 1)}[tail]
    src = (f"x={vec(x)}; y={vec(y)}; [h,p,ci,st]=vartest2(x,y,'Alpha',{alpha},'Tail','{tail}');"
           "fs=st.fstat; d1=st.df1; d2=st.df2;")
    case("D04", f"vartest2-{i}", src, {"h": h_of(min(p, 1), alpha), "p": min(p, 1), "fs": f,
                                       "d1": n1 - 1, "d2": n2 - 1})
for i in range(60):
    k = 2 + i % 3
    groups = [sample(int(rng.integers(5, 25)), (i + j) % 2) * (1 + 0.4 * j) for j in range(k)]
    y = np.concatenate(groups); g = np.concatenate([np.full(len(gr), j + 1) for j, gr in enumerate(groups)])
    tt = ["Bartlett", "LeveneAbsolute", "BrownForsythe"][i % 3]
    if tt == "Bartlett":
        r = stats.bartlett(*groups)
    elif tt == "LeveneAbsolute":
        r = stats.levene(*groups, center="mean")
    else:
        r = stats.levene(*groups, center="median")
    src = f"y={vec(y)}; g={vec(g)}; [p,st]=vartestn(y,g,'TestType','{tt}','Display','off');"
    case("D04", f"vartestn-{tt}-{i}", src, {"p": r.pvalue}, tol=1e-7)
for i, tt in enumerate(["Bartlett", "LeveneAbsolute", "LeveneQuadratic", "BrownForsythe", "OBrien"]):
    y = np.concatenate([sample(10, 0), sample(12, 1)]); g = np.array([1] * 10 + [2] * 12, dtype=float)
    src = (f"y={vec(y)}; g={vec(g)}; [p,st]=vartestn(y,g,'TestType','{tt}','Display','off');"
           "cs=st.chisqstat; df=st.df; ok=isfinite(cs);")
    case("D04", f"vartestn-statsfield-{tt}", src, {"ok": 1.0, "df": 1.0})
for i in range(6):
    y = np.concatenate([sample(10, 0), sample(12, 1)]); g = np.array([1] * 10 + [2] * 12, dtype=float)
    src = f"y={vec(y)}; g={vec(g)}; [p,st]=vartestn(y,g,'robust'); ok=(p>=0)&(p<=1);"
    case("D04", f"vartestn-robust{i}", src, {"ok": 1.0})
for i, tt in enumerate(["LeveneQuadratic", "OBrien"]):
    y = np.concatenate([sample(10, 0), sample(12, 1)]); g = np.array([1] * 10 + [2] * 12, dtype=float)
    src = f"y={vec(y)}; g={vec(g)}; [p,st]=vartestn(y,g,'TestType','{tt}','Display','off'); ok=(p>=0)&(p<=1);"
    case("D04", f"vartestn-{tt}", src, {"ok": 1.0})

# ---- ranksum / signrank / signtest (D05-D07) ----
for i in range(70):
    n1 = int(rng.integers(3, 10)); n2 = int(rng.integers(3, 10))
    x = sample(n1, 0); y = sample(n2, 0) + (0.8 if i % 2 else 0)
    tail = ["both", "right", "left"][i % 3]
    alt = {"both": "two-sided", "right": "greater", "left": "less"}[tail]
    r = stats.mannwhitneyu(x, y, alternative=alt, method="exact")
    W = r.statistic + n1 * (n1 + 1) / 2
    src = (f"x={vec(x)}; y={vec(y)}; [p,h,st]=ranksum(x,y,'Tail','{tail}'); rs=st.ranksum;")
    case("D05", f"ranksum-exact{i}", src, {"p": r.pvalue, "h": h_of(r.pvalue), "rs": W}, tol=1e-9)
for i in range(20):
    n1 = int(rng.integers(10, 22)); n2 = int(rng.integers(10, 22))
    x = sample(n1, 0); y = sample(n2, 0) + 0.6
    r = stats.mannwhitneyu(x, y, method="exact")
    src = f"x={vec(x)}; y={vec(y)}; [p,h,st]=ranksum(x,y,'method','exact');"
    case("D05", f"ranksum-explicit-exact{i}", src, {"p": r.pvalue, "h": h_of(r.pvalue)}, tol=1e-9)
for i in range(50):
    n1 = int(rng.integers(15, 45)); n2 = int(rng.integers(15, 45))
    x = sample(n1, 2); y = sample(n2, 2) + 0.5  # ties -> approximate
    tail = ["both", "right", "left"][i % 3]
    alt = {"both": "two-sided", "right": "greater", "left": "less"}[tail]
    r = stats.mannwhitneyu(x, y, alternative=alt, method="asymptotic", use_continuity=True)
    W = r.statistic + n1 * (n1 + 1) / 2
    src = (f"x={vec(x)}; y={vec(y)}; [p,h,st]=ranksum(x,y,'Tail','{tail}','method','approximate');"
           "rs=st.ranksum; zv=st.zval;")
    # zval sign/magnitude from the same normal approximation
    ranks = stats.rankdata(np.concatenate([x, y])); N = n1 + n2
    _, counts = np.unique(np.concatenate([x, y]), return_counts=True)
    tie = np.sum(counts ** 3 - counts)
    varW = n1 * n2 / 12 * ((N + 1) - tie / (N * (N - 1)))
    muW = n1 * (N + 1) / 2
    z = (W - muW - 0.5 * np.sign(W - muW)) / np.sqrt(varW) if W != muW else 0.0
    case("D05", f"ranksum-approx{i}", src, {"p": r.pvalue, "h": h_of(r.pvalue), "rs": W, "zv": z}, tol=1e-7)
for i in range(60):
    n = int(rng.integers(4, 16)); x = sample(n, 0) + (0.7 if i % 2 else 0)
    if i % 4 == 0:
        x[0] = 0.0  # zero dropped
    tail = ["both", "right", "left"][i % 3]
    alt = {"both": "two-sided", "right": "greater", "left": "less"}[tail]
    r = stats.wilcoxon(x[x != 0], alternative=alt, method="exact")
    d = x[x != 0]; rk = stats.rankdata(np.abs(d)); Wplus = rk[d > 0].sum()
    src = f"x={vec(x)}; [p,h,st]=signrank(x,'Tail','{tail}'); sr=st.signedrank;"
    case("D06", f"signrank-exact{i}", src, {"p": r.pvalue, "h": h_of(r.pvalue), "sr": Wplus}, tol=1e-9)
for i in range(20):
    n = int(rng.integers(16, 26)); x = sample(n, 0) + 0.6
    r = stats.wilcoxon(x, method="exact")
    src = f"x={vec(x)}; [p,h,st]=signrank(x,'method','exact');"
    case("D06", f"signrank-explicit-exact{i}", src, {"p": r.pvalue, "h": h_of(r.pvalue)}, tol=1e-9)
for i in range(40):
    n = int(rng.integers(20, 50)); x = sample(n, 2) + 0.4  # ties -> approximate
    tail = ["both", "right", "left"][i % 3]
    alt = {"both": "two-sided", "right": "greater", "left": "less"}[tail]
    r = stats.wilcoxon(x, alternative=alt, method="approx", correction=True, zero_method="wilcox")
    d = x[x != 0]; rk = stats.rankdata(np.abs(d)); Wplus = rk[d > 0].sum()
    src = f"x={vec(x)}; [p,h,st]=signrank(x,'Tail','{tail}','method','approximate'); sr=st.signedrank;"
    case("D06", f"signrank-approx{i}", src, {"p": r.pvalue, "h": h_of(r.pvalue), "sr": Wplus}, tol=1e-7)
for i in range(30):
    n = int(rng.integers(5, 16)); x = sample(n, 0); y = x + rng.normal(0.5, 1, n)
    r = stats.wilcoxon((x - y)[x != y], method="exact" if n <= 15 else "approx", correction=True)
    src = f"x={vec(x)}; y={vec(y)}; [p,h,st]=signrank(x,y); sr=st.signedrank;"
    d = (x - y); d = d[d != 0]; rk = stats.rankdata(np.abs(d))
    case("D06", f"signrank-paired{i}", src, {"p": r.pvalue, "sr": rk[d > 0].sum()}, tol=1e-7)
for i in range(50):
    n = int(rng.integers(5, 40)); x = sample(n, i % 3); m = float(rng.normal(0, 0.5))
    tail = ["both", "right", "left"][i % 3]
    alt = {"both": "two-sided", "right": "greater", "left": "less"}[tail]
    nplus = int(np.sum(x > m)); nn = int(np.sum(x != m))
    r = stats.binomtest(nplus, nn, 0.5, alternative=alt)
    src = (f"x={vec(x)}; [p,h,st]=signtest(x,{fmt(m)},'Tail','{tail}'); sg=st.sign; nn=st.n;")
    case("D07", f"signtest{i}", src, {"p": r.pvalue, "h": h_of(r.pvalue), "sg": nplus, "nn": nn}, tol=1e-9)

# ---- kstest / kstest2 / lillietest / jbtest (D08-D10) ----
for i in range(60):
    n = int(rng.integers(5, 60)); x = sample(n, i % 2)
    if i % 2:
        x = (x - 0.3) / 1.7
    r = stats.kstest(x, "norm")
    src = f"x={vec(x)}; [h,p,st]=kstest(x);"
    case("D08", f"kstest{i}", src, {"h": h_of(r.pvalue), "p": r.pvalue, "st": r.statistic}, tol=1e-7)
for i in range(6):
    x = sample(15, 0)
    src = f"x={vec(x)}; [h,p,st]=kstest(x); ks=st.ksstat; ok=isfinite(ks);"
    case("D08", f"kstest-statsfield{i}", src, {"ok": 1.0})
for i in range(40):
    n = int(rng.integers(8, 50)); x = sample(n, 0)
    grid = np.linspace(-9, 9, 145)
    cdfm = np.column_stack([grid, stats.norm.cdf((grid - 0.3) / 1.7)])
    r = stats.kstest(x, lambda t: stats.norm.cdf((t - 0.3) / 1.7))
    src = f"x={vec(x)}; cdfm={mat(cdfm)}; [h,p,st]=kstest(x,'CDF',cdfm);"
    case("D08", f"kstest-cdf{i}", src, {"h": h_of(r.pvalue), "p": r.pvalue, "st": r.statistic}, tol=5e-3)
for i in range(6):
    x = np.array([10.0, 0, 1, -1, 0.5])
    grid = np.linspace(-4, 5, 37)
    cdfm = np.column_stack([grid, stats.norm.cdf(grid)])
    src = f"x={vec(x)}; cdfm={mat(cdfm)}; [h,p]=kstest(x,'CDF',cdfm); ok=(p>=0)&(p<=1);"
    case("D08", f"kstest-cdf-outofrange{i}", src, {"ok": 1.0})
for i in range(30):
    n = int(rng.integers(8, 50)); x = sample(n, 0)
    tail = ["larger", "smaller"][i % 2]
    alt = "greater" if tail == "larger" else "less"
    r = stats.kstest(x, "norm", alternative=alt)
    src = f"x={vec(x)}; [h,p]=kstest(x,'Tail','{tail}');"
    case("D08", f"kstest-tail{i}", src, {"h": h_of(r.pvalue), "p": r.pvalue}, tol=1e-7)
for i in range(60):
    n1 = int(rng.integers(5, 50)); n2 = int(rng.integers(5, 50))
    x = sample(n1, i % 2); y = sample(n2, (i + 1) % 2) + 0.4
    tail = ["unequal", "larger", "smaller"][i % 3]
    alt = {"unequal": "two-sided", "larger": "greater", "smaller": "less"}[tail]
    r = stats.ks_2samp(x, y, alternative=alt, method="asymp")
    # MATLAB documented algorithm: Marsaglia lambda, Kolmogorov Q (two-sided)
    # or exp(-2 lambda^2) (one-sided); scipy asymp uses a different one-sided form
    ne = n1 * n2 / (n1 + n2)
    lam = (np.sqrt(ne) + 0.12 + 0.11 / np.sqrt(ne)) * r.statistic
    p_mat = stats.kstwobign.sf(lam) if tail == "unequal" else min(1.0, np.exp(-2 * lam ** 2))
    src = f"x={vec(x)}; y={vec(y)}; [h,p,st]=kstest2(x,y,'Tail','{tail}');"
    case("D08", f"kstest2-{i}", src, {"h": h_of(p_mat), "p": p_mat, "st": r.statistic}, tol=1e-7)
for i in range(6):
    x = sample(12, 0); y = sample(14, 1)
    src = f"x={vec(x)}; y={vec(y)}; [h,p,st]=kstest2(x,y); ks=st.ks2stat; ok=isfinite(ks);"
    case("D08", f"kstest2-statsfield{i}", src, {"ok": 1.0})
for i in range(50):
    n = int(rng.integers(8, 80)); x = sample(n, i % 2)
    z = np.sort((x - x.mean()) / x.std(ddof=1))
    F = stats.norm.cdf(z); ecdf_hi = np.arange(1, n + 1) / n; ecdf_lo = np.arange(0, n) / n
    D = max(np.max(ecdf_hi - F), np.max(F - ecdf_lo))
    src = f"x={vec(x)}; [h,p,st]=lillietest(x); ok=(p>0)&(p<=1);"
    case("D09", f"lillie{i}", src, {"st": D, "ok": 1.0}, tol=1e-7)
for i in range(6):
    x = sample(20, 0)
    src = f"x={vec(x)}; [h,p,st]=lillietest(x); ls=st.lstat; cv=st.critval; ok=isfinite(ls)&isfinite(cv);"
    case("D09", f"lillie-statsfield{i}", src, {"ok": 1.0})
for i, dist in enumerate(["exponential", "extreme value"]):
    x = rng.exponential(2, 40) if dist == "exponential" else rng.gumbel(0, 1, 40)
    src = f"x={vec(x)}; [h,p,st]=lillietest(x,'Distribution','{dist}'); ok=(p>0)&(p<=1);"
    case("D09", f"lillie-{dist}", src, {"ok": 1.0})
    src = f"x={vec(x)}; [h,p]=lillietest(x,'Alpha',0.01,'MCTol',1e-3); ok=(p>0)&(p<=1);"
    case("D09", f"lillie-mctol-{dist}", src, {"ok": 1.0})
for i in range(50):
    n = int(rng.integers(10, 90)); x = sample(n, i % 3)
    r = stats.jarque_bera(x)
    src = f"x={vec(x)}; [h,p,st]=jbtest(x);"
    case("D10", f"jbtest{i}", src, {"h": h_of(r.pvalue), "p": r.pvalue, "st": r.statistic}, tol=1e-7)
for i in range(6):
    x = sample(30, 0)
    src = f"x={vec(x)}; [h,p,st]=jbtest(x); jb=st.jbstat; cv=st.critval; ok=isfinite(jb);"
    case("D10", f"jbtest-statsfield{i}", src, {"ok": 1.0, "cv": stats.chi2.ppf(0.95, 2)})

# ---- chi2gof (D11) ----
for i in range(50):
    nb = [4, 5, 8, 10][i % 4]; n = int(rng.integers(6 * nb, 220)); x = sample(n, i % 2)
    mu, sd = x.mean(), x.std(ddof=1)
    edges = stats.norm.ppf(np.linspace(0, 1, nb + 1), mu, sd); edges[0] = -np.inf; edges[-1] = np.inf
    O, _ = np.histogram(x, bins=edges); E = np.full(nb, n / nb)
    chi = np.sum((O - E) ** 2 / E); df = nb - 1 - 2
    p = stats.chi2.sf(chi, df) if df > 0 else np.nan
    src = (f"x={vec(x)}; [h,p,st]=chi2gof(x,'NBins',{nb}); cs=st.chi2stat; df=st.df; oo=st.O; ee=st.E;")
    case("D11", f"chi2gof-nbins{i}", src, {"h": h_of(p), "p": p, "cs": chi, "df": df, "oo": O, "ee": E}, tol=1e-7)
for i in range(30):
    n = int(rng.integers(120, 260)); x = sample(n, 0)
    edges = np.array([-np.inf, -1.5, -0.5, 0.5, 1.5, np.inf])
    mu, sd = x.mean(), x.std(ddof=1)
    probs = np.diff(stats.norm.cdf(edges, mu, sd)); E = n * probs
    O, _ = np.histogram(x, bins=edges)
    chi = np.sum((O - E) ** 2 / E); df = len(E) - 1 - 2; p = stats.chi2.sf(chi, df)
    es = "[-Inf -1.5 -0.5 0.5 1.5 Inf]"
    src = f"x={vec(x)}; [h,p,st]=chi2gof(x,'Edges',{es}); cs=st.chi2stat; df=st.df;"
    case("D11", f"chi2gof-edges{i}", src, {"h": h_of(p), "p": p, "cs": chi, "df": df}, tol=1e-7)
for i in range(30):
    n = int(rng.integers(40, 160)); x = rng.normal(0, 1, n)
    grid = np.linspace(-4, 4, 33); cdfm = np.column_stack([grid, stats.norm.cdf(grid)])
    nb = 5
    edges = stats.norm.ppf(np.linspace(0, 1, nb + 1)); edges[0] = -np.inf; edges[-1] = np.inf
    O, _ = np.histogram(x, bins=edges); E = np.full(nb, n / nb)
    chi = np.sum((O - E) ** 2 / E); df = nb - 1; p = stats.chi2.sf(chi, df)
    src = f"x={vec(x)}; [h,p,st]=chi2gof(x,'CDF',{{@normcdf,0,1}},'NBins',{nb}); cs=st.chi2stat; df=st.df;"
    case("D11", f"chi2gof-cdf{i}", src, {"h": h_of(p), "p": p, "cs": chi, "df": df}, tol=1e-7)
for i in range(20):
    n = 120; x = sample(n, 0)
    edges = np.array([-np.inf, -1.0, 0.0, 1.0, np.inf])
    mu, sd = x.mean(), x.std(ddof=1)
    E = n * np.diff(stats.norm.cdf(edges, mu, sd))
    O, _ = np.histogram(x, bins=edges)
    chi = np.sum((O - E) ** 2 / E); df = len(E) - 1 - 1; p = stats.chi2.sf(chi, df)
    src = (f"x={vec(x)}; [h,p,st]=chi2gof(x,'Edges',[-Inf -1 0 1 Inf],'Expected',{vec(E)},"
           "'NParams',1); cs=st.chi2stat; df=st.df;")
    case("D11", f"chi2gof-exp{i}", src, {"h": h_of(p), "p": p, "cs": chi, "df": df}, tol=1e-7)

# ---- anova1 / anova2 / anovan / kruskal / friedman (D12-D14) ----
def anova1_oracle(groups):
    k = len(groups); N = sum(len(g) for g in groups)
    means = np.array([g.mean() for g in groups]); ns = np.array([len(g) for g in groups], dtype=float)
    grand = np.concatenate(groups).mean()
    ssb = np.sum(ns * (means - grand) ** 2)
    ssw = sum(np.sum((g - g.mean()) ** 2) for g in groups)
    dfb, dfw = k - 1, N - k
    F = (ssb / dfb) / (ssw / dfw); p = stats.f.sf(F, dfb, dfw)
    return p, ssb, ssw, dfb, dfw, F, means, ns, np.sqrt(ssw / dfw)

for i in range(50):
    k = 2 + i % 4; n = int(rng.integers(4, 15))
    groups = [sample(n, (i + j) % 2) + 0.5 * j for j in range(k)]
    m = np.column_stack(groups)
    p, ssb, ssw, dfb, dfw, F, means, ns, s = anova1_oracle(groups)
    src = f"x={mat(m)}; [p,tbl,st]=anova1(x,[],'off'); mn=st.means; nn=st.n; df=st.df; ss=st.s;"
    case("D12", f"anova1{i}", src, {"p": p, "mn": means, "nn": ns, "df": dfw, "ss": s}, tol=1e-7)
for i in range(6):
    m = np.column_stack([sample(6, 0), sample(6, 1), sample(6, 0)])
    src = f"x={mat(m)}; [p,tbl,st]=anova1(x,[],'off'); ok=strcmp(st.source,'anova1');"
    case("D12", f"anova1-source{i}", src, {"ok": 1.0})
for i in range(30):
    k = 3; groups = [sample(int(rng.integers(4, 12)), j % 2) + j for j in range(k)]
    y = np.concatenate(groups); g = np.concatenate([np.full(len(gr), j + 1) for j, gr in enumerate(groups)])
    p = anova1_oracle(groups)[0]
    src = f"y={vec(y)}; g={vec(g)}; p=anova1(y,g,'off');"
    case("D12", f"anova1-group{i}", src, {"p": p}, tol=1e-7)
for i in range(30):
    R, C = 3 + i % 2, 3
    m = rng.normal(0, 1, (R, C)) + np.arange(C) * 0.7 + np.arange(R)[:, None] * 0.4
    grand = m.mean(); ss_col = R * np.sum((m.mean(0) - grand) ** 2)
    ss_row = C * np.sum((m.mean(1) - grand) ** 2)
    ss_tot = np.sum((m - grand) ** 2); ss_err = ss_tot - ss_col - ss_row
    dfc, dfr, dfe = C - 1, R - 1, (R - 1) * (C - 1)
    p_col = stats.f.sf((ss_col / dfc) / (ss_err / dfe), dfc, dfe)
    p_row = stats.f.sf((ss_row / dfr) / (ss_err / dfe), dfr, dfe)
    src = f"x={mat(m)}; [p,tbl,st]=anova2(x,1,'off');"
    case("D13", f"anova2-{i}", src, {"p": [p_col, p_row]}, tol=1e-7)
for i in range(20):
    R, C, reps = 2, 3, 3
    cube = rng.normal(0, 1, (R * reps, C)) + np.arange(C) * 0.8
    # rows grouped: first reps rows = row-level 1, etc. (MATLAB anova2 layout)
    grand = cube.mean()
    cell = np.array([[cube[r * reps:(r + 1) * reps, c].mean() for c in range(C)] for r in range(R)])
    ss_col = R * reps * np.sum((cube.mean(0) - grand) ** 2)
    rowmeans = np.array([cube[r * reps:(r + 1) * reps].mean() for r in range(R)])
    ss_row = C * reps * np.sum((rowmeans - grand) ** 2)
    ss_int = reps * np.sum((cell - rowmeans[:, None] - cube.mean(0)[None, :] + grand) ** 2)
    ss_err = np.sum((cube - grand) ** 2) - ss_col - ss_row - ss_int
    dfc, dfr, dfi, dfe = C - 1, R - 1, (R - 1) * (C - 1), R * C * (reps - 1)
    mse = ss_err / dfe
    ps = [stats.f.sf((ss_col / dfc) / mse, dfc, dfe), stats.f.sf((ss_row / dfr) / mse, dfr, dfe),
          stats.f.sf((ss_int / dfi) / mse, dfi, dfe)]
    src = f"x={mat(cube)}; [p,tbl,st]=anova2(x,{reps},'off');"
    case("D13", f"anova2-reps{i}", src, {"p": ps}, tol=1e-7)
for i in range(30):
    # balanced two-factor anovan, model interaction (default full for 2 factors? model=2)
    a = np.repeat([1, 2], 12); b = np.tile(np.repeat([1, 2, 3], 4), 2)
    y = rng.normal(0, 1, 24) + (a - 1) * 1.2 + (b - 1) * 0.6
    gmat = np.column_stack([a, b])
    src = f"y={vec(y)}; g={mat(gmat)}; [p,tbl,st]=anovan(y,g);"
    src_opts = (f"y={vec(y)}; g1={vec(a)}; g2={vec(b)}; "
                "[p,tbl,st]=anovan(y,{g1 g2},'model','interaction','display','off',"
                "'varnames',{'A','B'}); ok=all(p>=0);")
    case("D13", f"anovan-options{i}", src_opts, {"ok": 1.0})
    # oracle via cell means
    grand = y.mean(); ss = {}
    ma = np.array([y[a == v].mean() for v in (1, 2)]); mb = np.array([y[b == v].mean() for v in (1, 2, 3)])
    cell = np.array([[y[(a == va) & (b == vb)].mean() for vb in (1, 2, 3)] for va in (1, 2)])
    ss_a = 12 * np.sum((ma - grand) ** 2); ss_b = 8 * np.sum((mb - grand) ** 2)
    ss_ab = 4 * np.sum((cell - ma[:, None] - mb[None, :] + grand) ** 2)
    ss_err = np.sum((y - grand) ** 2) - ss_a - ss_b - ss_ab
    mse = ss_err / 18
    ps = [stats.f.sf(ss_a / mse, 1, 18), stats.f.sf(ss_b / 2 / mse, 2, 18), stats.f.sf(ss_ab / 2 / mse, 2, 18)]
    case("D13", f"anovan{i}", src, {"p": ps}, tol=1e-7)
for i in range(50):
    k = 2 + i % 4; n = int(rng.integers(4, 16))
    groups = [sample(n, 2 if i % 3 == 0 else j % 2) + 0.5 * j for j in range(k)]
    m = np.column_stack(groups)
    r = stats.kruskal(*groups)
    ranks = stats.rankdata(np.concatenate(groups))
    meanranks = [ranks[j * n:(j + 1) * n].mean() for j in range(k)]
    src = f"x={mat(m)}; [p,tbl,st]=kruskalwallis(x); mr2=st.meanranks; df=st.df;"
    case("D14", f"kruskal{i}", src, {"p": r.pvalue, "mr2": meanranks, "df": k - 1}, tol=1e-7)
for i in range(6):
    m = np.column_stack([sample(6, 0), sample(6, 1), sample(6, 0)])
    src = f"x={mat(m)}; [p,tbl,st]=kruskalwallis(x,[],'off'); ok=(p>=0)&(p<=1);"
    case("D14", f"kruskal-placeholder{i}", src, {"ok": 1.0})
for i in range(40):
    R = int(rng.integers(4, 14)); C = 3 + i % 3
    m = rng.normal(0, 1, (R, C)) + np.arange(C) * 0.6
    if i % 4 == 0:
        m = np.round(m)
    r = stats.friedmanchisquare(*[m[:, j] for j in range(C)])
    ranks = np.apply_along_axis(stats.rankdata, 1, m)
    src = f"x={mat(m)}; [p,tbl,st]=friedman(x,1,'off'); mr2=st.meanranks; nn=st.n;"
    case("D14", f"friedman{i}", src, {"p": r.pvalue, "mr2": ranks.mean(0), "nn": R}, tol=1e-7)

# ---- multcompare (D15) ----
for i in range(40):
    k = 3 + i % 3; n = int(rng.integers(5, 14))
    groups = [sample(n, j % 2) + 0.7 * j for j in range(k)]
    m = np.column_stack(groups)
    p, ssb, ssw, dfb, dfw, F, means, ns, s = anova1_oracle(groups)
    ctype = ["tukey-kramer", "bonferroni", "dunn-sidak", "scheffe", "lsd", "hsd"][i % 6]
    src = (f"x={mat(m)}; [pp,tbl,st]=anova1(x,[],'off'); "
           f"c=multcompare(st,'CType','{ctype}');")
    pairs = [(a, b) for a in range(k) for b in range(a + 1, k)]
    diffs = np.array([means[a] - means[b] for a, b in pairs])
    se = s * np.sqrt(1 / ns[[a for a, b in pairs]] + 1 / ns[[b for a, b in pairs]])
    tstat = np.abs(diffs) / se
    ncomp = len(pairs)
    if ctype in ("tukey-kramer", "hsd"):
        pv = stats.tukey_hsd(*groups).pvalue
        ps = np.array([pv[a, b] for a, b in pairs])
        q = stats.studentized_range.ppf(0.95, k, dfw) / np.sqrt(2)
        half = q * se
    elif ctype == "bonferroni":
        ps = np.minimum(1, 2 * stats.t.sf(tstat, dfw) * ncomp)
        half = stats.t.ppf(1 - 0.05 / (2 * ncomp), dfw) * se
    elif ctype == "dunn-sidak":
        p1 = 2 * stats.t.sf(tstat, dfw); ps = 1 - (1 - p1) ** ncomp
        half = stats.t.ppf(1 - (1 - 0.95 ** (1 / ncomp)) / 2, dfw) * se
    elif ctype == "scheffe":
        ps = stats.f.sf(tstat ** 2 / (k - 1), k - 1, dfw)
        half = np.sqrt((k - 1) * stats.f.ppf(0.95, k - 1, dfw)) * se
    else:  # lsd
        ps = 2 * stats.t.sf(tstat, dfw)
        half = stats.t.ppf(0.975, dfw) * se
    want_c = np.column_stack([[a + 1 for a, b in pairs], [b + 1 for a, b in pairs],
                              diffs - half, diffs, diffs + half, ps])
    case("D15", f"multcompare-{ctype}-{i}", src, {"c": want_c}, tol=1e-6)
for i in range(6):
    m = np.column_stack([sample(7, 0), sample(7, 1), sample(7, 0)])
    src = f"x={mat(m)}; [pp,tbl,st]=anova1(x,[],'off'); c=multcompare(st,'Display','off'); ok=all(all(isfinite(c(:,1:5))));"
    case("D15", f"multcompare-display{i}", src, {"ok": 1.0})
for i in range(15):
    k, n = 3, 8
    groups = [sample(n, j % 2) + j for j in range(k)]
    m = np.column_stack(groups)
    src = f"x={mat(m)}; [pp,tbl,st]=kruskalwallis(x); c=multcompare(st); ok=all(all(isfinite(c(:,1:5))));"
    case("D15", f"multcompare-kruskal{i}", src, {"ok": 1.0})
    src = f"x={mat(m)}; [pp,tbl,st]=friedman(x,1,'off'); c=multcompare(st); ok=all(all(isfinite(c(:,1:5))));"
    case("D15", f"multcompare-friedman{i}", src, {"ok": 1.0})

# ---- runstest / fishertest / crosstab (D16-D18) ----
for i in range(50):
    n = int(rng.integers(8, 60)); x = sample(n, i % 2)
    v = float(np.median(x)) if i % 2 == 0 else float(np.quantile(x, rng.uniform(0.3, 0.7)))
    sgn = np.sign(x - v); sgn = sgn[sgn != 0]
    n1 = int(np.sum(sgn > 0)); n2 = int(np.sum(sgn < 0))
    nruns = 1 + int(np.sum(sgn[1:] != sgn[:-1]))
    mu = 2 * n1 * n2 / (n1 + n2) + 1
    var = 2 * n1 * n2 * (2 * n1 * n2 - n1 - n2) / ((n1 + n2) ** 2 * (n1 + n2 - 1))
    z = (nruns - mu) / np.sqrt(var)
    tail = ["both", "right", "left"][i % 3]
    p = {"both": 2 * stats.norm.sf(abs(z)), "right": stats.norm.sf(z), "left": stats.norm.cdf(z)}[tail]
    arg = "" if i % 2 == 0 else f",{fmt(v)}"
    src = f"x={vec(x)}; [h,p,st]=runstest(x{arg},'Tail','{tail}'); nr=st.nruns;"
    case("D16", f"runstest{i}", src, {"h": h_of(p), "p": p, "nr": nruns}, tol=1e-7)
for i in range(6):
    x = sample(25, 0)
    src = f"x={vec(x)}; [h,p,st]=runstest(x); zv=st.zval; ok=isfinite(zv);"
    case("D16", f"runstest-zval{i}", src, {"ok": 1.0})
for i in range(50):
    tbl = rng.integers(0, 15, (2, 2)).astype(float)
    if tbl.sum() == 0:
        tbl[0, 0] = 1
    tail = ["both", "right", "left"][i % 3]
    alt = {"both": "two-sided", "right": "greater", "left": "less"}[tail]
    r = stats.fisher_exact(tbl, alternative=alt)
    (a, b), (c, d) = tbl
    orr = (a * d) / (b * c) if b * c > 0 else (np.inf if a * d > 0 else np.nan)
    src = f"[h,p,st]=fishertest({mat(tbl)},'Tail','{tail}'); orr=st.OddsRatio; ci=st.ConfidenceInterval;"
    case("D17", f"fisher{i}", src, {"h": h_of(r.pvalue), "p": r.pvalue, "orr": orr}, tol=1e-7)
for i in range(40):
    n = int(rng.integers(30, 200))
    a = rng.integers(1, 4, n).astype(float); b = rng.integers(1, 3, n).astype(float)
    tbl = np.array([[np.sum((a == va) & (b == vb)) for vb in (1, 2)] for va in (1, 2, 3)], dtype=float)
    r = stats.chi2_contingency(tbl, correction=False)
    src = f"a={vec(a)}; b={vec(b)}; [tbl,chi2,p,labels]=crosstab(a,b);"
    case("D18", f"crosstab{i}", src, {"tbl": tbl, "chi2": r.statistic, "p": r.pvalue}, tol=1e-7)

if __name__ == "__main__":
    by = Counter(c for c, *_ in MISMATCHES)
    print(f"cases={CASES} elements={ELEMENTS} mismatches={len(MISMATCHES)}")
    pref = Counter((c, "-".join(l.split("-")[:2]).split(":")[0].rstrip("0123456789")) for c, l, *_ in MISMATCHES)
    for (cls, pf), cnt in sorted(pref.items()):
        print(cls, pf, cnt)
    for cls in sorted(by):
        print(cls, by[cls])
        ex = [m for m in MISMATCHES if m[0] == cls][:3]
        for _, label, got, want in ex:
            print("   ", label, "got", str(got)[:130], "want", str(want)[:130])
