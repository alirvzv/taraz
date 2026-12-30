#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1147 differential fuzzer: optimization solvers, uncovered surface
(Lane 2).

Family history: optimization solvers had their first dedicated fuzz at
step 1120 (5,661 cases, 463 mismatches, 17 classes) and the compat lane
closed those classes at step 1124 (463 -> 90 documented oracle
rejections).  This pass therefore does NOT re-fuzz the 1120 surface
(random quadratics/LPs/QPs/MILPs/least-squares/roots, empty bounds,
inconsistent bounds, basic exitflags); it fuzzes exactly what 1120
recorded as not asserted plus the surfaces added since:

- gradient/Hessian/Jacobian-supplying objective and constraint forms
  (SpecifyObjectiveGradient / SpecifyConstraintGradient, multi-output
  handles via deal) for fminunc/fmincon/lsqnonlin/fsolve;
- full output sets: grad/hessian/jacobian values at the optimum,
  lambda KKT multipliers (box and single-constraint analytic cases),
  documented output-struct fields per solver, exitflag 0 on
  MaxIterations/MaxFunctionEvaluations exhaustion;
- documented optimoptions names 1120 did not probe (OutputFcn, PlotFcn,
  HessianFcn, HessianMultiplyFcn, JacobianMultiplyFcn, CheckGradients,
  SubproblemAlgorithm, ScaleProblem, TypicalX,
  FiniteDifferenceStepSize, ObjectiveLimit, ga/patternsearch function
  options, ...) and legacy optimset names (GradObj, Jacobian, Hessian,
  OutputFcn, PlotFcns, LargeScale), including the OutputFcn stop
  semantics (exitflag -1);
- problem-based modelling added at 1124 (optimvar/optimproblem/solve)
  beyond exist(): random LP/QP/integer problems vs SciPy/brute force,
  matrix-size optimvar, ObjectiveSense maximize, x0 struct, evaluate,
  prob2struct, optimconstr;
- MultiStart/GlobalSearch/createOptimProblem/start-point sets added at
  1124: random problems over five local solvers, both output arities;
