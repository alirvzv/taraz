#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1413 guard: Statistics vertical depth, regstats.

Before this step regstats did not exist at all (undefined function),
although fitlm/regress/x2fx have been present for a long time.
Documented semantics (MathWorks regstats page): stats =
regstats(y,X) / regstats(y,X,modelspec) /
regstats(y,X,modelspec,StatNames); modelspec is 'linear' (default,
alias 'additive'), 'interactions', 'quadratic', 'purequadratic', or
a numeric exponent matrix (one row per term, one column per
predictor; a zero row is the constant term and may be omitted, i.e.
no constant is added for you).  X carries no column of ones for the
named models.  NaN rows in y or X are omitted.  The returned struct
always has source='regstats' plus the requested statistics (all of
Q, R, beta, covb, yhat, r, mse, rsquare, adjrsquare, leverage,
hatmat, s2_i, beta_i, standres, studres, dfbetas, dffit, dffits,
covratio, cookd, tstat, fstat, dwstat when StatNames is omitted or
'all').

Oracles are independent of the implementation path: the test builds
the design matrix itself and computes every delete-1 diagnostic by
actually refitting with each observation removed (numpy lstsq),
while the implementation uses closed-form rank-1 update formulas.
One external anchor: beta / residuals / leverage / mse / dw for
dataset A were computed with GNU Octave core (backslash OLS, no
statistics package installed there) and agree with numpy to 12
digits; those Octave numbers are pinned in S01/S03.  The dwstat
p-value (lower tail P(D<=dw), exact Imhof integral over the
eigenvalues of M*A*M) was validated against 200k-rep Monte Carlo
for four designs during the step (agreement within MC error); the
guard pins the dataset-A value.  Each check() is one case; run
directly to print pass/total per section.  Fixes live in
ext/statistics/ext_vertical1413.py; mr.py untouched.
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


def design(X, model="linear"):
    """Test-side design matrix, built independently of the ext."""
    X = np.asarray(X, dtype=float)
    n, p = X.shape
    cols = [np.ones(n)] + [X[:, j] for j in range(p)]
    if model in ("interactions", "quadratic"):
        cols += [X[:, i] * X[:, j]
                 for i in range(p) for j in range(i + 1, p)]
    if model in ("quadratic", "purequadratic"):
        cols += [X[:, j] ** 2 for j in range(p)]
    if model == "purequadratic":
        cols = [np.ones(n)] + [X[:, j] for j in range(p)] \
            + [X[:, j] ** 2 for j in range(p)]
    return np.column_stack(cols)


def oracle(y, D):
    """All diagnostics; delete-1 ones by brute-force refitting."""
    y = np.asarray(y, dtype=float)
    n, k = D.shape
    beta, *_ = np.linalg.lstsq(D, y, rcond=None)
    yhat = D @ beta
    r = y - yhat
    sse = float(r @ r)
    mse = sse / (n - k)
    sst = float(np.sum((y - y.mean()) ** 2))
    xtx_inv = np.linalg.inv(D.T @ D)
    covb = mse * xtx_inv
    H = D @ xtx_inv @ D.T
    h = np.diag(H).copy()
    out = {"beta": beta, "yhat": yhat, "r": r, "mse": mse,
           "rsquare": 1 - sse / sst,
           "adjrsquare": 1 - (sse / (n - k)) / (sst / (n - 1)),
           "covb": covb, "hatmat": H, "leverage": h,
           "standres": r / (np.sqrt(mse) * np.sqrt(1 - h))}
    beta_i = np.zeros((k, n))
    s2_i = np.zeros(n)
    dffit = np.zeros(n)
    cookd = np.zeros(n)
    covratio = np.zeros(n)
    for i in range(n):  # brute force: refit without observation i
        keep = np.arange(n) != i
        bi, *_ = np.linalg.lstsq(D[keep], y[keep], rcond=None)
        ri = y[keep] - D[keep] @ bi
        s2 = float(ri @ ri) / (n - 1 - k)
        beta_i[:, i] = bi
        s2_i[i] = s2
        dffit[i] = yhat[i] - D[i] @ bi
        cookd[i] = float(np.sum((yhat - D @ bi) ** 2)) / (k * mse)
        covb_i = s2 * np.linalg.inv(D[keep].T @ D[keep])
        covratio[i] = np.linalg.det(covb_i) / np.linalg.det(covb)
    out.update({
        "beta_i": beta_i, "s2_i": s2_i, "dffit": dffit,
        "cookd": cookd, "covratio": covratio,
        "studres": r / (np.sqrt(s2_i) * np.sqrt(1 - h)),
        "dffits": dffit / (np.sqrt(s2_i) * np.sqrt(h)),
        "dfbetas": (beta[:, None] - beta_i)
        / (np.sqrt(s2_i)[None, :]
           * np.sqrt(np.diag(xtx_inv))[:, None]),
        "se": np.sqrt(np.diag(covb)),
        "dw": float(np.sum(np.diff(r) ** 2) / sse),
    })
    out["t"] = beta / out["se"]
    out["pval_t"] = 2 * st.t.sf(np.abs(out["t"]), n - k)
    out["f"] = ((sst - sse) / (k - 1)) / mse
    out["pval_f"] = float(st.f.sf(out["f"], k - 1, n - k))
    return out


