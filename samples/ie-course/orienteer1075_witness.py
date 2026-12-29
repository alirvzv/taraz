#!/usr/bin/env python3
"""Independent witness: orienteering / selective routing
(step 1075, samples/ie-course/orienteer1075.m,
ext/misc/ext_ie1075.py).

The .m runs through Taraz itself.  Nothing is recomputed
with Taraz code: every printed optimum -- base, budget
sweep, congestion, moved depot and every single-site
drop -- is re-derived by exhaustive depth-first
enumeration of ordered subsets (every feasible route,
pruned only by the budget), a different method from the
solver's Held-Karp subset DP, sharing no code.  The one
exception is FULL (budget 10000), where enumeration is
every permutation: the full-tour time is re-derived by
a second, independently written subset DP in this file
(dict-based, no shared code) plus simulation of the
solver's own full route.  The printed base route and
each thumb-rule route are simulated stop by stop, and
the three thumb rules are reimplemented in Python with
the stated tie rules.  Then the ext solver is stressed
directly on random small instances against the same
enumeration, with route simulation, named-error checks
and one register-level CLI check.
Headline: optimum 170 in 120 minutes against 146 for
the profit-per-minute greedy rule.
"""
import importlib.util
import os
import random
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
# sites [x y profit service], as printed by the .m
C0 = [(-6, 2, 10, 4), (-9, -3, 12, 4), (-4, -7, 9, 3),
      (3, 9, 14, 5), (8, 6, 16, 5), (14, 10, 30, 6),
      (18, 4, 34, 6), (16, -6, 28, 5), (22, -2, 38, 8),
      (6, -11, 15, 4), (-12, 8, 18, 5), (11, 14, 24, 6)]
DEPOT = (0, 0)
T0 = 120


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1075.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1075", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.solve_orienteer


def dist_matrix(sites, depot):
    pts = [depot] + [(s[0], s[1]) for s in sites]
    return [[abs(a[0] - b[0]) + abs(a[1] - b[1])
             for b in pts] for a in pts]


def brute(sites, depot, budget):
    """Exact lexicographic (max profit, min time) by
    exhaustive DFS over ordered subsets.  A partial route
    is extended only while it can still drive home
    inside the budget, so every feasible route is
    visited and the result is the true optimum."""
    n = len(sites)
    dist = dist_matrix(sites, depot)
    best = [0.0, 0.0]

    def dfs(node, clock, prof, used):
        total = clock + dist[node][0]
        if total <= budget + 1e-12 and (
                prof > best[0]
                or (prof == best[0] and total < best[1])):
            best[0], best[1] = prof, total
        for j in range(n):
            if used >> j & 1:
                continue
            nt = clock + dist[node][j + 1] + sites[j][3]
            if nt + dist[j + 1][0] <= budget + 1e-12:
                dfs(j + 1, nt, prof + sites[j][2],
                    used | 1 << j)

    dfs(0, 0.0, 0.0, 0)
    return best[0], best[1]


def full_tour_dp(sites, depot):
    """Independent dict-based Held-Karp for the mandatory
    full tour (all sites), used only for the FULL line
    where enumeration would be every permutation."""
    n = len(sites)
    dist = dist_matrix(sites, depot)
    dp = {}
    for i in range(n):
        dp[(1 << i, i)] = dist[0][i + 1] + sites[i][3]
    for mask in range(1 << n):
        for last in range(n):
            cur = dp.get((mask, last))
            if cur is None:
                continue
            for j in range(n):
                if mask >> j & 1:
                    continue
                key = (mask | 1 << j, j)
                nt = cur + dist[last + 1][j + 1] \
                    + sites[j][3]
                if nt < dp.get(key, float("inf")):
                    dp[key] = nt
    full = (1 << n) - 1
    return min(dp[(full, last)] + dist[last + 1][0]
               for last in range(n))


def simulate(sites, depot, route):
    """Stop-by-stop simulation of a printed route
    (0 = depot at both ends).  Returns (profit, time) or
    None if a site repeats or an endpoint is wrong."""
    if not route or route[0] != 0 or route[-1] != 0:
        return None
    seen = route[1:-1]
    if len(set(seen)) != len(seen):
        return None
    if any(not 1 <= s <= len(sites) for s in seen):
        return None
    dist = dist_matrix(sites, depot)
    clock = 0.0
    prof = 0.0
    node = 0
    for s in seen:
        clock += dist[node][s] + sites[s - 1][3]
        prof += sites[s - 1][2]
        node = s
    return prof, clock + dist[node][0]


