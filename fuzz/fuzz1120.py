#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1120 differential fuzzer: optimization solvers (Lane 2).

First fuzz pass over this family (recent lanes: signal 1115, graph 1110,
datetime 1105, sparse 1099, table 1094).  Random convex quadratics, LPs,
QPs, MILPs, least-squares problems, root problems and global-solver
problems are checked against independent oracles, plus deterministic
edge cases (empty/inconsistent bounds, exitflags, lambda multipliers,
options objects, documented-but-missing functions and options, error
cases).

Oracle: SciPy.optimize (linprog/HiGHS, minimize SLSQP, least_squares,
lsq_linear, nnls, minimize_scalar), brute-force enumeration for
intlinprog, active-set enumeration for box QP, analytic optima for
diagonal quadratics / fminimax / fgoalattain / known roots, and
documented MATLAB semantics read this run from MathWorks pages:
linprog/intlinprog empty lb means no lower bound (-Inf), exitflags
1/0/-2/-3, inconsistent bounds give x=x0 (or []) with fval=[] and
exitflag -2 rather than an error (linprog/lsqnonlin notes), lsqnonlin
[x,resnorm,residual,exitflag,output,lambda,jacobian], fminimax
[x,fval,maxfval,exitflag,output,lambda], fgoalattain
[x,fval,attainfactor,exitflag,...], coneprog(f,Asc,bsc,A,b,Aeq,beq,lb,ub),
ga(fun,nvars,A,b,Aeq,beq,lb,ub,nonlcon,options), linprog(...,lb,ub,x0,
options), optimset() with no arguments, optimoptions documented option
names per solver, fmincon interior-point exitflag -3 for unbounded.

