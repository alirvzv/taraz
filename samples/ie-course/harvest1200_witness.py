#!/usr/bin/env python3
"""Independent witness for step 1200: exact forest
harvest scheduling with green-up adjacency
(sample harvest1200.m; no builtin exists yet, the
solver is branch and bound written in the Taraz
script itself).

Nothing here shares that branch and bound.  The
course optimum and the six scenario optima are
re-derived by a mixed-integer program (SciPy/
HiGHS: one binary variable per stand-period, one
at-most-once constraint per stand, one area-cap
constraint per period, one pairwise constraint
per border and forbidden period pair, and a small
per-stand bonus so the harvested count is
certified among maximum-value plans), the MILP
formulation itself is checked against brute-force
enumeration on 20 seeded small instances, the two
planner rules are reimplemented from their stated
definitions, and the printed assignment is
re-priced and checked feasible from the data.
Headline: optimum 805 with 8 of 9 stands cut at
periods [2 4 1 4 1 3 0 3 1], against 696 / 6 for
value-density greedy and 570 / 6 for
period-by-period greedy.
"""
import itertools
import os
import random

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))

V = [
    [115, 119, 124, 129],
    [125, 137, 150, 164],
    [66, 61, 56, 52],
    [90, 93, 97, 101],
    [88, 81, 75, 69],
    [65, 62, 59, 56],
    [113, 112, 111, 110],
    [63, 69, 76, 83],
    [132, 145, 158, 173],
]
AREA = [16, 14, 11, 10, 10, 12, 15, 10, 9]
ADJ = [
    [0, 1, 0, 1, 0, 0, 0, 0, 0],
    [1, 0, 1, 0, 1, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 1, 0, 0, 0],
    [1, 0, 0, 0, 1, 0, 1, 0, 0],
    [0, 1, 0, 1, 0, 1, 0, 1, 0],
    [0, 0, 1, 0, 1, 0, 0, 0, 1],
    [0, 0, 0, 1, 0, 0, 0, 1, 0],
    [0, 0, 0, 0, 1, 0, 1, 0, 1],
    [0, 0, 0, 0, 0, 1, 0, 1, 0],
]
CAP = 30
OPT_TOTAL = 805
OPT_ASSIGN = [2, 4, 1, 4, 1, 3, 0, 3, 1]


def milp_optimum(values, area, adj, cap, greenup):
    """Exact optimum by MILP; returns (total,
    harvested).  A 0.001 bonus per harvested stand
    certifies the count among maximum-value plans
    (values are integers, so the bonus can never
    trade against a unit of value)."""
    import numpy as np
    from scipy.optimize import (Bounds,
                                LinearConstraint,
                                milp)
    n = len(area)
    periods = len(values[0])
    coeff = np.array(
        [-(values[i][t] + 0.001)
         for i in range(n) for t in range(periods)])
    rows = []
    ub = []
    for i in range(n):  # cut at most once
        row = np.zeros(n * periods)
        row[i * periods:(i + 1) * periods] = 1
        rows.append(row)
        ub.append(1)
    for t in range(periods):  # period area cap
        row = np.zeros(n * periods)
        for i in range(n):
            row[i * periods + t] = area[i]
        rows.append(row)
        ub.append(cap)
    for i in range(n):  # green-up spacing
        for j in range(i + 1, n):
            if not adj[i][j]:
                continue
            for t in range(periods):
                for s in range(periods):
                    if abs(t - s) <= greenup:
                        row = np.zeros(n * periods)
                        row[i * periods + t] = 1
                        row[j * periods + s] = 1
                        rows.append(row)
                        ub.append(1)
    res = milp(
        coeff,
        integrality=np.ones(n * periods),
        bounds=Bounds(0, 1),
        constraints=LinearConstraint(
            np.array(rows), -np.inf, np.array(ub)))
    if not res.success:
        raise RuntimeError("MILP failed: %s"
                           % res.message)
    x = [round(v) for v in res.x]
    total = sum(values[i][t] * x[i * periods + t]
                for i in range(n)
                for t in range(periods))
    return total, sum(x)


def brute_optimum(values, area, adj, cap, greenup):
    """Exact optimum by enumeration of every
    assignment (period 0 = left standing); ties in
    value broken toward more stands harvested."""
    n = len(area)
    periods = len(values[0])
    best = (-1, -1)
    for assign in itertools.product(
            range(periods + 1), repeat=n):
        parea = [0] * periods
        total = 0
        ok = True
        for i, t in enumerate(assign):
            if t:
                if values[i][t - 1] <= 0:
                    ok = False
                    break
                parea[t - 1] += area[i]
                if parea[t - 1] > cap:
                    ok = False
                    break
                total += values[i][t - 1]
        if not ok:
            continue
        for i in range(n):
            for j in range(i + 1, n):
                if (adj[i][j] and assign[i]
                        and assign[j]
                        and abs(assign[i] - assign[j])
                        <= greenup):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            cand = (total,
                    sum(1 for t in assign if t))
            if cand > best:
                best = cand
    return best


