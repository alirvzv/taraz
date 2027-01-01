#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 589: Financial portfolio D1-D8 catalogue closure.

Independent references written here: SLSQP quadratic programs for
group/ratio/conditional-budget/turnover-Sharpe cases, brute-force
subset enumeration for the conditional budget, the analytic
diagonal optimum for the 30-asset cardinality case, and a plain
scipy MILP for the large CVaR cardinality case.  Unverifiable or
unbuilt remainders stay expectedFailure pins (no-paren
construction, dot-method syntax, plotFrontier Parent axes,
Scenarios property access, TrackingError solving, large
conditional budget for Portfolio).
"""
import itertools
import math
import unittest

import numpy as np
from scipy.optimize import linprog, milp, minimize, LinearConstraint
from scipy.optimize import Bounds

import mr

NEW = ("setGroups addGroups setGroupRatio addGroupRatio getGroups "
       "getGroupRatio setConditionalBudget "
       "simulateNormalScenariosByData "
       "simulateNormalScenariosByMoments addEquality addInequality "
       "setSolver setSolverMINLP getEquality getInequality "
       "getOneWayTurnover setTrackingPort setTrackingError "
       "plotFrontier").split()
REJECTED = ("estimatePortCVaR maxSharpePortfolio "
            "efficientFrontierWeights setRiskFreeRate "
            "getRiskFreeRate setAssetMean setAssetCovar "
            "portfolioReturn estimateVaR "  # Gholam step1508: portfolioRisk built by a later step, stale REJECTED entry removed
            "estimateCVaR frontierPortfolios getConditionalBudget "
            "getInitPort getAssetList getProbabilityLevel "
            "getTurnover getMinMaxNumAssets").split()
MU = np.array([0.05, 0.10, 0.12, 0.18])
SIG = np.array([[0.0064, 0.00408, 0.00192, 0.0],
                [0.00408, 0.0289, 0.0204, 0.0119],
                [0.00192, 0.0204, 0.0576, 0.0336],
                [0.0, 0.0119, 0.0336, 0.1225]])


def env(src):
    return mr.run_source(src).env


def lit(x):
    x = np.atleast_2d(np.asarray(x, dtype=float))
    if x.size == 0:
        return "[]"
    return "[" + ";".join(
        " ".join(repr(float(v)) for v in row) for row in x) + "]"


def col(x):
    return lit(np.asarray(x, dtype=float).reshape(-1, 1))


BASE = (f"p=Portfolio('AssetMean',{col(MU)},'AssetCovar',"
        f"{lit(SIG)});p=setDefaultConstraints(p);")


def qp_ref(extra_cons=(), ret_target=None, turnover=None,
           init=None):
    n = len(MU)
    cons = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0,
             "jac": lambda w: np.ones(n)}]
    for A, b in extra_cons:
        cons.append({"type": "ineq",
                     "fun": lambda w, A=A, b=b: b - A @ w,
                     "jac": lambda w, A=A: -A})
    if ret_target is not None:
        cons.append({"type": "ineq",
                     "fun": lambda w: MU @ w - ret_target,
                     "jac": lambda w: MU})
    if turnover is not None:
        cons.append({
            "type": "ineq",
            "fun": lambda w: turnover
            - np.sum(np.abs(w - init))})
    res = minimize(lambda w: w @ SIG @ w, np.full(n, 1.0 / n),
                   jac=lambda w: 2 * SIG @ w, method="SLSQP",
                   bounds=[(0, None)] * n, constraints=cons,
                   options={"maxiter": 500, "ftol": 1e-14})
    return res


class TestCompat589(unittest.TestCase):
    def test_names_and_help(self):
        for n in NEW:
            self.assertIn(n, mr.BUILTINS, n)
            example = mr.BUILTIN_HELP[n].split("مثال:")[-1].strip()
            e = env(example)
            self.assertIn("s", e, n)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS, n)

    def test_d1_object_protocol(self):
        e = env(BASE + "c=class(p); i1=isa(p,'Portfolio');"
                "i2=isa(p,'PortfolioCVaR'); o=isobject(p);"
                "pr=properties(p); me=methods(p);"
                "ln=length(p); sz=size(p); em=isempty(p);"
                "g=get(p,'NumAssets');")
        self.assertEqual(e["c"], "Portfolio")
        self.assertEqual(float(e["i1"].ravel()[0]), 1.0)
        self.assertEqual(float(e["i2"].ravel()[0]), 0.0)
        self.assertEqual(float(e["o"].ravel()[0]), 1.0)
        props = [e["pr"].data[i][0] for i in range(e["pr"].shape[0])]
        self.assertIn("GroupMatrix", props)
        self.assertIn("ConditionalUpperBudget", props)
        self.assertNotIn("Class", props)
        meths = [e["me"].data[i][0] for i in range(e["me"].shape[0])]
        for m in ("setGroups", "plotFrontier", "setSolver"):
            self.assertIn(m, meths)
        self.assertEqual(float(e["ln"].ravel()[0]), 1.0)
        self.assertTrue(np.allclose(e["sz"], [[1, 1]]))
        self.assertEqual(float(e["em"].ravel()[0]), 0.0)
        self.assertEqual(float(e["g"].ravel()[0]), 4.0)
        # shortcuts + copy constructor + value semantics
        e = env("p=Portfolio('mean',[0.1;0.2],'covar',"
                "diag([0.01 0.02]),'budget',1,'lb',0);"
                "q=Portfolio(p,'Name','x'); s=q.Name; t=p.Name;")
        self.assertEqual(e["s"], "x")
        self.assertEqual(np.asarray(e["t"]).size, 0)
        # disp carries the class header
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mr.run_source(BASE + "disp(p);")
        self.assertIn("Portfolio with properties:",
                      buf.getvalue())

    def test_d2_group_and_ratio(self):
        G = np.array([[1.0, 1, 0, 0]])
        e = env(BASE + f"p=setGroups(p,{lit(G)},[],0.35);"
                "w=estimateFrontierLimits(p,'Min');"
                "[Gm,lo,hi]=getGroups(p);")
        w = np.asarray(e["w"], dtype=float).ravel()
        ref = qp_ref(extra_cons=[(G, np.array([0.35]))])
        group_fun = ref.fun
        self.assertAlmostEqual(w @ SIG @ w, ref.fun, places=9)
        self.assertLessEqual(G @ w, 0.35 + 1e-9)
        self.assertTrue(np.allclose(e["Gm"], G))
        self.assertEqual(np.asarray(e["lo"]).size, 0)
        # addGroups stacks with Inf fill (documented example shape)
        e = env(BASE + "p=setGroups(p,[1 1 0 0],[],0.3);"
                "p=addGroups(p,[0 0 1 1],0.2);"
                "[Gm,lo,hi]=getGroups(p);")
        self.assertTrue(np.allclose(e["lo"], [[-np.inf], [0.2]]))
        self.assertTrue(np.allclose(e["hi"], [[0.3], [np.inf]]))
        # ratio: w1 <= 0.5*(w2+w3+w4)
        GA = np.array([[1.0, 0, 0, 0]])
        GB = np.array([[0.0, 1, 1, 1]])
        e = env(BASE + f"p=setGroupRatio(p,{lit(GA)},{lit(GB)},"
                "[],0.5);w=estimateFrontierLimits(p,'Min');")
        w = np.asarray(e["w"], dtype=float).ravel()
        ref = qp_ref(extra_cons=[(GA - 0.5 * GB, np.array([0.0]))])
        self.assertAlmostEqual(w @ SIG @ w, ref.fun, places=9)
        self.assertLessEqual(w[0], 0.5 * np.sum(w[1:]) + 1e-9)
        # constructor property form
        e = env(f"p=Portfolio('AssetMean',{col(MU)},'AssetCovar',"
                f"{lit(SIG)},'GroupMatrix',{lit(G)},"
                "'UpperGroup',0.35);p=setDefaultConstraints(p);"
                "w=estimateFrontierLimits(p,'Min');")
        w2 = np.asarray(e["w"], dtype=float).ravel()
        self.assertAlmostEqual(w2 @ SIG @ w2, group_fun,
                               places=7)

    def test_d2_conditional_budget(self):
        alpha, beta = 0.25, 0.65
        e = env(BASE + f"p=setConditionalBudget(p,{alpha},{beta});"
                "w=estimateFrontierLimits(p,'Min');"
                "ok=checkFeasibility(p,w);")
        w = np.asarray(e["w"], dtype=float).ravel()
        above = w >= alpha - 1e-9
        self.assertLessEqual(np.sum(w[above]), beta + 1e-7)
        self.assertEqual(float(e["ok"].ravel()[0]), 1.0)
        # brute-force reference over subsets with SLSQP
        best = np.inf
        n = len(MU)
        for r in range(n + 1):
            for I in itertools.combinations(range(n), r):
                cons = []
                A = np.zeros((1, n))
                if I:
                    A[0, list(I)] = 1.0
                    cons.append((A, np.array([beta])))
                bounds = []
                for i in range(n):
                    if i in I:
                        bounds.append((alpha, None))
                    else:
                        bounds.append((0, alpha))
                res = minimize(
                    lambda x: x @ SIG @ x, np.full(n, 0.25),
                    jac=lambda x: 2 * SIG @ x, method="SLSQP",
                    bounds=bounds,
                    constraints=[{"type": "eq",
                                  "fun": lambda x: np.sum(x) - 1,
                                  "jac": lambda x: np.ones(n)}]
                    + [{"type": "ineq",
                        "fun": lambda x, A=A, b=b: b - A @ x,
                        "jac": lambda x, A=A: -A}
                       for A, b in cons],
                    options={"maxiter": 300, "ftol": 1e-14})
                if res.success:
                    ww = res.x
                    ab = ww >= alpha - 1e-9
                    if np.sum(ww[ab]) <= beta + 1e-7:
                        best = min(best, res.fun)
        self.assertAlmostEqual(w @ SIG @ w, best, places=7)

    def test_d3_simulate(self):
        src = ("rng(42);p=PortfolioCVaR();"
               "p=simulateNormalScenariosByMoments(p,"
               "[0.05;0.1;0.12],diag([0.01 0.02 0.03]),4000);"
               "S=getScenarios(p);")
        e1 = env(src)
        e2 = env(src)
        S1 = np.asarray(e1["S"], dtype=float)
        self.assertEqual(S1.shape, (4000, 3))
        self.assertTrue(np.array_equal(S1, np.asarray(e2["S"])))
        self.assertTrue(np.allclose(S1.mean(axis=0),
                                    [0.05, 0.1, 0.12], atol=0.01))
        # by data: NaN rows dropped by default, prices converted
        data = np.array([[0.01, 0.02], [np.nan, 0.01],
                         [0.03, -0.01], [0.02, 0.02],
                         [-0.01, 0.0], [0.0, 0.01]])
        e = env("rng(3);p=PortfolioMAD();"
                f"p=simulateNormalScenariosByData(p,{lit(data)},"
                "500);s=p.NumScenarios;n=p.NumAssets;")
        self.assertEqual(float(e["s"].ravel()[0]), 500.0)
        self.assertEqual(float(e["n"].ravel()[0]), 2.0)
        prices = 100 * np.cumprod(1 + np.vstack(
            [np.zeros(2), data[~np.isnan(data).any(axis=1)]]),
            axis=0)
        e = env("rng(3);p=PortfolioCVaR();"
                f"p=simulateNormalScenariosByData(p,{lit(prices)},"
                "200,'DataFormat','prices');s=p.NumScenarios;")
        self.assertEqual(float(e["s"].ravel()[0]), 200.0)
        with self.assertRaises(Exception):
            env("p=Portfolio();"
                "p=simulateNormalScenariosByMoments(p,[0.1],"
                "[0.01],10);")

    def test_d4_add_solver_costs(self):
        e = env(BASE + "p=setEquality(p,[1 0 0 0],0.2);"
                "p=addEquality(p,[0 1 0 0],0.3);"
                "p=addInequality(p,[0 0 1 1],0.6);"
                "[A,b]=getEquality(p);[Ai,bi]=getInequality(p);"
                "w=estimateFrontierLimits(p,'Min');")
        self.assertTrue(np.allclose(e["b"], [[0.2], [0.3]]))
        w = np.asarray(e["w"], dtype=float).ravel()
        self.assertAlmostEqual(w[0], 0.2, places=8)
        self.assertAlmostEqual(w[1], 0.3, places=8)
        # setCosts: negative allowed, scalar expansion, getCosts
        e = env(BASE + "p=setCosts(p,-0.001,0.002);"
                "[bc,sc]=getCosts(p);")
        self.assertTrue(np.allclose(e["bc"], -0.001))
        self.assertTrue(np.allclose(e["sc"], 0.002))
        # vehicleCostmap dispatch untouched
        e = env("m=vehicleCostmap(zeros(4,4));"
                "setCosts(m,[0.5 0.5],1);s=getCosts(m,[0.5 0.5]);")
        self.assertIn("s", e)
        # solver storage + validation + documented defaults
        e = env(BASE + "p=setSolver(p,'quadprog');"
                "t=p.solverType;o=p.solverOptions;")
        self.assertEqual(e["t"], "quadprog")
        e = env("p=PortfolioCVaR();p=setSolver(p,'TrustRegionCP',"
                "'MaxIterations',50);o=p.solverOptions;"
                "s=o.MaxIterations;g=o.AbsoluteGapTolerance;")
        self.assertEqual(float(e["s"].ravel()[0]), 50.0)
        self.assertAlmostEqual(float(e["g"].ravel()[0]), 1e-7)
        e = env(BASE + "p=setSolverMINLP(p,'OuterApproximation');"
                "s=p.solverTypeMINLP;o=p.solverOptionsMINLP;"
                "m=o.MaxIterations;")
        self.assertEqual(e["s"], "OuterApproximation")
        self.assertEqual(float(e["m"].ravel()[0]), 1000.0)
        with self.assertRaises(Exception):
            env(BASE + "p=setSolver(p,'TrustRegionCP');")
        with self.assertRaises(Exception):
            env(BASE + "p=setSolverMINLP(p,'quadprog');")

    def test_d5_sharpe_turnover_costs_negative(self):
        init = np.array([1.0, 0, 0, 0])
        e = env(BASE + f"p=setInitPort(p,{col(init)});"
                "p=setTurnover(p,0.5);"
                "w=estimateMaxSharpeRatio(p);"
                "[rsk,ret]=estimatePortMoments(p,w);")
        w = np.asarray(e["w"], dtype=float).ravel()
        self.assertTrue(np.all(np.isfinite(w)))
        self.assertLessEqual(np.sum(np.abs(w - init)),
                             0.5 + 1e-8)
        sharpe = float(e["ret"].ravel()[0]) / float(
            e["rsk"].ravel()[0])
        # reference: scan return targets with SLSQP
        best = -np.inf
        for t in np.linspace(0.051, 0.13, 80):
            ref = qp_ref(ret_target=t, turnover=0.5, init=init)
            if ref.success and MU @ ref.x >= t - 1e-9:
                best = max(best, (MU @ ref.x)
                           / math.sqrt(ref.fun))
        self.assertGreaterEqual(sharpe, best - 1e-6)
        # costs: finite and feasible
        e = env(BASE + f"p=setInitPort(p,{col(init)});"
                "p=setCosts(p,0.01,0.01);"
                "w=estimateMaxSharpeRatio(p,'Method','iterative',"
                "'TolX',1e-10);s=sum(w);")
        self.assertAlmostEqual(float(e["s"].ravel()[0]), 1.0,
                               places=8)
        # documented: max return below risk-free -> max-return w
        e = env("p=Portfolio('AssetMean',[-0.1;-0.2],"
                "'AssetCovar',diag([0.01 0.02]));"
                "p=setDefaultConstraints(p);"
                "w=estimateMaxSharpeRatio(p);")
        self.assertTrue(np.allclose(e["w"], [[1.0], [0.0]],
                                    atol=1e-8))

    def test_d6_plot_frontier(self):
        e = env(BASE + "[prsk,pret]=plotFrontier(p,6);")
        prsk = np.asarray(e["prsk"], dtype=float).ravel()
        pret = np.asarray(e["pret"], dtype=float).ravel()
        self.assertEqual(prsk.size, 6)
        self.assertTrue(np.all(np.diff(pret) >= -1e-9))
        e = env(BASE + "W=estimateFrontier(p,4);"
                "[prsk,pret]=plotFrontier(p,W);"
                "[r2,t2]=estimatePortMoments(p,W);")
        self.assertTrue(np.allclose(
            np.asarray(e["prsk"]).ravel(),
            np.asarray(e["r2"]).ravel(), atol=1e-12))
        e = env(BASE + "[prsk,pret]=plotFrontier(p,"
                "[0.3 0.1 0.2],[0.12 0.05 0.09]);")
        self.assertTrue(np.allclose(e["prsk"],
                                    [[0.1], [0.2], [0.3]]))
        self.assertTrue(np.allclose(e["pret"],
                                    [[0.05], [0.09], [0.12]]))

    def test_d7_large_cardinality(self):
        n = 30
        mu = np.linspace(0.03, 0.15, n)
        var = np.linspace(0.005, 0.05, n)
        e = env(f"p=Portfolio('AssetMean',{col(mu)},'AssetCovar',"
                f"diag({lit(var.reshape(1, -1))}));"
                "p=setDefaultConstraints(p);"
                "p=setMinMaxNumAssets(p,1,15);"
                "w=estimateFrontierLimits(p,'Min');")
        w = np.asarray(e["w"], dtype=float).ravel()
        self.assertEqual(w.shape, (30,))
        self.assertLessEqual(np.sum(np.abs(w) > 1e-9), 15)
        analytic = 1.0 / np.sum(1.0 / var[:15])
        self.assertAlmostEqual(float(np.sum(var * w ** 2)),
                               analytic, places=10)
        # CVaR large cardinality: exact MILP vs independent MILP
        rng = np.random.default_rng(7)
        T, n2 = 60, 24
        S = rng.normal(0.008, 0.05, size=(T, n2))
        alpha = 0.9
        e = env(f"p=PortfolioCVaR('Scenarios',{lit(S)},"
                f"'ProbabilityLevel',{alpha});"
                "p=setDefaultConstraints(p);"
                "p=setMinMaxNumAssets(p,1,8);"
                "w=estimateFrontierLimits(p,'Min');"
                "rsk=estimatePortRisk(p,w);")
        w = np.asarray(e["w"], dtype=float).ravel()
        self.assertLessEqual(np.sum(np.abs(w) > 1e-9), 8)
        # independent reference MILP
        nv = n2 + 1 + T + n2
        c = np.zeros(nv)
        c[n2] = 1.0
        c[n2 + 1:n2 + 1 + T] = 1.0 / ((1 - alpha) * T)
        rows, lo, hi = [], [], []
        r = np.zeros(nv); r[:n2] = 1; rows.append(r)
        lo.append(1); hi.append(1)
        for t in range(T):
            r = np.zeros(nv)
            r[:n2] = S[t]; r[n2] = 1; r[n2 + 1 + t] = 1
            rows.append(r); lo.append(0); hi.append(np.inf)
        for i in range(n2):
            r = np.zeros(nv); r[i] = 1; r[n2 + 1 + T + i] = -1
            rows.append(r); lo.append(-np.inf); hi.append(0)
        r = np.zeros(nv); r[n2 + 1 + T:] = 1; rows.append(r)
        lo.append(0); hi.append(8)
        integ = np.zeros(nv); integ[n2 + 1 + T:] = 1
        res = milp(c, integrality=integ,
                   bounds=Bounds(
                       np.concatenate([np.zeros(n2), [-np.inf],
                                       np.zeros(T + n2)]),
                       np.concatenate([np.ones(n2), [np.inf],
                                       np.full(T, np.inf),
                                       np.ones(n2)])),
                   constraints=LinearConstraint(
                       np.vstack(rows), lo, hi))
        self.assertAlmostEqual(float(e["rsk"].ravel()[0]),
                               res.fun, places=8)

    def test_d8_documented_defaults(self):
        e = env("p=Portfolio();p=setDefaultConstraints(p);"
                "n=p.NumAssets;ub=p.UpperBound;"
                "[lb,ub2]=getBounds(p);")
        self.assertEqual(float(e["n"].ravel()[0]), 1.0)
        self.assertEqual(np.asarray(e["ub"]).size, 0)
        self.assertEqual(np.asarray(e["ub2"]).size, 0)
        self.assertTrue(np.allclose(e["lb"], [[0.0]]))
        e = env("p=PortfolioCVaR();s=p.ProbabilityLevel;")
        self.assertEqual(np.asarray(e["s"]).size, 0)
        with self.assertRaises(Exception):
            env("p=PortfolioCVaR('Scenarios',"
                "[0.01 0.02;-0.01 0.03;0.02 -0.01]);"
                "p=setDefaultConstraints(p);"
                "w=estimateFrontierLimits(p,'Min');")
        # MissingData default false: NaN rows dropped
        e = env("p=Portfolio();p=estimateAssetMoments(p,"
                "[0.01 NaN;0.02 0.01;0.03 0.02;0.01 0.03]);"
                "[m,C]=getAssetMoments(p);")
        X = np.array([[0.02, 0.01], [0.03, 0.02], [0.01, 0.03]])
        self.assertTrue(np.allclose(
            e["m"], X.mean(axis=0).reshape(-1, 1)))
        self.assertTrue(np.allclose(
            e["C"], np.cov(X, rowvar=False, ddof=1)))

    def test_invalid_inputs(self):
        bad = [
            BASE + "p=setGroups(p,[1 1],[],0.5);",
            BASE + "p=setGroupRatio(p,[1 0 0 0],[0 1 1],[],0.5);",
            BASE + "p=setConditionalBudget(p,NaN,0.5);",
            BASE + "p=setConditionalBudget(p,0.1,-Inf);",
            BASE + "p=addEquality(p,[],0.5);",
            BASE + "p=setSolver(p,'nope');",
            "p=PortfolioCVaR();p=setSolver(p,'quadprog');",
            BASE + "w=estimateMaxSharpeRatio(p,'Method','x');",
            BASE + "[a,b]=plotFrontier(p,[0.1 0.2],[0.1]);",
            "p=PortfolioMAD();"
            "p=simulateNormalScenariosByMoments(p,[0.1;0.2],"
            "diag([0.01 0.02]),0);",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                env(src)

    # ---------- remainders ----------
    def test_pin_no_paren_construction(self):
        e = env("p=Portfolio;s=class(p);")
        self.assertEqual(e["s"], "Portfolio")

    @unittest.expectedFailure
    def test_pin_dot_method(self):
        e = env(BASE + "p=p.setGroups([1 1 0 0],[],0.5);"
                "s=p.UpperGroup;")
        self.assertEqual(float(e["s"].ravel()[0]), 0.5)

    @unittest.expectedFailure
    def test_pin_plot_parent(self):
        e = env(BASE + "[a,b]=plotFrontier(p,5,'Parent',[]);"
                "s=numel(a);")
        self.assertEqual(float(e["s"].ravel()[0]), 5.0)

    @unittest.expectedFailure
    def test_pin_scenarios_property_hidden(self):
        with self.assertRaises(Exception):
            env("p=PortfolioCVaR('Scenarios',[0.01 0.02;"
                "-0.01 0.03]);s=p.Scenarios;")

    @unittest.expectedFailure
    def test_pin_tracking_solving(self):
        e = env(BASE + "p=setTrackingPort(p,[0.25;0.25;0.25;"
                "0.25]);p=setTrackingError(p,0.05);"
                "w=estimateFrontierLimits(p,'Min');s=sum(w);")
        self.assertAlmostEqual(float(e["s"].ravel()[0]), 1.0)

    @unittest.expectedFailure
    def test_pin_large_conditional_portfolio(self):
        n = 20
        mu = np.linspace(0.03, 0.15, n)
        var = np.linspace(0.005, 0.05, n)
        e = env(f"p=Portfolio('AssetMean',{col(mu)},'AssetCovar',"
                f"diag({lit(var.reshape(1, -1))}));"
                "p=setDefaultConstraints(p);"
                "p=setConditionalBudget(p,0.1,0.6);"
                "w=estimateFrontierLimits(p,'Min');s=sum(w);")
        self.assertAlmostEqual(float(e["s"].ravel()[0]), 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
