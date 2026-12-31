#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1307 differential fuzzer: optimization solvers, deep pass (Lane 4).

Last dedicated optimization pass was step 1147 (2,600 cases, 12 defect
classes; uncovered surface of 1120).  Recent families: categorical 1300,
polynomial 1293, table 1286, logical/bitwise 1277, datetime 1271, JSON
1263, image 1257, graph 1250, dense linalg 1244.  Optimization (1147) is
the oldest uncovered family.  Spot-checked this run: 1147 classes D01
(MultiStart 2-output), D02 (GlobalSearch), D03 (MaxIterations exitflag),
D04/D05 (OutputFcn option), D06 (MaxFunctionEvaluations), D08 (legacy
optimset names), D09 (particleswarm row), D11 (optimvar matrix size,
evaluate, prob2struct/optimconstr exist) are closed and not recounted.
D07 (coneprog pure-norm cone) was later reclassified as a documented
oracle rejection (gamma sign); the pure-norm ball with gamma<0 is
re-measured here as a green group and passes.

Oracle: scipy.optimize (linprog/HiGHS, nnls, SLSQP for QP/cone/fminimax),
brute-force enumeration for intlinprog, closed-form optima for diagonal
quadratics / box projections / 1-D quadratics / roots, and documented
MATLAB signatures: intlinprog(f,intcon,A,b,Aeq,beq,lb,ub,options) is a
documented form (options without x0); optimproblem(Name,Value) accepts
'Objective' and 'Constraints' name-value pairs; coneprog with
secondordercone(A,b,d,gamma) means ||A*x-b|| <= d'*x-gamma, so d=0,
gamma<0 is the pure norm ball ||x|| <= -gamma.
Oracle-uncertain (counted separately, NOT defects): O01 quadprog with
indefinite H (MATLAB requires convex H for the default algorithm; the
returned point is a maximiser, but documented behaviour is undefined),
O02 fgoalattain with a zero weight (documented weights are positive).
Not asserted: exact iteration counts, message/algorithm strings, Display
text, stochastic trajectories (only near-optimality), fseminf sampling
semantics, exact error text.
"""
from collections import Counter
import itertools

import numpy as np
from scipy import optimize as so

import warnings
warnings.filterwarnings('ignore')
import mr

SEED = 13071307
rng = np.random.default_rng(SEED)
CASES = 0
ELEMENTS = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()


def mat(a):
    a = np.atleast_2d(np.asarray(a, dtype=float))
    return "[" + ";".join(" ".join(repr(float(v)) for v in row) for row in a) + "]"


def col(a):
    return mat(np.asarray(a, dtype=float).reshape(-1, 1))


def row(a):
    return mat(np.asarray(a, dtype=float).reshape(1, -1))


def run(src):
    env = mr.run_source(src).env
    out = {}
    for k, v in env.items():
        if isinstance(v, np.ndarray):
            out[k] = np.asarray(v, dtype=float)
    return out


def check(cls, src, want, tol=1e-6):
    """want: dict var -> array-like (shape-sensitive) or ('fval', v) handled
    by caller.  One case; elements = total compared scalars."""
    global CASES, ELEMENTS
    CASES += 1
    BY_CLS[cls] += 1
    ELEMENTS += sum(int(np.asarray(w).size) for w in want.values())
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src[:160], "ERR " + str(e)[:90],
                           repr({k: np.asarray(w).tolist() for k, w in want.items()})[:90]))
        return
    for k, w in want.items():
        w = np.asarray(w, dtype=float)
        g = got.get(k)
        if g is None or g.shape != w.shape or not np.allclose(
                g, w, rtol=1e-6, atol=tol, equal_nan=True):
            MISMATCHES.append((cls, src[:160],
                               repr(None if g is None else g.tolist())[:90],
                               repr(w.tolist())[:90]))
            return
    GREEN[cls] += 1


def check_pred(cls, src, pred, elements=1):
    """pred(env dict of arrays) -> bool."""
    global CASES, ELEMENTS
    CASES += 1
    BY_CLS[cls] += 1
    ELEMENTS += elements
    try:
        got = run(src)
        ok = bool(pred(got))
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src[:160], "ERR " + str(e)[:90], "pred"))
        return
    if ok:
        GREEN[cls] += 1
    else:
        MISMATCHES.append((cls, src[:160],
                           repr({k: v.tolist() for k, v in got.items()
                                 if k in "xfe"})[:90], "pred"))


# ---- LP vs HiGHS: fval + exitflag + feasibility of returned x ----
for _ in range(180):
    n = int(rng.integers(2, 6)); m = int(rng.integers(1, 6))
    c = rng.normal(size=n); A = rng.normal(size=(m, n))
    x0 = rng.uniform(0, 2, size=n); b = A @ x0 + rng.uniform(0, 2, size=m)
    lb = np.zeros(n); ub = np.full(n, 3.0)
    res = so.linprog(c, A_ub=A, b_ub=b, bounds=list(zip(lb, ub)), method="highs")
    src = ("[x,f,e]=linprog(%s,%s,%s,[],[],%s,%s);"
           % (col(c), mat(A), col(b), col(lb), col(ub)))
    check_pred("G-LP", src, lambda g, c=c, A=A, b=b, fv=res.fun: (
        abs(g["f"][0, 0] - fv) < 1e-6 and g["e"][0, 0] == 1
        and np.all(A @ g["x"].ravel() <= b + 1e-7)
        and np.all(g["x"] >= -1e-9) and np.all(g["x"] <= 3 + 1e-9)), n + 2)

# ---- QP: diagonal H box projection (closed form) + general ineq vs SLSQP ----
for _ in range(120):
    n = int(rng.integers(1, 6))
    d = rng.uniform(0.5, 4, size=n); cen = rng.normal(size=n) * 2
    lb = rng.uniform(-2, 0, size=n); ub = lb + rng.uniform(0.5, 4, size=n)
    xs = np.clip(cen, lb, ub)
    fv = float(np.sum(0.5 * d * xs**2 - d * cen * xs))
    src = ("[x,f,e]=quadprog(diag(%s),%s,[],[],[],[],%s,%s);"
           % (row(d), col(-d * cen), col(lb), col(ub)))
    check("G-QPbox", src, {"x": xs.reshape(-1, 1), "f": [[fv]], "e": [[1]]}, 1e-7)
for _ in range(60):
    n = 3
    M = rng.normal(size=(n, n)); H = M @ M.T + np.eye(n)
    f = rng.normal(size=n); A = rng.normal(size=(2, n))
    x0 = rng.uniform(0, 1, size=n); b = A @ x0 + rng.uniform(0.1, 1, size=2)
    res = so.minimize(lambda x: 0.5 * x @ H @ x + f @ x, x0, jac=lambda x: H @ x + f,
                      bounds=[(0, 3)] * n,
                      constraints=[{"type": "ineq", "fun": lambda x, A=A, b=b: b - A @ x}],
                      method="SLSQP", options={"ftol": 1e-12})
    src = ("[x,f,e]=quadprog(%s,%s,%s,%s,[],[],%s,%s);"
           % (mat(H), col(f), mat(A), col(b), col(np.zeros(n)), col(np.full(n, 3.0))))
    check_pred("G-QPineq", src, lambda g, fv=res.fun: (
        abs(g["f"][0, 0] - fv) < 1e-6 and g["e"][0, 0] == 1), n + 2)

# ---- intlinprog vs brute force; D01 options-only 9th argument ----
for i in range(100):
    n = 3
    c = rng.integers(-5, 6, size=n).astype(float)
    A = rng.integers(0, 4, size=(2, n)).astype(float)
    b = rng.integers(2, 9, size=2).astype(float)
    best = None
    for xs in itertools.product(range(5), repeat=n):
        xs = np.array(xs, dtype=float)
        if np.all(A @ xs <= b) and (best is None or c @ xs < best):
            best = float(c @ xs)
    src = ("[x,f,e]=intlinprog(%s,[1 2 3],%s,%s,[],[],%s,%s);"
           % (col(c), mat(A), col(b), col(np.zeros(n)), col(np.full(n, 4.0))))
    check_pred("G-MILP", src, lambda g, c=c, A=A, b=b, best=best: (
        abs(g["f"][0, 0] - best) < 1e-9 and g["e"][0, 0] == 1
        and np.allclose(g["x"], np.round(g["x"]))
        and np.all(A @ g["x"].ravel() <= b + 1e-9)), n + 2)
for _ in range(40):  # D01: documented options-without-x0 form
    n = 2
    c = rng.integers(-5, 0, size=n).astype(float)
    src = ("[x,f,e]=intlinprog(%s,[1 2],[1 1],3,[],[],[0;0],[10;10],"
           "optimoptions('intlinprog','Display','off'));" % col(c))
    # optimum: put all 3 units on the more negative coefficient
    fv = 3.0 * float(np.min(c))
    check_pred("D01", src, lambda g, fv=fv: abs(g["f"][0, 0] - fv) < 1e-9
               and g["e"][0, 0] == 1, n + 2)

# ---- lsqnonneg vs scipy nnls; lsqlin diagonal box clip ----
for _ in range(80):
    m, n = int(rng.integers(3, 8)), int(rng.integers(2, 5))
    C = rng.normal(size=(m, n)); d = rng.normal(size=m)
    xs, rn = so.nnls(C, d)
    src = "[x,f]=lsqnonneg(%s,%s);" % (mat(C), col(d))
    check("G-NNLS", src, {"x": xs.reshape(-1, 1), "f": [[rn**2]]}, 1e-7)
for _ in range(60):
    n = int(rng.integers(1, 6))
    s = rng.uniform(0.5, 3, size=n); d = rng.normal(size=n) * 2
    lb = rng.uniform(-2, 0, size=n); ub = lb + rng.uniform(0.5, 4, size=n)
    xs = np.clip(d / s, lb, ub)
    fv = float(np.sum((s * xs - d) ** 2))
    src = ("[x,f]=lsqlin(diag(%s),%s,[],[],[],[],%s,%s);"
           % (row(s), col(d), col(lb), col(ub)))
    check("G-LSQLIN", src, {"x": xs.reshape(-1, 1), "f": [[fv]]}, 1e-7)

# ---- fminbnd / fzero closed form ----
for _ in range(80):
    cen = rng.normal() * 3; a = rng.uniform(0.5, 3)
    lo, hi = cen - rng.uniform(0.1, 4), cen + rng.uniform(0.1, 4)
    if rng.random() < 0.4:
        lo = cen + rng.uniform(0.1, 2)  # vertex outside, min at lo
        hi = lo + rng.uniform(0.1, 3)
    xs = float(np.clip(cen, lo, hi))
    src = "[x,f,e]=fminbnd(@(x)%r*(x-%r)^2,%r,%r);" % (a, cen, lo, hi)
    # default TolX=1e-4 documented: x accuracy ~1e-4, not a defect
    check("G-FMINBND", src, {"x": [[xs]], "f": [[a * (xs - cen) ** 2]], "e": [[1]]}, 2e-3)
for _ in range(80):
    r = rng.normal() * 3; a = rng.uniform(0.5, 3)
    src = "[x,f,e]=fzero(@(x)%r*(x-%r),%r);" % (a, r, r + rng.uniform(0.5, 2))
    check("G-FZERO", src, {"x": [[r]], "f": [[0.0]], "e": [[1]]}, 1e-8)

# ---- fminunc / fmincon diagonal quadratics, row and column x0 ----
for _ in range(120):
    n = int(rng.integers(1, 5))
    d = rng.uniform(0.5, 4, size=n); cen = rng.normal(size=n) * 2
    cen_s = ";".join(repr(float(v)) for v in cen)
    d_s = ";".join(repr(float(v)) for v in d)
    fun = "@(x)sum([%s].*(x(:)-[%s]).^2)" % (d_s, cen_s)
    if rng.random() < 0.5:
        src = "[x,f,e]=fminunc(%s,%s);" % (fun, row(np.zeros(n)))
        want_x = cen.reshape(1, -1)
    else:
        lb = rng.uniform(-2, 0, size=n); ub = lb + rng.uniform(0.5, 4, size=n)
        xs = np.clip(cen, lb, ub)
        src = ("[x,f,e]=fmincon(%s,%s,[],[],[],[],%s,%s);"
               % (fun, col(np.clip(np.zeros(n), lb, ub)), col(lb), col(ub)))
        want_x = xs.reshape(-1, 1)
    fv = float(np.sum(d * (want_x.ravel() - cen) ** 2))
    check("G-FMINUNC/CON", src, {"x": want_x, "f": [[fv]], "e": [[1]]}, 1e-5)

# ---- fsolve / lsqnonlin / lsqcurvefit ----
for _ in range(30):
    cen = rng.normal(size=2) * 2
    src = ("[x,f,e]=fsolve(@(x)[x(1)-%r;x(2)-%r],[0;0]);" % (cen[0], cen[1]))
    check("G-FSOLVE", src, {"x": cen.reshape(-1, 1), "f": [[0.0], [0.0]]}, 1e-6)
for _ in range(30):
    cen = rng.normal(size=3)
    src = ("[x,f]=lsqnonlin(@(x)[x(1)-%r;x(2)-%r;x(3)-%r],[0;0;0]);"
           % tuple(cen))
    check("G-LSQNONLIN", src, {"x": cen.reshape(-1, 1), "f": [[0.0]]}, 1e-7)
for _ in range(30):
    p = rng.normal(size=2); t = np.linspace(0, 2, 6)
    y = p[0] * t + p[1]
    src = ("[x,f]=lsqcurvefit(@(p,t)p(1)*t+p(2),[0;0],%s,%s);"
           % (col(t), col(y)))
    check("G-LSQCURVEFIT", src, {"x": p.reshape(-1, 1), "f": [[0.0]]}, 1e-7)

# ---- fminimax / fgoalattain: two 1-D quadratics, SLSQP oracle ----
for _ in range(80):
    c1, c2 = rng.normal(size=2) * 2
    fun = "@(x)[(x-%r)^2;(x-%r)^2]" % (c1, c2)
    if rng.random() < 0.5:
        res = so.minimize_scalar(lambda x: max((x - c1) ** 2, (x - c2) ** 2),
                                 bounds=(-6, 6), method="bounded")
        src = "[x,f,a,e]=fminimax(%s,0,[],[],[],[],-6,6);" % fun
        check("G-FMINIMAX", src,
              {"x": [[res.x]], "a": [[res.fun]], "e": [[1]]}, 1e-5)
    else:
        w = rng.uniform(0.5, 2, size=2)
        # min gamma s.t. (x-ci)^2 - wi*gamma <= 0  -> gamma = max_i (x-ci)^2/wi
        res = so.minimize_scalar(
            lambda x: max((x - c1) ** 2 / w[0], (x - c2) ** 2 / w[1]),
            bounds=(-6, 6), method="bounded")
        src = ("[x,f,a,e]=fgoalattain(%s,0,[0;0],%s,[],[],[],[],-6,6);"
               % (fun, col(w)))
        check("G-FGOALATTAIN", src,
              {"x": [[res.x]], "a": [[res.fun]], "e": [[1]]}, 1e-5)

# ---- coneprog general d vs SLSQP; pure-norm ball gamma<0 (green) ----
for _ in range(40):
    c = rng.normal(size=2)
    # ||x|| <= x1 + 1  (d=[1;0], gamma=-1), box [-3,3]^2
    cons = [{"type": "ineq", "fun": lambda x: x[0] + 1 - np.linalg.norm(x)}]
    res = so.minimize(lambda x: c @ x, np.zeros(2), jac=lambda x: c,
                      bounds=[(-3, 3)] * 2, constraints=cons, method="SLSQP",
                      options={"ftol": 1e-12})
    src = ("soc=secondordercone(eye(2),[0;0],[1;0],-1);"
           "[x,f,e]=coneprog(%s,soc,[],[],[],[],[-3;-3],[3;3]);" % col(c))
    check_pred("G-CONE", src, lambda g, fv=res.fun: (
        abs(g["f"][0, 0] - fv) < 1e-6 and g["e"][0, 0] == 1), 4)
for _ in range(40):  # pure norm: min c'x s.t. ||x|| <= gam  ->  x=-gam*c/||c||
    c = rng.normal(size=2); gam = rng.uniform(0.5, 2)
    xs = -gam * c / np.linalg.norm(c)
    src = ("soc=secondordercone(eye(2),[0;0],[0;0],%r);"
           "[x,f,e]=coneprog(%s,soc,[],[],[],[],[-5;-5],[5;5]);"
           % (-gam, col(c)))
    check("G-CONEPURE", src, {"x": xs.reshape(-1, 1),
                       "f": [[float(c @ xs)]], "e": [[1]]}, 1e-7)

# ---- problem-based: property form (green) vs D02 name-value form ----
for _ in range(60):
    cen = rng.normal() * 2; ub = cen + rng.uniform(-1, 2)
    xs = float(min(cen, ub))
    src = ("v=optimvar('x','LowerBound',-5,'UpperBound',%r);"
           "p=optimproblem;p.Objective=(v-%r)^2;s=solve(p);x=s.x;" % (ub, cen))
    check("G-OPTIMPROB", src, {"x": [[xs]]}, 1e-6)
for _ in range(40):  # D02: optimproblem('Objective',expr,'Constraints',con)
    cen = rng.normal() * 2; ub = cen + rng.uniform(-1, 2)
    xs = float(min(cen, ub))
    src = ("v=optimvar('x');"
           "p=optimproblem('Objective',(v-%r)^2,'Constraints',v<=%r);"
           "s=solve(p);x=s.x;" % (cen, ub))
    check("D02", src, {"x": [[xs]]}, 1e-6)

# ---- global solvers: near-optimality only ----
for i in range(24):
    cen = rng.uniform(0.5, 4.5, size=2)
    fun = "@(x)sum((x-%s).^2)" % row(cen)
    solver = ["ga", "particleswarm", "patternsearch", "simulannealbnd"][i % 4]
    if solver == "ga":
        src = "[x,f]=ga(%s,2,[],[],[],[],[0 0],[5 5]);" % fun
    elif solver == "particleswarm":
        src = "[x,f]=particleswarm(%s,2,[0 0],[5 5]);" % fun
    elif solver == "patternsearch":
        src = "[x,f]=patternsearch(%s,[0 0],[],[],[],[],[0 0],[5 5]);" % fun
    else:
        src = "[x,f]=simulannealbnd(%s,[0 0],[0 0],[5 5]);" % fun
    check_pred("G-GLOBAL", src, lambda g, cen=cen: (
        g["x"].shape == (1, 2) and np.max(np.abs(g["x"].ravel() - cen)) < 0.05), 3)

# ---- infeasible / unbounded exitflags (documented: -2 infeasible, -3 unbounded) ----
for _ in range(60):
    kind = int(rng.integers(0, 4))
    if kind == 0:
        src = "[x,f,e]=linprog([1;1],[1 1],-1,[],[],[0;0],[1;1]);"
    elif kind == 1:
        src = "[x,f,e]=linprog([-1],[],[],[],[],[0],[]);"
    elif kind == 2:
        src = "[x,f,e]=quadprog(eye(2),[0;0],[1 1],-1,[],[],[0;0],[1;1]);"
    else:
        src = "[x,f,e]=intlinprog([1;1],[1 2],[1 1],-1,[],[],[0;0],[10;10]);"
    want_e = -3 if kind == 1 else -2
    check_pred("G-EXITFLAG", src, lambda g, we=want_e: (
        g["e"][0, 0] == we and g["x"].size == 0), 3)

# ---- documented option / algorithm names accepted ----
opt_cases = [
    "o=optimoptions('fmincon','Algorithm','interior-point');y=1;",
    "o=optimoptions('fmincon','Algorithm','sqp');y=1;",
    "o=optimoptions('fmincon','Algorithm','active-set');y=1;",
    "o=optimoptions('fmincon','Algorithm','trust-region-reflective');y=1;",
    "o=optimoptions('fminunc','Algorithm','quasi-newton');y=1;",
    "o=optimoptions('fminunc','Algorithm','trust-region');y=1;",
    "o=optimoptions('linprog','Algorithm','dual-simplex');y=1;",
    "o=optimoptions('linprog','Algorithm','interior-point');y=1;",
    "o=optimoptions('quadprog','Algorithm','interior-point-convex');y=1;",
    "o=optimoptions('quadprog','Algorithm','active-set');y=1;",
    "o=optimoptions('fsolve','Algorithm','trust-region-dogleg');y=1;",
    "o=optimoptions('fsolve','Algorithm','levenberg-marquardt');y=1;",
    "o=optimoptions('lsqnonlin','Algorithm','trust-region-reflective');y=1;",
    "o=optimoptions('intlinprog','Display','off');y=1;",
    "o=optimset('TolX',1e-8,'MaxIter',100);y=1;",
]
for i in range(60):
    check("G-OPTIONS", opt_cases[i % len(opt_cases)], {"y": [[1]]})

# ---- O01 indefinite quadprog; O02 fgoalattain zero weight ----
for _ in range(30):
    src = "[x,f,e]=quadprog(-eye(2),[0;0],[],[],[],[],[0;0],[1;1]);"
    check_pred("O01", src, lambda g: abs(g["f"][0, 0] + 0.5) < 1e-9, 3)
for _ in range(20):
    c1, c2 = rng.normal(size=2) * 2
    src = ("[x,f,a]=fgoalattain(@(x)[(x-%r)^2;(x-%r)^2],0,[0;0],[1;0]);"
           % (c1, c2))
    check_pred("O02", src, lambda g, c1=c1: abs(g["x"][0, 0] - c1) < 1e-5, 3)

if __name__ == "__main__":
    mm = Counter(cls for cls, *_ in MISMATCHES)
    print("seed", SEED, "cases", CASES, "elements", ELEMENTS,
          "mismatches", len(MISMATCHES))
    for cls in sorted(BY_CLS):
        print(cls, "cases", BY_CLS[cls], "green", GREEN[cls],
              "mismatch", mm[cls])
    seen = Counter()
    for cls, src, got, want in MISMATCHES:
        if seen[cls] < 2:
            print("EX", cls, src, "| got", got, "| want", want)
            seen[cls] += 1
