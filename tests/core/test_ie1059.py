#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: rural postman / snow-plough arc routing
(step 1059, samples/ie-course/ruralpost1059.m,
ext/misc/ext_ie1059.py).

Independent witness, nothing recomputed with Taraz
code: the .m script runs through Taraz, then this test
re-derives every printed number by other means:
(1) every exact optimum -- base, all eight fragility
    scenarios and both two-crew splits (every one of
    the 126 masks) -- by Dijkstra over the
    (junction, served-mask) state space of the original
    graph, a different state space from the solver's
    shortest-path-plus-subset-DP, sharing no code;
(2) the odd-degree pairing lower bound by enumerating
    pairings of the odd junctions over independently
    computed shortest paths;
(3) all eight thumb rules reimplemented in Python with
    the stated tie rules, including steepest local
    search over relocate/swap/reverse moves;
(4) the printed route itself: closed walk from the
    depot, every step a real street, every required
    segment traversed, step costs summing to the
    printed optimum.
Then the ext solver is stressed directly: 400 random
small instances (plus 100 open tours) where its cost
must equal the state-space witness and its route must
validate as a feasible walk of that cost.
Headline: optimum 60 (service 48 + deadhead 12, and
the pairing bound proves 60 before enumeration)
against 106 for the nearest-unserved-street rule.
"""
import heapq
import importlib.util
import itertools
import os
import random
import subprocess
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
# edges (u, v, cost, required), 1-based as printed
E0 = [(1, 2, 7, 1), (1, 3, 11, 0), (3, 4, 4, 1),
      (3, 5, 10, 1), (5, 6, 11, 0), (3, 7, 8, 0),
      (4, 8, 5, 0), (2, 9, 2, 1), (8, 10, 11, 0),
      (6, 9, 8, 0), (1, 4, 8, 1), (2, 6, 8, 1),
      (2, 10, 2, 1), (6, 7, 7, 1), (5, 7, 8, 0)]
DEPOT = 1


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1059.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1059", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.solve_rpp


def witness(edges, depot, open_tour=False):
    """Exact optimum by Dijkstra over (node, served
    mask) on the original graph.  Edges 0-based."""
    req = [e for e in edges if e[3]]
    ridx = {}
    for i, (u, v, c, r) in enumerate(req):
        ridx[(min(u, v), max(u, v))] = i
    adj = {}
    for (u, v, c, r) in edges:
        adj.setdefault(u, []).append((v, c))
        adj.setdefault(v, []).append((u, c))
    full = (1 << len(req)) - 1
    dist = {(depot, 0): 0}
    pq = [(0, depot, 0)]
    best_open = None
    while pq:
        d, n, m = heapq.heappop(pq)
        if d > dist.get((n, m), float("inf")):
            continue
        if m == full and (open_tour or n == depot):
            return d
        for (w, c) in adj.get(n, ()):
            m2 = m
            k = (min(n, w), max(n, w))
            if k in ridx:
                m2 |= 1 << ridx[k]
            if d + c < dist.get((w, m2), float("inf")):
                dist[(w, m2)] = d + c
                heapq.heappush(pq, (d + c, w, m2))
    return best_open


def all_pairs(edges, nodes):
    adj = {}
    for (u, v, c, r) in edges:
        adj.setdefault(u, []).append((v, c))
        adj.setdefault(v, []).append((u, c))
    D = {}
    for s in nodes:
        dist = {s: 0}
        pq = [(0, s)]
        while pq:
            d, n = heapq.heappop(pq)
            if d > dist.get(n, float("inf")):
                continue
            for (w, c) in adj.get(n, ()):
                if d + c < dist.get(w, float("inf")):
                    dist[w] = d + c
                    heapq.heappush(pq, (d + c, w))
        D[s] = dist
    return D


def route_cost(edges, route):
    """Sum of step costs; None if a step is not a
    street.  Assumes no parallel edges (true here)."""
    cost = {}
    for (u, v, c, r) in edges:
        cost[(min(u, v), max(u, v))] = c
    total = 0
    for a, b in zip(route, route[1:]):
        k = (min(a, b), max(a, b))
        if k not in cost:
            return None
        total += cost[k]
    return total


def route_serves(edges, route):
    steps = {(min(a, b), max(a, b))
             for a, b in zip(route, route[1:])}
    return all((min(u, v), max(u, v)) in steps
               for (u, v, c, r) in edges if r)


# ---- thumb-rule replicas (1-based, as in the .m) -----
def fixed_order(E, D, req_rows, depot, seq):
    cur, total = depot, 0
    for t in seq:
        u, v, c, r = E[req_rows[t - 1] - 1]
        if D[cur][u] <= D[cur][v]:
            total += D[cur][u] + c
            cur = v
        else:
            total += D[cur][v] + c
            cur = u
    return total + D[cur][depot], list(seq)


def greedy_walk(E, D, req_rows, depot, mode):
    n = len(req_rows)
    left = [True] * n
    cur, total, seq = depot, 0, []
    for _ in range(n):
        best = None
        for i in range(n):
            if not left[i]:
                continue
            u, v, c, r = E[req_rows[i] - 1]
            for (a, b) in ((u, v), (v, u)):
                if mode == 1:
                    key = D[cur][a]
                elif mode == 2:
                    key = D[cur][a] + c
                else:
                    key = -D[cur][a]
                if best is None or key < best[0]:
                    best = (key, i, a, b)
        _, i, a, b = best
        total += D[cur][a] + E[req_rows[i] - 1][2]
        cur = b
        left[i] = False
        seq.append(i + 1)
    return total + D[cur][depot], seq


def seq_cost(E, D, req_rows, depot, seq):
    u, v, c, r = E[req_rows[seq[0] - 1] - 1]
    dp = [D[depot][u] + c, D[depot][v] + c]
    heads = [v, u]
    for t in seq[1:]:
        u, v, c, r = E[req_rows[t - 1] - 1]
        dp = [min(dp[0] + D[heads[0]][u],
                  dp[1] + D[heads[1]][u]) + c,
              min(dp[0] + D[heads[0]][v],
                  dp[1] + D[heads[1]][v]) + c]
        heads = [v, u]
    return min(dp[0] + D[heads[0]][depot],
               dp[1] + D[heads[1]][depot])


def local_search(E, D, req_rows, depot, seq):
    seq = list(seq)
    n = len(seq)
    best = seq_cost(E, D, req_rows, depot, seq)
    while True:
        cand_best, cand_seq = best, list(seq)
        cands = []
        for i in range(n):
            for j in range(n):
                s = list(seq)
                x = s.pop(i)
                s.insert(j, x)
                cands.append(s)
        for i in range(n):
            for j in range(i + 1, n):
                s = list(seq)
                s[i], s[j] = s[j], s[i]
                cands.append(s)
                cands.append(seq[:i] + seq[i:j + 1][::-1]
                             + seq[j + 1:])
        for s in cands:
            c = seq_cost(E, D, req_rows, depot, s)
            if c < cand_best or (c == cand_best
                                 and s < cand_seq):
                cand_best, cand_seq = c, s
        if cand_best >= best:
            return best, seq
        best, seq = cand_best, cand_seq


def scenario(s):
    E = [list(e) for e in E0]
    depot, open_tour = DEPOT, False
    if s == 1:
        E.pop(14)
    elif s == 2:
        E[3][2] = 20
    elif s == 3:
        E[4][3] = 1
    elif s == 4:
        E[3][3] = 0
    elif s == 5:
        depot = 8
    elif s == 6:
        open_tour = True
    elif s == 7:
        E.pop(1)
    elif s == 8:
        E.pop(8)
    edges = [(u - 1, v - 1, c, r) for (u, v, c, r) in E]
    return witness(edges, depot - 1, open_tour)


class TestIe1059(unittest.TestCase):
    def test_ruralpost1059(self):
        t0 = time.time()
        proc = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"),
             os.path.join(ROOT, "samples", "ie-course",
                          "ruralpost1059.m")],
            capture_output=True, text=True, timeout=900)
        self.assertEqual(proc.returncode, 0,
                         proc.stdout[-2000:] + proc.stderr)
        lines = [ln.split() for ln in
                 proc.stdout.splitlines() if ln.strip()]
        checks = []

        def check(cond, label):
            checks.append((bool(cond), label))
            self.assertTrue(cond, label)

        by = {}
        for tok in lines:
            by.setdefault(tok[0], []).append(tok)
        check(len(lines) == 38, "line count")
        check(by["PARAM"][0] == ["PARAM", "nodes", "10",
                                 "edges", "15", "required",
                                 "8", "depot", "1"], "PARAM")
        for i, tok in enumerate(by["EDGE"]):
            check([int(x) for x in tok[1:]]
                  == [i + 1] + list(E0[i]), "EDGE %d" % i)

        edges0 = [(u - 1, v - 1, c, r)
                  for (u, v, c, r) in E0]
        opt = witness(edges0, DEPOT - 1)
        tok = by["OPT"][0]
        service = sum(c for (u, v, c, r) in E0 if r)
        check(int(tok[2]) == opt == 60, "OPT cost")
        check(int(tok[4]) == service == 48, "OPT service")
        check(int(tok[6]) == opt - service == 12,
              "OPT deadhead")
        route = [int(x) for x in by["ROUTE"][0][1:]]
        check(route[0] == route[-1] == DEPOT,
              "route closed at depot")
        check(route_cost(E0, route) == opt,
              "route steps sum to optimum")
        check(route_serves(E0, route),
              "route serves every required segment")
        order = [int(x) for x in by["ORDER"][0][1:]]
        req_rows = [i + 1 for i, e in enumerate(E0) if e[3]]
        check(sorted(order) == req_rows,
              "ORDER is a permutation of required rows")

        # pairing bound
        deg = {}
        for (u, v, c, r) in E0:
            if r:
                deg[u] = deg.get(u, 0) + 1
                deg[v] = deg.get(v, 0) + 1
        odd = sorted(n for n, d in deg.items() if d % 2)
        D = all_pairs(E0, range(1, 11))
        pairings = []

        def pair_up(rest, acc):
            if not rest:
                pairings.append(acc)
                return
            for j in range(1, len(rest)):
                pair_up(rest[1:j] + rest[j + 1:],
                        acc + D[rest[0]][rest[j]])
        pair_up(odd, 0)
        tok = by["BOUND"][0]
        check(int(tok[2]) == service, "BOUND service")
        check([int(x) for x in tok[4:4 + len(odd)]] == odd,
              "BOUND odd junctions")
        check(int(tok[5 + len(odd)]) == min(pairings) == 12,
              "BOUND pairing deadhead")
        check(int(tok[7 + len(odd)]) == service
              + min(pairings) == opt,
              "BOUND meets optimum")

        # thumb rules
        cheap = sorted(range(1, 9),
                       key=lambda t: E0[req_rows[t - 1] - 1][2])
        dear = sorted(range(1, 9),
                      key=lambda t: -E0[req_rows[t - 1] - 1][2])
        rules = [
            fixed_order(E0, D, req_rows, DEPOT,
                        list(range(1, 9))),
            greedy_walk(E0, D, req_rows, DEPOT, 1),
            greedy_walk(E0, D, req_rows, DEPOT, 2),
            fixed_order(E0, D, req_rows, DEPOT, cheap),
            fixed_order(E0, D, req_rows, DEPOT, dear),
            greedy_walk(E0, D, req_rows, DEPOT, 3),
        ]
        rules.append(local_search(E0, D, req_rows, DEPOT,
                                  rules[1][1]))
        rules.append(local_search(E0, D, req_rows, DEPOT,
                                  rules[0][1]))
        for i, tok in enumerate(by["RULE"]):
            check(int(tok[1]) == i + 1, "RULE id")
            check(int(tok[3]) == rules[i][0],
                  "RULE %d cost" % (i + 1))
            check([int(x) for x in tok[5:]] == rules[i][1],
                  "RULE %d seq" % (i + 1))
        check(rules[1][0] == 106, "nearest rule pays 106")

        for tok in by["SCEN"]:
            s = int(tok[1])
            check(int(tok[3]) == scenario(s),
                  "SCEN %d cost" % s)

        # two-crew splits over every mask, witness-priced
        best_make = best_tot = None
        for mask in range(1, (1 << 8) - 1):
            if not mask & 1:
                continue
            ca = cb = None
            for crew in (0, 1):
                E = []
                for i, (u, v, c, r) in enumerate(edges0):
                    keep = r
                    if r:
                        pos = req_rows.index(i + 1)
                        in_a = (mask >> pos) & 1
                        keep = 1 if in_a == (crew == 0) else 0
                    E.append((u, v, c, keep))
                if crew == 0:
                    ca = witness(E, DEPOT - 1)
                else:
                    cb = witness(E, DEPOT - 1)
            mk = (max(ca, cb), ca + cb, mask, ca, cb)
            if best_make is None or mk < best_make:
                best_make = mk
            tt = (ca + cb, mask, ca, cb)
            if best_tot is None or tt < best_tot:
                best_tot = tt
        tok = by["CREW2MAKE"][0]
        check([int(tok[i]) for i in (2, 4, 6, 8, 10)]
              == list(best_make), "CREW2MAKE")
        tok = by["CREW2TOTAL"][0]
        check([int(tok[i]) for i in (2, 4, 6, 8)]
              == list(best_tot), "CREW2TOTAL")
        check(best_make[0] == 48 and best_tot[0] == 74,
              "crew headline numbers")
        print("ie1059 script checks %d/%d in %.1fs"
              % (sum(1 for ok, _ in checks if ok),
                 len(checks), time.time() - t0))

    def test_random_instances_vs_witness(self):
        solve_rpp = load_solver()
        rng = random.Random(1059)
        n_closed = n_open = 0
        for trial in range(500):
            n = rng.randint(5, 9)
            pairs = [(i, j) for i in range(n)
                     for j in range(i + 1, n)]
            rng.shuffle(pairs)
            tree = []
            for v in range(1, n):
                tree.append((rng.randrange(v), v))
            extra = [p for p in pairs
                     if p not in tree
                     and (p[1], p[0]) not in tree]
            rng.shuffle(extra)
            chosen = tree + extra[:rng.randint(0, 6)]
            k = rng.randint(1, min(8, len(chosen)))
            req_idx = set(rng.sample(range(len(chosen)), k))
            edges = [(u, v, rng.randint(1, 12),
                      1 if i in req_idx else 0)
                     for i, (u, v) in enumerate(chosen)]
            depot = rng.randrange(n)
            open_tour = trial >= 400
            cost, route, order = solve_rpp(
                edges, depot, open_tour)
            want = witness(edges, depot, open_tour)
            self.assertEqual(cost, want,
                             "trial %d" % trial)
            self.assertEqual(route[0], depot)
            if not open_tour:
                self.assertEqual(route[-1], depot)
            self.assertEqual(route_cost(edges, route), cost,
                             "route cost trial %d" % trial)
            self.assertTrue(route_serves(edges, route),
                            "route serves trial %d" % trial)
            self.assertEqual(
                sorted(order),
                sorted(i for i, e in enumerate(edges)
                       if e[3]))
            if open_tour:
                n_open += 1
            else:
                n_closed += 1
        print("ie1059 random witness PASS %d closed + "
              "%d open" % (n_closed, n_open))


if __name__ == "__main__":
    unittest.main()
