#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1373 guard: Statistics vertical depth, distribution objects.

Differential suite vs scipy.stats oracles and documented MATLAB
semantics (makedist parameter names/defaults, ProbabilityDistribution
methods mean/std/var/median/iqr/truncate/negloglik).  Octave is not
installed in this boot, so no Octave claim is made.  Each check() is
one case; run directly to print pass/total per section.  Fixes live
in ext/statistics/ext_statistics1373.py; mr.py untouched.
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


def check(name, src, expected, tol=1e-8):
    CASES[0] += 1
    SECTION_COUNTS.setdefault(SECTION[0], [0, 0])[0] += 1
    exp = np.asarray(expected, dtype=float)
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001 - recorded as a case
        FAILURES.append(f"{SECTION[0]} {name}: ERROR {e} :: {src}")
        return
    if exp.size == got.size:
        exp = exp.reshape(got.shape)
    if got.shape != exp.shape or not np.allclose(
            got, exp, atol=tol, rtol=max(tol, 1e-9), equal_nan=True):
        FAILURES.append(f"{SECTION[0]} {name}: got {got.tolist()} "
                        f"want {exp.tolist()} :: {src}")
        return
    CASES[1] += 1
    SECTION_COUNTS[SECTION[0]][1] += 1


def check_err(name, src):
    CASES[0] += 1
    SECTION_COUNTS.setdefault(SECTION[0], [0, 0])[0] += 1
    try:
        run(src)
    except Exception:  # noqa: BLE001 - any named error counts
        CASES[1] += 1
        SECTION_COUNTS[SECTION[0]][1] += 1
        return
    FAILURES.append(f"{SECTION[0]} {name}: expected error :: {src}")


def section(name):
    SECTION[0] = name


def fmt(a):
    a = np.asarray(a, dtype=float)
    if a.ndim == 0:
        return repr(float(a))
    return "[" + " ".join(repr(float(v)) for v in a.ravel()) + "]"


# (distname, [(param, value)], scipy frozen, x points, discrete?)
DISTS = [
    ("Exponential", [("mu", 2.0)], st.expon(scale=2), [0.5, 2.0, 5.0], False),
    ("Weibull", [("A", 2.0), ("B", 1.5)],
     st.weibull_min(1.5, scale=2), [0.5, 2.0, 4.0], False),
    ("Gamma", [("a", 2.0), ("b", 3.0)],
     st.gamma(2, scale=3), [1.0, 6.0, 12.0], False),
    ("Beta", [("a", 2.0), ("b", 5.0)], st.beta(2, 5), [0.1, 0.3, 0.7], False),
    ("Lognormal", [("mu", 0.5), ("sigma", 0.4)],
     st.lognorm(0.4, scale=np.exp(0.5)), [0.5, 1.6, 4.0], False),
    ("Uniform", [("Lower", 1.0), ("Upper", 4.0)],
     st.uniform(1, 3), [1.0, 2.5, 4.0], False),
    ("Poisson", [("lambda", 3.0)], st.poisson(3), [0, 3, 7], True),
    ("Binomial", [("N", 10.0), ("p", 0.3)],
     st.binom(10, 0.3), [0, 3, 7], True),
    ("Rayleigh", [("B", 2.0)], st.rayleigh(scale=2), [0.5, 2.0, 4.0], False),
    ("Logistic", [("mu", 1.0), ("sigma", 2.0)],
     st.logistic(1, 2), [-1.0, 1.0, 4.0], False),
    ("ExtremeValue", [("mu", 1.0), ("sigma", 2.0)],
     st.gumbel_l(1, 2), [-2.0, 1.0, 4.0], False),
    ("GeneralizedExtremeValue", [("k", 0.1), ("sigma", 2.0), ("mu", 1.0)],
     st.genextreme(-0.1, loc=1, scale=2), [-1.0, 1.0, 5.0], False),
    ("GeneralizedPareto", [("k", 0.1), ("sigma", 2.0), ("theta", 1.0)],
     st.genpareto(0.1, loc=1, scale=2), [1.5, 3.0, 6.0], False),
    ("NegativeBinomial", [("R", 5.0), ("p", 0.4)],
     st.nbinom(5, 0.4), [0, 5, 12], True),
    ("Rician", [("s", 1.0), ("sigma", 1.5)],
     st.rice(1 / 1.5, scale=1.5), [0.5, 1.5, 3.0], False),
    ("Nakagami", [("mu", 2.0), ("omega", 3.0)],
     st.nakagami(2, scale=np.sqrt(3)), [0.5, 1.5, 3.0], False),
    ("BirnbaumSaunders", [("beta", 1.5), ("gamma", 0.5)],
     st.fatiguelife(0.5, scale=1.5), [0.5, 1.5, 3.0], False),
    ("InverseGaussian", [("mu", 1.5), ("lambda", 2.0)],
     st.invgauss(1.5 / 2.0, scale=2.0), [0.5, 1.5, 3.0], False),
    ("HalfNormal", [("mu", 1.0), ("sigma", 2.0)],
     st.halfnorm(loc=1, scale=2), [1.5, 2.5, 4.0], False),
    ("Burr", [("alpha", 2.0), ("c", 2.0), ("k", 5.0)],
     st.burr12(2, 5, scale=2), [0.5, 1.0, 3.0], False),
]