# Dataset A: Octave-core anchor.  Dataset B: larger, p=3.
YA = np.array([2.1, 3.9, 5.2, 4.8, 6.1, 7.3, 6.9, 8.2])
XA = np.column_stack([np.arange(1, 9.0),
                      [0.5, 1.5, 1.0, 2.5, 2.0, 3.5, 3.0, 4.5]])
OA = oracle(YA, design(XA))
rng = np.random.default_rng(1413)
XB = rng.normal(size=(15, 3))
YB = 1.5 + XB @ np.array([2.0, -1.0, 0.5]) \
    + rng.normal(scale=0.7, size=15)
OB = oracle(YB, design(XB))
SA = f"s=regstats({mat(YA)},{mat(XA)}); "
SB = f"s=regstats({mat(YB)},{mat(XB)}); "

# ---- S01 core fit, Octave anchor --------------------------------
SECTION[0] = "S01"
# Octave core (backslash) values, 12 digits, pinned verbatim:
check("beta Octave anchor", SA + "y=s.beta",
      [2.063778162912, 0.770190641248, 0.014211438475], tol=1e-9)
check("residuals Octave anchor (1,2,n)",
      SA + "y=[s.r(1) s.r(2) s.r(8)]",
      [-0.741074523397, 0.274523396880, -0.089254766031], tol=1e-9)
check("leverage Octave anchor + sum=k",
      SA + "y=[s.leverage(1) s.leverage(8) sum(s.leverage)]",
      [0.417677642981, 0.517764298094, 3.0], tol=1e-9)
check("mse Octave anchor", SA + "y=s.mse", [0.427383015598],
      tol=1e-9)
check("yhat", SA + "y=s.yhat", OA["yhat"])
check("covb", SA + "y=s.covb", OA["covb"])
check("rsquare", SA + "y=s.rsquare", [OA["rsquare"]])
check("adjrsquare", SA + "y=s.adjrsquare", [OA["adjrsquare"]])
check("hatmat", SA + "y=s.hatmat", OA["hatmat"])
check("hatmat times y is yhat",
      SA + f"y=s.hatmat*{mat(YA)}-s.yhat", np.zeros(8), tol=1e-10)
check("Q orthonormal, R upper, QR=design",
      SA + f"D=[ones(8,1) {mat(XA)}]; "
      "y=[sum(sum((s.Q'*s.Q-eye(3)).^2)) "
      "sum(sum((s.Q*s.R-D).^2)) s.R(2,1) s.R(3,1) s.R(3,2)]",
      [0, 0, 0, 0, 0], tol=1e-10)
check("source field", SA + "y=strcmp(s.source,'regstats')", [1])
check("dataset B beta/mse/rsquare",
      SB + "y=[s.beta; s.mse; s.rsquare]",
      np.r_[OB["beta"], OB["mse"], OB["rsquare"]])

# ---- S02 delete-1 diagnostics vs brute-force refits -------------
SECTION[0] = "S02"
for field in ("s2_i", "beta_i", "dfbetas", "dffit", "dffits",
              "covratio", "cookd", "standres", "studres"):
    check(f"A {field}", SA + f"y=s.{field}", OA[field], tol=1e-8)
for field in ("s2_i", "beta_i", "cookd", "studres", "dffits"):
    check(f"B {field}", SB + f"y=s.{field}", OB[field], tol=1e-8)