Not asserted: exact iteration/funcCount counts, algorithm/message
strings, Display output text, stochastic solver trajectories (only
near-optimality and bound satisfaction), Hessian approximation quality
beyond the exact quadratic case, gradient-supplying objective forms
(SpecifyObjectiveGradient with multi-output handles), OutputFcn/
PlotFcn, UseParallel execution, problem-based optimvar/optimproblem
objects beyond exist() (absent), single precision.
"""
import itertools
from collections import Counter

import numpy as np
from scipy import optimize as so

import mr

SEED = 11201120
CASES = 0
ELEMENTS = 0
MISMATCHES = []  # (class, repro, got, want)
rng = np.random.default_rng(SEED)


def val_of(v):
    return v if isinstance(v, (np.ndarray, str)) else getattr(v, "data", v)


def arr_eq(got, want, tol=1e-8):
    if isinstance(want, str):
        return got == want
    try:
        g = np.asarray(got, dtype=float)
        w = np.asarray(want, dtype=float)
    except Exception:  # noqa: BLE001
        return repr(got) == repr(want)
    if g.size != w.size:
        return False
    g, w = g.ravel(), w.ravel()  # shapes pinned separately via size() cases
    both_nan = np.isnan(g) & np.isnan(w)
    close = np.isclose(g, w, rtol=max(tol, 1e-7), atol=tol, equal_nan=False)
    inf_eq = (g == w) & np.isinf(g)
    return bool(np.all(close | both_nan | inf_eq))


def record(cls, repro, got, want, tol=1e-8):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    if not arr_eq(got, want, tol):
        MISMATCHES.append((cls, repro, repr(val_of(got))[:110],
                           repr(want)[:110]))


def check(cls, src, want, var="y", tol=1e-8):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    try:
        got = val_of(mr.run_source(src).env[var])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:100], repr(want)[:100]))
        return
    if not arr_eq(got, want, tol):
        MISMATCHES.append((cls, src, repr(got)[:110], repr(want)[:110]))


def check_err(cls, src):
    global CASES
    CASES += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    MISMATCHES.append((cls, src, "no error", "error"))


def run_env(src):
    return {k: val_of(v) for k, v in mr.run_source(src).env.items()}


# ---- MATLAB source formatting -------------------------------------------
def num(v):
    return repr(float(v))


def vec(v):
    return "[" + " ".join(num(x) for x in np.ravel(v)) + "]"


def col(v):
    return "[" + ";".join(num(x) for x in np.ravel(v)) + "]"


def mat(m):
    m = np.atleast_2d(np.asarray(m, dtype=float))
    return "[" + ";".join(" ".join(num(x) for x in row) for row in m) + "]"


def diag_quad(c, w):
    """Anonymous @(x) sum(w.*(x-c).^2) with column c, w."""
    return f"@(x)sum({col(w)}.*(x-{col(c)}).^2)"


# ---- 1. fminunc / fminsearch ---------------------------------------------
for _ in range(300):
    n = int(rng.integers(1, 6))
    c = rng.uniform(-3, 3, n)
    w = rng.uniform(0.2, 5, n)
    x0 = rng.uniform(-3, 3, n)
    check("G-fminunc", f"[x,f,e]=fminunc({diag_quad(c, w)},{col(x0)});"
          " y=[x;f;e];", np.r_[c, 0.0, 1.0], tol=1e-6)
for _ in range(150):  # rotated quadratic, optimum c, Hessian 2*M'M
    n = int(rng.integers(2, 5))
    c = rng.uniform(-2, 2, n)
    m = rng.normal(size=(n, n)) + n * np.eye(n)
    x0 = rng.uniform(-2, 2, n)
    fun = f"@(x)sum(({mat(m)}*(x-{col(c)})).^2)"
    check("G-fminunc-rot", f"[x,f,e]=fminunc({fun},{col(x0)}); y=[x;f;e];",
          np.r_[c, 0.0, 1.0], tol=1e-5)
for _ in range(40):  # Rosenbrock, minimum (1,1)
    a = rng.uniform(0.5, 2)
    fun = f"@(x)({num(a)}-x(1))^2+100*(x(2)-x(1)^2)^2"
    check("G-fminunc-rosen", f"[x,f,e]=fminunc({fun},[0;0]); y=[x;e];",
          np.array([a, a * a, 1.0]), tol=1e-4)
for _ in range(50):  # gradient / Hessian outputs at the optimum
    c = rng.uniform(-3, 3)
    w = rng.uniform(0.5, 4)
    check("G-fminunc-gradhess",
          f"[x,f,e,o,g,h]=fminunc(@(x){num(w)}*(x-{num(c)})^2,0);"
          " y=[x;g;h];", np.array([c, 0.0, 2 * w]), tol=1e-5)
for _ in range(200):
    n = int(rng.integers(1, 5))
    c = rng.uniform(-3, 3, n)
    w = rng.uniform(0.2, 5, n)
    x0 = rng.uniform(-3, 3, n)
    check("G-fminsearch", f"[x,f,e]=fminsearch({diag_quad(c, w)},{col(x0)});"
          " y=[x;e];", np.r_[c, 1.0], tol=2e-3)
# shapes: row x0 stays row; matrix x0 is documented for fminunc/fminsearch
check("G-shape-row", "[x,f]=fminunc(@(x)sum((x-[1 2]).^2),[0 0]); y=size(x);",
      np.array([[1.0, 2.0]]))
for solver in ("fminunc", "fminsearch", "fsolve", "lsqnonlin"):
    if solver == "fsolve":
        src = "[x,f]=fsolve(@(x)x-[1 2;3 4],zeros(2)); y=[size(x) x(2,2)];"
    elif solver == "lsqnonlin":
        src = ("[x,f]=lsqnonlin(@(x)x-[1 2;3 4],zeros(2));"
               " y=[size(x) x(2,2)];")
    else:
        src = (f"[x,f]={solver}(@(x)sum(sum((x-[1 2;3 4]).^2)),zeros(2));"
               " y=[size(x) x(2,2)];")
    check("D01", src, np.array([[2.0, 2.0, 4.0]]), tol=1e-3)

# ---- 2. fminbnd ------------------------------------------------------------
for _ in range(300):
    c = rng.uniform(-5, 5)
    a, b = sorted(rng.uniform(-6, 6, 2))
    if b - a < 0.5:
        b = a + 0.5
    xs = min(max(c, a), b)
    check("G-fminbnd", f"[x,f,e]=fminbnd(@(x)(x-{num(c)})^2,{num(a)},{num(b)});"
          " y=[x;f;e];", np.array([xs, (xs - c) ** 2, 1.0]), tol=1e-3)
for _ in range(60):
    k = rng.uniform(0.5, 3)
    a, b = sorted(rng.uniform(-6, 6, 2))
    r = so.minimize_scalar(lambda t: np.cos(k * t), bounds=(a, b),
                           method="bounded",
                           options={"xatol": 1e-12})
    check("G-fminbnd-cos",
          f"[x,f,e]=fminbnd(@(x)cos({num(k)}*x),{num(a)},{num(b)}); y=[f;e];",
          np.array([r.fun, 1.0]), tol=3e-4)
check_err("G-fminbnd-err", "[x,f]=fminbnd(@(x)x^2,5,0); y=x;")

# ---- 3. fmincon -------------------------------------------------------------
for _ in range(250):  # box: clip
    n = int(rng.integers(1, 6))
    c = rng.uniform(-3, 3, n)
    w = rng.uniform(0.2, 5, n)
    lb = rng.uniform(-3, 0, n)
    ub = lb + rng.uniform(0.5, 4, n)
    xs = np.clip(c, lb, ub)
    check("G-fmincon-box",
          f"[x,f,e]=fmincon({diag_quad(c, w)},{col(np.clip(c, lb, ub))},"
          f"[],[],[],[],{col(lb)},{col(ub)}); y=[x;f;e];",
          np.r_[xs, np.sum(w * (xs - c) ** 2), 1.0], tol=1e-5)
for _ in range(150):  # linear inequalities vs SLSQP (fval only)
    n = int(rng.integers(2, 5))
    c = rng.uniform(-2, 2, n)
    w = rng.uniform(0.5, 3, n)
    A = rng.normal(size=(n + 2, n))
    xf = rng.uniform(-1, 1, n)
    b = A @ xf + rng.uniform(0, 2, n + 2)
    r = so.minimize(lambda x: np.sum(w * (x - c) ** 2), xf,
                    jac=lambda x: 2 * w * (x - c),
                    constraints=[{"type": "ineq",
                                  "fun": lambda x: b - A @ x,
                                  "jac": lambda x: -A}],
                    method="SLSQP", options={"ftol": 1e-14, "maxiter": 500})
    check("G-fmincon-A",
          f"[x,f,e]=fmincon({diag_quad(c, w)},{col(xf)},{mat(A)},{col(b)},"
          "[],[],[],[]); y=[f;e];", np.array([r.fun, 1.0]), tol=1e-5)
for _ in range(100):  # equality projection (diagonal weights, analytic)
    n = int(rng.integers(2, 5))
    c = rng.uniform(-2, 2, n)
    w = rng.uniform(0.5, 3, n)
    aeq = rng.normal(size=n)
    beq = float(rng.uniform(-1, 1))
    lam = (aeq @ c - beq) / np.sum(aeq ** 2 / w)
    xs = c - lam * aeq / w
    check("G-fmincon-eq",
          f"[x,f,e]=fmincon({diag_quad(c, w)},{col(xs)},{'[]'},[],"
          f"{vec(aeq)},{num(beq)},[],[]); y=[x;f;e];",
          np.r_[xs, np.sum(w * (xs - c) ** 2), 1.0], tol=1e-5)
for _ in range(50):  # nonlcon: stay in unit disk, optimum projection
    c = rng.uniform(-3, 3, 2)
    if np.linalg.norm(c) < 1.2:
        c = c / max(np.linalg.norm(c), 1e-9) * 2
    xs = c / np.linalg.norm(c)
    check("G-fmincon-nonlcon",
          f"[x,f,e]=fmincon(@(x)sum((x-{col(c)}).^2),[0;0],[],[],[],[],"
          "[],[],@(x)deal(sum(x.^2)-1,[])); y=[x;e];",
          np.r_[xs, 1.0], tol=1e-4)
for _ in range(50):  # lambda.upper/lower for active bound
    c = rng.uniform(1.5, 4)
    ub = rng.uniform(0, 1)
    check("G-fmincon-lambda",
          f"[x,f,e,o,l]=fmincon(@(x)(x-{num(c)})^2,0,[],[],[],[],0,{num(ub)});"
          " y=[x;l.upper;l.lower];",
          np.array([ub, 2 * (c - ub), 0.0]), tol=1e-5)
check("G-fmincon-infeasible",
      "[x,f,e]=fmincon(@(x)x^2,0,[1;-1],[-1;-1],[],[],[],[]); y=e;",
      np.array([[-2.0]]))
for _ in range(20):  # unbounded linear objective: exitflag -3 documented
    s = rng.choice([-1.0, 1.0])
    if s < 0:
        src = "[x,f,e]=fmincon(@(x)-x,0,[],[],[],[],0,[]); y=e;"
    else:
        src = "[x,f,e]=fmincon(@(x)x,0,[],[],[],[],[],0); y=e;"
    check("D02", src, np.array([[-3.0]]))

# ---- 4. linprog -------------------------------------------------------------
for _ in range(400):
    n = int(rng.integers(1, 6))
    f = rng.normal(size=n)
    lb = rng.uniform(-3, 0, n)
    ub = lb + rng.uniform(0.5, 5, n)
    m = int(rng.integers(0, 6))
    if m:
        A = rng.normal(size=(m, n))
        xf = rng.uniform(lb, ub)
        b = A @ xf + rng.uniform(0, 2, m)
    else:
        A = np.zeros((0, n))
        b = np.zeros(0)
    r = so.linprog(f, A_ub=A if m else None, b_ub=b if m else None,
                   bounds=list(zip(lb, ub)), method="highs")
    a_src = mat(A) if m else "[]"
    b_src = col(b) if m else "[]"
    check("G-linprog",
          f"[x,fv,e]=linprog({col(f)},{a_src},{b_src},[],[],"
          f"{col(lb)},{col(ub)}); y=[fv;e];",
          np.array([r.fun, 1.0]), tol=1e-7)
for _ in range(100):  # equality constraints
    n = int(rng.integers(2, 6))
    f = rng.normal(size=n)
    lb = rng.uniform(-2, 0, n)
    ub = lb + rng.uniform(1, 4, n)
    aeq = rng.normal(size=(1, n))
    xf = rng.uniform(lb, ub)
    beq = aeq @ xf
    r = so.linprog(f, A_eq=aeq, b_eq=beq, bounds=list(zip(lb, ub)),
                   method="highs")
    check("G-linprog-eq",
          f"[x,fv,e]=linprog({col(f)},[],[],{mat(aeq)},{col(beq)},"
          f"{col(lb)},{col(ub)}); y=[fv;e];",
          np.array([r.fun, 1.0]), tol=1e-7)
for _ in range(50):  # lambda for active upper bound
    fv = -rng.uniform(0.5, 3)
    ub = rng.uniform(0.5, 3)
    check("G-linprog-lambda",
          f"[x,f,e,o,l]=linprog({num(fv)},[],[],[],[],0,{num(ub)});"
          " y=[x;l.upper;l.lower];", np.array([ub, -fv, 0.0]), tol=1e-7)
# empty lb means NO lower bound (documented), not lb=0
for _ in range(60):
    c = rng.uniform(0.5, 4)
    # min x s.t. x <= -c : unbounded below -> exitflag -3
    check("D03",
          f"[x,f,e]=linprog([1],[1],[{num(-c)}],[],[],[],[]); y=e;",
          np.array([[-3.0]]))
    # min -x s.t. x <= -c with lb=[] : optimum x=-c, f=c
    check("D03",
          f"[x,f,e]=linprog([-1],[1],[{num(-c)}],[],[],[],[]); y=[x;f;e];",
          np.array([-c, c, 1.0]), tol=1e-7)
check("G-linprog-unbounded",
      "[x,f,e]=linprog([-1],[],[],[],[],0,inf); y=e;", np.array([[-3.0]]))
check("G-linprog-infeasible",
      "[x,f,e]=linprog([1],[1;-1],[-1;-1],[],[],[],[]); y=e;",
      np.array([[-2.0]]))
for _ in range(20):  # sparse f accepted by MATLAB linprog
    fv = -rng.uniform(0.5, 3)
    check("D04",
          f"[x,f,e]=linprog(sparse({num(fv)}),[],[],[],[],0,1); y=[x;f;e];",
          np.array([1.0, fv, 1.0]), tol=1e-7)
for _ in range(20):  # documented 9-argument form with x0 and options
    fv = -rng.uniform(0.5, 3)
    check("D05",
          f"[x,f,e]=linprog({num(fv)},[],[],[],[],0,1,[],"
          "optimoptions('linprog')); y=[x;f;e];",
          np.array([1.0, fv, 1.0]), tol=1e-7)

# ---- 5. quadprog ------------------------------------------------------------
def qp_box_oracle(H, f, lb, ub):
    n = len(f)
    best = None
    for states in itertools.product((-1, 0, 1), repeat=n):
        x = np.where(np.array(states) < 0, lb,
                     np.where(np.array(states) > 0, ub, 0.0))
        free = [i for i, s in enumerate(states) if s == 0]
        fixed = [i for i, s in enumerate(states) if s != 0]
        if free:
            rhs = -f[free] - H[np.ix_(free, fixed)] @ x[fixed]
            try:
                x[free] = np.linalg.solve(H[np.ix_(free, free)], rhs)
            except np.linalg.LinAlgError:
                continue
        if np.any(x < lb - 1e-9) or np.any(x > ub + 1e-9):
            continue
        g = H @ x + f
        if any(states[i] < 0 and g[i] < -1e-7 for i in range(n)):
            continue
        if any(states[i] > 0 and g[i] > 1e-7 for i in range(n)):
            continue
        val = 0.5 * x @ H @ x + f @ x
        if best is None or val < best[0]:
            best = (val, x.copy())
    return best


for _ in range(300):
    n = int(rng.integers(1, 5))
    m = rng.normal(size=(n, n))
    H = m @ m.T + 0.5 * np.eye(n)
    f = rng.normal(size=n)
    lb = rng.uniform(-3, 0, n)
    ub = lb + rng.uniform(0.5, 5, n)
    val, xs = qp_box_oracle(H, f, lb, ub)
    check("G-quadprog",
          f"[x,fv,e]=quadprog({mat(H)},{col(f)},[],[],[],[],"
          f"{col(lb)},{col(ub)}); y=[x;fv;e];",
          np.r_[xs, val, 1.0], tol=1e-6)
for _ in range(100):  # A constraints vs SLSQP fval
    n = int(rng.integers(2, 5))
    m = rng.normal(size=(n, n))
    H = m @ m.T + 0.5 * np.eye(n)
    f = rng.normal(size=n)
    A = rng.normal(size=(n + 1, n))
    xf = rng.uniform(-1, 1, n)
    b = A @ xf + rng.uniform(0, 2, n + 1)
    r = so.minimize(lambda x: 0.5 * x @ H @ x + f @ x, xf,
                    jac=lambda x: H @ x + f,
                    constraints=[{"type": "ineq",
                                  "fun": lambda x: b - A @ x,
                                  "jac": lambda x: -A}],
                    method="SLSQP", options={"ftol": 1e-14, "maxiter": 500})
    check("G-quadprog-A",
          f"[x,fv,e]=quadprog({mat(H)},{col(f)},{mat(A)},{col(b)},"
          "[],[],[],[]); y=[fv;e];", np.array([r.fun, 1.0]), tol=1e-6)
for _ in range(50):  # lambda.upper: H=2, f=-2c, ub active
    c = rng.uniform(1.5, 4)
    ub = rng.uniform(0, 1)
    check("G-quadprog-lambda",
          f"[x,f,e,o,l]=quadprog(2,{num(-2 * c)},[],[],[],[],0,{num(ub)});"
          " y=[x;l.upper];", np.array([ub, 2 * (c - ub)]), tol=1e-6)
check("G-quadprog-sparse-H",
      "[x,f]=quadprog(sparse([2 0;0 2]),[-4;-4],[],[],[],[],[0;0],[1;1]);"
      " y=[x(1);f];", np.array([1.0, -6.0]), tol=1e-7)

# ---- 6. intlinprog (brute force) ---------------------------------------------
for _ in range(250):
    n = int(rng.integers(1, 4))
    f = rng.integers(-5, 6, n).astype(float)
    lb = rng.integers(-3, 1, n).astype(float)
    ub = lb + rng.integers(1, 6, n)
    m = int(rng.integers(0, 4))
    A = rng.integers(-3, 4, (m, n)).astype(float) if m else np.zeros((0, n))
    b = rng.integers(-2, 8, m).astype(float) if m else np.zeros(0)
    best = None
    for xs in itertools.product(*[range(int(lb[i]), int(ub[i]) + 1)
                                   for i in range(n)]):
        x = np.array(xs, dtype=float)
        if m and np.any(A @ x > b + 1e-9):
            continue
        v = f @ x
        if best is None or v < best:
            best = v
    a_src = mat(A) if m else "[]"
    b_src = col(b) if m else "[]"
    intcon = vec(np.arange(1, n + 1))
    if best is None:
        check("G-intlinprog",
              f"[x,fv,e]=intlinprog({col(f)},{intcon},{a_src},{b_src},"
              f"[],[],{col(lb)},{col(ub)}); y=e;", np.array([[-2.0]]))
    else:
        check("G-intlinprog",
              f"[x,fv,e]=intlinprog({col(f)},{intcon},{a_src},{b_src},"
              f"[],[],{col(lb)},{col(ub)}); y=[fv;e];",
              np.array([best, 1.0]), tol=1e-7)
for _ in range(50):  # partial intcon: one integer, one continuous
    f1, f2 = rng.uniform(-3, 3, 2)
    ub1, ub2 = rng.uniform(0.5, 3, 2)
    xs1 = int(np.floor(ub1)) if f1 < 0 else 0
    xs2 = ub2 if f2 < 0 else 0.0
    check("G-intlinprog-partial",
          f"[x,fv,e]=intlinprog({col([f1, f2])},1,[],[],[],[],[0;0],"
          f"{col([ub1, ub2])}); y=[x;fv;e];",
          np.array([xs1, xs2, f1 * xs1 + f2 * xs2, 1.0]), tol=1e-7)
for _ in range(30):  # empty lb: integer x <= -c, min x unbounded -> -3;
    # min -x optimum at x=-ceil(c)
    c = rng.uniform(0.5, 4)
    check("D03",
          f"[x,f,e]=intlinprog([1],1,[1],[{num(-c)}],[],[],[],[]); y=e;",
          np.array([[-3.0]]))
    check("D03",
          f"[x,f,e]=intlinprog([-1],1,[1],[{num(-c)}],[],[],[],[]);"
          " y=[x;f;e];", np.array([-np.ceil(c), np.ceil(c), 1.0]), tol=1e-7)
check("G-intlinprog-no-integer",
      "[x,f,e]=intlinprog([1],1,[],[],[],[],0.5,0.6); y=e;",
      np.array([[-2.0]]))

# ---- 7. least squares ---------------------------------------------------------
for _ in range(200):  # lsqnonlin linear residual vs lstsq
    n = int(rng.integers(1, 5))
    m = n + int(rng.integers(0, 5))
    A = rng.normal(size=(m, n))
    d = rng.normal(size=m)
    xs, *_ = np.linalg.lstsq(A, d, rcond=None)
    res = A @ xs - d
    fun = f"@(x){mat(A)}*x-{col(d)}"
    check("G-lsqnonlin",
          f"[x,r,res,e]=lsqnonlin({fun},{col(np.zeros(n))}); y=[x;r;(e>0)];",
          np.r_[xs, res @ res, 1.0], tol=1e-6)
for _ in range(100):  # bounded lsqnonlin vs scipy least_squares
    n = int(rng.integers(1, 5))
    m = n + int(rng.integers(0, 4))
    A = rng.normal(size=(m, n))
    d = rng.normal(size=m)
    lb = rng.uniform(-2, 0, n)
    ub = lb + rng.uniform(0.5, 3, n)
    r = so.least_squares(lambda x: A @ x - d, np.clip(np.zeros(n), lb, ub),
                         bounds=(lb, ub), xtol=1e-14, ftol=1e-14, gtol=1e-14)
    fun = f"@(x){mat(A)}*x-{col(d)}"
    check("G-lsqnonlin-bounds",
          f"[x,r,res,e]=lsqnonlin({fun},{col(np.clip(np.zeros(n), lb, ub))},"
          f"{col(lb)},{col(ub)}); y=[r;(e>0)];",
          np.array([np.sum(r.fun ** 2), 1.0]), tol=1e-6)
for _ in range(50):  # lsqnonlin jacobian output
    a1, a2 = rng.uniform(0.5, 3, 2)
    c = rng.uniform(-3, 3)
    check("G-lsqnonlin-jac",
          f"[x,r,res,e,o,l,j]=lsqnonlin(@(x)[{num(a1)}*(x-{num(c)});"
          f"{num(a2)}*(x-{num(c)})],0); y=[x;j(1);j(2)];",
          np.array([c, a1, a2]), tol=1e-5)
for _ in range(250):  # lsqlin box vs lsq_linear
    n = int(rng.integers(1, 6))
    m = n + int(rng.integers(0, 5))
    C = rng.normal(size=(m, n))
    d = rng.normal(size=m)
    lb = rng.uniform(-2, 0, n)
    ub = lb + rng.uniform(0.5, 4, n)
    r = so.lsq_linear(C, d, bounds=(lb, ub), tol=1e-14)
    check("G-lsqlin",
          f"[x,r,res,e]=lsqlin({mat(C)},{col(d)},[],[],[],[],"
          f"{col(lb)},{col(ub)}); y=[r;e];",
          np.array([np.sum((C @ r.x - d) ** 2), 1.0]), tol=1e-6)
for _ in range(100):  # lsqlin with A vs SLSQP
    n = int(rng.integers(2, 5))
    m = n + 2
    C = rng.normal(size=(m, n))
    d = rng.normal(size=m)
    A = rng.normal(size=(n, n))
    xf = rng.uniform(-1, 1, n)
    b = A @ xf + rng.uniform(0, 2, n)
    r = so.minimize(lambda x: 0.5 * np.sum((C @ x - d) ** 2), xf,
                    jac=lambda x: C.T @ (C @ x - d),
                    constraints=[{"type": "ineq",
                                  "fun": lambda x: b - A @ x,
                                  "jac": lambda x: -A}],
                    method="SLSQP", options={"ftol": 1e-14, "maxiter": 500})
    check("G-lsqlin-A",
          f"[x,r,res,e]=lsqlin({mat(C)},{col(d)},{mat(A)},{col(b)},"
          "[],[],[],[]); y=[r;e];", np.array([2 * r.fun, 1.0]), tol=1e-5)
for _ in range(30):  # lsqlin lambda.upper (objective 1/2||Cx-d||^2)
    d1, d2 = rng.uniform(1.5, 4, 2)
    ub = rng.uniform(0, 1)
    lam = (d1 + d2) - 2 * ub
    check("G-lsqlin-lambda",
          f"[x,r,res,e,o,l]=lsqlin([1;1],{col([d1, d2])},[],[],[],[],0,"
          f"{num(ub)}); y=[x;l.upper];", np.array([ub, lam]), tol=1e-6)
for _ in range(200):  # lsqnonneg vs nnls
    n = int(rng.integers(1, 6))
    m = n + int(rng.integers(0, 5))
    C = rng.normal(size=(m, n))
    d = rng.normal(size=m)
    xs, rnorm = so.nnls(C, d)
    check("G-lsqnonneg",
          f"[x,r,res,e]=lsqnonneg({mat(C)},{col(d)}); y=[x;r;e];",
          np.r_[xs, rnorm ** 2, 1.0], tol=1e-6)
for _ in range(150):  # lsqcurvefit linear-in-parameters
    t = np.sort(rng.uniform(0, 3, 8))
    p_true = rng.uniform(-3, 3, 2)
    ydata = p_true[0] * t + p_true[1] + rng.normal(scale=0.01, size=8)
    A = np.c_[t, np.ones(8)]
    xs, *_ = np.linalg.lstsq(A, ydata, rcond=None)
    res = A @ xs - ydata
    check("G-lsqcurvefit",
          f"[x,r,res,e]=lsqcurvefit(@(p,t)p(1)*t+p(2),[0;0],{col(t)},"
          f"{col(ydata)}); y=[x;r;(e>0)];",
          np.r_[xs, res @ res, 1.0], tol=1e-5)
for _ in range(50):  # lsqcurvefit exponential fit vs scipy curve_fit resnorm
    t = np.linspace(0, 2, 10)
    a, k = rng.uniform(0.5, 3), rng.uniform(0.3, 2)
    ydata = a * np.exp(-k * t) + rng.normal(scale=0.005, size=10)
    r = so.least_squares(lambda p: p[0] * np.exp(-p[1] * t) - ydata,
                         [1.0, 1.0], xtol=1e-14, ftol=1e-14)
    check("G-lsqcurvefit-exp",
          f"[x,r,res,e]=lsqcurvefit(@(p,t)p(1)*exp(-p(2)*t),[1;1],{col(t)},"
          f"{col(ydata)}); y=[r;(e>0)];",
          np.array([np.sum(r.fun ** 2), 1.0]), tol=1e-6)

# ---- 8. fsolve / fzero ---------------------------------------------------------
for _ in range(200):
    n = int(rng.integers(1, 6))
    A = rng.normal(size=(n, n)) + n * np.eye(n)
    xs = rng.uniform(-3, 3, n)
    b = A @ xs
    check("D17",
          f"[x,f,e]=fsolve(@(x){mat(A)}*x-{col(b)},{col(np.zeros(n))});"
          " y=[x;e];", np.r_[xs, 1.0], tol=1e-5)
for _ in range(100):  # nonlinear system, known root
    a, bb = rng.uniform(-2, 2, 2)
    # x^2+y^2 = a^2+b^2 ; x-y = a-b  (root a,b; start near it)
    src = (f"[x,f,e]=fsolve(@(x)[x(1)^2+x(2)^2-{num(a * a + bb * bb)};"
           f"x(1)-x(2)-{num(a - bb)}],{col([a + 0.3, bb - 0.2])}); y=[x;e];")
    check("G-fsolve-nonlin", src, np.array([a, bb, 1.0]), tol=1e-5)
for _ in range(30):  # fsolve jacobian
    a11, a12, a21, a22 = rng.uniform(-2, 2, 4)
    check("G-fsolve-jac",
          f"[x,f,e,o,j]=fsolve(@(x)[{num(a11)}*x(1)+{num(a12)}*x(2)-1;"
          f"{num(a21)}*x(1)+{num(a22)}*x(2)-2],[0;0]);"
          " y=[j(1,1);j(1,2);j(2,1);j(2,2)];",
          np.array([a11, a12, a21, a22]), tol=1e-5)
for _ in range(300):  # fzero bracket + guess, shifted transcendentals
    c = rng.uniform(-3, 3)
    kind = int(rng.integers(0, 3))
    if kind == 0:
        fun, root = f"@(x)exp(x-{num(c)})-1", c
    elif kind == 1:
        fun, root = f"@(x)(x-{num(c)})^3+(x-{num(c)})", c
    else:
        fun, root = f"@(x)cos(x-{num(c)})", c + np.pi / 2
    if rng.random() < 0.5:
        src = f"[x,f,e]=fzero({fun},[{num(root - 1)} {num(root + 1)}]); y=[x;e];"
    else:
        src = f"[x,f,e]=fzero({fun},{num(root + 0.7)}); y=[x;e];"
    check("G-fzero", src, np.array([root, 1.0]), tol=1e-8)
check_err("G-fzero-err", "[x,f]=fzero(@(x)x-2,[3 5]); y=x;")

# ---- 9. global / direct-search solvers -----------------------------------------
for _ in range(40):
    c = rng.uniform(0.5, 4.5)
    check("G-ga", f"[x,f,e]=ga(@(x)(x-{num(c)})^2,1,[],[],[],[],0,5); y=[x;e];",
          np.array([c, 1.0]), tol=0.02)
for _ in range(20):  # documented ga options position (10th argument)
    c = rng.uniform(0.5, 4.5)
    check("D06",
          f"[x,f,e]=ga(@(x)(x-{num(c)})^2,1,[],[],[],[],0,5,[],"
          "optimoptions('ga','MaxGenerations',30)); y=[x;e];",
          np.array([c, 1.0]), tol=0.05)
for _ in range(40):
    c = rng.uniform(0.5, 4.5)
    check("G-pso",
          f"[x,f,e]=particleswarm(@(x)(x-{num(c)})^2,1,0,5); y=[x;e];",
          np.array([c, 1.0]), tol=0.02)
for _ in range(30):
    c = rng.uniform(0.5, 4.5)
    check("G-simulanneal",
          f"[x,f,e]=simulannealbnd(@(x)(x-{num(c)})^2,0,0,5); y=[x;e];",
          np.array([c, 1.0]), tol=0.02)
for _ in range(20):  # optimoptions object passed to simulannealbnd
    c = rng.uniform(0.5, 4.5)
    check("D07",
          f"[x,f,e]=simulannealbnd(@(x)(x-{num(c)})^2,0,0,5,"
          "optimoptions('simulannealbnd','MaxIterations',200)); y=[x;e];",
          np.array([c, 1.0]), tol=0.05)
for _ in range(40):
    c = rng.uniform(0.5, 4.5)
    check("G-patternsearch",
          f"[x,f,e]=patternsearch(@(x)(x-{num(c)})^2,0,[],[],[],[],0,5);"
          " y=[x;e];", np.array([c, 1.0]), tol=0.02)
for _ in range(20):  # optimoptions object passed to patternsearch
    c = rng.uniform(0.5, 4.5)
    check("D08",
          f"[x,f,e]=patternsearch(@(x)(x-{num(c)})^2,0,[],[],[],[],0,5,[],"
          "optimoptions('patternsearch','MaxIterations',100)); y=[x;e];",
          np.array([c, 1.0]), tol=0.05)
for _ in range(30):
    c = rng.uniform(0.5, 4.5)
    check("G-surrogateopt",
          f"[x,f,e]=surrogateopt(@(x)(x-{num(c)})^2,0,5); y=[x;e];",
          np.array([c, 1.0]), tol=0.02)
for _ in range(10):  # paretosearch front of [(x-1)^2;(x+1)^2]
    check("G-pareto",
          "[x,f,e,o]=paretosearch(@(x)[(x-1)^2;(x+1)^2],1,[],[],[],[],"
          "-2,2); y=[(size(f,1)>0) e];", np.array([[1.0, 1.0]]))
for _ in range(10):  # gamultiobj documented form: options is 9th argument
    # (gamultiobj has no nonlcon argument in MATLAB)
    check("D09",
          "[x,f,e,o]=gamultiobj(@(x)[(x-1)^2;(x+1)^2],1,[],[],[],[],-2,2,"
          "optimoptions('gamultiobj','MaxGenerations',20));"
          " y=[(size(f,1)>0) o.generations];", np.array([[1.0, 20.0]]))
for _ in range(10):  # bayesopt result object fields
    c = rng.uniform(1, 4)
    check("G-bayesopt",
          f"r=bayesopt(@(t)(t.x-{num(c)})^2,optimizableVariable('x',[0 5]),"
          "'MaxObjectiveEvaluations',8,'Verbose',0);"
          " y=[r.NumObjectiveEvaluations (r.MinObjective<0.5)];",
          np.array([[8.0, 1.0]]))

# ---- 10. fminimax / fgoalattain / fseminf / coneprog ----------------------------
for _ in range(60):  # min max(x-c, c-x) over box: x=clip(c), maxfval=|x-c|
    c = rng.uniform(-3, 3)
    lb, ub = sorted(rng.uniform(-3, 3, 2))
    xs = min(max(c, lb), ub)
    check("G-fminimax",
          f"[x,f,m,e]=fminimax(@(x)[x-{num(c)};{num(c)}-x],{num(xs)},"
          f"[],[],[],[],{num(lb)},{num(ub)}); y=[x;m;e];",
          np.array([xs, abs(xs - c), 1.0]), tol=1e-5)
for _ in range(40):  # attainfactor = -goal at x=c
    c = rng.uniform(0.5, 4.5)
    g = rng.uniform(0, 1)
    check("G-fgoalattain",
          f"[x,f,att,e]=fgoalattain(@(x)[x-{num(c)};{num(c)}-x],0,"
          f"[{num(g)};{num(g)}],[1;1],[],[],[],[],0,5); y=[x;att;e];",
          np.array([c, -g, 1.0]), tol=1e-5)
for _ in range(10):  # fseminf seminfcon returns [c,ceq,K1] for ntheta=1
    c = rng.uniform(0.5, 4.5)
    check("D10",
          f"[x,f,e]=fseminf(@(x)(x-{num(c)})^2,0,1,"
          "@(x,K)deal(x-1,[],[])); y=[x;e];",
          np.array([1.0, 1.0]), tol=1e-4)
for _ in range(60):  # coneprog documented 9-argument form, LP special case
    n = int(rng.integers(1, 4))
    f = rng.normal(size=n)
    lb = rng.uniform(-2, 0, n)
    ub = lb + rng.uniform(0.5, 4, n)
    r = so.linprog(f, bounds=list(zip(lb, ub)), method="highs")
    check("D11",
          f"[x,fv,e]=coneprog({col(f)},[],[],[],[],[],[],"
          f"{col(lb)},{col(ub)}); y=[fv;e];",
          np.array([r.fun, 1.0]), tol=1e-7)

# ---- 11. inconsistent bounds: documented x=x0/[], fval=[], exitflag -2 ---------
INCONSISTENT = [
    ("linprog", "[x,f,e]=linprog([1],[],[],[],[],1,0); y=e;"),
    ("quadprog", "[x,f,e]=quadprog(2,0,[],[],[],[],1,0); y=e;"),
    ("intlinprog", "[x,f,e]=intlinprog([1],1,[],[],[],[],2,1); y=e;"),
    ("fmincon", "[x,f,e]=fmincon(@(x)x^2,0.5,[],[],[],[],1,0); y=e;"),
    ("lsqnonlin", "[x,r,res,e]=lsqnonlin(@(x)x-2,0.5,1,0); y=e;"),
    ("lsqlin", "[x,r,res,e]=lsqlin(1,2,[],[],[],[],1,0); y=e;"),
    ("lsqcurvefit",
     "[x,r,res,e]=lsqcurvefit(@(p,t)p*t,1,[1;2],[2;4],1,0); y=e;"),
]
for _name, src in INCONSISTENT:
    for _ in range(5):
        check("D12", src, np.array([[-2.0]]))

# ---- 12. options ----------------------------------------------------------------
check("G-optimoptions-defaults", "o=optimoptions('fminbnd'); y=o.TolX;",
      np.array([[1e-4]]))
check("G-optimoptions-defaults",
      "o=optimoptions('fminsearch'); y=[o.TolX o.TolFun];",
      np.array([[1e-4, 1e-4]]))
check("G-optimset-forms",
      "o=optimset('TolX',1e-8); o2=optimset(o,'TolFun',1e-9);"
      " y=[o2.TolX o2.TolFun];", np.array([[1e-8, 1e-9]]))
check("G-optimget-default", "y=optimget(optimset('TolX',1e-8),'MaxIter',999);",
      np.array([[999.0]]))
for _ in range(10):  # optimset() with no arguments returns all-empty struct
    check("D13", "o=optimset; y=isempty(o.TolX);",
          np.array([[1.0]]))
check_err("G-options-err", "o=optimoptions('fminunc','BogusOption',1); y=1;")
check_err("G-options-err", "o=optimset('BogusOption',1); y=1;")
check_err("G-options-err", "o=optimoptions('bogussolver'); y=1;")
check_err("G-options-err", "o=optimoptions('fminunc','Algorithm','bogus'); y=1;")
for _ in range(10):  # fminbnd has no Algorithm option in MATLAB
    check_err("D14",
              "o=optimoptions('fminbnd','Algorithm','sqp'); y=1;")
DOCUMENTED_OPTIONS = [
    ("ga", "UseVectorized", "true"), ("ga", "EliteCount", "2"),
    ("ga", "CrossoverFraction", "0.8"),
    ("ga", "MutationFcn", "@mutationgaussian"),
    ("ga", "PopulationSize", "20"), ("ga", "MaxGenerations", "10"),
    ("intlinprog", "IntegerTolerance", "1e-6"),
    ("intlinprog", "AbsoluteGapTolerance", "0"),
    ("intlinprog", "RelativeGapTolerance", "1e-4"),
    ("intlinprog", "CutGeneration", "'basic'"),
    ("intlinprog", "Heuristics", "'basic'"),
    ("intlinprog", "LPPreprocess", "'basic'"),
    ("intlinprog", "RootLPAlgorithm", "'primal-simplex'"),
    ("intlinprog", "BranchRule", "'maxpscost'"),
    ("intlinprog", "NodeSelection", "'simplebestproj'"),
    ("intlinprog", "ConstraintTolerance", "1e-9"),
    ("intlinprog", "MaxNodes", "100"), ("intlinprog", "MaxTime", "10"),
    ("fmincon", "HessianApproximation", "'bfgs'"),
    ("fminunc", "HessianApproximation", "'bfgs'"),
    ("particleswarm", "UseVectorized", "true"),
    ("particleswarm", "InertiaRange", "[0.1 1.1]"),
    ("particleswarm", "SwarmSize", "10"),
    ("patternsearch", "UseVectorized", "true"),
    ("patternsearch", "PollMethod", "'GPSPositiveBasis2N'"),
    ("patternsearch", "MeshTolerance", "1e-8"),
    ("simulannealbnd", "InitialTemperature", "100"),
    ("simulannealbnd", "ReannealInterval", "100"),
    ("simulannealbnd", "FunctionTolerance", "1e-9"),
    ("linprog", "Algorithm", "'dual-simplex'"),
    ("quadprog", "Algorithm", "'interior-point-convex'"),
    ("fmincon", "Algorithm", "'interior-point'"),
    ("lsqnonlin", "Algorithm", "'trust-region-reflective'"),
    ("fsolve", "Algorithm", "'trust-region-dogleg'"),
    ("surrogateopt", "MaxFunctionEvaluations", "20"),
    ("gamultiobj", "ParetoFraction", "0.35"),
    ("paretosearch", "ParetoSetSize", "20"),
    ("coneprog", "ConstraintTolerance", "1e-9"),
]
for solver, name, value in DOCUMENTED_OPTIONS:
    check("D15",
          f"o=optimoptions('{solver}','{name}',{value}); y=1;",
          np.array([[1.0]]))
# options actually taking effect
for _ in range(30):
    c = rng.uniform(-3, 3)
    check("G-options-effect",
          f"[x,f,e]=fminbnd(@(x)(x-{num(c)})^2,-5,5,"
          "optimset('TolX',1e-10)); y=x;", np.array([[c]]), tol=1e-7)
for _ in range(20):  # MaxIter=1 exitflag 0
    check("G-maxiter-exitflag",
          "[x,f,e]=fminsearch(@(x)(x-2)^2,0,optimset('MaxFunEvals',5)); y=e;",
          np.array([[0.0]]))
    check("G-maxiter-exitflag",
          "[x,f,e]=fminbnd(@(x)(x-2)^2,0,5,optimset('MaxIter',2)); y=e;",
          np.array([[0.0]]))

# ---- 13. problem struct form ------------------------------------------------------
check("G-problem-struct",
      "p=struct('objective',@(x)(x-2)^2,'x0',0,'solver','fminunc',"
      "'options',optimoptions('fminunc')); [x,f]=fminunc(p); y=[x;f];",
      np.array([2.0, 0.0]), tol=1e-6)
check("G-problem-struct",
      "p=struct('f',[-1],'Aineq',[],'bineq',[],'Aeq',[],'beq',[],'lb',0,"
      "'ub',1,'solver','linprog','options',optimoptions('linprog'));"
      " [x,f]=linprog(p); y=[x;f];", np.array([1.0, -1.0]), tol=1e-7)

# ---- 14. missing documented functions ----------------------------------------------
MISSING = ["multistart", "globalsearch", "optimvar", "optimproblem",
           "CustomStartPointSet", "RandomStartPointSet"]
for name in MISSING:
    env = run_env(f"y=exist('{name}');")
    record("D16", f"exist('{name}') nonzero",
           np.array([[1.0 if float(np.asarray(env["y"]).ravel()[0]) else 0.0]]),
           np.array([[1.0]]))
PRESENT = ["fminunc", "fminsearch", "fmincon", "lsqnonlin", "lsqlin",
           "quadprog", "linprog", "intlinprog", "fsolve", "fzero", "ga",
           "particleswarm", "optimoptions", "optimset", "optimget",
           "fminbnd", "fminimax", "fseminf", "fgoalattain", "lsqcurvefit",
           "simulannealbnd", "patternsearch", "gamultiobj", "paretosearch",
           "surrogateopt", "bayesopt", "coneprog", "lsqnonneg",
           "createOptimProblem", "optimizableVariable"]
for name in PRESENT:
    env = run_env(f"y=exist('{name}');")
    record("G-present", f"exist('{name}') nonzero",
           np.array([[1.0 if float(np.asarray(env["y"]).ravel()[0]) else 0.0]]),
           np.array([[1.0]]))

# ---- summary ---------------------------------------------------------------------
if __name__ == "__main__":
    counts = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)} classes={len(counts)}")
    for cls, cnt in sorted(counts.items()):
        print(f"  {cls}: {cnt}")
    shown = Counter()
    for cls, repro, got, want in MISMATCHES:
        if shown[cls] < 3:
            print(f"[{cls}] {repro[:130]}\n    got={got}\n    want={want}")
            shown[cls] += 1
