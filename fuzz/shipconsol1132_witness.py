#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness: shipment consolidation /
vehicle dispatching (step 1132,
samples/ie-course/shipconsol1132.m,
ext/misc/ext_ie1132.py, builtin shipconsol).

No optimum is recomputed with Taraz code and no method
is shared with the solver: the solver is a memoised
subset DP over uncovered masks, while this witness
re-derives the base optimum and all four scenario
optima by a MILP set partition (scipy/HiGHS
branch-and-bound over feasible-load variables), and
checks the solver against brute-force partition
enumeration on 40 seeded small instances.  The three
dock rules -- FIFO loading, fixed two-hour clock,
two-hour max wait -- are reimplemented from their
stated definitions, every printed assignment is
re-costed from the model definition, and the capacity
lower bound (50 pallets / 10 per truck = 5) is
recomputed from first principles.  The sample is run
through mr.py and its printed lines are parsed and
compared against the witness numbers.  Headline:
optimum 1098 with 5 exactly-full trucks against 1390
FIFO (+26.6%), 1762 fixed clock (+60.5%) and 1492
max-wait (+35.9%) -- consolidation is bin packing
over time, not a queue discipline.
"""
import importlib.util
import itertools
import os
import random
import subprocess
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
ORDERS = [[0.5, 3], [1.5, 4], [2.0, 4], [2.5, 7],
          [4.0, 6], [4.5, 6], [8.0, 4], [9.5, 4],
          [10.5, 3], [11.0, 2], [11.5, 2], [12.0, 5]]
PARAMS = [10, 180, 4]

CHECKS = []


def check(ok, label):
    CHECKS.append((bool(ok), label))
    if not ok:
        print("FAIL", label)


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1132.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1132", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def batch_cost(orders, idxs, params):
    _cap, fixed, holding = params
    t = max(orders[i][0] for i in idxs)
    return fixed + holding * sum(
        orders[i][1] * (t - orders[i][0]) for i in idxs)


def milp_optimum(orders, params):
    """Set partition by MILP: one binary per feasible
    load, each order covered exactly once."""
    cap = params[0]
    n = len(orders)
    batches = []
    for r in range(1, n + 1):
        for idxs in itertools.combinations(range(n), r):
            if sum(orders[i][1] for i in idxs) <= cap:
                batches.append(idxs)
    c = np.array([batch_cost(orders, b, params)
                  for b in batches])
    a = np.zeros((n, len(batches)))
    for j, b in enumerate(batches):
        for i in b:
            a[i, j] = 1.0
    res = milp(c, integrality=np.ones(len(batches)),
               bounds=Bounds(0, 1),
               constraints=LinearConstraint(
                   a, np.ones(n), np.ones(n)))
    if not res.success:
        raise RuntimeError("MILP witness failed: %s"
                           % res.message)
    chosen = [batches[j] for j in range(len(batches))
              if res.x[j] > 0.5]
    return float(res.fun), chosen


def brute_optimum(orders, params):
    """Enumerate set partitions recursively: the load
    containing the first uncovered order, every way."""
    cap = params[0]
    n = len(orders)
    best = [float("inf")]

    def rec(remaining, cost):
        if cost >= best[0]:
            return
        if not remaining:
            best[0] = cost
            return
        first, rest = remaining[0], remaining[1:]
        for r in range(len(rest) + 1):
            for extra in itertools.combinations(rest, r):
                idxs = (first,) + extra
                if sum(orders[i][1]
                       for i in idxs) > cap:
                    continue
                rec([i for i in rest if i not in extra],
                    cost + batch_cost(orders, idxs,
                                      params))

    rec(list(range(n)), 0.0)
    return best[0]


def recost_assign(orders, assign, params):
    """Feasibility + cost of a printed assignment,
    from the model definition.  None if infeasible."""
    cap = params[0]
    if len(assign) != len(orders):
        return None
    trucks = {}
    for i, v in enumerate(assign):
        trucks.setdefault(v, []).append(i)
    if sorted(trucks) != list(range(1, len(trucks) + 1)):
        return None
    total = 0.0
    for idxs in trucks.values():
        if sum(orders[i][1] for i in idxs) > cap:
            return None
        total += batch_cost(orders, idxs, params)
    return total, len(trucks)


def rule_fifo(orders, params):
    cap = params[0]
    batches, i, n = [], 0, len(orders)
    while i < n:
        load, j = 0, i
        while j < n and load + orders[j][1] <= cap:
            load += orders[j][1]
            j += 1
        batches.append(list(range(i, j)))
        i = j
    return (sum(batch_cost(orders, b, params)
                for b in batches), len(batches))


def rule_interval(orders, params, period=2.0):
    cap, fixed, holding = params
    horizon = orders[-1][0]
    epoch, i, n = period, 0, len(orders)
    vehicles, cost = 0, 0.0
    while i < n:
        epoch = min(epoch, horizon)
        j = i
        while j < n and orders[j][0] <= epoch:
            j += 1
        k = i
        while k < j:
            load, m = 0, k
            while m < j and load + orders[m][1] <= cap:
                load += orders[m][1]
                m += 1
            vehicles += 1
            cost += fixed + holding * sum(
                orders[q][1] * (epoch - orders[q][0])
                for q in range(k, m))
            k = m
        i, epoch = j, epoch + period
    return cost, vehicles


def rule_maxwait(orders, params, wait=2.0):
    cap = params[0]
    batches, i, n = [], 0, len(orders)
    while i < n:
        load, j = orders[i][1], i + 1
        while (j < n
               and orders[j][0] <= orders[i][0] + wait
               and load + orders[j][1] <= cap):
            load += orders[j][1]
            j += 1
        batches.append(list(range(i, j)))
        i = j
    return (sum(batch_cost(orders, b, params)
                for b in batches), len(batches))


def main():
    mod = load_solver()

    # Base optimum by MILP, assignment re-costed.
    milp_cost, _chosen = milp_optimum(ORDERS, PARAMS)
    check(abs(milp_cost - 1098) < 1e-6,
          "MILP base optimum 1098 (got %.2f)" % milp_cost)
    r = mod.solve_shipconsol(ORDERS, PARAMS)
    check(abs(r["cost"] - milp_cost) < 1e-9,
          "solver cost == MILP optimum")
    check(r["vehicles"] == 5, "solver uses 5 trucks")
    check(all(abs(load - 10) < 1e-9
              for load in r["loads"]),
          "every truck exactly full at 10 pallets")
    rc = recost_assign(ORDERS, r["assign"], PARAMS)
    check(rc is not None and abs(rc[0] - 1098) < 1e-9
          and rc[1] == 5,
          "printed assignment re-costs to 1098 / 5")
    total_pallets = sum(o[1] for o in ORDERS)
    check(total_pallets == 50
          and -(-total_pallets // PARAMS[0]) == 5,
          "capacity bound 50/10 = 5 trucks, attained")

    # Dock rules from their stated definitions.
    for name, fn, want_cost, want_veh in (
            ("fifo", rule_fifo, 1390, 7),
            ("interval", rule_interval, 1762, 9),
            ("maxwait", rule_maxwait, 1492, 8)):
        c, v = fn(ORDERS, PARAMS)
        check(abs(c - want_cost) < 1e-9 and v == want_veh,
              "rule %s re-derived %d / %d trucks"
              % (name, want_cost, want_veh))
        check(c > milp_cost,
              "rule %s loses to the optimum" % name)

    # Scenarios by MILP.
    scenarios = [
        ("bigtruck", ORDERS, [12, 180, 4], 986, 5),
        ("holding12", ORDERS, [10, 180, 12], 1440, 7),
        ("cheapdispatch", ORDERS, [10, 60, 4], 480, 7),
        ("rush", ORDERS + [[6.0, 4]], PARAMS, 1242, 6),
    ]
    for name, orders, params, want_cost, want_veh in \
            scenarios:
        mc, _ch = milp_optimum(orders, params)
        check(abs(mc - want_cost) < 1e-6,
              "MILP scenario %s optimum %d" % (name,
                                               want_cost))
        rs = mod.solve_shipconsol(orders, params)
        check(abs(rs["cost"] - mc) < 1e-9
              and rs["vehicles"] == want_veh,
              "solver scenario %s == MILP, %d trucks"
              % (name, want_veh))
        rcs = recost_assign(orders, rs["assign"], params)
        check(rcs is not None
              and abs(rcs[0] - want_cost) < 1e-9,
              "scenario %s assignment re-costed" % name)

    # Sample end to end through mr.py, printed lines
    # parsed against the witness numbers above.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "shipconsol1132.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM orders 12 capacity 10 fixed 180 "
            "holding 4",
            "OPT cost 1098 vehicles 5 holding 198",
            "ASSIGN 1 2 3 1 2 3 4 4 5 4 5 5 ",
            "TRUCK 1 dispatch 2.5 load 10 orders 1 4 ",
            "TRUCK 5 dispatch 12.0 load 10 orders "
            "9 11 12 ",
            "HEUR fifo vehicles 7 cost 1390",
            "HEUR interval vehicles 9 cost 1762",
            "HEUR maxwait vehicles 8 cost 1492",
            "SCEN bigtruck cost 986 vehicles 5 assign "
            "1 1 2 2 3 3 4 4 5 5 5 5 ",
            "SCEN holding12 cost 1440 vehicles 7 assign "
            "2 1 1 2 3 4 5 6 6 7 7 7 ",
            "SCEN cheapdispatch cost 480 vehicles 7 "
            "assign 2 1 1 2 3 4 5 6 6 7 7 7 ",
            "SCEN rush cost 1242 vehicles 6 assign "
            "2 1 1 2 3 4 5 5 6 5 6 6 4 "):
        check(want in lines, "sample prints: %s" % want)

    # Seeded random small instances vs brute force.
    rng = random.Random(1132)
    for trial in range(40):
        n = rng.randint(5, 9)
        t = 0.0
        orders = []
        for _i in range(n):
            t += rng.choice([0.0, 0.5, 1.0, 1.5])
            orders.append([t, rng.randint(1, 7)])
        params = [rng.choice([8, 10, 12]),
                  rng.choice([40, 90, 180]),
                  rng.choice([0, 2, 4, 9])]
        brute = brute_optimum(orders, params)
        rr = mod.solve_shipconsol(orders, params)
        check(abs(rr["cost"] - brute) < 1e-9,
              "random %d solver == enumeration" % trial)
        rcr = recost_assign(orders, rr["assign"], params)
        check(rcr is not None
              and abs(rcr[0] - rr["cost"]) < 1e-9
              and rcr[1] == rr["vehicles"],
              "random %d assignment re-costed" % trial)

    failed = [label for ok, label in CHECKS if not ok]
    print("PASS %d/%d" % (len(CHECKS) - len(failed),
                          len(CHECKS)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