check("leverage mean is k/n",
      SB + "y=mean(s.leverage)", [4 / 15], tol=1e-12)

# ---- S03 tstat / fstat / dwstat ---------------------------------
SECTION[0] = "S03"
check("tstat se", SA + "y=s.tstat.se", OA["se"])
check("tstat t", SA + "y=s.tstat.t", OA["t"])
check("tstat pval", SA + "y=s.tstat.pval", OA["pval_t"], tol=1e-10)
check("tstat beta and dfe",
      SA + "y=[s.tstat.beta; s.tstat.dfe]",
      np.r_[OA["beta"], 5])
check("fstat f and pval", SA + "y=[s.fstat.f s.fstat.pval]",
      [OA["f"], OA["pval_f"]], tol=1e-10)
check("fstat df", SA + "y=[s.fstat.dfr s.fstat.dfe]", [2, 5])
check("dwstat dw Octave anchor", SA + "y=s.dwstat.dw",
      [2.248981419401], tol=1e-9)
# Imhof exact lower-tail p, Monte-Carlo validated in the step probe
check("dwstat pval anchor", SA + "y=s.dwstat.pval",
      [0.6407086176272707], tol=1e-6)
check("dw pval small under strong positive autocorrelation",
      "x=(1:20)'; e=cumsum(ones(20,1)*0.3)+0.01*sin(x); "
      "s=regstats(2+0.5*x+e,x,'linear',{'dwstat'}); "
      "y=[s.dwstat.dw<1 s.dwstat.pval<0.01]",
      [1, 1])
check("B fstat/tstat pval", SB + "y=[s.fstat.pval; s.tstat.pval]",
      np.r_[OB["pval_f"], OB["pval_t"]], tol=1e-10)

# ---- S04 modelspec ----------------------------------------------
SECTION[0] = "S04"
for model in ("interactions", "quadratic", "purequadratic"):
    om = oracle(YB, design(XB, model))
    check(f"{model} beta",
          f"s=regstats({mat(YB)},{mat(XB)},'{model}'); y=s.beta",
          om["beta"], tol=1e-8)
    check(f"{model} rsquare/mse",
          f"s=regstats({mat(YB)},{mat(XB)},'{model}'); "
          "y=[s.rsquare s.mse]",
          [om["rsquare"], om["mse"]], tol=1e-8)
check("additive is linear",
      f"s=regstats({mat(YA)},{mat(XA)},'additive'); y=s.beta",
      OA["beta"])
check("numeric eye: no constant added",
      f"s=regstats({mat(YA)},{mat(XA)},eye(2)); y=s.beta",
      oracle(YA, XA)["beta"])
check("numeric exponents with constant row",
      f"s=regstats({mat(YA)},{mat(XA)},[0 0;1 0;0 1;2 0]); y=s.beta",
      oracle(YA, np.column_stack(
          [np.ones(8), XA, XA[:, 0] ** 2]))["beta"])
check("numeric interaction term only plus linear",
      f"s=regstats({mat(YA)},{mat(XA)},[0 0;1 0;0 1;1 1]); "
      "y=[s.beta; s.rsquare]",
      np.r_[oracle(YA, design(XA, "interactions"))["beta"],
            oracle(YA, design(XA, "interactions"))["rsquare"]])
# no-constant model far from the mean: rsquare must go negative
y_far = YA + 50.0
check("no-constant rsquare can be negative",
      f"s=regstats({mat(y_far)},{mat(XA)},eye(2)); y=s.rsquare",
      [oracle(y_far, XA)["rsquare"]])
check("empty X is constant-only",
      f"s=regstats({mat(YA)},[]); y=[s.beta; s.mse]",
      [YA.mean(), np.var(YA, ddof=1)])

# ---- S05 StatNames selection ------------------------------------
SECTION[0] = "S05"
check("single char StatName",
      f"s=regstats({mat(YA)},{mat(XA)},'linear','leverage'); "
      "y=[isfield(s,'leverage') isfield(s,'beta') "
      "strcmp(s.source,'regstats')]",
      [1, 0, 1])
check("cell StatNames values",
      f"s=regstats({mat(YA)},{mat(XA)},'linear',{{'yhat','r'}}); "
      "y=[s.yhat+s.r]", YA)