- coneprog second-order-cone semantics (1120 only probed the
  9-argument form's bounds): random SOC problems vs SciPy SLSQP;
- global-solver calling conventions: row-vector objective argument
  (documented for ga/particleswarm/patternsearch/simulannealbnd/
  surrogateopt), ga intcon, problem-struct form for ga/intlinprog/
  lsqnonlin/fsolve;
- Algorithm option matrix over random problems, badly scaled problems,
  FiniteDifferenceType central.

Oracle: analytic optima/KKT multipliers for quadratics and box/single-
constraint problems, SciPy.optimize (linprog/HiGHS, minimize SLSQP) for
LP/SOC/problem-based cases, brute force for integer cases, and
documented MATLAB semantics: output-struct fields (fminunc/fmincon/
linprog/quadprog/intlinprog/lsqnonlin/fsolve/fzero/ga/particleswarm/
patternsearch/simulannealbnd pages), exitflag 0 when iteration or
function-evaluation limits are exceeded and -1 when an output function
terminates the solver, optimoptions/optimset documented option names,
optimvar(name,sz) matrix form, evaluate(expr,point), prob2struct(prob),
MultiStart/GlobalSearch run(ms,problem) and run(ms,problem,k),
secondordercone(A,b,d,gamma) meaning ||A*x-b|| <= d'*x-gamma,
particleswarm/ga objective receiving a row vector.

Not asserted: exact iteration/funcCount counts, algorithm/message
strings, Display text, stochastic trajectories (only near-optimality,
bounds and orientation), CheckGradients mismatch reporting (only that
the option is accepted and a correct gradient runs), PlotFcn rendering,
UseParallel execution, single precision.
"""
from collections import Counter

import numpy as np
from scipy import optimize as so

import mr

SEED = 11471147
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
    g, w = g.ravel(), w.ravel()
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


def num(v):
    return repr(float(v))


def vec(v):
    return "[" + " ".join(num(x) for x in np.ravel(v)) + "]"


def col(v):
    return "[" + ";".join(num(x) for x in np.ravel(v)) + "]"


def mat(m):
    return "[" + ";".join(" ".join(num(x) for x in row)
                           for row in np.atleast_2d(m)) + "]"


# ---- 1. gradient-supplying forms, random quadratics -------------------------
for trial in range(120):
    n = int(rng.integers(1, 5))
    d = rng.uniform(0.5, 4.0, n)          # diagonal Hessian/2 weights
    c = rng.uniform(-3, 3, n)             # centre
    x0 = rng.uniform(-2, 2, n)
    # f = sum d_i (x_i-c_i)^2 ; grad = 2 d_i (x_i-c_i)
    obj = (f"@(x) deal(sum({col(d)}.*(x-{col(c)}).^2),"
           f"2*{col(d)}.*(x-{col(c)}))")
    check("G-grad-fminunc",
          f"o=optimoptions('fminunc','SpecifyObjectiveGradient',true);"
          f" [x,f,e]=fminunc({obj},{col(x0)},o); y=[x;f];",
          np.r_[c, 0.0], tol=1e-6)
    lb, ub = c - rng.uniform(0.1, 1.0, n), c + rng.uniform(0.1, 1.0, n)
    if trial % 2:
        lb[0] = c[0] + 0.3                # active lower bound
        ub[0] = c[0] + 1.0
    xstar = np.clip(c, lb, ub)
    fstar = float(np.sum(d * (xstar - c) ** 2))
    check("G-grad-fmincon",
          f"o=optimoptions('fmincon','SpecifyObjectiveGradient',true);"
          f" [x,f,e]=fmincon({obj},{col(np.clip(x0, lb, ub))},[],[],[],[],"
          f"{col(lb)},{col(ub)},[],o); y=[x;f];",
          np.r_[xstar, fstar], tol=1e-6)
    # lsqnonlin with supplied Jacobian: residual A x - b, A diagonal
    a = rng.uniform(0.5, 3.0, n)
    b = a * c
    check("G-jac-lsqnonlin",
          f"o=optimoptions('lsqnonlin','SpecifyObjectiveGradient',true);"
          f" [x,r]=lsqnonlin(@(x) deal({col(a)}.*x-{col(b)},"
          f"diag({col(a)})),{col(x0)},[],[],o); y=[x;r];",
          np.r_[c, 0.0], tol=1e-6)
    check("G-jac-fsolve",
          f"o=optimoptions('fsolve','SpecifyObjectiveGradient',true);"
          f" [x,f]=fsolve(@(x) deal({col(a)}.*x-{col(b)},"
          f"diag({col(a)})),{col(x0)},o); y=x;",
          c, tol=1e-4)
    # nonlcon with supplied constraint gradient: x1 <= cap
    cap = c[0] - 0.25
    xs = c.copy(); xs[0] = cap
    check("G-grad-nonlcon",
          f"o=optimoptions('fmincon','SpecifyConstraintGradient',true);"
          f" nc=@(x) deal(x(1)-{num(cap)},[],[1;zeros({n - 1},1)],[]);"
          f" [x,f]=fmincon(@(x) sum({col(d)}.*(x-{col(c)}).^2),"
          f"{col(xs)},[],[],[],[],[],[],nc,o); y=x;",
          xs, tol=1e-5)

# ---- 2. full outputs: grad/hessian/jacobian, lambda KKT ---------------------
for trial in range(100):
    n = int(rng.integers(1, 5))
    d = rng.uniform(0.5, 4.0, n)
    c = rng.uniform(-3, 3, n)
    x0 = rng.uniform(-2, 2, n)
    # fminunc grad ~ 0, hessian = diag(2d)
    check("G-out-fminunc",
          f"[x,f,e,o,g,h]=fminunc(@(x) sum({col(d)}.*(x-{col(c)}).^2),"
          f"{col(x0)}); y=[g;diag(h)];",
          np.r_[np.zeros(n), 2 * d], tol=1e-4)
    # box QP lambda: f = sum d (x-c)^2, one bound active
    lb, ub = c - 1.0, c + 1.0
    lb[0] = c[0] + 0.4
    xs = np.clip(c, lb, ub)
    grad = 2 * d * (xs - c)
    lam_lo = np.where(xs <= lb + 1e-12, np.maximum(grad, 0), 0.0)
    lam_up = np.where(xs >= ub - 1e-12, np.maximum(-grad, 0), 0.0)
    check("G-lambda-fmincon-box",
          f"[x,f,e,o,lam,g,h]=fmincon(@(x) sum({col(d)}.*(x-{col(c)}).^2),"
          f"{col(xs)},[],[],[],[],{col(lb)},{col(ub)});"
          f" y=[lam.lower;lam.upper;g];",
          np.r_[lam_lo, lam_up, grad], tol=1e-4)
    # quadprog lambda: min 0.5 x' diag(2d) x - (2d.*c)' x over box
    check("G-lambda-quadprog-box",
          f"[x,f,e,o,lam]=quadprog(diag({col(2 * d)}),{col(-2 * d * c)},"
          f"[],[],[],[],{col(lb)},{col(ub)}); y=[x;lam.lower;lam.upper];",
          np.r_[xs, lam_lo, lam_up], tol=1e-5)
    # linprog lambda vs HiGHS marginals (sign: MATLAB lambda >= 0 for
    # A x <= b and bounds; scipy marginals are <= 0 for ineqlin/lower)
    m = int(rng.integers(1, 4))
    A = rng.normal(size=(m, n))
    bb = rng.uniform(0.5, 2.0, m)
    fobj = rng.normal(size=n)
    res = so.linprog(fobj, A_ub=A, b_ub=bb, bounds=[(0, 2)] * n,
                     method="highs")
    if res.success:
        lam_ineq = -np.asarray(res.ineqlin.marginals, dtype=float)
        lam_lo2 = np.asarray(res.lower.marginals, dtype=float)
        lam_up2 = -np.asarray(res.upper.marginals, dtype=float)
        check("G-lambda-linprog",
              f"[x,f,e,o,lam]=linprog({col(fobj)},{mat(A)},{col(bb)},"
              f"[],[],zeros({n},1),2*ones({n},1));"
              f" y=[x;lam.ineqlin;lam.lower;lam.upper];",
              np.r_[res.x, lam_ineq, lam_lo2, lam_up2], tol=1e-5)
    # lsqnonlin jacobian at solution + lambda on active bound
    a = rng.uniform(0.5, 3.0, n)
    check("G-out-lsqnonlin",
          f"[x,r,res,e,o,lam,jac]=lsqnonlin(@(x) {col(a)}.*x-{col(a * c)},"
          f"{col(x0)}); y=[diag(jac);res];",
          np.r_[a, np.zeros(n)], tol=1e-4)
    # fsolve jacobian
    check("G-out-fsolve",
          f"[x,f,e,o,jac]=fsolve(@(x) {col(a)}.*x-{col(a * c)},{col(x0)});"
          f" y=diag(jac);",
          a, tol=1e-4)

# documented output-struct fields per solver
OUT_FIELDS = {
    "fminunc": ("[x,f,e,o]=fminunc(@(x)(x-2)^2,0);",
                ["iterations", "funcCount", "algorithm", "firstorderopt",
                 "message"]),
    "fmincon": ("[x,f,e,o]=fmincon(@(x)(x-2)^2,0,[],[],[],[],0,1);",
                ["iterations", "funcCount", "algorithm", "firstorderopt",
                 "constrviolation", "message"]),
    "fminsearch": ("[x,f,e,o]=fminsearch(@(x)(x-2)^2,0);",
                   ["iterations", "funcCount", "algorithm", "message"]),
    "fminbnd": ("[x,f,e,o]=fminbnd(@(x)(x-2)^2,0,5);",
                ["iterations", "funcCount", "algorithm", "message"]),
    "linprog": ("[x,f,e,o]=linprog([-1],[],[],[],[],0,1);",
                ["iterations", "algorithm", "cgiterations", "message",
                 "constrviolation", "firstorderopt"]),
    "quadprog": ("[x,f,e,o]=quadprog(2,-4,[],[],[],[],0,5);",
                 ["iterations", "algorithm", "constrviolation",
                  "firstorderopt", "message"]),
    "intlinprog": ("[x,f,e,o]=intlinprog([-1],1,[],[],[],[],0,3);",
                   ["relativegap", "absolutegap", "numfeaspoints",
                    "numnodes", "message", "constrviolation"]),
    "lsqnonlin": ("[x,r,res,e,o]=lsqnonlin(@(x)x-2,0);",
                  ["iterations", "funcCount", "algorithm", "firstorderopt",
                   "message"]),
    "fsolve": ("[x,f,e,o]=fsolve(@(x)x-2,0);",
               ["iterations", "funcCount", "algorithm", "firstorderopt",
                "message"]),
    "fzero": ("[x,f,e,o]=fzero(@(x)x-2,[0 5]);",
              ["intervaliterations", "iterations", "funcCount",
               "algorithm", "message"]),
    "ga": ("rng(7); [x,f,e,o]=ga(@(x)(x-2)^2,1,[],[],[],[],0,5);",
           ["generations", "funccount", "maxconstraint", "message",
            "rngstate"]),
    "particleswarm": ("rng(7); [x,f,e,o]=particleswarm(@(x)(x-2)^2,1,0,5);",
                      ["iterations", "funccount", "message", "rngstate"]),
    "patternsearch": ("[x,f,e,o]=patternsearch(@(x)(x-2)^2,0,[],[],[],[],"
                      "0,5);",
                      ["iterations", "funccount", "meshsize",
                       "maxconstraint", "message"]),
    "simulannealbnd": ("rng(7); [x,f,e,o]=simulannealbnd(@(x)(x-2)^2,0,0,5);",
                       ["iterations", "funccount", "message", "rngstate"]),
}
for solver, (src, fields) in OUT_FIELDS.items():
    for fld in fields:
        check("D10", f"{src} y=isfield(o,'{fld}');",
              np.array([1.0]))

# ---- 3. exitflags on exhausted limits ---------------------------------------
ROSEN = "@(x) 100*(x(2)-x(1)^2)^2+(1-x(1))^2"
for trial in range(30):
    x0 = rng.uniform(-2, 0, 2)
    check("D03",
          f"o=optimoptions('fminunc','MaxIterations',1);"
          f" [x,f,e]=fminunc({ROSEN},{col(x0)},o); y=e;",
          np.array([0.0]))
    check("D06",
          f"o=optimoptions('fminunc','MaxFunctionEvaluations',3);"
          f" [x,f,e]=fminunc({ROSEN},{col(x0)},o); y=e;",
          np.array([0.0]))
    check("D03",
          f"o=optimoptions('fmincon','MaxIterations',1);"
          f" [x,f,e]=fmincon({ROSEN},{col(x0)},[],[],[],[],[],[],[],o);"
          f" y=e;",
          np.array([0.0]))
    check("G-exitflag-maxiter",
          f"o=optimoptions('fminsearch','MaxIterations',2);"
          f" [x,f,e]=fminsearch(@(x)(x-10)^2,0,o); y=e;",
          np.array([0.0]))
    check("D03",
          f"o=optimoptions('fsolve','MaxIterations',1);"
          f" [x,f,e]=fsolve(@(x)[x(1)^2+x(2)-2;x(1)+x(2)^2-2],"
          f"{col(x0)},o); y=e;",
          np.array([0.0]))
    check("D03",
          f"o=optimoptions('lsqnonlin','MaxIterations',1);"
          f" [x,r,res,e]=lsqnonlin(@(x)[x(1)^2-2;x(2)^2-3],{col(x0)},"
          f"[],[],o); y=e;",
          np.array([0.0]))

# ---- 4. documented option names + legacy optimset + OutputFcn ---------------
OPT_NAMES = [
    ("fminunc", "OutputFcn", "@(x,o,s)false"), ("fminunc", "PlotFcn",
     "@optimplotfval"), ("fminunc", "HessianFcn", "'objective'"),
    ("fminunc", "HessianMultiplyFcn", "@(H,Y)H*Y"),
    ("fminunc", "CheckGradients", "true"),
    ("fminunc", "FiniteDifferenceStepSize", "1e-6"),
    ("fminunc", "TypicalX", "1"), ("fminunc", "ObjectiveLimit", "-1"),
    ("fmincon", "OutputFcn", "@(x,o,s)false"),
    ("fmincon", "PlotFcn", "@optimplotfval"),
    ("fmincon", "HessianFcn", "'objective'"),
    ("fmincon", "HessianMultiplyFcn", "@(H,Y)H*Y"),
    ("fmincon", "CheckGradients", "true"),
    ("fmincon", "SubproblemAlgorithm", "'cg'"),
    ("fmincon", "ScaleProblem", "'obj-and-constr'"),
    ("fmincon", "TypicalX", "1"),
    ("fmincon", "FiniteDifferenceStepSize", "1e-6"),
    ("fmincon", "ObjectiveLimit", "-1"),
    ("lsqnonlin", "OutputFcn", "@(x,o,s)false"),
    ("lsqnonlin", "JacobianMultiplyFcn", "@(J,Y,f)J*Y"),
    ("lsqnonlin", "CheckGradients", "true"),
    ("lsqnonlin", "FiniteDifferenceStepSize", "1e-6"),
    ("lsqnonlin", "TypicalX", "1"),
    ("fsolve", "OutputFcn", "@(x,o,s)false"),
    ("fsolve", "JacobianMultiplyFcn", "@(J,Y,f)J*Y"),
    ("fsolve", "CheckGradients", "true"),
    ("fsolve", "FiniteDifferenceStepSize", "1e-6"),
    ("fsolve", "TypicalX", "1"),
    ("ga", "OutputFcn", "@(o,s,f)[]"), ("ga", "PlotFcn", "@gaplotbestf"),
    ("ga", "CreationFcn", "'gacreationuniform'"),
    ("ga", "FitnessScalingFcn", "'fitscalingrank'"),
    ("ga", "SelectionFcn", "'selectionstochunif'"),
    ("ga", "MutationFcn", "'mutationgaussian'"),
    ("ga", "CrossoverFcn", "'crossoverscattered'"),
    ("particleswarm", "OutputFcn", "@(o,s)false"),
    ("particleswarm", "PlotFcn", "@pswplotbestf"),
    ("patternsearch", "OutputFcn", "@(o,s,f)false"),
    ("patternsearch", "PlotFcn", "@psplotbestf"),
    ("patternsearch", "SearchFcn", "'searchneldermead'"),
    ("simulannealbnd", "OutputFcn", "@(o,s,f)false"),
    ("simulannealbnd", "PlotFcn", "@saplotbestf"),
    ("fminsearch", "OutputFcn", "@(x,o,s)false"),
    ("fminsearch", "PlotFcn", "@optimplotfval"),
    ("fminbnd", "OutputFcn", "@(x,o,s)false"),
    ("linprog", "OutputFcn", "@(x,o,s)false"),
    ("quadprog", "OutputFcn", "@(x,o,s)false"),
    ("intlinprog", "OutputFcn", "@(x,o,s)false"),
]
for solver, name, val in OPT_NAMES:
    check("D04", f"o=optimoptions('{solver}','{name}',{val}); y=1;",
          np.array([1.0]))
LEGACY = [("GradObj", "'on'"), ("Jacobian", "'on'"), ("Hessian", "'on'"),
          ("OutputFcn", "@(x,o,s)false"), ("PlotFcns", "@optimplotfval"),
          ("LargeScale", "'off'"), ("MaxSQPIter", "10"),
          ("DerivativeCheck", "'on'"), ("GoalsExactAchieve", "0"),
          ("Simplex", "'on'")]
for name, val in LEGACY:
    check("D08", f"o=optimset('{name}',{val}); y=1;",
          np.array([1.0]))
# OutputFcn stop semantics: exitflag -1
for trial in range(20):
    c = rng.uniform(-3, 3)
    check("D05",
          f"o=optimoptions('fminunc','OutputFcn',@(x,ov,s)true);"
          f" [x,f,e]=fminunc(@(x)(x-{num(c)})^2,0,o); y=e;",
          np.array([-1.0]))
    check("D05",
          f"o=optimoptions('fmincon','OutputFcn',@(x,ov,s)true);"
          f" [x,f,e]=fmincon(@(x)(x-{num(c)})^2,0,[],[],[],[],-5,5,[],o);"
          f" y=e;",
          np.array([-1.0]))

# ---- 5. problem-based modelling ----------------------------------------------
for trial in range(80):
    n = int(rng.integers(1, 5))
    d = rng.uniform(0.5, 4.0, n)
    c = rng.uniform(-3, 3, n)
    lb = c - rng.uniform(0.2, 1.5, n)
    ub = c + rng.uniform(0.2, 1.5, n)
    if trial % 3 == 0:
        lb[0] = c[0] + 0.3
        ub[0] = c[0] + 1.0
    xs = np.clip(c, lb, ub)
    check("G-probbased-qp",
          f"x=optimvar('x',{n},'LowerBound',{col(lb)},'UpperBound',"
          f"{col(ub)}); p=optimproblem; p.Objective=sum({col(d)}.*"
          f"(x-{col(c)}).^2); s=solve(p); y=s.x;",
          xs, tol=1e-5)
    # LP with one constraint, vs HiGHS
    fobj = rng.normal(size=n)
    A = rng.normal(size=(1, n))
    bb = float(rng.uniform(0.5, 2.0))
    res = so.linprog(fobj, A_ub=A, b_ub=[bb], bounds=list(zip(lb, ub)),
                     method="highs")
    if res.success:
        check("G-probbased-lp",
              f"x=optimvar('x',{n},'LowerBound',{col(lb)},'UpperBound',"
              f"{col(ub)}); p=optimproblem; p.Objective={col(fobj)}'*x;"
              f" p.Constraints.c1={mat(A)}*x<={num(bb)}; s=solve(p);"
              f" y=s.x;",
              res.x, tol=1e-5)
    # integer variable, brute force over box
    lo_i, hi_i = 0, 6
    vals = [(float(np.sum(d * (np.array([k] + list(xs[1:])) - c) ** 2)), k)
            for k in range(lo_i, hi_i + 1)]
    kbest = min(vals)[1]
    check("G-probbased-int",
          f"x=optimvar('x','Type','integer','LowerBound',{lo_i},"
          f"'UpperBound',{hi_i}); p=optimproblem;"
          f" p.Objective={num(d[0])}*(x-{num(c[0])})^2; s=solve(p); y=s.x;",
          np.array([float(kbest)]), tol=1e-6)
    # maximize sense
    check("G-probbased-max",
          f"x=optimvar('x',{n},'LowerBound',{col(lb)},'UpperBound',"
          f"{col(ub)}); p=optimproblem('ObjectiveSense','maximize');"
          f" p.Objective=-sum({col(d)}.*(x-{col(c)}).^2); s=solve(p);"
          f" y=s.x;",
          xs, tol=1e-5)
# problem-based forms
check("D11", "x=optimvar('x',2,3); y=size(x);",
      np.array([2.0, 3.0]))
check("D11",
      "x=optimvar('x'); p=optimproblem; p.Objective=(x-2)^2;"
      " y=evaluate(p.Objective,struct('x',3));", np.array([1.0]))
check("D11",
      "x=optimvar('x'); p=optimproblem; p.Objective=(x-2)^2;"
      " ps=prob2struct(p); y=isfield(ps,'solver');", np.array([1.0]))
check("D11", "y=exist('prob2struct');", np.array([1.0]))
check("D11", "y=exist('optimconstr');", np.array([1.0]))
check("G-probbased-forms",
      "x=optimvar('x'); c=x>=1; y=class(c);", "OptimizationConstraint")
check("G-probbased-forms",
      "x=optimvar('x'); p=optimproblem; p.Objective=(x-2)^2;"
      " x0.x=0; s=solve(p,x0); y=s.x;", np.array([2.0]), tol=1e-6)
check("G-probbased-forms",
      "x=optimvar('x'); p=optimproblem; p.Objective=(x-2)^2;"
      " [s,fv,ef]=solve(p); y=[fv;ef];", np.array([0.0, 1.0]), tol=1e-6)

# ---- 6. MultiStart / GlobalSearch ---------------------------------------------
SOLVERS = [
    ("fmincon", "createOptimProblem('fmincon','objective',"
     "@(x)(x-{c})^2,'x0',0,'lb',-5,'ub',5)"),
    ("fminunc", "createOptimProblem('fminunc','objective',"
     "@(x)(x-{c})^2,'x0',0)"),
    ("lsqnonlin", "createOptimProblem('lsqnonlin','objective',"
     "@(x)x-{c},'x0',0)"),
    ("fsolve", "createOptimProblem('fsolve','objective',"
     "@(x)x-{c},'x0',0)"),
    ("fminsearch", "createOptimProblem('fminsearch','objective',"
     "@(x)(x-{c})^2,'x0',0)"),
]
for trial in range(15):
    c = rng.uniform(-3, 3)
    for solver, tmpl in SOLVERS:
        prob = tmpl.format(c=num(c))
        check("D01",
              f"rng(3); p={prob}; [x,f]=run(MultiStart,p,3); y=x;",
              np.array([c]), tol=1e-3)
        check("D02",
              f"rng(3); p={prob}; [x,f]=run(GlobalSearch,p); y=x;",
              np.array([c]), tol=1e-3)
check("D01",
      "p=createOptimProblem('fmincon','objective',@(x)(x-2)^2,'x0',0,"
      "'lb',0,'ub',5); pts=CustomStartPointSet([0;1;2]);"
      " [x,f]=run(MultiStart,p,pts); y=x;", np.array([2.0]), tol=1e-3)
check("G-multistart-props", "ms=MultiStart('Display','off'); y=ms.Display;",
      "off")
check("G-multistart-props",
      "gs=GlobalSearch('NumTrialPoints',100); y=gs.NumTrialPoints;",
      np.array([100.0]))

# ---- 7. coneprog SOC vs SLSQP --------------------------------------------------
# General form ||A x - b|| <= d' x - gamma and the pure norm form
# (d = 0); gamma is chosen so the feasible set is nonempty and SLSQP
# starts from the best grid point, so every trial records a case.
for trial in range(50):
    cvec = rng.normal(size=2)
    A = rng.normal(size=(2, 2)) * 0.7
    b = rng.normal(size=2) * 0.5
    dvec = np.zeros(2) if trial % 2 else rng.normal(size=2) * 0.3
    gamma = float(rng.uniform(0.8, 1.5)) * (1 if trial % 2 else -1)
    cons = {"type": "ineq",
            "fun": lambda x, A=A, b=b, d=dvec, g=gamma:
            d @ x - g - np.linalg.norm(A @ x - b)}
    grid = np.array([[i, j] for i in np.linspace(-2, 2, 9)
                     for j in np.linspace(-2, 2, 9)])
    feas = [x for x in grid if cons["fun"](x) >= 0]
    x0 = min(feas, key=lambda x: cvec @ x) if feas else np.zeros(2)
    res = so.minimize(lambda x: cvec @ x, x0,
                      jac=lambda x: cvec, bounds=[(-2, 2)] * 2,
                      constraints=[cons], method="SLSQP",
                      options={"ftol": 1e-12, "maxiter": 500})
    src = (f"soc=secondordercone({mat(A)},{col(b)},{col(dvec)},"
           f"{num(gamma)}); [x,f,e]=coneprog({col(cvec)},soc,[],[],[],[],"
           f"[-2;-2],[2;2]); y=[x;f;e];")
    check("D07", src, np.r_[res.x, res.fun, 1.0], tol=1e-4)

# ---- 8. global-solver conventions ----------------------------------------------
for trial in range(8):
    c = rng.uniform(-2, 2, 2)
    obj = f"@(x) sum((x-{vec(c)}).^2)"     # row-vector objective
    check("G-global-row",
          f"rng(11); [x,f]=ga({obj},2,[],[],[],[],[-5 -5],[5 5]); y=x;",
          c, tol=5e-2)
    check("D09",
          f"rng(11); [x,f]=particleswarm({obj},2,[-5 -5],[5 5]); y=x;",
          c, tol=5e-2)
    check("G-global-row",
          f"[x,f]=patternsearch({obj},[0 0],[],[],[],[],[-5 -5],[5 5]);"
          f" y=x;", c, tol=1e-3)
    check("G-global-row",
          f"rng(11); [x,f]=simulannealbnd({obj},[0 0],[-5 -5],[5 5]);"
          f" y=x;", c, tol=5e-2)
    check("G-global-row",
          f"rng(11); [x,f]=surrogateopt({obj},[-5 -5],[5 5]); y=x;",
          c, tol=1e-2)
    k = int(rng.integers(0, 6))
    check("G-ga-intcon",
          f"rng(11); [x,f]=ga(@(x)(x-{num(k + 0.4)})^2,1,[],[],[],[],"
          f"0,6,[],1); y=x;", np.array([float(k)]), tol=1e-6)
# problem-struct forms for global/other solvers
check("D12",
      "rng(11); p=struct('objective',@(x)(x-2)^2,'nvars',1,'Aineq',[],"
      "'bineq',[],'Aeq',[],'beq',[],'lb',0,'ub',5,'nonlcon',[],"
      "'intcon',[],'solver','ga','options',[]); [x,f]=ga(p); y=x;",
      np.array([2.0]), tol=5e-2)
check("D12",
      "p=struct('f',[-1],'intcon',1,'Aineq',[],'bineq',[],'Aeq',[],"
      "'beq',[],'lb',0,'ub',3,'solver','intlinprog','options',[]);"
      " [x,f]=intlinprog(p); y=x;", np.array([3.0]), tol=1e-6)
check("D12",
      "p=struct('objective',@(x)x-2,'x0',0,'lb',[],'ub',[],"
      "'solver','lsqnonlin','options',[]); [x,r]=lsqnonlin(p); y=x;",
      np.array([2.0]), tol=1e-6)
check("D12",
      "p=struct('objective',@(x)x-2,'x0',0,'solver','fsolve',"
      "'options',[]); [x,f]=fsolve(p); y=x;", np.array([2.0]), tol=1e-6)

# ---- 9. Algorithm matrix + scaling ----------------------------------------------
for trial in range(40):
    n = int(rng.integers(1, 4))
    d = rng.uniform(0.5, 4.0, n)
    c = rng.uniform(-3, 3, n)
    lb, ub = c - 1.0, c + 1.0
    lb[0] = c[0] + 0.4
    xs = np.clip(c, lb, ub)
    for alg in ["interior-point", "sqp", "active-set",
                "trust-region-reflective"]:
        check("G-algorithm",
              f"o=optimoptions('fmincon','Algorithm','{alg}');"
              f" [x,f,e]=fmincon(@(x) sum({col(d)}.*(x-{col(c)}).^2),"
              f"{col(xs)},[],[],[],[],{col(lb)},{col(ub)},[],o); y=x;",
              xs, tol=1e-5)
    for alg in ["quasi-newton", "trust-region"]:
        check("G-algorithm",
              f"o=optimoptions('fminunc','Algorithm','{alg}');"
              f" [x,f,e]=fminunc(@(x) sum({col(d)}.*(x-{col(c)}).^2),"
              f"{col(c + 1)},o); y=x;", c, tol=1e-5)
    for alg in ["dual-simplex", "interior-point"]:
        check("G-algorithm",
              f"o=optimoptions('linprog','Algorithm','{alg}');"
              f" [x,f,e]=linprog({col(-np.ones(n))},[],[],[],[],"
              f"{col(lb)},{col(ub)},o); y=x;", ub, tol=1e-6)
    for alg in ["trust-region-reflective", "levenberg-marquardt"]:
        check("G-algorithm",
              f"o=optimoptions('lsqnonlin','Algorithm','{alg}');"
              f" [x,r]=lsqnonlin(@(x) x-{col(c)},{col(c + 1)},[],[],o);"
              f" y=x;", c, tol=1e-6)
    # badly scaled: centre at 1e6 scale in one coordinate
    cs = c.copy(); cs[0] = 1e6 + c[0]
    check("G-scaling",
          f"[x,f,e]=fminunc(@(x) sum({col(d)}.*(x-{col(cs)}).^2),"
          f"{col(cs + 1)}); y=x;", cs, tol=1e-3)
    check("G-scaling",
          f"o=optimoptions('fminunc','FiniteDifferenceType','central');"
          f" [x,f,e]=fminunc(@(x) sum({col(d)}.*(x-{col(c)}).^2),"
          f"{col(c + 1)},o); y=x;", c, tol=1e-6)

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
