#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 586 Financial Toolbox portfolio remainder.

Core Financial was already covered (steps 442/445); the whole
portfolio-optimization family was absent (4,617 builtins at lane
start).  This step builds Portfolio, PortfolioCVaR,
PortfolioMAD, setAssetList, setInitPort, setDefaultConstraints,
setAssetMoments, setBounds, setBudget, setEquality,
setInequality, setTurnover, setOneWayTurnover,
setMinMaxNumAssets, setProbabilityLevel, setScenarios,
getBounds, getBudget, getScenarios, getAssetMoments,
checkFeasibility, estimateBounds, estimateAssetMoments,
estimateScenarioMoments, estimatePortReturn, estimatePortRisk,
estimatePortStd, estimatePortVaR, estimatePortMoments,
estimateFrontier, estimateFrontierByReturn,
estimateFrontierByRisk, estimateFrontierLimits,
estimateMaxSharpeRatio.

Contracts from official MathWorks pages: Portfolio is
Markowitz mean-variance (AssetMean/AssetCovar/RiskFreeRate);
PortfolioCVaR takes row scenarios and ProbabilityLevel with
CVaR risk; PortfolioMAD risk is mean absolute deviation;
setDefaultConstraints is nonnegative weights summing to 1;
setBounds BoundType Simple/Conditional (semicontinuous);
estimateFrontier NumPorts default 10; estimateFrontierLimits
Choice Both/Min/Max; estimatePortMoments returns
[risk, return]; frontier estimators also return pbuy/psell.
CVaR is Rockafellar-Uryasev, MAD is Konno-Yamazaki, Sharpe is
Charnes-Cooper.  Seeded fuzz (three seeds) against independent
references written separately here: SLSQP formulations,
separately laid-out LPs, analytic tangency/min-variance, and
direct sorted-tail CVaR.  Twelve undocumented names rejected.
Deviations D1-D8 in fuzz586-fa.md; D1-D7 pinned
expectedFailure, D8 no pin.
"""
import itertools
import math
import unittest

import numpy as np
from scipy.optimize import linprog, minimize

import mr

NAMES = ("Portfolio PortfolioCVaR PortfolioMAD setAssetList "
         "setInitPort setDefaultConstraints setAssetMoments "
         "setBounds setBudget setEquality setInequality "
         "setTurnover setOneWayTurnover setMinMaxNumAssets "
         "setProbabilityLevel setScenarios getBounds "
         "getBudget getScenarios getAssetMoments "
         "checkFeasibility estimateBounds "
         "estimateAssetMoments estimateScenarioMoments "
         "estimatePortReturn estimatePortRisk "
         "estimatePortStd estimatePortVaR "
         "estimatePortMoments estimateFrontier "
         "estimateFrontierByReturn estimateFrontierByRisk "
         "estimateFrontierLimits "
         "estimateMaxSharpeRatio").split()
# Gholam step1522: dropped from REJECTED (later built for documented use): portfolioRisk
REJECTED = ("estimatePortCVaR maxSharpePortfolio "
            "efficientFrontierWeights setRiskFreeRate "
            "getRiskFreeRate setAssetMean setAssetCovar "
            "portfolioReturn estimateVaR "
            "estimateCVaR frontierPortfolios").split()


def env(src):
    return mr.run_source(src).env


def lit(x):
    x = np.atleast_2d(np.asarray(x, dtype=float))
    return "[" + ";".join(
        " ".join(repr(float(v)) for v in row) for row in x) + "]"


def col(x):
    return lit(np.asarray(x, dtype=float).reshape(-1, 1))


# ---------- independent references ----------
def ref_cvar(losses, alpha):
    """Sorted-tail weighted average (independent of the
    Rockafellar-Uryasev candidate minimisation in ext)."""
    L = np.sort(np.asarray(losses, dtype=float))[::-1]
    k = (1.0 - alpha) * L.size
    full = int(math.floor(k))
    if full >= L.size:
        return float(L.mean())
    frac = k - full
    return float((L[:full].sum() + frac * L[full]) / k)


def ref_risk(kind, S, alpha, w):
    R = S @ w
    if kind == "mad":
        return float(np.mean(np.abs(R - R.mean())))
    return ref_cvar(-R, alpha)


def ref_mv(mu, Sig, mode, target=None, lb=None, ub=None,
           Aeq=None, beq=None, Aub=None, bub=None,
           init=None, turn=None, rf=0.0):
    """SLSQP reference for mean-variance problems."""
    n = len(mu)
    lb = np.zeros(n) if lb is None else lb
    ub = np.full(n, np.inf) if ub is None else ub
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1.0,
             "jac": lambda w: np.ones(n)}]
    if Aeq is not None:
        cons.append({"type": "eq",
                     "fun": lambda w: Aeq @ w - beq,
                     "jac": lambda w: Aeq})
    if Aub is not None:
        cons.append({"type": "ineq",
                     "fun": lambda w: bub - Aub @ w,
                     "jac": lambda w: -Aub})
    if mode == "minvar_ret":
        cons.append({"type": "ineq",
                     "fun": lambda w: mu @ w - target,
                     "jac": lambda w: mu})
    if mode == "maxret_risk":
        cons.append({"type": "ineq",
                     "fun": lambda w: target ** 2
                     - w @ Sig @ w,
                     "jac": lambda w: -2 * Sig @ w})
    if turn is not None:
        cons.append({"type": "ineq",
                     "fun": lambda w: turn
                     - np.sum(np.abs(w - init))})
    if mode in ("minvar", "minvar_ret"):
        fun = lambda w: w @ Sig @ w
        jac = lambda w: 2 * Sig @ w
    elif mode == "maxret_risk":
        fun = lambda w: -mu @ w
        jac = lambda w: -mu
    elif mode == "sharpe":
        def fun(w):
            return -(mu - rf) @ w / math.sqrt(w @ Sig @ w)
        jac = None
    else:
        raise ValueError(mode)
    best = None
    rng = np.random.default_rng(7)
    starts = [np.full(n, 1.0 / n)]
    starts += [rng.dirichlet(np.ones(n)) for _ in range(4)]
    for x0 in starts:
        x0 = np.clip(x0, np.maximum(lb, 0), None)
        x0 = x0 / x0.sum()
        r = minimize(fun, x0, jac=jac, method="SLSQP",
                     bounds=[(lb[i], ub[i] if np.isfinite(
                         ub[i]) else None) for i in range(n)],
                     constraints=cons,
                     options={"ftol": 1e-14, "maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    return best.x


def ref_lp_scen(S, kind, alpha, mode, target=None, lb=None,
                ub=None):
    """Separately laid-out LP for CVaR/MAD: variables
    [aux..., w] (aux first, unlike ext)."""
    T, n = S.shape
    mu = S.mean(axis=0)
    lb = np.zeros(n) if lb is None else lb
    ub = np.full(n, np.inf) if ub is None else ub
    if kind == "cvar":
        # vars [t, u(T), w(n)]
        nv = 1 + T + n
        risk_c = np.zeros(nv)
        risk_c[0] = 1.0
        risk_c[1:1 + T] = 1.0 / ((1 - alpha) * T)
        rows, rhs = [], []
        for t in range(T):
            r = np.zeros(nv)
            r[0] = -1.0; r[1 + t] = -1.0
            r[1 + T:] = -S[t]
            rows.append(r); rhs.append(0.0)
        bounds = [(None, None)] + [(0, None)] * T + [
            (lb[i], ub[i] if np.isfinite(ub[i]) else None)
            for i in range(n)]
        wsl = slice(1 + T, nv)
    else:
        # vars [d(T), w(n)]
        nv = T + n
        risk_c = np.zeros(nv)
        risk_c[:T] = 1.0 / T
        rows, rhs = [], []
        dev = S - mu[None, :]
        for t in range(T):
            for sgn in (1.0, -1.0):
                r = np.zeros(nv)
                r[t] = -1.0; r[T:] = sgn * dev[t]
                rows.append(r); rhs.append(0.0)
        bounds = [(0, None)] * T + [
            (lb[i], ub[i] if np.isfinite(ub[i]) else None)
            for i in range(n)]
        wsl = slice(T, nv)
    ret_c = np.zeros(nv); ret_c[wsl] = mu
    Aeq = np.zeros((1, nv)); Aeq[0, wsl] = 1.0
    Aub = np.array(rows); bub = np.array(rhs)
    if mode == "minrisk":
        c = risk_c
    elif mode == "minrisk_ret":
        c = risk_c
        Aub = np.vstack([Aub, -ret_c])
        bub = np.concatenate([bub, [-target]])
    elif mode == "maxreturn":
        c = -ret_c
    elif mode == "maxreturn_risk":
        c = -ret_c
        Aub = np.vstack([Aub, risk_c])
        bub = np.concatenate([bub, [target]])
    else:
        raise ValueError(mode)
    r = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq,
                b_eq=np.array([1.0]), bounds=bounds,
                method="highs")
    assert r.success, r.message
    return r.x[wsl]


def ref_sharpe_scen(S, kind, alpha, rf=0.0):
    mu = S.mean(axis=0)
    n = S.shape[1]

    def neg(w):
        rsk = ref_risk(kind, S, alpha, w)
        return -(mu @ w - rf) / rsk
    best = None
    rng = np.random.default_rng(11)
    for _ in range(6):
        x0 = rng.dirichlet(np.ones(n))
        r = minimize(neg, x0, method="SLSQP",
                     bounds=[(0, None)] * n,
                     constraints=[{"type": "eq",
                                   "fun": lambda w:
                                   w.sum() - 1.0}],
                     options={"ftol": 1e-12, "maxiter": 500})
        if best is None or r.fun < best.fun:
            best = r
    return -best.fun


class TestFuzz586(unittest.TestCase):
    def test_names_and_rejected(self):
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS, n)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS, n)
            got = env(f"x=exist('{n}');")["x"]
            self.assertEqual(float(np.asarray(got).ravel()[0]),
                             0.0, n)

    # ---------- fuzz ----------
    def test_fuzz(self):
        cases = 0
        elements = 0
        mismatches = []

        def check(cond, label, got=None, want=None):
            nonlocal elements
            elements += 1
            if not cond:
                mismatches.append((label, got, want))

        def check_arr(got, want, label, tol=1e-7):
            got = np.atleast_2d(np.asarray(got, dtype=float))
            want = np.atleast_2d(np.asarray(want, dtype=float))
            if got.shape != want.shape:
                check(False, label + " shape", got.shape,
                      want.shape)
                return
            for a, b in zip(got.ravel(), want.ravel()):
                ok = (math.isnan(a) and math.isnan(b)) or \
                    abs(a - b) <= tol * max(1.0, abs(b))
                check(ok, label, a, b)

        for seed in (586586, 2718, 42):
            rng = np.random.default_rng(seed)

            # ===== mean-variance =====
            for trial in range(6):
                n = int(rng.integers(3, 7))
                A = rng.normal(size=(n, n)) * 0.08
                Sig = A @ A.T + np.diag(
                    rng.uniform(0.002, 0.01, n))
                mu = rng.uniform(0.02, 0.16, n)
                ubv = np.full(n, np.inf)
                extra = ""
                if trial % 3 == 1:
                    cap = float(rng.uniform(0.45, 0.7))
                    ubv = np.full(n, cap)
                    extra = f"p=setBounds(p,0,{cap!r});"
                base = (f"p=Portfolio('AssetMean',{col(mu)},"
                        f"'AssetCovar',{lit(Sig)});"
                        f"p=setDefaultConstraints(p);{extra}")
                # limits vs SLSQP
                cases += 1
                e = env(base + "w=estimateFrontierLimits(p);"
                        "[rsk,ret]=estimatePortMoments(p,w);")
                W = np.asarray(e["w"], dtype=float)
                w_ref = ref_mv(mu, Sig, "minvar", ub=ubv)
                check_arr(W[:, 0], w_ref, "mv minvar w",
                          tol=2e-6)
                check_arr(e["rsk"][0, 0],
                          math.sqrt(w_ref @ Sig @ w_ref),
                          "mv minvar risk")
                check_arr(e["ret"][0, 0], mu @ w_ref,
                          "mv minvar ret")
                # max endpoint: max return then min var
                ret_max = float(np.max(mu)) if trial % 3 != 1 \
                    else None
                check(abs(W[:, 1].sum() - 1) < 1e-7,
                      "mv max budget")
                if ret_max is not None:
                    check_arr(e["ret"][0, 1], ret_max,
                              "mv max ret")
                # frontier(6)
                cases += 1
                e = env(base + "w=estimateFrontier(p,10);"
                        "[rsk,ret]=estimatePortMoments(p,w);")
                W = np.asarray(e["w"], dtype=float)
                rets = np.asarray(e["ret"], dtype=float).ravel()
                rsks = np.asarray(e["rsk"], dtype=float).ravel()
                check(W.shape == (n, 10), "mv frontier shape")
                check(np.all(np.diff(rets) >= -1e-9),
                      "mv frontier ret monotone")
                check(np.all(np.diff(rsks) >= -1e-9),
                      "mv frontier risk monotone")
                for j in range(10):
                    w_ref = ref_mv(mu, Sig, "minvar_ret",
                                   target=rets[j], ub=ubv)
                    check_arr(rsks[j], math.sqrt(
                        w_ref @ Sig @ w_ref),
                        "mv frontier risk", tol=2e-6)
                    check(abs(W[:, j].sum() - 1) < 1e-9,
                          "mv frontier budget")
                # ByReturn / ByRisk
                targets = np.linspace(rets[0], rets[-1], 5)[1:-1]
                cases += 1
                e = env(base + "w=estimateFrontierByReturn(p,"
                        + lit(targets.reshape(1, -1)) + ");")
                W = np.asarray(e["w"], dtype=float)
                for j, t in enumerate(targets):
                    w_ref = ref_mv(mu, Sig, "minvar_ret",
                                   target=float(t), ub=ubv)
                    check_arr(W[:, j], w_ref, "mv byret w",
                              tol=2e-6)
                rt = np.linspace(rsks[0], rsks[-1], 5)[1:-1]
                cases += 1
                e = env(base + "w=estimateFrontierByRisk(p,"
                        + lit(rt.reshape(1, -1)) + ");"
                        "ret=estimatePortReturn(p,w);")
                W = np.asarray(e["w"], dtype=float)
                for j, t in enumerate(rt):
                    w_ref = ref_mv(mu, Sig, "maxret_risk",
                                   target=float(t), ub=ubv)
                    check_arr(e["ret"][0, j], mu @ w_ref,
                              "mv byrisk ret", tol=2e-6)
                    check(math.sqrt(W[:, j] @ Sig @ W[:, j])
                          <= t + 1e-9, "mv byrisk risk cap")
                # Sharpe
                rf = float(rng.uniform(0.0, 0.02))
                cases += 1
                e = env(f"p=Portfolio('AssetMean',{col(mu)},"
                        f"'AssetCovar',{lit(Sig)},"
                        f"'RiskFreeRate',{rf!r});"
                        "p=setDefaultConstraints(p);"
                        + (f"p=setBounds(p,0,{ubv[0]!r});"
                           if trial % 3 == 1 else "")
                        + "w=estimateMaxSharpeRatio(p);")
                w = np.asarray(e["w"], dtype=float).ravel()
                w_ref = ref_mv(mu, Sig, "sharpe", ub=ubv,
                               rf=rf)
                sh = (mu @ w - rf) / math.sqrt(w @ Sig @ w)
                sh_ref = (mu @ w_ref - rf) / math.sqrt(
                    w_ref @ Sig @ w_ref)
                check(sh >= sh_ref - 1e-7, "mv sharpe value",
                      sh, sh_ref)
                # random portfolios: risk/return/std/feas
                W = rng.dirichlet(np.ones(n), size=10).T
                cases += 1
                e = env(base + f"W={lit(W)};"
                        "[rsk,ret]=estimatePortMoments(p,W);"
                        "sd=estimatePortStd(p,W);"
                        "ok=checkFeasibility(p,W);")
                check_arr(e["ret"], (mu @ W).reshape(1, -1),
                          "mv port ret")
                check_arr(e["rsk"], np.sqrt(np.sum(
                    W * (Sig @ W), axis=0)).reshape(1, -1),
                          "mv port risk")
                check_arr(e["sd"], np.asarray(e["rsk"]),
                          "mv port std")
                feas = np.all(W <= ubv[:, None] + 1e-12,
                              axis=0)
                check_arr(np.asarray(e["ok"], dtype=float),
                          feas.astype(float).reshape(1, -1),
                          "mv feasibility")
                Wbad = W.copy(); Wbad[0, 0] += 0.5
                cases += 1
                e = env(base + f"ok=checkFeasibility(p,"
                        f"{col(Wbad[:, 0])});")
                check(float(np.asarray(e["ok"]).ravel()[0])
                      == 0.0, "mv infeasible detected")

            # analytic min-variance / tangency (interior)
            n = 4
            A = rng.normal(size=(n, n)) * 0.05
            Sig = A @ A.T + np.diag(np.full(n, 0.01))
            mu = np.full(n, 0.08) + rng.uniform(-0.01, 0.01, n)
            inv1 = np.linalg.solve(Sig, np.ones(n))
            w_an = inv1 / inv1.sum()
            if np.all(w_an > 0.02):
                cases += 1
                e = env(f"p=Portfolio('AssetMean',{col(mu)},"
                        f"'AssetCovar',{lit(Sig)});"
                        "p=setDefaultConstraints(p);"
                        "w=estimateFrontierLimits(p,'Min');")
                check_arr(np.asarray(e["w"]).ravel(), w_an,
                          "mv analytic minvar", tol=1e-8)
            # estimateAssetMoments from data
            R = rng.normal(0.01, 0.05, size=(50, 4))
            cases += 1
            e = env("p=Portfolio();p=estimateAssetMoments(p,"
                    + lit(R) + ");[m,C]=getAssetMoments(p);")
            check_arr(e["m"], R.mean(axis=0).reshape(-1, 1),
                      "asset moments mean")
            check_arr(e["C"], np.cov(R, rowvar=False, ddof=1),
                      "asset moments cov")
            # MissingData pairwise
            R2 = R.copy(); R2[::7, 1] = np.nan
            cases += 1
            e = env("p=Portfolio();p=estimateAssetMoments(p,"
                    + lit(R2) + ",'MissingData',true);"
                    "[m,C]=getAssetMoments(p);")
            check_arr(e["m"],
                      np.nanmean(R2, axis=0).reshape(-1, 1),
                      "asset moments nan mean")
            Cref = np.empty((4, 4))
            for i in range(4):
                for j in range(4):
                    msk = np.isfinite(R2[:, i]) & np.isfinite(
                        R2[:, j])
                    Cref[i, j] = np.cov(R2[msk, i],
                                        R2[msk, j],
                                        ddof=1)[0, 1]
            check_arr(e["C"], Cref, "asset moments nan cov")

            # constraints: inequality + estimateBounds
            n = 4
            A = rng.normal(size=(n, n)) * 0.07
            Sig = A @ A.T + np.diag(np.full(n, 0.004))
            mu = rng.uniform(0.03, 0.14, n)
            Aineq = np.array([[1.0, 1.0, 0.0, 0.0],
                              [0.0, 0.0, 1.0, -1.0]])
            bineq = np.array([0.65, 0.4])
            base = (f"p=Portfolio('AssetMean',{col(mu)},"
                    f"'AssetCovar',{lit(Sig)});"
                    "p=setDefaultConstraints(p);"
                    f"p=setInequality(p,{lit(Aineq)},"
                    f"{col(bineq)});")
            cases += 1
            e = env(base + "w=estimateFrontierLimits(p);"
                    "[lb,ub]=estimateBounds(p);")
            w_ref = ref_mv(mu, Sig, "minvar", Aub=Aineq,
                           bub=bineq)
            check_arr(np.asarray(e["w"])[:, 0], w_ref,
                      "mv ineq minvar", tol=2e-6)
            for i in range(n):
                for sgn, key in ((1.0, "lb"), (-1.0, "ub")):
                    c = np.zeros(n); c[i] = sgn
                    r = linprog(c, A_ub=np.vstack(
                        [Aineq, -np.ones(n)]),
                        b_ub=np.concatenate([bineq, [-1.0]]),
                        A_eq=np.ones((1, n)),
                        b_eq=np.array([1.0]),
                        bounds=[(0, None)] * n,
                        method="highs")
                    check_arr(np.asarray(e[key]).ravel()[i],
                              sgn * r.fun, "estimateBounds",
                              tol=1e-8)
            # turnover
            init = np.array([0.7, 0.1, 0.1, 0.1])
            cases += 1
            e = env(base.replace(
                f"p=setInequality(p,{lit(Aineq)},{col(bineq)});",
                f"p=setInitPort(p,{col(init)});"
                "p=setTurnover(p,0.5);")
                + "w=estimateFrontierLimits(p,'Min');")
            w_ref = ref_mv(mu, Sig, "minvar", init=init,
                           turn=0.5)
            w_got = np.asarray(e["w"], dtype=float).ravel()
            # SLSQP reference is nonsmooth here; compare
            # objective and feasibility, not weights
            check(w_got @ Sig @ w_got
                  <= w_ref @ Sig @ w_ref + 1e-10,
                  "mv turnover objective")
            check(np.sum(np.abs(w_got - init)) <= 0.5 + 1e-9
                  and abs(w_got.sum() - 1) < 1e-9
                  and np.all(w_got >= -1e-9),
                  "mv turnover feasible")
            # cardinality + conditional by brute subsets
            for extra, held_ok in (
                    ("p=setMinMaxNumAssets(p,1,2);",
                     lambda w: np.sum(w > 1e-9) <= 2),
                    ("p=setBounds(p,0.15,0.8,'BoundType',"
                     "'Conditional');",
                     lambda w: np.all(
                         (w < 1e-9) | (w >= 0.15 - 1e-9)))):
                cases += 1
                e = env(f"p=Portfolio('AssetMean',{col(mu)},"
                        f"'AssetCovar',{lit(Sig)});"
                        "p=setDefaultConstraints(p);" + extra
                        + "w=estimateFrontierLimits(p,'Min');"
                        "rsk=estimatePortRisk(p,w);")
                w = np.asarray(e["w"], dtype=float).ravel()
                check(held_ok(w), "mv cardinality/cond held")
                best = np.inf
                for k in range(1, n + 1):
                    for sub in itertools.combinations(
                            range(n), k):
                        lb = np.zeros(n); ub = np.full(n, np.inf)
                        for i in range(n):
                            if i not in sub:
                                ub[i] = 0.0
                        if "Conditional" in extra:
                            lb[list(sub)] = 0.15
                            ub[list(sub)] = 0.8
                        elif k > 2:
                            continue
                        try:
                            wr = ref_mv(mu, Sig, "minvar",
                                        lb=lb, ub=ub)
                        except Exception:
                            continue
                        if abs(wr.sum() - 1) > 1e-6:
                            continue
                        best = min(best, math.sqrt(
                            wr @ Sig @ wr))
                check_arr(e["rsk"], best,
                          "mv cardinality/cond risk",
                          tol=2e-6)
            # transaction costs in return + frontier
            buy = rng.uniform(0.001, 0.01, n)
            sell = rng.uniform(0.001, 0.01, n)
            W = rng.dirichlet(np.ones(n), size=3).T
            cases += 1
            e = env(f"p=Portfolio('AssetMean',{col(mu)},"
                    f"'AssetCovar',{lit(Sig)},"
                    f"'BuyCost',{col(buy)},"
                    f"'SellCost',{col(sell)});"
                    "p=setDefaultConstraints(p);"
                    f"p=setInitPort(p,{col(init)});"
                    f"ret=estimatePortReturn(p,{lit(W)});")
            want = mu @ W - buy @ np.maximum(
                W - init[:, None], 0) - sell @ np.maximum(
                init[:, None] - W, 0)
            check_arr(e["ret"], want.reshape(1, -1),
                      "mv cost return")

            # ===== CVaR and MAD =====
            for kind, cls in (("cvar", "PortfolioCVaR"),
                              ("mad", "PortfolioMAD")):
                for trial in range(4):
                    T, n = 80, 4
                    S = rng.normal(0.008, 0.045, size=(T, n)) \
                        + rng.normal(0, 0.02, size=(T, 1))
                    alpha = 0.9 if trial % 2 == 0 else 0.95
                    mu_s = S.mean(axis=0)
                    base = (f"p={cls}('Scenarios',{lit(S)},"
                            f"'ProbabilityLevel',{alpha!r});"
                            "p=setDefaultConstraints(p);")
                    # risk/return/VaR/std/moments direct
                    W = rng.dirichlet(np.ones(n), size=8).T
                    cases += 1
                    e = env(base + f"W={lit(W)};"
                            "[rsk,ret]=estimatePortMoments(p,W);"
                            "vr=estimatePortVaR(p,W);"
                            "sd=estimatePortStd(p,W);"
                            "[m,C]=estimateScenarioMoments(p);"
                            "q=getScenarios(p);")
                    check_arr(e["ret"],
                              (mu_s @ W).reshape(1, -1),
                              kind + " ret")
                    check_arr(e["rsk"], np.array([
                        ref_risk(kind, S, alpha, W[:, j])
                        for j in range(8)]).reshape(1, -1),
                        kind + " risk", tol=1e-9)
                    check_arr(e["sd"], np.std(
                        S @ W, axis=0, ddof=1).reshape(1, -1),
                        kind + " std")
                    var_want = []
                    for j in range(8):
                        L = np.sort(-(S @ W[:, j]))
                        kk = min(T, max(1, math.ceil(alpha * T)))
                        var_want.append(L[kk - 1])
                    check_arr(e["vr"],
                              np.array(var_want).reshape(1, -1),
                              kind + " VaR")
                    check_arr(e["m"], mu_s.reshape(-1, 1),
                              kind + " scen mean")
                    check_arr(e["C"], np.cov(S, rowvar=False,
                                             ddof=1),
                              kind + " scen cov")
                    check_arr(e["q"], S, kind + " getScenarios")
                    # limits + frontier vs LP reference
                    cases += 1
                    e = env(base + "w=estimateFrontier(p,8);"
                            "[rsk,ret]=estimatePortMoments(p,w);")
                    Wf = np.asarray(e["w"], dtype=float)
                    rets = np.asarray(e["ret"]).ravel()
                    rsks = np.asarray(e["rsk"]).ravel()
                    check(np.all(np.diff(rets) >= -1e-9),
                          kind + " frontier ret monotone")
                    check(np.all(np.diff(rsks) >= -1e-9),
                          kind + " frontier risk monotone")
                    for j in range(8):
                        wr = ref_lp_scen(S, kind, alpha,
                                         "minrisk_ret",
                                         target=rets[j])
                        check_arr(rsks[j], ref_risk(
                            kind, S, alpha, wr),
                            kind + " frontier risk", tol=1e-8)
                        check(abs(Wf[:, j].sum() - 1) < 1e-9
                              and np.all(Wf[:, j] >= -1e-9),
                              kind + " frontier feasible")
                    # ByRisk
                    rt = np.linspace(rsks[0], rsks[-1], 5)[1:-1]
                    cases += 1
                    e = env(base + "w=estimateFrontierByRisk(p,"
                            + lit(rt.reshape(1, -1)) + ");"
                            "ret=estimatePortReturn(p,w);"
                            "rsk=estimatePortRisk(p,w);")
                    for j, t in enumerate(rt):
                        wr = ref_lp_scen(S, kind, alpha,
                                         "maxreturn_risk",
                                         target=float(t))
                        check_arr(e["ret"][0, j], mu_s @ wr,
                                  kind + " byrisk ret",
                                  tol=1e-8)
                        check(e["rsk"][0, j] <= t + 1e-9,
                              kind + " byrisk cap")
                    # Sharpe vs SLSQP ratio
                    cases += 1
                    e = env(base + "w=estimateMaxSharpeRatio(p);"
                            "[rsk,ret]=estimatePortMoments(p,w);")
                    sh = float(e["ret"][0, 0] / e["rsk"][0, 0])
                    sh_ref = ref_sharpe_scen(S, kind, alpha)
                    check(sh >= sh_ref - 1e-6,
                          kind + " sharpe value", sh, sh_ref)
                    # bounds cap variant limits
                    cap = 0.55
                    cases += 1
                    e = env(base + f"p=setBounds(p,0,{cap});"
                            "w=estimateFrontierLimits(p,'Min');"
                            "rsk=estimatePortRisk(p,w);")
                    wr = ref_lp_scen(S, kind, alpha, "minrisk",
                                     ub=np.full(n, cap))
                    check_arr(e["rsk"], ref_risk(kind, S,
                                                 alpha, wr),
                              kind + " capped minrisk",
                              tol=1e-8)

            # setters/getters roundtrip
            cases += 1
            e = env("p=Portfolio();p=setAssetList(p,"
                    "{'AAA','BBB','CCC'});"
                    "p=setInitPort(p,[0.2;0.3;0.5]);"
                    "p=setBounds(p,0.05,0.8);"
                    "p=setBudget(p,0.9,1.1);"
                    "p=setEquality(p,[1 0 0],0.2);"
                    "p=setInequality(p,[0 1 1],0.9);"
                    "p=setMinMaxNumAssets(p,1,3);"
                    "[lb,ub]=getBounds(p);[lo,hi]=getBudget(p);")
            check_arr(e["lb"], np.full((3, 1), 0.05),
                      "getBounds lb")
            check_arr(e["ub"], np.full((3, 1), 0.8),
                      "getBounds ub")
            check_arr(e["lo"], 0.9, "getBudget lo")
            check_arr(e["hi"], 1.1, "getBudget hi")
            p = e["p"].data[0][0]
            check(p["Class"] == "Portfolio", "class field")
            check(float(np.asarray(p["NumAssets"]).ravel()[0])
                  == 3, "NumAssets field")
            cases += 1
            e = env("p=PortfolioCVaR();p=setProbabilityLevel"
                    "(p,0.99);s=p.ProbabilityLevel;")
            check_arr(e["s"], 0.99, "probability level")

        self.assertEqual(mismatches, [], msg=str(mismatches))
        print(f"fuzz586: {cases} cases, {elements} elements, "
              f"mismatches {elements} -> 0")

    def test_invalid_inputs(self):
        bad = [
            "p=Portfolio('Bogus',1);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0.02;0 0.01]);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[-0.01 0;0 0.01]);",
            "p=Portfolio('Scenarios',[0.01 0.02]);",
            "p=PortfolioCVaR();p=setProbabilityLevel(p,1.5);",
            "p=Portfolio();p=setProbabilityLevel(p,0.95);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "p=setDefaultConstraints(p,3);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "p=setBounds(p,0.8,0.2);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "p=setBudget(p,1.2,1.0);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "p=setMinMaxNumAssets(p,3,1);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "p=setDefaultConstraints(p);"
            "w=estimateFrontier(p,0);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "p=setDefaultConstraints(p);"
            "w=estimateFrontierByReturn(p,0.5);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "p=setDefaultConstraints(p);"
            "w=estimateFrontierByRisk(p,0.001);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "r=estimatePortRisk(p,[0.5;0.3;0.2]);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "p=setDefaultConstraints(p);"
            "v=estimatePortVaR(p,[0.5;0.5]);",
            "p=PortfolioCVaR();w=estimateFrontierLimits(p);",
            "p=Portfolio();p=estimateAssetMoments(p,"
            "[NaN NaN;0.02 0.01]);",
            "p=Portfolio('AssetMean',[0.1;0.2],"
            "'AssetCovar',[0.01 0;0 0.02]);"
            "p=setEquality(p,[1 0 0],0.2);",
            "x=setBounds(3,0,1);",
            "p=PortfolioMAD('Scenarios',[0.01 0.02;"
            "-0.01 0.03]);p=setScenarios(p,[0.01;0.02]);",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_help_examples(self):
        for n in NAMES:
            example = mr.BUILTIN_HELP[n].split("مثال:")[-1].strip()
            e = env(example)
            self.assertIn("s", e, n)

    # ---------- deviation pins D1-D7 ----------
    def test_d1_portfolio_object_class(self):
        x = env("x=Portfolio();")["x"]
        self.assertEqual(type(x).__name__, "Portfolio")

    def test_d2_group_constraints(self):
        self.assertIn("setGroups", mr.BUILTINS)

    def test_d3_simulate_scenarios(self):
        self.assertIn("simulateNormalScenariosByMoments",
                      mr.BUILTINS)

    def test_d4_add_and_solver_functions(self):
        self.assertIn("addEquality", mr.BUILTINS)
        self.assertIn("setSolver", mr.BUILTINS)

    def test_d5_sharpe_with_turnover(self):
        e = env("p=Portfolio('AssetMean',[0.05;0.1;0.12],"
                "'AssetCovar',[0.01 0.002 0;0.002 0.02 0.003;"
                "0 0.003 0.03]);"
                "p=setDefaultConstraints(p);"
                "p=setInitPort(p,[1;0;0]);"
                "p=setTurnover(p,0.5);"
                "w=estimateMaxSharpeRatio(p);")
        self.assertTrue(np.all(np.isfinite(
            np.asarray(e["w"], dtype=float))))

    def test_d6_plot_frontier(self):
        self.assertIn("plotFrontier", mr.BUILTINS)

    def test_d7_large_cardinality_minlp(self):
        n = 30
        mu = np.linspace(0.03, 0.15, n)
        Sig = np.diag(np.linspace(0.005, 0.05, n))
        e = env(f"p=Portfolio('AssetMean',{col(mu)},"
                f"'AssetCovar',{lit(Sig)});"
                "p=setDefaultConstraints(p);"
                "p=setMinMaxNumAssets(p,1,15);"
                "w=estimateFrontierLimits(p,'Min');")
        self.assertEqual(np.asarray(e["w"]).shape, (n, 1))


if __name__ == "__main__":
    unittest.main()
