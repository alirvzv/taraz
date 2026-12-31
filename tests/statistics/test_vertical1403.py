#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1403 guard: Statistics vertical depth, paramci exact layer.

Before this step paramci did not exist at all (undefined function),
although fitdist has fitted all 22 distributions since step 1380.
Documented semantics (MathWorks paramci page): ci is 2-by-p, one
column per parameter, lower bound in row 1 and upper in row 2;
'Alpha' default 0.05; 'Parameter' selects parameters by name;
'Type' is 'exact' (default where available), 'Wald' or 'lr', and
exact is available for exactly Binomial (Clopper-Pearson),
Exponential / Poisson / Rayleigh (chi-square) and Normal /
Lognormal (t and chi-square).  This step implements that exact
layer; Wald/lr need the fitted data (InputData, not stored on
Taraz objects yet) and per-distribution LogFlag defaults that are
not independently verifiable here, so they raise a named error
instead of returning invented numbers.

Oracles are independent of the implementation path: the test
computes every interval from the raw sample with scipy.stats
quantiles (t / chi2 / beta), while the implementation only sees
the fitted object (parameter values + NumObservations).  One
documented anchor: fitdist(85,'Binomial','NTrials',100) gives
p = 0.85 with 95% CI [0.764692, 0.913546] (MathWorks Binomial
distribution page).  Each check() is one case; run directly to
print pass/total per section.  Fixes live in
ext/statistics/ext_statistics1403.py; mr.py untouched.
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


rng = np.random.default_rng(1403)
XN = st.norm.rvs(loc=3.0, scale=1.7, size=60, random_state=rng)
XL = st.lognorm.rvs(s=0.6, scale=np.exp(0.4), size=80, random_state=rng)
XE = st.expon.rvs(scale=2.5, size=50, random_state=rng)
XP = st.poisson.rvs(mu=3.2, size=40, random_state=rng)
XR = st.rayleigh.rvs(scale=1.5, size=70, random_state=rng)
XB = st.binom.rvs(n=20, p=0.35, size=30, random_state=rng)


def normal_ci(x, alpha=0.05):
    """Exact t / chi-square interval from the raw sample."""
    n = len(x)
    m, s = float(np.mean(x)), float(np.std(x, ddof=1))
    hw = st.t.ppf(1 - alpha / 2, n - 1) * s / np.sqrt(n)
    lo = np.sqrt((n - 1) * s ** 2 / st.chi2.ppf(1 - alpha / 2, n - 1))
    hi = np.sqrt((n - 1) * s ** 2 / st.chi2.ppf(alpha / 2, n - 1))
    return [[m - hw, lo], [m + hw, hi]]


# ---- S01 Normal / Lognormal exact -------------------------------
SECTION[0] = "S01"
check("Normal default alpha",
      f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd)",
      normal_ci(XN))
check("Normal alpha 0.01",
      f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Alpha',0.01)",
      normal_ci(XN, 0.01))
check("Normal small sample",
      "pd=fitdist([2 4 4 4 5 5 7 9],'Normal'); y=paramci(pd)",
      normal_ci(np.array([2, 4, 4, 4, 5, 5, 7, 9], dtype=float)))
check("Lognormal default alpha",
      f"pd=fitdist({lit(XL)},'Lognormal'); y=paramci(pd)",
      normal_ci(np.log(XL)))
check("Lognormal alpha 0.10",
      f"pd=fitdist({lit(XL)},'Lognormal'); y=paramci(pd,'Alpha',0.10)",
      normal_ci(np.log(XL), 0.10))
# the estimate itself sits inside its interval, both parameters
ci = np.asarray(normal_ci(XN))
check("Normal CI brackets estimate",
      f"pd=fitdist({lit(XN)},'Normal'); c=paramci(pd); "
      "y=[c(1,1)<pd.mu c(2,1)>pd.mu c(1,2)<pd.sigma c(2,2)>pd.sigma]",
      [[1, 1, 1, 1]])

# ---- S02 Exponential / Poisson / Rayleigh exact -----------------
SECTION[0] = "S02"


def expon_ci(x, alpha=0.05):
    n, m = len(x), float(np.mean(x))
    return [[2 * n * m / st.chi2.ppf(1 - alpha / 2, 2 * n)],
            [2 * n * m / st.chi2.ppf(alpha / 2, 2 * n)]]