def make_src(dist, params):
    nv = ",".join(f"'{k}',{v!r}" for k, v in params)
    return f"pd=makedist('{dist}',{nv}); "


# S01 construction: parameter fields + Mean/Variance vs scipy
section("S01-makedist")
for dist, params, frozen, xs, disc in DISTS:
    fields = " ".join(f"pd.{k}" for k, _ in params)
    check(dist + " fields+mean+var",
          make_src(dist, params) +
          f"y=[{fields} pd.Mean pd.Variance pd.NumParameters "
          f"pd.IsTruncated]",
          [v for _, v in params] + [frozen.mean(), frozen.var(),
                                     len(params), 0.0], tol=1e-7)
# documented defaults (verified against MathWorks object pages)
for dist, expr, want in [
        ("Gamma", "[pd.a pd.b]", [1, 1]),
        ("Binomial", "[pd.N pd.p]", [1, 0.5]),
        ("Rician", "[pd.s pd.sigma]", [1, 1]),
        ("GeneralizedPareto", "[pd.k pd.sigma pd.theta]", [1, 1, 1]),
        ("GeneralizedExtremeValue", "[pd.k pd.sigma pd.mu]", [0, 1, 0]),
        ("ExtremeValue", "[pd.mu pd.sigma]", [0, 1]),
        ("NegativeBinomial", "[pd.R pd.p]", [1, 0.5]),
        ("Exponential", "[pd.mu]", [1]),
]:
    check(dist + " defaults", f"pd=makedist('{dist}'); y={expr}", want)
# parameter names are case-insensitive on input
check("case-insensitive nv",
      "pd=makedist('weibull','a',2,'b',1.5); y=[pd.A pd.B]", [2, 1.5])

# S02 object cdf/pdf/icdf vs scipy
section("S02-cdf-pdf-icdf")
for dist, params, frozen, xs, disc in DISTS:
    base = make_src(dist, params)
    check(dist + " cdf", base + f"y=cdf(pd,{fmt(xs)})",
          frozen.cdf(xs), tol=1e-9)
    check(dist + " pdf", base + f"y=pdf(pd,{fmt(xs)})",
          frozen.pmf(xs) if disc else frozen.pdf(xs), tol=1e-9)
    check(dist + " icdf", base + "y=icdf(pd,[0.1 0.5 0.9])",
          frozen.ppf([0.1, 0.5, 0.9]), tol=1e-7)

# S03 summary methods on objects (incl. pre-existing Normal/t/fitdist)
section("S03-methods")
for dist, params, frozen, xs, disc in DISTS:
    check(dist + " methods",
          make_src(dist, params) +
          "y=[mean(pd) std(pd) var(pd) median(pd) iqr(pd)]",
          [frozen.mean(), frozen.std(), frozen.var(),
           frozen.ppf(0.5), frozen.ppf(0.75) - frozen.ppf(0.25)],
          tol=1e-7)
check("Normal methods",
      "pd=makedist('Normal','mu',1,'sigma',2); "
      "y=[mean(pd) std(pd) var(pd) median(pd) iqr(pd)]",
      [1, 2, 4, 1, st.norm(1, 2).ppf(0.75) - st.norm(1, 2).ppf(0.25)])
check("tLocationScale methods",
      "pd=makedist('tLocationScale','mu',0,'sigma',1,'nu',5); "
      "y=[mean(pd) var(pd) median(pd)]", [0, 5 / 3, 0])
