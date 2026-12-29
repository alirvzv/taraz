#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for groupmaint1033.m (grouping
preventive-maintenance activities under a shared
shutdown setup, step 1033).

The .m script prices every subset by bisection on the
first-order condition and finds the partition by
subset dynamic programming.  This witness reuses
neither route:

* group interval: scipy minimize_scalar (bounded
  Brent) directly on the cost-rate curve, never the
  derivative condition;
* partition: enumeration of all 4140 set partitions
  of eight tasks via restricted growth strings,
  never subset DP;
* failure expectation: Monte Carlo of the Weibull
  minimal-repair process by cumulative-intensity
  inversion (event times eta * Gamma_k^(1/beta) for
  unit-Poisson points Gamma_k), checking expected
  failures per cycle and the cost rate of each
  optimal group against the analytic Lambda(T);
* greedy merging and similar-interval chunking
  rebuilt from the recomputed subset prices.

Ordering assertions are read off the recomputed
numbers: the optimum beats greedy merging, which
beats all-in-one, which beats the fixed quarterly
calendar, the similar-interval pairs and finally
every-task-alone; the setup curve is monotone with
a nonincreasing group count, singletons at S = 0 and
one group at S = 3200; the largest fragility regret
comes from quadrupling the setup estimate, while
uniform failure-cost and wear-scale misreads leave
the partition optimal (zero regret).
"""
import itertools
import math
import os
import subprocess
import sys

import numpy as np
from scipy.optimize import minimize_scalar

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
N = 8
# cp, cf, eta (weeks), beta -- synthetic, as in the .m
DATA = [(400, 6000, 26, 2.2), (250, 4000, 20, 2.0),
        (900, 15000, 52, 2.6), (150, 2500, 13, 1.8),
        (600, 9000, 39, 2.4), (300, 5000, 30, 1.6),
        (1200, 20000, 65, 3.0), (200, 3500, 17, 2.1)]
S0 = 800.0
SCURVE_S = [0, 100, 200, 400, 800, 1200, 1600, 3200]

checks = 0


def ok(cond, label):
    global checks
    checks += 1
    if not cond:
        raise AssertionError(label)


def close(got, exp, label, tol=1e-6):
    ok(math.isclose(got, exp, rel_tol=tol,
                    abs_tol=1e-9),
       f"{label}: got {got} exp {exp}")


def make_params(S=S0, cp=1.0, cf=1.0, eta=1.0,
                beta_add=0.0, override=None):
    rows = [[c * cp, f * cf, e * eta, b + beta_add]
            for c, f, e, b in DATA]
    if override is not None:
        task, field, factor = override
        rows[task][field] *= factor
    return S, rows


def group_rate(rows, S, members, T):
    cyc = S + sum(rows[i][0] for i in members)
    cyc += sum(rows[i][1] * (T / rows[i][2]) ** rows[i][3]
               for i in members)
    return cyc / T


def price_subsets(S, rows):
    """mask -> (T*, rate) by bounded Brent on g(T)."""
    out = {}
    for mask in range(1, 256):
        members = [i for i in range(N) if mask >> i & 1]
        r = minimize_scalar(
            lambda T: group_rate(rows, S, members, T),
            bounds=(0.01, 520.0), method="bounded",
            options={"xatol": 1e-12})
        out[mask] = (float(r.x), float(r.fun))
    return out


def partitions():
    """All set partitions of range(N) as mask tuples,
    via restricted growth strings."""
    a = [0] * N

    def rec(i, n_groups):
        if i == N:
            masks = [0] * n_groups
            for j, g in enumerate(a):
                masks[g] |= 1 << j
            yield tuple(masks)
            return
        for g in range(n_groups + 1):
            a[i] = g
            yield from rec(i + 1,
                           max(n_groups, g + 1))

    yield from rec(1, 1)


ALL_PARTITIONS = list(partitions())


def solve(S, rows):
    """Exact optimum by partition enumeration."""
    prices = price_subsets(S, rows)
    best_total, best_masks = None, None
    for masks in ALL_PARTITIONS:
        total = sum(prices[m][1] for m in masks)
        if best_total is None or total < best_total:
            best_total, best_masks = total, masks
    return best_total, best_masks, prices


def members_of(mask):
    return [i + 1 for i in range(N) if mask >> i & 1]


def main():
    ok(len(ALL_PARTITIONS) == 4140,
       f"partition count {len(ALL_PARTITIONS)}")

    # Run the Taraz script and parse its printed lines.
    proc = subprocess.run(
        [sys.executable, "taraz_cli.py",
         "samples/ie-course/groupmaint1033.m"],
        cwd=ROOT, capture_output=True, text=True,
        timeout=1800)
    ok(proc.returncode == 0,
       f"taraz exit {proc.returncode}: "
       f"{proc.stderr[-2000:]}")
    tasks, groups, rules, fixed = {}, {}, {}, {}
    scurve, scen, opt = {}, {}, None
    for line in proc.stdout.splitlines():
        p = line.split()
        if not p:
            continue
        if p[0] == "TASK":
            tasks[int(p[1])] = {
                p[i]: float(p[i + 1])
                for i in range(2, len(p), 2)}
        elif p[0] == "OPT":
            opt = {p[i]: float(p[i + 1])
                   for i in range(1, len(p), 2)}
        elif p[0] == "GROUP":
            groups[int(p[1])] = {
                p[i]: float(p[i + 1])
                for i in range(2, len(p), 2)}
        elif p[0] == "RULE":
            rules[int(p[1])] = {
                "total": float(p[3]),
                "gapPct": float(p[5]),
                "nGroups": int(p[7]),
                "masks": [int(x) for x in p[8:] if int(x) > 0],
            }
        elif p[0] == "FIXED":
            fixed[int(p[1])] = (float(p[3]),
                                float(p[5]))
        elif p[0] == "SCURVE":
            scurve[float(p[1])] = {
                "total": float(p[3]),
                "nGroups": int(p[5]),
                "masks": [int(x) for x in p[6:] if int(x) > 0],
            }
        elif p[0] == "SCEN":
            scen[int(p[1])] = {
                "total": float(p[3]),
                "held": float(p[5]),
                "regret": float(p[7]),
                "regretPct": float(p[9]),
                "nGroups": int(p[11]),
                "masks": [int(x) for x in p[12:] if int(x) > 0],
            }
    ok(opt is not None and len(tasks) == N
       and len(rules) == 6 and len(fixed) == 3
       and len(scurve) == 8 and len(scen) == 12,
       "all line families present")

    # Base optimum, independently.
    S, rows = make_params()
    total, masks, prices = solve(S, rows)
    close(opt["total"], total, "OPT.total")
    close(opt["annual"], total * 52, "OPT.annual")
    ok(int(opt["nGroups"]) == len(masks), "OPT.nGroups")
    sing = sum(prices[1 << i][1] for i in range(N))
    close(opt["singletonTotal"], sing,
          "OPT.singletonTotal")
    close(opt["allOneTotal"], prices[255][1],
          "OPT.allOneTotal")
    close(opt["saveVsSingletonPct"],
          100 * (sing - total) / sing,
          "OPT.saveVsSingletonPct")

    for i in range(N):
        r = tasks[i + 1]
        for key, exp in [("cp", DATA[i][0]),
                         ("cf", DATA[i][1]),
                         ("eta", DATA[i][2]),
                         ("beta", DATA[i][3])]:
            close(r[key], exp, f"TASK{i+1}.{key}")
        close(r["tstar"], prices[1 << i][0],
              f"TASK{i+1}.tstar", tol=1e-5)
        close(r["rate"], prices[1 << i][1],
              f"TASK{i+1}.rate")

    ok(len(groups) == len(masks), "GROUP count")
    seen = []
    for k in sorted(groups):
        r = groups[k]
        mask = int(r["mask"])
        seen.append(mask)
        members = [i - 1 for i in members_of(mask)]
        T, rate = prices[mask]
        ok(int(r["n"]) == len(members), f"GROUP{k}.n")
        close(r["T"], T, f"GROUP{k}.T", tol=1e-5)
        close(r["rate"], rate, f"GROUP{k}.rate")
        close(r["setupRate"], S0 / T,
              f"GROUP{k}.setupRate")
        close(r["pmRate"],
              sum(DATA[i][0] for i in members) / T,
              f"GROUP{k}.pmRate")
        close(r["failRate"],
              sum(DATA[i][1] * (T / DATA[i][2])
                  ** DATA[i][3] for i in members) / T,
              f"GROUP{k}.failRate")
        close(r["visitsYr"], 52 / T, f"GROUP{k}.visitsYr")
        close(r["expFailYr"],
              sum((T / DATA[i][2]) ** DATA[i][3]
                  for i in members) / T * 52,
              f"GROUP{k}.expFailYr")
        ok(abs(r["foc"]) < 1e-4 * (S0 + sum(
            DATA[i][0] for i in members)),
           f"GROUP{k}.foc near zero: {r['foc']}")
        close(r["setupRate"] + r["pmRate"]
              + r["failRate"], rate,
              f"GROUP{k}.decomposition")
    ok(sorted(seen) == sorted(masks),
       f"GROUP masks {seen} vs optimum {masks}")
    ok(sum(seen) == 255
       and all(a & b == 0
               for a, b in itertools.combinations(seen, 2)),
       "GROUP masks partition the tasks")

    # Thumb rules rebuilt from recomputed prices.
    greedy = [1 << i for i in range(N)]
    while len(greedy) > 1:
        best = None
        for a, b in itertools.combinations(
                range(len(greedy)), 2):
            save = (prices[greedy[a]][1]
                    + prices[greedy[b]][1]
                    - prices[greedy[a] | greedy[b]][1])
            if best is None or save > best[0]:
                best = (save, a, b)
        if best[0] <= 0:
            break
        _, a, b = best
        greedy[a] |= greedy[b]
        del greedy[b]
    order = sorted(range(N),
                   key=lambda i: prices[1 << i][0])

    def chunks(k):
        out = []
        for s in range(0, N, k):
            mask = 0
            for i in order[s:s + k]:
                mask |= 1 << i
            out.append(mask)
        return out

    rule_masks = {
        1: [1 << i for i in range(N)],
        2: [255],
        3: greedy,
        4: chunks(2), 5: chunks(3), 6: chunks(4),
    }
    rule_totals = {}
    for r in range(1, 7):
        ms = rule_masks[r]
        tot = sum(prices[m][1] for m in ms)
        rule_totals[r] = tot
        close(rules[r]["total"], tot, f"RULE{r}.total")
        close(rules[r]["gapPct"],
              100 * (tot - total) / total,
              f"RULE{r}.gapPct")
        ok(rules[r]["nGroups"] == len(ms),
           f"RULE{r}.nGroups")
        ok(sorted(rules[r]["masks"]) == sorted(ms),
           f"RULE{r}.masks {rules[r]['masks']} vs {ms}")
    for Tfix in (8, 13, 26):
        tot = group_rate(rows, S, list(range(N)),
                         float(Tfix))
        close(fixed[Tfix][0], tot, f"FIXED{Tfix}.total")
        close(fixed[Tfix][1],
              100 * (tot - total) / total,
              f"FIXED{Tfix}.gapPct")

    # Setup curve, each point re-solved independently.
    curve_totals, curve_ng = [], []
    for Sx in SCURVE_S:
        Ss, rows_s = make_params(S=float(Sx))
        tot_s, masks_s, _ = solve(Ss, rows_s)
        curve_totals.append(tot_s)
        curve_ng.append(len(masks_s))
        r = scurve[float(Sx)]
        close(r["total"], tot_s, f"SCURVE{Sx}.total")
        ok(r["nGroups"] == len(masks_s),
           f"SCURVE{Sx}.nGroups")
        ok(sorted(r["masks"]) == sorted(masks_s),
           f"SCURVE{Sx}.masks {r['masks']} vs {masks_s}")
    ok(all(curve_totals[i] <= curve_totals[i + 1] + 1e-9
           for i in range(len(curve_totals) - 1)),
       "setup curve total monotone")
    ok(all(curve_ng[i] >= curve_ng[i + 1]
           for i in range(len(curve_ng) - 1)),
       "setup curve group count nonincreasing")
    ok(curve_ng[0] == N, "S=0: every task alone")
    ok(curve_ng[-1] == 1, "S=3200: one group")
    close(curve_totals[0], sum(
        price_subsets(0.0, rows)[1 << i][1]
        for i in range(N)), "S=0 total is singletons")

    # Fragility scenarios, each re-solved independently;
    # held = base partition at scenario prices.
    scen_kw = [
        dict(S=400.0), dict(S=1600.0), dict(S=3200.0),
        dict(cf=0.5), dict(cf=2.0), dict(eta=0.8),
        dict(beta_add=-0.5), dict(beta_add=0.5),
        dict(cp=1.5),
        dict(override=(6, 1, 3.0)),
        dict(override=(4, 2, 0.55)),
        dict(override=(2, 2, 1.6)),
    ]
    regrets = []
    for s, kw in enumerate(scen_kw, 1):
        Ss, rows_s = make_params(**kw)
        tot_s, masks_s, prices_s = solve(Ss, rows_s)
        held = sum(prices_s[m][1] for m in masks)
        regrets.append(held - tot_s)
        r = scen[s]
        close(r["total"], tot_s, f"SCEN{s}.total")
        close(r["held"], held, f"SCEN{s}.held")
        close(r["regret"], held - tot_s,
              f"SCEN{s}.regret")
        close(r["regretPct"],
              100 * (held - tot_s) / tot_s,
              f"SCEN{s}.regretPct")
        ok(r["nGroups"] == len(masks_s),
           f"SCEN{s}.nGroups")
        ok(sorted(r["masks"]) == sorted(masks_s),
           f"SCEN{s}.masks {r['masks']} vs {masks_s}")
        ok(held >= tot_s - 1e-9,
           f"SCEN{s}.held not below optimum")

    # Monte Carlo of the minimal-repair process for
    # each optimal group, by intensity inversion.
    rng = np.random.default_rng(1033)
    n = 300_000
    for mask in masks:
        members = [i for i in range(N) if mask >> i & 1]
        T, rate = prices[mask]
        fail_cost = np.zeros(n)
        fail_count = np.zeros(n)
        for i in members:
            cp_i, cf_i, eta_i, beta_i = DATA[i]
            lam = (T / eta_i) ** beta_i
            # Unit-Poisson points Gamma_k; events with
            # Gamma_k <= lam fall inside the cycle.
            # Draw enough points to cover the tail.
            kmax = int(lam + 12 * math.sqrt(lam + 1) + 30)
            gaps = rng.exponential(1.0, size=(n, kmax))
            gamma = np.cumsum(gaps, axis=1)
            cnt = (gamma <= lam).sum(axis=1)
            fail_count += cnt
            fail_cost += cf_i * cnt
            est = cnt.mean()
            se = cnt.std(ddof=1) / math.sqrt(n)
            ok(abs(est - lam) < 6 * se,
               f"MC task{i+1} E[failures] {est} vs {lam}")
        cycle_cost = (S0 + sum(DATA[i][0]
                               for i in members)
                      + fail_cost)
        est_rate = cycle_cost.mean() / T
        se = cycle_cost.std(ddof=1) / math.sqrt(n) / T
        ok(abs(est_rate - rate) < 6 * se,
           f"MC group{mask} rate {est_rate} vs {rate}")
        exp_fail = sum((T / DATA[i][2]) ** DATA[i][3]
                       for i in members)
        est = fail_count.mean()
        se = fail_count.std(ddof=1) / math.sqrt(n)
        ok(abs(est - exp_fail) < 6 * se,
           f"MC group{mask} failures {est} vs {exp_fail}")

    # Ordering assertions from recomputed numbers.
    ok(total < rule_totals[3] < rule_totals[2],
       "optimum < greedy merge < all-in-one")
    ok(rule_totals[2] < fixed[13][0] < rule_totals[4]
       < rule_totals[1],
       "all-in-one < quarterly < pairs < alone")
    ok(total < fixed[8][0] < fixed[13][0] < fixed[26][0],
       "fixed calendar worsens away from best interval")
    ok(sing > 1.4 * total,
       "every-task-alone at least 40% above optimum")
    ok(int(np.argmax(regrets)) == 2,
       "largest regret from quadrupled setup")
    ok(regrets[2] > 5 * regrets[1] > 0,
       "setup regret grows sharply with setup error")
    for s in (4, 5, 6, 11, 12):
        ok(regrets[s - 1] < 1e-6,
           f"SCEN{s} leaves partition optimal")
    ok(all(regrets[s - 1] > 0
           for s in (1, 2, 3, 7, 8, 9, 10)),
       "setup/shape/PM/task-7 scenarios move optimum")

    print(f"OPT total {total:.6f} per week, "
          f"groups {[members_of(m) for m in masks]}")
    print(f"PASS {checks}/{checks}")


if __name__ == "__main__":
    main()
