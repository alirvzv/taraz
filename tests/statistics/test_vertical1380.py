#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1380 guard: Statistics vertical depth, fitdist coverage.

Before this step fitdist fitted only the eight core names (Normal,
Exponential, Weibull, Gamma, Lognormal, Beta, Poisson, Uniform);
the other fourteen distributions makedist builds since step 1373
could not be fitted at all.  Differential suite vs scipy.stats
oracles: scipy's own .fit (independent optimiser path) for the
numeric MLEs, closed forms where they exist (Rayleigh, HalfNormal,
InverseGaussian, Binomial), documented MATLAB semantics for the
fixed parameters (Binomial N from 'NTrials', GeneralizedPareto
theta = 0 not estimated, HalfNormal mu = 0 not estimated).
Each check() is one case; run directly to print pass/total per
section.  Fixes live in ext/statistics/ext_statistics1380.py;
mr.py untouched.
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
        FAILURES.append(f"{SECTION[0]} {name}: ERROR {e} :: {src[:120]}")
        return
    if exp.size == got.size:
        exp = exp.reshape(got.shape)
    if got.shape != exp.shape or not np.allclose(
            got, exp, atol=tol, rtol=max(tol, 1e-9), equal_nan=True):
        FAILURES.append(f"{SECTION[0]} {name}: got {got.tolist()} "
                        f"want {exp.tolist()} :: {src[:120]}")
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
    FAILURES.append(f"{SECTION[0]} {name}: expected error :: {src[:120]}")


def lit(x):
    return "[" + " ".join(repr(float(v)) for v in np.ravel(x)) + "]"


rng = np.random.default_rng(1380)
DATA = {
    "Rayleigh": st.rayleigh.rvs(scale=1.5, size=200, random_state=rng),
    "Logistic": st.logistic.rvs(loc=1.0, scale=0.7, size=200,
                                random_state=rng),
    "ExtremeValue": st.gumbel_l.rvs(loc=2.0, scale=1.0, size=200,
                                    random_state=rng),
    "GeneralizedExtremeValue": st.genextreme.rvs(
        c=-0.2, loc=1.0, scale=2.0, size=300, random_state=rng),
    "GeneralizedPareto": np.maximum(
        st.genpareto.rvs(c=0.3, scale=2.0, size=300, random_state=rng),
        1e-9),
    "NegativeBinomial": st.nbinom.rvs(n=5, p=0.4, size=300,
                                      random_state=rng).astype(float),
    "Rician": st.rice.rvs(b=2.0, scale=1.0, size=200, random_state=rng),
    "Nakagami": st.nakagami.rvs(nu=2.0, scale=np.sqrt(3.0), size=200,
                                random_state=rng),
    "BirnbaumSaunders": st.fatiguelife.rvs(c=0.5, scale=1.5, size=200,
                                           random_state=rng),
    "InverseGaussian": st.invgauss.rvs(mu=2.0 / 3.0, scale=3.0,
                                       size=200, random_state=rng),
    "HalfNormal": st.halfnorm.rvs(scale=2.0, size=200, random_state=rng),
    "Burr": st.burr12.rvs(c=2.0, d=3.0, scale=1.5, size=300,
                          random_state=rng),
    "tLocationScale": st.t.rvs(df=3.0, loc=1.0, scale=2.0, size=300,
                               random_state=rng),
    "Binomial": st.binom.rvs(n=20, p=0.35, size=200,
                             random_state=rng).astype(float),
}

# scipy oracle parameter values in MATLAB documented order.
def oracle(name, x):
    if name == "Rayleigh":
        return [np.sqrt(np.mean(x ** 2) / 2)]
    if name == "Logistic":
        loc, scale = st.logistic.fit(x)
        return [loc, scale]
    if name == "ExtremeValue":
        loc, scale = st.gumbel_l.fit(x)
        return [loc, scale]
    if name == "GeneralizedExtremeValue":
        c, loc, scale = st.genextreme.fit(x)
        return [-c, scale, loc]
    if name == "GeneralizedPareto":
        c, _loc, scale = st.genpareto.fit(x, floc=0)
        return [c, scale, 0.0]
    if name == "NegativeBinomial":
        # profile over R by golden section on the exact logpmf,
        # p profiled in closed form p = R/(R+mean)
        m = np.mean(x)

        def nll(log_r):
            r = np.exp(log_r)
            return -np.sum(st.nbinom.logpmf(x, r, r / (r + m)))

        lo, hi = np.log(0.01), np.log(1e5)
        for _ in range(200):
            a = lo + 0.3819660112501051 * (hi - lo)
            b = hi - 0.3819660112501051 * (hi - lo)
            if nll(a) < nll(b):
                hi = b
            else:
                lo = a
        r = np.exp((lo + hi) / 2)
        return [r, r / (r + m)]
    if name == "Rician":
        b, _loc, scale = st.rice.fit(x, floc=0)
        return [b * scale, scale]
    if name == "Nakagami":
        nu, _loc, scale = st.nakagami.fit(x, floc=0)
        return [nu, scale ** 2]
    if name == "BirnbaumSaunders":
        c, _loc, scale = st.fatiguelife.fit(x, floc=0)
        return [scale, c]
    if name == "InverseGaussian":
        m = np.mean(x)
        lam = 1.0 / (np.mean(1.0 / x) - 1.0 / m)
        return [m, lam]
    if name == "HalfNormal":
        return [0.0, np.sqrt(np.mean(x ** 2))]
    if name == "Burr":
        c, d, _loc, scale = st.burr12.fit(x, floc=0)
        return [scale, c, d]
    if name == "tLocationScale":
        df, loc, scale = st.t.fit(x)
        return [loc, scale, df]
    if name == "Binomial":
        return [20.0, np.mean(x) / 20.0]
    raise KeyError(name)


