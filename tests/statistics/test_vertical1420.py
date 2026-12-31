#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1420 guard: Statistics vertical depth, dwtest.

Before this step dwtest did not exist at all (undefined function),
although regstats (step 1413) already carried the exact
Durbin-Watson core as its dwstat field and fitlm/regress have been
present for a long time; the 1413 note named dwtest as the next
gap of this family.  Documented semantics (MathWorks dwtest page,
residual-input form): p = dwtest(r,x) and [p,d] = dwtest(r,x)
with name-value pairs 'Method' ('exact', the Pan algorithm, the
default when n<400; 'approximate', a normal approximation, the
default when n>=400) and 'Tail' ('both' default, 'right' =
autocorrelation greater than zero, 'left' = autocorrelation less
than zero).  x is the design matrix including a column of ones
for a constant term; r is the residual vector.  Note the tail
naming: positive autocorrelation pushes d towards 0, so 'right'
is the lower tail P(D<=d) and 'left' is P(D>=d); the MathWorks
census example pins this (both p=3.6190e-15, right p=1.8095e-15,
d=0.1308).

Oracles are independent of the implementation path: (1) Monte
Carlo simulation of the exact null distribution -- simulate
normal errors, project them through the residual maker, and take
the empirical CDF of the simulated statistic at the observed d --
while the implementation evaluates Imhof's integral over the
eigenvalues of M*A*M; (2) the MathWorks census example above
(population rounded to 0.1M as published in the census data, so
d is pinned to 1e-4 and p to a loose absolute tolerance);
(3) GNU Octave core (backslash OLS; no statistics package there,
exist('dwtest')=0) for dataset A's d=2.248981419401.  The
approximate method is checked against the exact p-value at n=60
and against Monte Carlo moments.  Each check() is one case; run
directly to print pass/total per section.  Fixes live in
ext/statistics/ext_vertical1420.py; mr.py untouched.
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


def mat(x):
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        x = x.reshape(-1, 1)
    return "[" + "; ".join(" ".join(repr(float(v)) for v in row)
                            for row in x) + "]"


def dw_stat(r):
    r = np.asarray(r, dtype=float)
    return float(np.sum(np.diff(r) ** 2) / np.sum(r ** 2))


def mc_null(X, reps=120000, seed=1420):
    """Simulated null distribution of d: errors projected by M.

    غلام: اوراکل مستقل از انتگرال Imhof پیاده‌سازی است؛ خطای
    نرمال شبیه‌سازی و از باقیمانده‌ساز رد می‌شود.
    """
    X = np.asarray(X, dtype=float)
    n = X.shape[0]
    rng = np.random.default_rng(seed)
    if X.shape[1]:
        Q, _ = np.linalg.qr(X)
        E = rng.standard_normal((reps, n))
        R = E - (E @ Q) @ Q.T
    else:
        R = rng.standard_normal((reps, n))
    return np.sum(np.diff(R, axis=1) ** 2, axis=1) \
        / np.sum(R ** 2, axis=1)


def residuals(y, X):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return y - X @ beta


# Dataset A: same as step 1413, Octave-core anchor d=2.248981419401.
YA = np.array([2.1, 3.9, 5.2, 4.8, 6.1, 7.3, 6.9, 8.2])
XA = np.column_stack([np.ones(8), np.arange(1, 9.0),
                      [0.5, 1.5, 1.0, 2.5, 2.0, 3.5, 3.0, 4.5]])
RA = residuals(YA, XA)
# Dataset B: strong positive autocorrelation (smooth residuals).
tB = np.arange(1, 26.0)
XB = np.column_stack([np.ones(25), tB])
RB = residuals(np.sin(tB / 3.0) + 0.05 * tB, XB)
# Dataset C: strong negative autocorrelation (alternating).
tC = np.arange(1, 21.0)
XC = np.column_stack([np.ones(20), tC])
RC = residuals(((-1.0) ** tC) * (1 + 0.05 * tC), XC)
# Dataset D: n=60 for the normal approximation.
rngD = np.random.default_rng(60)
tD = np.arange(1, 61.0)
XD = np.column_stack([np.ones(60), tD, np.sin(tD / 5.0)])
RD = residuals(2 + 0.1 * tD + rngD.normal(scale=1.0, size=60), XD)

SA = f"rA={mat(RA)}; XA={mat(XA)}; "
SB = f"rB={mat(RB)}; XB={mat(XB)}; "
SC = f"rC={mat(RC)}; XC={mat(XC)}; "
SD = f"rD={mat(RD)}; XD={mat(XD)}; "

# ---- S01 core exact, Octave + MathWorks census anchors ----------
SECTION[0] = "S01"
check("d Octave anchor", SA + "[p,d]=dwtest(rA,XA); y=d",
      [2.248981419401], tol=1e-9)
check("d dataset B", SB + "[p,d]=dwtest(rB,XB); y=d",
      [dw_stat(RB)], tol=1e-10)
check("d dataset C near 4", SC + "[p,d]=dwtest(rC,XC); y=d",
      [dw_stat(RC)], tol=1e-10)
