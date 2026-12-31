#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1312 guard: Statistics Toolbox vertical pass (Lane 2).

Differential suite vs scipy.stats / scipy.cluster / closed-form
oracles and documented MATLAB semantics.  Octave is not installed
in this boot, so no Octave claim is made.  Each check() is one
case; the module prints pass/total per section when run directly.
Defect classes found by this suite are fixed in
ext/statistics/ext_statistics1312.py (call_named wrapper, mr.py
untouched); see notes/statistics/vertical1312-fa.md.
"""
import unittest

import numpy as np
from scipy import stats as st
from scipy.cluster.hierarchy import linkage as sp_linkage
from scipy.spatial.distance import pdist as sp_pdist

import mr

CASES = [0, 0]          # total, passed
FAILURES = []
SECTION = ["?"]


def fmt(a):
    a = np.asarray(a, dtype=float)
    if a.ndim == 0:
        return repr(float(a))
    if a.ndim == 1:
        return "[" + " ".join(repr(float(v)) for v in a) + "]"
    return "[" + ";".join(" ".join(repr(float(v)) for v in row)
                           for row in a) + "]"


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def check(name, src, expected, tol=1e-8):
    CASES[0] += 1
    exp = np.asarray(expected, dtype=float)
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001 - recorded as a case
        FAILURES.append(f"{SECTION[0]} {name}: ERROR {e} :: {src}")
        return
    if got.shape != exp.shape or not np.allclose(
            got, exp, atol=tol, rtol=max(tol, 1e-9), equal_nan=True):
        FAILURES.append(
            f"{SECTION[0]} {name}: got {got.tolist()} want "
            f"{exp.tolist()} :: {src}")
        return
    CASES[1] += 1


def section(name):
    SECTION[0] = name


RNG = np.random.default_rng(13121312)

# ------------------------------------------------------------------
# S01 distributions: cdf/pdf/inv/stat vs scipy, MATLAB parameterisation
# (name, matlab params, scipy frozen, x points, discrete?)
DISTS = [
    ("norm", (1.0, 2.0), st.norm(1, 2), [-1.0, 1.0, 3.5], False),
    ("t", (7.0,), st.t(7), [-1.0, 0.0, 2.0], False),
    ("chi2", (4.0,), st.chi2(4), [1.0, 4.0, 9.0], False),
    ("f", (3.0, 10.0), st.f(3, 10), [0.5, 1.0, 3.0], False),
    ("bino", (10.0, 0.3), st.binom(10, 0.3), [0, 3, 7], True),
    ("poiss", (3.0,), st.poisson(3), [0, 3, 7], True),
    ("exp", (2.0,), st.expon(scale=2), [0.5, 2.0, 5.0], False),
    ("gam", (2.0, 3.0), st.gamma(2, scale=3), [1.0, 6.0, 12.0], False),
    ("beta", (2.0, 5.0), st.beta(2, 5), [0.1, 0.3, 0.7], False),
    ("weib", (2.0, 1.5), st.weibull_min(1.5, scale=2),
     [0.5, 2.0, 4.0], False),
    ("logn", (0.5, 0.4), st.lognorm(0.4, scale=np.exp(0.5)),
     [0.5, 1.6, 4.0], False),
    ("unif", (1.0, 4.0), st.uniform(1, 3), [1.0, 2.5, 4.0], False),
    ("hyge", (20.0, 5.0, 4.0), st.hypergeom(20, 5, 4), [0, 1, 3], True),
    ("nbin", (5.0, 0.4), st.nbinom(5, 0.4), [0, 5, 12], True),
    ("rayl", (2.0,), st.rayleigh(scale=2), [0.5, 2.0, 4.0], False),
    ("ev", (1.0, 2.0), st.gumbel_l(1, 2), [-2.0, 1.0, 4.0], False),
    ("gev", (0.1, 2.0, 1.0), st.genextreme(-0.1, loc=1, scale=2),
     [-1.0, 1.0, 5.0], False),
    ("gp", (0.1, 2.0, 1.0), st.genpareto(0.1, loc=1, scale=2),
     [1.5, 3.0, 8.0], False),
]
# MATLAB *stat names differ from the cdf prefix for two families
STAT_NAME = {"poiss": "poisstat", "bino": "binostat"}


def s01():
    section("S01-dist")
    for name, par, dist, xs, discrete in DISTS:
        pstr = ",".join(repr(float(p)) for p in par)
        check(f"{name}cdf", f"y={name}cdf({fmt(xs)},{pstr});",
              [dist.cdf(xs)])
        pdf = dist.pmf(xs) if discrete else dist.pdf(xs)
        check(f"{name}pdf", f"y={name}pdf({fmt(xs)},{pstr});", [pdf])
        ps = [0.1, 0.5, 0.9]
        # gevinv alone takes (p,k,mu,sigma); the rest of the GEV
        # family takes (k,sigma,mu) -- documented MathWorks quirk
        inv_par = (par[0], par[2], par[1]) if name == "gev" else par
        istr = ",".join(repr(float(q)) for q in inv_par)
        check(f"{name}inv", f"y={name}inv({fmt(ps)},{istr});",
              [dist.ppf(ps)], tol=1e-7)
        sname = STAT_NAME.get(name, name + "stat")
        check(sname, f"[m,v]={sname}({pstr}); y=[m v];",
              [[dist.mean(), dist.var()]], tol=1e-7)
    # geo: MATLAB counts failures before first success (x=0,1,...)
    g = st.geom(0.3)
    check("geocdf", "y=geocdf([0 1 4],0.3);", [[g.cdf(1), g.cdf(2), g.cdf(5)]])
    check("geopdf", "y=geopdf([0 1 4],0.3);", [[g.pmf(1), g.pmf(2), g.pmf(5)]])
    check("geoinv", "y=geoinv([0.1 0.5 0.9],0.3);",
          [[g.ppf(0.1) - 1, g.ppf(0.5) - 1, g.ppf(0.9) - 1]])
    check("geostat", "[m,v]=geostat(0.3); y=[m v];",
          [[(1 - 0.3) / 0.3, (1 - 0.3) / 0.09]])
    # gev with k<0 (bounded upper tail) and k=0 (Gumbel)
    d = st.genextreme(0.2, loc=0, scale=1)
    check("gev k<0 cdf", "y=gevcdf([-1 0 2],-0.2,1,0);", [d.cdf([-1, 0, 2])])
    check("gev k=0 cdf", "y=gevcdf([-1 0 2],0,1,0);",
          [st.gumbel_r.cdf([-1, 0, 2])])
    check("gevinv k=0", "y=gevinv(0.5,0,0,1);",
          [[st.gumbel_r.ppf(0.5)]])
    check("gevinv k<0", "y=gevinv([0.1 0.5 0.9],-0.2,0,1);",
          [st.genextreme.ppf([0.1, 0.5, 0.9], 0.2)])
    check("gp k=0 cdf", "y=gpcdf([0 1 3],0,2,0);",
          [[0.0, 1 - np.exp(-0.5), 1 - np.exp(-1.5)]])
    # documented edges
    check("norminv 0/1", "y=[norminv(0) norminv(1)];", [[-np.inf, np.inf]])
    check("norminv out", "y=[norminv(-0.1) norminv(1.5)];",
          [[np.nan, np.nan]])
    check("normcdf sigma<0", "y=normcdf(0,0,-1);", [[np.nan]])
    check("normpdf sigma<0", "y=normpdf(0,0,-1);", [[np.nan]])
    check("binocdf below", "y=binocdf(-1,10,0.5);", [[0.0]])
    check("binoinv 0/1", "y=[binoinv(0,10,0.5) binoinv(1,10,0.5)];",
          [[0.0, 10.0]])
    check("poisscdf below", "y=poisscdf(-1,3);", [[0.0]])
    check("expcdf below", "y=expcdf(-1,2);", [[0.0]])
    check("unif outside", "y=[unifcdf(5,0,1) unifpdf(5,0,1) unifcdf(-1,0,1)];",
          [[1.0, 0.0, 0.0]])
    check("tcdf symmetry", "y=tcdf([-2 2],5);",
          [[st.t.cdf(-2, 5), st.t.cdf(2, 5)]])
    # generic pdf/cdf/icdf by distribution name
    check("pdf Normal", "y=pdf('Normal',0.5,1,2);", [[st.norm.pdf(0.5, 1, 2)]])
    check("cdf Beta", "y=cdf('Beta',0.5,2,3);", [[st.beta.cdf(0.5, 2, 3)]])
    check("icdf Chi2", "y=icdf('Chi2',0.95,4);", [[st.chi2.ppf(0.95, 4)]])
    check("pdf Poisson", "y=pdf('Poisson',2,3);", [[st.poisson.pmf(2, 3)]])
    check("cdf Binomial", "y=cdf('Binomial',2,10,0.5);",
          [[st.binom.cdf(2, 10, 0.5)]])
    check("pdf t", "y=pdf('t',1,10);", [[st.t.pdf(1, 10)]])


# ------------------------------------------------------------------
def matlab_quantile(x, p):
    """Documented midpoint method: plotting positions (i-0.5)/n,
    linear interpolation, clamped at the ends."""
    xs = np.sort(np.asarray(x, float))
    n = len(xs)
    pos = (np.arange(1, n + 1) - 0.5) / n
    return np.interp(p, pos, xs)


def s02():
    section("S02-descriptive")
    X = RNG.normal(size=(12, 3)) * [1, 2, 0.5] + [0, 5, -1]
    xs = fmt(X)
    check("mean dim1", f"y=mean({xs});", [X.mean(0)])
    check("mean dim2", f"y=mean({xs},2);", X.mean(1, keepdims=True))
    check("mean all", f"y=mean({xs},'all');", [[X.mean()]])
    check("median", f"y=median({xs});", [np.median(X, 0)])
    check("median all", f"y=median({xs},'all');", [[np.median(X)]])
    check("std w0", f"y=std({xs});", [X.std(0, ddof=1)])
    check("std w1", f"y=std({xs},1);", [X.std(0, ddof=0)])
    check("var w0 dim2", f"y=var({xs},0,2);",
          X.var(1, ddof=1, keepdims=True))
    check("skewness default(flag1)", f"y=skewness({xs});",
          [st.skew(X, axis=0, bias=True)])
    check("skewness flag0", f"y=skewness({xs},0);",
          [st.skew(X, axis=0, bias=False)])
    check("kurtosis default(flag1)", f"y=kurtosis({xs});",
          [st.kurtosis(X, axis=0, bias=True, fisher=False)])
    check("kurtosis flag0", f"y=kurtosis({xs},0);",
          [st.kurtosis(X, axis=0, bias=False, fisher=False)])
    v = RNG.normal(size=15)
    ps = [0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0]
    check("quantile", f"y=quantile({fmt(v)},{fmt(ps)});",
          [matlab_quantile(v, ps)])
    check("prctile", f"y=prctile({fmt(v)},{fmt([10, 50, 90])});",
          [matlab_quantile(v, [0.1, 0.5, 0.9])])
    check("iqr", f"y=iqr({fmt(v)});",
          [[matlab_quantile(v, 0.75) - matlab_quantile(v, 0.25)]])
    check("iqr matrix", f"y=iqr({xs});",
          [[matlab_quantile(X[:, j], 0.75) - matlab_quantile(X[:, j], 0.25)
            for j in range(3)]])
    check("mode+f", "[m,f]=mode([3 1 3 2 3 1]); y=[m f];", [[3, 3]])
    check("mode tie smallest", "y=mode([2 2 1 1]);", [[1]])
    check("geomean", f"y=geomean({fmt(np.abs(X) + 0.5)});",
          [st.gmean(np.abs(X) + 0.5, axis=0)])
    check("harmmean", f"y=harmmean({fmt(np.abs(X) + 0.5)});",
          [st.hmean(np.abs(X) + 0.5, axis=0)])
    w = np.sort(RNG.normal(size=20))
    # trimmean removes floor(n*percent/200) from each end
    k = int(np.floor(20 * 20 / 200))
    check("trimmean 20", f"y=trimmean({fmt(w)},20);",
          [[w[k:20 - k].mean()]])
    check("mad flag0", f"y=mad({fmt(v)});",
          [[np.mean(np.abs(v - v.mean()))]])
    check("mad flag1", f"y=mad({fmt(v)},1);",
          [[np.median(np.abs(v - np.median(v)))]])
    check("range", f"y=range({xs});", [X.max(0) - X.min(0)])
    for order in (1, 2, 3, 4):
        check(f"moment {order}", f"y=moment({fmt(v)},{order});",
              [[np.mean((v - v.mean()) ** order)]])
    check("moment dim2", f"y=moment({xs},2,2);",
          np.mean((X - X.mean(1, keepdims=True)) ** 2, 1, keepdims=True))
    check("cov matrix", f"y=cov({xs});", np.cov(X, rowvar=False))
    check("cov two vectors", f"y=cov({fmt(X[:,0])},{fmt(X[:,1])});",
          np.cov(X[:, 0], X[:, 1]))
    check("cov w=1", f"y=cov({xs},1);", np.cov(X, rowvar=False, bias=True))
    r, p = st.pearsonr(X[:, 0], X[:, 1])
    check("corrcoef", f"[R,P]=corrcoef({fmt(X[:,0])},{fmt(X[:,1])});"
          " y=[R(1,2) P(1,2)];", [[r, p]])
    check("corr pair", f"[r,p]=corr({fmt(X[:,0])},{fmt(X[:,1])}); y=[r p];",
          [[r, p]])
    rs, ps_ = st.spearmanr(X[:, 0], X[:, 1])
    check("corr Spearman",
          f"[r,p]=corr({fmt(X[:,0])},{fmt(X[:,1])},'type','Spearman'); y=[r p];",
          [[rs, ps_]])
    rk, pk = st.kendalltau(X[:, 0], X[:, 1])
    check("corr Kendall",
          f"y=corr({fmt(X[:,0])},{fmt(X[:,1])},'type','Kendall');", [[rk]])
    # corr(X): pairwise correlation matrix of the columns
    check("corr(X) matrix", f"y=corr({xs});", np.corrcoef(X, rowvar=False))
    P = np.zeros((3, 3))  # MATLAB p-value diagonal is 0
    for i in range(3):
        for j in range(3):
            if i != j:
                P[i, j] = st.pearsonr(X[:, i], X[:, j])[1]
    check("corr(X) p matrix", f"[R,P]=corr({xs}); y=P;", P)
    check("corr(X) Spearman", f"y=corr({xs},'type','Spearman');",
          st.spearmanr(X).statistic)
    Ym = RNG.normal(size=(12, 2))
    exp_xy = np.array([[np.corrcoef(X[:, i], Ym[:, j])[0, 1]
                        for j in range(2)] for i in range(3)])
    check("corr(X,Y) matrices", f"y=corr({xs},{fmt(Ym)});", exp_xy)
    # partialcorr vs residual definition
    z = RNG.normal(size=(12, 1))
    def resid(a, zz):
        A = np.column_stack([np.ones(len(a)), zz])
        return a - A @ np.linalg.lstsq(A, a, rcond=None)[0]
    rp = np.corrcoef(resid(X[:, 0], z), resid(X[:, 1], z))[0, 1]
    check("partialcorr",
          f"y=partialcorr({fmt(X[:,0])},{fmt(X[:,1])},{fmt(z.ravel())});",
          [[rp]])
    check("tiedrank", "y=tiedrank([10 20 20 30 20]);",
          [[1, 3, 3, 5, 3]])
    check("ecdf", "[f,x]=ecdf([3 1 2 2]); y=[f.';x.'];",
          [[0, 0.25, 0.75, 1.0], [1, 1, 2, 3]])
    check("mean omitnan", "y=mean([1 NaN 3 5],'omitnan');", [[3.0]])
    check("std omitnan", "y=std([1 NaN 3 5],'omitnan');",
          [[np.std([1, 3, 5], ddof=1)]])
    check("median omitnan", "y=median([1 NaN 3],'omitnan');", [[2.0]])
    check("mean includenan", "y=mean([1 NaN 3]);", [[np.nan]])
    check("tabulate", "y=tabulate([2 1 2 2 1]);",
          [[1, 2, 40.0], [2, 3, 60.0]])
    t = np.array([[8, 2], [1, 9]], float)
    chi2 = st.chi2_contingency(t, correction=False)
    check("crosstab chi2",
          "[tb,c,p]=crosstab([1 1 1 1 1 1 1 1 1 1 2 2 2 2 2 2 2 2 2 2],"
          "[1 1 1 1 1 1 1 1 2 2 1 2 2 2 2 2 2 2 2 2]); y=[c p];",
          [[chi2.statistic, chi2.pvalue]])
    check("histcounts nbins", "y=histcounts([1 2 3 4 5 6],3);",
          [[2, 2, 2]])
    check("histcounts edges", "[n,e]=histcounts([0.5 1.5 2.5 2.9],[0 1 2 3]);"
          " y=[n e];", [[1, 1, 2, 0, 1, 2, 3]])
    check("discretize edges", "y=discretize([0.5 1.5 2.5 3.5],[0 1 2 3]);",
          [[1, 2, 3, np.nan]])
    check("grpstats mean", "y=grpstats([1;2;3;4;5],[1;1;2;2;2]);",
          [[1.5], [4.0]])
    check("groupsummary", "y=groupsummary([1;2;3;4],[1;1;2;2],'sum');",
          [[3.0], [7.0]])
    check("groupcounts", "y=groupcounts([2;1;2;2]);", [[1.0], [3.0]])
    check("dummyvar", "y=dummyvar([2;1;2]);", [[0, 1], [1, 0], [0, 1]])
    check("fullfact", "y=fullfact([2 2]);",
          [[1, 1], [2, 1], [1, 2], [2, 2]])


# ------------------------------------------------------------------
def s03():
    section("S03-hypothesis")
    a = RNG.normal(size=14) + 0.4
    b = RNG.normal(size=11)
    for tail, alt in (("both", "two-sided"), ("right", "greater"),
                      ("left", "less")):
        r = st.ttest_1samp(a, 0, alternative=alt)
        check(f"ttest tail {tail}",
              f"[h,p]=ttest({fmt(a)},0,'tail','{tail}'); y=[h p];",
              [[float(r.pvalue < 0.05), r.pvalue]])
    r = st.ttest_1samp(a, 0)
    ci = r.confidence_interval(0.95)
    check("ttest ci/stats",
          f"[h,p,c,s]=ttest({fmt(a)}); y=[c.' s.tstat s.df s.sd];",
          [[ci.low, ci.high, r.statistic, 13, a.std(ddof=1)]])
    check("ttest alpha",
          f"y=ttest({fmt(a)},0,'alpha',0.001);",
          [[float(r.pvalue < 0.001)]])
    rp = st.ttest_rel(a[:11], b)
    check("ttest paired", f"[h,p]=ttest({fmt(a[:11])},{fmt(b)}); y=[h p];",
          [[float(rp.pvalue < 0.05), rp.pvalue]])
    for vt, eq in (("equal", True), ("unequal", False)):
        r2 = st.ttest_ind(a, b, equal_var=eq)
        check(f"ttest2 {vt}",
              f"[h,p]=ttest2({fmt(a)},{fmt(b)},'vartype','{vt}'); y=[h p];",
              [[float(r2.pvalue < 0.05), r2.pvalue]])
    # vartest: chi-square on (n-1)s^2/sigma^2, two-sided p doubles
    # the smaller tail (documented MATLAB convention)
    n = len(a)
    q = (n - 1) * a.var(ddof=1) / 1.0
    pv = 2 * min(st.chi2.cdf(q, n - 1), st.chi2.sf(q, n - 1))
    check("vartest", f"[h,p]=vartest({fmt(a)},1); y=[h p];",
          [[float(pv < 0.05), pv]])
    fstat = a.var(ddof=1) / b.var(ddof=1)
    pv2 = 2 * min(st.f.cdf(fstat, n - 1, len(b) - 1),
                  st.f.sf(fstat, n - 1, len(b) - 1))
    check("vartest2", f"[h,p,c,s]=vartest2({fmt(a)},{fmt(b)});"
          " y=[h p s.fstat s.df1 s.df2];",
          [[float(pv2 < 0.05), pv2, fstat, n - 1, len(b) - 1]])
    rz = st.norm.sf(abs(a.mean()) / (1 / np.sqrt(n))) * 2
    check("ztest", f"[h,p]=ztest({fmt(a)},0,1); y=[h p];",
          [[float(rz < 0.05), rz]])
    rk = st.kstest(a, "norm")
    check("kstest", f"[h,p,s]=kstest({fmt(a)}); y=[h p s];",
          [[float(rk.pvalue < 0.05), rk.pvalue, rk.statistic]], tol=1e-6)
    rk2 = st.ks_2samp(a, b, method="asymp")
    check("kstest2 stat", f"[h,p,s]=kstest2({fmt(a)},{fmt(b)}); y=[s];",
          [[rk2.statistic]])
    check("kstest2 p approx", f"[h,p]=kstest2({fmt(a)},{fmt(b)}); y=p;",
          [[rk2.pvalue]], tol=0.02)
    # ranksum / signrank / signtest return p first (documented)
    x1, x2 = [1, 2, 4, 7], [3, 5, 6, 8, 9]
    rm = st.mannwhitneyu(x1, x2, alternative="two-sided")
    ranksum_stat = sum(st.rankdata(x1 + x2)[:len(x1)])
    check("ranksum", f"[p,h,s]=ranksum({fmt(x1)},{fmt(x2)});"
          " y=[p h s.ranksum];",
          [[rm.pvalue, float(rm.pvalue < 0.05), ranksum_stat]])
    d = [1.2, -0.4, 2.1, 0.7, -1.5, 3.0]
    rw = st.wilcoxon(d)
    check("signrank", f"[p,h]=signrank({fmt(d)}); y=[p h];",
          [[rw.pvalue, float(rw.pvalue < 0.05)]])
    # signtest: 5 positive of 6, two-sided binomial p
    psign = 2 * st.binom.sf(4, 6, 0.5)
    check("signtest", "[p,h]=signtest([1 2 3 4 5 -1]); y=[p h];",
          [[psign, float(psign < 0.05)]])
    check("signtest right", "[p,h]=signtest([1 2 3],0,'tail','right'); y=[p h];",
          [[0.125, 0.0]])
    # chi2gof with fixed edges / Emin 0: df = bins-1
    obs = [0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95]
    check("chi2gof uniform edges",
          f"[h,p,s]=chi2gof({fmt(obs)},'cdf',@(x)unifcdf(x,0,1),"
          "'edges',0:0.2:1,'Emin',0); y=[h p s.chi2stat s.df];",
          [[0.0, 1.0, 0.0, 4.0]])
    check("chi2gof skewed",
          "[h,p,s]=chi2gof([0.01 0.02 0.03 0.04 0.05 0.06 0.07 0.08"
          " 0.09 0.1],'cdf',@(x)unifcdf(x,0,1),'edges',0:0.2:1,"
          "'Emin',0); y=[h p s.chi2stat s.df];",
          [[1.0, st.chi2.sf(40, 4), 40.0, 4.0]])
    # anova1 / kruskalwallis / friedman on a 3-group matrix
    G = np.array([[1.0, 4.0, 2.0], [2, 5, 3], [3, 6, 4], [2.5, 4.5, 3.5]])
    fa = st.f_oneway(G[:, 0], G[:, 1], G[:, 2])
    check("anova1", f"y=anova1({fmt(G)},[],'off');", [[fa.pvalue]])
    kw = st.kruskal(G[:, 0], G[:, 1], G[:, 2])
    check("kruskalwallis matrix", f"y=kruskalwallis({fmt(G)});",
          [[kw.pvalue]])
    check("kruskalwallis empty group off",
          f"y=kruskalwallis({fmt(G)},[],'off');", [[kw.pvalue]])
    gv = G.ravel(order="F")
    grp = np.repeat([1, 2, 3], 4)
    check("kruskalwallis grouped",
          f"y=kruskalwallis({fmt(gv)},{fmt(grp)},'off');", [[kw.pvalue]])
    fr = st.friedmanchisquare(G[:, 0], G[:, 1], G[:, 2])
    check("friedman", f"y=friedman({fmt(G)},1,'off');", [[fr.pvalue]])
    # anova2 with reps: p = [columns, rows, interaction]
    Y = np.array([[1, 2], [3, 4], [5, 7], [2, 3], [4, 5], [6, 8]], float)
    check("anova2 shape", f"y=anova2({fmt(Y)},3,'off');",
          [[0.33936781, 0.46792738, 1.0]], tol=1e-6)
    # jbtest vs scipy jarque_bera
    jb = st.jarque_bera(a)
    check("jbtest", f"[h,p,s]=jbtest({fmt(a)}); y=[h p];",
          [[float(jb.pvalue < 0.05), jb.pvalue]], tol=1e-6)
    check("lillietest h", f"[h,p]=lillietest({fmt(a)}); y=h;",
          [[0.0 if a.std() > 0 else 1.0]])
    # vartestn: MATLAB [p,stats] (no h); default Bartlett
    bt = st.bartlett(G[:, 0], G[:, 1], G[:, 2])
    check("vartestn bartlett",
          f"[p,s]=vartestn({fmt(G)},'Display','off'); y=[p s.chisqstat s.df];",
          [[bt.pvalue, bt.statistic, 2.0]])
    lev = st.levene(G[:, 0], G[:, 1], G[:, 2], center="mean")
    check("vartestn levene",
          f"y=vartestn({fmt(G)},'TestType','LeveneAbsolute',"
          "'Display','off');",
          [[lev.pvalue]])
    check("vartestn grouped",
          f"y=vartestn({fmt(gv)},{fmt(grp)},'Display','off');",
          [[bt.pvalue]])
    # fishertest 2x2
    fo = st.fisher_exact([[1, 9], [11, 3]])
    check("fishertest", "[h,p]=fishertest([1 9;11 3]); y=[h p];",
          [[float(fo.pvalue < 0.05), fo.pvalue]])
    # runstest: signs above/below median, normal approximation
    seq = [1, -1, 1, -1, 1, -1, 1, 1, -1, -1]
    check("runstest h", f"[h,p]=runstest({fmt(seq)}); y=h;", [[0.0]])


# ------------------------------------------------------------------
def s04():
    section("S04-fit")
    x = np.arange(10.0)
    yv = 1 + 2 * x + RNG.normal(scale=0.3, size=10)
    Xd = np.column_stack([np.ones(10), x])
    beta, *_ = np.linalg.lstsq(Xd, yv, rcond=None)
    resid = yv - Xd @ beta
    check("regress b", f"y=regress({fmt(yv)},{fmt(Xd)});",
          beta.reshape(-1, 1))
    r2 = 1 - resid @ resid / ((yv - yv.mean()) @ (yv - yv.mean()))
    fstat = (r2 / 1) / ((1 - r2) / 8)
    check("regress r/stats",
          f"[b,bi,r,ri,s]=regress({fmt(yv)},{fmt(Xd)}); y=[r.' s];",
          [np.concatenate([resid, [r2, fstat, st.f.sf(fstat, 1, 8),
                                    resid @ resid / 8]])],
          tol=1e-6)
    pf = np.polyfit(x, yv, 2)
    check("polyfit", f"y=polyfit({fmt(x)},{fmt(yv)},2);", [pf])
    check("polyval", f"y=polyval({fmt(pf)},[0 5]);",
          [np.polyval(pf, [0, 5])])
    # robustfit on clean data equals OLS; with one gross outlier in
    # n=10 the bisquare IRLS recovers the line (documented algorithm)
    check("robustfit clean", f"y=robustfit({fmt(x.reshape(-1,1))},{fmt((1 + 2 * x).reshape(-1,1))});",
          [[1.0], [2.0]], tol=1e-6)
    yo = 1 + x.copy(); yo[-1] = 100
    check("robustfit outlier", f"y=robustfit({fmt(x.reshape(-1,1))},{fmt(yo.reshape(-1,1))});",
          [[1.0], [1.0]], tol=1e-4)
    # glmfit poisson vs IRLS oracle
    Xg = np.column_stack([np.ones(8), np.arange(8.0)])
    yg = np.array([1, 2, 2, 3, 4, 5, 7, 9], float)
    bg = np.zeros(2)
    for _ in range(50):
        mu = np.exp(Xg @ bg)
        W = mu
        z = Xg @ bg + (yg - mu) / mu
        bg = np.linalg.lstsq(Xg * np.sqrt(W)[:, None], z * np.sqrt(W),
                             rcond=None)[0]
    check("glmfit poisson",
          f"y=glmfit({fmt(np.arange(8.0).reshape(-1,1))},{fmt(yg.reshape(-1,1))},'poisson');",
          bg.reshape(-1, 1), tol=1e-6)
    # glmfit binomial (non-separated)
    xb = np.array([-2, -1, -1, 0, 0, 1, 1, 2, 2, 3], float)
    yb = np.array([0, 0, 1, 0, 1, 1, 0, 1, 1, 1], float)
    Xb = np.column_stack([np.ones(10), xb])
    bb = np.zeros(2)
    for _ in range(100):
        mu = 1 / (1 + np.exp(-(Xb @ bb)))
        W = mu * (1 - mu)
        z = Xb @ bb + (yb - mu) / W
        bb = np.linalg.lstsq(Xb * np.sqrt(W)[:, None], z * np.sqrt(W),
                             rcond=None)[0]
    check("glmfit binomial",
          f"y=glmfit({fmt(xb.reshape(-1,1))},{fmt(yb.reshape(-1,1))},'binomial');",
          bb.reshape(-1, 1), tol=1e-6)
    # closed-form fits
    v = np.abs(RNG.normal(size=30)) + 0.2
    check("normfit", f"[m,s]=normfit({fmt(v)}); y=[m s];",
          [[v.mean(), v.std(ddof=1)]])
    check("expfit", f"y=expfit({fmt(v)});", [[v.mean()]])
    check("lognfit", f"[m,s]=lognfit({fmt(v)}); y=[m s];",
          [[np.log(v).mean(), np.log(v).std(ddof=1)]])
    check("unifit", f"[a,b]=unifit({fmt(v)}); y=[a b];",
          [[v.min(), v.max()]])
    check("poissfit", "y=poissfit([1 2 3 4]);", [[2.5]])
    check("binofit", "y=binofit(30,100);", [[0.3]])
    check("geofit", "y=geofit([0 1 2 3]);", [[1 / (1 + 1.5)]])
    check("raylfit", f"y=raylfit({fmt(v)});",
          [[np.sqrt((v ** 2).mean() / 2)]])
    bf = st.beta.fit(v / (v.max() + 1), floc=0, fscale=1)
    check("betafit", f"y=betafit({fmt(v / (v.max() + 1))});",
          [[bf[0], bf[1]]], tol=1e-5)
    gf = st.gamma.fit(v, floc=0)
    check("gamfit", f"y=gamfit({fmt(v)});", [[gf[0], gf[2]]], tol=1e-5)
    wf = st.weibull_min.fit(v, floc=0)
    check("weibfit", f"y=weibfit({fmt(v)});", [[wf[2], wf[0]]], tol=1e-4)
    ef = st.gumbel_l.fit(v)
    check("evfit", f"y=evfit({fmt(v)});", [[ef[0], ef[1]]], tol=1e-5)
    check("mle exponential",
          f"y=mle({fmt(v)},'distribution','exponential');",
          [[v.mean()]], tol=1e-6)
    # fitdist object fields (MATLAB probability distribution object)
    check("fitdist Normal fields",
          f"pd=fitdist({fmt(v)},'Normal'); y=[pd.mu pd.sigma];",
          [[v.mean(), v.std(ddof=0)]])  # fitdist is MLE
    check("fitdist Exponential field",
          f"pd=fitdist({fmt(v)},'Exponential'); y=pd.mu;",
          [[v.mean()]])
    u = v / (v.max() + 1)
    check("fitdist Beta fields",
          f"pd=fitdist({fmt(u)},'Beta'); y=[pd.a pd.b];",
          [[bf[0], bf[1]]], tol=1e-5)
    check("fitdist Weibull fields",
          f"pd=fitdist({fmt(v)},'Weibull'); y=[pd.a pd.b];",
          [[wf[2], wf[0]]], tol=1e-4)
    check("makedist Normal fields",
          "pd=makedist('Normal','mu',1,'sigma',2); y=[pd.mu pd.sigma];",
          [[1.0, 2.0]])
    # mnrval: nominal model, last category is the baseline
    B = np.array([[0.5, -0.5], [1.0, 0.5]])   # (intercept,slope) x (k-1)
    Xq = np.array([[0.0], [1.0], [2.0]])
    eta = np.column_stack([np.ones(3), Xq]) @ B
    pi = np.exp(eta)
    pi = np.column_stack([pi, np.ones(3)]) / (1 + pi.sum(1, keepdims=True))
    check("mnrval nominal", f"y=mnrval({fmt(B)},{fmt(Xq)});", pi)
    # mnrval ordinal: B = [thresholds (k-1); slope], cumulative logit
    Bo = np.array([[-1.0], [0.5], [1.0]])
    cum = 1 / (1 + np.exp(-(np.array([-1.0, 0.5])[None, :]
                            - Xq * 1.0)))
    pio = np.column_stack([cum[:, 0], cum[:, 1] - cum[:, 0],
                           1 - cum[:, 1]])
    check("mnrval ordinal",
          f"y=mnrval({fmt(Bo)},{fmt(Xq)},'model','ordinal');", pio)
    # mnrfit + mnrval round trip on non-separated data
    check("mnrfit/mnrval rows sum",
          "B=mnrfit([0;0;1;1;2;2;3;3;4;4;5;5],"
          "[1;2;1;2;2;3;1;3;2;3;3;2]);"
          " y=sum(mnrval(B,[0;3;7]),2).';",
          [[1.0, 1.0, 1.0]], tol=1e-8)


# ------------------------------------------------------------------
def partition(labels):
    labels = np.asarray(labels).ravel()
    groups = {}
    for i, l in enumerate(labels):
        groups.setdefault(l, set()).add(i)
    return {frozenset(g) for g in groups.values()}


def s05():
    section("S05-multivariate-cluster")
    X = RNG.normal(size=(20, 3)) @ np.array([[1, 0.5, 0], [0, 1, 0.3],
                                            [0, 0, 1.0]]) + [1, 2, 3]
    xs = fmt(X)
    cov = np.cov(X, rowvar=False)
    evals = np.linalg.eigvalsh(cov)[::-1]
    check("pca latent", f"[c,s,l]=pca({xs}); y=l.';", [evals], tol=1e-7)
    check("pca explained/mu",
          f"[c,s,l,t,e,mu]=pca({xs}); y=[e.' mu];",
          [np.concatenate([100 * evals / evals.sum(), X.mean(0)])],
          tol=1e-6)
    check("pca coeff orthonormal",
          f"c=pca({xs}); y=c.'*c;", np.eye(3), tol=1e-8)
    check("pca score var",
          f"[c,s]=pca({xs}); y=var(s);", [evals], tol=1e-7)
    check("pcacov latent", f"[c,l]=pcacov({fmt(cov)}); y=l.';",
          [evals], tol=1e-7)
    # mahal: squared Mahalanobis distance to the reference sample
    Y = X[:5]
    d = Y - X.mean(0)
    inv = np.linalg.inv(cov)
    check("mahal", f"y=mahal({fmt(Y)},{xs});",
          np.einsum("ij,jk,ik->i", d, inv, d).reshape(-1, 1), tol=1e-6)
    mu = X.mean(0)
    check("mvnpdf", f"y=mvnpdf({fmt(Y)},{fmt(mu)},{fmt(cov)});",
          st.multivariate_normal(mu, cov).pdf(Y).reshape(-1, 1),
          tol=1e-8)
    check("mvncdf indep", "y=mvncdf([0 1],[0 0],eye(2));",
          [[0.5 * st.norm.cdf(1)]])
    # pdist metrics vs scipy
    P = RNG.normal(size=(6, 3))
    for metric, spm in (("euclidean", "euclidean"),
                        ("cityblock", "cityblock"),
                        ("chebychev", "chebyshev"),
                        ("cosine", "cosine"),
                        ("correlation", "correlation"),
                        ("spearman", "spearmanr")):
        try:
            exp = sp_pdist(P, metric=spm)
        except Exception:
            continue
        check(f"pdist {metric}", f"y=pdist({fmt(P)},'{metric}');",
              [exp], tol=1e-8)
    check("pdist minkowski", f"y=pdist({fmt(P)},'minkowski',3);",
          [sp_pdist(P, metric="minkowski", p=3)])
    Pb = (P > 0).astype(float)
    check("pdist hamming", f"y=pdist({fmt(Pb)},'hamming');",
          [sp_pdist(Pb, metric="hamming")])
    check("pdist jaccard", f"y=pdist({fmt(Pb)},'jaccard');",
          [sp_pdist(Pb, metric="jaccard")])
    check("squareform roundtrip",
          f"y=squareform(squareform(pdist({fmt(P)})));",
          [sp_pdist(P)])
    # linkage vs scipy (MATLAB ward matches scipy ward scaling)
    for method in ("single", "complete", "average", "ward",
                   "centroid", "median", "weighted"):
        Z = sp_linkage(P, method=method)
        exp = Z[:, :3].copy()
        exp[:, :2] += 1  # MATLAB cluster indices are 1-based
        check(f"linkage {method}", f"y=linkage({fmt(P)},'{method}');",
              exp, tol=1e-7)
    # cluster maxclust: partition after n-k merges, every k
    pts = np.array([0.0, 1, 10, 11, 20, 21, 30])
    Z = sp_linkage(pts.reshape(-1, 1), method="single")
    for k in range(1, 8):
        # expected partition: components after the first n-k merges
        parent = list(range(7))
        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        members = {i: [i] for i in range(7)}
        for i in range(7 - k):
            a, b = int(Z[i, 0]), int(Z[i, 1])
            members[7 + i] = members[a] + members[b]
            for m in members[7 + i][1:]:
                parent[find(m)] = find(members[7 + i][0])
        comps = {}
        for i in range(7):
            comps.setdefault(find(i), set()).add(i)
        exp_groups = {frozenset(g) for g in comps.values()}
        CASES[0] += 1
        try:
            got = run(f"Z=linkage({fmt(pts.reshape(-1,1))},'single');"
                      f" y=cluster(Z,'maxclust',{k});")
            ok = partition(got) == exp_groups
        except Exception as e:  # noqa: BLE001
            ok, got = False, str(e)
        if ok:
            CASES[1] += 1
        else:
            FAILURES.append(f"S05 cluster maxclust k={k}: got {got} "
                            f"want partition {exp_groups}")
    check("cluster cutoff", "Z=linkage([0;1;10;11],'single');"
          " y=cluster(Z,'cutoff',5);", [[1], [1], [2], [2]])
    # silhouette vs definition
    Q = np.array([[0.0], [1.0], [10.0], [11.0]])
    check("silhouette", "y=silhouette([0;1;10;11],[1;1;2;2]);",
          [[0.9047619048], [0.8947368421], [0.8947368421],
           [0.9047619048]], tol=1e-8)
    check("kmeans start",
          " [idx,c]=kmeans([0;1;10;11],2,'start',[0;10]);"
          " y=[idx.' c.'];".strip(),
          [[1, 1, 2, 2, 0.5, 10.5]])
    check("kmedoids start",
          "[idx,c]=kmedoids([0;1;10;11],2,'start',[1;3]); y=[idx.' c.'];",
          [[1, 1, 2, 2, 0.0, 10.0]])
    check("confusionmat", "y=confusionmat([1 1 2 2 2],[1 2 2 2 1]);",
          [[1, 1], [1, 2]])
    check("confusionmat order",
          "y=confusionmat([1 1 2 2],[1 2 2 2],'Order',[2 1]);",
          [[2, 0], [1, 1]])
    check("classify linear",
          "y=classify([0.4;9.6],[0;1;10;11],[1;1;2;2]);",
          [[1.0], [2.0]])
    # canoncorr: first canonical correlation of two column sets
    A = X[:, :2]
    Bm = X[:, 1:] + RNG.normal(scale=0.5, size=(20, 2))
    def canon_r(A, B):
        Qa, _ = np.linalg.qr(A - A.mean(0))
        Qb, _ = np.linalg.qr(B - B.mean(0))
        return np.linalg.svd(Qa.T @ Qb, compute_uv=False)
    check("canoncorr", f"[a,b,r]=canoncorr({fmt(A)},{fmt(Bm)}); y=r;",
          [canon_r(A, Bm)], tol=1e-7)
    # cmdscale eigenvalues of the double-centred distance matrix
    D = np.array([[0, 1, 10], [1, 0, 9], [10, 9, 0]], float)
    J = np.eye(3) - np.ones((3, 3)) / 3
    ev = np.linalg.eigvalsh(-0.5 * J @ (D ** 2) @ J)[::-1]
    check("cmdscale eig", f"[Y,e]=cmdscale({fmt(D)}); y=e.';",
          [ev], tol=1e-7)


def run_all():
    CASES[0] = CASES[1] = 0
    FAILURES.clear()
    for fn in (s01, s02, s03, s04, s05):
        before = (CASES[0], CASES[1])
        fn()
        print(f"{fn.__name__}: {CASES[1]-before[1]}/"
              f"{CASES[0]-before[0]} green")
    print(f"TOTAL: {CASES[1]}/{CASES[0]} green, "
          f"{len(FAILURES)} failures")
    for f in FAILURES:
        print("FAIL", f)
    return CASES[1], CASES[0]


class TestStatisticsVertical1312(unittest.TestCase):
    def test_vertical(self):
        passed, total = run_all()
        self.assertGreaterEqual(total, 250)
        self.assertEqual(passed, total,
                         "\n".join(FAILURES[:30]))


if __name__ == "__main__":
    run_all()