def greedy_density(values, area, adj, cap, greenup):
    n = len(area)
    periods = len(values[0])
    pairs = sorted(
        ((i, t) for i in range(n)
         for t in range(periods)),
        key=lambda p: (-values[p[0]][p[1]]
                       / area[p[0]], p[0], p[1]))
    assign = [0] * n
    parea = [0] * periods
    total = 0
    for i, t in pairs:
        if (assign[i] or values[i][t] <= 0
                or parea[t] + area[i] > cap):
            continue
        if any(adj[i][j] and assign[j]
               and abs(assign[j] - 1 - t) <= greenup
               for j in range(n)):
            continue
        assign[i] = t + 1
        parea[t] += area[i]
        total += values[i][t]
    return total, sum(1 for t in assign if t)


def greedy_period(values, area, adj, cap, greenup):
    n = len(area)
    periods = len(values[0])
    assign = [0] * n
    parea = [0] * periods
    total = 0
    for t in range(periods):
        for i in sorted(
                range(n),
                key=lambda i: (-values[i][t]
                               / area[i], i)):
            if (assign[i] or values[i][t] <= 0
                    or parea[t] + area[i] > cap):
                continue
            if any(adj[i][j] and assign[j]
                   and abs(assign[j] - 1 - t)
                   <= greenup for j in range(n)):
                continue
            assign[i] = t + 1
            parea[t] += area[i]
            total += values[i][t]
    return total, sum(1 for t in assign if t)


def scenarios():
    no_adj = [[0] * 9 for _ in range(9)]
    protect = [row[:] for row in V]
    protect[8] = [0, 0, 0, 0]
    discount = [[round(V[i][t] * f)
                 for t, f in enumerate(
                     [1, 0.9, 0.8, 0.7])]
                for i in range(9)]
    return [
        ("cap24", V, AREA, ADJ, 24, 1, 764, 7),
        ("cap38", V, AREA, ADJ, 38, 1, 924, 9),
        ("greenup0", V, AREA, ADJ, CAP, 0, 940, 9),
        ("noAdj", V, AREA, no_adj, CAP, 1, 959, 9),
        ("protect9", protect, AREA, ADJ, CAP, 1,
         722, 7),
        ("discountShock", discount, AREA, ADJ, CAP,
         1, 687, 8),
    ]


def main():
    checks = []

    def check(ok, label):
        checks.append(bool(ok))
        if not ok:
            print("FAIL", label)

    total, harvested = milp_optimum(
        V, AREA, ADJ, CAP, 1)
    check(total == OPT_TOTAL, "MILP optimum total")
    check(harvested == 8, "MILP optimum harvested")

    # Printed assignment re-priced and feasible.
    repriced = sum(V[i][OPT_ASSIGN[i] - 1]
                   for i in range(9) if OPT_ASSIGN[i])
    check(repriced == OPT_TOTAL,
          "printed assignment re-prices to optimum")
    parea = [sum(AREA[i] for i in range(9)
                 if OPT_ASSIGN[i] == t + 1)
             for t in range(4)]
    check(parea == [30, 16, 22, 24],
          "printed period areas")
    check(all(a <= CAP for a in parea),
          "printed plan respects cap")
    check(all(not (ADJ[i][j] and OPT_ASSIGN[i]
                   and OPT_ASSIGN[j]
                   and abs(OPT_ASSIGN[i]
                           - OPT_ASSIGN[j]) <= 1)
              for i in range(9) for j in range(9)),
          "printed plan respects green-up")

    for (label, values, area, adj, cap, greenup,
         want_total, want_harv) in scenarios():
        got = milp_optimum(values, area, adj, cap,
                           greenup)
        check(got[0] == want_total,
              "scenario %s total" % label)
        check(got[1] == want_harv,
              "scenario %s harvested" % label)

    check(greedy_density(V, AREA, ADJ, CAP, 1)
          == (696, 6), "density greedy 696/6")
    check(greedy_period(V, AREA, ADJ, CAP, 1)
          == (570, 6), "period greedy 570/6")

    # MILP formulation against brute-force
    # enumeration on seeded small instances.
    rng = random.Random(1200)
    for trial in range(20):
        n = 7
        periods = 3
        values = [[rng.randint(20, 160)
                   for _ in range(periods)]
                  for _ in range(n)]
        area = [rng.randint(6, 16) for _ in range(n)]
        adj = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                if rng.random() < 0.35:
                    adj[i][j] = adj[j][i] = 1
        cap = rng.randint(18, 34)
        greenup = rng.choice([0, 1])
        check(milp_optimum(values, area, adj, cap,
                           greenup)
              == brute_optimum(values, area, adj,
                               cap, greenup),
              "small instance %d MILP == brute"
              % trial)

    passed = sum(checks)
    print("PASS %d/%d" % (passed, len(checks)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