def greedy_append(sites, depot, budget, mode):
    """Python reimplementation of the .m append rules:
    mode 1 profit-per-minute, mode 2 nearest; ties to
    the lowest index."""
    n = len(sites)
    dist = dist_matrix(sites, depot)
    left = set(range(n))
    node, clock, prof = 0, 0.0, 0.0
    route = [0]
    while True:
        cand = None
        for j in sorted(left):
            drive = dist[node][j + 1]
            if clock + drive + sites[j][3] \
                    + dist[j + 1][0] > budget:
                continue
            score = (sites[j][2]
                     / max(1.0, drive + sites[j][3])
                     if mode == 1 else -drive)
            if cand is None or score > cand[0]:
                cand = (score, j, drive)
        if cand is None:
            break
        _score, j, drive = cand
        clock += drive + sites[j][3]
        prof += sites[j][2]
        node = j + 1
        left.remove(j)
        route.append(j + 1)
    return prof, clock + dist[node][0], route + [0]


def richest_first(sites, depot, budget):
    n = len(sites)
    dist = dist_matrix(sites, depot)
    order = sorted(range(n),
                   key=lambda i: (-sites[i][2], i))
    node, clock, prof = 0, 0.0, 0.0
    route = [0]
    for j in order:
        drive = dist[node][j + 1]
        if clock + drive + sites[j][3] \
                + dist[j + 1][0] <= budget:
            clock += drive + sites[j][3]
            prof += sites[j][2]
            node = j + 1
            route.append(j + 1)
    return prof, clock + dist[node][0], route + [0]


