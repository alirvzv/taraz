#!/usr/bin/env python3
"""Independent witness for step 1180: exact empty
container repositioning (ext/misc/ext_ie1180.py,
builtin emptyrepo, sample emptyrepo1180.m).

Nothing here shares the solver's min-cost-flow
algorithm.  The course optimum and the five
scenario optima are re-derived by a mixed-integer
program (SciPy/HiGHS: integer lease, carry, move,
dispose and terminal variables under one balance
equation per port-week, lane caps on moves), the
solver is checked against the same MILP on 40
seeded small instances, the two planner rules
(no repositioning; next-week greedy balancing)
are reimplemented from their stated definitions,
and every printed plan aggregate is re-priced
from the model definition by simulating the
solver's move detail week by week.
"""
import copy
import importlib.util
import os
import random

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))

SUPPLY = [[50, 10, 0, 0, 0], [0, 0, 0, 30, 0],
          [0, 0, 0, 0, 0], [12, 0, 12, 0, 0]]
DEMAND = [[6, 6, 6, 6, 6], [4, 4, 4, 4, 10],
          [2, 3, 5, 8, 38], [5, 5, 5, 5, 5]]
LANE_COST = [[0, 70, 40, 50], [80, 0, 260, 100],
             [90, 110, 0, 70], [60, 110, 90, 0]]
LANE_CAP = [[0, 8, 5, 8], [8, 0, 20, 8],
            [8, 8, 0, 8], [8, 8, 3, 0]]
PARAMS = [300, 15, 20, 60]
OPT_COST = 13625.0
OPT_LEASED = 23
OPT_MOVED = 64
SCENARIOS = []


def _scenarios():
    cap3 = copy.deepcopy(LANE_CAP)
    cap3[0][2] = 3
    surge = copy.deepcopy(DEMAND)
    surge[2][4] = 48
    cheap = copy.deepcopy(LANE_COST)
    cheap[1][2] = 120
    return [
        ("lease180", SUPPLY, DEMAND, LANE_COST,
         LANE_CAP, [180, 15, 20, 60], 10350.0, 34, 41),
        ("capAC3", SUPPLY, DEMAND, LANE_COST, cap3,
         PARAMS, 14895.0, 23, 58),
        ("surge48", SUPPLY, surge, LANE_COST,
         LANE_CAP, PARAMS, 16625.0, 33, 64),
        ("hold50", SUPPLY, DEMAND, LANE_COST,
         LANE_CAP, [300, 50, 20, 60], 17370.0, 23, 64),
        ("laneBC120", SUPPLY, DEMAND, cheap,
         LANE_CAP, PARAMS, 12230.0, 23, 47),
    ]


SCENARIOS = _scenarios()


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1180.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1180", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def milp_optimum(supply, demand, lane_cost, lane_cap,
                 params):
    """Integer program via SciPy/HiGHS.  Variables:
    lease[p,t], carry[p,t] (t < T-1), move[p,q,t]
    (p != q, t < T-1), dispose[p,t], terminal[p].
    One balance equation per port-week:
    supply + lease + carry-in + move-in
      = demand + carry-out + move-out + dispose
        (+ terminal in the last week)."""
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)
    ports = len(supply)
    weeks = len(supply[0])
    lease_c, hold_c, salvage_c, dispose_c = params
    index = {}
    coeffs = []
    upper = []

    def var(key, coeff, ub):
        index[key] = len(coeffs)
        coeffs.append(coeff)
        upper.append(ub)

    for p in range(ports):
        for t in range(weeks):
            var(("lease", p, t), lease_c, demand[p][t])
            var(("dispose", p, t), dispose_c, np.inf)
            if t + 1 < weeks:
                var(("carry", p, t), hold_c, np.inf)
                for q in range(ports):
                    if q != p:
                        var(("move", p, q, t),
                            lane_cost[p][q],
                            lane_cap[p][q])
        var(("terminal", p), -salvage_c, np.inf)
    n = len(coeffs)
    rows = []
    rhs = []
    for p in range(ports):
        for t in range(weeks):
            row = np.zeros(n)
            row[index[("lease", p, t)]] += 1
            row[index[("dispose", p, t)]] -= 1
            if t > 0:
                row[index[("carry", p, t - 1)]] += 1
                for q in range(ports):
                    if q != p:
                        row[index[("move", q, p,
                                   t - 1)]] += 1
            if t + 1 < weeks:
                row[index[("carry", p, t)]] -= 1
                for q in range(ports):
                    if q != p:
                        row[index[("move", p, q, t)]] -= 1
            else:
                row[index[("terminal", p)]] -= 1
            rows.append(row)
            rhs.append(demand[p][t] - supply[p][t])
    res = milp(np.array(coeffs, dtype=float),
               integrality=np.ones(n),
               bounds=Bounds(0, np.array(upper,
                                         dtype=float)),
               constraints=LinearConstraint(
                   np.array(rows), np.array(rhs),
                   np.array(rhs)))
    assert res.success, res.message
    return float(res.fun)


