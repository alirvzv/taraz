#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for common1028.m (component
commonality under a redesign budget, step 1028).

The .m script enumerates all 512 subsets and pools
demand through the V0 + rho*V1 algebra.  This witness
reuses neither route:

* subset choice: exact knapsack dynamic programming
  over integer redesign investments (thousand
  dollars), for the base optimum, every budget-curve
  point and every fragility scenario;
* pooled demand std: explicit covariance matrix
  sigma' R sigma with equicorrelation R, never the
  V0/V1 decomposition;
* break-even correlation rhoStar: brentq root-find
  on the saving-as-a-function-of-rho curve, never
  the .m closed form;
* pooling and service: Monte Carlo with a one-factor
  demand model (common factor sqrt(rho), idiosyncratic
  sqrt(1-rho)) checking the pooled std, the 95% cycle
  service of the common part's safety stock, and the
  expected shortage against sigma_LTD * L(z) with the
  normal loss function from scipy;
* greedy thumb rules rebuilt with sorted().

Ordering assertions are read off the recomputed
numbers: the optimum beats greedy-by-ratio and ties
greedy-by-saving on this data, commonalise-everything
is infeasible and captures under a third of the
optimum saving, exactly two families lose money by
commonalising, every family in the optimum survives
correlation 0.5, the budget curve is monotone with a
near-plateau from 60 to 70, and the largest fragility
regret comes from doubling the unit-cost penalty,
under which the held subset actually loses money.
"""
import math
import os
import subprocess
import sys

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))

SHARES = np.array([0.30, 0.24, 0.18, 0.13, 0.09, 0.06])
K, G = 6, 9
# Dtot, cv, c, pen, ld, lc, inv (k$)
DATA = [
    (12000, 0.55, 42, 0.04, 30, 45, 18),
    (8000, 0.80, 18, 0.10, 21, 35, 12),
    (20000, 0.25, 9, 0.06, 14, 28, 9),
    (5000, 1.10, 65, 0.15, 45, 60, 26),
    (15000, 0.40, 25, 0.03, 30, 40, 15),
    (3000, 0.90, 120, 0.20, 60, 75, 30),
    (25000, 0.18, 6, 0.08, 10, 21, 7),
    (9000, 0.65, 33, 0.07, 25, 38, 20),
    (6500, 0.50, 50, 0.05, 35, 50, 11),
]
F_SKU, IRATE, RHO0, BUDGET = 4000.0, 0.25, 0.10, 60
Z95 = norm.ppf(0.95)

checks = 0


def ok(cond, label):
    global checks
    checks += 1
    if not cond:
        raise AssertionError(label)


def close(got, exp, label):
    ok(math.isclose(got, exp, rel_tol=1e-7,
                    abs_tol=2e-3),
       f"{label}: printed {got} vs witness {exp}")


def family(g, rho=RHO0, cv_scale=1.0, pen_scale=1.0,
           lc_scale=1.0, z=Z95, f_sku=F_SKU):
    """Annual economics of family g via explicit
    covariance matrix.  Returns dict."""
    dtot, cv, c, pen, ld, lc, inv = DATA[g]
    cv = cv * cv_scale
    pen = pen * pen_scale
    lc = lc * lc_scale
    sig = cv * dtot * SHARES
    R = (1.0 - rho) * np.eye(K) + rho * np.ones((K, K))
    pooled = math.sqrt(float(sig @ R @ sig))
    cc = c * (1.0 + pen)
    ssd = z * float(sig.sum()) * math.sqrt(ld / 365.0)
    ssc = z * pooled * math.sqrt(lc / 365.0)
    costd = dtot * c + IRATE * c * ssd + K * f_sku
    costc = dtot * cc + IRATE * cc * ssc + f_sku
    return dict(dtot=dtot, cv=cv, c=c, pen=pen, ld=ld,
                lc=lc, inv=inv, sig=sig, pooled=pooled,
                ssd=ssd, ssc=ssc, costd=costd,
                costc=costc, save=costd - costc)


def knapsack(saves, budget):
    """Exact DP over integer investments.
    Returns (saving, mask, invest)."""
    dp = {0: (0.0, 0)}  # invest -> (saving, mask)
    for g in range(G):
        inv = DATA[g][6]
        for spent, (sav, mask) in list(dp.items()):
            ns, nspent = sav + saves[g], spent + inv
            if nspent <= budget and (
                    nspent not in dp
                    or ns > dp[nspent][0]):
                dp[nspent] = (ns, mask | (1 << g))
    best_inv = max(dp, key=lambda s: dp[s][0])
    sav, mask = dp[best_inv]
    return sav, mask, best_inv


def greedy(saves, key):
    order = sorted(range(G), key=key, reverse=True)
    mask = sav = inv = 0
    for g in order:
        if saves[g] > 0 and inv + DATA[g][6] <= BUDGET:
            mask |= 1 << g
            sav += saves[g]
            inv += DATA[g][6]
    return sav, mask, inv


def parse(out):
    rows = {}
    for line in out.strip().splitlines():
        toks = line.split()
        if not toks:
            continue
        label = toks[0]
        kv = {}
        i = 1
        # leading bare index for FAM/RULE/SCEN
        idx = None
        if label in ("FAM", "RULE", "SCEN"):
            idx = int(toks[1])
            i = 2
        elif label == "BUDGET":
            idx = float(toks[1])
            i = 2
        while i < len(toks):
            kv[toks[i]] = float(toks[i + 1])
            i += 2
        rows[(label, idx)] = kv
    return rows


def main():
    out = subprocess.run(
        [sys.executable,
         os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "common1028.m")],
        capture_output=True, text=True, cwd=ROOT)
    ok(out.returncode == 0,
       f"taraz exit {out.returncode}: {out.stderr[-500:]}")
    rows = parse(out.stdout)

    base = [family(g) for g in range(G)]
    saves = [f["save"] for f in base]

    # Family lines, every printed number.
    for g in range(G):
        r = rows[("FAM", g + 1)]
        f = base[g]
        for key, exp in [
                ("Dtot", f["dtot"]), ("cv", f["cv"]),
                ("c", f["c"]), ("pen", f["pen"]),
                ("ld", f["ld"]), ("lc", f["lc"]),
                ("inv", f["inv"]), ("save", f["save"]),
                ("ssd", f["ssd"]), ("ssc", f["ssc"]),
                ("costd", f["costd"]),
                ("costc", f["costc"]),
                ("saveRho0", family(g, rho=0.0)["save"]),
                ("saveRho1", family(g, rho=1.0)["save"])]:
            close(r[key], exp, f"FAM{g+1}.{key}")
        # rhoStar by brentq on save(rho), bracket from
        # the smallest rho with nonnegative pooled var.
        sig = f["sig"]
        v0 = float(sig @ sig)
        v1 = float(sig.sum()) ** 2 - v0
        rho_min = -v0 / v1 + 1e-9
        root = brentq(
            lambda rr: family(g, rho=rr)["save"],
            rho_min, 100.0, xtol=1e-12)
        close(r["rhoStar"], root, f"FAM{g+1}.rhoStar")

    # Optimum by DP.
    opt_sav, opt_mask, opt_inv = knapsack(saves, BUDGET)
    ded_total = sum(f["costd"] for f in base)
    r = rows[("OPT", None)]
    close(r["mask"], opt_mask, "OPT.mask")
    close(r["saving"], opt_sav, "OPT.saving")
    close(r["invest"], opt_inv, "OPT.invest")
    close(r["totalCost"], ded_total - opt_sav,
          "OPT.totalCost")
    close(r["dedicatedTotal"], ded_total,
          "OPT.dedicatedTotal")
    close(r["payback"], opt_inv * 1000.0 / opt_sav,
          "OPT.payback")
    close(r["nOpt"], bin(opt_mask).count("1"), "OPT.nOpt")

    # Thumb rules.
    gr_sav, gr_mask, gr_inv = greedy(
        saves, key=lambda g: saves[g] / DATA[g][6])
    gs_sav, gs_mask, gs_inv = greedy(
        saves, key=lambda g: saves[g])
    pos = [g for g in range(G) if saves[g] > 0]
    rules = [
        (0, 0.0, 0),
        (511, sum(saves), sum(d[6] for d in DATA)),
        (gr_mask, gr_sav, gr_inv),
        (gs_mask, gs_sav, gs_inv),
        (sum(1 << g for g in pos),
         sum(saves[g] for g in pos),
         sum(DATA[g][6] for g in pos)),
    ]
    for i, (mask, sav, inv) in enumerate(rules, 1):
        r = rows[("RULE", i)]
        close(r["mask"], mask, f"RULE{i}.mask")
        close(r["saving"], sav, f"RULE{i}.saving")
        close(r["invest"], inv, f"RULE{i}.invest")

    # Decomposition.
    chosen = [g for g in range(G) if opt_mask >> g & 1]
    purch = sum(DATA[g][0] * DATA[g][2] * DATA[g][3]
                for g in chosen)
    hold = sum(IRATE * (DATA[g][2] * base[g]["ssd"]
                        - DATA[g][2] * (1 + DATA[g][3])
                        * base[g]["ssc"])
               for g in chosen)
    sku = len(chosen) * (K - 1) * F_SKU
    r = rows[("DECOMP", None)]
    close(r["purchPen"], purch, "DECOMP.purchPen")
    close(r["holdSaved"], hold, "DECOMP.holdSaved")
    close(r["skuSaved"], sku, "DECOMP.skuSaved")
    close(r["saving"], -purch + hold + sku,
          "DECOMP.saving")

    # Budget curve by DP.
    curve = []
    for bud in [0, 10, 20, 30, 40, 50, 60, 70, 80, 92]:
        sav, mask, inv = knapsack(saves, bud)
        curve.append(sav)
        r = rows[("BUDGET", float(bud))]
        close(r["mask"], mask, f"BUDGET{bud}.mask")
        close(r["saving"], sav, f"BUDGET{bud}.saving")
        close(r["invest"], inv, f"BUDGET{bud}.invest")

    # Fragility scenarios by DP.
    scen_kw = [
        dict(), dict(rho=0.6), dict(rho=0.0),
        dict(cv_scale=0.6), dict(cv_scale=1.5),
        dict(pen_scale=2.0), dict(lc_scale=1.5),
        dict(z=norm.ppf(0.99)), dict(f_sku=F_SKU / 2),
    ]
    regrets = []
    helds = []
    for s, kw in enumerate(scen_kw, 1):
        ss = [family(g, **kw)["save"] for g in range(G)]
        sav, mask, _ = knapsack(ss, BUDGET)
        held = sum(ss[g] for g in chosen)
        regrets.append(sav - held)
        helds.append(held)
        r = rows[("SCEN", s)]
        close(r["optMask"], mask, f"SCEN{s}.optMask")
        close(r["optSaving"], sav, f"SCEN{s}.optSaving")
        close(r["heldSaving"], held,
              f"SCEN{s}.heldSaving")
        close(r["regret"], sav - held, f"SCEN{s}.regret")

    # Identities from scipy.
    r = rows[("IDENT", None)]
    loss = norm.pdf(Z95) - Z95 * (1 - norm.cdf(Z95))
    for key, exp in [
            ("z95", Z95), ("z99", norm.ppf(0.99)),
            ("phiZ95", norm.pdf(Z95)), ("lossZ95", loss),
            ("sqrtLawRatio", 1 / math.sqrt(K)),
            ("invSqrtK", 1 / math.sqrt(K)),
            ("rho1Ratio", 1.0), ("service", 0.95)]:
        close(r[key], exp, f"IDENT.{key}")

    # Monte Carlo: one-factor demand model, families
    # 5 and 1 (both in the optimum).  Annual demands,
    # then lead-time demand for the common part.
    rng = np.random.default_rng(1028)
    n = 400_000
    for g in (4, 0):
        f = base[g]
        z0 = rng.standard_normal(n)
        zi = rng.standard_normal((n, K))
        x = (DATA[g][0] * SHARES
             + f["sig"] * (math.sqrt(RHO0) * z0[:, None]
                           + math.sqrt(1 - RHO0) * zi))
        pooled_mc = x.sum(axis=1)
        # pooled std vs covariance-matrix formula
        est = pooled_mc.std(ddof=1)
        se = est / math.sqrt(2 * n)
        ok(abs(est - f["pooled"]) < 6 * se,
           f"MC fam{g+1} pooled std {est} vs "
           f"{f['pooled']}")
        # lead-time demand of the common part
        sig_ltd = f["pooled"] * math.sqrt(DATA[g][5] / 365)
        mu_ltd = DATA[g][0] * DATA[g][5] / 365
        ltd = mu_ltd + (pooled_mc - DATA[g][0]) \
            * math.sqrt(DATA[g][5] / 365)
        cover = mu_ltd + f["ssc"]
        serv = float((ltd <= cover).mean())
        se = math.sqrt(serv * (1 - serv) / n)
        ok(abs(serv - 0.95) < 6 * se,
           f"MC fam{g+1} service {serv} vs 0.95")
        short = np.maximum(ltd - cover, 0.0)
        est = float(short.mean())
        se = float(short.std(ddof=1)) / math.sqrt(n)
        ok(abs(est - sig_ltd * loss) < 6 * se,
           f"MC fam{g+1} shortage {est} vs "
           f"{sig_ltd * loss}")

    # Ordering assertions read off recomputed numbers.
    ok(opt_sav > gr_sav, "optimum beats greedy-ratio")
    ok(math.isclose(opt_sav, gs_sav, rel_tol=1e-9),
       "greedy-saving ties optimum on this data")
    ok(rules[1][2] > BUDGET, "all-common infeasible")
    ok(rules[1][1] < opt_sav / 3,
       "all-common captures under a third")
    ok(sum(1 for s in saves if s < 0) == 2,
       "exactly two families lose by commonalising")
    ok(all(rows[("FAM", g + 1)]["rhoStar"] > 0.5
           for g in chosen),
       "optimum families survive correlation 0.5")
    ok(all(curve[i] <= curve[i + 1] + 1e-9
           for i in range(len(curve) - 1)),
       "budget curve monotone")
    ok(curve[7] - curve[6] < 100,
       "near-plateau from budget 60 to 70")
    ok(math.isclose(curve[-1], rules[4][1],
                    rel_tol=1e-9),
       "budget 92 funds every positive family")
    ok(int(np.argmax(regrets)) == 5,
       "largest regret from doubled penalty")
    ok(helds[5] < 0,
       "held subset loses money if penalty doubles")
    ok(sku > hold > 0 and purch > hold,
       "SKU term dominates, purchase penalty second")
    ok(opt_inv == BUDGET, "budget binds exactly")

    print(f"PASS {checks}/{checks}")


if __name__ == "__main__":
    main()