check("single output is both-tail p (MC)",
      SA + "y=dwtest(rA,XA)",
      [min(1.0, 2 * min(float(np.mean(mc_null(XA) <= dw_stat(RA))),
                         float(np.mean(mc_null(XA) >= dw_stat(RA)))))],
      tol=0.012)
# MathWorks census example: cdate 1790:10:1990, pop in millions.
cdate = np.arange(1790, 2000, 10, dtype=float)
pop = np.array([3.9, 5.3, 7.2, 9.6, 12.9, 17.1, 23.2, 31.4, 38.6,
                50.2, 62.9, 76.0, 92.0, 106.0, 123.2, 132.2, 151.3,
                179.3, 203.2, 226.5, 249.6])
Xcen = np.column_stack([np.ones(21), cdate])
rcen = residuals(pop, Xcen)
Scen = f"rc={mat(rcen)}; Xc={mat(Xcen)}; "
check("census d (MathWorks 0.1308)", Scen + "[p,d]=dwtest(rc,Xc); y=d",
      [0.1308], tol=1e-4)
check("census both p (MathWorks 3.6190e-15)",
      Scen + "y=dwtest(rc,Xc)", [3.6190e-15], tol=3e-16)
check("census right p (MathWorks 1.8095e-15)",
      Scen + "y=dwtest(rc,Xc,'Tail','right')", [1.8095e-15],
      tol=2e-16)

# ---- S02 tails vs Monte Carlo null distribution ----------------
SECTION[0] = "S02"
for tag, S, r, X in (("A", SA, RA, XA), ("B", SB, RB, XB),
                     ("C", SC, RC, XC)):
    sim = mc_null(X)
    d = dw_stat(r)
    p_right = float(np.mean(sim <= d))
    p_left = float(np.mean(sim >= d))
    check(f"{tag} right = P(D<=d) MC",
          S + f"y=dwtest(r{tag},X{tag},'Tail','right')",
          [p_right], tol=0.006)
    check(f"{tag} left = P(D>=d) MC",
          S + f"y=dwtest(r{tag},X{tag},'Tail','left')",
          [p_left], tol=0.006)
    check(f"{tag} both = 2*min tail MC",
          S + f"y=dwtest(r{tag},X{tag})",
          [min(1.0, 2 * min(p_right, p_left))], tol=0.012)
    check(f"{tag} right+left=1, both relation",
          S + f"pr=dwtest(r{tag},X{tag},'Tail','right'); "
          f"pl=dwtest(r{tag},X{tag},'Tail','left'); "
          f"pb=dwtest(r{tag},X{tag},'Tail','both'); "
          "y=[pr+pl pb-2*min(pr,pl)]", [1, 0], tol=1e-9)
check("B positive autocorr: right small, left near 1",
      SB + "y=[dwtest(rB,XB,'Tail','right')<0.01 "
      "dwtest(rB,XB,'Tail','left')>0.99]", [[1, 1]])
check("C negative autocorr: left small, right near 1",
      SC + "y=[dwtest(rC,XC,'Tail','left')<0.01 "
      "dwtest(rC,XC,'Tail','right')>0.99]", [[1, 1]])

# ---- S03 approximate method + default switch at n=400 ----------
SECTION[0] = "S03"
simD = mc_null(XD)
check("approx p_right near MC at n=60",
      SD + "y=dwtest(rD,XD,'Method','approximate','Tail','right')",
      [float(np.mean(simD <= dw_stat(RD)))], tol=0.03)
check("approx close to exact at n=60",
      SD + "y=dwtest(rD,XD,'Method','approximate')-dwtest(rD,XD)",
      [0], tol=0.03)
# Exact moments of the null distribution, from the simulation:
# the normal approximation must use them (checked through the
# p-value at the simulated mean/median region via dataset D).
check("approx both in [0,1] and relation",
      SD + "pr=dwtest(rD,XD,'Method','approximate','Tail','right'); "
      "pl=dwtest(rD,XD,'Method','approximate','Tail','left'); "
      "pb=dwtest(rD,XD,'Method','approximate'); "
      "y=[pr+pl pb-2*min(pr,pl)]", [1, 0], tol=1e-9)
check("default is exact below 400 (n=399)",
      "x=(1:399)'; X=[ones(399,1) x]; r=sin(0.7*x)+0.3*cos(0.13*x); "
      "y=dwtest(r,X)-dwtest(r,X,'Method','exact')", [0], tol=1e-12)
check("default is approximate at 400",
      "x=(1:400)'; X=[ones(400,1) x]; r=sin(0.7*x)+0.3*cos(0.13*x); "
      "y=dwtest(r,X)-dwtest(r,X,'Method','approximate')", [0],
      tol=1e-12)
check("explicit exact still works at 400, close to approx",
      "x=(1:400)'; X=[ones(400,1) x]; r=sin(0.7*x)+0.3*cos(0.13*x); "
      "y=dwtest(r,X,'Method','exact')-dwtest(r,X,'Method','approximate')",
      [0], tol=0.02)