def frozen(name, v):
    """scipy frozen distribution for MATLAB-order parameters v."""
    if name == "Rayleigh":
        return st.rayleigh(scale=v[0])
    if name == "Logistic":
        return st.logistic(loc=v[0], scale=v[1])
    if name == "ExtremeValue":
        return st.gumbel_l(loc=v[0], scale=v[1])
    if name == "GeneralizedExtremeValue":
        return st.genextreme(c=-v[0], loc=v[2], scale=v[1])
    if name == "GeneralizedPareto":
        return st.genpareto(c=v[0], loc=v[2], scale=v[1])
    if name == "NegativeBinomial":
        return st.nbinom(n=v[0], p=v[1])
    if name == "Rician":
        return st.rice(b=v[0] / v[1], scale=v[1])
    if name == "Nakagami":
        return st.nakagami(nu=v[0], scale=np.sqrt(v[1]))
    if name == "BirnbaumSaunders":
        return st.fatiguelife(c=v[1], scale=v[0])
    if name == "InverseGaussian":
        return st.invgauss(mu=v[0] / v[1], scale=v[1])
    if name == "HalfNormal":
        return st.halfnorm(loc=v[0], scale=v[1])
    if name == "Burr":
        return st.burr12(c=v[1], d=v[2], scale=v[0])
    if name == "tLocationScale":
        return st.t(df=v[2], loc=v[0], scale=v[1])
    if name == "Binomial":
        return st.binom(n=v[0], p=v[1])
    raise KeyError(name)


def fit_src(name, x, extra=""):
    return (f"x={lit(x)}; pd=fitdist(x,'{name}'{extra}); ")


# ---- S01 fitted parameters vs scipy oracle ---------------------
SECTION[0] = "S01"
for name, x in DATA.items():
    extra = ",'NTrials',20" if name == "Binomial" else ""
    check(f"{name} params",
          fit_src(name, x, extra) + "y=pd.ParameterValues",
          oracle(name, x), tol=2e-4)

# ---- S02 NLogL and negloglik agreement -------------------------
SECTION[0] = "S02"
for name, x in DATA.items():
    extra = ",'NTrials',20" if name == "Binomial" else ""
    v = oracle(name, x)
    fr = frozen(name, v)
    nll = -np.sum(fr.logpmf(x) if name in ("NegativeBinomial", "Binomial") else fr.logpdf(x))
    check(f"{name} NLogL", fit_src(name, x, extra) + "y=pd.NLogL",
          nll, tol=1e-5)
    check(f"{name} negloglik==NLogL",
          fit_src(name, x, extra) + "y=negloglik(pd,x)-pd.NLogL",
          0.0, tol=1e-8)

# ---- S03 Mean/Variance fields and summary methods --------------
SECTION[0] = "S03"
for name, x in DATA.items():
    extra = ",'NTrials',20" if name == "Binomial" else ""
    fr = frozen(name, oracle(name, x))
    check(f"{name} Mean/Variance",
          fit_src(name, x, extra) + "y=[pd.Mean pd.Variance]",
          [fr.mean(), fr.var()], tol=2e-4)
    check(f"{name} mean/std methods",
          fit_src(name, x, extra) + "y=[mean(pd) std(pd)]",
          [fr.mean(), fr.std()], tol=2e-4)

# ---- S04 pdf/cdf/icdf on the fitted object ---------------------
SECTION[0] = "S04"
for name, x in DATA.items():
    extra = ",'NTrials',20" if name == "Binomial" else ""
    fr = frozen(name, oracle(name, x))
    pts = np.quantile(x, [0.25, 0.5, 0.75])
    if name in ("NegativeBinomial", "Binomial"):
        pts = np.unique(np.round(pts))
    check(f"{name} pdf", fit_src(name, x, extra)
          + f"y=pdf(pd,{lit(pts)})",
          fr.pmf(pts) if name in ("NegativeBinomial", "Binomial") else fr.pdf(pts), tol=2e-4)
    check(f"{name} cdf", fit_src(name, x, extra)
          + f"y=cdf(pd,{lit(pts)})", fr.cdf(pts), tol=2e-4)
    if name not in ("NegativeBinomial", "Binomial"):
        check(f"{name} icdf", fit_src(name, x, extra)
              + "y=icdf(pd,[0.25 0.5 0.75])",
              fr.ppf([0.25, 0.5, 0.75]), tol=2e-4)