def poisson_ci(x, alpha=0.05):
    n, total = len(x), float(np.sum(x))
    lo = 0.0 if total == 0 else \
        st.chi2.ppf(alpha / 2, 2 * total) / (2 * n)
    hi = st.chi2.ppf(1 - alpha / 2, 2 * (total + 1)) / (2 * n)
    return [[lo], [hi]]


def rayleigh_ci(x, alpha=0.05):
    n, ss = len(x), float(np.sum(np.asarray(x) ** 2))
    return [[np.sqrt(ss / st.chi2.ppf(1 - alpha / 2, 2 * n))],
            [np.sqrt(ss / st.chi2.ppf(alpha / 2, 2 * n))]]


check("Exponential default alpha",
      f"pd=fitdist({lit(XE)},'Exponential'); y=paramci(pd)",
      expon_ci(XE))
check("Exponential alpha 0.01",
      f"pd=fitdist({lit(XE)},'Exponential'); y=paramci(pd,'Alpha',0.01)",
      expon_ci(XE, 0.01))
check("Poisson default alpha",
      f"pd=fitdist({lit(XP)},'Poisson'); y=paramci(pd)",
      poisson_ci(XP))
check("Poisson alpha 0.10",
      f"pd=fitdist({lit(XP)},'Poisson'); y=paramci(pd,'Alpha',0.10)",
      poisson_ci(XP, 0.10))
# core fitdist refuses an all-zero Poisson sample (lambda = 0);
# that is a core defect outside this step, so the smallest total
# reachable here is 1
check("Poisson total one",
      "pd=fitdist([0 0 0 0 1],'Poisson'); y=paramci(pd)",
      poisson_ci(np.array([0, 0, 0, 0, 1], dtype=float)))
check("Rayleigh default alpha",
      f"pd=fitdist({lit(XR)},'Rayleigh'); y=paramci(pd)",
      rayleigh_ci(XR))
check("Rayleigh alpha 0.01",
      f"pd=fitdist({lit(XR)},'Rayleigh'); y=paramci(pd,'Alpha',0.01)",
      rayleigh_ci(XR, 0.01))

# ---- S03 Binomial Clopper-Pearson -------------------------------
SECTION[0] = "S03"


def binom_ci(x, ntrials, alpha=0.05):
    total_trials = ntrials * len(x)
    succ = float(np.sum(x))
    lo = 0.0 if succ == 0 else st.beta.ppf(
        alpha / 2, succ, total_trials - succ + 1)
    hi = 1.0 if succ == total_trials else st.beta.ppf(
        1 - alpha / 2, succ + 1, total_trials - succ)
    return [[np.nan, lo], [np.nan, hi]]


check("Binomial documented anchor p column",
      "pd=fitdist(85,'Binomial','NTrials',100); "
      "c=paramci(pd); y=c(:,2)",
      [[0.764692], [0.913546]], tol=5e-7)
check("Binomial full matrix, N fixed column NaN",
      "pd=fitdist(85,'Binomial','NTrials',100); y=paramci(pd)",
      binom_ci(np.array([85.0]), 100))
check("Binomial many observations",
      f"pd=fitdist({lit(XB)},'Binomial','NTrials',20); y=paramci(pd)",
      binom_ci(XB, 20))
check("Binomial alpha 0.01",
      f"pd=fitdist({lit(XB)},'Binomial','NTrials',20); "
      "y=paramci(pd,'Alpha',0.01)",
      binom_ci(XB, 20, 0.01))
check("Binomial zero successes",
      "pd=fitdist([0 0 0],'Binomial','NTrials',10); y=paramci(pd)",
      binom_ci(np.zeros(3), 10))
check("Binomial all successes",
      "pd=fitdist([10 10],'Binomial','NTrials',10); y=paramci(pd)",
      binom_ci(np.array([10.0, 10.0]), 10))

# ---- S04 Alpha / Parameter / Type options -----------------------
SECTION[0] = "S04"
full = np.asarray(normal_ci(XN))
check("Parameter char mu",
      f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Parameter','mu')",
      full[:, [0]])
check("Parameter cell sigma",
      f"pd=fitdist({lit(XN)},'Normal'); "
      "y=paramci(pd,'Parameter',{'sigma'})",
      full[:, [1]])
check("Parameter cell reversed order",
      f"pd=fitdist({lit(XN)},'Normal'); "
      "y=paramci(pd,'Parameter',{'sigma','mu'})",
      full[:, [1, 0]])
