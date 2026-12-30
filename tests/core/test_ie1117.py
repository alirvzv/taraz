#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: inventory routing
(step 1117, ext/misc/ext_ie1117.py, builtin invroute).

No optimum is recomputed with Taraz code and no method
is shared with the solver: the solver is layered dynamic
programming over days with Held-Karp tours, while this
witness re-derives the base optimum and two scenario
optima by Dijkstra uniform-cost search over the state
graph -- a heap, no day layering, tours by permutation
enumeration -- and checks the solver against brute-force
enumeration of every feasible visit sequence on 40
seeded small instances.  The two operator rules are
reimplemented from their stated definitions, every
printed plan is re-costed from the model definition,
named-error cases are checked, and the builtin and the
course sample are driven end to end through mr.py.
Headline: optimum 686.83 for the week against 889.88
by fixed cluster rounds (+29.6%) and 1060.56 by the
reactive reorder-point rule (+54.4%).
"""
import heapq
import importlib.util
import itertools
import math
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
COORDS = [(0, 0), (30, 0), (34, 6), (28, -7),
          (-18, 10), (-22, -4), (6, 26)]
DEMAND = [20, 12, 8, 15, 10, 6]
TANK = [60, 60, 48, 45, 50, 36]
INIT = [25, 40, 30, 20, 35, 18]
PARAMS = [7, 90, 40, 1.2, 0.15, 1.5]
N = 6


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1117.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1117", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tour_len(mask, coords):
    """Optimal tour by permutation enumeration."""
    nodes = [i + 1 for i in range(len(coords) - 1)
             if mask >> i & 1]
    if not nodes:
        return 0.0
    dist = lambda a, b: math.hypot(
        coords[a][0] - coords[b][0],
        coords[a][1] - coords[b][1])
    return min(
        dist(0, p[0])
        + sum(dist(p[k], p[k + 1])
              for k in range(len(p) - 1))
        + dist(p[-1], 0)
        for p in itertools.permutations(nodes))


def recost(plan, coords, demand, tank, init, params):
    """Re-cost a plan from the model definition.
    Returns (total, transport, holding, salvage) or
    None when infeasible."""
    T, Q, F, perkm, hold, salvage = params
    n = len(demand)
    if len(plan) != T:
        return None
    inv = list(init)
    transport = holding = 0.0
    for mask in plan:
        fill = sum(tank[i] - inv[i] for i in range(n)
                   if mask >> i & 1)
        if fill > Q + 1e-9:
            return None
        if mask:
            transport += F + perkm * tour_len(mask,
                                              coords)
        inv = [(tank[i] if mask >> i & 1 else inv[i])
               - demand[i] for i in range(n)]
        if min(inv) < -1e-9:
            return None
        holding += hold * sum(inv)
    salv = salvage * sum(inv)
    return (transport + holding - salv, transport,
            holding, salv)


def dijkstra_optimum(coords, demand, tank, init,
                     params):
    """Independent witness: uniform-cost search over
    (day, inventory) states.  Edge costs are transport
    plus holding (nonnegative); the salvage credit is
    applied to the day-T states at the end."""
    T, Q, F, perkm, hold, salvage = params
    n = len(demand)
    tours = [tour_len(m, coords) for m in range(1 << n)]
    start = (0, tuple(init))
    dist = {start: 0.0}
    heap = [(0.0, start)]
    while heap:
        cost, (day, inv) = heapq.heappop(heap)
        if cost > dist.get((day, inv), 1e18) + 1e-12:
            continue
        if day == T:
            continue
        must = sum(1 << i for i in range(n)
                   if inv[i] < demand[i])
        for mask in range(1 << n):
            if mask & must != must:
                continue
            if sum(tank[i] - inv[i] for i in range(n)
                   if mask >> i & 1) > Q + 1e-9:
                continue
            end = tuple(
                (tank[i] if mask >> i & 1 else inv[i])
                - demand[i] for i in range(n))
            step = (F + perkm * tours[mask] if mask
                    else 0.0) + hold * sum(end)
            key = (day + 1, end)
            if cost + step < dist.get(key, 1e18) - 1e-12:
                dist[key] = cost + step
                heapq.heappush(heap, (cost + step, key))
    finals = [c - salvage * sum(inv)
              for (day, inv), c in dist.items()
              if day == T]
    return min(finals) if finals else None


def brute_optimum(coords, demand, tank, init, params):
    """Enumerate every feasible visit sequence, no
    memoisation.  Small instances only."""
    T, Q, F, perkm, hold, salvage = params
    n = len(demand)
    tours = [tour_len(m, coords) for m in range(1 << n)]
    best = [None]

    def dfs(day, inv, cost):
        if day == T:
            total = cost - salvage * sum(inv)
            if best[0] is None or total < best[0]:
                best[0] = total
            return
        must = sum(1 << i for i in range(n)
                   if inv[i] < demand[i])
        for mask in range(1 << n):
            if mask & must != must:
                continue
            if sum(tank[i] - inv[i] for i in range(n)
                   if mask >> i & 1) > Q + 1e-9:
                continue
            end = tuple(
                (tank[i] if mask >> i & 1 else inv[i])
                - demand[i] for i in range(n))
            step = (F + perkm * tours[mask] if mask
                    else 0.0) + hold * sum(end)
            dfs(day + 1, end, cost + step)

    dfs(0, tuple(init), 0.0)
    return best[0]


def rule_cluster():
    east, west = 0b000111, 0b111000
    return [east if t % 2 == 0 else west
            for t in range(7)]


def rule_reorder():
    inv = list(INIT)
    plan = []
    for _t in range(7):
        urg = [i for i in range(N)
               if inv[i] < 2.5 * DEMAND[i]]
        urg.sort(key=lambda i: (inv[i] >= DEMAND[i],
                                inv[i] / DEMAND[i], i))
        mask = load = 0
        for i in urg:
            fill = TANK[i] - inv[i]
            if load + fill <= PARAMS[1]:
                mask |= 1 << i
                load += fill
        plan.append(mask)
        inv = [(TANK[i] if mask >> i & 1 else inv[i])
               - DEMAND[i] for i in range(N)]
    return plan


def base_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_invroute(COORDS, DEMAND, TANK, INIT,
                           PARAMS)
    check(abs(r["total"] - 686.8302251662914) < 1e-9,
          "optimum 686.83")
    check(r["plan"] == [8, 5, 34, 24, 5, 0, 24],
          "optimal plan masks")
    check(r["dispatches"] == 6 and r["visits"] == 11,
          "6 dispatches, 11 visits")
    check(abs(r["transport"] - 700.9302251662914) < 1e-9
          and abs(r["holding"] - 135.9) < 1e-9
          and abs(r["salvage"] - 150.0) < 1e-9,
          "split transport/holding/salvage")
    rc = recost(r["plan"], COORDS, DEMAND, TANK, INIT,
                PARAMS)
    check(rc is not None
          and abs(rc[0] - r["total"]) < 1e-9,
          "plan re-costed from definition")
    wit = dijkstra_optimum(COORDS, DEMAND, TANK, INIT,
                           PARAMS)
    check(wit is not None
          and abs(wit - r["total"]) < 1e-9,
          "Dijkstra witness agrees on base optimum")
    # mechanism: customer 2 and 6 once each, day 6
    # parked, day-4 load exactly at capacity
    visits = [sum(1 for m in r["plan"] if m >> i & 1)
              for i in range(N)]
    check(visits == [2, 1, 2, 3, 2, 1],
          "visits per customer")
    check(r["plan"][5] == 0, "day 6 parked")
    inv = list(INIT)
    loads = []
    for mask in r["plan"]:
        loads.append(sum(TANK[i] - inv[i]
                         for i in range(N)
                         if mask >> i & 1))
        inv = [(TANK[i] if mask >> i & 1 else inv[i])
               - DEMAND[i] for i in range(N)]
    check(loads == [25, 81, 74, 90, 84, 0, 75],
          "daily loads, day 4 at capacity")
    # operator rules from their definitions
    for name, plan, want in (
            ("cluster", rule_cluster(), 889.881),
            ("reorder", rule_reorder(), 1060.5563)):
        rc = recost(plan, COORDS, DEMAND, TANK, INIT,
                    PARAMS)
        check(rc is not None
              and abs(rc[0] - want) < 1e-3,
              "%s rule total %.2f" % (name, want))
        check(rc[0] > r["total"],
              "%s rule loses to optimum" % name)
    check(sum(bin(m).count("1")
              for m in rule_cluster()) == 21,
          "cluster rule 21 visits")
    check(all(m for m in rule_reorder()),
          "reorder rule rolls all 7 days")
    # scenarios, each re-solved exactly; two also
    # certified by the Dijkstra witness
    scen = [
        ("fuel", DEMAND, [7, 90, 60, 1.8, 0.15, 1.5],
         1015.2467, 5, True),
        ("truck70", DEMAND, [7, 70, 40, 1.2, 0.15, 1.5],
         837.2412, 6, True),
        ("demand125", [d * 1.25 for d in DEMAND],
         PARAMS, 868.276, 7, False),
        ("hold3x", DEMAND, [7, 90, 40, 1.2, 0.45, 1.5],
         954.86, 6, False),
    ]
    for name, dem, par, want, disp, witness in scen:
        rs = mod.solve_invroute(COORDS, dem, TANK, INIT,
                                par)
        check(abs(rs["total"] - want) < 1e-3,
              "scenario %s total" % name)
        check(rs["dispatches"] == disp,
              "scenario %s dispatches" % name)
        rc = recost(rs["plan"], COORDS, dem, TANK, INIT,
                    par)
        check(rc is not None
              and abs(rc[0] - rs["total"]) < 1e-9,
              "scenario %s plan re-costed" % name)
        if witness:
            wit = dijkstra_optimum(COORDS, dem, TANK,
                                   INIT, par)
            check(wit is not None
                  and abs(wit - rs["total"]) < 1e-9,
                  "Dijkstra witness agrees on %s" % name)
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    rng = random.Random(1117)
    feasible = 0
    for trial in range(40):
        n = 3 if trial < 30 else 4
        coords = [(0, 0)] + [
            (rng.randint(-30, 30), rng.randint(-30, 30))
            for _ in range(n)]
        demand = [rng.randint(4, 16) for _ in range(n)]
        tank = [d * rng.choice([2, 3, 4, 5])
                for d in demand]
        init = [rng.randint(0, t) for t in tank]
        params = [4, rng.choice([40, 60, 90]),
                  rng.randint(10, 50),
                  round(rng.uniform(0.5, 2.0), 2),
                  round(rng.uniform(0.05, 0.4), 2),
                  round(rng.uniform(0, 2.0), 2)]
        brute = brute_optimum(coords, demand, tank,
                              init, params)
        try:
            r = mod.solve_invroute(coords, demand, tank,
                                   init, params)
            got = r["total"]
        except ValueError:
            got = None
        if brute is None:
            check(got is None,
                  "random %d both infeasible" % trial)
        else:
            feasible += 1
            check(got is not None
                  and abs(got - brute) < 1e-9,
                  "random %d solver == enumeration"
                  % trial)
    check(feasible >= 20,
          "at least 20 feasible random instances (%d)"
          % feasible)
    # named errors, never silent approximation
    bad = [
        ("tank under a day of demand",
         COORDS, DEMAND, [10] + TANK[1:], INIT, PARAMS),
        ("init outside tank",
         COORDS, DEMAND, TANK, [99] + INIT[1:], PARAMS),
        ("zero demand",
         COORDS, [0] + DEMAND[1:], TANK, INIT, PARAMS),
        ("zero capacity",
         COORDS, DEMAND, TANK, INIT,
         [7, 0, 40, 1.2, 0.15, 1.5]),
        ("horizon zero",
         COORDS, DEMAND, TANK, INIT,
         [0, 90, 40, 1.2, 0.15, 1.5]),
        ("horizon over cap",
         COORDS, DEMAND, TANK, INIT,
         [15, 90, 40, 1.2, 0.15, 1.5]),
        ("params wrong length",
         COORDS, DEMAND, TANK, INIT, [7, 90, 40]),
        ("infeasible tiny truck",
         COORDS, DEMAND, TANK, INIT,
         [7, 10, 40, 1.2, 0.15, 1.5]),
    ]
    for label, *args in bad:
        try:
            mod.solve_invroute(*args)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    code = ("[plan, routes, tot, split, info] = "
            "invroute([0 0; 30 0; 34 6; 28 -7; "
            "-18 10; -22 -4; 6 26], "
            "[20 12 8 15 10 6], [60 60 48 45 50 36], "
            "[25 40 30 20 35 18], "
            "[7 90 40 1.2 0.15 1.5]); "
            "fprintf('TOT %.2f DISP %d VIS %d\\n', "
            "tot, info(3), info(4)); "
            "fprintf('ROWSUM'); "
            "fprintf(' %d', sum(plan, 2)'); "
            "fprintf('\\n');")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("TOT 686.83 DISP 6 VIS 11" in lines,
          "builtin prints 686.83 / 6 / 11")
    check(" 1 2 2 2 2 0 2" in lines,
          "builtin plan row sums")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[plan, routes, tot] = invroute("
               "[0 0; 10 0; 12 3], [10 5], [30 20], "
               "[15 12], [3 40 20 1 0.1 1]); "
               "fprintf('EX %.2f\\n', tot);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 32.67" in out.stdout.splitlines(),
          "help example total 32.67")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "invroute1117.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "OPT total 686.83 transport 700.93 "
            "holding 135.90 salvage 150.00 "
            "dispatches 6 visits 11",
            "HEUR cluster total 889.88 gap 29.6 "
            "transport 986.63 holding 198.75 "
            "salvage 295.50",
            "HEUR reorder total 1060.56 gap 54.4 "
            "transport 1159.26 holding 166.80 "
            "salvage 265.50",
            "SCEN fuel total 1015.25 dispatches 5",
            "SCEN truck70 total 837.24 dispatches 6",
            "SCEN demand125 total 868.28 dispatches 7",
            "SCEN hold3x total 954.86 dispatches 6"):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1117(unittest.TestCase):
    def test_base_against_witness(self):
        checks = base_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1117 base checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_enumeration(self):
        checks = random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1117 random witness checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1117 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
