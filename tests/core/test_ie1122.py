#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: weighted minimum
latency / traveling repairman (step 1122,
ext/misc/ext_ie1122.py, builtin minlatency).

No optimum is recomputed with Taraz code and no
method is shared with the solver: the solver is subset
dynamic programming that charges each leg to the
customers still waiting and never stores the clock,
while this witness re-derives the base optimum and two
scenario optima by branch-and-bound enumeration over
routes carrying the explicit clock, and checks the
solver against brute-force permutation enumeration on
40 seeded small instances.  The two operator rules
(exact shortest closed tour, nearest neighbour) are
reimplemented from their stated definitions, every
printed route is re-costed from the model definition,
named-error cases are checked, and the builtin and the
course sample are driven end to end through mr.py.
Headline: optimum 5829.71 against 7124.38 by the
shortest closed tour (+22.2%) and 9706.87 by nearest
neighbour (+66.5%), although the optimum drives the
most kilometres and finishes last.
"""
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
COORDS = [(0, 0), (34, 10), (38, 4), (30, 14),
          (36, -4), (-6, 4), (-5, -6), (4, 9),
          (-10, -1), (16, -10), (20, 12)]
WEIGHTS = [20, 14, 10, 6, 1, 1, 1.5, 0.8, 3, 2.5]
SERVICE = [30, 25, 20, 20, 15, 15, 10, 10, 20, 15]
PARAMS = [1]
N = 10


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1122.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1122", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def dist_matrix(coords, speed):
    return [[math.hypot(coords[i][0] - coords[j][0],
                        coords[i][1] - coords[j][1])
             / speed
             for j in range(len(coords))]
            for i in range(len(coords))]


def recost(route, coords, weights, service, params):
    """Re-cost a 1-based route from the model
    definition.  Returns (total, travel_km, finish,
    arrivals) or None when the route is not a
    permutation of the customers."""
    n = len(weights)
    if sorted(route) != list(range(1, n + 1)):
        return None
    speed = params[0]
    clock = 0.0
    prev = 0
    total = 0.0
    travel = 0.0
    arrivals = []
    for cust in route:
        leg = math.hypot(
            coords[prev][0] - coords[cust][0],
            coords[prev][1] - coords[cust][1])
        travel += leg
        clock += leg / speed
        arrivals.append(clock)
        total += weights[cust - 1] * clock
        clock += service[cust - 1]
        prev = cust
    return total, travel, clock, arrivals


def bb_optimum(coords, weights, service, params):
    """Independent witness: branch-and-bound over
    routes with the explicit clock.  A partial route is
    pruned when even arriving at every remaining
    customer after only its cheapest possible incoming
    leg cannot beat the incumbent.  Children are tried
    heaviest-first so a strong incumbent comes early;
    the bound, not the order, makes it exact."""
    n = len(weights)
    speed = params[0]
    D = dist_matrix(coords, speed)
    min_in = [min(D[i][j + 1] for i in range(n + 1)
                  if i != j + 1) for j in range(n)]
    best = [float("inf")]
    best_route = [None]

    def dfs(prev, mask, clock, cost, route):
        if mask == (1 << n) - 1:
            if cost < best[0]:
                best[0] = cost
                best_route[0] = list(route)
            return
        base = clock + (service[prev] if prev >= 0
                        else 0.0)
        bound = cost + sum(
            weights[j] * (base + min_in[j])
            for j in range(n) if not mask >> j & 1)
        if bound >= best[0] - 1e-12:
            return
        cand = [j for j in range(n)
                if not mask >> j & 1]
        cand.sort(key=lambda j: -weights[j]
                  / (D[prev + 1][j + 1] + 1.0))
        for j in cand:
            arr = base + D[prev + 1][j + 1]
            route.append(j + 1)
            dfs(j, mask | (1 << j), arr,
                cost + weights[j] * arr, route)
            route.pop()

    dfs(-1, 0, 0.0, 0.0, [])
    return best[0], best_route[0]


def brute_optimum(coords, weights, service, params):
    """Enumerate every route, no pruning, no memo.
    Small instances only."""
    n = len(weights)
    best = None
    for perm in itertools.permutations(range(1, n + 1)):
        rc = recost(list(perm), coords, weights,
                    service, params)
        if best is None or rc[0] < best:
            best = rc[0]
    return best


def tsp_closed_optimum(coords):
    """Exact shortest closed tour length, Held-Karp.
    A different objective from the solver's; used only
    to certify the shortest-tour baseline."""
    n = len(coords) - 1
    D = dist_matrix(coords, 1.0)
    dp = {}
    for j in range(n):
        dp[(1 << j, j)] = D[0][j + 1]
    for mask in range(1 << n):
        for last in range(n):
            if (mask, last) not in dp:
                continue
            for j in range(n):
                if mask >> j & 1:
                    continue
                cand = dp[(mask, last)] + D[last + 1][j + 1]
                key = (mask | (1 << j), j)
                if cand < dp.get(key, float("inf")):
                    dp[key] = cand
    full = (1 << n) - 1
    return min(dp[(full, j)] + D[j + 1][0]
               for j in range(n))


def rule_nn(coords):
    n = len(coords) - 1
    left = set(range(1, n + 1))
    route = []
    prev = 0
    while left:
        nxt = min(left, key=lambda j: math.hypot(
            coords[prev][0] - coords[j][0],
            coords[prev][1] - coords[j][1]))
        route.append(nxt)
        left.remove(nxt)
        prev = nxt
    return route


def base_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_minlatency(COORDS, WEIGHTS, SERVICE,
                             PARAMS)
    check(abs(r["total"] - 5829.707801870718) < 1e-9,
          "optimum 5829.71")
    check(r["route"] == [3, 1, 2, 4, 9, 10, 7, 5, 8, 6],
          "optimal route")
    check(abs(r["travel"] - 138.39470409186535) < 1e-9
          and abs(r["finish"] - 318.3947040918654) < 1e-9,
          "travel 138.39 km, finish 318.39")
    rc = recost(r["route"], COORDS, WEIGHTS, SERVICE,
                PARAMS)
    check(rc is not None
          and abs(rc[0] - r["total"]) < 1e-9
          and abs(rc[1] - r["travel"]) < 1e-9
          and abs(rc[2] - r["finish"]) < 1e-9,
          "route re-costed from definition")
    check(all(abs(a - b) < 1e-9 for a, b in
              zip(rc[3], r["arrivals"])),
          "arrivals match re-costing")
    wit, wit_route = bb_optimum(COORDS, WEIGHTS,
                                SERVICE, PARAMS)
    check(abs(wit - r["total"]) < 1e-9,
          "branch-and-bound witness agrees on optimum")
    check(wit_route == r["route"],
          "witness route is the solver route")
    # mechanism: east estate first in downtime order,
    # light workshops last, latest finish of the three
    check(r["route"][:4] == [3, 1, 2, 4],
          "east estate first")
    check(set(r["route"][-4:]) == {5, 6, 7, 8},
          "light workshops last")
    # shortest closed tour baseline, best direction
    tsp_route = [9, 4, 2, 1, 3, 10, 7, 5, 8, 6]
    rc_tsp = recost(tsp_route, COORDS, WEIGHTS,
                    SERVICE, PARAMS)
    closed = rc_tsp[1] + math.hypot(
        *COORDS[tsp_route[-1]])
    check(abs(closed - tsp_closed_optimum(COORDS))
          < 1e-9,
          "baseline tour is the exact shortest closed "
          "tour")
    check(abs(closed - 119.80) < 0.01,
          "closed tour 119.80 km")
    rc_rev = recost(tsp_route[::-1], COORDS, WEIGHTS,
                    SERVICE, PARAMS)
    check(rc_tsp[0] <= rc_rev[0],
          "tour traversed in its cheaper direction")
    check(abs(rc_tsp[0] - 7124.38) < 0.01,
          "tsp rule total 7124.38")
    check(rc_tsp[0] > r["total"],
          "tsp rule loses to optimum")
    check(abs(100 * (rc_tsp[0] - r["total"])
              / r["total"] - 22.2) < 0.05,
          "tsp gap 22.2%")
    # nearest neighbour baseline
    nn_route = rule_nn(COORDS)
    check(nn_route == [5, 8, 6, 7, 10, 3, 1, 2, 4, 9],
          "nn route from its definition")
    rc_nn = recost(nn_route, COORDS, WEIGHTS, SERVICE,
                   PARAMS)
    check(abs(rc_nn[0] - 9706.87) < 0.01,
          "nn rule total 9706.87")
    check(abs(100 * (rc_nn[0] - r["total"])
              / r["total"] - 66.5) < 0.05,
          "nn gap 66.5%")
    # the lesson in numbers: optimum drives most and
    # finishes last, yet waits cheapest
    check(r["travel"] > rc_tsp[1] > rc_nn[1],
          "optimum drives the most kilometres")
    check(r["finish"] > rc_tsp[2] > rc_nn[2],
          "optimum finishes last")
    # scenarios, each re-solved exactly; two also
    # certified by the branch-and-bound witness
    lights8 = [w * 8 if i in (4, 5, 6, 7) else w
               for i, w in enumerate(WEIGHTS)]
    cust1drop = [2] + WEIGHTS[1:]
    easthalf = [w / 2 if i < 4 else w
                for i, w in enumerate(WEIGHTS)]
    scen = [
        ("lights8", lights8, PARAMS, 10369.16,
         [6, 8, 5, 7, 3, 1, 2, 4, 9, 10], True),
        ("cust1drop", cust1drop, PARAMS, 4419.59,
         [3, 2, 4, 9, 10, 7, 5, 8, 6, 1], True),
        ("easthalf", easthalf, PARAMS, 3908.15,
         [10, 3, 1, 2, 4, 9, 7, 5, 8, 6], False),
        ("speed2", WEIGHTS, [2], 4288.10,
         [3, 1, 2, 4, 9, 10, 7, 5, 8, 6], False),
    ]
    for name, wts, par, want, route, witness in scen:
        rs = mod.solve_minlatency(COORDS, wts, SERVICE,
                                  par)
        check(abs(rs["total"] - want) < 0.01,
              "scenario %s total" % name)
        check(rs["route"] == route,
              "scenario %s route" % name)
        rc = recost(rs["route"], COORDS, wts, SERVICE,
                    par)
        check(rc is not None
              and abs(rc[0] - rs["total"]) < 1e-9,
              "scenario %s route re-costed" % name)
        if witness:
            wit, _ = bb_optimum(COORDS, wts, SERVICE,
                                par)
            check(abs(wit - rs["total"]) < 1e-9,
                  "branch-and-bound witness agrees "
                  "on %s" % name)
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    rng = random.Random(1122)
    for trial in range(40):
        n = 5 + trial % 3
        coords = [(0, 0)] + [
            (rng.randint(-40, 40), rng.randint(-40, 40))
            for _ in range(n)]
        weights = [rng.choice([0, 0.5, 1, 2, 5, 10, 20])
                   for _ in range(n)]
        if sum(weights) <= 0:
            weights[0] = 1
        service = [rng.randint(0, 30) for _ in range(n)]
        params = [rng.choice([0.5, 1, 1.5, 2])]
        brute = brute_optimum(coords, weights, service,
                              params)
        r = mod.solve_minlatency(coords, weights,
                                 service, params)
        check(abs(r["total"] - brute) < 1e-9,
              "random %d solver == enumeration" % trial)
        rc = recost(r["route"], coords, weights,
                    service, params)
        check(rc is not None
              and abs(rc[0] - r["total"]) < 1e-9,
              "random %d route re-costed" % trial)
    # named errors, never silent approximation
    bad = [
        ("negative weight", COORDS,
         [-1] + WEIGHTS[1:], SERVICE, PARAMS),
        ("all weights zero", COORDS, [0] * N, SERVICE,
         PARAMS),
        ("negative service", COORDS, WEIGHTS,
         [-5] + SERVICE[1:], PARAMS),
        ("weights wrong length", COORDS, WEIGHTS[:-1],
         SERVICE, PARAMS),
        ("service wrong length", COORDS, WEIGHTS,
         SERVICE + [5], PARAMS),
        ("zero speed", COORDS, WEIGHTS, SERVICE, [0]),
        ("negative speed", COORDS, WEIGHTS, SERVICE,
         [-1]),
        ("params wrong length", COORDS, WEIGHTS,
         SERVICE, [1, 2]),
        ("over customer cap",
         [(0, 0)] + [(i, i) for i in range(15)],
         [1] * 15, [5] * 15, PARAMS),
        ("depot only", [(0, 0)], [], [], PARAMS),
    ]
    for label, *args in bad:
        try:
            mod.solve_minlatency(*args)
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

    code = ("[route, arr, tot, info] = minlatency("
            "[0 0; 34 10; 38 4; 30 14; 36 -4; -6 4; "
            "-5 -6; 4 9; -10 -1; 16 -10; 20 12], "
            "[20 14 10 6 1 1 1.5 0.8 3 2.5], "
            "[30 25 20 20 15 15 10 10 20 15], [1]); "
            "fprintf('TOT %.2f TRAVEL %.2f FINISH %.2f"
            "\\n', tot, info(2), info(3)); "
            "fprintf('ROUTE %s\\n', "
            "sprintf('%d ', route));")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("TOT 5829.71 TRAVEL 138.39 FINISH 318.39"
          in lines,
          "builtin prints 5829.71 / 138.39 / 318.39")
    check("ROUTE 3 1 2 4 9 10 7 5 8 6 " in lines,
          "builtin route")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[route, arr, tot] = minlatency("
               "[0 0; 10 0; 12 3], [10 5], "
               "[20 10], [1]); "
               "fprintf('EX %.2f %s\\n', tot, "
               "sprintf('%d ', route));"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 268.03 1 2 " in out.stdout.splitlines(),
          "help example total 268.03 route 1 2")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "minlatency1122.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "OPT total 5829.71 travel 138.39 "
            "finish 318.39 route 3 1 2 4 9 10 7 5 8 6 ",
            "ARR 33.1 58.8 96.0 129.2 170.1 212.5 "
            "243.7 264.9 286.3 303.4 ",
            "HEUR tsp total 7124.38 gap 22.2 "
            "closed 119.80 finish 291.99 "
            "route 9 4 2 1 3 10 7 5 8 6 ",
            "HEUR nn total 9706.87 gap 66.5 "
            "travel 106.65 finish 286.65 "
            "route 5 8 6 7 10 3 1 2 4 9 ",
            "SCEN lights8 total 10369.16 "
            "route 6 8 5 7 3 1 2 4 9 10 ",
            "SCEN cust1drop total 4419.59 "
            "route 3 2 4 9 10 7 5 8 6 1 ",
            "SCEN easthalf total 3908.15 "
            "route 10 3 1 2 4 9 7 5 8 6 ",
            "SCEN speed2 total 4288.10 "
            "route 3 1 2 4 9 10 7 5 8 6 "):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1122(unittest.TestCase):
    def test_base_against_witness(self):
        checks = base_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1122 base checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_enumeration(self):
        checks = random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1122 random witness checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1122 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