check("fitdist Normal methods",
      "pd=fitdist([2 4 4 4 5 5 7 9],'Normal'); "
      "y=[mean(pd) std(pd) median(pd)]", [5, 2, 5])
check("fitdist Weibull mean",
      "pd=fitdist([1 2 3 4],'Exponential'); y=[mean(pd) var(pd)]",
      [2.5, 6.25])

# S04 truncate: renormalised cdf/pdf/icdf, moments, flags, random bounds
section("S04-truncate")
def trunc_oracle(frozen, lo, hi):
    flo, fhi = frozen.cdf(lo), frozen.cdf(hi)
    return flo, fhi, fhi - flo

for dist, params, frozen, lo, hi, xs in [
        ("Normal", [("mu", 1.0), ("sigma", 2.0)], st.norm(1, 2),
         0.0, 3.0, [0.0, 1.0, 3.0]),
        ("Exponential", [("mu", 2.0)], st.expon(scale=2),
         0.5, 4.0, [0.5, 2.0, 4.0]),
        ("Weibull", [("A", 2.0), ("B", 1.5)],
         st.weibull_min(1.5, scale=2), 1.0, 3.0, [1.0, 2.0, 3.0]),
]:
    flo, fhi, delta = trunc_oracle(frozen, lo, hi)
    base = make_src(dist, params) + f"pd=truncate(pd,{lo},{hi}); "
    check(dist + " trunc cdf", base + f"y=cdf(pd,{fmt(xs)})",
          (frozen.cdf(xs) - flo) / delta, tol=1e-9)
    check(dist + " trunc pdf", base + f"y=pdf(pd,{fmt(xs)})",
          frozen.pdf(xs) / delta, tol=1e-9)
    check(dist + " trunc icdf", base + "y=icdf(pd,[0 0.5 1])",
          [lo, frozen.ppf(flo + 0.5 * delta), hi], tol=1e-7)
    # truncated moments by independent numerical integration (scipy)
    from scipy.integrate import quad
    m1 = quad(lambda t: t * frozen.pdf(t), lo, hi)[0] / delta
    m2 = quad(lambda t: t * t * frozen.pdf(t), lo, hi)[0] / delta
    check(dist + " trunc moments+flags",
          base + "y=[mean(pd) var(pd) pd.IsTruncated pd.Truncation]",
          [m1, m2 - m1 ** 2, 1.0, lo, hi], tol=1e-6)
    check(dist + " trunc pdf outside",
          base + f"y=pdf(pd,[{lo - 1} {hi + 1}])", [0.0, 0.0])
    check(dist + " trunc cdf outside",
          base + f"y=cdf(pd,[{lo - 1} {hi + 1}])", [0.0, 1.0])

# discrete truncation: Poisson on [1,4], Binomial on [2,6]
for dist, params, frozen, lo, hi in [
        ("Poisson", [("lambda", 3.0)], st.poisson(3), 1, 4),
        ("Binomial", [("N", 10.0), ("p", 0.3)], st.binom(10, 0.3), 2, 6),
]:
    ks = np.arange(lo, hi + 1)
    pmf = frozen.pmf(ks)
    pmf = pmf / pmf.sum()
    base = make_src(dist, params) + f"pd=truncate(pd,{lo},{hi}); "
    check(dist + " trunc pdf", base + f"y=pdf(pd,{fmt(ks)})", pmf, tol=1e-9)
    check(dist + " trunc cdf", base + f"y=cdf(pd,{fmt(ks)})",
          np.cumsum(pmf), tol=1e-9)
    m1 = float((ks * pmf).sum())
    check(dist + " trunc mean/var", base + "y=[mean(pd) var(pd)]",
          [m1, float((ks ** 2 * pmf).sum()) - m1 ** 2], tol=1e-9)

check("trunc random bounds",
      "rng(7); pd=truncate(makedist('Normal','mu',0,'sigma',1),-0.5,0.5); "
      "r=random(pd,1,200); y=[min(r)>=-0.5 max(r)<=0.5 size(r)]",
      [1, 1, 1, 200])
check("trunc of trunc narrows",
      "pd=truncate(makedist('Normal','mu',0,'sigma',1),-2,2); "
      "pd=truncate(pd,-1,1); y=[pd.Truncation cdf(pd,1)]", [-1, 1, 1])

