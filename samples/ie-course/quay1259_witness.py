#!/usr/bin/env python3
"""Independent witness for quay1259.m (step 1259).

Shares no code with the Taraz script.  The quay
crane section-assignment instance is rebuilt here
from its statement: twelve bays with move counts
W and priority weights U, three cranes parked at
bays 3/6/9 making 26/20/30 moves per hour, travel
6 bays per hour, objective sum U(i) C(i) +
8 * Cmax, each crane owning a contiguous section
containing its parking bay.  The optimum is
proved by brute force -- every legal cut
combination, every visiting order inside every
section -- not by the script's Pareto DP.  That
DP method is certified separately against brute
force on seeded small instances.  A relaxed lower
bound drops contiguity entirely: with the berth
term split alpha = (3, 2, 3) across cranes,
sum c + 8 max f >= sum (c + alpha_q f), and the
right side is minimised over all bay-to-crane
assignments and visiting orders by subset DP.
"""
import itertools
import os
import random
import re

W = [65, 45, 65, 45, 80, 75, 85, 35, 30, 30, 30, 50]
U = [1, 5, 3, 3, 2, 1, 3, 3, 1, 2, 2, 5]
POS = list(range(1, 13))
RATE = [26, 20, 30]
PARK = [3, 6, 9]
V = 6.0
LAM = 8.0

CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    if not cond:
        print("FAIL", name)


def close(a, b, tol=5e-3):
    return abs(a - b) <= tol


def seq_eval(seq, wmap, umap, rate, park, v):
    """(finish, weighted delay) of one crane
    visiting bay labels seq in order."""
    t = 0.0
    c = 0.0
    pos = park
    for p in seq:
        t += abs(p - pos) / v + wmap[p] / rate
        pos = p
        c += umap[p] * t
    return t, c


def plan_eval(seqs, W, U, POS, RATE, PARK, V, LAM):
    wmap = dict(zip(POS, W))
    umap = dict(zip(POS, U))
    fins, costs = [], []
    for q, seq in enumerate(seqs):
        t, c = seq_eval(seq, wmap, umap, RATE[q],
                        PARK[q], V)
        fins.append(t)
        costs.append(c)
    return (sum(costs) + LAM * max(fins), sum(costs),
            max(fins), fins, costs)


def section_frontier_brute(labels, W, U, POS, rate,
                           park, V):
    """Nondominated (finish, cost, seq) over every
    visiting order of one section, by permutation."""
    wmap = dict(zip(POS, W))
    umap = dict(zip(POS, U))
    pts = []
    for perm in itertools.permutations(labels):
        t, c = seq_eval(perm, wmap, umap, rate, park, V)
        pts.append((t, c, perm))
    pts.sort(key=lambda x: (x[0], x[1]))
    front = []
    best_c = float("inf")
    for t, c, perm in pts:
        if c < best_c - 1e-9:
            front.append((t, c, perm))
            best_c = c
    return front


def brute_opt(W, U, POS, RATE, PARK, V, LAM):
    """Exact section optimum by enumeration: every
    legal cut combination, brute-force section
    frontiers, every frontier combination.  Returns
    (obj, wcost, cmax, cuts, seqs, fins, costs,
    second_obj, second_cuts, n_optimal_plans)."""
    n = len(W)
    Q = len(RATE)
    pidx = [POS.index(PARK[q]) for q in range(Q)]
    cache = {}

    def frontier(q, a, b):
        if (q, a, b) not in cache:
            cache[(q, a, b)] = section_frontier_brute(
                POS[a:b + 1], W, U, POS, RATE[q],
                PARK[q], V)
        return cache[(q, a, b)]

    cut_ranges = [range(pidx[q], pidx[q + 1])
                  for q in range(Q - 1)]
    part_best = {}
    best = None
    n_opt = 0
    for cuts0 in itertools.product(*cut_ranges):
        cuts = list(cuts0) + [n - 1]
        fronts = []
        a = 0
        for q in range(Q):
            fronts.append(frontier(q, a, cuts[q]))
            a = cuts[q] + 1
        for combo in itertools.product(*fronts):
            wcost = sum(x[1] for x in combo)
            cmax = max(x[0] for x in combo)
            obj = wcost + LAM * cmax
            key = tuple(cuts)
            if key not in part_best or obj < part_best[key]:
                part_best[key] = obj
            if best is None or obj < best[0] - 1e-9:
                best = (obj, wcost, cmax, cuts,
                        [list(x[2]) for x in combo],
                        [x[0] for x in combo],
                        [x[1] for x in combo])
                n_opt = 1
            elif obj <= best[0] + 1e-9:
                n_opt += 1
    ranked = sorted(part_best.items(),
                    key=lambda kv: kv[1])
    second_obj = ranked[1][1]
    second_cuts = list(ranked[1][0])
    return best + (second_obj, second_cuts, n_opt)


