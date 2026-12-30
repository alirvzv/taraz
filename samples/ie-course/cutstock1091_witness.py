#!/usr/bin/env python3
"""Independent witness: cutting stock (step 1091,
samples/ie-course/cutstock1091.m,
ext/misc/ext_ie1091.py).

The .m runs through Taraz itself.  Nothing is recomputed
with Taraz code and no method is shared with the solver:
every printed LP bound is re-derived by LP over the fully
enumerated pattern set (the solver never enumerates; it
prices patterns one at a time by knapsack), and the
printed dual prices are proved optimal from first
principles -- pi >= 0, pi.a <= 1 for EVERY enumerated
pattern, pi.d = bound.  Every printed integer optimum is
re-derived by breadth-first DP over capped demand states
(no MILP, no pattern pool).  Printed plans are checked
pattern by pattern (fits the bar, meets demand, counts
sum to the optimum), the LP plan likewise, and the shop
rules (first/best-fit decreasing, round-up) are
reimplemented in Python.  Then the ext solver is stressed
directly on random small instances against the same two
independent methods, with named-error checks.
Headline: bound 21.8333, optimum 22 bars against 25 by
first-fit decreasing and 23 by rounding the LP plan up.
"""
import importlib.util
import math
import os
import random
import subprocess
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
L0 = 600
W0 = [270, 235, 185, 180, 170]
D0 = [6, 20, 19, 7, 8]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1091.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1091", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def all_patterns(L, w):
    res = []

    def rec(i, rem, cur):
        if i == len(w):
            if any(cur):
                res.append(tuple(cur))
            return
        for k in range(rem // w[i] + 1):
            cur.append(k)
            rec(i + 1, rem - k * w[i], cur)
            cur.pop()

    rec(0, L, [])
    return res


def lp_bound_full(L, w, d):
    """LP optimum over every pattern, enumerated."""
    P = all_patterns(L, w)
    A = np.array(P, dtype=float).T
    res = linprog(np.ones(len(P)), A_ub=-A,
                  b_ub=-np.array(d, dtype=float),
                  bounds=(0, None), method="highs")
    assert res.success
    return float(res.fun), P


def _capped_shift(arr, axis, a, cap):
    """out[min(s+a, cap)] |= arr[s] along one axis."""
    arr = np.moveaxis(arr, axis, 0)
    out = np.zeros_like(arr)
    if a == 0:
        out[:] = arr
    elif a >= cap:
        out[cap] = arr.any(axis=0)
    else:
        out[a:cap] = arr[:cap - a]
        out[cap] = arr[cap - a:].any(axis=0)
    return np.moveaxis(out, 0, axis)


def dp_optimum(L, w, d):
    """Integer optimum by BFS over capped demand states:
    layer k is every production vector (capped at demand)
    reachable with k bars; the first layer containing the
    full-demand state is the optimum.  No MILP, no pool."""
    P = all_patterns(L, w)
    shape = tuple(x + 1 for x in d)
    seen = np.zeros(shape, dtype=bool)
    seen[(0,) * len(d)] = True
    frontier = seen.copy()
    target = tuple(d)
    bars = 0
    while not seen[target]:
        nxt = np.zeros(shape, dtype=bool)
        for a in P:
            shifted = frontier
            for axis in range(len(d)):
                shifted = _capped_shift(
                    shifted, axis, a[axis], d[axis])
            nxt |= shifted
        frontier = nxt & ~seen
        seen |= nxt
        bars += 1
        if bars > sum(d) + 1:
            raise AssertionError("DP did not converge")
    return bars


def fit_decreasing(L, w, d, mode):
    pieces = []
    for wi, di in zip(w, d):
        pieces += [wi] * di
    pieces.sort(reverse=True)
    rem = []
    for p in pieces:
        if mode == 1:
            j = next((i for i in range(len(rem))
                      if rem[i] >= p), None)
        else:
            cand = [(rem[i] - p, i) for i in range(len(rem))
                    if rem[i] >= p]
            j = min(cand)[1] if cand else None
        if j is None:
            rem.append(L - p)
        else:
            rem[j] -= p
    return len(rem)


def plan_ok(L, w, d, plan, total, integer):
    """plan: [(pattern, x)]; fits, meets demand, sums."""
    prod = [0.0] * len(w)
    s = 0.0
    for a, x in plan:
        if sum(ai * wi for ai, wi in zip(a, w)) > L:
            return False
        if x <= 0 or (integer and abs(x - round(x)) > 1e-9):
            return False
        s += x
        for i in range(len(w)):
            prod[i] += a[i] * x
    return abs(s - total) < 1e-6 and all(
        prod[i] >= d[i] - 1e-9 for i in range(len(w)))


def script_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "cutstock1091.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "script runs")
    by = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok:
            by.setdefault(tok[0], []).append(tok)

    tok = by["PARAM"][0]
    check([int(tok[2]), int(tok[4]), int(tok[6]),
           int(tok[8])] == [600, 5, 60, 12455], "PARAM")
    for tok in by["WIDTH"]:
        i = int(tok[1])
        check([int(tok[2]), int(tok[3])]
              == [W0[i - 1], D0[i - 1]], "WIDTH %d" % i)

    bound_full, P = lp_bound_full(L0, W0, D0)
    opt_dp = dp_optimum(L0, W0, D0)
    tok = by["LP"][0]
    bound = float(tok[2])
    check(abs(bound - bound_full) < 1e-6
          and abs(bound - 21.833333) < 1e-6, "LP bound")
    check(int(tok[4]) == 9 and len(P) == 35,
          "pool 9 of 35 patterns")
    check(int(tok[8]) == 1, "certified flag")

    duals = [float(x) for x in by["DUALS"][0][1:]]
    check(len(duals) == 5 and all(p >= -1e-12
                                   for p in duals),
          "duals nonnegative")
    check(all(sum(p * a for p, a in zip(duals, pat))
              <= 1 + 1e-6 for pat in P),
          "duals price every pattern <= 1")
    check(abs(sum(p * di for p, di in zip(duals, D0))
              - bound) < 1e-6,
          "duals attain the bound (strong duality)")

    lp_plan = [(tuple(int(x) for x in tok[2:]),
                float(tok[1])) for tok in by["LPPLAN"]]
    check(plan_ok(L0, W0, D0, lp_plan, bound, False),
          "LP plan feasible, sums to bound")

    tok = by["OPT"][0]
    opt = int(tok[2])
    check(opt == opt_dp == 22, "OPT bars by DP")
    check(opt == math.ceil(bound - 1e-9),
          "OPT is ceil(bound): bound certifies it")
    check(int(tok[4]) == 745, "OPT waste")
    plan = [(tuple(int(x) for x in tok[2:]), int(tok[1]))
            for tok in by["PLAN"]]
    check(plan_ok(L0, W0, D0, plan, opt, True),
          "PLAN feasible, sums to optimum")

    tok = by["HEUR"][0]
    ffd = fit_decreasing(L0, W0, D0, 1)
    bfd = fit_decreasing(L0, W0, D0, 2)
    roundup = sum(math.ceil(x - 1e-9) for _, x in lp_plan)
    check([int(tok[2]), int(tok[4]), int(tok[6])]
          == [ffd, bfd, roundup] == [25, 25, 23],
          "HEUR ffd/bfd/roundup")

    for tok in by["BARLEN"]:
        Ls = int(tok[1])
        b_full, _ = lp_bound_full(Ls, W0, D0)
        o_dp = dp_optimum(Ls, W0, D0)
        price = 40 + 0.18 * Ls
        check(abs(float(tok[3]) - b_full) < 1e-6
              and int(tok[5]) == o_dp
              and abs(float(tok[7]) - price) < 1e-9
              and abs(float(tok[9]) - o_dp * price) < 1e-9,
              "BARLEN %d" % Ls)
    costs = {int(t[1]): float(t[9]) for t in by["BARLEN"]}
    check(min(costs, key=costs.get) == 650,
          "650 cm bar cheapest")

    scen = {tok[1]: tok for tok in by["SCEN"]}
    cases = {
        "kerf": (2 * L0 + 1, [2 * x + 1 for x in W0], D0),
        "demand20": (L0, W0,
                     [math.ceil(1.2 * x) for x in D0]),
        "rush185": (L0, W0, [6, 20, 29, 7, 8]),
        "drop270": (L0, W0[1:], D0[1:]),
    }
    for name, (L, w, d) in cases.items():
        tok = scen[name]
        b_full, _ = lp_bound_full(L, w, d)
        check(abs(float(tok[3]) - b_full) < 1e-6
              and int(tok[5]) == dp_optimum(L, w, d),
              "SCEN %s" % name)
    check(int(scen["kerf"][5]) == opt + 1,
          "kerf costs one whole bar")
    check(int(scen["demand20"][7])
          == fit_decreasing(L0, W0, cases["demand20"][2], 1)
          == 30, "SCEN demand20 ffd")
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    solve = load_solver().solve_cutstock
    rng = random.Random(1091)
    for t in range(80):
        L = rng.choice([40, 50, 60, 80, 100])
        m = rng.choice([2, 3, 4, 5])
        w = sorted(rng.sample(range(max(2, L // 6),
                                    L * 3 // 5), m),
                   reverse=True)
        d = [rng.randint(0, 18) for _ in range(m)]
        if not any(d):
            d[0] = 5
        r = solve(L, w, d)
        b_full, P = lp_bound_full(L, w, d)
        o_dp = dp_optimum(L, w, d)
        tag = "rand%d L=%d w=%s d=%s" % (t, L, w, d)
        check(abs(r["bound"] - b_full) < 1e-6,
              tag + " bound")
        check(r["opt"] == o_dp, tag + " opt")
        check(plan_ok(L, w, d, r["plan"], r["opt"], True),
              tag + " plan")
        check(plan_ok(L, w, d, r["lp_plan"], r["bound"],
                      False), tag + " lp_plan")
        check(all(p >= -1e-12 for p in r["duals"])
              and all(sum(p * a for p, a
                          in zip(r["duals"], pat))
                      <= 1 + 1e-6 for pat in P)
              and abs(sum(p * di for p, di
                          in zip(r["duals"], d))
                      - r["bound"]) < 1e-6,
              tag + " duals optimal")
        check(r["certified"]
              == (r["opt"] == math.ceil(r["bound"] - 1e-9)),
              tag + " certified flag honest")
        check(r["opt"] <= fit_decreasing(L, w, d, 1),
              tag + " opt <= ffd")

    for label, args in [
            ("width over stock", (100, [120], [1])),
            ("zero stock", (0, [10], [1])),
            ("negative demand", (100, [10], [-1])),
            ("all zero demand", (100, [10, 20], [0, 0])),
            ("length mismatch", (100, [10, 20], [1])),
            ("nonpositive width", (100, [0], [1]))]:
        try:
            solve(*args)
            check(False, "error case: " + label)
        except ValueError:
            check(True, "error case: " + label)
    return checks


if __name__ == "__main__":
    sc = script_checks()
    rc = random_checks()
    bad = [label for ok, label in sc + rc if not ok]
    print("PASS %d/%d (script %d, random %d)"
          % (len(sc) + len(rc) - len(bad),
             len(sc) + len(rc), len(sc), len(rc)))
    sys.exit(1 if bad else 0)
