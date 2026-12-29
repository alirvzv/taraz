#!/usr/bin/env python3
"""Independent witness for dialaride1064.m (step 1064,
ext/misc/ext_ie1064.py): dial-a-ride / demand-responsive
paratransit, six paired pickup-and-delivery requests, one
three-seat vehicle, 55-minute maximum ride time.

Nothing is recomputed with Taraz code.  The .m script runs
through Taraz, then every printed number is re-derived by
other means:
(1) every exact optimum -- base, all eight constraint
    scenarios, all six request drops and both two-vehicle
    splits (every mask) -- by exhaustive depth-first
    enumeration of stop sequences with precedence,
    capacity and ride-time pruning and admissible lower
    bounds, a different method from the solver's
    label-setting DP over subsets, sharing no code.  The
    enumeration is lexicographic in (completion, total
    ride), so it also proves the printed total ride 182
    is the least among routes finishing at 154;
(2) the spanning-tree lower bound by Kruskal, where the
    .m uses Prim;
(3) all eight thumb rules reimplemented in Python with
    the stated tie rules, including regret-2 insertion
    and steepest pair-relocate local search;
(4) the printed route itself: a signed stop sequence
    serving every request once, pickup before delivery,
    capacity and ride cap respected, stop costs summing
    to the printed optimum and rides matching.
Then the ext solver is stressed directly: 200 random
small instances (including infeasible ones) where its
(cost, total ride) must equal the enumeration and its
route must validate, plus named-error checks.
Headline: optimum 154 (total ride 182, worst ride 55)
against 178 for the nearest-feasible-stop dispatcher
rule; bound 104; two vehicles finish at 91.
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
# requests [px py dx dy], as printed by the .m
P0 = [(-7, 12, -2, 3), (2, 3, 0, 9), (-9, -7, 8, 3),
      (12, -7, 2, 6), (12, 3, -4, 4), (-6, 13, 7, -3)]
DEPOT = (0, 0)
Q0 = 3
MR0 = 55
INF = float("inf")


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1064.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1064", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.solve_darp


def nodes_of(reqs, depot):
    return [depot] + [(r[0], r[1]) for r in reqs] \
        + [(r[2], r[3]) for r in reqs]


def dist_matrix(reqs, depot):
    pts = nodes_of(reqs, depot)
    return [[abs(a[0] - b[0]) + abs(a[1] - b[1])
             for b in pts] for a in pts]


def eval_signed(reqs, depot, seq, cap, max_ride):
    """Simulate a signed stop sequence (+i pickup, -i
    delivery, 1-based).  Returns (cost, total_ride,
    worst_ride, max_onboard, rides) or None if precedence,
    capacity or the ride cap is violated.  Partial
    sequences price the return to depot, as insertion
    needs."""
    n = len(reqs)
    dist = dist_matrix(reqs, depot)
    picked = [0] * n
    pick_time = [0.0] * n
    rides = [0.0] * n
    clock = 0.0
    cur = 0
    onboard = 0
    max_on = 0
    for code in seq:
        node = code if code > 0 else n - code
        arr = clock + dist[cur][node]
        if code > 0:
            if picked[code - 1] or onboard >= cap:
                return None
            picked[code - 1] = 1
            onboard += 1
            max_on = max(max_on, onboard)
            clock = arr + 3
            pick_time[code - 1] = clock
        else:
            i = -code - 1
            if picked[i] != 1:
                return None
            picked[i] = 2
            rides[i] = arr - pick_time[i]
            if rides[i] > max_ride + 1e-12:
                return None
            onboard -= 1
            clock = arr + 2
        cur = node
    return (clock + dist[cur][0], sum(rides),
            max(rides) if rides else 0.0, max_on, rides)


def brute(reqs, depot, cap, max_ride):
    """Exact lexicographic (completion, total ride) by
    exhaustive DFS over stop sequences.  Pruning is only
    by feasibility and admissible lower bounds, so the
    result is the true optimum; (inf, inf) if infeasible.
    Nodes: 0 depot, 1..n pickups, n+1..2n deliveries."""
    n = len(reqs)
    if n == 0:
        return 0.0, 0.0
    dist = dist_matrix(reqs, depot)
    direct = [dist[1 + i][1 + n + i] for i in range(n)]
    best = [INF, INF]
    seq = [x for i in range(n)
           for x in (i + 1, -(i + 1))]
    ev = eval_signed(reqs, depot, seq, cap, max_ride)
    if ev is not None:
        best = [ev[0], ev[1]]
    full = (1 << (2 * n)) - 1
    rem_svc = [0.0] * (full + 1)
    rem_maxd = [0.0] * (full + 1)
    for mask in range(full + 1):
        svc = 0.0
        mx = 0.0
        for i in range(n):
            if not mask >> i & 1:
                svc += 3
                mx = max(mx, dist[1 + i][0])
            if not mask >> (n + i) & 1:
                svc += 2
                mx = max(mx, dist[1 + n + i][0])
        rem_svc[mask] = svc
        rem_maxd[mask] = mx
    pick = [-1.0] * n

    def dfs(mask, last, clock, onboard, ride_done):
        if mask == full:
            tot = clock + dist[last][0]
            if (tot, ride_done) < (best[0], best[1]):
                best[0], best[1] = tot, ride_done
            return
        lb = clock + rem_svc[mask] + max(dist[last][0],
                                         rem_maxd[mask])
        if lb > best[0] + 1e-12:
            return
        ride_lb = ride_done
        for i in range(n):
            if mask >> i & 1 and not mask >> (n + i) & 1:
                earliest = clock + dist[last][1 + n + i] \
                    - pick[i]
                if earliest > max_ride + 1e-12:
                    return  # stranded past the cap
                ride_lb += earliest
            elif not mask >> i & 1:
                ride_lb += direct[i]
        if lb >= best[0] - 1e-12 \
                and ride_lb >= best[1] - 1e-12:
            return
        cands = []
        for i in range(n):
            if not mask >> i & 1 and onboard < cap:
                cands.append(1 + i)
            if mask >> i & 1 and not mask >> (n + i) & 1:
                cands.append(1 + n + i)
        cands.sort(key=lambda x: (dist[last][x], x))
        for nxt in cands:
            arr = clock + dist[last][nxt]
            if nxt > n:
                i = nxt - 1 - n
                ride = arr - pick[i]
                if ride > max_ride + 1e-12:
                    continue
                dfs(mask | (1 << (n + i)), nxt, arr + 2,
                    onboard - 1, ride_done + ride)
            else:
                i = nxt - 1
                pick[i] = arr + 3
                dfs(mask | (1 << i), nxt, arr + 3,
                    onboard + 1, ride_done)
                pick[i] = -1.0

    dfs(0, 0, 0.0, 0, 0.0)
    return best[0], best[1]


# ---- thumb rules, reimplemented with the stated ties ----

def nearest_rule(reqs, depot, cap, max_ride):
    n = len(reqs)
    dist = dist_matrix(reqs, depot)
    picked = [0] * n
    pick_time = [0.0] * n
    clock = 0.0
    cur = 0
    onboard = 0
    seq = []
    for _ in range(2 * n):
        best = None
        for code in list(range(1, n + 1)) \
                + list(range(-1, -n - 1, -1)):
            i = abs(code) - 1
            if code > 0 and (picked[i] or onboard >= cap):
                continue
            if code < 0 and picked[i] != 1:
                continue
            node = code if code > 0 else n - code
            arr = clock + dist[cur][node]
            if code < 0 and arr - pick_time[i] > max_ride:
                continue
            if best is None or dist[cur][node] < best[0]:
                best = (dist[cur][node], code, arr)
        if best is None:
            return seq
        _, code, arr = best
        seq.append(code)
        cur = code if code > 0 else n - code
        i = abs(code) - 1
        if code > 0:
            picked[i] = 1
            onboard += 1
            clock = arr + 3
            pick_time[i] = clock
        else:
            picked[i] = 2
            onboard -= 1
            clock = arr + 2
    return seq


def insert_pair(seq, i, a, b):
    return seq[:a] + [i] + seq[a:b] + [-i] + seq[b:]


def cheapest_insertion(reqs, depot, seq, i, cap, max_ride):
    """(cost, seq) of the cheapest feasible insertion of
    request i (1-based), generation order a then b,
    strict improvement; also all feasible costs."""
    best_cost = INF
    best_seq = None
    costs = []
    for a in range(len(seq) + 1):
        for b in range(a, len(seq) + 1):
            cand = insert_pair(seq, i, a, b)
            ev = eval_signed(reqs, depot, cand, cap,
                             max_ride)
            if ev is None:
                continue
            costs.append(ev[0])
            if ev[0] < best_cost:
                best_cost = ev[0]
                best_seq = cand
    return best_cost, best_seq, costs


def insertion_rule(reqs, depot, order, cap, max_ride):
    seq = []
    for i in order:
        _, seq, _ = cheapest_insertion(
            reqs, depot, seq, i, cap, max_ride)
    return seq


def regret_rule(reqs, depot, cap, max_ride):
    n = len(reqs)
    left = list(range(1, n + 1))
    seq = []
    while left:
        pick = None
        for i in left:
            c1, cand, costs = cheapest_insertion(
                reqs, depot, seq, i, cap, max_ride)
            above = [c for c in costs if c > c1]
            regret = (min(above) - c1) if above else 0.0
            key = (-regret, c1, i)
            if pick is None or key < pick[0]:
                pick = (key, i, cand)
        seq = pick[2]
        left.remove(pick[1])
    return seq


def farthest_order(reqs, depot):
    def d(i):
        r = reqs[i - 1]
        return abs(depot[0] - r[0]) + abs(depot[1] - r[1])
    return sorted(range(1, len(reqs) + 1),
                  key=lambda i: (-d(i), i))


def local_search(reqs, depot, seq, cap, max_ride):
    n = len(reqs)
    best = eval_signed(reqs, depot, seq, cap, max_ride)[0]
    while True:
        cand_best = best
        cand_seq = list(seq)
        for i in range(1, n + 1):
            base = [x for x in seq if abs(x) != i]
            for a in range(len(base) + 1):
                for b in range(a, len(base) + 1):
                    s = insert_pair(base, i, a, b)
                    ev = eval_signed(reqs, depot, s, cap,
                                     max_ride)
                    if ev is None:
                        continue
                    if ev[0] < cand_best or (
                            ev[0] == cand_best
                            and s < cand_seq):
                        cand_best = ev[0]
                        cand_seq = s
        if cand_best < best:
            best = cand_best
            seq = cand_seq
        else:
            return list(seq)


def mst_kruskal(reqs, depot):
    pts = nodes_of(reqs, depot)
    edges = []
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            edges.append((abs(pts[a][0] - pts[b][0])
                          + abs(pts[a][1] - pts[b][1]),
                          a, b))
    parent = list(range(len(pts)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0
    taken = 0
    for w, a, b in sorted(edges):
        if find(a) != find(b):
            parent[find(a)] = find(b)
            total += w
            taken += 1
    assert taken == len(pts) - 1
    return total


def scenario(s):
    reqs, depot, cap, mr = P0, DEPOT, Q0, MR0
    if s == 1:
        cap = 2
    elif s == 2:
        cap = 4
    elif s == 3:
        mr = 40
    elif s == 4:
        mr = 45
    elif s == 5:
        mr = INF
    elif s == 6:
        reqs = [tuple(1.25 * x for x in r) for r in P0]
    elif s == 7:
        depot = (6, 0)
    elif s == 8:
        cap = 1
    return reqs, depot, cap, mr


def script_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "dialaride1064.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "script runs")
    by = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok:
            by.setdefault(tok[0], []).append(tok)

    tok = by["PARAM"][0]
    check([int(tok[i]) for i in (2, 4, 6, 8, 9)]
          == [6, 3, 55, 0, 0], "PARAM")
    for tok in by["REQ"]:
        i = int(tok[1])
        check([int(x) for x in tok[2:6]] == list(P0[i - 1]),
              "REQ %d coords" % i)
        r = P0[i - 1]
        check(int(tok[7]) == abs(r[0] - r[2])
              + abs(r[1] - r[3]), "REQ %d direct" % i)

    # exact base optimum by enumeration
    opt, opt_ride = brute(P0, DEPOT, Q0, MR0)
    tok = by["OPT"][0]
    check(float(tok[2]) == opt == 154, "OPT cost")
    check(float(tok[4]) == opt_ride == 182,
          "OPT total ride is lexicographic least")
    route = [int(x) for x in by["ROUTE"][0][1:]]
    rides = [float(x) for x in by["RIDES"][0][1:]]
    check(sorted(abs(x) for x in route)
          == [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6],
          "ROUTE serves each request twice")
    ev = eval_signed(P0, DEPOT, route, Q0, MR0)
    check(ev is not None, "ROUTE feasible")
    check(ev[0] == opt and ev[1] == opt_ride,
          "ROUTE cost and total ride")
    check(ev[4] == rides, "RIDES match route")
    check(float(tok[6]) == ev[2] == 55, "OPT worst ride")
    check(int(tok[8]) == ev[3] == 3, "OPT max onboard")

    # spanning-tree bound by Kruskal
    mst = mst_kruskal(P0, DEPOT)
    tok = by["BOUND"][0]
    check(int(tok[2]) == mst == 74, "BOUND mst")
    check(int(tok[4]) == 30, "BOUND service")
    check(int(tok[6]) == mst + 30 == 104, "BOUND value")
    check(mst + 30 <= opt, "BOUND below optimum")

    # thumb rules
    seq1 = [x for i in range(1, 7) for x in (i, -i)]
    rules = [seq1,
             nearest_rule(P0, DEPOT, Q0, MR0),
             insertion_rule(P0, DEPOT, list(range(1, 7)),
                            Q0, MR0),
             insertion_rule(P0, DEPOT,
                            farthest_order(P0, DEPOT),
                            Q0, MR0),
             regret_rule(P0, DEPOT, Q0, MR0)]
    rules.append(local_search(P0, DEPOT, rules[1],
                              Q0, MR0))
    rules.append(local_search(P0, DEPOT, rules[2],
                              Q0, MR0))
    rules.append(local_search(P0, DEPOT, rules[0],
                              Q0, MR0))
    for idx, tok in enumerate(by["RULE"]):
        ev = eval_signed(P0, DEPOT, rules[idx], Q0, MR0)
        check(int(tok[1]) == idx + 1, "RULE id")
        check(float(tok[3]) == ev[0],
              "RULE %d cost" % (idx + 1))
        check(float(tok[5]) == ev[1],
              "RULE %d total ride" % (idx + 1))
        check(float(tok[7]) == ev[2],
              "RULE %d worst ride" % (idx + 1))
        check([int(x) for x in tok[9:]] == rules[idx],
              "RULE %d seq" % (idx + 1))
    near = eval_signed(P0, DEPOT, rules[1], Q0, MR0)[0]
    check(near == 178, "nearest rule pays 178")
    check(abs((near - opt) / opt - 0.156) < 0.001,
          "nearest gap 15.6%")

    # scenarios and drops by enumeration
    for tok in by["SCEN"]:
        s = int(tok[1])
        want = brute(*scenario(s))
        check(float(tok[3]) == want[0],
              "SCEN %d cost" % s)
        check(float(tok[5]) == want[1],
              "SCEN %d total ride" % s)
    for tok in by["DROP"]:
        k = int(tok[1])
        sub = [r for i, r in enumerate(P0, 1) if i != k]
        want = brute(sub, DEPOT, Q0, MR0)
        check(float(tok[3]) == want[0], "DROP %d cost" % k)
        check(float(tok[5]) == opt - want[0],
              "DROP %d saving" % k)

    # two-vehicle splits over every mask
    subset_cost = {}
    for mask in range(1, 1 << 6):
        sub = [P0[i] for i in range(6) if mask >> i & 1]
        subset_cost[mask] = brute(sub, DEPOT, Q0, MR0)[0]
    best_make = best_tot = None
    for mask in range(1, (1 << 6) - 1):
        if not mask & 1:
            continue
        ca = subset_cost[mask]
        cb = subset_cost[((1 << 6) - 1) ^ mask]
        mk = (max(ca, cb), ca + cb, mask, ca, cb)
        tt = (ca + cb, mask, ca, cb)
        if best_make is None or mk < best_make:
            best_make = mk
        if best_tot is None or tt < best_tot:
            best_tot = tt
    tok = by["CREW2MAKE"][0]
    check([float(tok[i]) for i in (2, 4, 6, 8, 10)]
          == [float(x) for x in best_make], "CREW2MAKE")
    tok = by["CREW2TOTAL"][0]
    check([float(tok[i]) for i in (2, 4, 6, 8)]
          == [float(x) for x in best_tot], "CREW2TOTAL")
    check(best_make[0] == 91 and best_tot[0] == 168,
          "fleet headline numbers")
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    solve = load_solver()
    rng = random.Random(1064)
    infeasible = 0
    for trial in range(200):
        n = 4 if trial < 150 else 5
        reqs = [tuple(rng.randint(-12, 12)
                      for _ in range(4))
                for _ in range(n)]
        cap = rng.randint(1, 4)
        mr = rng.choice([25, 40, 55, 80, INF])
        cost, route, rides = solve(reqs, (0, 0), cap, mr)
        want_cost, want_ride = brute(reqs, (0, 0), cap, mr)
        check(cost == want_cost,
              "random %d cost" % trial)
        if cost == INF:
            infeasible += 1
            check(route == [] and rides == [],
                  "random %d infeasible shape" % trial)
        else:
            check(abs(sum(rides) - want_ride) < 1e-9,
                  "random %d total ride" % trial)
            ev = eval_signed(reqs, (0, 0), route, cap, mr)
            check(ev is not None and ev[0] == cost
                  and ev[4] == rides,
                  "random %d route valid" % trial)
    check(infeasible > 0, "random set includes infeasible")

    for label, args in [
            ("nine requests refused",
             ([(0, 0, 1, 0)] * 9, (0, 0), 3, 55)),
            ("zero seats refused",
             (P0, DEPOT, 0, MR0)),
            ("zero ride cap refused",
             (P0, DEPOT, Q0, 0))]:
        try:
            solve(*args)
            check(False, label)
        except ValueError:
            check(True, label)

    # register-level validation through the CLI
    with tempfile.NamedTemporaryFile(
            "w", suffix=".m", delete=False) as fh:
        fh.write("c = dialaride([1 0 4 0], [0 0], 0, 30);\n")
        bad = fh.name
    try:
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"), bad],
            capture_output=True, text=True, cwd=ROOT)
        check(out.returncode != 0
              and "dialaride" in out.stderr,
              "CLI rejects zero seats by name")
    finally:
        os.unlink(bad)
    return checks


def main():
    t0 = time.time()
    checks = script_checks()
    print("ie1064 script checks %d/%d in %.1fs"
          % (sum(1 for ok, _ in checks if ok), len(checks),
             time.time() - t0))
    t1 = time.time()
    rchecks = random_checks()
    print("ie1064 random witness checks %d/%d in %.1fs"
          % (sum(1 for ok, _ in rchecks if ok),
             len(rchecks), time.time() - t1))
    total = checks + rchecks
    passed = sum(1 for ok, _ in total if ok)
    print("PASS %d/%d" % (passed, len(total)))
    return 0 if passed == len(total) else 1


if __name__ == "__main__":
    sys.exit(main())