# ---- S05 object shape, NaN dropping, parameter fields ----------
SECTION[0] = "S05"
x = DATA["Rayleigh"]
check("NumObservations", fit_src("Rayleigh", x)
      + "y=pd.NumObservations", len(x))
check("param field B", fit_src("Rayleigh", x) + "y=pd.B",
      oracle("Rayleigh", x), tol=2e-4)
check("t param fields", fit_src("tLocationScale",
                                DATA["tLocationScale"])
      + "y=[pd.mu pd.sigma pd.nu]",
      oracle("tLocationScale", DATA["tLocationScale"]), tol=2e-4)
xn = np.concatenate([x, [np.nan, np.nan]])
check("NaN dropped", fit_src("Rayleigh", xn)
      + "y=[pd.B pd.NumObservations]",
      [oracle("Rayleigh", x)[0], len(x)], tol=2e-4)
check("column data", f"x={lit(x)}'; pd=fitdist(x,'Rayleigh'); y=pd.B",
      oracle("Rayleigh", x), tol=2e-4)

# ---- S06 validation errors -------------------------------------
SECTION[0] = "S06"
check_err("Binomial no NTrials",
          fit_src("Binomial", DATA["Binomial"]) + "y=pd.p")
check_err("Binomial data above N",
          "x=[0 5 21 3]; pd=fitdist(x,'Binomial','NTrials',20); y=pd.p")
check_err("Binomial non-integer data",
          "x=[0 5.5 2 3]; pd=fitdist(x,'Binomial','NTrials',20); y=pd.p")
check_err("NTrials on Rayleigh",
          fit_src("Rayleigh", x, ",'NTrials',20") + "y=pd.B")
check_err("unknown option",
          fit_src("Rayleigh", x, ",'Bogus',1") + "y=pd.B")
check_err("Rayleigh negative data",
          "x=[1 -2 3 4]; pd=fitdist(x,'Rayleigh'); y=pd.B")
check_err("GP zero data (theta=0)",
          "x=[0 1 2 3]; pd=fitdist(x,'GeneralizedPareto'); y=pd.k")
check_err("GP negative data",
          "x=[-1 1 2 3]; pd=fitdist(x,'GeneralizedPareto'); y=pd.k")
check_err("NegBin non-integer",
          "x=[0 1.5 2 3]; pd=fitdist(x,'NegativeBinomial'); y=pd.R")
check_err("NegBin negative",
          "x=[0 -1 2 3]; pd=fitdist(x,'NegativeBinomial'); y=pd.R")
check_err("Burr zero data",
          "x=[0 1 2 3]; pd=fitdist(x,'Burr'); y=pd.alpha")
check_err("InverseGaussian zero data",
          "x=[0 1 2 3]; pd=fitdist(x,'InverseGaussian'); y=pd.mu")
check_err("HalfNormal negative data",
          "x=[-1 1 2 3]; pd=fitdist(x,'HalfNormal'); y=pd.sigma")
check_err("Logistic constant data",
          "x=[2 2 2 2]; pd=fitdist(x,'Logistic'); y=pd.mu")
check_err("one observation",
          "x=[1.5]; pd=fitdist(x,'Rayleigh'); y=pd.B")
check_err("unknown distribution",
          "x=[1 2 3 4]; pd=fitdist(x,'NoSuchDist'); y=pd.B")

# ---- S07 regression: core eight and makedist unchanged ---------
SECTION[0] = "S07"
check("Normal fit", "x=[1.2 2.3 0.7 3.1 1.8]; "
      "pd=fitdist(x,'Normal'); y=pd.ParameterValues",
      [1.82, np.std([1.2, 2.3, 0.7, 3.1, 1.8])], tol=1e-10)
check("Weibull fit fields", "x=[1.2 2.3 0.7 3.1 1.8]; "
      "pd=fitdist(x,'Weibull'); y=[pd.a pd.b]",
      [2.06121101, 2.36162805], tol=1e-6)
check("makedist Weibull mean",
      "pd=makedist('Weibull','A',2,'B',1.5); y=mean(pd)",
      1.8054905859018673, tol=1e-10)


class Vertical1380(unittest.TestCase):
    def test_all_cases(self):
        self.assertEqual(FAILURES, [])


if __name__ == "__main__":
    for sec in sorted(SECTION_COUNTS):
        total, passed = SECTION_COUNTS[sec]
        print(f"{sec}: {passed}/{total}")
    print(f"TOTAL: {CASES[1]}/{CASES[0]}")
    for f in FAILURES:
        print("FAIL", f)