def dp_opt(W, U, POS, RATE, PARK, V, LAM):
    """The script's method, rewritten here: Pareto
    DP over subsets per section, cuts enumerated.
    Used only to certify the method against brute
    force on seeded small instances."""
    n = len(W)
    Q = len(RATE)
    pidx = [POS.index(PARK[q]) for q in range(Q)]

    def frontier(q, a, b):
        labels = POS[a:b + 1]
        m = len(labels)
        wmap = dict(zip(POS, W))
        umap = dict(zip(POS, U))
        dp = {}
        for i, p in enumerate(labels):
            t = abs(p - PARK[q]) / V + wmap[p] / RATE[q]
            dp[(1 << i, i)] = [(t, umap[p] * t)]
        for mask in range(1, 1 << m):
            for last in range(m):
                cur = dp.get((mask, last))
                if not cur:
                    continue
                for nxt in range(m):
                    if mask >> nxt & 1:
                        continue
                    p = labels[nxt]
                    dt = (abs(p - labels[last]) / V
                          + wmap[p] / RATE[q])
                    cand = [(t + dt, c + umap[p] * (t + dt))
                            for t, c in cur]
                    merged = sorted(
                        dp.get((mask | 1 << nxt, nxt), [])
                        + cand)
                    pr, bc = [], float("inf")
                    for x in merged:
                        if x[1] < bc - 1e-12:
                            pr.append(x)
                            bc = x[1]
                    dp[(mask | 1 << nxt, nxt)] = pr
        full = (1 << m) - 1
        allf = []
        for last in range(m):
            allf += dp.get((full, last), [])
        allf.sort()
        pr, bc = [], float("inf")
        for x in allf:
            if x[1] < bc - 1e-12:
                pr.append(x)
                bc = x[1]
        return pr

    best = float("inf")
    cut_ranges = [range(pidx[q], pidx[q + 1])
                  for q in range(Q - 1)]
    for cuts0 in itertools.product(*cut_ranges):
        cuts = list(cuts0) + [n - 1]
        fronts = []
        a = 0
        for q in range(Q):
            fronts.append(frontier(q, a, cuts[q]))
            a = cuts[q] + 1
        for combo in itertools.product(*fronts):
            obj = (sum(x[1] for x in combo)
                   + LAM * max(x[0] for x in combo))
            best = min(best, obj)
    return best


def relaxed_lb(W, U, POS, RATE, PARK, V, alphas):
    """Lower bound with contiguity dropped: min over
    all assignments and visiting orders of
    sum_q (cost_q + alpha_q finish_q), by subset DP
    per crane then partition DP over bay masks."""
    n = len(W)
    Q = len(RATE)
    full = (1 << n) - 1
    H = []
    for q in range(Q):
        # best[mask] = min cost + alpha*finish for
        # crane q doing exactly mask, any order.
        dp = {}
        for i in range(n):
            t = abs(POS[i] - PARK[q]) / V + W[i] / RATE[q]
            dp[(1 << i, i)] = [(t, U[i] * t)]
        for mask in range(1, 1 << n):
            for last in range(n):
                cur = dp.get((mask, last))
                if not cur:
                    continue
                for nxt in range(n):
                    if mask >> nxt & 1:
                        continue
                    dt = (abs(POS[nxt] - POS[last]) / V
                          + W[nxt] / RATE[q])
                    cand = [(t + dt, c + U[nxt] * (t + dt))
                            for t, c in cur]
                    merged = sorted(
                        dp.get((mask | 1 << nxt, nxt), [])
                        + cand)
                    pr, bc = [], float("inf")
                    for x in merged:
                        if x[1] < bc - 1e-12:
                            pr.append(x)
                            bc = x[1]
                    dp[(mask | 1 << nxt, nxt)] = pr
        h = [0.0] * (1 << n)
        for mask in range(1, 1 << n):
            pts = []
            for last in range(n):
                if mask >> last & 1:
                    pts += dp.get((mask, last), [])
            h[mask] = min(c + alphas[q] * t
                          for t, c in pts)
        H.append(h)
    dp = [float("inf")] * (1 << n)
    dp[0] = 0.0
    for q in range(Q - 1):
        ndp = [float("inf")] * (1 << n)
        for mask in range(1 << n):
            if dp[mask] == float("inf"):
                continue
            rem = full ^ mask
            sub = rem
            while True:
                v = dp[mask] + H[q][sub]
                if v < ndp[mask | sub]:
                    ndp[mask | sub] = v
                if sub == 0:
                    break
                sub = (sub - 1) & rem
        dp = ndp
    return min(dp[mask] + H[Q - 1][full ^ mask]
               for mask in range(1 << n))


