#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1171 differential fuzzer: advanced statistical distributions (Lane 2).

Family choice, with coverage evidence: probability distributions were
fuzzed at steps 274 and 342 (pdf/cdf/inv of the then-registered named
families, stat/like, and the four families added then: rice, nakagami,
logistic, tlocationscale) and descriptive statistics at 1036; the family
is not among the recent ones (wavelet 1166, control 1159, financial 1153,
optimization 1147, image 1140, geometry 1135, categorical 1130, table
1126, signal 1115, graph 1110, datetime 1105, sparse 1099).  Since 342
the registry gained an object surface (makedist, fitdist returning a
struct-like object, generic pdf/cdf/icdf/random by distribution name,
copula, ksdensity, ecdf, gmdistribution) that no fuzz pass has asserted.
This pass fuzzes exactly that uncovered surface: makedist for every
documented distribution, probability-distribution object methods
(pdf/cdf/icdf/random/mean/var/std/median/iqr/truncate/negloglik/
paramci/prob and the Truncation/InputData properties), fitdist for every
documented distribution name and its Censoring/Frequency/By options,
the generic-name forms of Triangular/Loglogistic/Stable, multivariate
forms (mvtpdf/mvtrnd, wishrnd/iwishrnd, corr2cov/cov2corr, the
two-argument mvncdf), gmdistribution object methods, and the documented
distribution plot names.  Green ground re-asserted against SciPy:
generic pdf/cdf/icdf/'upper' for 26 distributions, named upper-tail
cdf, inverse boundaries, invalid-parameter NaN, fitdist's eight
supported names against closed-form/SciPy MLE, makedist Normal and
tLocationScale fields and defaults, copula pdf/cdf/stat, ksdensity
functions and kernels, ecdf forms, mvnpdf/mvncdf/mvnrnd, random size
forms and reproducibility, mle forms, and *stat mean/variance.

Oracle-proven (SciPy or closed form in this script): every green value
above, plus the Triangular pdf/cdf/icdf values (scipy.stats.triang with
c=(b-a)/(c-a)) and the Loglogistic closed form.  Doc-assumed (documented
MathWorks forms from memory, no live MATLAB on this machine; labelled as
such in the note): the makedist distribution list and parameter names,
object method and property names, the fitdist distribution list and its
Censoring/Frequency/By options, Stable generic forms (asserted only as
finite/in-range, never exact values, because the parameterisation is not
independently verified here), mvtpdf/mvtrnd/wishrnd/iwishrnd/corr2cov/
cov2corr existence, the two-argument mvncdf(X,Sigma) form,
gmdistribution methods (pdf/cdf/random/posterior/cluster/mahal), and the
plot names histfit/probplot/cdfplot/normplot/weibplot (exist only).