def reprice(supply, demand, lane_cost, lane_cap,
            params, result):
    """Simulate the solver's move detail from the
    model definition: inventory never negative,
    lane caps respected, demand met from inventory
    plus the printed lease matrix, and the total
    rebuilt from lease, hold, lane, dispose and
    salvage terms.  Dispose is taken as the
    residual the balance needs; the course plan
    disposes of nothing."""
    ports = len(supply)
    weeks = len(supply[0])
    lease_c, hold_c, salvage_c, dispose_c = params
    arrivals = [[0] * ports for _ in range(weeks)]
    move_cost = 0.0
    per_lane_week = {}
    for p, q, t, x in result["move_detail"]:
        assert 0 <= t < weeks - 1 and p != q and x > 0
        per_lane_week[(p, q, t)] = \
            per_lane_week.get((p, q, t), 0) + x
        assert per_lane_week[(p, q, t)] \
            <= lane_cap[p][q], (p, q, t)
        arrivals[t + 1][q] += x
        move_cost += x * lane_cost[p][q]
    sent = [[0] * ports for _ in range(weeks)]
    disposed = 0
    for p, q, t, x in result["move_detail"]:
        sent[t][p] += x
    for p, t, x in result["dispose_detail"]:
        sent[t][p] += x
        disposed += x
    inv = [0] * ports
    carry_units = 0
    for t in range(weeks):
        for p in range(ports):
            inv[p] += supply[p][t] + arrivals[t][p] \
                + result["lease"][p][t]
            assert result["lease"][p][t] \
                <= demand[p][t]
            inv[p] -= demand[p][t] + sent[t][p]
            assert inv[p] >= 0, (p, t, inv[p])
        if t + 1 < weeks:
            carry_units += sum(inv)
    leftover = sum(inv)
    total = lease_c * result["leased"] \
        + hold_c * carry_units + move_cost \
        + dispose_c * disposed \
        - salvage_c * leftover
    return total, leftover, carry_units


