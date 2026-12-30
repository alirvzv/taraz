#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: transit vehicle
scheduling / minimum fleet trip chaining (step 1127,
ext/misc/ext_ie1127.py, builtin tripchain).

No optimum is recomputed with Taraz code and no method
is shared with the solver: the solver is a minimum-cost
maximum-cardinality bipartite matching by successive
shortest augmenting paths, while this witness re-derives
the base optimum and two scenario optima by a Hungarian
assignment on the dummy-augmented matrix (scipy), and
checks the solver against brute-force matching
enumeration on 40 seeded small instances.  The two
dispatcher rules (first free bus, nearest free bus) are
reimplemented from their stated definitions, every
printed chaining is re-costed from the model definition,
the concurrency lower bound is recomputed from first
principles, named-error cases are checked, and the
builtin and the course sample are driven end to end
through mr.py.  Headline: optimum 5 buses / 36.00
deadhead minutes against 7 buses / 38.83 by first free
bus and 6 buses / 24.00 by nearest free bus -- the
nearest rule saves twelve deadhead minutes and pays a
sixth vehicle and driver for the whole peak.
"""
import importlib.util
import math
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
# trips rows [start end x1 y1 x2 y2]; terminals A centre,
# B east, C west, D north, E south, F NE, G SW, H SE.
TRIPS = [
    [0, 40, 0, 0, 6, 6],
    [50, 80, 6, 6, -6, -6],
    [70, 110, 0, 0, 6, 0],
    [80, 120, -6, 0, -6, -6],
    [95, 125, 6, 0, 0, 0],
    [95, 135, 0, 6, 0, 0],
    [130, 165, -6, -6, 0, 0],
    [135, 180, -6, 0, 0, -6],
    [145, 185, 0, 0, -6, -6],
    [145, 185, 6, -6, 0, 6],
    [160, 190, 6, 0, -6, -6],
    [170, 205, 0, 0, -6, -6],
]
PARAMS = [0.5, 5]
N = 12


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1127.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1127", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def deadhead(trips, i, j, speed):
    return math.hypot(trips[i][4] - trips[j][2],
                      trips[i][5] - trips[j][3]) / speed


def feasible(trips, i, j, params):
    speed, buffer = params
    return i != j and trips[i][1] \
        + deadhead(trips, i, j, speed) + buffer \
        <= trips[j][0] + 1e-9


def recost(succ, trips, params):
    """Re-cost a 1-based successor vector from the model
    definition.  Returns (fleet, deadhead, chains) or
    None when succ is not a valid chaining: every link
    feasible, indegree and outdegree at most one, every
    trip in exactly one chain."""
    n = len(trips)
    if len(succ) != n:
        return None
    pred = [0] * n
    total = 0.0
    for i, s in enumerate(succ):
        if s == 0:
            continue
        if not 1 <= s <= n or pred[s - 1] != 0:
            return None
        if not feasible(trips, i, s - 1, params):
            return None
        pred[s - 1] = i + 1
        total += deadhead(trips, i, s - 1, params[0])
    chains = []
    seen = 0
    for i in range(n):
        if pred[i] == 0:
            chain = []
            k = i
            while True:
                chain.append(k + 1)
                seen += 1
                if succ[k] == 0:
                    break
                k = succ[k] - 1
                if len(chain) > n:
                    return None
            chains.append(chain)
    if seen != n:
        return None
    return len(chains), total, chains


def hungarian_optimum(trips, params):
    """Independent witness: assignment on the 2n x 2n
    dummy-augmented matrix.  Real predecessor to real
    successor is a link at its deadhead cost, real to
    dummy ends a chain free, dummy to real starts a
    vehicle at BIG, dummy to dummy is free; minimising
    the total minimises fleet first, then deadhead.
    A different method from the solver's augmenting
    paths."""
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    n = len(trips)
    big = 10000.0
    cost = np.full((2 * n, 2 * n), 1e7)
    for i in range(n):
        for j in range(n):
            if feasible(trips, i, j, params):
                cost[i, j] = deadhead(trips, i, j,
                                      params[0])
        cost[i, n:] = 0.0
        cost[n:, i] = big
    cost[n:, n:] = 0.0
    rows, cols = linear_sum_assignment(cost)
    fleet = sum(1 for i, j in zip(rows, cols)
                if i >= n and j < n)
    total = sum(deadhead(trips, i, j, params[0])
                for i, j in zip(rows, cols)
                if i < n and j < n)
    return fleet, total


def brute_optimum(trips, params):
    """Enumerate every matching, no pruning, no memo.
    Small instances only.  Returns (fleet, deadhead)."""
    n = len(trips)
    best = [(-1, float("inf"))]

    def rec(i, used, links, total):
        if i == n:
            if links > best[0][0] or (
                    links == best[0][0]
                    and total < best[0][1]):
                best[0] = (links, total)
            return
        rec(i + 1, used, links, total)
        for j in range(n):
            if feasible(trips, i, j, params) \
                    and not used >> j & 1:
                rec(i + 1, used | 1 << j, links + 1,
                    total + deadhead(trips, i, j,
                                     params[0]))

    rec(0, 0, 0, 0.0)
    return n - best[0][0], best[0][1]


def rule_dispatch(trips, params, mode):
    """Dispatcher rules from their stated definitions,
    trips in timetable order (start, then number):
    mode 'first' sends the first free bus that can reach
    the trip, mode 'nearest' the nearest such bus.
    Returns (fleet, deadhead, chains)."""
    n = len(trips)
    order = sorted(range(n),
                   key=lambda i: (trips[i][0], i))
    last = []
    chains = []
    total = 0.0
    for i in order:
        cand = [v for v in range(len(last))
                if feasible(trips, last[v], i, params)]
        if not cand:
            last.append(i)
            chains.append([i + 1])
        else:
            if mode == "first":
                v = cand[0]
            else:
                v = min(cand, key=lambda v: deadhead(
                    trips, last[v], i, params[0]))
            total += deadhead(trips, last[v], i,
                              params[0])
            last[v] = i
            chains[v].append(i + 1)
    return len(last), total, chains


def base_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_tripchain(TRIPS, PARAMS)
    check(r["fleet"] == 5, "optimum fleet 5")
    check(abs(r["deadhead"] - 36.0) < 1e-9,
          "optimum deadhead 36.00")
    check(r["succ"] == [2, 8, 10, 7, 9, 11, 12,
                        0, 0, 0, 0, 0],
          "optimal successor vector")
    check(r["chains"] == [[1, 2, 8], [3, 10],
                          [4, 7, 12], [5, 9], [6, 11]],
          "optimal chains")
    check(r["links"] == 7 and r["trips"] == 12,
          "7 links over 12 trips")
    rc = recost(r["succ"], TRIPS, PARAMS)
    check(rc is not None and rc[0] == r["fleet"]
          and abs(rc[1] - r["deadhead"]) < 1e-9
          and rc[2] == r["chains"],
          "chaining re-costed from definition")
    wit_fleet, wit_dh = hungarian_optimum(TRIPS, PARAMS)
    check(wit_fleet == r["fleet"]
          and abs(wit_dh - r["deadhead"]) < 1e-9,
          "Hungarian witness agrees on optimum")
    # concurrency lower bound from first principles:
    # five trips are on the road together at the peak,
    # so five vehicles are necessary and the optimum
    # attains the bound.
    events = []
    for row in TRIPS:
        events.append((row[0], 1))
        events.append((row[1], -1))
    cur = peak = 0
    for _, delta in sorted(events,
                           key=lambda e: (e[0], e[1])):
        cur += delta
        peak = max(peak, cur)
    check(peak == 5, "concurrency bound is 5")
    check(r["fleet"] == peak,
          "optimum attains the concurrency bound")
    # mechanism: four of the seven links are same-
    # terminal turns with zero deadhead.
    zero = sum(1 for i, s in enumerate(r["succ"])
               if s and deadhead(TRIPS, i, s - 1,
                                 PARAMS[0]) == 0)
    check(zero == 4, "four zero-deadhead turns")
    # dispatcher rules from their definitions
    ff, fd, fchains = rule_dispatch(TRIPS, PARAMS,
                                    "first")
    check(ff == 7 and abs(fd - 38.83) < 0.01,
          "first free bus 7 buses / 38.83")
    check(fchains == [[1, 2, 7, 12], [3, 9], [4, 11],
                      [5], [6], [8], [10]],
          "first free bus chains")
    nf, nd, nchains = rule_dispatch(TRIPS, PARAMS,
                                    "nearest")
    check(nf == 6 and abs(nd - 24.0) < 1e-9,
          "nearest free bus 6 buses / 24.00")
    check(nchains == [[1, 2, 7, 12], [3, 10], [4],
                      [5, 9], [6, 11], [8]],
          "nearest free bus chains")
    check(ff > r["fleet"] and nf > r["fleet"],
          "both rules pay extra vehicles")
    check(nd < r["deadhead"],
          "nearest rule saves deadhead, pays a vehicle")
    # scenarios, each re-solved exactly; two also
    # certified by the Hungarian witness
    extra = TRIPS + [[100, 140, 0, 0, 6, -6]]
    scen = [
        ("buffer10", TRIPS, [0.5, 10], 6, 12.0,
         [2, 8, 11, 7, 9, 12, 0, 0, 0, 0, 0, 0], True),
        ("slow", TRIPS, [0.25, 5], 5, 72.0,
         [2, 8, 10, 7, 11, 9, 12, 0, 0, 0, 0, 0], True),
        ("extra", extra, PARAMS, 6, 12.0,
         [2, 8, 11, 7, 9, 12, 0, 0, 0, 0, 0, 0, 10],
         False),
        ("fast", TRIPS, [1, 5], 5, 14.49,
         [2, 7, 11, 8, 10, 9, 12, 0, 0, 0, 0, 0],
         False),
    ]
    for name, tr, par, fleet, dh, succ, witness in scen:
        rs = mod.solve_tripchain(tr, par)
        check(rs["fleet"] == fleet,
              "scenario %s fleet" % name)
        check(abs(rs["deadhead"] - dh) < 0.01,
              "scenario %s deadhead" % name)
        check(rs["succ"] == succ,
              "scenario %s successor vector" % name)
        rc = recost(rs["succ"], tr, par)
        check(rc is not None and rc[0] == rs["fleet"]
              and abs(rc[1] - rs["deadhead"]) < 1e-9,
              "scenario %s chaining re-costed" % name)
        if witness:
            wf, wd = hungarian_optimum(tr, par)
            check(wf == rs["fleet"]
                  and abs(wd - rs["deadhead"]) < 1e-9,
                  "Hungarian witness agrees on %s" % name)
    # fast scenario: both dispatcher rules attain five
    ff, _, _ = rule_dispatch(TRIPS, [1, 5], "first")
    nf, _, _ = rule_dispatch(TRIPS, [1, 5], "nearest")
    check(ff == 5 and nf == 5,
          "fast scenario rules attain the optimum fleet")
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    rng = random.Random(1127)
    terminals = [(0, 0), (6, 0), (-6, 0), (0, 6),
                 (0, -6), (6, 6), (-6, -6), (6, -6)]
    for trial in range(40):
        n = 5 + trial % 4
        trips = []
        for _ in range(n):
            start = rng.randrange(0, 170, 5)
            dur = rng.choice([20, 30, 40])
            x1, y1 = rng.choice(terminals)
            x2, y2 = rng.choice(terminals)
            trips.append([start, start + dur,
                          x1, y1, x2, y2])
        params = [rng.choice([0.25, 0.5, 1.0]),
                  rng.choice([0, 5, 10])]
        brute_fleet, brute_dh = brute_optimum(trips,
                                               params)
        r = mod.solve_tripchain(trips, params)
        check(r["fleet"] == brute_fleet
              and abs(r["deadhead"] - brute_dh) < 1e-9,
              "random %d solver == enumeration" % trial)
        rc = recost(r["succ"], trips, params)
        check(rc is not None and rc[0] == r["fleet"]
              and abs(rc[1] - r["deadhead"]) < 1e-9,
              "random %d chaining re-costed" % trial)
    # named errors, never silent approximation
    bad = [
        ("no trips", [], PARAMS),
        ("trip ends before it starts",
         [[50, 40, 0, 0, 6, 0]], PARAMS),
        ("zero-length trip",
         [[50, 50, 0, 0, 6, 0]], PARAMS),
        ("row wrong length",
         [[0, 40, 0, 0, 6]], PARAMS),
        ("nonfinite trip",
         [[0, 40, 0, 0, float("inf"), 0]], PARAMS),
        ("zero speed", TRIPS, [0, 5]),
        ("negative speed", TRIPS, [-0.5, 5]),
        ("negative buffer", TRIPS, [0.5, -1]),
        ("params wrong length", TRIPS, [0.5]),
        ("over trip cap",
         [[i * 60, i * 60 + 30, 0, 0, 6, 0]
          for i in range(81)], PARAMS),
    ]
    for label, tr, par in bad:
        try:
            mod.solve_tripchain(tr, par)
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

    trips_m = ("[0 40 0 0 6 6; 50 80 6 6 -6 -6; "
               "70 110 0 0 6 0; 80 120 -6 0 -6 -6; "
               "95 125 6 0 0 0; 95 135 0 6 0 0; "
               "130 165 -6 -6 0 0; 135 180 -6 0 0 -6; "
               "145 185 0 0 -6 -6; 145 185 6 -6 0 6; "
               "160 190 6 0 -6 -6; 170 205 0 0 -6 -6]")
    code = ("[succ, fleet, dh, info] = tripchain("
            + trips_m + ", [0.5 5]); "
            "fprintf('FLEET %d DH %.2f LINKS %d\\n', "
            "fleet, dh, info(2)); "
            "fprintf('SUCC %s\\n', "
            "sprintf('%d ', succ));")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("FLEET 5 DH 36.00 LINKS 7" in lines,
          "builtin prints 5 / 36.00 / 7")
    check("SUCC 2 8 10 7 9 11 12 0 0 0 0 0 " in lines,
          "builtin successor vector")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[succ, fleet, dh] = tripchain("
               "[0 30 0 0 6 0; 45 75 6 0 0 0], "
               "[0.5 5]); "
               "fprintf('EX %d %.2f %s\\n', fleet, dh, "
               "sprintf('%d ', succ));"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 1 0.00 2 0 " in out.stdout.splitlines(),
          "help example fleet 1 deadhead 0 succ 2 0")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "tripchain1127.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM trips 12 speed 0.50 buffer 5",
            "OPT fleet 5 deadhead 36.00 links 7",
            "SUCC 2 8 10 7 9 11 12 0 0 0 0 0 ",
            "CHAIN 1 2 8 ",
            "CHAIN 3 10 ",
            "CHAIN 4 7 12 ",
            "CHAIN 5 9 ",
            "CHAIN 6 11 ",
            "HEUR first fleet 7 deadhead 38.83",
            "HEUR nearest fleet 6 deadhead 24.00",
            "SCEN buffer10 fleet 6 deadhead 12.00 "
            "succ 2 8 11 7 9 12 0 0 0 0 0 0 ",
            "SCEN slow fleet 5 deadhead 72.00 "
            "succ 2 8 10 7 11 9 12 0 0 0 0 0 ",
            "SCEN extra fleet 6 deadhead 12.00 "
            "succ 2 8 11 7 9 12 0 0 0 0 0 0 10 ",
            "SCEN fast fleet 5 deadhead 14.49 "
            "succ 2 7 11 8 10 9 12 0 0 0 0 0 "):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1127(unittest.TestCase):
    def test_base_against_witness(self):
        checks = base_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1127 base checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_enumeration(self):
        checks = random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1127 random witness checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1127 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