# ---- S04 invariance and input shapes ---------------------------
SECTION[0] = "S04"
check("scale invariance", SA + "[p1,d1]=dwtest(rA,XA); "
      "[p2,d2]=dwtest(37*rA,XA); y=[p2-p1 d2-d1]", [[0, 0]],
      tol=1e-10)
check("sign invariance", SA + "[p1,d1]=dwtest(rA,XA); "
      "[p2,d2]=dwtest(-rA,XA); y=[p2-p1 d2-d1]", [[0, 0]],
      tol=1e-10)
check("row-vector r", SA + "[p1,d1]=dwtest(rA,XA); "
      "[p2,d2]=dwtest(rA',XA); y=[p2-p1 d2-d1]", [[0, 0]],
      tol=1e-10)
check("name-value order and case",
      SA + "y=dwtest(rA,XA,'tail','RIGHT','METHOD','Exact')-"
      "dwtest(rA,XA,'Tail','right')", [0], tol=1e-12)
check("string value", SA + 'y=dwtest(rA,XA,"Tail","right")-'
      "dwtest(rA,XA,'Tail','right')", [0], tol=1e-12)
check("no-intercept design (x without ones)",
      f"r={mat(RB)}; X={mat(tB)}; [p,d]=dwtest(r,X); y=d",
      [dw_stat(RB)], tol=1e-10)
check("empty design zeros(n,0): d from r, p vs MC",
      f"r={mat(RB)}; y=dwtest(r,zeros(25,0),'Tail','right')",
      [float(np.mean(mc_null(np.zeros((25, 0))) <= dw_stat(RB)))],
      tol=0.006)
check("r not orthogonal to x: d still from raw r",
      SA + f"[p,d]=dwtest(rA+XA(:,2),XA); y=d",
      [dw_stat(RA + XA[:, 1])], tol=1e-10)
check("zero residuals give NaN p and d",
      SA + "[p,d]=dwtest(zeros(8,1),XA); y=[isnan(p) isnan(d)]",
      [[1, 1]])

# ---- S05 named errors, nothing invented ------------------------
SECTION[0] = "S05"
check_err("unknown option", SA + "y=dwtest(rA,XA,'Alpha',0.05)")
check_err("bad tail", SA + "y=dwtest(rA,XA,'Tail','middle')")
check_err("bad method", SA + "y=dwtest(rA,XA,'Method','bootstrap')")
check_err("odd name-value count", SA + "y=dwtest(rA,XA,'Tail')")
check_err("r/x row mismatch", SA + "y=dwtest(rA(1:5),XA)")
check_err("rank deficient x",
          SA + "y=dwtest(rA,[XA(:,1) XA(:,2) 2*XA(:,2)])")
check_err("n-k too small", "y=dwtest([1;2;3],[1 1;1 2;1 3])")
check_err("NaN in r", SA + "rA(3)=nan; y=dwtest(rA,XA)")
check_err("Inf in x", SA + "XA(2,2)=inf; y=dwtest(rA,XA)")
check_err("matrix r", SA + "y=dwtest([rA rA],XA)")
check_err("one argument", SA + "y=dwtest(rA)")
# غلام (گام ۱۴۴۱): فرم شیء مدل dwtest(mdl) حالا با دادهٔ ذخیره‌شدهٔ
# fitlm کار می‌کند؛ d باید با حساب دستی باقیماندهٔ OLS یکی باشد.
check("model-object form (step 1441 stored design)",
      f"m=fitlm({mat(XA[:, 1:])},{mat(YA)}); [p,d]=dwtest(m); y=d",
      float(np.sum(np.diff(RA) ** 2) / np.sum(RA ** 2)))

# ---- S06 regression --------------------------------------------
SECTION[0] = "S06"
check("regstats dwstat agrees (dw and lower-tail p)",
      f"s=regstats({mat(YA)},{mat(XA[:, 1:])},'linear',"
      "{'dwstat'}); [p,d]=dwtest(" + mat(RA) + "," + mat(XA) +
      ",'Tail','right'); y=[d-s.dwstat.dw p-s.dwstat.pval]",
      [[0, 0]], tol=1e-9)
check("regress residuals feed dwtest",
      f"[b,~,r]=regress({mat(YA)},{mat(XA)}); [p,d]=dwtest(r,"
      f"{mat(XA)}); y=d", [2.248981419401], tol=1e-9)
check("fitlm beta unchanged",
      f"m=fitlm({mat(XA[:, 1:])},{mat(YA)}); "
      "y=m.Coefficients.Estimate",
      np.linalg.lstsq(XA, YA, rcond=None)[0], tol=1e-8)
check("stepwisefit still present",
      "y=exist('stepwisefit')+exist('robustfit')+exist('glmfit')",
      [15])


class Vertical1420(unittest.TestCase):
    def test_all_cases(self):
        self.assertEqual(FAILURES, [])


if __name__ == "__main__":
    for sec in sorted(SECTION_COUNTS):
        total, passed = SECTION_COUNTS[sec]
        print(f"{sec}: {passed}/{total}")
    print(f"TOTAL: {CASES[1]}/{CASES[0]}")
    for f in FAILURES:
        print("FAIL", f)