def rule(supply, demand, lane_cost, lane_cap, params,
         mode):
    """Planner rules from their stated definitions.
    Mode 1: never reposition; lease every local
    shortage.  Mode 2: next-week greedy -- after
    meeting this week's demand, look only at next
    week's deficit per port (demand minus yard
    stock minus next supply) and fill it from
    surplus ports cheapest lane first, keeping a
    reserve for the sending port's own next-week
    demand net of its next supply, never sailing
    a lane that costs at least the lease rate.
    Returns (cost, leased, moved, leftover)."""
    ports = len(supply)
    weeks = len(supply[0])
    lease_c, hold_c, salvage_c, _dispose_c = params
    inv = [0] * ports
    arrivals = [[0] * ports for _ in range(weeks)]
    leased = 0
    moved = 0
    move_cost = 0.0
    carry_units = 0
    for t in range(weeks):
        for p in range(ports):
            inv[p] += supply[p][t] + arrivals[t][p]
            use = min(inv[p], demand[p][t])
            inv[p] -= use
            leased += demand[p][t] - use
        if t + 1 < weeks:
            if mode == 2:
                deficit = [
                    max(0, demand[q][t + 1] - inv[q]
                        - supply[q][t + 1])
                    for q in range(ports)]
                reserve = [
                    max(0, demand[p][t + 1]
                        - supply[p][t + 1])
                    for p in range(ports)]
                lanes = sorted(
                    (lane_cost[p][q], p, q)
                    for p in range(ports)
                    for q in range(ports) if p != q)
                for c, p, q in lanes:
                    if c >= lease_c:
                        continue
                    x = min(lane_cap[p][q], deficit[q],
                            max(0, inv[p] - reserve[p]))
                    if x > 0:
                        inv[p] -= x
                        arrivals[t + 1][q] += x
                        deficit[q] -= x
                        moved += x
                        move_cost += x * c
            carry_units += sum(inv)
    total = leased * lease_c + move_cost \
        + carry_units * hold_c \
        - sum(inv) * salvage_c
    return total, leased, moved, sum(inv)


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_emptyrepo(SUPPLY, DEMAND, LANE_COST,
                            LANE_CAP, PARAMS)
    check(r["cost"] == OPT_COST, "optimum cost 13625")
    check(r["leased"] == OPT_LEASED
          and r["moved"] == OPT_MOVED
          and r["leftover"] == 0
          and r["disposed"] == 0,
          "optimum leased 23 moved 64 leftover 0")
    # Lease count is arithmetic: demand 137 minus
    # supply 114 is 23, and every supplied box is
    # used, so routing is the whole decision.
    check(sum(sum(x) for x in DEMAND) == 137
          and sum(sum(x) for x in SUPPLY) == 114
          and r["leased"] == 137 - 114,
          "lease count fixed by totals 137-114=23")
    # The cheap capped lane sails full every week:
    # A->C cap 5, four sailing weeks, 20 boxes,
    # prepositioned for the week-5 peak of 38 at C.
    ac = [x for p, q, _t, x in r["move_detail"]
          if p == 0 and q == 2]
    check(ac == [5, 5, 5, 5] and r["moves"][0][2] == 20,
          "cheap lane A->C full 5+5+5+5=20")
    check(r["moves"][3][2] == 12
          and r["moves"][1][2] == 5,
          "D->C 12 and expensive B->C only 5")
    total, leftover, _carry = reprice(
        SUPPLY, DEMAND, LANE_COST, LANE_CAP, PARAMS, r)
    check(abs(total - r["cost"]) < 1e-9
          and leftover == 0,
          "optimum re-priced from definition")
    check(abs(milp_optimum(SUPPLY, DEMAND, LANE_COST,
                           LANE_CAP, PARAMS)
              - r["cost"]) < 1e-6,
          "MILP witness agrees on course optimum")
    # Planner rules from their stated definitions.
    for name, mode, want in (
            ("nomove", 1, (23050.0, 69, 0, 46)),
            ("greedy", 2, (14640.0, 23, 49, 0))):
        got = rule(SUPPLY, DEMAND, LANE_COST, LANE_CAP,
                   PARAMS, mode)
        check(got == want, "%s rule %s" % (name, want))
        check(abs((got[0] - r["cost"]) / r["cost"] * 100
                  - (69.2 if mode == 1 else 7.4))
              < 0.05,
              "%s percent above optimum" % name)
    # Greedy leases the same 23: it loses on routing,
    # sailing B->C 16 boxes at 260 in week 4 where
    # the optimum sails 5 and prepositioned instead.
    check(rule(SUPPLY, DEMAND, LANE_COST, LANE_CAP,
               PARAMS, 2)[1] == r["leased"],
          "greedy leases same 23, loses on routing")
    # Scenarios: MILP witness, solver agreement,
    # re-pricing from the definition.
    for name, s, d, co, ca, pa, want_cost, \
            want_leased, want_moved in SCENARIOS:
        rs = mod.solve_emptyrepo(s, d, co, ca, pa)
        check(rs["cost"] == want_cost,
              "scenario %s cost" % name)
        check(rs["leased"] == want_leased
              and rs["moved"] == want_moved,
              "scenario %s leased/moved" % name)
        check(abs(milp_optimum(s, d, co, ca, pa)
                  - rs["cost"]) < 1e-6,
              "scenario %s MILP agrees" % name)
        total, _left, _carry = reprice(s, d, co, ca,
                                       pa, rs)
        check(abs(total - rs["cost"]) < 1e-9,
              "scenario %s re-priced" % name)
    # Solver against the MILP on seeded small
    # instances (independent method, same model).
    rng = random.Random(1180)
    for trial in range(40):
        ports = rng.randint(2, 4)
        weeks = rng.randint(2, 4)
        s = [[rng.randint(0, 12) for _ in range(weeks)]
             for _ in range(ports)]
        d = [[rng.randint(0, 12) for _ in range(weeks)]
             for _ in range(ports)]
        co = [[0 if p == q else rng.choice(
            [20, 50, 90, 150, 260])
            for q in range(ports)]
            for p in range(ports)]
        ca = [[0 if p == q else rng.randint(0, 8)
               for q in range(ports)]
              for p in range(ports)]
        pa = [rng.choice([150, 300]),
              rng.choice([0, 15, 40]),
              rng.choice([0, 20]),
              rng.choice([30, 60])]
        got = mod.solve_emptyrepo(s, d, co, ca, pa)
        want = milp_optimum(s, d, co, ca, pa)
        check(abs(got["cost"] - want) < 1e-6,
              "seeded instance %d MILP agrees" % trial)
        total, _left, _carry = reprice(s, d, co, ca,
                                       pa, got)
        check(abs(total - got["cost"]) < 1e-9,
              "seeded instance %d plan valid" % trial)
    return checks


def main():
    checks = witness_checks()
    failed = [label for ok, label in checks if not ok]
    print("PASS %d/%d" % (len(checks) - len(failed),
                          len(checks)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