check("Parameter with Alpha",
      f"pd=fitdist({lit(XN)},'Normal'); "
      "y=paramci(pd,'Alpha',0.01,'Parameter','sigma')",
      np.asarray(normal_ci(XN, 0.01))[:, [1]])
check("Type exact explicit",
      f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Type','exact')",
      full)
check("Parameter p on Binomial",
      "pd=fitdist(85,'Binomial','NTrials',100); "
      "y=paramci(pd,'Parameter','p')",
      [[0.764692], [0.913546]], tol=5e-7)
check("wider interval at smaller alpha",
      f"pd=fitdist({lit(XN)},'Normal'); a=paramci(pd); "
      "b=paramci(pd,'Alpha',0.01); "
      "y=[b(1,1)<a(1,1) b(2,1)>a(2,1) b(1,2)<a(1,2) b(2,2)>a(2,2)]",
      [[1, 1, 1, 1]])

# ---- S05 named errors, nothing invented -------------------------
SECTION[0] = "S05"
# Gholam: step1447 stored InputData, so Wald/lr now return intervals
check("Type Wald brackets mu (1447)",
      f"pd=fitdist({lit(XN)},'Normal'); c=paramci(pd,'Type','Wald'); "
      "y=[c(1,1)<pd.mu c(2,1)>pd.mu c(1,2)>0 c(2,2)>c(1,2)]",
      [[1, 1, 1, 1]])
check("Type lr brackets mu (1447)",
      f"pd=fitdist({lit(XN)},'Normal'); c=paramci(pd,'Type','lr'); "
      "y=[c(1,1)<pd.mu c(2,1)>pd.mu c(1,2)>0 c(2,2)>c(1,2)]",
      [[1, 1, 1, 1]])
check_err("Type unknown",
          f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Type','bogus')")
check_err("LogFlag only Wald",
          f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'LogFlag',[0 1])")
check_err("unknown option",
          f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Bogus',1)")
check_err("Alpha zero",
          f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Alpha',0)")
check_err("Alpha one",
          f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Alpha',1)")
check_err("Alpha above one",
          f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Alpha',1.5)")
check_err("unknown parameter",
          f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Parameter','nu')")
check("Gamma Wald default interval (1447)",
      "pd=fitdist([1 2 3 4 5 6],'Gamma'); c=paramci(pd); "
      "y=[all(isfinite(c(:))) all(c(2,:)>c(1,:))]",
      [[1, 1]])
check("Weibull Wald default interval (1447)",
      "pd=fitdist([1 2 3 4 5 6],'Weibull'); c=paramci(pd); "
      "y=[all(isfinite(c(:))) all(c(2,:)>c(1,:))]",
      [[1, 1]])
check("Logistic Wald default interval (1447)",
      "pd=fitdist([1 2 3 4 5 6],'Logistic'); c=paramci(pd); "
      "y=[all(isfinite(c(:))) all(c(2,:)>c(1,:))]",
      [[1, 1]])
check_err("makedist object not fitted",
          "pd=makedist('Normal','mu',1,'sigma',2); y=paramci(pd)")
check_err("non-object argument", "y=paramci([1 2 3])")
check_err("odd name-value pairs",
          f"pd=fitdist({lit(XN)},'Normal'); y=paramci(pd,'Alpha')")
check_err("no argument", "y=paramci()")

# ---- S06 regression ---------------------------------------------
SECTION[0] = "S06"
check("Normal fit unchanged",
      "pd=fitdist([1.2 2.3 0.7 3.1 1.8],'Normal'); "
      "y=pd.ParameterValues",
      [1.82, np.std([1.2, 2.3, 0.7, 3.1, 1.8])], tol=1e-10)
check("Rayleigh fit unchanged",
      f"pd=fitdist({lit(XR)},'Rayleigh'); y=pd.B",
      [np.sqrt(np.mean(XR ** 2) / 2)], tol=1e-12)
check("pdf on fitted object unchanged",
      "pd=fitdist([2 4 4 4 5 5 7 9],'Normal'); y=pdf(pd,5)",
      [st.norm.pdf(5, loc=5, scale=2)], tol=1e-12)


class Vertical1403(unittest.TestCase):
    def test_all_cases(self):
        self.assertEqual(FAILURES, [])


if __name__ == "__main__":
    for sec in sorted(SECTION_COUNTS):
        total, passed = SECTION_COUNTS[sec]
        print(f"{sec}: {passed}/{total}")
    print(f"TOTAL: {CASES[1]}/{CASES[0]}")
    for f in FAILURES:
        print("FAIL", f)
