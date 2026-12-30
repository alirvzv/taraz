#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1198 differential fuzzer: numerical integration + ODE/BVP/DDE/PDE
solvers (Lane 2).

Family choice, with coverage evidence: the last dedicated fuzz pass over
this surface was step 306 (integral/quad family + ode45..ode15i basics),
~892 steps ago; BVP/DDE/pdepe were last touched at step 234.  Recent
families (clustering 1192, supervised ML 1185, hypothesis tests 1178,
distributions 1171, wavelet 1166, control 1159, finance 1153,
optimization 1147, image 1140, geometry 1135, categorical 1130, table
1126, signal 1115, graph 1110, datetime 1105) do not cover it.  This pass
fuzzes integral/integral2/integral3/quadgk/quad/quadl/quadv/quad2d/
dblquad/triplequad/trapz/cumtrapz, the nine ODE solvers with odeset/
odeget options, Events, deval, odextend, sol structure, bvp4c/bvp5c with
bvpinit/bvpset/bvpget, dde23 with ddeset, and pdepe.

Oracle-proven (closed form / NumPy / SciPy in this script): elementary
integrals and their singular/infinite/waypoint forms, trapz/cumtrapz by
NumPy, exponential/logistic/oscillator/linear-system ODE solutions,
Prothero-Robinson stiff solution, event times of exponential decay and
the oscillator, BVP sine/exponential/polynomial solutions, DDE
method-of-steps piecewise polynomials, pdepe heat eigenmode decay
(loose tolerance: spatial discretisation), DAE index-1 solution,
state/time-dependent Mass solutions (implicit-function closed forms),
contour integrals by segment parametrisation with SciPy quad.
Doc-assumed (documented MathWorks forms from memory, no live MATLAB
here; labelled in the note): ode15i accepting an odeset options struct,
singular-Mass DAE support in ode15s/ode23t, vector-valued multiple
events, quadgk complex waypoints (contour), bvp4c unknown parameters,
dde23 sol.xe/ye/ie fields and ddeget existence, sol.idata presence,
sol.stats only when Stats is on, absence of sol.yp.
Not asserted: exact error text, step counts, stats contents, OutputFcn
call sequence, bvpset SingularTerm (one probe did not finish in 20 s;
not counted), warning text for tight tolerances.
"""
from collections import Counter

import numpy as np
from scipy.integrate import quad as sp_quad
from scipy.optimize import brentq

import mr

SEED = 11981198
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)


def fmt(x):
    return "%.17g" % float(x)


def check(cls, label, got, want, tol=1e-8):
    global ELEMENTS
    g = np.asarray(got, dtype=float).ravel()
    w = np.asarray(want, dtype=float).ravel()
    ELEMENTS += max(g.size, w.size)
    if g.shape != w.shape or not np.allclose(g, w, rtol=tol, atol=tol,
                                             equal_nan=True):
        MISMATCHES.append((cls, label, g.tolist(), w.tolist()))


def run(cls, label, src):
    global CASES
    CASES += 1
    try:
        return mr.run_source(src).env
    except Exception as e:
        MISMATCHES.append((cls, label + " [error]", str(e)[:110], "no error"))
        return None


def case(cls, label, src, want, tol=1e-8, var="y"):
    env = run(cls, label, src)
    if env is None:
        return None
    if var not in env:
        MISMATCHES.append((cls, label + " [missing " + var + "]", None,
                           np.asarray(want, dtype=float).tolist()))
        return env
    v = env[var]
    check(cls, label, v if isinstance(v, np.ndarray) else v.data, want, tol)
    return env


# ---- D01 integral family vs closed forms ----
for i in range(240):
    kind = i % 12
    a = rng.uniform(0.3, 3.0)
    b = a + rng.uniform(0.5, 3.0)
    if kind == 0:
        k = rng.uniform(0.2, 4.0)
        case("D01", f"integral-exp-{i}",
             f"y=integral(@(x)exp(-{fmt(k)}*x),{fmt(a)},{fmt(b)});",
             [(np.exp(-k * a) - np.exp(-k * b)) / k], tol=1e-9)
    elif kind == 1:
        k = rng.uniform(0.5, 20.0)
        case("D01", f"integral-sin-{i}",
             f"y=integral(@(x)sin({fmt(k)}*x),{fmt(a)},{fmt(b)});",
             [(np.cos(k * a) - np.cos(k * b)) / k], tol=1e-8)
    elif kind == 2:
        p = rng.uniform(-0.9, 3.0)
        case("D01", f"integral-pow-{i}",
             f"y=integral(@(x)x.^({fmt(p)}),{fmt(a)},{fmt(b)});",
             [(b ** (p + 1) - a ** (p + 1)) / (p + 1)], tol=1e-9)
    elif kind == 3:
        case("D01", f"integral-atan-{i}",
             f"y=integral(@(x)1./(1+x.^2),{fmt(a)},{fmt(b)});",
             [np.arctan(b) - np.arctan(a)], tol=1e-9)
    elif kind == 4:
        case("D01", f"integral-log-{i}",
             f"y=integral(@(x)log(x),{fmt(a)},{fmt(b)});",
             [b * np.log(b) - b - a * np.log(a) + a], tol=1e-9)
    elif kind == 5:
        case("D01", f"integral-sqrt-sing-{i}",
             f"y=integral(@(x)1./sqrt(x),0,{fmt(b)});",
             [2 * np.sqrt(b)], tol=1e-8)
    elif kind == 6:
        k = rng.uniform(0.3, 3.0)
        case("D01", f"integral-gauss-inf-{i}",
             f"y=integral(@(x)exp(-{fmt(k)}*x.^2),0,inf);",
             [0.5 * np.sqrt(np.pi / k)], tol=1e-9)
    elif kind == 7:
        c = rng.uniform(0.2, 0.8)
        case("D01", f"integral-waypoint-{i}",
             f"y=integral(@(x)1./sqrt(abs(x-{fmt(c)})),0,1,"
             f"'Waypoints',{fmt(c)});",
             [2 * np.sqrt(c) + 2 * np.sqrt(1 - c)], tol=1e-7)
    elif kind == 8:
        case("D01", f"integral-arrayvalued-{i}",
             f"y=integral(@(x)[x;x.^2;exp(x)],{fmt(a)},{fmt(b)},"
             "'ArrayValued',true);",
             [(b ** 2 - a ** 2) / 2, (b ** 3 - a ** 3) / 3,
              np.exp(b) - np.exp(a)], tol=1e-9)
    elif kind == 9:
        case("D01", f"quadgk-err-{i}",
             f"[q,e]=quadgk(@(x)exp(-x),{fmt(a)},{fmt(b)});"
             " y=[q;double(e>=0)];",
             [np.exp(-a) - np.exp(-b), 1.0], tol=1e-9)
    elif kind == 10:
        fn = ["quad", "quadl"][i % 2]
        case("D01", f"{fn}-fcnt-{i}",
             f"[q,fc]={fn}(@(x)sin(x),0,pi); y=[q;double(fc>0)];",
             [2.0, 1.0], tol=1e-8)
    else:
        case("D01", f"integral-tol-{i}",
             f"y=integral(@(x)exp(-x.^2),{fmt(a)},{fmt(b)},"
             "'AbsTol',1e-13,'RelTol',1e-13);",
             [sp_quad(lambda x: np.exp(-x * x), a, b)[0]], tol=1e-10)

for i in range(150):
    kind = i % 10
    a = rng.uniform(0.2, 1.5)
    if kind == 0:
        case("D01", f"integral2-xy-{i}",
             f"y=integral2(@(x,y)x.*y,0,{fmt(a)},0,{fmt(a)});",
             [a ** 4 / 4], tol=1e-9)
    elif kind == 1:
        case("D01", f"integral2-funbound-{i}",
             f"y=integral2(@(x,y)x.*y,0,{fmt(a)},0,@(x)x);",
             [a ** 4 / 8], tol=1e-9)
    elif kind == 2:
        case("D01", f"integral2-method-{i}",
             f"y=integral2(@(x,y)exp(x+y),0,{fmt(a)},0,{fmt(a)},"
             f"'Method','{'tiled' if i % 20 else 'iterated'}');",
             [(np.exp(a) - 1) ** 2], tol=1e-8)
    elif kind == 3:
        case("D01", f"integral3-{i}",
             f"y=integral3(@(x,y,z)x.*y.*z,0,{fmt(a)},0,{fmt(a)},0,{fmt(a)});",
             [a ** 6 / 8], tol=1e-9)
    elif kind == 4:
        case("D01", f"quad2d-err-{i}",
             f"[q,e]=quad2d(@(x,y)x.*y,0,{fmt(a)},0,{fmt(a)});"
             " y=[q;double(e>=0)];",
             [a ** 4 / 4, 1.0], tol=1e-9)
    elif kind == 5:
        case("D01", f"dblquad-{i}",
             f"y=dblquad(@(x,y)x.*y,0,{fmt(a)},0,{fmt(a)});",
             [a ** 4 / 4], tol=1e-8)
    elif kind == 6:
        case("D01", f"triplequad-{i}",
             f"y=triplequad(@(x,y,z)x.*y.*z,0,{fmt(a)},0,{fmt(a)},0,{fmt(a)});",
             [a ** 6 / 8], tol=1e-8)
    elif kind == 7:
        case("D01", f"quadv-{i}",
             f"y=quadv(@(x)[x;x.^2],0,{fmt(a)});",
             [a ** 2 / 2, a ** 3 / 3], tol=1e-9)
    elif kind == 8:
        case("D01", f"integral2-sing-{i}",
             "y=integral2(@(x,y)1./sqrt(x+y),0,1,0,1);",
             [4.0 / 3.0 * (2 ** 1.5 - 2)], tol=1e-7)
    else:
        case("D01", f"integral2-inf-{i}",
             "y=integral2(@(x,y)exp(-x.^2-y.^2),-inf,inf,-inf,inf);",
             [np.pi], tol=1e-8)

for i in range(100):
    kind = i % 4
    n = int(rng.integers(3, 30))
    x = np.sort(rng.uniform(0, 5, n))
    Y = rng.normal(0, 1, (n, 3))
    xs = "[" + " ".join(fmt(v) for v in x) + "]"
    Ys = "[" + ";".join(" ".join(fmt(v) for v in row) for row in Y) + "]"
    if kind == 0:
        case("D01", f"trapz-x-{i}", f"y=trapz({xs},{Ys}); y=y';",
             np.trapz(Y, x, axis=0), tol=1e-10)
    elif kind == 1:
        case("D01", f"cumtrapz-x-{i}", f"y=cumtrapz({xs},{Ys}); y=y(:);",
             np.vstack([np.zeros((1, 3)),
                        np.cumsum((Y[1:] + Y[:-1]) / 2 *
                                  np.diff(x)[:, None], axis=0)]
                       ).ravel(order="F"), tol=1e-10)
    elif kind == 2:
        dim = 1 + (i % 2)
        case("D01", f"trapz-dim{dim}-{i}", f"y=trapz({Ys},{dim}); y=y(:);",
             np.trapz(Y, axis=dim - 1).ravel(order="F"), tol=1e-10)
    else:
        case("D01", f"trapz-unit-{i}", f"y=trapz({Ys}); y=y';",
             np.trapz(Y, axis=0), tol=1e-10)

# ---- D01 ODE solvers vs analytic solutions ----
NONSTIFF = ["ode45", "ode23", "ode113", "ode78", "ode89"]
for i in range(200):
    solver = NONSTIFF[i % len(NONSTIFF)]
    kind = i % 5
    lam = rng.uniform(0.3, 3.0)
    T = rng.uniform(0.5, 2.0)
    tight = "odeset('RelTol',1e-10,'AbsTol',1e-12)"
    if kind == 0:
        case("D01", f"{solver}-decay-{i}",
             f"[t,y]={solver}(@(t,y)-{fmt(lam)}*y,[0 {fmt(T)}],1,{tight});"
             " y=y(end);",
             [np.exp(-lam * T)], tol=1e-7)
    elif kind == 1:
        case("D01", f"{solver}-logistic-{i}",
             f"[t,y]={solver}(@(t,y){fmt(lam)}*y.*(1-y),[0 {fmt(T)}],0.2,"
             f"{tight}); y=y(end);",
             [1.0 / (1.0 + 4.0 * np.exp(-lam * T))], tol=1e-7)
    elif kind == 2:
        w = rng.uniform(0.5, 3.0)
        case("D01", f"{solver}-osc-{i}",
             f"[t,y]={solver}(@(t,y)[y(2);-{fmt(w * w)}*y(1)],[0 {fmt(T)}],"
             f"[0;1],{tight}); y=y(end,:)';",
             [np.sin(w * T) / w, np.cos(w * T)], tol=1e-7)
    elif kind == 3:
        ts = np.linspace(0, T, 9)
        tss = "[" + " ".join(fmt(v) for v in ts) + "]"
        case("D01", f"{solver}-tspanpts-{i}",
             f"[t,y]={solver}(@(t,y)-{fmt(lam)}*y,{tss},1,{tight}); y=y';",
             np.exp(-lam * ts), tol=1e-7)
    else:
        case("D01", f"{solver}-backward-{i}",
             f"[t,y]={solver}(@(t,y)-{fmt(lam)}*y,[{fmt(T)} 0],"
             f"{fmt(np.exp(-lam * T))},{tight}); y=y(end);",
             [1.0], tol=1e-7)

STIFF = ["ode15s", "ode23s", "ode23t", "ode23tb"]
for i in range(120):
    solver = STIFF[i % len(STIFF)]
    kind = i % 3
    lam = rng.uniform(10.0, 1000.0)
    tight = "odeset('RelTol',1e-9,'AbsTol',1e-12)"
    if kind == 0:
        case("D01", f"{solver}-stiffdecay-{i}",
             f"[t,y]={solver}(@(t,y)-{fmt(lam)}*y,[0 1],1,{tight});"
             " y=y(end);",
             [np.exp(-lam)], tol=1e-6)
    elif kind == 1:
        # Prothero-Robinson: exact y = cos(t)
        case("D01", f"{solver}-pr-{i}",
             f"[t,y]={solver}(@(t,y)-{fmt(lam)}*(y-cos(t))-sin(t),"
             f"[0 1],1,{tight}); y=y(end);",
             [np.cos(1.0)], tol=1e-6)
    else:
        case("D01", f"ode15i-core-{i}",
             f"[t,y]=ode15i(@(t,y,yp)yp+{fmt(lam / 100.0)}*y,[0 1],1,"
             f"{fmt(-lam / 100.0)}); y=y(end);",
             [np.exp(-lam / 100.0)], tol=1e-5)

for i in range(150):
    kind = i % 10
    lam = rng.uniform(0.5, 2.0)
    if kind == 0:
        c = rng.uniform(0.2, 0.8)
        case("D01", f"event-terminal-{i}",
             f"[t,y,te,ye,ie]=ode45(@(t,y)-{fmt(lam)}*y,[0 5],1,"
             f"odeset('Events',@(t,y)deal(y-{fmt(c)},1,0),"
             "'RelTol',1e-10,'AbsTol',1e-12)); y=[te;ye;ie];",
             [-np.log(c) / lam, c, 1.0], tol=1e-7)
    elif kind == 1:
        d = [1, -1, 0][i % 3]
        case("D01", f"event-direction{d}-{i}",
             "[t,y,te,ye,ie]=ode45(@(t,y)[y(2);-y(1)],[0 7],[0;1],"
             f"odeset('Events',@(t,y)deal(y(1),0,{d}),"
             "'RelTol',1e-10,'AbsTol',1e-12)); y=[numel(te);te(:)];",
             [1, 2 * np.pi] if d == 1 else
             ([1, np.pi] if d == -1 else [2, np.pi, 2 * np.pi]), tol=1e-7)
    elif kind == 2:
        tq = rng.uniform(0.1, 0.9)
        case("D01", f"deval-{i}",
             f"sol=ode45(@(t,y)-{fmt(lam)}*y,[0 1],1,"
             "odeset('RelTol',1e-10,'AbsTol',1e-12));"
             f" [y,yp]=deval(sol,{fmt(tq)}); y=[y;yp];",
             [np.exp(-lam * tq), -lam * np.exp(-lam * tq)], tol=1e-7)
    elif kind == 3:
        case("D01", f"odextend-{i}",
             f"sol=ode45(@(t,y)-{fmt(lam)}*y,[0 0.5],1);"
             f" sol=odextend(sol,@(t,y)-{fmt(lam)}*y,1); y=deval(sol,1);",
             [np.exp(-lam)], tol=1e-5)
    elif kind == 4:
        rt = 10.0 ** rng.uniform(-9, -4)
        case("D01", f"odeset-roundtrip-{i}",
             f"o=odeset('RelTol',{fmt(rt)},'AbsTol',1e-11,'MaxStep',0.25);"
             " y=[odeget(o,'RelTol');odeget(o,'abstol');"
             "odeget(o,'MaxStep');odeget(o,'InitialStep',0.01)];",
             [rt, 1e-11, 0.25, 0.01], tol=1e-12)
    elif kind == 5:
        case("D01", f"odeset-merge-{i}",
             "o1=odeset('RelTol',1e-6,'MaxStep',0.5);"
             " o2=odeset('AbsTol',1e-9); o3=odeset(o1,o2);"
             " y=[odeget(o3,'RelTol');odeget(o3,'AbsTol');"
             "odeget(o3,'MaxStep')];",
             [1e-6, 1e-9, 0.5], tol=1e-12)
    elif kind == 6:
        case("D01", f"maxstep-{i}",
             "[t,y]=ode45(@(t,y)-y,[0 1],1,odeset('MaxStep',0.1,"
             "'Refine',1)); y=double(max(diff(t))<=0.1000001);",
             [1.0])
    elif kind == 7:
        case("D01", f"mass-const-{i}",
             f"o=odeset('Mass',{fmt(lam)});"
             " [t,y]=ode15s(@(t,y)-y,[0 1],1,o); y=y(end);",
             [np.exp(-1.0 / lam)], tol=1e-3)
    elif kind == 8:
        case("D01", f"nonnegative-{i}",
             "[t,y]=ode45(@(t,y)-10*y,[0 2],1,"
             "odeset('NonNegative',1)); y=double(min(y)>=-1e-12);",
             [1.0])
    else:
        case("D01", f"sol-fields-core-{i}",
             "sol=ode45(@(t,y)-y,[0 1],1);"
             " y=[sol.x(1);sol.x(end);sol.y(1);"
             "double(strcmp(sol.solver,'ode45'))];",
             [0.0, 1.0, 1.0, 1.0], tol=1e-12)

# ---- D01 BVP / DDE / PDE vs analytic ----
for i in range(80):
    kind = i % 5
    solver = "bvp4c" if i % 2 else "bvp5c"
    if kind == 0:
        case("D01", f"{solver}-sin-{i}",
             f"sol={solver}(@(x,y)[y(2);-y(1)],@(ya,yb)[ya(1);yb(1)-1],"
             "bvpinit(linspace(0,pi/2,5),[0 1]));"
             " y=deval(sol,pi/4); y=y(1);",
             [np.sin(np.pi / 4)], tol=1e-4)
    elif kind == 1:
        case("D01", f"{solver}-exp-{i}",
             f"sol={solver}(@(x,y)[y(2);y(1)],@(ya,yb)[ya(1)-1;yb(1)-exp(1)],"
             "bvpinit(linspace(0,1,5),[1 1])); y=deval(sol,0.5); y=y(1);",
             [np.exp(0.5)], tol=1e-5)
    elif kind == 2:
        case("D01", f"bvpinit-fun-{i}",
             "s=bvpinit(linspace(0,1,5),@(x)[x.^2;2*x]); y=s.y(1,:)';",
             [0, 1 / 16, 1 / 4, 9 / 16, 1.0], tol=1e-12)
    elif kind == 3:
        case("D01", f"bvpset-roundtrip-{i}",
             "o=bvpset('RelTol',1e-7,'AbsTol',1e-9);"
             " y=[bvpget(o,'RelTol');bvpget(o,'AbsTol')];",
             [1e-7, 1e-9], tol=1e-12)
    else:
        case("D01", f"{solver}-poly-{i}",
             f"sol={solver}(@(x,y)[y(2);2],@(ya,yb)[ya(1);yb(1)-1],"
             "bvpinit(linspace(0,1,5),[0 0])); y=deval(sol,0.5); y=y(1);",
             [0.25], tol=1e-6)

for i in range(80):
    kind = i % 4
    if kind == 0:
        # y'=-y(t-1), y=1 for t<=0: y=1-t on [0,1], (t-2)^2/2-1/2 on [1,2]
        tq = rng.uniform(0.05, 1.95)
        want = 1 - tq if tq <= 1 else (tq - 2) ** 2 / 2 - 0.5
        case("D01", f"dde23-steps-{i}",
             "sol=dde23(@(t,y,Z)-Z(:,1),1,1,[0 2],"
             "ddeset('RelTol',1e-10,'AbsTol',1e-12));"
             f" y=deval(sol,{fmt(tq)});",
             [want], tol=1e-7)
    elif kind == 1:
        case("D01", f"dde23-twolags-{i}",
             "sol=dde23(@(t,y,Z)-Z(:,1)-Z(:,2),[1 2],1,[0 1],"
             "ddeset('RelTol',1e-10,'AbsTol',1e-12)); y=deval(sol,1);",
             [-1.0], tol=1e-7)
    elif kind == 2:
        case("D01", f"dde23-histfun-{i}",
             "sol=dde23(@(t,y,Z)-Z(:,1),1,@(t)1,[0 1],"
             "ddeset('RelTol',1e-10,'AbsTol',1e-12)); y=deval(sol,0.5);",
             [0.5], tol=1e-7)
    else:
        # heat eigenmode sin(pi x) exp(-pi^2 t), loose spatial tolerance
        case("D01", f"pdepe-heat-{i}",
             "sol=pdepe(0,@(x,t,u,DuDx)deal(1,DuDx,0),@(x)sin(pi*x),"
             "@(xl,ul,xr,ur,t)deal(ul,0,ur,0),linspace(0,1,21),[0 0.1]);"
             " y=sol(end,11);",
             [np.exp(-np.pi ** 2 * 0.1)], tol=3e-2)

# ---- D02 ode15i with an odeset options struct (doc-assumed) ----
for i in range(30):
    kind = i % 3
    lam = rng.uniform(0.5, 2.0)
    if kind == 0:
        opt = "odeset('RelTol',1e-9,'AbsTol',1e-12)"
    elif kind == 1:
        opt = f"odeset('InitialSlope',{fmt(-lam)})"
    else:
        opt = "odeset('MaxStep',0.2)"
    case("D02", f"ode15i-options-{i}",
         f"[t,y]=ode15i(@(t,y,yp)yp+{fmt(lam)}*y,[0 1],1,{fmt(-lam)},"
         f"{opt}); y=y(end);",
         [np.exp(-lam)], tol=1e-6)

# ---- D03 implicit solvers: Mass as function of t or y (oracle) ----
for i in range(40):
    solver = STIFF[i % len(STIFF)]
    kind = i % 3
    if kind == 0:
        # (1+t) y' = -y  =>  y(1) = 1/2
        case("D03", f"{solver}-mass-t-{i}",
             f"o=odeset('Mass',@(t,y)1+t);"
             f" [t,y]={solver}(@(t,y)-y,[0 1],1,o); y=y(end);",
             [0.5], tol=1e-5)
    elif kind == 1:
        # (1+y) y' = -y  =>  ln y + y = 0 at t=1
        want = brentq(lambda v: np.log(v) + v, 1e-9, 2.0)
        case("D03", f"{solver}-mass-y-{i}",
             f"o=odeset('Mass',@(t,y)1+y);"
             f" [t,y]={solver}(@(t,y)-y,[0 1],1,o); y=y(end);",
             [want], tol=1e-5)
    else:
        # diag(1+t, 1) y' = -y  =>  y(1) = [1/2; exp(-1)]
        case("D03", f"{solver}-mass-mat-{i}",
             f"o=odeset('Mass',@(t,y)diag([1+t 1]));"
             f" [t,y]={solver}(@(t,y)-y,[0 1],[1;1],o); y=y(end,:)';",
             [0.5, np.exp(-1.0)], tol=1e-5)

# ---- D04 singular Mass DAE in ode15s/ode23t (doc-assumed) ----
for i in range(30):
    solver = "ode15s" if i % 2 else "ode23t"
    lam = rng.uniform(0.5, 2.0)
    # y1' = -lam*y1 + y2, 0 = y1 + y2 - 1  =>  y1' = -(lam+1) y1 + 1
    y1 = (1 - np.exp(-(lam + 1))) / (lam + 1)
    case("D04", f"{solver}-dae-{i}",
         f"o=odeset('Mass',[1 0;0 0],'MassSingular','yes');"
         f" [t,y]={solver}(@(t,y)[-{fmt(lam)}*y(1)+y(2);y(1)+y(2)-1],"
         "[0 1],[0;1],o); y=y(end,:)';",
         [y1, 1 - y1], tol=1e-5)

# ---- D05 vector-valued multiple events (doc-assumed) ----
for i in range(30):
    lam = rng.uniform(0.5, 1.5)
    case("D05", f"events-vector-{i}",
         f"[t,y,te,ye,ie]=ode45(@(t,y)-{fmt(lam)}*y,[0 5],1,"
         "odeset('Events',@(t,y)deal([y-0.5;y-0.25],[0;0],[0;0]),"
         "'RelTol',1e-10,'AbsTol',1e-12)); y=[numel(te);te(:);ie(:)];",
         [2, np.log(2) / lam, np.log(4) / lam, 1, 2], tol=1e-7)

# ---- D06 quadgk complex waypoints / contour (doc-assumed) ----
for i in range(20):
    kind = i % 2
    if kind == 0:
        # 1/z from 1 to -1 via i: i*pi
        case("D06", f"quadgk-contour-{i}",
             "q=quadgk(@(z)1./z,1,-1,'Waypoints',1i);"
             " y=[real(q);imag(q)];",
             [0.0, np.pi], tol=1e-8)
    else:
        # exp(z) from 0 to 1 via i: exp(1)-1 regardless of path
        case("D06", f"quadgk-contour-exp-{i}",
             "q=quadgk(@(z)exp(z),0,1,'Waypoints',1i);"
             " y=[real(q);imag(q)];",
             [np.e - 1, 0.0], tol=1e-8)

# ---- D07 bvp4c/bvp5c unknown parameters (doc-assumed) ----
for i in range(20):
    solver = "bvp4c" if i % 2 else "bvp5c"
    # y'' = -p y, y(0)=0, y(1)=0, y'(0)=1  =>  p = pi^2
    case("D07", f"{solver}-unknown-param-{i}",
         f"sol={solver}(@(x,y,p)[y(2);-p*y(1)],"
         "@(ya,yb,p)[ya(1);yb(1);ya(2)-1],"
         "bvpinit(linspace(0,1,10),[0 1],10)); y=sol.parameters;",
         [np.pi ** 2], tol=1e-4)

# ---- D08 dde23 sol event fields + ddeget (doc-assumed) ----
for i in range(30):
    kind = i % 3
    if kind == 0:
        case("D08", f"dde-sol-xe-{i}",
             "sol=dde23(@(t,y,Z)-Z(:,1),1,1,[0 2],"
             "ddeset('Events',@(t,y)deal(y-0.5,1,0))); y=sol.xe;",
             [0.5], tol=1e-7)
    elif kind == 1:
        case("D08", f"dde-sol-ye-ie-{i}",
             "sol=dde23(@(t,y,Z)-Z(:,1),1,1,[0 2],"
             "ddeset('Events',@(t,y)deal(y-0.5,1,0)));"
             " y=[sol.ye;sol.ie];",
             [0.5, 1.0], tol=1e-7)
    else:
        case("D08", f"ddeget-{i}",
             "o=ddeset('RelTol',1e-7); y=ddeget(o,'RelTol');",
             [1e-7], tol=1e-12)

# ---- D09 sol structure fields (doc-assumed) ----
for i in range(30):
    kind = i % 3
    solver = NONSTIFF[i % len(NONSTIFF)]
    if kind == 0:
        case("D09", f"sol-idata-{i}",
             f"sol={solver}(@(t,y)-y,[0 1],1);"
             " y=double(isfield(sol,'idata'));",
             [1.0])
    elif kind == 1:
        case("D09", f"sol-stats-absent-{i}",
             f"sol={solver}(@(t,y)-y,[0 1],1);"
             " y=double(isfield(sol,'stats'));",
             [0.0])
    else:
        case("D09", f"sol-yp-absent-{i}",
             f"sol={solver}(@(t,y)-y,[0 1],1);"
             " y=double(isfield(sol,'yp'));",
             [0.0])

if __name__ == "__main__":
    by = Counter(c for c, *_ in MISMATCHES)
    print(f"cases={CASES} elements={ELEMENTS} mismatches={len(MISMATCHES)}")
    pref = Counter((c, "-".join(l.split("-")[:2]).split(":")[0]
                    .rstrip("0123456789"))
                   for c, l, *_ in MISMATCHES)
    for (cls, pf), cnt in sorted(pref.items()):
        print(cls, pf, cnt)
    for cls in sorted(by):
        print(cls, by[cls])
        ex = [m for m in MISMATCHES if m[0] == cls][:8]
        for _, label, got, want in ex:
            print("   ", label, "got", str(got)[:130], "want", str(want)[:130])
