#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for warranty1018.m (manufacturer
warranty design: joint warranty length W and price p,
step 1018).

The .m script prices each menu W by the closed-form
maximiser and gets claim counts from closed forms
(cumulative hazard, incomplete gamma, geometric
series) plus a discretised renewal convolution at
h = 0.002.  This witness reuses none of those routes:

* price: ternary search on profit over p for every
  (policy, W), no first-order condition;
* minimal-repair claims: numerical quadrature of the
  hazard rate h(t) = (beta/eta) (t/eta)^(beta-1);
* pro-rata rebate fraction: quadrature of
  (1 - t/W) f(t) in density form;
* renewing replacements: Monte Carlo of the restart
  process (fresh W after every claim);
* non-renewing replacements: Monte Carlo of the
  replacement process inside the original W, plus a
  five-times-finer renewal grid (h = 0.001, numpy
  dot products) -- the .m convolution is a
  discretisation, so policy-3 fields are compared at
  5e-4 relative, everything else at 1e-6 (the script
  prints %.10g);
* fragility scenarios rebuilt from the quadrature
  hazard and ternary price search.

Ordering assertions are read off the recomputed
numbers: policy 1 wins overall with an interior
unique optimum, all four policies coincide at W = 0,
renewing wording at W = 5 shuts the product down
while non-renewing still earns, the largest regret
comes from misreading the demand pull, and shape
misreading costs under 0.25% of profit because the
optimum is flat.
"""
import math
import os
import subprocess
import sys

import numpy as np
from scipy.integrate import quad
from scipy.special import gamma as Gamma

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))

MU, BETA0 = 4.0, 2.2
C0, CR_REPAIR, CR_REPL = 400.0, 120.0, 380.0
A, B, G0, TAU = 60000.0, 55.0, 7000.0, 1.5
MENU = [0.25 * j for j in range(21)]

checks = 0


def ok(cond, label):
    global checks
    checks += 1
    if not cond:
        raise AssertionError(label)


def close(got, want, label, tol=1e-6):
    ok(abs(got - want) <= tol * max(1.0, abs(want)),
       f"{label}: printed {got} vs witness {want}")


def eta_of(beta):
    return MU / Gamma(1.0 + 1.0 / beta)


def cdf(W, beta):
    e = eta_of(beta)
    return 1.0 - math.exp(-(W / e) ** beta) if W > 0 else 0.0


def claims_minrepair(W, beta):
    """Quadrature of the hazard rate."""
    if W == 0:
        return 0.0
    e = eta_of(beta)
    val, _ = quad(lambda t: (beta / e) * (t / e) ** (beta - 1.0),
                  0.0, W)
    return val


def rebate_frac(W, beta):
    """Quadrature of (1 - t/W) f(t), density form."""
    if W == 0:
        return 0.0
    e = eta_of(beta)

    def f(t):
        return (beta / e) * (t / e) ** (beta - 1.0) \
            * math.exp(-(t / e) ** beta)

    val, _ = quad(lambda t: (1.0 - t / W) * f(t), 0.0, W)
    return val


def renewal_fine(beta, h=0.001):
    """Renewal function on the menu, fine grid."""
    e = eta_of(beta)
    K = int(round(5.0 / h))
    t = np.arange(1, K + 1) * h
    Fv = 1.0 - np.exp(-(t / e) ** beta)
    fk = np.diff(np.concatenate(([0.0], Fv)))
    mv = np.zeros(K + 1)
    for k in range(1, K + 1):
        mv[k] = Fv[k - 1] + fk[:k] @ mv[k - 1::-1]
    return {W: mv[int(round(W / h))] for W in MENU}


M_FINE = renewal_fine(BETA0)


def policy_terms(pol, W, beta=BETA0, claim=1.0):
    """(alpha, bc, claims, warranty cost at price p
    handled by caller for policy 2)."""
    if pol == 1:
        cl = claims_minrepair(W, beta)
        return 1.0, C0 + claim * CR_REPAIR * cl, cl
    if pol == 2:
        cl = rebate_frac(W, beta)
        return 1.0 - claim * cl, C0, cl
    if pol == 3:
        cl = M_FINE[W]
        return 1.0, C0 + claim * CR_REPL * cl, cl
    F = cdf(W, beta)
    cl = F / (1.0 - F)
    return 1.0, C0 + claim * CR_REPL * cl, cl


def best_price(alpha, bc, K):
    """Ternary search on profit over p; shutdown at 0."""
    # Vertex of the concave profit quadratic lies below
    # choke + break-even; search past both so a shutdown
    # case still reports its unconstrained vertex price.
    lo, hi = 0.0, K / B + bc / alpha

    def profit(p):
        return (K - B * p) * (alpha * p - bc)

    for _ in range(200):
        m1 = lo + (hi - lo) / 3.0
        m2 = hi - (hi - lo) / 3.0
        if profit(m1) < profit(m2):
            lo = m1
        else:
            hi = m2
    p = 0.5 * (lo + hi)
    if K - B * p <= 0.0:
        return p, 0.0, alpha * p - bc, 0.0
    return p, K - B * p, alpha * p - bc, profit(p)


def table(pol, beta=BETA0, G=G0, claim=1.0):
    rows = {}
    for W in MENU:
        alpha, bc, cl = policy_terms(pol, W, beta, claim)
        K = A + G * (1.0 - math.exp(-W / TAU))
        p, D, margin, profit = best_price(alpha, bc, K)
        wcost = cl * p if pol == 2 else bc - C0
        rows[W] = dict(p=p, D=D, margin=margin,
                       profit=profit, claims=cl,
                       wcost=wcost)
    return rows


def mc_claims(W, renewing, n=400000, seed=1018):
    """Monte Carlo expected replacements per unit."""
    rng = np.random.default_rng(seed)
    e = eta_of(BETA0)
    counts = np.zeros(n, dtype=int)
    if renewing:
        alive = np.ones(n, dtype=bool)
        while alive.any():
            life = e * rng.weibull(BETA0, size=int(alive.sum()))
            failed = life < W
            idx = np.flatnonzero(alive)
            counts[idx[failed]] += 1
            alive[idx[~failed]] = False
    else:
        elapsed = np.zeros(n)
        active = np.ones(n, dtype=bool)
        while active.any():
            idx = np.flatnonzero(active)
            life = e * rng.weibull(BETA0, size=len(idx))
            elapsed[idx] += life
            hit = elapsed[idx] < W
            counts[idx[hit]] += 1
            active[idx[~hit]] = False
    mean = counts.mean()
    se = counts.std(ddof=1) / math.sqrt(n)
    return mean, se


def main():
    out = subprocess.run(
        [sys.executable, "taraz_cli.py",
         "samples/ie-course/warranty1018.m"],
        cwd=ROOT, capture_output=True, text=True,
        timeout=300)
    ok(out.returncode == 0,
       f"taraz_cli exit {out.returncode}: {out.stderr}")

    lines = {}
    n_numbers = 0
    for line in out.stdout.strip().splitlines():
        toks = line.split()
        lines.setdefault(toks[0], []).append(toks)
        for tok in toks:
            try:
                float(tok)
                n_numbers += 1
            except ValueError:
                pass
    print(f"printed numbers: {n_numbers}")

    tabs = {pol: table(pol) for pol in (1, 2, 3, 4)}
    best = {}
    for pol in (1, 2, 3, 4):
        tol = 5e-4 if pol == 3 else 1e-6
        ranked = sorted(tabs[pol].items(),
                        key=lambda kv: -kv[1]["profit"])
        best[pol] = ranked[0][0]
        toks = lines["POLICY"][pol - 1]
        ok(int(toks[1]) == pol, f"policy {pol} label")
        f = dict(zip(toks[2::2], toks[3::2]))
        ok(float(f["bestW"]) == ranked[0][0],
           f"policy {pol} bestW")
        row = ranked[0][1]
        for key in ("p", "D", "margin", "profit",
                    "claims", "wcost"):
            close(float(f[key]), row[key],
                  f"policy {pol} {key}", tol)
        ok(float(f["secondW"]) == ranked[1][0],
           f"policy {pol} secondW")
        close(float(f["secondProfit"]),
              ranked[1][1]["profit"],
              f"policy {pol} secondProfit", tol)
        close(float(f["Fbest"]), cdf(ranked[0][0], BETA0),
              f"policy {pol} Fbest")
        ok(ranked[0][1]["profit"] > ranked[1][1]["profit"],
           f"policy {pol} optimum unique")
        ok(0.0 < ranked[0][0] < 5.0,
           f"policy {pol} optimum interior")

    # Named menu points.
    seen = 0
    for toks in lines["NAMED"]:
        pol, W = int(toks[1]), float(toks[3])
        f = dict(zip(toks[2::2], toks[3::2]))
        tol = 5e-4 if pol == 3 else 1e-6
        close(float(f["profit"]), tabs[pol][W]["profit"],
              f"NAMED {pol} W={W} profit", tol)
        close(float(f["p"]), tabs[pol][W]["p"],
              f"NAMED {pol} W={W} p", tol)
        close(float(f["D"]), tabs[pol][W]["D"],
              f"NAMED {pol} W={W} D", tol)
        seen += 1
    ok(seen == 20, "20 NAMED lines")
    ok(len({tabs[pol][0.0]["profit"] for pol in tabs}) == 1,
       "all policies coincide at W=0")
    ok(tabs[1][best[1]]["profit"]
       > max(tabs[pol][best[pol]]["profit"]
             for pol in (2, 3, 4)),
       "policy 1 wins overall")
    ok(tabs[4][5.0]["profit"] == 0.0
       and tabs[3][5.0]["profit"] > 3.0e6,
       "renewing W=5 shutdown, non-renewing earns")

    # Flatness line.
    ftoks = lines["FLAT"][0]
    f = dict(zip(ftoks[1::2], ftoks[2::2]))
    close(float(f["minus"]), tabs[1][1.75]["profit"],
          "FLAT minus")
    close(float(f["best"]), tabs[1][2.0]["profit"],
          "FLAT best")
    close(float(f["plus"]), tabs[1][2.25]["profit"],
          "FLAT plus")
    close(float(f["wholeYearBest"]),
          max(tabs[1][W]["profit"]
              for W in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0)),
          "FLAT wholeYearBest")
    close(float(f["noWarranty"]), tabs[1][0.0]["profit"],
          "FLAT noWarranty")

    # Fragility scenarios, policy 1.
    scen = [(BETA0, G0, 1.0), (1.4, G0, 1.0),
            (3.0, G0, 1.0), (BETA0, G0 / 2, 1.0),
            (BETA0, 2 * G0, 1.0), (BETA0, G0, 0.7),
            (BETA0, G0, 0.5)]
    regrets = []
    for s, (beta, G, claim) in enumerate(scen, start=1):
        rows = {}
        for W in MENU:
            alpha, bc, _ = policy_terms(1, W, beta, claim)
            K = A + G * (1.0 - math.exp(-W / TAU))
            rows[W] = best_price(alpha, bc, K)[3]
        bw = max(rows, key=rows.get)
        toks = lines["SCEN"][s - 1]
        ok(int(toks[1]) == s, f"scen {s} label")
        f = dict(zip(toks[2::2], toks[3::2]))
        ok(float(f["bestW"]) == bw, f"scen {s} bestW")
        close(float(f["bestProfit"]), rows[bw],
              f"scen {s} bestProfit")
        close(float(f["baseWProfit"]), rows[2.0],
              f"scen {s} baseWProfit")
        close(float(f["regret"]), rows[bw] - rows[2.0],
              f"scen {s} regret")
        regrets.append(rows[bw] - rows[2.0])
    ok(regrets[0] == 0.0, "base regret zero")
    ok(max(regrets) == regrets[4],
       "largest regret is demand-pull double")
    ok(regrets[1] < 0.0025 * tabs[1][2.0]["profit"]
       and regrets[2] < 0.0025 * tabs[1][2.0]["profit"],
       "shape misreading regret under 0.25% of profit")

    # Contract-wording trap.
    ctoks = lines["CROSS"][0]
    f = dict(zip(ctoks[1::2], ctoks[2::2]))
    W3, p3 = best[3], tabs[3][best[3]]["p"]
    ok(float(f["nonrenewW"]) == W3, "CROSS nonrenewW")
    close(float(f["nonrenewP"]), p3, "CROSS nonrenewP",
          5e-4)
    close(float(f["nonrenewProfit"]),
          tabs[3][W3]["profit"], "CROSS nonrenewProfit",
          5e-4)
    F3 = cdf(W3, BETA0)
    bc_ren = C0 + CR_REPL * F3 / (1.0 - F3)
    K3 = A + G0 * (1.0 - math.exp(-W3 / TAU))
    close(float(f["renewSameProfit"]),
          (K3 - B * p3) * (p3 - bc_ren),
          "CROSS renewSameProfit", 5e-4)
    close(float(f["renewReoptProfit"]),
          tabs[4][best[4]]["profit"],
          "CROSS renewReoptProfit")
    close(float(f["W5nonrenew"]), tabs[3][5.0]["profit"],
          "CROSS W5nonrenew", 5e-4)
    close(float(f["W5renew"]), 0.0, "CROSS W5renew")
    close(float(f["W5renewMargin"]),
          tabs[4][5.0]["margin"], "CROSS W5renewMargin")
    close(float(f["W5renewClaims"]),
          tabs[4][5.0]["claims"], "CROSS W5renewClaims")
    close(float(f["W5nonrenewClaims"]),
          tabs[3][5.0]["claims"],
          "CROSS W5nonrenewClaims", 5e-4)

    # Monte Carlo claim counts, both replacement
    # wordings, at the optimum and at W = 5.
    for W, renewing, exact in (
            (best[3], False, tabs[3][best[3]]["claims"]),
            (5.0, False, tabs[3][5.0]["claims"]),
            (best[4], True, tabs[4][best[4]]["claims"]),
            (5.0, True, tabs[4][5.0]["claims"])):
        mean, se = mc_claims(W, renewing)
        ok(abs(mean - exact) < 4.0 * se + 2e-4,
           f"MC claims W={W} renewing={renewing}: "
           f"{mean} vs {exact} (se {se})")

    # Identities line.
    itoks = lines["IDENT"][0]
    f = dict(zip(itoks[1::2], itoks[2::2]))
    H = claims_minrepair(2.0, BETA0)
    close(float(f["H"]), H, "IDENT H")
    close(float(f["neglog"]),
          -math.log(1.0 - cdf(2.0, BETA0)), "IDENT neglog")
    F2 = cdf(2.0, BETA0)
    close(float(f["geo"]), F2 / (1.0 - F2), "IDENT geo")
    close(float(f["Fover1mF"]), F2 / (1.0 - F2),
          "IDENT Fover1mF")
    intF, _ = quad(lambda t: cdf(t, BETA0), 0.0, 2.0)
    close(float(f["intF"]), intF, "IDENT intF", 1e-6)
    close(float(f["intR"]), 2.0 - intF, "IDENT intR")
    close(float(f["sum"]), 2.0, "IDENT sum", 1e-6)
    close(float(f["eta"]), eta_of(BETA0), "IDENT eta")
    close(float(f["F2"]), F2, "IDENT F2")

    print(f"PASS {checks}/{checks}")


if __name__ == "__main__":
    main()
