#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness: airport gate assignment (step
1101, samples/ie-course/gateassign1101.m,
ext/misc/ext_ie1101.py).

The .m runs through Taraz itself.  No optimum is
recomputed with Taraz code and no method is shared with
the solver: every printed optimum -- base case and all
six scenarios -- is re-derived by subset DP over flight
masks, gate by gate (the solver is a conflict-graph
MILP; the witness contains no MILP), with feasibility of
every gate's flight set checked from first principles.
Every printed assignment is checked feasible (size fits
the gate, buffer respected on every shared gate) and
re-costed flight by flight.  The printed LP bounds are
re-derived by an independently assembled linprog.  The
three planner rules -- arrival order, wide-first,
largest-first, each to its cheapest free gate -- are
reimplemented and their printed totals and assignments
re-derived.  Then the ext solver is stressed on 40
seeded random small instances against the DP, plus
named-error cases.  Headline: optimum 21545 against
23735 by the arrival rule (+10.2%), 26870 wide-first
(+24.7%) and 23690 largest-first (+10.0%); the LP bound
11815 does not certify, the DP does.
"""
import importlib.util
import itertools
import os
import random
import subprocess
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
FLIGHTS0 = [[360, 455, 1, 90], [375, 470, 1, 115],
            [390, 500, 2, 255], [410, 505, 1, 80],
            [480, 575, 1, 130], [495, 605, 2, 240],
            [515, 610, 1, 95], [545, 640, 1, 150],
            [600, 695, 1, 105], [620, 730, 2, 275],
            [645, 740, 1, 85], [700, 795, 1, 140],
            [725, 835, 2, 230], [755, 850, 1, 100]]
GATECAP0 = [2, 1, 1, 2]
WALK0 = [2, 5, 9, 14]
APRON_RATE0 = 35
APRON_FIXED0 = 600
BUFFER0 = 20


def cost_of(flights, walk, rate=APRON_RATE0,
            fixed=APRON_FIXED0):
    return [[f[3] * w for w in walk]
            + [f[3] * rate + fixed] for f in flights]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1101.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1101", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def separated(flights, buffer, i, j):
    return flights[i][1] + buffer <= flights[j][0] \
        or flights[j][1] + buffer <= flights[i][0]


def feasible(assign, flights, gatecap, buffer):
    """assign 0-based, len(gatecap) = apron.  Size fits
    and buffer respected on every shared gate."""
    G = len(gatecap)
    for i, g in enumerate(assign):
        if g < G and flights[i][2] > gatecap[g]:
            return False
    for i, j in itertools.combinations(
            range(len(flights)), 2):
        if assign[i] == assign[j] < G and not separated(
                flights, buffer, i, j):
            return False
    return True


def plan_cost(assign, cost):
    return sum(cost[i][assign[i]]
               for i in range(len(assign)))


def dp_optimum(flights, gatecap, cost, buffer):
    """Exact optimum by subset DP over flight masks,
    one gate at a time; flights no gate takes pay the
    apron column.  No MILP, no shared code with the
    solver."""
    n = len(flights)
    G = len(gatecap)
    gate_sets = []
    for g in range(G):
        sets = []
        for mask in range(1 << n):
            idx = [i for i in range(n) if mask >> i & 1]
            if all(flights[i][2] <= gatecap[g]
                   for i in idx) and all(
                    separated(flights, buffer, i, j)
                    for i, j in itertools.combinations(
                        idx, 2)):
                sets.append((mask, sum(cost[i][g]
                                       for i in idx)))
        gate_sets.append(sets)
    dp = {0: 0.0}
    for g in range(G):
        nd = dict(dp)
        for mask, c in dp.items():
            for fm, fc in gate_sets[g]:
                if mask & fm:
                    continue
                nm = mask | fm
                if nm not in nd or c + fc < nd[nm]:
                    nd[nm] = c + fc
        dp = nd
    best = None
    for mask, c in dp.items():
        tot = c + sum(cost[i][G] for i in range(n)
                      if not mask >> i & 1)
        if best is None or tot < best:
            best = tot
    return best


def lp_bound(flights, gatecap, cost, buffer):
    """LP relaxation assembled independently: equality
    for one-stand-per-flight, inequalities for conflicts,
    size incompatibility as zero upper bounds."""
    n = len(flights)
    G = len(gatecap)
    nv = n * (G + 1)
    c = np.array([cost[i][g] for i in range(n)
                  for g in range(G + 1)], dtype=float)
    a_eq = np.zeros((n, nv))
    for i in range(n):
        a_eq[i, i * (G + 1):(i + 1) * (G + 1)] = 1.0
    rows = []
    for i, j in itertools.combinations(range(n), 2):
        if not separated(flights, buffer, i, j):
            for g in range(G):
                if flights[i][2] <= gatecap[g] \
                        and flights[j][2] <= gatecap[g]:
                    row = np.zeros(nv)
                    row[i * (G + 1) + g] = 1.0
                    row[j * (G + 1) + g] = 1.0
                    rows.append(row)
    bounds = [(0.0, 0.0 if g < G
               and flights[i][2] > gatecap[g] else 1.0)
              for i in range(n) for g in range(G + 1)]
    res = linprog(c, A_ub=np.array(rows),
                  b_ub=np.ones(len(rows)), A_eq=a_eq,
                  b_eq=np.ones(n), bounds=bounds,
                  method="highs")
    assert res.success, res.message
    return float(res.fun)


def greedy(order, flights, gatecap, cost, buffer):
    G = len(gatecap)
    assign = [None] * len(flights)
    for i in order:
        cand = [g for g in range(G + 1)
                if (g == G
                    or flights[i][2] <= gatecap[g])
                and all(assign[j] != g or g == G
                        or separated(flights, buffer,
                                     i, j)
                        for j in range(len(flights))
                        if assign[j] is not None)]
        assign[i] = min(cand, key=lambda g: cost[i][g])
    return assign


def script_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "gateassign1101.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "script runs")
    by = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok:
            by.setdefault(tok[0], []).append(tok)

    tok = by["PARAM"][0]
    check([int(tok[2]), int(tok[4]), int(tok[6]),
           int(tok[8])] == [14, 4, 4, 2090], "PARAM")
    for tok in by["FLIGHT"]:
        i = int(tok[1])
        check([int(x) for x in tok[2:6]] == FLIGHTS0[i - 1],
              "FLIGHT %d" % i)
    check([int(x) for x in by["GATECAP"][0][1:]]
          == GATECAP0, "GATECAP")
    check([int(x) for x in by["WALK"][0][1:]] == WALK0,
          "WALK")

    cost0 = cost_of(FLIGHTS0, WALK0)
    opt_dp = dp_optimum(FLIGHTS0, GATECAP0, cost0, BUFFER0)
    bound_lp = lp_bound(FLIGHTS0, GATECAP0, cost0, BUFFER0)
    tok = by["OPT"][0]
    total = float(tok[2])
    check(abs(total - opt_dp) < 1e-6
          and abs(total - 21545) < 1e-6,
          "OPT total = DP optimum")
    check(abs(float(tok[4]) - bound_lp) < 1e-6
          and float(tok[4]) <= total + 1e-6,
          "OPT bound = independent LP, below optimum")
    assign = [int(x) - 1 for x in by["ASSIGN"][0][1:]]
    check(len(assign) == 14, "ASSIGN length")
    check(feasible(assign, FLIGHTS0, GATECAP0, BUFFER0),
          "ASSIGN feasible (size + buffer)")
    check(abs(plan_cost(assign, cost0) - total) < 1e-6,
          "ASSIGN re-costed flight by flight")
    apron = [i for i, g in enumerate(assign) if g == 4]
    check(int(tok[6]) == len(apron)
          and int(tok[8]) == sum(FLIGHTS0[i][3]
                                 for i in apron),
          "OPT apron count and passengers")
    check(abs(float(tok[10]) + float(tok[12]) - total)
          < 1e-6, "OPT gate+apron cost split")

    orders = {
        "arrival": sorted(range(14),
                          key=lambda i: FLIGHTS0[i][0]),
        "widefirst": sorted(
            range(14),
            key=lambda i: (-FLIGHTS0[i][2],
                           FLIGHTS0[i][0])),
        "paxfirst": sorted(range(14),
                           key=lambda i: -FLIGHTS0[i][3]),
    }
    heur_tok = {t[1]: t for t in by["HEUR"]}
    heur_assign = {t[1]: [int(x) - 1 for x in t[2:]]
                   for t in by["HEURASSIGN"]}
    for name, order in orders.items():
        ga = greedy(order, FLIGHTS0, GATECAP0, cost0,
                    BUFFER0)
        check(heur_assign[name] == ga,
              "HEUR %s assignment reimplemented" % name)
        gt = plan_cost(ga, cost0)
        check(abs(float(heur_tok[name][3]) - gt) < 1e-6
              and feasible(ga, FLIGHTS0, GATECAP0,
                           BUFFER0),
              "HEUR %s total, feasible" % name)
        check(abs(float(heur_tok[name][5])
                  - 100.0 * (gt - total) / total) < 0.05,
              "HEUR %s gap" % name)

    late = [r[:] for r in FLIGHTS0]
    late[9][0] += 40
    late[9][1] += 40
    scen = {
        "buffer10": (FLIGHTS0, GATECAP0, cost0, 10),
        "buffer30": (FLIGHTS0, GATECAP0, cost0, 30),
        "gate4closed": (FLIGHTS0, GATECAP0[:3],
                        cost_of(FLIGHTS0, WALK0[:3]),
                        BUFFER0),
        "gate5narrow": (FLIGHTS0, GATECAP0 + [1],
                        cost_of(FLIGHTS0, WALK0 + [7]),
                        BUFFER0),
        "apronx2": (FLIGHTS0, GATECAP0,
                    cost_of(FLIGHTS0, WALK0, 70, 1200),
                    BUFFER0),
        "flight10late40": (late, GATECAP0, cost0,
                           BUFFER0),
    }
    scen_tok = {t[1]: t for t in by["SCEN"]}
    for name, (fl, gc, co, buf) in scen.items():
        tok = scen_tok[name]
        opt = dp_optimum(fl, gc, co, buf)
        check(abs(float(tok[3]) - opt) < 1e-6,
              "SCEN %s total = DP optimum" % name)
        check(abs(float(tok[5])
                  - lp_bound(fl, gc, co, buf)) < 1e-6,
              "SCEN %s bound = independent LP" % name)
        sa = [int(x) - 1
              for x in tok[tok.index("assign") + 1:]]
        check(feasible(sa, fl, gc, buf)
              and abs(plan_cost(sa, co) - opt) < 1e-6,
              "SCEN %s assignment feasible, optimal"
              % name)
        check(int(tok[7]) == sum(1 for g in sa
                                 if g == len(gc)),
              "SCEN %s apron count" % name)
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    solver = load_solver()
    rng = random.Random(1101)
    for trial in range(40):
        n = rng.randint(6, 10)
        G = rng.randint(2, 4)
        flights = []
        for _ in range(n):
            arr = rng.randrange(360, 900, 5)
            flights.append([arr,
                            arr + rng.randrange(45, 130, 5),
                            rng.choice([1, 1, 1, 2]),
                            rng.randrange(60, 300, 5)])
        gatecap = [rng.choice([1, 2]) for _ in range(G)]
        walk = sorted(rng.sample(range(2, 20), G))
        cost = cost_of(flights, walk,
                       rng.choice([25, 35, 50]),
                       rng.choice([0, 600]))
        buffer = rng.choice([0, 10, 20, 30])
        r = solver.solve_gateassign(flights, gatecap,
                                    cost, buffer)
        opt = dp_optimum(flights, gatecap, cost, buffer)
        check(abs(r["total"] - opt) < 1e-6,
              "random %d total = DP" % trial)
        check(feasible(r["assign"], flights, gatecap,
                       buffer)
              and abs(plan_cost(r["assign"], cost)
                      - r["total"]) < 1e-6,
              "random %d assignment feasible, costed"
              % trial)
        check(r["bound"] <= r["total"] + 1e-6,
              "random %d bound below total" % trial)

    bad = [
        ([], [1], [], 0),
        ([[500, 400, 1, 90]], [1], [[10, 20]], 0),
        ([[400, 500, 0, 90]], [1], [[10, 20]], 0),
        ([[400, 500, 1, -5]], [1], [[10, 20]], 0),
        ([[400, 500, 1, 90]], [0], [[10, 20]], 0),
        ([[400, 500, 1, 90]], [1], [[10]], 0),
        ([[400, 500, 1, 90]], [1], [[10, -20]], 0),
        ([[400, 500, 1, 90]], [1], [[10, 20]], -1),
        ([[400, 500, 1]], [1], [[10, 20]], 0),
        ([[400, 500, 1, 90]], [], [[20]], 0),
    ]
    for k, (fl, gc, co, buf) in enumerate(bad):
        try:
            solver.solve_gateassign(fl, gc, co, buf)
            check(False, "error case %d raises" % k)
        except ValueError:
            check(True, "error case %d raises" % k)
    return checks


if __name__ == "__main__":
    sc = script_checks()
    rc = random_checks()
    ok = sum(1 for o, _ in sc + rc if o)
    print("PASS %d/%d (script %d, random %d)"
          % (ok, len(sc) + len(rc), len(sc), len(rc)))
    sys.exit(0 if ok == len(sc) + len(rc) else 1)