Not asserted: exact error text, Stable exact values, Kernel and
PiecewiseLinear exact values (only that fitdist accepts the names),
random values themselves (shape, support and reproducibility only),
paramci/negloglik exact values (existence of the method only, via a
call that must return finite numbers of the documented shape).
"""
from collections import Counter

import numpy as np
from scipy import stats

import mr

SEED = 11711171
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)


def fmt(x):
    return "%.17g" % float(x)


def vec(v):
    v = np.asarray(v, dtype=float).ravel()
    return "[" + " ".join(fmt(x) for x in v) + "]"


def run(src, var="y"):
    r = mr.run_source(src)
    v = r.env[var]
    if isinstance(v, np.ndarray):
        return np.asarray(v, dtype=float)
    data = getattr(v, "data", None)
    if isinstance(data, list):
        return np.asarray(data, dtype=float)
    return v


def check(cls, src, want, tol=1e-8):
    """One case; elements = size of want; error counts every element."""
    global CASES, ELEMENTS
    CASES += 1
    want = np.asarray(want, dtype=float)
    ELEMENTS += int(want.size)
    try:
        got = run(src)
        got = np.asarray(got, dtype=float)
    except Exception as e:  # noqa: BLE001 - any error is a mismatch here
        MISMATCHES.append((cls, src, "error: %s" % e, int(want.size)))
        return
    if got.shape != want.shape:
        if got.size == want.size:
            got = got.reshape(want.shape)
        else:
            MISMATCHES.append((cls, src, "shape %s want %s" % (got.shape, want.shape),
                               int(want.size)))
            return
    bad = 0
    for g, w in zip(got.ravel(), want.ravel()):
        if np.isnan(w):
            ok = np.isnan(g)
        elif np.isinf(w):
            ok = np.isinf(g) and np.sign(g) == np.sign(w)
        else:
            ok = np.isfinite(g) and abs(g - w) <= tol + tol * abs(w)
        bad += 0 if ok else 1
    if bad:
        MISMATCHES.append((cls, src, "got %s want %s" % (got.ravel()[:4], want.ravel()[:4]), bad))


def check_pred(cls, src, n_elem, pred):
    """Case whose oracle is a predicate on the returned array."""
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += n_elem
    try:
        got = np.asarray(run(src), dtype=float)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "error: %s" % e, n_elem))
        return
    bad = pred(got)
    if bad:
        MISMATCHES.append((cls, src, "predicate failed, %d bad" % bad, bad))


# ---------------------------------------------------------------- green:
# generic pdf/cdf/icdf/'upper' for 26 distributions vs SciPy.
# (name, matlab params, scipy dist, x grid, p grid)
def _ig_cdf(x, mu, lam):
    from scipy.special import ndtr
    return ndtr(np.sqrt(lam / x) * (x / mu - 1)) + np.exp(2 * lam / mu) * ndtr(
        -np.sqrt(lam / x) * (x / mu + 1))


GENERIC = [
    ("Beta", [2.0, 3.0], stats.beta(2, 3), np.linspace(0.05, 0.95, 8)),
    ("Binomial", [10, 0.4], stats.binom(10, 0.4), np.arange(0, 11, 2.0)),
    ("BirnbaumSaunders", [1.3, 0.5], stats.fatiguelife(0.5, scale=1.3), np.linspace(0.3, 3, 8)),
    ("Burr", [1.2, 2.0, 3.0], stats.burr12(2, 3, scale=1.2), np.linspace(0.1, 3, 8)),
    ("ChiSquare", [4.0], stats.chi2(4), np.linspace(0.5, 10, 8)),
    ("DiscreteUniform", [6], stats.randint(1, 7), np.arange(1, 7.0)),
    ("Exponential", [2.0], stats.expon(scale=2), np.linspace(0.1, 5, 8)),
    ("ExtremeValue", [0.5, 1.2], stats.gumbel_l(loc=0.5, scale=1.2), np.linspace(-2, 3, 8)),
    ("F", [5.0, 10.0], stats.f(5, 10), np.linspace(0.1, 3, 8)),
    ("Gamma", [2.0, 3.0], stats.gamma(2, scale=3), np.linspace(0.5, 15, 8)),
    ("GeneralizedExtremeValue", [0.15, 1.1, 0.3],
     stats.genextreme(-0.15, loc=0.3, scale=1.1), np.linspace(-0.5, 4, 8)),
    ("GeneralizedPareto", [0.2, 1.1, 0.3],
     stats.genpareto(0.2, loc=0.3, scale=1.1), np.linspace(0.4, 5, 8)),
    ("Geometric", [0.3], stats.geom(0.3, loc=-1), np.arange(0, 8.0)),
    ("HalfNormal", [0.2, 1.1], stats.halfnorm(loc=0.2, scale=1.1), np.linspace(0.3, 3, 8)),
    ("Hypergeometric", [100, 20, 10], stats.hypergeom(100, 20, 10), np.arange(0, 7.0)),
    ("Logistic", [0.3, 1.1], stats.logistic(loc=0.3, scale=1.1), np.linspace(-3, 4, 8)),
    ("Lognormal", [0.2, 0.7], stats.lognorm(0.7, scale=np.exp(0.2)), np.linspace(0.2, 4, 8)),
    ("Nakagami", [2.0, 3.0], stats.nakagami(2, scale=np.sqrt(3)), np.linspace(0.2, 3, 8)),
    ("NegativeBinomial", [5.0, 0.4], stats.nbinom(5, 0.4), np.arange(0, 16, 2.0)),
    ("Normal", [0.5, 1.4], stats.norm(0.5, 1.4), np.linspace(-3, 4, 8)),
    ("Poisson", [3.0], stats.poisson(3), np.arange(0, 9.0)),
    ("Rayleigh", [1.3], stats.rayleigh(scale=1.3), np.linspace(0.1, 3.5, 8)),
    ("Rician", [1.1, 0.9], stats.rice(1.1 / 0.9, scale=0.9), np.linspace(0.1, 3.5, 8)),
    ("tLocationScale", [0.3, 1.2, 6.0], stats.t(6, loc=0.3, scale=1.2), np.linspace(-3, 4, 8)),
    ("Uniform", [-1.0, 2.0], stats.uniform(-1, 3), np.linspace(-0.9, 1.9, 8)),
    ("Weibull", [1.4, 2.0], stats.weibull_min(2, scale=1.4), np.linspace(0.1, 3, 8)),
]
PGRID = np.array([0.02, 0.1, 0.25, 0.5, 0.75, 0.9, 0.98])
for rep in range(6):
    for name, params, dist, xs in GENERIC:
        ps = ",".join(fmt(p) for p in params)
        _pdf = dist.pdf if hasattr(dist, "pdf") else dist.pmf
        check("GREEN-generic-pdf", "y=pdf('%s',%s,%s);" % (name, vec(xs), ps), _pdf(xs))
        check("GREEN-generic-cdf", "y=cdf('%s',%s,%s);" % (name, vec(xs), ps), dist.cdf(xs))
        check("GREEN-generic-upper", "y=cdf('%s',%s,%s,'upper');" % (name, vec(xs), ps),
              dist.sf(xs))
        check("GREEN-generic-icdf", "y=icdf('%s',%s,%s);" % (name, vec(PGRID), ps),
              dist.ppf(PGRID), tol=1e-7)
# InverseGaussian closed form (scipy parameterisation avoided on purpose)
for rep in range(6):
    mu, lam = 1.3, 2.1
    xs = np.linspace(0.2, 4, 8)
    pdf = np.sqrt(lam / (2 * np.pi * xs ** 3)) * np.exp(-lam * (xs - mu) ** 2 / (2 * mu ** 2 * xs))
    check("GREEN-generic-pdf", "y=pdf('InverseGaussian',%s,%s,%s);" % (vec(xs), fmt(mu), fmt(lam)), pdf)
    check("GREEN-generic-cdf", "y=cdf('InverseGaussian',%s,%s,%s);" % (vec(xs), fmt(mu), fmt(lam)),
          _ig_cdf(xs, mu, lam))

# named upper-tail cdf, inverse boundaries, invalid-parameter NaN
for rep in range(8):
    xs = np.linspace(-2, 2, 8)
    check("GREEN-named-upper", "y=normcdf(%s,0,1,'upper');" % vec(xs), stats.norm.sf(xs))
    check("GREEN-named-upper", "y=tcdf(%s,5,'upper');" % vec(xs), stats.t.sf(xs, 5))
    check("GREEN-named-upper", "y=chi2cdf(%s,4,'upper');" % vec(np.abs(xs) + 0.5),
          stats.chi2.sf(np.abs(xs) + 0.5, 4))
    check("GREEN-inv-boundary", "y=norminv([0 0.5 1],1,2);", [-np.inf, 1.0, np.inf])
    check("GREEN-inv-boundary", "y=betainv([0 1],2,3);", [0.0, 1.0])
    check("GREEN-inv-boundary", "y=expinv([0 1],2);", [0.0, np.inf])
    check("GREEN-invalid-nan", "y=normpdf(0,0,-1);", [np.nan])
    check("GREEN-invalid-nan", "y=betapdf(0.5,-1,2);", [np.nan])
    check("GREEN-invalid-nan", "y=binopdf(2,10,1.5);", [np.nan])
    check("GREEN-invalid-nan", "y=norminv(1.5,0,1);", [np.nan])
    check("GREEN-invalid-nan", "y=chi2inv(0.5,-3);", [np.nan])

# *stat mean/variance vs SciPy
STAT = [
    ("betastat(2,3)", stats.beta(2, 3)), ("binostat(10,0.4)", stats.binom(10, 0.4)),
    ("chi2stat(4)", stats.chi2(4)), ("evstat(0.5,1.2)", stats.gumbel_l(0.5, 1.2)),
    ("expstat(2)", stats.expon(scale=2)), ("fstat(5,10)", stats.f(5, 10)),
    ("gamstat(2,3)", stats.gamma(2, scale=3)), ("geostat(0.3)", stats.geom(0.3, loc=-1)),
    ("gevstat(0.15,1.1,0.3)", stats.genextreme(-0.15, loc=0.3, scale=1.1)),
    ("gpstat(0.2,1.1,0.3)", stats.genpareto(0.2, loc=0.3, scale=1.1)),
    ("hygestat(100,20,10)", stats.hypergeom(100, 20, 10)),
    ("lognstat(0.2,0.7)", stats.lognorm(0.7, scale=np.exp(0.2))),
    ("nbinstat(5,0.4)", stats.nbinom(5, 0.4)), ("ncx2stat(5,2)", stats.ncx2(5, 2)),
    ("ncfstat(5,10,2)", stats.ncf(5, 10, 2)), ("normstat(0.5,1.4)", stats.norm(0.5, 1.4)),
    ("poisstat(3)", stats.poisson(3)), ("raylstat(1.3)", stats.rayleigh(scale=1.3)),
    ("tstat(6)", stats.t(6)), ("unidstat(6)", stats.randint(1, 7)),
    ("unifstat(-1,2)", stats.uniform(-1, 3)), ("wblstat(1.4,2)", stats.weibull_min(2, scale=1.4)),
]
for rep in range(4):
    for call, dist in STAT:
        check("GREEN-stat", "[m,v]=%s; y=[m v];" % call, [dist.mean(), dist.var()], tol=1e-7)

# fitdist supported names vs closed-form MLE; makedist Normal/tLS fields
DATA = np.array([1.2, 2.1, 2.8, 3.4, 4.0, 4.6, 5.3, 6.1])
for rep in range(6):
    d = vec(DATA) + "'"
    check("GREEN-fitdist", "pd=fitdist(%s,'Normal'); y=pd.ParameterValues;" % d,
          [DATA.mean(), DATA.std(ddof=0)])
    check("GREEN-fitdist", "pd=fitdist(%s,'Normal'); y=[pd.Mean pd.Variance pd.NLogL];" % d,
          [DATA.mean(), DATA.var(ddof=0),
           -np.sum(stats.norm.logpdf(DATA, DATA.mean(), DATA.std(ddof=0)))])
    check("GREEN-fitdist", "pd=fitdist(%s,'Exponential'); y=pd.ParameterValues;" % d,
          [DATA.mean()])
    check("GREEN-fitdist", "pd=fitdist([1 2 3 3 4 5]','Poisson'); y=pd.ParameterValues;", [3.0])
    check("GREEN-fitdist", "pd=fitdist(%s,'Uniform'); y=pd.ParameterValues;" % d,
          [DATA.min(), DATA.max()])
    check("GREEN-makedist", "pd=makedist('Normal','mu',1.5,'sigma',2.5); y=[pd.mu pd.sigma pd.NumParameters];",
          [1.5, 2.5, 2.0])
    check("GREEN-makedist", "pd=makedist('Normal'); y=[pd.mu pd.sigma];", [0.0, 1.0])
    check("GREEN-makedist",
          "pd=makedist('tLocationScale','mu',0.3,'sigma',1.2,'nu',6); y=pd.ParameterValues;",
          [0.3, 1.2, 6.0])

# copula, ksdensity, ecdf, multivariate green, random forms, mle
for rep in range(6):
    u = np.array([[0.5, 0.5], [0.2, 0.8], [0.9, 0.3]])
    rho = 0.5
    z = stats.norm.ppf(u)
    gauss_pdf = np.exp(-(rho ** 2 * (z[:, 0] ** 2 + z[:, 1] ** 2)
                         - 2 * rho * z[:, 0] * z[:, 1]) / (2 * (1 - rho ** 2))) / np.sqrt(1 - rho ** 2)
    check("GREEN-copula", "y=copulapdf('Gaussian',%s,[1 0.5;0.5 1]);"
          % ("[" + ";".join(vec(r)[1:-1] for r in u) + "]"), gauss_pdf, tol=1e-7)
    check("GREEN-copula", "y=copulastat('Clayton',2);", [0.5])
    check("GREEN-copula", "y=copulastat('Gaussian',[1 0.5;0.5 1]);",
          [[1.0, 1 / 3], [1 / 3, 1.0]])
    check("GREEN-ksdensity", "y=ksdensity([1 2 3 4 5],3,'Function','cdf');", [0.5], tol=1e-6)
    check("GREEN-ksdensity", "y=ksdensity([1 2 3 4 5],0.5,'Function','icdf');", [3.0], tol=1e-6)
    check("GREEN-ecdf", "[f,x]=ecdf([3 1 2]); y=f;", [0, 1 / 3, 2 / 3, 1.0])
    check("GREEN-ecdf", "[f,x]=ecdf([3 1 2],'Function','survivor'); y=f;", [1.0, 2 / 3, 1 / 3, 0])
    check("GREEN-mvn", "y=mvnpdf([0 0;1 1],[0 0],[1 0.5;0.5 1]);",
          stats.multivariate_normal.pdf([[0, 0], [1, 1]], [0, 0], [[1, 0.5], [0.5, 1]]), tol=1e-7)
    check("GREEN-mvn", "y=mvncdf([0 0],[0 0],[1 0;0 1]);", [0.25], tol=1e-7)
    check("GREEN-mvn", "y=mvncdf([-1 -1],[1 1],[0 0],[1 0;0 1]);",
          [stats.multivariate_normal.cdf([1, 1], [0, 0], np.eye(2))
           - 2 * stats.multivariate_normal.cdf([-1, 1], [0, 0], np.eye(2))
           + stats.multivariate_normal.cdf([-1, -1], [0, 0], np.eye(2))], tol=1e-6)
    check_pred("GREEN-random", "rng(7); y=random('Normal',0,1,3,4);", 12,
               lambda g: 0 if g.shape == (3, 4) and np.all(np.isfinite(g)) else 12)
    check_pred("GREEN-random", "rng(7); a=random('Beta',2,3,2,5); rng(7); b=random('Beta',2,3,2,5); y=a-b;",
               10, lambda g: int(np.sum(np.abs(g) > 0)))
    check("GREEN-mle", "y=mle(%s','distribution','normal');" % vec(DATA),
          [DATA.mean(), DATA.std(ddof=0)])

# ------------------------------------------------------------- defects:
# D01 makedist builds only Normal/tLocationScale (doc-assumed list/names)
MAKEDIST = [
    ("Beta", "'a',2,'b',3", 2), ("Binomial", "'n',10,'p',0.4", 2),
    ("BirnbaumSaunders", "'beta',1.3,'gamma',0.5", 2), ("Burr", "'alpha',1.2,'c',2,'k',3", 3),
    ("ChiSquare", "'nu',4", 1), ("DiscreteUniform", "'N',6", 1),
    ("Exponential", "'mu',2", 1), ("ExtremeValue", "'mu',0.5,'sigma',1.2", 2),
    ("F", "'nu1',5,'nu2',10", 2), ("Gamma", "'a',2,'b',3", 2),
    ("GeneralizedExtremeValue", "'k',0.15,'sigma',1.1,'mu',0.3", 3),
    ("GeneralizedPareto", "'k',0.2,'sigma',1.1,'theta',0.3", 3),
    ("Geometric", "'p',0.3", 1), ("HalfNormal", "'mu',0.2,'sigma',1.1", 2),
    ("Hypergeometric", "'M',100,'K',20,'N',10", 3),
    ("InverseGaussian", "'mu',1.3,'lambda',2.1", 2),
    ("Logistic", "'mu',0.3,'sigma',1.1", 2), ("Loglogistic", "'mu',1.2,'sigma',2", 2),
    ("Lognormal", "'mu',0.2,'sigma',0.7", 2), ("Nakagami", "'mu',2,'omega',3", 2),
    ("NegativeBinomial", "'R',5,'P',0.4", 2), ("Poisson", "'lambda',3", 1),
    ("Rayleigh", "'B',1.3", 1), ("Rician", "'s',1.1,'sigma',0.9", 2),
    ("Stable", "'alpha',1.5,'beta',0,'gamma',1,'delta',0", 4),
    ("Triangular", "'a',0,'b',1,'c',2", 3), ("Uniform", "'lower',-1,'upper',2", 2),
    ("Weibull", "'a',1.4,'b',2", 2),
]
for rep in range(6):
    for name, args, npar in MAKEDIST:
        check_pred("D01", "pd=makedist('%s',%s); y=pd.ParameterValues;" % (name, args),
                   npar, lambda g, n=npar: 0 if g.size == n and np.all(np.isfinite(g)) else n)

# D02 object methods pdf/cdf/icdf/random on makedist + fitdist objects
for rep in range(10):
    mu, sig = 0.5 + 0.1 * rep, 1.4
    base = "pd=makedist('Normal','mu',%s,'sigma',%s); " % (fmt(mu), fmt(sig))
    xs = np.linspace(-2, 3, 6)
    check("D02", base + "y=pdf(pd,%s);" % vec(xs), stats.norm.pdf(xs, mu, sig))
    check("D02", base + "y=cdf(pd,%s);" % vec(xs), stats.norm.cdf(xs, mu, sig))
    check("D02", base + "y=icdf(pd,%s);" % vec(PGRID), stats.norm.ppf(PGRID, mu, sig), tol=1e-7)
    check_pred("D02", base + "rng(3); y=random(pd,2,3);", 6,
               lambda g: 0 if g.shape == (2, 3) and np.all(np.isfinite(g)) else 6)
    d = vec(DATA) + "'"
    check("D02", "pd=fitdist(%s,'Normal'); y=pdf(pd,%s);" % (d, vec(xs)),
          stats.norm.pdf(xs, DATA.mean(), DATA.std(ddof=0)))
    check("D02", "pd=fitdist(%s,'Exponential'); y=cdf(pd,%s);" % (d, vec(np.abs(xs))),
          stats.expon.cdf(np.abs(xs), scale=DATA.mean()))

# D03 object summary methods + truncate/negloglik/paramci/prob
for rep in range(10):
    mu, sig = 0.5, 1.4
    base = "pd=makedist('Normal','mu',%s,'sigma',%s); " % (fmt(mu), fmt(sig))
    check("D03", base + "y=mean(pd);", [mu])
    check("D03", base + "y=var(pd);", [sig ** 2])
    check("D03", base + "y=std(pd);", [sig])
    check("D03", base + "y=median(pd);", [mu])
    check("D03", base + "y=iqr(pd);", [stats.norm.ppf(0.75, mu, sig) - stats.norm.ppf(0.25, mu, sig)])
    check("D03", base + "pd2=truncate(pd,0,2); y=cdf(pd2,[0 1 2]);",
          [(stats.norm.cdf(v, mu, sig) - stats.norm.cdf(0, mu, sig))
           / (stats.norm.cdf(2, mu, sig) - stats.norm.cdf(0, mu, sig)) for v in (0, 1, 2)])
    check("D03", base + "y=negloglik(pd,[0.1 0.4 0.9]');",
          [-np.sum(stats.norm.logpdf([0.1, 0.4, 0.9], mu, sig))])
    check_pred("D03", "pd=fitdist([1.2 2.1 2.8 3.4 4 4.6 5.3 6.1]','Normal'); y=paramci(pd);", 4,
               lambda g: 0 if g.size == 4 and np.all(np.isfinite(g)) else 4)
    check("D03", base + "y=prob(pd,0,2);",
          [stats.norm.cdf(2, mu, sig) - stats.norm.cdf(0, mu, sig)])

# D04 fitdist documented names beyond the supported eight (doc-assumed)
FITDIST = [
    "Binomial", "BirnbaumSaunders", "Burr", "DiscreteUniform", "ExtremeValue",
    "GeneralizedExtremeValue", "GeneralizedPareto", "Geometric", "HalfNormal",
    "InverseGaussian", "Kernel", "Logistic", "Loglogistic", "Nakagami",
    "NegativeBinomial", "PiecewiseLinear", "Rayleigh", "Rician", "Stable",
    "tLocationScale", "Triangular",
]
for rep in range(6):
    d = vec(DATA) + "'"
    for name in FITDIST:
        extra = ",'NTrials',10" if name == "Binomial" else ""
        check_pred("D04", "pd=fitdist(%s,'%s'%s); y=pd.ParameterValues;" % (d, name, extra),
                   2, lambda g: 0 if g.size >= 1 and np.all(np.isfinite(g)) else 2)

# D05 fitdist Censoring/Frequency/By options (doc-assumed)
for rep in range(10):
    d = vec(DATA) + "'"
    check_pred("D05", "pd=fitdist(%s,'Normal','Censoring',[0 0 0 0 0 0 0 1]'); y=pd.ParameterValues;" % d,
               2, lambda g: 0 if g.size == 2 and np.all(np.isfinite(g)) else 2)
    check("D05", "pd=fitdist([1 2 3]','Normal','Frequency',[2 1 1]'); y=pd.ParameterValues;",
          [1.75, np.sqrt(((1 - 1.75) ** 2 * 2 + (2 - 1.75) ** 2 + (3 - 1.75) ** 2) / 4)])
    check_pred("D05", "pd=fitdist([1 2 3 4]','Normal','By',[1 1 2 2]'); y=length(pd);",
               1, lambda g: 0 if g.size == 1 and g.ravel()[0] == 2 else 1)

# D06 Triangular parameter order (a=lower, b=peak, c=upper) vs SciPy
for rep in range(10):
    a, b, c = 0.0, 0.4 + 0.05 * rep, 2.0
    dist = stats.triang((b - a) / (c - a), loc=a, scale=c - a)
    xs = np.linspace(0.05, 1.95, 8)
    check("D06", "y=pdf('Triangular',%s,%s,%s,%s);" % (vec(xs), fmt(a), fmt(b), fmt(c)),
          dist.pdf(xs))
    check("D06", "y=cdf('Triangular',%s,%s,%s,%s);" % (vec(xs), fmt(a), fmt(b), fmt(c)),
          dist.cdf(xs))
    check("D06", "y=icdf('Triangular',%s,%s,%s,%s);" % (vec(PGRID), fmt(a), fmt(b), fmt(c)),
          dist.ppf(PGRID), tol=1e-7)
    check_pred("D06", "rng(5); y=random('Triangular',%s,%s,%s,2,4);" % (fmt(a), fmt(b), fmt(c)),
               8, lambda g, a=a, c=c: int(np.sum((g < a) | (g > c) | ~np.isfinite(g)))
               if g.shape == (2, 4) else 8)

# D07 Loglogistic generic forms vs closed form (mu=scale, sigma=shape)
for rep in range(10):
    mu, sig = 1.2, 2.0
    xs = np.linspace(0.1, 4, 8)
    pdf = (sig / mu) * (xs / mu) ** (sig - 1) / (1 + (xs / mu) ** sig) ** 2
    cdf = 1 / (1 + (xs / mu) ** (-sig))
    check("D07", "y=pdf('Loglogistic',%s,%s,%s);" % (vec(xs), fmt(mu), fmt(sig)), pdf)
    check("D07", "y=cdf('Loglogistic',%s,%s,%s);" % (vec(xs), fmt(mu), fmt(sig)), cdf)
    check("D07", "y=icdf('Loglogistic',%s,%s,%s);" % (vec(PGRID), fmt(mu), fmt(sig)),
          mu * (PGRID / (1 - PGRID)) ** (1 / sig), tol=1e-7)
    check_pred("D07", "rng(5); y=random('Loglogistic',%s,%s,2,4);" % (fmt(mu), fmt(sig)),
               8, lambda g: int(np.sum((g <= 0) | ~np.isfinite(g))) if g.shape == (2, 4) else 8)

# D08 Stable generic forms: finite/in-range only (doc-assumed)
for rep in range(10):
    check_pred("D08", "y=pdf('Stable',[-1 0 1],1.5,0,1,0);", 3,
               lambda g: int(np.sum((g <= 0) | ~np.isfinite(g))) if g.size == 3 else 3)
    check_pred("D08", "y=cdf('Stable',[-1 0 1],1.5,0,1,0);", 3,
               lambda g: int(np.sum((g < 0) | (g > 1) | ~np.isfinite(g))) if g.size == 3 else 3)
    check_pred("D08", "y=icdf('Stable',[0.25 0.5 0.75],1.5,0,1,0);", 3,
               lambda g: int(np.sum(~np.isfinite(g))) if g.size == 3 else 3)
    check_pred("D08", "rng(5); y=random('Stable',1.5,0,1,0,2,4);", 8,
               lambda g: int(np.sum(~np.isfinite(g))) if g.shape == (2, 4) else 8)

# D09 multivariate t / Wishart / corr-cov conversion names (doc-assumed)
for rep in range(10):
    check("D09", "y=mvtpdf([0 0;1 1],[1 0.5;0.5 1],5);",
          stats.multivariate_t.pdf([[0, 0], [1, 1]], shape=[[1, 0.5], [0.5, 1]], df=5), tol=1e-7)
    check_pred("D09", "rng(5); y=mvtrnd([1 0.5;0.5 1],5,4);", 8,
               lambda g: int(np.sum(~np.isfinite(g))) if g.shape == (4, 2) else 8)
    check_pred("D09", "rng(5); y=wishrnd([2 0.5;0.5 1],6);", 4,
               lambda g: 0 if g.shape == (2, 2) and np.all(np.isfinite(g))
               and abs(g[0, 1] - g[1, 0]) < 1e-9 else 4)
    check_pred("D09", "rng(5); y=iwishrnd([2 0.5;0.5 1],6);", 4,
               lambda g: 0 if g.shape == (2, 2) and np.all(np.isfinite(g))
               and abs(g[0, 1] - g[1, 0]) < 1e-9 else 4)
    check("D09", "y=corr2cov([1 2],[1 0.5;0.5 1]);", [[1.0, 1.0], [1.0, 4.0]])
    check("D09", "y=cov2corr([4 1;1 9]);", [[1.0, 1 / 6], [1 / 6, 1.0]])

# D10 two-argument mvncdf(X,Sigma) (doc-assumed form)
for rep in range(10):
    check("D10", "y=mvncdf([0 0],eye(2));", [0.25], tol=1e-7)
    check("D10", "y=mvncdf([1 1],[1 0.5;0.5 1]);",
          [stats.multivariate_normal.cdf([1, 1], [0, 0], [[1, 0.5], [0.5, 1]])], tol=1e-6)

# D11 gmdistribution object methods (doc-assumed)
for rep in range(8):
    base = "gm=fitgmdist([0.1;0.2;0.3;5;5.1;5.2],2); "
    check_pred("D11", base + "y=pdf(gm,[0 5]');", 2,
               lambda g: int(np.sum((g <= 0) | ~np.isfinite(g))) if g.size == 2 else 2)
    check_pred("D11", base + "y=cdf(gm,[0 5]');", 2,
               lambda g: int(np.sum((g < 0) | (g > 1) | ~np.isfinite(g))) if g.size == 2 else 2)
    check_pred("D11", base + "rng(5); y=random(gm,4);", 4,
               lambda g: int(np.sum(~np.isfinite(g))) if g.size == 4 else 4)
    check_pred("D11", base + "y=posterior(gm,[0 5]');", 4,
               lambda g: int(np.sum((g < 0) | (g > 1) | ~np.isfinite(g))) if g.size == 4 else 4)
    check_pred("D11", base + "y=cluster(gm,[0 5]');", 2,
               lambda g: int(np.sum(~np.isfinite(g))) if g.size == 2 else 2)
    check_pred("D11", base + "y=mahal(gm,[0 5]');", 4,
               lambda g: int(np.sum(~np.isfinite(g))) if g.size == 4 else 4)

# D12 documented distribution plot names (exist only, doc-assumed)
for rep in range(4):
    for name in ["histfit", "probplot", "cdfplot", "normplot", "weibplot"]:
        check("D12", "y=exist('%s');" % name, [5.0])

# D13 Truncation / InputData properties (doc-assumed)
for rep in range(10):
    check_pred("D13", "pd=makedist('Normal','mu',1,'sigma',2); y=pd.Truncation;", 2,
               lambda g: 0 if g.size == 2 else 2)
    check("D13", "pd=fitdist(%s','Normal'); y=pd.InputData;" % vec(DATA), DATA)
    check_pred("D13", "pd=fitdist(%s','Normal'); y=pd.Truncation;" % vec(DATA), 2,
               lambda g: 0 if g.size == 2 else 2)

# ---------------------------------------------------------------- report
counts = Counter()
for cls, _src, _why, bad in MISMATCHES:
    counts[cls] += bad
print("seed %d cases %d elements %d mismatches %d"
      % (SEED, CASES, ELEMENTS, sum(counts.values())))
for cls in sorted(counts):
    print("%s %d" % (cls, counts[cls]))
seen = set()
for cls, src, why, bad in MISMATCHES:
    if cls not in seen:
        seen.add(cls)
        print("FIRST %s (%d) %s :: %s" % (cls, bad, src, why))
