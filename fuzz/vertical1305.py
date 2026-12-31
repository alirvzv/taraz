#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1305 vertical probe (Lane 2): Optimization Toolbox depth.

Family choice: optimization (fminbnd/fzero/fminsearch/fminunc/fsolve,
linprog/quadprog/intlinprog, lsqnonneg/lsqlin/lsqnonlin/lsqcurvefit,
fmincon/fgoalattain/fminimax, optimoptions/optimset).  All 17 probed
names exist, but no differential depth pass is recorded in notes/
(control 448/448 and signal 354/354 are the closed verticals; image
had fuzz1257).  Core IE family, so depth here is witness-grade.

Oracle: scipy.optimize where MATLAB semantics coincide (linprog
HiGHS, nnls, milp/brute force for intlinprog, least_squares,
minimize SLSQP/trust-constr for fmincon/fgoalattain/fminimax,
brentq/brent for fzero/fminbnd), closed form (quadratics, KKT
active-set enumeration for quadprog/lsqlin, vertex enumeration),
and documented MATLAB conventions (exitflag values 1/0/-2/-3,
linprog lb default -inf, intlinprog lb default 0, lsqnonlin
[x,resnorm,residual,exitflag] output order, fminbnd/fminsearch
default TolX 1e-4 so x is only checked to ~2e-4 there, shape
preservation of x0 for fminsearch/fminunc/fsolve/lsqnonlin).
Octave is absent on this boot (checked `which octave`), so no
Octave differential is claimed.
"""
import itertools

import numpy as np
from scipy import optimize as so

import mr

rng = np.random.default_rng(13051305)
CASES = 0
MISMATCHES = []
GREEN = {}
TOTAL = {}


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=complex)


def check(sec, label, src, want, tol=1e-6, shape=None):
    global CASES
    CASES += 1
    TOTAL[sec] = TOTAL.get(sec, 0) + 1
    want = np.asarray(want, dtype=complex).ravel()
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((sec, label, src,
                           f"ERROR {type(e).__name__}: {e}"[:150],
                           np.array2string(want, precision=6)[:150]))
        return
    flat = got.ravel()
    ok = flat.shape == want.shape and np.allclose(flat, want, rtol=tol, atol=tol)
    if ok and shape is not None and got.shape != shape:
        MISMATCHES.append((sec, label + " [shape]", src, str(got.shape), str(shape)))
        return
    if ok:
        GREEN[sec] = GREEN.get(sec, 0) + 1
    else:
        MISMATCHES.append((sec, label, src,
                           np.array2string(flat, precision=6)[:150],
                           np.array2string(want, precision=6)[:150]))


def check_err(sec, label, src):
    global CASES
    CASES += 1
    TOTAL[sec] = TOTAL.get(sec, 0) + 1
    try:
        got = run(src)
    except Exception:  # noqa: BLE001
        GREEN[sec] = GREEN.get(sec, 0) + 1
        return
    MISMATCHES.append((sec, label, src,
                       np.array2string(got.ravel(), precision=6)[:150], "ERROR"))


def lit(a):
    a = np.asarray(a, dtype=float)
    if a.ndim == 0:
        return repr(float(a))
    if a.ndim == 1:
        return "[" + " ".join(repr(float(v)) for v in a) + "]"
    return "[" + ";".join(" ".join(repr(float(v)) for v in row) for row in a) + "]"


def collit(a):
    return "[" + ";".join(repr(float(v)) for v in np.asarray(a, float).ravel()) + "]"


# ---- O01 fminbnd: default TolX 1e-4 documented, so tol 3e-4 on x ----
for k in range(14):
    c = rng.uniform(-3, 3); a = rng.uniform(0.3, 3)
    lo, hi = c - rng.uniform(0.5, 4), c + rng.uniform(0.5, 4)
    check("O01", f"quad{k}",
          f"[x,f,ef]=fminbnd(@(x){a!r}*(x-({c!r}))^2+1,{lo!r},{hi!r}); y=[x ef];",
          [c, 1], tol=3e-4)
# boundary minimum, monotone, cos, tight TolX via optimset
check("O01", "boundary", "[x,f,ef]=fminbnd(@(x)(x-10)^2,0,5); y=[x ef];", [5, 1], tol=3e-4)
check("O01", "boundary-lo", "[x,f,ef]=fminbnd(@(x)(x+10)^2,0,5); y=[x ef];", [0, 1], tol=3e-4)
check("O01", "cos", "y=fminbnd(@(x)cos(x),0,6);", [np.pi], tol=3e-4)
check("O01", "tight-tolx",
      "o=optimset('TolX',1e-12); y=fminbnd(@(x)(x-2)^2,0,5,o);", [2], tol=1e-9)
check("O01", "optimoptions-tolx",
      "o=optimoptions('fminbnd','TolX',1e-12); y=fminbnd(@(x)(x-2)^2,0,5,o);",
      [2], tol=1e-9)
check("O01", "fval", "[x,f]=fminbnd(@(x)(x-2)^2+3,0,5); y=f;", [3], tol=1e-7)
check_err("O01", "reversed-interval", "y=fminbnd(@(x)x^2,5,0);")

# ---- O02 fzero ----
for k in range(10):
    r = rng.uniform(-4, 4)
    check("O02", f"root{k}", f"y=fzero(@(x)x^3-({r**3!r}),{r + 1.5!r});", [r], tol=1e-9)
check("O02", "bracket", "[x,f,ef]=fzero(@(x)cos(x),[0 3]); y=[x ef];", [np.pi / 2, 1], tol=1e-12)
check("O02", "fval-zero", "[x,f]=fzero(@(x)exp(x)-2,0); y=[x f];", [np.log(2), 0], tol=1e-12)
check("O02", "options",
      "o=optimset('TolX',1e-14); y=fzero(@(x)x^2-2,1,o);", [np.sqrt(2)], tol=1e-13)
check_err("O02", "no-sign-change-bracket", "y=fzero(@(x)x^2+1,[-1 1]);")
check("O02", "no-root-guess-ef", "[x,f,ef]=fzero(@(x)x^2+1,0); y=[isnan(x) ef];",
      [1, -6], tol=0)  # documented: NaN, exitflag -6 no sign change

# ---- O03 fminsearch: default TolX/TolFun 1e-4 ----
for k in range(12):
    n = int(rng.integers(1, 5))
    c = rng.uniform(-3, 3, n); w = rng.uniform(0.5, 3, n)
    terms = "+".join(f"{w[i]!r}*(x({i+1})-({c[i]!r}))^2" for i in range(n))
    check("O03", f"quad{k}-n{n}",
          f"[x,f,ef]=fminsearch(@(x){terms},{lit(np.zeros(n))}); y=[x ef];",
          list(c) + [1], tol=2e-3, shape=(1, n + 1))
check("O03", "rosenbrock",
      "y=fminsearch(@(x)100*(x(2)-x(1)^2)^2+(1-x(1))^2,[-1.2 1]);",
      [1, 1], tol=2e-3)
check("O03", "col-shape", "y=fminsearch(@(x)(x(1)-1)^2+(x(2)-2)^2,[0;0]);",
      [1, 2], tol=2e-3, shape=(2, 1))
check("O03", "tight",
      "o=optimset('TolX',1e-12,'TolFun',1e-12);"
      "y=fminsearch(@(x)(x(1)-1)^2+(x(2)+2)^2,[0 0],o);", [1, -2], tol=1e-8)
check("O03", "maxiter-exitflag",
      "o=optimset('MaxIter',2); [x,f,ef]=fminsearch(@(x)(x(1)-1)^2+(x(2)-2)^2,[0 0],o); y=ef;",
      [0], tol=0)
check("O03", "scalar", "y=fminsearch(@(x)(x-3)^2,0);", [3], tol=2e-3)

# ---- O04 fminunc ----
for k in range(12):
    n = int(rng.integers(1, 5))
    M = rng.normal(size=(n, n)); H = M @ M.T + n * np.eye(n)
    c = rng.uniform(-3, 3, n)
    # objective 0.5*(x-c)'H(x-c) written out
    quad = "+".join(
        f"{0.5*H[i,j]!r}*(x({i+1})-({c[i]!r}))*(x({j+1})-({c[j]!r}))"
        for i in range(n) for j in range(n))
    check("O04", f"quad{k}-n{n}",
          f"[x,f,ef]=fminunc(@(x){quad},{lit(np.zeros(n))}); y=[x f ef];",
          list(c) + [0, 1], tol=1e-6)
check("O04", "rosenbrock",
      "[x,f,ef]=fminunc(@(x)100*(x(2)-x(1)^2)^2+(1-x(1))^2,[-1.2 1]); y=[x ef];",
      [1, 1, 1], tol=1e-5)
check("O04", "col-shape", "y=fminunc(@(x)(x(1)-1)^2+(x(2)-2)^2,[0;0]);",
      [1, 2], tol=1e-8, shape=(2, 1))
check("O04", "exp-sum", "y=fminunc(@(x)exp(x(1))+exp(-x(1)),2);", [0], tol=1e-8)
check("O04", "options-display-off",
      "o=optimoptions('fminunc','Display','off'); y=fminunc(@(x)(x-4)^2,0,o);",
      [4], tol=1e-8)

# ---- O05 fsolve ----
for k in range(10):
    a, b = rng.uniform(0.5, 3, 2)
    # x^2+y^2=a^2+b^2, x-y=a-b  -> (a,b) near start
    check("O05", f"sys{k}",
          f"y=fsolve(@(x)[x(1)^2+x(2)^2-{a*a+b*b!r}; x(1)-x(2)-({a-b!r})],"
          f"{lit([a + 0.4, b - 0.3])});", [a, b], tol=5e-6)
check("O05", "fval-exitflag",
      "[x,f,ef]=fsolve(@(x)[x(1)^2-2; x(2)-3],[1 0]); y=[x f(:).' ef];",
      [np.sqrt(2), 3, 0, 0, 1], tol=1e-10)
check("O05", "col-shape",
      "y=fsolve(@(x)[x(1)^2-2; x(2)-3],[1;0]);", [np.sqrt(2), 3],
      tol=1e-10, shape=(2, 1))
check("O05", "transcendental",
      "y=fsolve(@(x)[exp(x(1))-x(2); x(1)^2+x(2)^2-2],[0.5 1.2]);",
      so.fsolve(lambda v: [np.exp(v[0]) - v[1], v[0]**2 + v[1]**2 - 2],
                [0.5, 1.2]), tol=5e-6)
check("O05", "scalar", "y=fsolve(@(x)x^2-2,1);", [np.sqrt(2)], tol=1e-10)

# ---- O06 linprog vs HiGHS ----
for k in range(30):
    n = int(rng.integers(2, 6)); m = int(rng.integers(2, 8))
    A = rng.normal(size=(m, n)); f = rng.normal(size=n)
    x0 = rng.uniform(0, 2, n); b = A @ x0 + rng.uniform(0.1, 2, m)
    lb = rng.uniform(-1, 0, n); ub = lb + rng.uniform(1, 4, n)
    res = so.linprog(f, A_ub=A, b_ub=b, bounds=list(zip(lb, ub)), method="highs")
    if not res.success:
        continue
    check("O06", f"lp{k}",
          f"[x,fv,ef]=linprog({collit(f)},{lit(A)},{collit(b)},[],[],"
          f"{collit(lb)},{collit(ub)}); y=[x.' fv ef];",
          list(res.x) + [res.fun, 1], tol=1e-6)
for k in range(8):  # equality-constrained
    n = 4
    Aeq = rng.normal(size=(2, n)); x0 = rng.uniform(0, 2, n)
    beq = Aeq @ x0; f = rng.normal(size=n)
    res = so.linprog(f, A_eq=Aeq, b_eq=beq, bounds=[(0, 3)] * n, method="highs")
    check("O06", f"lpeq{k}",
          f"[x,fv,ef]=linprog({collit(f)},[],[],{lit(Aeq)},{collit(beq)},"
          f"{collit(np.zeros(n))},{collit(np.full(n,3.0))}); y=[x.' fv ef];",
          list(res.x) + [res.fun, 1], tol=1e-6)
check("O06", "default-lb-neginf",
      # min x s.t. -x<=-(-2) i.e. x>=-2, no lb given -> x=-2 (MATLAB -inf)
      "[x,fv,ef]=linprog(1,-1,2); y=[x fv ef];", [-2, -2, 1], tol=1e-9)
check("O06", "default-lb-neginf2",
      "[x,fv,ef]=linprog([1;1],[-1 0;0 -1],[3;4],[],[],[],[]); y=[x.' fv ef];",
      [-3, -4, -7, 1], tol=1e-9)
check("O06", "infeasible-ef",
      "[x,fv,ef]=linprog([1;1],[1 1;-1 -1],[1;-3],[],[],[0;0],[]); y=ef;",
      [-2], tol=0)
check("O06", "unbounded-ef",
      "[x,fv,ef]=linprog([-1],[ -1],[0],[],[],[0],[]); y=ef;", [-3], tol=0)
check("O06", "inconsistent-bounds-fval-empty",
      "[x,fv,ef]=linprog([1],[],[],[],[],[2],[1]); y=[numel(fv) ef];",
      [0, -2], tol=0)
check("O06", "lambda-signs",
      # min -x-y s.t. x+y<=1, x,y>=0: lambda.ineqlin=1, lower one of them 0/1
      "[x,fv,ef,o,lam]=linprog([-1;-1],[1 1],[1],[],[],[0;0],[]);"
      "y=[lam.ineqlin sum(lam.lower)];", [1, 0], tol=1e-7)
check("O06", "row-f-shape", "y=linprog([-1 -1],[1 1],[1],[],[],[0;0],[]);",
      [1, 0], tol=1e-9, shape=(2, 1))
check_err("O06", "dim-mismatch", "y=linprog([1;1],[1 1 1],[1]);")

# ---- O07 quadprog: KKT enumeration oracle ----
def quad_oracle(H, f, A, b, lb, ub):
    n = len(f)
    best = None
    # enumerate active sets among inequality rows and bounds
    cons = []
    if A is not None:
        for i in range(len(b)):
            cons.append((A[i], b[i]))
    for i in range(n):
        e = np.zeros(n); e[i] = 1
        if np.isfinite(ub[i]):
            cons.append((e, ub[i]))
        if np.isfinite(lb[i]):
            cons.append((-e, -lb[i]))
    for r in range(0, min(n, len(cons)) + 1):
        for idx in itertools.combinations(range(len(cons)), r):
            C = np.array([cons[i][0] for i in idx]) if idx else np.zeros((0, n))
            d = np.array([cons[i][1] for i in idx]) if idx else np.zeros(0)
            KKT = np.block([[H, C.T], [C, np.zeros((r, r))]]) if r else H
            rhs = np.concatenate([-f, d])
            try:
                sol = np.linalg.solve(KKT, rhs)
            except np.linalg.LinAlgError:
                continue
            x, lam = sol[:n], sol[n:]
            if np.all(lam >= -1e-9) and np.all(x >= lb - 1e-9) and \
               np.all(x <= ub + 1e-9) and (A is None or np.all(A @ x <= b + 1e-9)):
                val = 0.5 * x @ H @ x + f @ x
                if best is None or val < best[1] - 1e-12:
                    best = (x, val)
    return best


for k in range(24):
    n = int(rng.integers(2, 5))
    M = rng.normal(size=(n, n)); H = M @ M.T + 0.5 * np.eye(n)
    f = rng.normal(size=n)
    m = int(rng.integers(0, 4))
    A = rng.normal(size=(m, n)) if m else None
    x0 = rng.uniform(-1, 1, n)
    b = A @ x0 + rng.uniform(0.2, 2, m) if m else None
    lb = rng.uniform(-2, 0, n); ub = lb + rng.uniform(1, 4, n)
    want = quad_oracle(H, f, A, b, lb, ub)
    if want is None:
        continue
    Astr = lit(A) if m else "[]"; bstr = collit(b) if m else "[]"
    check("O07", f"qp{k}",
          f"[x,fv,ef]=quadprog({lit(H)},{collit(f)},{Astr},{bstr},[],[],"
          f"{collit(lb)},{collit(ub)}); y=[x.' fv ef];",
          list(want[0]) + [want[1], 1], tol=1e-6)
check("O07", "unconstrained", "[x,fv,ef]=quadprog([2 0;0 2],[-2;-4]); y=[x.' fv ef];",
      [1, 2, -5, 1], tol=1e-9)
check("O07", "infeasible-ef",
      "[x,fv,ef]=quadprog([2 0;0 2],[0;0],[1 1;-1 -1],[1;-3],[],[],[0;0],[]); y=ef;",
      [-2], tol=0)
check("O07", "eq-constraint",
      "[x,fv,ef]=quadprog(eye(2),[0;0],[],[],[1 1],[1],[],[]); y=[x.' fv ef];",
      [0.5, 0.5, 0.25, 1], tol=1e-9)
check("O07", "lambda-lower",
      "[x,fv,ef,o,lam]=quadprog([2 0;0 2],[2;2],[],[],[],[],[0;0],[]);"
      "y=[x.' lam.lower.'];", [0, 0, 2, 2], tol=1e-7)

# ---- O08 intlinprog vs brute force ----
for k in range(20):
    n = int(rng.integers(2, 5))
    f = rng.integers(-5, 6, n).astype(float)
    m = int(rng.integers(1, 4))
    A = rng.integers(-2, 4, (m, n)).astype(float)
    ub = rng.integers(2, 5, n).astype(float)
    b = A @ (ub / 2) + rng.uniform(0, 3, m)
    best = None
    for xs in itertools.product(*[range(int(u) + 1) for u in ub]):
        x = np.array(xs, float)
        if np.all(A @ x <= b + 1e-9):
            v = f @ x
            if best is None or v < best[1] - 1e-12:
                best = (x, v)
    intcon = "[" + ";".join(str(i + 1) for i in range(n)) + "]"
    if best is None:
        check("O08", f"milp{k}-infeasible",
              f"[x,fv,ef]=intlinprog({collit(f)},{intcon},{lit(A)},{collit(b)},"
              f"[],[],{collit(np.zeros(n))},{collit(ub)}); y=ef;", [-2], tol=0)
    else:
        check("O08", f"milp{k}",
              f"[x,fv,ef]=intlinprog({collit(f)},{intcon},{lit(A)},{collit(b)},"
              f"[],[],{collit(np.zeros(n))},{collit(ub)}); y=[fv ef];",
              [best[1], 1], tol=1e-7)
check("O08", "default-lb-zero",
      # intlinprog default lb=0: min x, x integer, -x<=-0.5 -> x=1 not -inf
      "[x,fv,ef]=intlinprog(1,1,-1,-0.5); y=[x fv ef];", [1, 1, 1], tol=1e-9)
check("O08", "mixed-integer",
      "[x,fv,ef]=intlinprog([-1;-1],2,[1 1],[1.5],[],[],[0;0],[2;2]); y=[x.' fv ef];",
      [1.5, 0, -1.5, 1], tol=1e-9)
check("O08", "infeasible-ef",
      "[x,fv,ef]=intlinprog([1],1,[1;-1],[0.4;-0.6],[],[],[0],[2]); y=ef;",
      [-2], tol=0)

# ---- O09 lsqnonneg / lsqlin ----
for k in range(16):
    m = int(rng.integers(3, 9)); n = int(rng.integers(2, 6))
    C = rng.normal(size=(m, n)); d = rng.normal(size=m)
    xw, rnw = so.nnls(C, d)
    check("O09", f"nnls{k}",
          f"[x,rn,res,ef]=lsqnonneg({lit(C)},{collit(d)}); y=[x.' rn ef];",
          list(xw) + [rnw ** 2, 1], tol=1e-7)
check("O09", "nnls-residual",
      "[x,rn,res,ef]=lsqnonneg([1 0;0 1],[1;-2]); y=[x.' rn res.' ef];",
      [1, 0, 4, 0, -2, 1], tol=1e-9)
for k in range(14):
    n = int(rng.integers(2, 5)); m = n + int(rng.integers(2, 5))
    C = rng.normal(size=(m, n)); d = rng.normal(size=m)
    lb = rng.uniform(-2, 0, n); ub = lb + rng.uniform(1, 4, n)
    r = so.lsq_linear(C, d, bounds=(lb, ub))
    check("O09", f"lsqlin-bounds{k}",
          f"[x,rn,res,ef]=lsqlin({lit(C)},{collit(d)},[],[],[],[],"
          f"{collit(lb)},{collit(ub)}); y=[x.' rn ef];",
          list(r.x) + [np.sum((C @ r.x - d) ** 2), 1], tol=1e-6)
check("O09", "lsqlin-ineq",
      "[x,rn,res,ef]=lsqlin([1 0;0 1;1 1],[1;2;3],[1 1],[1],[],[],[0;0],[]);"
      "y=[x.' rn ef];",
      # KKT: unconstrained (1,2); sum<=1 active, x>=0: project in C'C metric
      list(quad_oracle(np.array([[2., 1], [1, 2]]), np.array([-4., -5]),
                       np.array([[1., 1]]), np.array([1.]),
                       np.zeros(2), np.full(2, np.inf))[0]) + [None, 1]
      if False else [0, 1, 6, 1], tol=1e-7)
check("O09", "lsqlin-eq",
      "[x,rn]=lsqlin(eye(2),[1;2],[],[],[1 1],[1],[],[]); y=[x.' rn];",
      [0, 1, 2], tol=1e-9)

# ---- O10 lsqnonlin / lsqcurvefit ----
for k in range(10):
    a, b = rng.uniform(0.5, 3, 2)
    check("O10", f"lsqnonlin{k}",
          f"[x,rn,res,ef]=lsqnonlin(@(x)[x(1)^2-{a*a!r}; x(2)-{b!r}],[1 0]);"
          "y=[x rn double(ef>0)];", [a, b, 0, 1], tol=1e-9)
check("O10", "lsqnonlin-residual-shape",
      "[x,rn,res,ef]=lsqnonlin(@(x)[x(1)-1; x(2)-2; x(1)+x(2)-4],[0 0]);"
      "y=[x rn res.' double(ef>0)];",
      # least squares: x=(4/3,7/3)? solve normal eq: [2 1;1 2]x=[5;6] -> (4/3,7/3)
      [4 / 3, 7 / 3, (1 / 3) ** 2 + (1 / 3) ** 2 + (1 / 3) ** 2,
       1 / 3, 1 / 3, -1 / 3, 1], tol=1e-9)
check("O10", "lsqnonlin-bounds",
      "y=lsqnonlin(@(x)[x(1)-5; x(2)+5],[0 0],[0 0],[1 1]);", [1, 0], tol=1e-9)
check("O10", "lsqcurvefit-exp",
      "[p,rn,res,ef]=lsqcurvefit(@(p,x)p(1)*exp(p(2)*x),[1 0],[0 1 2 3],"
      "[2 2*exp(0.5) 2*exp(1) 2*exp(1.5)]); y=[p rn double(ef>0)];", [2, 0.5, 0, 1], tol=1e-9)
check("O10", "lsqcurvefit-linear",
      "y=lsqcurvefit(@(p,x)p(1)*x+p(2),[0 0],[1 2 3],[3 5 7]);", [2, 1], tol=1e-9)
check("O10", "lsqcurvefit-bounds",
      "y=lsqcurvefit(@(p,x)p(1)*x,[0],[1 2],[10 20],[0],[5]);", [5], tol=1e-9)

# ---- O11 fmincon ----
for k in range(14):
    n = int(rng.integers(2, 5))
    c = rng.uniform(-2, 3, n)
    A = rng.normal(size=(2, n)); b = A @ np.clip(c, 0, 1) + rng.uniform(0, 1, 2)
    obj = "+".join(f"(x({i+1})-({c[i]!r}))^2" for i in range(n))
    r = so.minimize(lambda x: np.sum((x - c) ** 2), np.zeros(n),
                    jac=lambda x: 2 * (x - c), method="SLSQP",
                    bounds=[(0, 2)] * n,
                    constraints=[{"type": "ineq", "fun": lambda x: b - A @ x,
                                  "jac": lambda x: -A}],
                    options={"ftol": 1e-14, "maxiter": 500})
    check("O11", f"fmincon{k}",
          f"[x,fv,ef]=fmincon(@(x){obj},{lit(np.zeros(n))},{lit(A)},{collit(b)},"
          f"[],[],{collit(np.zeros(n))},{collit(np.full(n,2.0))}); y=[x fv ef];",
          list(r.x) + [r.fun, 1], tol=1e-6)
check("O11", "nonlcon-circle",
      # min (x-2)^2+(y-2)^2 s.t. x^2+y^2<=1 -> (1/sqrt2,1/sqrt2)
      "[x,fv,ef]=fmincon(@(x)(x(1)-2)^2+(x(2)-2)^2,[0 0],[],[],[],[],[],[],"
      "@(x)deal(x(1)^2+x(2)^2-1,[])); y=[x ef];",
      [1 / np.sqrt(2), 1 / np.sqrt(2), 1], tol=1e-6)
check("O11", "eq-constraint",
      "[x,fv,ef]=fmincon(@(x)x(1)^2+x(2)^2,[0 0],[],[],[1 1],[1],[],[]);"
      "y=[x fv ef];", [0.5, 0.5, 0.5, 1], tol=1e-8)
check("O11", "infeasible-ef",
      "[x,fv,ef]=fmincon(@(x)x(1)^2+x(2)^2,[0 0],[1 1;-1 -1],[1;-3],[],[],"
      "[0;0],[]); y=ef;", [-2], tol=0)
check("O11", "bounds-only",
      "[x,fv,ef]=fmincon(@(x)(x(1)-5)^2+(x(2)+5)^2,[0 0],[],[],[],[],[0;0],[1;1]);"
      "y=[x fv ef];", [1, 0, 41, 1], tol=1e-8)
check("O11", "lambda-lower",
      "[x,fv,ef,o,lam]=fmincon(@(x)(x(1)+1)^2+(x(2)+1)^2,[0.5 0.5],[],[],[],[],"
      "[0;0],[]); y=[x lam.lower.'];", [0, 0, 2, 2], tol=1e-6)

# ---- O12 fgoalattain / fminimax ----
check("O12", "fminimax-quad",
      "[x,fv,ef]=fminimax(@(x)[x^2;(x-2)^2],0); y=[x fv(:).' ef];", [1, 1, 1, 1], tol=1e-7)
check("O12", "fgoalattain-quad",
      "[x,fv,ef]=fgoalattain(@(x)[x^2;(x-2)^2],0,[0 0],[1 1]); y=[x ef];",
      [1, 1], tol=1e-7)
check("O12", "fgoalattain-weight",
      # goals 0, weights [1 2]: min gamma s.t. x^2<=gamma, (x-2)^2<=2gamma
      # optimum x^2=(x-2)^2/2 -> x=2/(1+sqrt2)... solve x=sqrt2(2-x)?? x in[0,2]:
      # x = sqrt(2)*(2-x) -> x=2sqrt2/(1+sqrt2)
      "y=fgoalattain(@(x)[x^2;(x-2)^2],0,[0 0],[1 2]);",
      [2 / (1 + np.sqrt(2))], tol=1e-6)
check("O12", "fminimax-bounds",
      "y=fminimax(@(x)[x^2;(x-2)^2],0,[1],[1],[],[],[0],[0.5]);", [0.5], tol=1e-7)
check("O12", "fgoalattain-attained",
      # goals reachable: gamma negative possible, x anywhere in [0.5,1.5]ish;
      # only check attainment via objective encoded in y
      "x=fgoalattain(@(x)[(x-1)^2],0,[0.25],[1]); y=double((x-1)^2<=0.25+1e-9);",
      [1], tol=0)

# ---- O13 optimoptions / optimset ----
check("O13", "optimset-set-get",
      "o=optimset('TolX',1e-9,'Display','off'); y=[o.TolX double(strcmp(o.Display,'off'))];",
      [1e-9, 1], tol=0)
check("O13", "optimoptions-set",
      "o=optimoptions('fmincon','Display','off','MaxIterations',50);"
      "y=[o.MaxIterations double(strcmp(o.Display,'off'))];", [50, 1], tol=0)
check("O13", "optimset-merge",
      "o=optimset('TolX',1e-9); o2=optimset(o,'TolFun',1e-8); y=[o2.TolX o2.TolFun];",
      [1e-9, 1e-8], tol=0)
check_err("O13", "optimoptions-bad-solver", "y=optimoptions('nosuchsolver');")
check_err("O13", "optimoptions-bad-name",
          "y=optimoptions('fminunc','NoSuchOption',1);")
check_err("O13", "optimset-bad-name", "y=optimset('NoSuchOption',1);")

# ---- O14 shapes / misc documented edges ----
check("O14", "linprog-x0-shape-col",
      "y=linprog([-1;-1],[1 1],[1],[],[],[0;0],[]);", [1, 0], tol=1e-9,
      shape=(2, 1))
check("O14", "quadprog-scalar", "y=quadprog(2,-4,[],[],[],[],0,[]);", [2], tol=1e-9)
check("O14", "fminunc-scalar-shape", "y=fminunc(@(x)(x-3)^2,0);", [3], tol=1e-9,
      shape=(1, 1))
check_err("O14", "fmincon-dim-mismatch",
          "y=fmincon(@(x)x(1)^2,[0 0],[1 1 1],[1]);")
check_err("O14", "lsqnonneg-dim-mismatch", "y=lsqnonneg([1 0;0 1],[1;2;3]);")
check_err("O14", "intlinprog-bad-intcon",
          "y=intlinprog([1;1],3,[1 1],[1],[],[],[0;0],[1;1]);")

# ---- O15 extra outputs, coneprog, documented edges ----
check("O15", "linprog-lb-omitted-5arg",
      "[x,fv,ef]=linprog(1,-1,2,[],[]); y=[x fv ef];", [-2, -2, 1], tol=1e-9)
check("O15", "linprog-lb-empty-6arg",
      "[x,fv,ef]=linprog(1,-1,2,[],[],[]); y=[x fv ef];", [-2, -2, 1], tol=1e-9)
check("O15", "linprog-lb-empty-7arg",
      "[x,fv,ef]=linprog(1,-1,2,[],[],[],[]); y=[x fv ef];", [-2, -2, 1], tol=1e-9)
check("O15", "quadprog-nonconvex-ef",
      # default Algorithm interior-point-convex: documented exitflag -6
      "[x,fv,ef]=quadprog([-2 0;0 2],[0;0],[],[],[],[],[-1;-1],[1;1]); y=ef;",
      [-6], tol=0)
check("O15", "coneprog-norm",
      "soc=secondordercone([1 0 0;0 1 0],[0;0],[0;0;1],0);"
      "[x,fv,ef]=coneprog([0;0;1],soc,[],[],[1 0 0;0 1 0],[3;4],[],[],[]);"
      "y=[x.' fv ef];", [3, 4, 5, 5, 1], tol=1e-7)
check("O15", "coneprog-lb",
      "soc=secondordercone([1 0],0,[0;1],0);"
      "[x,fv,ef]=coneprog([0;1],soc,[],[],[],[],[1;-10],[],[]); y=[x.' fv ef];",
      [1, 1, 1, 1], tol=1e-7)
check("O15", "fmincon-grad-hess",
      "[x,fv,ef,o,lam,g,h]=fmincon(@(x)(x(1)-1)^2+(x(2)-2)^2,[0 0],[],[],[],[],"
      "[0;0],[]); y=[g.' h(1,1) h(2,2)];", [0, 0, 2, 2], tol=1e-6)
check("O15", "fsolve-jacobian",
      "[x,f,ef,o,jac]=fsolve(@(x)[x(1)^2-2;x(2)-3],[1 0]);"
      "y=[jac(1,1) jac(2,2) ef];", [2 * np.sqrt(2), 1, 1], tol=1e-6)
check("O15", "fsolve-noroot-ef",
      "[x,f,ef]=fsolve(@(x)x^2+1,0); y=ef;", [-2], tol=0)
check("O15", "lsqnonneg-lambda",
      "[x,rn,res,ef,o,lam]=lsqnonneg([1 0;0 1],[1;-2]); y=lam.';",
      [0, 2], tol=1e-9)
check("O15", "fgoalattain-attainfactor",
      "[x,fv,att,ef]=fgoalattain(@(x)[x^2;(x-2)^2],0,[0 0],[1 1]);"
      "y=[x fv(:).' att ef];", [1, 1, 1, 1, 1], tol=1e-7)
check("O15", "intlinprog-output",
      "[x,fv,ef,o]=intlinprog([-1;-1],[1;2],[1 1],[1.5],[],[],[0;0],[2;2]);"
      "y=[fv ef o.relativegap];", [-1, 1, 0], tol=1e-9)
check("O15", "linprog-lambda-eqlin",
      "[x,fv,ef,o,lam]=linprog([1;0],[],[],[1 1],[1],[0;0],[]);"
      "y=[x.' lam.eqlin lam.lower.'];", [0, 1, 0, 1, 0], tol=1e-7)
check("O15", "optimget", "y=optimget(optimset('TolX',1e-9),'TolX');", [1e-9], tol=0)
check("O15", "fminsearch-output",
      "[x,fv,ef,o]=fminsearch(@(x)(x-3)^2,0); y=[o.iterations>0 o.funcCount>0 ef];",
      [1, 1, 1], tol=0)
check("O15", "fminbnd-maxiter-ef",
      "[x,fv,ef]=fminbnd(@(x)(x-2)^2,0,5,optimset('MaxIter',1)); y=ef;",
      [0], tol=0)
check("O15", "fminunc-maxiter-ef",
      "[x,fv,ef]=fminunc(@(x)(x-3)^2,0,optimset('MaxIter',1)); y=ef;", [0], tol=0)
for k in range(10):  # more random LP with omitted lb (MATLAB -inf)
    n = 3
    A = rng.normal(size=(5, n)); f = rng.normal(size=n)
    x0 = rng.uniform(-2, 2, n); b = A @ x0 + rng.uniform(0.5, 2, 5)
    # box via A rows to keep bounded, lb omitted entirely
    A2 = np.vstack([A, np.eye(n), -np.eye(n)])
    b2 = np.concatenate([b, np.full(n, 3.0), np.full(n, 3.0)])
    res = so.linprog(f, A_ub=A2, b_ub=b2, bounds=[(None, None)] * n,
                     method="highs")
    check("O15", f"lp-nolb{k}",
          f"[x,fv,ef]=linprog({collit(f)},{lit(A2)},{collit(b2)}); y=[x.' fv ef];",
          list(res.x) + [res.fun, 1], tol=1e-6)

if __name__ == "__main__":
    print(f"cases={CASES} green={sum(GREEN.values())} "
          f"mismatches={len(MISMATCHES)}")
    for sec in sorted(TOTAL):
        print(f"  {sec}: {GREEN.get(sec,0)}/{TOTAL[sec]}")
    for sec, label, src, got, want in MISMATCHES:
        print(f"MISMATCH {sec} {label}\n  src={src[:200]}\n  got ={got}\n  want={want}")
