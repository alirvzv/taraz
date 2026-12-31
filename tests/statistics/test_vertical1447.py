#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1447 guard: Statistics vertical depth, fitdist InputData
storage plus the documented forms it unblocks.

Before this step fitdist objects stored no input data, so
paramci 'Type','Wald'/'lr' raised a named not-built error,
proflik was an undefined function, and the documented fitdist
name-values 'Censoring', 'Frequency' and 'By' all errored (the
gap named in the step-1403/1441 notes).  Documented semantics
(MathWorks fitdist / paramci / proflik pages): the fitted object
carries InputData, a struct with fields data (column), cens
(right-censoring flags) and freq; 'Frequency' weights repeat
observations, 'Censoring' marks right-censored observations,
'By' fits one object per group; paramci Type defaults to 'exact'
for Binomial/Exponential/Lognormal/Normal/Poisson/Rayleigh and
'Wald' otherwise, Wald is estimate +- z*SE from the observed
information (log scale for positive parameters by default,
'LogFlag' overrides), 'lr' is the profile-likelihood interval;
[nll,param] = proflik(pd,pnum[,values]) is the negative profile
loglikelihood, with ci as third output at 'Alpha'.

Oracles are independent of the implementation path: hand-written
logpdf/logsf formulas for Normal/Exponential/Weibull profiled and
root-found with scipy in this file, closed-form censored
Exponential and frequency-weighted moments, expanded-sample
equivalence for Frequency, and Monte Carlo coverage of the Wald
and lr intervals for a Weibull shape.  Each check() is one case;
run directly to print pass/total per section.  Fixes live in
ext/statistics/ext_compat_stats1447.py; mr.py untouched.
"""
import math
import unittest

import numpy as np
from scipy import stats as st
from scipy.optimize import brentq, minimize, minimize_scalar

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


def col(x):
    return "[" + "; ".join(repr(float(v)) for v in np.ravel(x)) + "]"


def row(x):
    return "[" + " ".join(repr(float(v)) for v in np.ravel(x)) + "]"


rng = np.random.default_rng(1447)
XN = st.norm.rvs(loc=3.0, scale=1.7, size=60, random_state=rng)
XW = st.weibull_min.rvs(1.8, scale=2.5, size=80, random_state=rng)
XE = st.expon.rvs(scale=2.0, size=50, random_state=rng)
PRE_N = f"x={col(XN)}; "
PRE_W = f"x={col(XW)}; "
PRE_E = f"x={col(XE)}; "
Z95 = float(st.norm.ppf(0.975))
CHI95 = float(st.chi2.ppf(0.95, 1))


# ---- independent oracles: hand logpdf/logsf, profiled here ----
def nll_normal(x, mu, sigma, cens=None, freq=None):
    z = (x - mu) / sigma
    ll = -0.5 * z ** 2 - math.log(sigma) - 0.5 * math.log(2 * math.pi)
    if cens is not None:
        ll = np.where(cens > 0, st.norm.logsf(z), ll)
    if freq is not None:
        ll = ll * freq
    return -float(np.sum(ll))


def nll_weibull(x, a, b):
    # a = scale, b = shape (documented order)
    return -float(np.sum(math.log(b) - b * math.log(a)
                         + (b - 1) * np.log(x) - (x / a) ** b))


def weibull_mle(x):
    r = minimize(lambda t: nll_weibull(x, math.exp(t[0]), math.exp(t[1])),
                 [math.log(np.mean(x)), 0.0], method="Nelder-Mead",
                 options={"xatol": 1e-12, "fatol": 1e-12})
    return math.exp(r.x[0]), math.exp(r.x[1])


def weibull_profile_nll(x, which, value):
    """Profile NLL with parameter `which` (0=a, 1=b) fixed."""
    a_hat, b_hat = weibull_mle(x)
    if which == 0:
        r = minimize_scalar(lambda lb: nll_weibull(x, value, math.exp(lb)),
                            bounds=(math.log(b_hat) - 3, math.log(b_hat) + 3),
                            method="bounded",
                            options={"xatol": 1e-12})
    else:
        r = minimize_scalar(lambda la: nll_weibull(x, math.exp(la), value),
                            bounds=(math.log(a_hat) - 3, math.log(a_hat) + 3),
                            method="bounded",
                            options={"xatol": 1e-12})
    return float(r.fun)


def lr_interval(profile_nll, mle, nll_min, lo_bound, hi_bound):
    g = lambda v: 2 * (profile_nll(v) - nll_min) - CHI95  # noqa: E731
    lo = brentq(g, lo_bound, mle, xtol=1e-12)
    hi = brentq(g, mle, hi_bound, xtol=1e-12)
    return lo, hi


class TestVertical1447(unittest.TestCase):
    def test_all(self):
        # ---------- S01 InputData storage, plain fitdist ----------
        SECTION[0] = "S01"
        check("Normal InputData.data", PRE_N +
              "pd=fitdist(x,'Normal'); y=pd.InputData.data;", XN)
        check("Normal InputData.cens zeros", PRE_N +
              "pd=fitdist(x,'Normal'); y=pd.InputData.cens;",
              np.zeros(len(XN)))
        check("Normal InputData.freq ones", PRE_N +
              "pd=fitdist(x,'Normal'); y=pd.InputData.freq;",
              np.ones(len(XN)))
        check("Weibull (core) data", PRE_W +
              "pd=fitdist(x,'Weibull'); y=pd.InputData.data;", XW)
        check("Rayleigh (step1380 name) data", PRE_W +
              "pd=fitdist(x,'Rayleigh'); y=pd.InputData.data;", XW)
        check("Logistic (step1380 name) data", PRE_N +
              "pd=fitdist(x,'Logistic'); y=pd.InputData.data;", XN)
        check("Binomial data", "pd=fitdist([3;5;4;6],'Binomial',"
              "'NTrials',10); y=pd.InputData.data;", [3, 5, 4, 6])
        check("row input stored as column",
              f"pd=fitdist({row(XN[:5])},'Normal'); "
              "y=size(pd.InputData.data);", [[5, 1]])
        check("NaN dropped from stored data",
              "pd=fitdist([1;NaN;3;4;5],'Normal'); y=pd.InputData.data;",
              [1, 3, 4, 5])
        check("NaN fit uses kept rows only",
              "pd=fitdist([1;NaN;3;4;5],'Normal'); "
              "y=[pd.mu pd.NumObservations];", [[3.25, 4]])
        check("params unchanged by storage", PRE_N +
              "pd=fitdist(x,'Normal'); y=pd.ParameterValues;",
              [[np.mean(XN), np.std(XN)]], tol=1e-12)

        # ---------- S02 Frequency ----------
        SECTION[0] = "S02"
        XF = np.array([1.0, 2.0, 4.0, 7.0])
        FQ = np.array([3.0, 1.0, 2.0, 1.0])
        EXP = np.repeat(XF, FQ.astype(int))
        PRE_F = f"x={col(XF)}; f={col(FQ)}; "
        check("Frequency mu = expanded mean", PRE_F +
              "pd=fitdist(x,'Normal','Frequency',f); y=pd.mu;",
              [[np.mean(EXP)]], tol=1e-12)
        check("Frequency sigma = expanded MLE sigma", PRE_F +
              "pd=fitdist(x,'Normal','Frequency',f); y=pd.sigma;",
              [[np.std(EXP)]], tol=1e-12)
        check("Frequency NumObservations = sum(freq)", PRE_F +
              "pd=fitdist(x,'Normal','Frequency',f); "
              "y=pd.NumObservations;", [[7]])
        check("Frequency stored freq", PRE_F +
              "pd=fitdist(x,'Normal','Frequency',f); y=pd.InputData.freq;",
              FQ)
        check("Frequency stored data is original x", PRE_F +
              "pd=fitdist(x,'Normal','Frequency',f); y=pd.InputData.data;",
              XF)
        check("Frequency Weibull = expanded fit", PRE_F +
              "pd=fitdist(x,'Weibull','Frequency',f); "
              "y=pd.ParameterValues;",
              [list(weibull_mle(EXP))], tol=1e-7)
        check("Frequency zero row contributes nothing",
              "pd=fitdist([1;2;100],'Normal','Frequency',[2;2;0]); "
              "y=[pd.mu pd.NumObservations];", [[1.5, 4]], tol=1e-12)
        check("Frequency NLogL = expanded NLogL", PRE_F +
              "pd=fitdist(x,'Normal','Frequency',f); y=pd.NLogL;",
              [[nll_normal(EXP, np.mean(EXP), np.std(EXP))]], tol=1e-9)

        # ---------- S03 Censoring ----------
        SECTION[0] = "S03"
        CENS = (XE > 3.0).astype(float)
        XOBS = np.minimum(XE, 3.0)
        PRE_C = f"x={col(XOBS)}; c={col(CENS)}; "
        # censored Exponential MLE closed form: total time / failures
        mu_c = float(np.sum(XOBS) / np.sum(1 - CENS))
        check("Censoring Exponential closed-form mu", PRE_C +
              "pd=fitdist(x,'Exponential','Censoring',c); y=pd.mu;",
              [[mu_c]], tol=1e-8)
        check("Censoring stored cens", PRE_C +
              "pd=fitdist(x,'Exponential','Censoring',c); "
              "y=pd.InputData.cens;", CENS)
        check("Censoring NumObservations counts censored", PRE_C +
              "pd=fitdist(x,'Exponential','Censoring',c); "
              "y=pd.NumObservations;", [[len(XE)]])
        # Normal censored vs hand-likelihood optimum here
        CN = (XN > 4.0).astype(float)
        XNOBS = np.minimum(XN, 4.0)
        r = minimize(lambda t: nll_normal(XNOBS, t[0], math.exp(t[1]),
                                          cens=CN),
                     [np.mean(XNOBS), math.log(np.std(XNOBS))],
                     method="Nelder-Mead",
                     options={"xatol": 1e-12, "fatol": 1e-12})
        check("Censoring Normal vs hand likelihood",
              f"x={col(XNOBS)}; c={col(CN)}; "
              "pd=fitdist(x,'Normal','Censoring',c); "
              "y=pd.ParameterValues;",
              [[r.x[0], math.exp(r.x[1])]], tol=1e-6)
        check("Censoring Normal NLogL vs hand likelihood",
              f"x={col(XNOBS)}; c={col(CN)}; "
              "pd=fitdist(x,'Normal','Censoring',c); y=pd.NLogL;",
              [[float(r.fun)]], tol=1e-6)
        # Weibull censored vs hand likelihood here
        CW = (XW > 4.0).astype(float)
        XWOBS = np.minimum(XW, 4.0)

        def nll_w_cens(a, b):
            ll = (math.log(b) - b * math.log(a) + (b - 1) * np.log(XWOBS)
                  - (XWOBS / a) ** b)
            ll = np.where(CW > 0, -(XWOBS / a) ** b, ll)
            return -float(np.sum(ll))

        r = minimize(lambda t: nll_w_cens(math.exp(t[0]), math.exp(t[1])),
                     [math.log(np.mean(XWOBS)), 0.0], method="Nelder-Mead",
                     options={"xatol": 1e-12, "fatol": 1e-12})
        check("Censoring Weibull vs hand likelihood",
              f"x={col(XWOBS)}; c={col(CW)}; "
              "pd=fitdist(x,'Weibull','Censoring',c); "
              "y=pd.ParameterValues;",
              [[math.exp(r.x[0]), math.exp(r.x[1])]], tol=1e-6)
        check("Censoring+Frequency Exponential",
              "pd=fitdist([1;2;3],'Exponential','Censoring',[0;0;1],"
              "'Frequency',[2;1;3]); y=pd.mu;",
              [[(2 * 1 + 1 * 2 + 3 * 3) / 3.0]], tol=1e-8)
        check_err("Censoring discrete Poisson errors",
                  "pd=fitdist([1;2;3],'Poisson','Censoring',[0;0;1]); "
                  "y=pd.lambda;")
        check_err("Censoring length mismatch errors", PRE_C +
                  "pd=fitdist(x,'Exponential','Censoring',[0;1]); "
                  "y=pd.mu;")
        check_err("Censoring non-binary errors",
                  "pd=fitdist([1;2;3],'Exponential',"
                  "'Censoring',[0;2;0]); y=pd.mu;")
        check_err("all censored errors",
                  "pd=fitdist([1;2;3],'Exponential',"
                  "'Censoring',[1;1;1]); y=pd.mu;")

        # ---------- S04 By ----------
        SECTION[0] = "S04"
        G = np.array([2, 1, 2, 1, 2, 1, 2, 1], dtype=float)
        XB = np.array([10.0, 1.0, 12.0, 3.0, 14.0, 5.0, 16.0, 7.0])
        PRE_B = f"x={col(XB)}; g={col(G)}; "
        check("By returns one object per group", PRE_B +
              "pd=fitdist(x,'Normal','By',g); y=size(pd);", [[1, 2]])
        check("By group order sorted, mu per group", PRE_B +
              "pd=fitdist(x,'Normal','By',g); y=[pd(1).mu pd(2).mu];",
              [[4.0, 13.0]], tol=1e-12)
        check("By sigma per group", PRE_B +
              "pd=fitdist(x,'Normal','By',g); y=[pd(1).sigma pd(2).sigma];",
              [[np.std([1, 3, 5, 7]), np.std([10, 12, 14, 16])]],
              tol=1e-12)
        check("By InputData per group", PRE_B +
              "pd=fitdist(x,'Normal','By',g); y=pd(2).InputData.data;",
              [10, 12, 14, 16])
        check("By cellstr groups",
              "x=[1;3;10;14]; g={'b';'b';'a';'a'}; "
              "pd=fitdist(x,'Normal','By',g); y=[pd(1).mu pd(2).mu];",
              [[12.0, 2.0]], tol=1e-12)
        check("By+Frequency",
              "x=[1;3;10;14]; g=[1;1;2;2]; f=[3;1;1;1]; "
              "pd=fitdist(x,'Normal','By',g,'Frequency',f); "
              "y=[pd(1).mu pd(1).NumObservations pd(2).mu];",
              [[1.5, 4, 12.0]], tol=1e-12)
        check("By Weibull group vs hand MLE", PRE_W +
              f"g={col((np.arange(len(XW)) % 2) + 1)}; "
              "pd=fitdist(x,'Weibull','By',g); y=pd(1).ParameterValues;",
              [list(weibull_mle(XW[0::2]))], tol=1e-7)
        check_err("By length mismatch errors", PRE_B +
                  "pd=fitdist(x,'Normal','By',[1;2]); y=pd(1).mu;")

        # ---------- S05 paramci Wald ----------
        SECTION[0] = "S05"
        n = len(XN)
        mu, sig = float(np.mean(XN)), float(np.std(XN))
        # observed information at Normal MLE: diag(n/sig^2, 2n/sig^2)
        check("Wald Normal mu plain, sigma log default", PRE_N +
              "pd=fitdist(x,'Normal'); y=paramci(pd,'Type','Wald');",
              [[mu - Z95 * sig / math.sqrt(n),
                sig * math.exp(-Z95 / math.sqrt(2 * n))],
               [mu + Z95 * sig / math.sqrt(n),
                sig * math.exp(Z95 / math.sqrt(2 * n))]], tol=1e-7)
        check("Wald Normal LogFlag false", PRE_N +
              "pd=fitdist(x,'Normal'); "
              "y=paramci(pd,'Type','Wald','LogFlag',false);",
              [[mu - Z95 * sig / math.sqrt(n),
                sig - Z95 * sig / math.sqrt(2 * n)],
               [mu + Z95 * sig / math.sqrt(n),
                sig + Z95 * sig / math.sqrt(2 * n)]], tol=1e-7)
        check("Wald Exponential log scale", PRE_E +
              "pd=fitdist(x,'Exponential'); y=paramci(pd,'Type','Wald');",
              [[np.mean(XE) * math.exp(-Z95 / math.sqrt(len(XE)))],
               [np.mean(XE) * math.exp(Z95 / math.sqrt(len(XE)))]],
              tol=1e-7)
        # Weibull Wald vs numeric Hessian of hand NLL here
        a_hat, b_hat = weibull_mle(XW)
        th = np.array([a_hat, b_hat])
        H = np.empty((2, 2))
        for i in range(2):
            for j in range(2):
                hi = 1e-5 * th[i]
                hj = 1e-5 * th[j]
                f = lambda u: nll_weibull(XW, u[0], u[1])  # noqa: E731
                ei = np.eye(2)[i] * hi
                ej = np.eye(2)[j] * hj
                H[i, j] = (f(th + ei + ej) - f(th + ei - ej)
                           - f(th - ei + ej) + f(th - ei - ej)) \
                    / (4 * hi * hj)
        se = np.sqrt(np.diag(np.linalg.inv(H)))
        check("Wald Weibull vs hand Hessian (log default)", PRE_W +
              "pd=fitdist(x,'Weibull'); y=paramci(pd,'Type','Wald');",
              [[a_hat * math.exp(-Z95 * se[0] / a_hat),
                b_hat * math.exp(-Z95 * se[1] / b_hat)],
               [a_hat * math.exp(Z95 * se[0] / a_hat),
                b_hat * math.exp(Z95 * se[1] / b_hat)]], tol=1e-5)
        check("Wald is default Type for Weibull", PRE_W +
              "pd=fitdist(x,'Weibull'); y=paramci(pd);",
              [[a_hat * math.exp(-Z95 * se[0] / a_hat),
                b_hat * math.exp(-Z95 * se[1] / b_hat)],
               [a_hat * math.exp(Z95 * se[0] / a_hat),
                b_hat * math.exp(Z95 * se[1] / b_hat)]], tol=1e-5)
        check("Wald Alpha 0.01", PRE_E +
              "pd=fitdist(x,'Exponential'); "
              "y=paramci(pd,'Type','Wald','Alpha',0.01);",
              [[np.mean(XE) * math.exp(
                  -float(st.norm.ppf(0.995)) / math.sqrt(len(XE)))],
               [np.mean(XE) * math.exp(
                  float(st.norm.ppf(0.995)) / math.sqrt(len(XE)))]],
              tol=1e-7)
        check("Wald Parameter selection", PRE_N +
              "pd=fitdist(x,'Normal'); "
              "y=paramci(pd,'Type','Wald','Parameter','sigma');",
              [[sig * math.exp(-Z95 / math.sqrt(2 * n))],
               [sig * math.exp(Z95 / math.sqrt(2 * n))]], tol=1e-7)
        check("Wald Binomial fixed N is NaN, p interval", 
              "pd=fitdist([3;5;4;6],'Binomial','NTrials',10); "
              "y=paramci(pd,'Type','Wald');",
              [[np.nan, 0.45 * math.exp(
                  -Z95 * math.sqrt(0.45 * 0.55 / 40) / 0.45)],
               [np.nan, 0.45 * math.exp(
                  Z95 * math.sqrt(0.45 * 0.55 / 40) / 0.45)]], tol=1e-6)
        check("Wald censored Exponential uses censored info", PRE_C +
              "pd=fitdist(x,'Exponential','Censoring',c); "
              "y=paramci(pd,'Type','Wald');",
              [[mu_c * math.exp(-Z95 / math.sqrt(np.sum(1 - CENS)))],
               [mu_c * math.exp(Z95 / math.sqrt(np.sum(1 - CENS)))]],
              tol=1e-6)
        check("Wald Frequency uses weights", PRE_F +
              "pd=fitdist(x,'Normal','Frequency',f); "
              "y=paramci(pd,'Type','Wald','Parameter','mu');",
              [[np.mean(EXP) - Z95 * np.std(EXP) / math.sqrt(7)],
               [np.mean(EXP) + Z95 * np.std(EXP) / math.sqrt(7)]],
              tol=1e-7)
        # Monte Carlo coverage: Wald log interval for Weibull shape
        rng_mc = np.random.default_rng(99)
        reps, hits = 400, 0
        srcs = []
        for _ in range(reps):
            xs = st.weibull_min.rvs(1.8, scale=2.5, size=60,
                                    random_state=rng_mc)
            srcs.append(xs)
        for xs in srcs:
            try:
                ci = run(f"x={col(xs)}; pd=fitdist(x,'Weibull'); "
                         "y=paramci(pd,'Type','Wald','Parameter','b');")
            except Exception:  # noqa: BLE001 - pre-fix Wald errors
                break
            hits += bool(ci[0, 0] <= 1.8 <= ci[1, 0])
        # one case: empirical coverage in the binomial band for 0.95
        CASES[0] += 1
        SECTION_COUNTS[SECTION[0]][0] += 1
        if 0.90 <= hits / reps <= 0.99:
            CASES[1] += 1
            SECTION_COUNTS[SECTION[0]][1] += 1
        else:
            FAILURES.append(f"S05 MC coverage {hits / reps:.3f} "
                            "outside [0.90, 0.99]")

        # ---------- S06 paramci lr ----------
        SECTION[0] = "S06"
        # Normal mu profile: sigma profiled in closed form
        def prof_mu(m):
            s = math.sqrt(np.mean((XN - m) ** 2))
            return nll_normal(XN, m, s)

        lo, hi = lr_interval(prof_mu, mu, nll_normal(XN, mu, sig),
                             mu - 3, mu + 3)
        check("lr Normal mu vs hand profile", PRE_N +
              "pd=fitdist(x,'Normal'); "
              "y=paramci(pd,'Type','lr','Parameter','mu');",
              [[lo], [hi]], tol=1e-6)

        def prof_sig(s):
            return nll_normal(XN, mu, s)

        lo, hi = lr_interval(prof_sig, sig, nll_normal(XN, mu, sig),
                             sig / 3, sig * 3)
        check("lr Normal sigma vs hand profile", PRE_N +
              "pd=fitdist(x,'Normal'); "
              "y=paramci(pd,'Type','lr','Parameter','sigma');",
              [[lo], [hi]], tol=1e-6)
        # Exponential lr: hand NLL in mu
        def prof_exp(m):
            return len(XE) * math.log(m) + np.sum(XE) / m

        lo, hi = lr_interval(prof_exp, float(np.mean(XE)),
                             prof_exp(float(np.mean(XE))),
                             np.mean(XE) / 4, np.mean(XE) * 4)
        check("lr Exponential vs hand profile", PRE_E +
              "pd=fitdist(x,'Exponential'); y=paramci(pd,'Type','lr');",
              [[lo], [hi]], tol=1e-6)
        # Weibull lr both parameters vs hand profile here
        nll_min = nll_weibull(XW, a_hat, b_hat)
        lo_a, hi_a = lr_interval(
            lambda v: weibull_profile_nll(XW, 0, v), a_hat, nll_min,
            a_hat / 3, a_hat * 3)
        lo_b, hi_b = lr_interval(
            lambda v: weibull_profile_nll(XW, 1, v), b_hat, nll_min,
            b_hat / 3, b_hat * 3)
        check("lr Weibull vs hand profile", PRE_W +
              "pd=fitdist(x,'Weibull'); y=paramci(pd,'Type','lr');",
              [[lo_a, lo_b], [hi_a, hi_b]], tol=1e-5)
        check("lr Alpha 0.01 wider, hand profile", PRE_E +
              "pd=fitdist(x,'Exponential'); "
              "y=paramci(pd,'Type','lr','Alpha',0.01);",
              [[brentq(lambda v: 2 * (prof_exp(v)
                                       - prof_exp(np.mean(XE)))
                       - float(st.chi2.ppf(0.99, 1)),
                       np.mean(XE) / 4, np.mean(XE))],
               [brentq(lambda v: 2 * (prof_exp(v)
                                       - prof_exp(np.mean(XE)))
                       - float(st.chi2.ppf(0.99, 1)),
                       np.mean(XE), np.mean(XE) * 4)]], tol=1e-6)
        check("lr Gamma runs and brackets estimate",
              PRE_W + "pd=fitdist(x,'Gamma'); ci=paramci(pd,'Type','lr'); "
              "y=[ci(1,1)<pd.a ci(2,1)>pd.a ci(1,2)<pd.b ci(2,2)>pd.b];",
              [[1, 1, 1, 1]])
        check("lr Poisson vs hand profile",
              "x=[2;3;1;4;2;5;3;2;6;3]; pd=fitdist(x,'Poisson'); "
              "y=paramci(pd,'Type','lr');",
              [[brentq(lambda v: 2 * ((10 * v - 31 * math.log(v))
                                       - (31 - 31 * math.log(3.1)))
                       - CHI95, 0.5, 3.1)],
               [brentq(lambda v: 2 * ((10 * v - 31 * math.log(v))
                                       - (31 - 31 * math.log(3.1)))
                       - CHI95, 3.1, 9.0)]], tol=1e-6)

        # ---------- S07 proflik ----------
        SECTION[0] = "S07"
        vals_b = np.array([1.2, 1.5, b_hat, 2.2, 2.8])
        check("proflik Weibull b explicit values", PRE_W +
              f"pd=fitdist(x,'Weibull'); [nll,par]=proflik(pd,2,"
              f"{col(vals_b)}); y=nll;",
              [weibull_profile_nll(XW, 1, v) for v in vals_b], tol=1e-6)
        check("proflik returns param = values", PRE_W +
              f"pd=fitdist(x,'Weibull'); [nll,par]=proflik(pd,2,"
              f"{col(vals_b)}); y=par;", vals_b, tol=1e-12)
        check("proflik at MLE equals NLogL", PRE_W +
              "pd=fitdist(x,'Weibull'); "
              f"[nll,par]=proflik(pd,1,{col([a_hat])}); "
              "y=nll-pd.NLogL;", [[0.0]], tol=1e-6)
        check("proflik Normal mu explicit vs hand profile", PRE_N +
              f"pd=fitdist(x,'Normal'); [nll,par]=proflik(pd,1,"
              f"{col([mu - 0.5, mu, mu + 0.5])}); y=nll;",
              [prof_mu(mu - 0.5), prof_mu(mu), prof_mu(mu + 0.5)],
              tol=1e-7)
        check("proflik default grid min near NLogL", PRE_W +
              "pd=fitdist(x,'Weibull'); [nll,par]=proflik(pd,2); "
              "y=min(nll)-pd.NLogL;", [[0.0]], tol=0.05)
        check("proflik default grid brackets estimate", PRE_W +
              "pd=fitdist(x,'Weibull'); [nll,par]=proflik(pd,2); "
              "y=[min(par)<pd.b max(par)>pd.b numel(par)>10];",
              [[1, 1, 1]])
        check("proflik ci output = lr interval", PRE_W +
              "pd=fitdist(x,'Weibull'); [nll,par,ci]=proflik(pd,2); "
              "y=ci;", [[lo_b], [hi_b]], tol=1e-5)
        check("proflik ci Alpha 0.01 = lr Alpha 0.01", PRE_E +
              "pd=fitdist(x,'Exponential'); "
              "[nll,par,ci]=proflik(pd,1,'Alpha',0.01); "
              "y=ci-paramci(pd,'Type','lr','Alpha',0.01);",
              [[0.0], [0.0]], tol=1e-6)
        check_err("proflik fixed parameter errors",
                  "pd=fitdist([3;5;4;6],'Binomial','NTrials',10); "
                  "[nll,par]=proflik(pd,1); y=nll;")
        check_err("proflik pnum out of range errors", PRE_W +
                  "pd=fitdist(x,'Weibull'); [nll,par]=proflik(pd,3); "
                  "y=nll;")

        # ---------- S08 errors and regression ----------
        SECTION[0] = "S08"
        check("exact paramci still delegates (Normal)", PRE_N +
              "pd=fitdist(x,'Normal'); y=paramci(pd);",
              [[mu - float(st.t.ppf(0.975, n - 1))
                * sig * math.sqrt(n / (n - 1)) / math.sqrt(n),
                math.sqrt(n * sig ** 2
                          / float(st.chi2.ppf(0.975, n - 1)))],
               [mu + float(st.t.ppf(0.975, n - 1))
                * sig * math.sqrt(n / (n - 1)) / math.sqrt(n),
                math.sqrt(n * sig ** 2
                          / float(st.chi2.ppf(0.025, n - 1)))]], tol=1e-9)
        check("exact explicit still works", PRE_E +
              "pd=fitdist(x,'Exponential'); "
              "y=paramci(pd,'Type','exact');",
              [[2 * len(XE) * np.mean(XE)
                / float(st.chi2.ppf(0.975, 2 * len(XE)))],
               [2 * len(XE) * np.mean(XE)
                / float(st.chi2.ppf(0.025, 2 * len(XE)))]], tol=1e-9)
        check_err("Wald on makedist (no InputData) errors",
                  "pd=makedist('Normal','mu',0,'sigma',1); "
                  "y=paramci(pd,'Type','Wald');")
        check_err("lr on makedist errors",
                  "pd=makedist('Weibull','a',2,'b',1.5); "
                  "y=paramci(pd,'Type','lr');")
        check_err("proflik on makedist errors",
                  "pd=makedist('Weibull','a',2,'b',1.5); "
                  "[nll,par]=proflik(pd,1); y=nll;")
        check_err("Wald Uniform (boundary MLE) errors",
                  "pd=fitdist([1;2;3;4;5],'Uniform'); "
                  "y=paramci(pd,'Type','Wald');")
        check_err("fitdist unknown option errors", PRE_N +
                  "pd=fitdist(x,'Normal','Bogus',1); y=pd.mu;")
        check_err("Frequency negative errors",
                  "pd=fitdist([1;2;3],'Normal','Frequency',[1;-1;1]); "
                  "y=pd.mu;")
        check_err("Frequency non-integer errors",
                  "pd=fitdist([1;2;3],'Normal','Frequency',[1;0.5;1]); "
                  "y=pd.mu;")
        check_err("Frequency length mismatch errors",
                  "pd=fitdist([1;2;3],'Normal','Frequency',[1;1]); "
                  "y=pd.mu;")
        check_err("paramci bad Type errors", PRE_W +
                  "pd=fitdist(x,'Weibull'); y=paramci(pd,'Type','boot');")
        check_err("paramci LogFlag with lr errors", PRE_W +
                  "pd=fitdist(x,'Weibull'); "
                  "y=paramci(pd,'Type','lr','LogFlag',true);")
        check("negloglik regression on enriched object", PRE_N +
              "pd=fitdist(x,'Normal'); y=negloglik(pd,x);",
              [[nll_normal(XN, mu, sig)]], tol=1e-8)
        check("pdf regression on enriched object", PRE_W +
              "pd=fitdist(x,'Weibull'); y=pdf(pd,pd.a);",
              [[(b_hat / a_hat) * math.exp(-1.0)]], tol=1e-7)

        for f in FAILURES:
            print("FAIL", f)
        for s in sorted(SECTION_COUNTS):
            tot, ok = SECTION_COUNTS[s]
            print(f"{s}: {ok}/{tot}")
        print(f"TOTAL {CASES[1]}/{CASES[0]}")
        self.assertEqual(CASES[1], CASES[0],
                         f"{len(FAILURES)} failures")


if __name__ == "__main__":
    unittest.main(verbosity=1)
