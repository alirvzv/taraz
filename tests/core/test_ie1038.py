#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: additive-manufacturing build batching
(step 1038, samples/ie-course/ambatch1038.m).

Independent witness, nothing recomputed with Taraz
code: the .m script runs through Taraz, then this
test re-derives every printed number by other means:
(1) the exact optimum of the base case, both curves
    and all eight fragility scenarios by enumerating
    every set partition of the parts (Bell(8) = 4140
    partitions, no dynamic programming, no memo);
(2) the base optimum and every plate-area curve
    point again as a set-partitioning MILP over all
    feasible builds, solved by SciPy/HiGHS;
(3) all seven thumb rules reimplemented in Python,
    including the deterministic steepest move/swap
    local search with its stated scan order;
(4) held-partition costs, feasibility flags and
    regrets of the fragility scenarios from the
    printed base builds;
(5) the number of optimal partitions, ordering
    claims between rules, and monotonicity of both
    curves.
Headline: optimum 27.75 h in 3 builds
{1,6,8} {2,3,4} {5,7}; first-fit by footprint
36.25 h (+30.6%), by height 30.75 h (+10.8%),
order-book first-fit 31.75 h (+14.4%) but its local
search reaches the optimum in 2 iterations, while
local search from footprint first-fit stalls at
30.75 h; singleton builds 71.5 h.
"""
import itertools
import math
import os
import subprocess
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
N = 8
DATA = [(220, 105), (340, 95), (240, 115), (220, 120),
        (160, 30), (350, 105), (220, 25), (250, 60)]
A0, S0, R0 = 900.0, 0.75, 10.0

# Run table mirroring the .m script: plate area,
# setup, rate, footprint scale, height scale,
# override (part, field, factor), target mask.
RUNS = []
RUNS.append((900, 0.75, 10, 1, 1, None, 255))
for a in (600, 700, 800, 1000, 1100):
    RUNS.append((a, 0.75, 10, 1, 1, None, 255))
for s in (0, 0.25, 1.5, 3, 6):
    RUNS.append((900, s, 10, 1, 1, None, 255))
RUNS += [
    (900, 0.75, 10, 1, 1, (4, 2, 1.25), 255),
    (900, 0.75, 10, 1, 1, (8, 2, 2.0), 255),
    (900, 0.75, 10, 1, 0.8, None, 255),
    (900, 0.75, 10, 1.1, 1, None, 255),
    (900, 0.75, 10, 1, 1, (6, 1, 1.3), 255),
    (900, 0.75, 6, 1, 1, None, 255),
    (900, 0.75, 10, 1, 1, None, 253),
    (900, 0.75, 10, 1, 1, (1, 2, 1.4), 255),
]


def run_parts(run):
    _, _, _, asc, hsc, ov, _ = run
    pa = [a * asc for a, h in DATA]
    ph = [h * hsc for a, h in DATA]
    if ov:
        t, field, factor = ov
        if field == 1:
            pa[t - 1] *= factor
        else:
            ph[t - 1] *= factor
    return pa, ph


def mask_stats(pa, ph):
    area = [0.0] * 256
    maxh = [0.0] * 256
    for mask in range(1, 256):
        for i in range(N):
            if mask >> i & 1:
                area[mask] += pa[i]
                maxh[mask] = max(maxh[mask], ph[i])
    return area, maxh


def partitions_of(target):
    """Yield every set partition of target as a list
    of masks, by choosing the block that contains the
    lowest remaining part.  No memoisation."""
    if target == 0:
        yield []
        return
    low = target & -target
    rest = target ^ low
    sub = rest
    while True:
        block = sub | low
        for tail in partitions_of(target ^ block):
            yield [block] + tail
        if sub == 0:
            break
        sub = (sub - 1) & rest


def brute_optimum(run):
    a_cap, setup, rate, _, _, _, target = run
    pa, ph = run_parts(run)
    area, maxh = mask_stats(pa, ph)
    best = math.inf
    best_parts = []
    count = 0
    for part in partitions_of(target):
        count += 1
        if any(area[b] > a_cap for b in part):
            continue
        cost = sum(setup + maxh[b] / rate for b in part)
        if cost < best - 1e-12:
            best = cost
            best_parts = [sorted(part)]
        elif abs(cost - best) <= 1e-12:
            best_parts.append(sorted(part))
    return best, best_parts, count


def milp_optimum(run):
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)
    a_cap, setup, rate, _, _, _, target = run
    pa, ph = run_parts(run)
    area, maxh = mask_stats(pa, ph)
    masks = [m for m in range(1, 256)
             if m & ~target == 0 and area[m] <= a_cap]
    c = np.array([setup + maxh[m] / rate for m in masks])
    aeq = np.array([[1.0 if (m >> i) & 1 else 0.0
                     for m in masks] for i in range(N)
                    if target >> i & 1])
    res = milp(c, integrality=np.ones(len(masks)),
               bounds=Bounds(0, 1),
               constraints=LinearConstraint(aeq, 1, 1))
    assert res.success, res.message
    chosen = [masks[i] for i in range(len(masks))
              if res.x[i] > 0.5]
    return res.fun, chosen


def build_cost(mask, area, maxh, setup=S0, rate=R0):
    if mask == 0:
        return 0.0
    return setup + maxh[mask] / rate


def thumb_rules():
    pa = [a for a, h in DATA]
    ph = [h for a, h in DATA]
    area, maxh = mask_stats(pa, ph)
    ord_area = sorted(range(N), key=lambda i: (-pa[i], i))
    ord_height = sorted(range(N),
                        key=lambda i: (-ph[i], i))

    def construct(order, mode):
        builds, barea = [], []
        for i in order:
            placed = False
            rng = (range(len(builds)) if mode == 1
                   else range(len(builds) - 1,
                              len(builds)) if builds
                   else range(0))
            for b in rng:
                if barea[b] + pa[i] <= A0:
                    builds[b] |= 1 << i
                    barea[b] += pa[i]
                    placed = True
                    break
            if not placed:
                builds.append(1 << i)
                barea.append(pa[i])
        return builds

    def total(builds):
        return sum(build_cost(b, area, maxh)
                   for b in builds)

    def local_search(builds):
        builds = list(builds)
        cur = total(builds)
        iters = 0
        while iters < 20:
            best_cost, best = cur, None
            nb = len(builds)
            for ai in range(nb):
                for i in range(N):
                    if not builds[ai] >> i & 1:
                        continue
                    na = builds[ai] ^ (1 << i)
                    for bi in range(nb + 1):
                        if bi == ai:
                            continue
                        nbm = (builds[bi] | (1 << i)
                               if bi < nb else 1 << i)
                        if area[nbm] > A0:
                            continue
                        new = (cur
                               - build_cost(builds[ai],
                                            area, maxh)
                               - (build_cost(builds[bi],
                                             area, maxh)
                                  if bi < nb else 0.0)
                               + build_cost(na, area, maxh)
                               + build_cost(nbm, area,
                                            maxh))
                        if new < best_cost - 1e-12:
                            best_cost = new
                            best = (1, ai, bi, i, -1)
            for ai in range(nb):
                for bi in range(ai + 1, nb):
                    for i in range(N):
                        if not builds[ai] >> i & 1:
                            continue
                        for j in range(N):
                            if not builds[bi] >> j & 1:
                                continue
                            na = (builds[ai] ^ (1 << i)
                                  | (1 << j))
                            nbm = (builds[bi] ^ (1 << j)
                                   | (1 << i))
                            if (area[na] > A0
                                    or area[nbm] > A0):
                                continue
                            new = (cur
                                   - build_cost(builds[ai],
                                                area, maxh)
                                   - build_cost(builds[bi],
                                                area, maxh)
                                   + build_cost(na, area,
                                                maxh)
                                   + build_cost(nbm, area,
                                                maxh))
                            if new < best_cost - 1e-12:
                                best_cost = new
                                best = (2, ai, bi, i, j)
            if best is None:
                break
            typ, ai, bi, i, j = best
            if typ == 1:
                builds[ai] ^= 1 << i
                if bi < len(builds):
                    builds[bi] |= 1 << i
                else:
                    builds.append(1 << i)
            else:
                builds[ai] = builds[ai] ^ (1 << i) | (1 << j)
                builds[bi] = builds[bi] ^ (1 << j) | (1 << i)
            builds = [b for b in builds if b]
            cur = best_cost
            iters += 1
        return builds, cur, iters

    rules = []
    rules.append(([1 << i for i in range(N)],
                  sum(S0 + h / R0 for a, h in DATA), 0))
    for order, mode in ((ord_area, 1), (ord_height, 1),
                        (ord_height, 2),
                        (list(range(N)), 1)):
        b = construct(order, mode)
        rules.append((b, total(b), 0))
    for src in (1, 4):  # rules 2 and 5, zero-based
        b, c, it = local_search(rules[src][0])
        rules.append((b, c, it))
    return rules


class TestIe1038(unittest.TestCase):
    def test_ambatch1038(self):
        t0 = time.time()
        proc = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"),
             os.path.join(ROOT, "samples", "ie-course",
                          "ambatch1038.m")],
            capture_output=True, text=True, timeout=900)
        elapsed = time.time() - t0
        self.assertEqual(proc.returncode, 0,
                         proc.stdout[-2000:] + proc.stderr)
        lines = [ln.split() for ln in
                 proc.stdout.splitlines() if ln.strip()]
        checks = []

        def check(cond, label):
            checks.append((bool(cond), label))
            self.assertTrue(cond, label)

        def close(x, y, tol=1e-6):
            return abs(x - y) <= tol * max(1.0, abs(y))

        by = {}
        for tok in lines:
            by.setdefault(tok[0], []).append(tok)
        check(len(lines) == 8 + 1 + 3 + 7 + 5 + 5 + 8,
              "line count")

        for i, tok in enumerate(by["PART"]):
            check(int(tok[1]) == i + 1
                  and close(float(tok[3]), DATA[i][0])
                  and close(float(tok[5]), DATA[i][1]),
                  "part %d data" % (i + 1))

        # Independent optima for every run.
        brute = [brute_optimum(r) for r in RUNS]
        check(brute[0][2] == 4140,
              "Bell(8) partitions enumerated")
        opt = float(by["OPT"][0][2])
        check(close(opt, brute[0][0]),
              "optimum vs partition enumeration")
        milp_base, milp_builds = milp_optimum(RUNS[0])
        check(close(opt, milp_base),
              "optimum vs SciPy MILP")
        check(close(sum(S0 + max(DATA[i][1] for i in range(N)
                                 if b >> i & 1) / R0
                        for b in milp_builds), opt),
              "MILP builds price to optimum")
        check(len(brute[0][1]) == 2,
              "exactly two optimal partitions")
        check(brute[0][1][0] != brute[0][1][1],
              "optimal partitions distinct")

        base_builds = [int(by["BUILD"][k][3])
                       for k in range(3)]
        check(sorted(base_builds) in brute[0][1],
              "printed builds are an optimal partition")
        tok = by["OPT"][0]
        sing = sum(S0 + h / R0 for a, h in DATA)
        check(int(tok[4]) == 3, "opt nBuilds")
        check(close(float(tok[6]), sing), "singleton total")
        check(close(float(tok[8]),
                    100 * (sing - opt) / sing),
              "save vs singleton pct")
        check(int(tok[10]) == math.ceil(
            sum(a for a, h in DATA) / A0),
            "min builds by area")
        check(close(float(tok[12]),
                    sum(a for a, h in DATA)), "total area")
        pa0 = [a for a, h in DATA]
        ph0 = [h for a, h in DATA]
        area0, maxh0 = mask_stats(pa0, ph0)
        check(close(float(tok[14]),
                    sum(maxh0[b] for b in base_builds)),
              "height sum of optimum")
        for k, tok in enumerate(by["BUILD"]):
            g = base_builds[k]
            check(int(tok[1]) == k + 1, "build id")
            check(int(tok[5]) == bin(g).count("1"),
                  "build %d n" % k)
            check(close(float(tok[7]), area0[g]),
                  "build %d area" % k)
            check(close(float(tok[9]), maxh0[g]),
                  "build %d maxh" % k)
            check(close(float(tok[11]),
                        S0 + maxh0[g] / R0),
                  "build %d time" % k)
            check(close(float(tok[13]),
                        100 * area0[g] / A0),
                  "build %d util" % k)
            check(close(float(tok[15]), A0 - area0[g]),
                  "build %d slack" % k)
            check(area0[g] <= A0, "build %d feasible" % k)

        rules = thumb_rules()
        rule_totals = []
        for r, tok in enumerate(by["RULE"]):
            builds, tot, iters = rules[r]
            rule_totals.append(float(tok[3]))
            check(int(tok[1]) == r + 1, "rule id")
            check(close(float(tok[3]), tot),
                  "rule %d total" % (r + 1))
            check(close(float(tok[5]),
                        100 * (tot - opt) / opt),
                  "rule %d gap" % (r + 1))
            check(int(tok[7]) == len(builds),
                  "rule %d nBuilds" % (r + 1))
            check(int(tok[9]) == iters,
                  "rule %d iters" % (r + 1))
            printed = [int(x) for x in tok[10:18]]
            check(printed == builds + [0] * (8 - len(builds)),
                  "rule %d builds exact" % (r + 1))
            check(sum(printed) == 255
                  and all(area0[b] <= A0
                          for b in printed if b),
                  "rule %d partition feasible" % (r + 1))
        check(opt < rule_totals[2] < rule_totals[4]
              < rule_totals[1] < rule_totals[0],
              "ordering opt<FFheight<given<FFD<singleton")
        check(close(rule_totals[6], opt),
              "local search from given order reaches opt")
        check(rule_totals[5] > opt + 1,
              "local search from FFD stalls above opt")
        check(close(rule_totals[2], rule_totals[3]),
              "FF and NF height tie on this book")

        def check_run_line(tok, run_idx, label,
                           total_pos, nb_pos, mask_pos):
            run = RUNS[run_idx]
            total = float(tok[total_pos])
            nb = int(tok[nb_pos])
            masks = [int(x) for x in
                     tok[mask_pos:mask_pos + 8]]
            builds = [m for m in masks if m]
            pa, ph = run_parts(run)
            area, maxh = mask_stats(pa, ph)
            check(close(total, brute[run_idx][0]),
                  label + " total vs enumeration")
            check(nb == len(builds), label + " nBuilds")
            check(sum(builds) == run[6]
                  and len(set(builds)) == len(builds),
                  label + " masks partition target")
            check(all(area[b] <= run[0] for b in builds),
                  label + " builds feasible")
            check(close(sum(run[1] + maxh[b] / run[2]
                            for b in builds), total),
                  label + " builds price to total")
            check(sorted(builds) in brute[run_idx][1],
                  label + " builds optimal")
            return total, builds

        acurve = [(900.0, opt)]
        for k, tok in enumerate(by["ACURVE"]):
            check(close(float(tok[1]), RUNS[k + 1][0]),
                  "acurve %d area value" % k)
            total, _ = check_run_line(tok, k + 1,
                                      "acurve %d" % k,
                                      3, 5, 6)
            mval, _ = milp_optimum(RUNS[k + 1])
            check(close(total, mval),
                  "acurve %d vs MILP" % k)
            acurve.append((float(tok[1]), total))
        acurve.sort()
        check(all(acurve[i][1] >= acurve[i + 1][1] - 1e-9
                  for i in range(len(acurve) - 1)),
              "area curve nonincreasing")
        check(acurve[0][1] > acurve[-1][1] + 10,
              "plate area worth >10 h over curve")

        scurve = [(0.75, opt, sorted(base_builds))]
        for k, tok in enumerate(by["SCURVE"]):
            check(close(float(tok[1]), RUNS[k + 6][1]),
                  "scurve %d setup value" % k)
            total, builds = check_run_line(
                tok, k + 6, "scurve %d" % k, 3, 5, 6)
            scurve.append((float(tok[1]), total,
                           sorted(builds)))
        scurve.sort()
        check(all(scurve[i][1] <= scurve[i + 1][1] + 1e-9
                  for i in range(len(scurve) - 1)),
              "setup curve nondecreasing")
        check(all(s[2] == sorted(base_builds)
                  for s in scurve),
              "partition invariant across setup curve")

        regrets = []
        for s, tok in enumerate(by["SCEN"]):
            run = RUNS[s + 11]
            total, _ = check_run_line(tok, s + 11,
                                      "scen %d" % (s + 1),
                                      3, 11, 12)
            pa, ph = run_parts(run)
            area, maxh = mask_stats(pa, ph)
            held_builds = []
            for g in base_builds:
                if s == 6:  # part 2 cancelled
                    g &= ~2
                if g:
                    held_builds.append(g)
            held = sum(run[1] + maxh[g] / run[2]
                       for g in held_builds)
            feas = all(area[g] <= run[0]
                       for g in held_builds)
            check(close(float(tok[5]), held),
                  "scen %d held cost" % (s + 1))
            check(int(tok[7]) == (1 if feas else 0),
                  "scen %d held feasible flag" % (s + 1))
            if feas:
                check(close(float(tok[9]), held - total),
                      "scen %d regret" % (s + 1))
                regrets.append(held - total)
            else:
                check(close(float(tok[9]), -1),
                      "scen %d regret sentinel" % (s + 1))
        check(max(regrets) > 3,
              "largest feasible regret is cancellation")
        check(sum(1 for tok in by["SCEN"]
                  if int(tok[7]) == 0) == 2,
              "two footprint scenarios break held plan")

        passed = sum(1 for ok, _ in checks if ok)
        print("PASS %d/%d ambatch1038 elapsed %.1fs"
              % (passed, len(checks), elapsed))
        print("opt %.2f builds %s singleton %.2f"
              % (opt, base_builds, sing))
        print("rules " + " ".join("%.2f" % t
                                  for t in rule_totals))
        print("optimal partitions %s" % (brute[0][1],))


if __name__ == "__main__":
    unittest.main()