# S05 negloglik vs scipy logpdf/logpmf sums
section("S05-negloglik")
check("Normal nll",
      "pd=makedist('Normal','mu',1,'sigma',2); y=negloglik(pd,[0 1 2])",
      -st.norm(1, 2).logpdf([0, 1, 2]).sum(), tol=1e-9)
check("Exponential nll",
      "pd=makedist('Exponential','mu',2); y=negloglik(pd,[0.5 1 2])",
      -st.expon(scale=2).logpdf([0.5, 1, 2]).sum(), tol=1e-9)
check("Poisson nll",
      "pd=makedist('Poisson','lambda',3); y=negloglik(pd,[0 2 3])",
      -st.poisson(3).logpmf([0, 2, 3]).sum(), tol=1e-9)
check("fitdist nll matches NLogL",
      "pd=fitdist([2 4 4 4 5 5 7 9],'Normal'); "
      "y=[negloglik(pd,[2 4 4 4 5 5 7 9]) pd.NLogL]",
      [-st.norm(5, 2).logpdf([2, 4, 4, 4, 5, 5, 7, 9]).sum()] * 2,
      tol=1e-9)
_flo, _fhi, _d = trunc_oracle(st.norm(0, 1), -1.0, 1.0)
check("truncated nll",
      "pd=truncate(makedist('Normal','mu',0,'sigma',1),-1,1); "
      "y=negloglik(pd,[0 0.5])",
      -(st.norm(0, 1).logpdf([0, 0.5]).sum() - 2 * np.log(_d)), tol=1e-9)
check("nll outside support is Inf",
      "pd=makedist('Exponential','mu',1); y=negloglik(pd,[-1 1])",
      np.inf)

# S06 validation errors
section("S06-errors")
for name, src in [
        ("Beta a<=0", "pd=makedist('Beta','a',0,'b',1); y=1"),
        ("Uniform lower>=upper",
         "pd=makedist('Uniform','Lower',4,'Upper',1); y=1"),
        ("Binomial p>1", "pd=makedist('Binomial','N',10,'p',1.5); y=1"),
        ("Binomial N noninteger",
         "pd=makedist('Binomial','N',2.5,'p',0.5); y=1"),
        ("Poisson lambda<0", "pd=makedist('Poisson','lambda',-1); y=1"),
        ("Weibull A<=0", "pd=makedist('Weibull','A',0,'B',1); y=1"),
        ("unknown parameter", "pd=makedist('Gamma','a',1,'zz',1); y=1"),
        ("odd name-value", "pd=makedist('Gamma','a'); y=1"),
        ("unknown distribution", "pd=makedist('Nope'); y=1"),
        ("truncate lo>=hi",
         "pd=truncate(makedist('Normal'),1,1); y=1"),
        ("truncate non-pd", "pd=truncate([1 2],0,1); y=1"),
        ("negloglik non-pd", "y=negloglik([1 2],[1 2])"),
        ("mean extra arg", "pd=makedist('Normal'); y=mean(pd,1)"),
]:
    check_err(name, src)

# S07 regression: generic forms and plain-array statistics untouched
section("S07-regression")
check("generic cdf", "y=cdf('Normal',1,1,2)", 0.5)
check("array mean/std/var/median/iqr",
      "x=[1 2 3 4]; y=[mean(x) std(x) var(x) median(x) iqr(x)]",
      [2.5, np.std([1, 2, 3, 4], ddof=1), np.var([1, 2, 3, 4], ddof=1),
       2.5, 2.0])  # MATLAB iqr/prctile midpoint method: Q3-Q1 = 3.5-1.5
check("Normal object cdf", "pd=makedist('Normal','mu',1,'sigma',2); "
      "y=cdf(pd,[0 1 2],'upper')",
      st.norm(1, 2).sf([0, 1, 2]), tol=1e-9)


class TestVertical1373(unittest.TestCase):
    def test_all(self):
        self.assertEqual(FAILURES, [])


if __name__ == "__main__":
    for name in sorted(SECTION_COUNTS):
        tot, ok = SECTION_COUNTS[name]
        print(f"{name}: {ok}/{tot}")
    print(f"TOTAL: {CASES[1]}/{CASES[0]}")
    for f in FAILURES:
        print("FAIL", f)
