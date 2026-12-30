#!/usr/bin/env python3
"""Independent witness for step 1187: exact kidney
exchange cycle packing (ext/misc/ext_ie1187.py,
builtin kidneyx, sample kidneyx1187.m).

Nothing here shares the solver's subset DP.  The
course optimum and the five scenario optima are
re-derived by a mixed-integer program (SciPy/
HiGHS: one binary variable per directed cycle,
one packing constraint per pair, objective total
weight with a small per-transplant bonus so the
matched count is certified among maximum-weight
packings), the solver is checked against the
same MILP on 40 seeded small instances, the two
planner rules (pairwise-only exchange; greedy
best-cycle-first) are reimplemented from their
stated definitions, and every printed cycle is
re-priced from the compat matrix.
"""
import copy
import importlib.util
import itertools
import os
import random

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))

COMPAT = [
    [0, 0, 13, 0, 13, 0, 0, 10, 5, 0, 0, 0],
    [12, 0, 0, 11, 0, 11, 9, 0, 0, 0, 12, 0],
    [8, 0, 0, 0, 0, 11, 0, 0, 0, 8, 0, 6],
    [5, 11, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 12, 11],
    [0, 0, 0, 0, 4, 0, 0, 0, 11, 0, 13, 0],
    [11, 0, 0, 9, 0, 0, 0, 0, 0, 0, 13, 0],
    [0, 0, 6, 0, 7, 0, 0, 0, 0, 12, 0, 10],
    [0, 0, 10, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [9, 0, 0, 0, 0, 7, 4, 0, 0, 0, 10, 0],
    [0, 0, 0, 8, 3, 0, 0, 0, 0, 0, 0, 9],
    [0, 0, 10, 0, 9, 11, 0, 0, 0, 11, 0, 0],
]
OPT_TOTAL = 122.0
OPT_MATCHED = 12
OPT_CYCLES = [(0, 7, 9), (1, 6, 3), (2, 5, 8),
              (4, 10, 11)]


def _scenarios():
    fail = copy.deepcopy(COMPAT)
    fail[9][0] = 0
    keep = [i for i in range(12) if i != 5]
    withdraw = [[COMPAT[i][j] for j in keep]
                for i in keep]
    new_edge = copy.deepcopy(COMPAT)
    new_edge[10][6] = 12
    equal = [[1 if x > 0 else 0 for x in row]
             for row in COMPAT]
    return [
        ("cycle4", COMPAT, 4, 124.0, 12),
        ("crossmatchFail", fail, 3, 91.0, 9),
        ("withdraw6", withdraw, 3, 91.0, 10),
        ("newEdge", new_edge, 3, 130.0, 12),
        ("equalWeights", equal, 3, 12.0, 12),
    ]


SCENARIOS = _scenarios()


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1187.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1187", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def all_cycles(compat, max_cycle):
    """Directed cycles by raw permutation: every
    ordering of every subset, kept once by
    requiring the smallest pair to lead."""
    n = len(compat)
    out = []
    for length in range(2, min(max_cycle, n) + 1):
        for perm in itertools.permutations(
                range(n), length):
            if perm[0] != min(perm):
                continue
            weight = 0.0
            for a, b in zip(perm, perm[1:] + perm[:1]):
                if compat[a][b] <= 0:
                    weight = None
                    break
                weight += compat[a][b]
            if weight is not None:
                out.append((weight, perm))
    return out


def milp_optimum(compat, max_cycle):
    """Cycle-packing MILP via SciPy/HiGHS.  The
    0.001-per-transplant bonus is below any
    whole-weight gap in these instances, so it
    only breaks ties toward more transplants,
    exactly the solver's stated objective order."""
    import numpy as np
    from scipy.optimize import (Bounds,
                                LinearConstraint,
                                milp)
    n = len(compat)
    cycles = all_cycles(compat, max_cycle)
    if not cycles:
        return 0.0, 0
    coeff = np.array([-(w + 0.001 * len(c))
                      for w, c in cycles])
    rows = np.zeros((n, len(cycles)))
    for j, (_w, cyc) in enumerate(cycles):
        for pair in cyc:
            rows[pair, j] = 1.0
    res = milp(coeff,
               integrality=np.ones(len(cycles)),
               bounds=Bounds(0, 1),
               constraints=LinearConstraint(
                   rows, -np.inf, np.ones(n)))
    if not res.success:
        raise RuntimeError("MILP failed: %s"
                           % res.message)
    total = 0.0
    matched = 0
    for x, (w, cyc) in zip(res.x, cycles):
        if x > 0.5:
            total += w
            matched += len(cyc)
    return total, matched


def greedy_rule(compat):
    """Best feasible cycle first (length 2 or 3),
    ties by lexicographically smallest cycle as
    listed from its smallest pair, repeat."""
    used = set()
    total = 0.0
    matched = 0
    cycles = sorted(all_cycles(compat, 3),
                    key=lambda t: (-t[0], t[1]))
    for weight, cyc in cycles:
        if any(p in used for p in cyc):
            continue
        used.update(cyc)
        total += weight
        matched += len(cyc)
    return total, matched


def reprice(compat, cycles):
    """Total weight of a printed packing, checked
    pair-disjoint with every donation edge
    compatible; None if infeasible."""
    seen = set()
    total = 0.0
    for cyc in cycles:
        for pair in cyc:
            if pair in seen:
                return None
            seen.add(pair)
        for a, b in zip(cyc, cyc[1:] + cyc[:1]):
            if compat[a][b] <= 0:
                return None
            total += compat[a][b]
    return total


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()

    # Course optimum by MILP, and the solver's own
    # cycles re-priced from the matrix.
    total, matched = milp_optimum(COMPAT, 3)
    check(total == OPT_TOTAL and matched
          == OPT_MATCHED,
          "MILP course optimum 122 / 12")
    r = mod.solve_kidneyx(COMPAT, 3)
    check(r["total"] == OPT_TOTAL
          and r["matched"] == OPT_MATCHED
          and r["ncycles"] == 4,
          "solver course optimum 122 / 12 / 4")
    check(reprice(COMPAT, r["cycles"]) == OPT_TOTAL,
          "solver cycles re-price to 122")
    check(reprice(COMPAT, OPT_CYCLES) == OPT_TOTAL
          and sum(len(c) for c in OPT_CYCLES) == 12,
          "printed cycles feasible, 122, 12 pairs")
    for cyc in OPT_CYCLES:
        w = sum(COMPAT[a][b] for a, b in
                zip(cyc, cyc[1:] + cyc[:1]))
        check(w > 0, "cycle %s weight positive"
              % (cyc,))
    # The best single cycle is the greedy trap.
    best = max(all_cycles(COMPAT, 3),
               key=lambda t: (t[0],))
    check(best == (33.0, (5, 10, 11)),
          "best single cycle (6 11 12) weight 33")

    # Planner rules from their definitions.
    total, matched = milp_optimum(COMPAT, 2)
    check((total, matched) == (63.0, 6),
          "pairwise-only optimum 63 / 6")
    check(greedy_rule(COMPAT) == (93.0, 9),
          "greedy best-cycle-first 93 / 9")

    # Scenarios by MILP and by the solver.
    for name, compat, mc, want_total, want_matched \
            in SCENARIOS:
        total, matched = milp_optimum(compat, mc)
        check((total, matched)
              == (want_total, want_matched),
              "MILP scenario %s %g / %d"
              % (name, want_total, want_matched))
        r = mod.solve_kidneyx(compat, mc)
        check((r["total"], r["matched"])
              == (want_total, want_matched)
              and reprice(compat, r["cycles"])
              == want_total,
              "solver scenario %s re-prices" % name)

    # Seeded small instances against the MILP.
    rng = random.Random(1187)
    for trial in range(40):
        n = rng.randint(2, 9)
        compat = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j and rng.random() < 0.35:
                    compat[i][j] = rng.randint(1, 15)
        mc = rng.choice([2, 3, 3, 4])
        want = milp_optimum(compat, mc)
        r = mod.solve_kidneyx(compat, mc)
        check((r["total"], r["matched"]) == want
              and reprice(compat, r["cycles"])
              == r["total"],
              "seeded instance %d n=%d K=%d"
              % (trial, n, mc))
    return checks


def main():
    checks = witness_checks()
    failed = [label for ok, label in checks if not ok]
    print("PASS %d/%d" % (len(checks) - len(failed),
                          len(checks)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