def script_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "orienteer1075.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "script runs")
    by = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok:
            by.setdefault(tok[0], []).append(tok)

    tok = by["PARAM"][0]
    check([int(tok[2]), int(tok[4]),
           int(tok[6]), int(tok[7])] == [12, 120, 0, 0],
          "PARAM")
    for tok in by["SITE"]:
        i = int(tok[1])
        check([int(x) for x in tok[2:6]] == list(C0[i - 1]),
              "SITE %d data" % i)

    # exact base optimum by enumeration
    opt, opt_time = brute(C0, DEPOT, T0)
    tok = by["OPT"][0]
    check(float(tok[2]) == opt == 170, "OPT profit")
    check(float(tok[4]) == opt_time == 120,
          "OPT time is lexicographic least")
    route = [int(x) for x in by["ROUTE"][0][1:]]
    check(int(tok[6]) == len(route) - 2 == 6, "OPT stops")
    sim = simulate(C0, DEPOT, route)
    check(sim is not None, "ROUTE feasible, no repeat")
    check(sim == (opt, opt_time),
          "ROUTE collects OPT inside budget")
    check(sorted(route[1:-1]) == [5, 6, 7, 8, 9, 12],
          "ROUTE is the eastern six")

    # thumb rules, reimplemented
    rules = {"ratio": greedy_append(C0, DEPOT, T0, 1),
             "nearest": greedy_append(C0, DEPOT, T0, 2),
             "profitfirst": richest_first(C0, DEPOT, T0)}
    for tok in by["RULE"]:
        name = tok[1]
        prof, total, rroute = rules[name]
        check(float(tok[2]) == prof
              and float(tok[3]) == total,
              "RULE %s profit/time" % name)
        check([int(x) for x in tok[4:]] == rroute,
              "RULE %s route" % name)
        check(simulate(C0, DEPOT, rroute)
              == (prof, total),
              "RULE %s route simulates" % name)
    check(rules["ratio"][0] == 146
          and rules["nearest"][0] == 112
          and rules["profitfirst"][0] == 130,
          "rule headline numbers")
    check(opt > rules["ratio"][0],
          "optimum beats best rule")

    # budget sweep by enumeration
    sweep = {int(tok[1]): (float(tok[2]), float(tok[3]))
             for tok in by["SWEEP"]}
    check(sorted(sweep) == list(range(60, 170, 10)),
          "SWEEP budgets")
    for tb in sorted(sweep):
        check(sweep[tb] == brute(C0, DEPOT, tb),
              "SWEEP %d optimum" % tb)
    check(sweep[120] == sweep[130] == (170.0, 120.0),
          "SWEEP plateau 120-130")

    # full mandatory tour: independent DP + solver route
    tok = by["FULL"][0]
    check(float(tok[1]) == sum(s[2] for s in C0) == 248,
          "FULL profit is the whole sheet")
    check(float(tok[2]) == full_tour_dp(C0, DEPOT) == 201,
          "FULL time by independent DP")
    solve = load_solver()
    prof, froute, ftime = solve(C0, DEPOT, 10000)
    check(simulate(C0, DEPOT, froute) == (prof, ftime)
          and sorted(froute[1:-1]) == list(range(1, 13)),
          "FULL solver route visits all twelve")

    # congestion: drives x1.25 via scaled coordinates
    cong = [(x * 1.25, y * 1.25, p, s)
            for (x, y, p, s) in C0]
    tok = by["CONGESTION"][0]
    check((float(tok[1]), float(tok[2]))
          == brute(cong, DEPOT, T0) == (130.0, 120.0),
          "CONGESTION optimum")
    tok = by["DEPOT10"][0]
    check((float(tok[1]), float(tok[2]))
          == brute(C0, (10, 0), T0) == (184.0, 119.0),
          "DEPOT10 optimum")

    # every single-site drop by enumeration
    drops = {int(tok[1]): (float(tok[2]), float(tok[3]))
             for tok in by["DROP"]}
    check(sorted(drops) == list(range(1, 13)),
          "DROP coverage")
    for i in range(1, 13):
        rest = C0[:i - 1] + C0[i:]
        check(drops[i] == brute(rest, DEPOT, T0),
              "DROP %d optimum" % i)
    check(drops[7][0] == 136
          and min(drops.values())[0] == 136,
          "site 7 is the costliest drop")
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    solve = load_solver()
    rng = random.Random(1075)
    for trial in range(120):
        n = rng.randint(1, 10)
        sites = [(rng.randint(-15, 15),
                  rng.randint(-15, 15),
                  rng.randint(1, 40),
                  rng.randint(0, 8))
                 for _ in range(n)]
        depot = (rng.randint(-5, 5), rng.randint(-5, 5))
        budget = rng.choice([25, 40, 60, 90, 130])
        prof, route, total = solve(sites, depot, budget)
        want = brute(sites, depot, budget)
        sim = simulate(sites, depot, route)
        check((prof, total) == want
              and sim == (prof, total)
              and total <= budget + 1e-12,
              "random %d optimum+route" % trial)

    # named errors, direct
    bad_cases = [
        ([(0, 0, 1, 1)] * 15, (0, 0), 100,
         "fifteen sites refused"),
        ([(0, 0, -1, 1)], (0, 0), 100,
         "negative profit refused"),
        ([(0, 0, 1, -1)], (0, 0), 100,
         "negative service refused"),
        ([(0, 0, 1, 1)], (0, 0), 0,
         "zero budget refused"),
        ([(0, 0, 1, 1)], (0, 0), -5,
         "negative budget refused"),
    ]
    for sites, depot, budget, label in bad_cases:
        try:
            solve(sites, depot, budget)
            check(False, label)
        except ValueError:
            check(True, label)

    # degenerate budgets: nothing fits, stay home
    prof, route, total = solve(C0, DEPOT, 5)
    check((prof, route, total) == (0.0, [0, 0], 0.0),
          "tiny budget returns empty route")
    prof, route, total = solve([], DEPOT, 100)
    check((prof, route, total) == (0.0, [0, 0], 0.0),
          "empty sheet returns empty route")

    # register-level validation through the CLI
    with tempfile.NamedTemporaryFile(
            "w", suffix=".m", delete=False) as fh:
        fh.write("p = orienteer([1 0 5], [0 0], 40);\n")
        bad = fh.name
    try:
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"), bad],
            capture_output=True, text=True, cwd=ROOT)
        check(out.returncode != 0
              and "orienteer" in out.stderr,
              "CLI rejects three-column C by name")
    finally:
        os.unlink(bad)
    return checks


def main():
    t0 = time.time()
    checks = script_checks()
    print("ie1075 script checks %d/%d in %.1fs"
          % (sum(1 for ok, _ in checks if ok), len(checks),
             time.time() - t0))
    t1 = time.time()
    rchecks = random_checks()
    print("ie1075 random witness checks %d/%d in %.1fs"
          % (sum(1 for ok, _ in rchecks if ok),
             len(rchecks), time.time() - t1))
    total = checks + rchecks
    passed = sum(1 for ok, _ in total if ok)
    print("PASS %d/%d" % (passed, len(total)))
    return 0 if passed == len(total) else 1


if __name__ == "__main__":
    sys.exit(main())
