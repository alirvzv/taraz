#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1441 guard: Statistics vertical depth, fitlm input-data
storage (documented LinearModel Variables / PredictorNames /
ResponseName / VariableNames / NumPredictors / NumVariables,
with InputData as the alias the step-1403/1420 notes named) and
the documented LinearModel-object form dwtest(mdl[,method,tail]).

Before this step fitlm objects stored no input data at all, so
dwtest(mdl) raised a named error pointing at dwtest(r,x) (the
InputData gap named in steps 1403/1420/1434).  Documented
semantics (MathWorks LinearModel and dwtest pages): Variables
is a table created from the predictor matrix X and response y
(default VarNames {'x1',...,'xn','y'}), PredictorNames /
ResponseName name the predictors and response, NumObservations
excludes excluded/missing rows; dwtest(mdl[,method,tail]) takes
positional method ('exact' default below 400 observations,
'approximate' otherwise) and tail ('both'/'right'/'left') and
returns [p,DW] for the model residuals against its design
matrix (intercept column and expanded terms included).

Oracles are independent of the implementation path: (1) hand
OLS (numpy lstsq) residuals and hand-built design matrices fed
to the already-verified residual form dwtest(r,x) -- the new
work is storage and design reconstruction, so equality with the
hand design is the witness; (2) Monte Carlo simulation of the
exact null distribution (normal errors projected through the
residual maker, empirical CDF at the observed d) for two
designs, while the implementation delegates to step 1420's
Imhof integral; (3) hand-computed d = sum(diff(r).^2)/sum(r.^2).
Each check() is one case; run directly to print pass/total per
section.  Fixes live in ext/statistics/ext_compat_stats1441.py;
mr.py untouched.
"""
import unittest

import numpy as np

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
    rows = [" ".join(repr(float(v)) for v in row) for row in x]
    return "[" + "; ".join(rows) + "]"


def col(x):
    return mat(np.asarray(x, dtype=float).ravel())


# Dataset A: one predictor, autocorrelated-ish residuals.
XA = np.arange(1, 21, dtype=float)
YA = 2 + 3 * XA + np.sin(XA)
# Dataset B: two predictors.
XB = np.column_stack([XA, (np.arange(20) * 7) % 9 - 4.0])
YB = 2 + 3 * XB[:, 0] - XB[:, 1] + np.sin(XB[:, 0])
PRE_A = f"x={col(XA)}; yv={col(YA)}; "
PRE_B = f"x={mat(XB)}; yv={col(YB)}; "


def ols_resid(D, y):
    beta, *_ = np.linalg.lstsq(D, y, rcond=None)
    return y - D @ beta, beta


def dw_hand(r):
    return float(np.sum(np.diff(r) ** 2) / np.sum(r ** 2))


def mc_lower(D, d, seed=1441, reps=120000):
    """Empirical P(DW <= d) under the null, independent oracle."""
    rng = np.random.default_rng(seed)
    n = D.shape[0]
    Q, _ = np.linalg.qr(D)
    E = rng.standard_normal((reps, n))
    R = E - (E @ Q) @ Q.T
    dw = np.sum(np.diff(R, axis=1) ** 2, axis=1) / np.sum(R ** 2, axis=1)
    return float(np.mean(dw <= d))


class TestVertical1441(unittest.TestCase):
    def test_all(self):
        # ---------- S01 plain storage ----------
        SECTION[0] = "S01"
        check("Variables height/width",
              PRE_A + "mdl=fitlm(x,yv); y=[height(mdl.Variables) "
              "width(mdl.Variables)];", [[20, 2]])
        check("Variables.x1 values",
              PRE_A + "mdl=fitlm(x,yv); y=mdl.Variables.x1;", XA)
        check("Variables.y values",
              PRE_A + "mdl=fitlm(x,yv); y=mdl.Variables.y;", YA)
        check("InputData alias x1",
              PRE_A + "mdl=fitlm(x,yv); y=mdl.InputData.x1;", XA)
        check("InputData alias y",
              PRE_A + "mdl=fitlm(x,yv); y=mdl.InputData.y;", YA)
        check("PredictorNames default",
              PRE_A + "mdl=fitlm(x,yv); "
              "y=double(strcmp(mdl.PredictorNames{1},'x1'));", [[1]])
        check("ResponseName default",
              PRE_A + "mdl=fitlm(x,yv); "
              "y=double(strcmp(mdl.ResponseName,'y'));", [[1]])
        check("VariableNames default",
              PRE_B + "mdl=fitlm(x,yv); y=[double(strcmp("
              "mdl.VariableNames{1},'x1')) double(strcmp("
              "mdl.VariableNames{2},'x2')) double(strcmp("
              "mdl.VariableNames{3},'y'))];", [[1, 1, 1]])
        check("NumPredictors/NumVariables",
              PRE_B + "mdl=fitlm(x,yv); "
              "y=[mdl.NumPredictors mdl.NumVariables];", [[2, 3]])
        check("two-predictor Variables.x2",
              PRE_B + "mdl=fitlm(x,yv); y=mdl.Variables.x2;", XB[:, 1])

        # ---------- S02 naming options ----------
        SECTION[0] = "S02"
        check("PredictorNames option stored",
              PRE_B + "mdl=fitlm(x,yv,'PredictorNames',{'aa','bb'}); "
              "y=[double(strcmp(mdl.PredictorNames{1},'aa')) "
              "double(strcmp(mdl.PredictorNames{2},'bb'))];", [[1, 1]])
        check("PredictorNames option renames Variables",
              PRE_B + "mdl=fitlm(x,yv,'PredictorNames',{'aa','bb'}); "
              "y=mdl.Variables.bb;", XB[:, 1])
        check("VarNames option",
              PRE_B + "mdl=fitlm(x,yv,'VarNames',{'aa','bb','resp'}); "
              "y=[double(strcmp(mdl.ResponseName,'resp')) "
              "mdl.Variables.resp(1)];", [[1, YB[0]]])
        check("ResponseName option",
              PRE_A + "mdl=fitlm(x,yv,'ResponseName','resp'); "
              "y=[double(strcmp(mdl.ResponseName,'resp')) "
              "mdl.Variables.resp(2)];", [[1, YA[1]]])
        check("Intercept false still stores",
              PRE_A + "mdl=fitlm(x,yv,'Intercept',false); "
              "y=[height(mdl.Variables) mdl.Variables.y(3)];",
              [[20, YA[2]]])

        # ---------- S03 non-plain forms store used rows ----------
        SECTION[0] = "S03"
        check("Weights form stores",
              PRE_B + "mdl=fitlm(x,yv,'Weights',ones(20,1)); "
              "y=[height(mdl.Variables) mdl.Variables.x1(20)];",
              [[20, 20]])
        check("RobustOpts form stores",
              PRE_B + "mdl=fitlm(x,yv,'RobustOpts','on'); "
              "y=height(mdl.Variables);", [[20]])
        check("quadratic stores raw predictors",
              PRE_B + "mdl=fitlm(x,yv,'quadratic'); "
              "y=[width(mdl.Variables) mdl.Variables.x2(5)];",
              [[3, XB[4, 1]]])
        check("Exclude drops rows from Variables",
              PRE_B + "mdl=fitlm(x,yv,'Exclude',[1 2]); "
              "y=[height(mdl.Variables) mdl.NumObservations "
              "mdl.Variables.x1(1)];", [[18, 18, 3]])
        check("NaN row dropped from Variables",
              PRE_A + "yv(3)=NaN; mdl=fitlm(x,yv); "
              "y=[height(mdl.Variables) mdl.Variables.x1(3)];",
              [[19, 4]])
        check("formula spec stores",
              PRE_B + "mdl=fitlm(x,yv,'y ~ x1*x2'); "
              "y=height(mdl.InputData);", [[20]])

        # ---------- S04 dwtest(mdl) vs hand design ----------
        SECTION[0] = "S04"
        DA = np.column_stack([np.ones(20), XA])
        rA, _ = ols_resid(DA, YA)
        check("dwtest(mdl) d hand",
              PRE_A + "mdl=fitlm(x,yv); [p,d]=dwtest(mdl); y=d;",
              [[dw_hand(rA)]])
        check("dwtest(mdl) equals dwtest(r,[1 x])",
              PRE_A + "mdl=fitlm(x,yv); [p1,d1]=dwtest(mdl); "
              "[p2,d2]=dwtest(mdl.Residuals.Raw,[ones(20,1) x]); "
              "y=[p1-p2 d1-d2];", [[0, 0]], tol=1e-12)
        check("dwtest(mdl,'exact','right') equals residual form",
              PRE_A + "mdl=fitlm(x,yv); [p1,d1]=dwtest(mdl,'exact',"
              "'right'); [p2,d2]=dwtest(mdl.Residuals.Raw,"
              "[ones(20,1) x],'Tail','right'); y=p1-p2;", [[0]],
              tol=1e-12)
        check("dwtest(mdl,'approximate','left') equals residual",
              PRE_A + "mdl=fitlm(x,yv); [p1,d1]=dwtest(mdl,"
              "'approximate','left'); [p2,d2]=dwtest("
              "mdl.Residuals.Raw,[ones(20,1) x],'Method',"
              "'approximate','Tail','left'); y=p1-p2;", [[0]],
              tol=1e-12)
        check("tail relation right+left=1",
              PRE_A + "mdl=fitlm(x,yv); pr=dwtest(mdl,'exact',"
              "'right'); pl=dwtest(mdl,'exact','left'); y=pr+pl;",
              [[1]], tol=1e-12)
        check("both = 2*min tail capped",
              PRE_A + "mdl=fitlm(x,yv); pb=dwtest(mdl); "
              "pr=dwtest(mdl,'exact','right'); "
              "y=pb-2*min(pr,1-pr);", [[0]], tol=1e-12)
        # Intercept false: design has no ones column.
        rNI, _ = ols_resid(XA.reshape(-1, 1), YA)
        check("no-intercept design",
              PRE_A + "mdl=fitlm(x,yv,'Intercept',false); "
              "[p,d]=dwtest(mdl); y=d;", [[dw_hand(rNI)]])
        check("no-intercept equals dwtest(r,x)",
              PRE_A + "mdl=fitlm(x,yv,'Intercept',false); "
              "[p1,d1]=dwtest(mdl); [p2,d2]=dwtest("
              "mdl.Residuals.Raw,x); y=[p1-p2 d1-d2];", [[0, 0]],
              tol=1e-12)
        # Quadratic: hand design [1 x1 x2 x1:x2 x1^2 x2^2].
        DQ = np.column_stack([np.ones(20), XB, XB[:, 0] * XB[:, 1],
                              XB[:, 0] ** 2, XB[:, 1] ** 2])
        rQ, _ = ols_resid(DQ, YB)
        check("quadratic design d",
              PRE_B + "mdl=fitlm(x,yv,'quadratic'); [p,d]=dwtest(mdl);"
              " y=d;", [[dw_hand(rQ)]])
        check("quadratic equals hand-design residual form",
              PRE_B + "mdl=fitlm(x,yv,'quadratic'); [p1,d1]="
              "dwtest(mdl); D=[ones(20,1) x x(:,1).*x(:,2) "
              "x(:,1).^2 x(:,2).^2]; [p2,d2]=dwtest("
              "mdl.Residuals.Raw,D); y=[p1-p2 d1-d2];", [[0, 0]],
              tol=1e-12)
        check("interactions design",
              PRE_B + "mdl=fitlm(x,yv,'interactions'); [p1,d1]="
              "dwtest(mdl); D=[ones(20,1) x x(:,1).*x(:,2)]; "
              "[p2,d2]=dwtest(mdl.Residuals.Raw,D); y=p1-p2;",
              [[0]], tol=1e-12)
        check("formula design",
              PRE_B + "mdl=fitlm(x,yv,'y ~ x1 + x2'); [p1,d1]="
              "dwtest(mdl); [p2,d2]=dwtest(mdl.Residuals.Raw,"
              "[ones(20,1) x]); y=p1-p2;", [[0]], tol=1e-12)
        check("renamed predictors design",
              PRE_B + "mdl=fitlm(x,yv,'quadratic','PredictorNames',{'aa','bb'}); [p1,d1]=dwtest(mdl); D=[ones(20,1) x "
              "x(:,1).*x(:,2) x(:,1).^2 x(:,2).^2]; [p2,d2]="
              "dwtest(mdl.Residuals.Raw,D); y=p1-p2;", [[0]],
              tol=1e-12)
        check("Exclude model dwtest on used rows",
              PRE_B + "mdl=fitlm(x,yv,'Exclude',[1 2]); [p1,d1]="
              "dwtest(mdl); [p2,d2]=dwtest(mdl.Residuals.Raw,"
              "[ones(18,1) x(3:20,:)]); y=[p1-p2 d1-d2];", [[0, 0]],
              tol=1e-12)
        check("Weights model dwtest runs on design",
              PRE_B + "mdl=fitlm(x,yv,'Weights',ones(20,1)); "
              "[p1,d1]=dwtest(mdl); [p2,d2]=dwtest("
              "mdl.Residuals.Raw,[ones(20,1) x]); y=p1-p2;", [[0]],
              tol=1e-12)
        check("case-insensitive method/tail",
              PRE_A + "mdl=fitlm(x,yv); p1=dwtest(mdl,'EXACT',"
              "'Right'); p2=dwtest(mdl,'exact','right'); y=p1-p2;",
              [[0]], tol=1e-12)

        # ---------- S05 Monte Carlo oracle ----------
        SECTION[0] = "S05"
        dA = dw_hand(rA)
        check("MC oracle dataset A right tail",
              PRE_A + "mdl=fitlm(x,yv); y=dwtest(mdl,'exact',"
              "'right');", [[mc_lower(DA, dA)]], tol=0.006)
        DB = np.column_stack([np.ones(20), XB])
        rB, _ = ols_resid(DB, YB)
        check("MC oracle dataset B right tail",
              PRE_B + "mdl=fitlm(x,yv); y=dwtest(mdl,'exact',"
              "'right');", [[mc_lower(DB, dw_hand(rB), seed=99)]],
              tol=0.006)

        # ---------- S06 errors + regression ----------
        SECTION[0] = "S06"
        check_err("bad method", PRE_A + "mdl=fitlm(x,yv); "
                  "y=dwtest(mdl,'bogus');")
        check_err("bad tail", PRE_A + "mdl=fitlm(x,yv); "
                  "y=dwtest(mdl,'exact','bogus');")
        check_err("too many args", PRE_A + "mdl=fitlm(x,yv); "
                  "y=dwtest(mdl,'exact','both','extra');")
        check_err("struct without input data",
                  "s=struct('a',1); y=dwtest(s);")
        check_err("fitglm model rejected",
                  PRE_B + "mdl=fitglm(x,yv); y=dwtest(mdl);")
        check("residual form regression",
              "r=[1;-1;1;-1;1;-1]; [p,d]=dwtest(r,ones(6,1)); y=d;",
              [[dw_hand(np.array([1., -1, 1, -1, 1, -1]))]])
        _, betaA = ols_resid(DA, YA)
        check("fitlm coefficients unchanged (hand OLS)",
              PRE_A + "mdl=fitlm(x,yv); y=mdl.Coefficients.Estimate;",
              betaA)
        check("fitlm Rsquared unchanged (hand)",
              PRE_A + "mdl=fitlm(x,yv); y=mdl.Rsquared.Ordinary;",
              [[1 - np.sum(rA ** 2) /
                np.sum((YA - YA.mean()) ** 2)]])
        check("coefTest(mdl) sibling still works",
              PRE_B + "mdl=fitlm(x,yv); y=coefTest(mdl,[0 1 0]);",
              [[run(PRE_B + "mdl=fitlm(x,yv); "
                    "y=coefTest(mdl,[0 1 0]);")[0, 0]]])

        for name in sorted(SECTION_COUNTS):
            total, passed = SECTION_COUNTS[name]
            print(f"{name}: {passed}/{total}")
        print(f"TOTAL: {CASES[1]}/{CASES[0]}")
        for f in FAILURES:
            print("FAIL", f)
        self.assertEqual(CASES[1], CASES[0],
                         f"{CASES[0] - CASES[1]} cases failed")


if __name__ == "__main__":
    unittest.main(verbosity=1)