def wspt_seq(labels, W, U, POS, rate):
    wmap = dict(zip(POS, W))
    umap = dict(zip(POS, U))
    return sorted(labels,
                  key=lambda p: (-(umap[p]
                                   / (wmap[p] / rate)), p))


def main():
    # The script's data block is the instance above.
    here = os.path.dirname(os.path.abspath(__file__))
    src = open(os.path.join(here, "quay1259.m")).read()
    block = src.split("%DATA-BEGIN")[1].split(
        "%DATA-END")[0]
    nums = {}
    for name in ("W", "U", "RATE", "PARK"):
        m = re.search(name + r" = \[([0-9 ]+)\];", block)
        nums[name] = [int(x) for x in m.group(1).split()]
    check("data block W/U", nums["W"] == W
          and nums["U"] == U)
    check("data block RATE/PARK", nums["RATE"] == RATE
          and nums["PARK"] == PARK)
    check("moves and weights", sum(W) == 635
          and sum(U) == 31)

    (obj, wcost, cmax, cuts, seqs, fins, costs,
     second_obj, second_cuts, n_opt) = brute_opt(
        W, U, POS, RATE, PARK, V, LAM)
    check("optimum obj 229.66", close(obj, 229.66))
    check("optimum wcost/cmax", close(wcost, 144.33)
          and close(cmax, 10.67))
    check("optimum cuts 3,6,12",
          [POS[c] for c in cuts] == [3, 6, 12])
    check("optimum seqs", seqs == [[2, 3, 1], [4, 5, 6],
                                  [12, 11, 10, 8, 7, 9]])
    check("optimum fins/costs",
          all(close(a, b) for a, b in zip(
              fins, [7.40, 10.67, 10.33]))
          and all(close(a, b) for a, b in zip(
              costs, [30.58, 31.92, 81.83])))
    check("optimum unique", n_opt == 1)
    check("second partition 230.30 cuts 4,6,12",
          close(second_obj, 230.30)
          and [POS[c] for c in second_cuts] == [4, 6, 12])
    check("section loads 175/200/260",
          [sum(W[:3]), sum(W[3:6]), sum(W[6:])]
          == [175, 200, 260])
    check("crane1 idle 3.27h",
          close(cmax - fins[0], 3.27))

    # Heuristics rebuilt from their definitions.
    eq = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
    check("eqsweep 326.90",
          close(plan_eval(eq, W, U, POS, RATE, PARK,
                          V, LAM)[0], 326.90))
    eqw = [wspt_seq(s, W, U, POS, RATE[q])
           for q, s in enumerate(eq)]
    check("eqwspt 264.05 seqs",
          close(plan_eval(eqw, W, U, POS, RATE, PARK,
                          V, LAM)[0], 264.05)
          and eqw == [[2, 4, 3, 1], [8, 7, 5, 6],
                      [12, 10, 11, 9]])
    # Balanced moves: min largest section load.
    bal = min(
        ((max(sum(W[:c1 + 1]), sum(W[c1 + 1:c2 + 1]),
              sum(W[c2 + 1:])),
          sum(x * x for x in (sum(W[:c1 + 1]),
                              sum(W[c1 + 1:c2 + 1]),
                              sum(W[c2 + 1:]))), c1, c2)
         for c1 in range(2, 5) for c2 in range(5, 8)))
    check("bal cuts 4,7 loads 220/240/175",
          (bal[2], bal[3]) == (3, 6)
          and [sum(W[:4]), sum(W[4:7]), sum(W[7:])]
          == [220, 240, 175])
    bal_seqs = [wspt_seq(s, W, U, POS, RATE[q])
                for q, s in enumerate(
                    [[1, 2, 3, 4], [5, 6, 7],
                     [8, 9, 10, 11, 12]])]
    check("balwspt 249.80",
          close(plan_eval(bal_seqs, W, U, POS, RATE,
                          PARK, V, LAM)[0], 249.80))
    # Priority list scheduling, section rule ignored.
    pos = PARK[:]
    t = [0.0] * 3
    assign = [[] for _ in range(3)]
    wcost_list = 0.0
    for i in sorted(range(12),
                    key=lambda i: (-U[i] / W[i], POS[i])):
        fin, q = min(
            (t[q] + abs(POS[i] - pos[q]) / V
             + W[i] / RATE[q], q) for q in range(3))
        t[q] = fin
        pos[q] = POS[i]
        assign[q].append(POS[i])
        wcost_list += U[i] * fin
    list_obj = wcost_list + LAM * max(t)
    check("list 220.55", close(list_obj, 220.55))
    check("list sets interleave (crossing)",
          [sorted(a) for a in assign]
          == [[1, 2, 3, 4], [6, 8, 9, 11],
              [5, 7, 10, 12]])
    check("list below section optimum",
          list_obj < obj - 5)

    # Bounds.
    lb = (sum(U[i] * W[i] for i in range(12))
          / max(RATE) + LAM * sum(W) / sum(RATE))
    check("simple LB 120.68", close(lb, 120.68))
    rlb = relaxed_lb(W, U, POS, RATE, PARK, V,
                     (3.0, 2.0, 3.0))
    check("relaxed LB 213.27", close(rlb, 213.27))
    check("relaxed LB <= list <= optimum",
          rlb <= list_obj + 1e-9 <= obj + 1e-9)

    # Scenarios, each brute-force exact.
    Wr = W[:]
    Wr[11] = 90
    rush = brute_opt(Wr, U, POS, RATE, PARK, V, LAM)
    check("rush12 obj 251.33 cuts/seq",
          close(rush[0], 251.33)
          and [POS[c] for c in rush[3]] == [3, 6, 12]
          and rush[4][2] == [8, 10, 11, 12, 9, 7])
    keep_old = plan_eval(seqs, Wr, U, POS, RATE, PARK,
                         V, LAM)[0]
    check("rush keep-old 258.99",
          close(keep_old, 258.99)
          and keep_old > rush[0])
    keep = [i for i in range(12) if POS[i] != 7]
    cancel = brute_opt([W[i] for i in keep],
                       [U[i] for i in keep],
                       [POS[i] for i in keep],
                       RATE, PARK, V, LAM)
    check("cancel7 obj 193.99 cuts 4,6,12",
          close(cancel[0], 193.99)
          and [[POS[i] for i in keep][c]
               for c in cancel[3]] == [4, 6, 12])
    breakdown = brute_opt(W, U, POS, [26, 30], [3, 9],
                          V, LAM)
    check("breakdown2 obj 273.65 cuts 5,12",
          close(breakdown[0], 273.65)
          and [POS[c] for c in breakdown[3]] == [5, 12])
    crane4 = brute_opt(W, U, POS, RATE + [24],
                       PARK + [11], V, LAM)
    check("crane4 obj 194.24 cuts 4,6,9,12",
          close(crane4[0], 194.24)
          and [POS[c] for c in crane4[3]]
          == [4, 6, 9, 12])
    upgrade = brute_opt(W, U, POS, [26, 28, 30], PARK,
                        V, LAM)
    check("upgrade2 obj 209.21 cuts 4,7,12",
          close(upgrade[0], 209.21)
          and [POS[c] for c in upgrade[3]] == [4, 7, 12])
    v3 = brute_opt(W, U, POS, RATE, PARK, 3.0, LAM)
    check("v3 obj 254.49", close(v3[0], 254.49))
    lam16 = brute_opt(W, U, POS, RATE, PARK, V, 16.0)
    check("lam16 obj 310.30 cmax 10.00 cuts 4,6,12",
          close(lam16[0], 310.30)
          and close(lam16[2], 10.00)
          and [POS[c] for c in lam16[3]] == [4, 6, 12])
    # Berth-price flip: cuts [3,6] vs [4,6] lines
    # cross between LAM 8 and 10.
    lam10 = brute_opt(W, U, POS, RATE, PARK, V, 10.0)
    check("lam10 cuts flip to 4,6,12",
          [POS[c] for c in lam10[3]] == [4, 6, 12])

    # Method certification: Pareto DP vs brute force
    # on seeded small instances.
    rng = random.Random(1259)
    ok = True
    for _ in range(40):
        n = 8
        w = [5 * rng.randint(5, 18) for _ in range(n)]
        u = [rng.choice([1, 2, 3, 5]) for _ in range(n)]
        pos = list(range(1, n + 1))
        rate = [26, 20, 30]
        park = [2, 4, 6]
        brute = brute_opt(w, u, pos, rate, park, V,
                          LAM)[0]
        dpv = dp_opt(w, u, pos, rate, park, V, LAM)
        if abs(brute - dpv) > 1e-6:
            ok = False
            break
    check("DP == brute on 40 seeded instances", ok)

    passed = sum(1 for _, c in CHECKS if c)
    print("PASS %d/%d" % (passed, len(CHECKS)))
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