check("string array StatNames",
      f's=regstats({mat(YA)},{mat(XA)},"linear",["yhat" "r"]); '
      "y=[isfield(s,'yhat') isfield(s,'r') isfield(s,'mse')]",
      [1, 1, 0])
check("'all' has every field",
      f"s=regstats({mat(YA)},{mat(XA)},'linear','all'); "
      "y=[isfield(s,'Q') isfield(s,'dwstat') isfield(s,'cookd') "
      "isfield(s,'beta_i')]",
      [1, 1, 1, 1])
check("default has every field",
      SA + "y=[isfield(s,'Q') isfield(s,'tstat') "
      "isfield(s,'hatmat')]",
      [1, 1, 1])
check("StatName case-insensitive, canonical field",
      f"s=regstats({mat(YA)},{mat(XA)},'linear','Beta'); y=s.beta",
      OA["beta"])

# ---- S06 NaN omission -------------------------------------------
SECTION[0] = "S06"
y_nan = YA.copy(); y_nan[2] = np.nan
x_nan = XA.copy(); x_nan[5, 0] = np.nan
keep = np.array([0, 1, 3, 4, 6, 7])
o_nan = oracle(YA[keep], design(XA[keep]))
check("NaN rows in y and X omitted (beta)",
      f"s=regstats({mat(y_nan)},{mat(x_nan)}); y=s.beta",
      o_nan["beta"])
check("NaN omission shrinks r/yhat/leverage",
      f"s=regstats({mat(y_nan)},{mat(x_nan)}); "
      "y=[length(s.r) length(s.yhat) length(s.leverage) "
      "size(s.hatmat,1)]",
      [6, 6, 6, 6])

# ---- S07 named errors, nothing invented -------------------------
SECTION[0] = "S07"
check_err("unknown StatName",
          f"s=regstats({mat(YA)},{mat(XA)},'linear','bogus'); y=1")
check_err("unknown modelspec",
          f"s=regstats({mat(YA)},{mat(XA)},'cubic'); y=1")
check_err("y/X row mismatch",
          f"s=regstats({mat(YA[:5])},{mat(XA)}); y=1")
check_err("rank deficient X",
          f"s=regstats({mat(YA)},[{mat(XA[:, [0]])} "
          f"{mat(2 * XA[:, [0]])}]); y=1")
check_err("n not greater than k",
          "s=regstats([1;2;3],[1 2;3 4;5 6]); y=1")
check_err("numeric modelspec wrong columns",
          f"s=regstats({mat(YA)},{mat(XA)},eye(3)); y=1")
check_err("negative exponent",
          f"s=regstats({mat(YA)},{mat(XA)},[1 0;0 -1]); y=1")
check_err("non-numeric y",
          f"s=regstats('abc',{mat(XA)}); y=1")
check_err("too many arguments",
          f"s=regstats({mat(YA)},{mat(XA)},'linear','all',1); y=1")
check_err("one argument", f"s=regstats({mat(YA)}); y=1")
check_err("all rows NaN",
          f"s=regstats(nan(4,1),{mat(XA[:4])}); y=1")

# ---- S08 regression ---------------------------------------------
SECTION[0] = "S08"
check("regress unchanged",
      f"[b,~,r,~,stats]=regress({mat(YA)},[ones(8,1) {mat(XA)}]); "
      "y=[b; stats(1)]",
      np.r_[OA["beta"], OA["rsquare"]], tol=1e-8)
check("x2fx quadratic unchanged", "y=x2fx([2 3],'quadratic')",
      [[1, 2, 3, 6, 4, 9]])
check("paramci still works",
      "pd=fitdist([2 4 4 4 5 5 7 9],'Normal'); c=paramci(pd); "
      "y=[c(1,1)<5 c(2,1)>5]",
      [[1, 1]])
check("fitlm beta unchanged",
      f"m=fitlm({mat(XA)},{mat(YA)}); y=m.Coefficients.Estimate",
      OA["beta"], tol=1e-8)


class Vertical1413(unittest.TestCase):
    def test_all_cases(self):
        self.assertEqual(FAILURES, [])


if __name__ == "__main__":
    for sec in sorted(SECTION_COUNTS):
        total, passed = SECTION_COUNTS[sec]
        print(f"{sec}: {passed}/{total}")
    print(f"TOTAL: {CASES[1]}/{CASES[0]}")
    for f in FAILURES:
        print("FAIL", f)
