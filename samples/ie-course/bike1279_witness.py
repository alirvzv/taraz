#!/usr/bin/env python3
"""Independent witness: bike-share rebalancing
with one capacity-limited truck (step 1279,
sample samples/ie-course/bike1279.m).  Eight
stations around a depot, current bikes against
evening-peak targets (total surplus = total
deficit = 23), one truck of capacity 7 starting
empty, 1.2 per km, 0.35 handling per bike moved,
closing penalty 9 per bike of shortage and 4
per bike of excess; the truck visits each
station at most once, may skip stations, and
returns to the depot.

Shares no code with the Taraz solver, which
runs forward dynamic programming over (visited
set, last station, load, trip) with moves
restricted toward target.  Here the optimum is
re-derived by backward recursion over the same
state space but with the FULL move range
allowed at every station (any pickup down to
empty, any drop-off up to dock capacity), so
the toward-target restriction itself is
certified, not assumed.  The printed route is
simulated from its definition (load never
negative or over capacity, final inventories,
cost decomposition), the nearest-neighbour and
angle-sweep heuristics are rebuilt from their
stated definitions, every scenario optimum is
re-solved by the recursion, capacity saturation
is certified by equality at capacity 11 and 23
(the whole surplus) with strict excess at 10,
the shortage-penalty threshold by station 8
entering the optimal route between 2.5 and 2.8,
the travel-cost threshold by a four-station
route at 4.5 per km and an empty route at 5,
and seeded six-station instances cross-check
the recursion against exhaustive permutation
enumeration with full move ranges.  Headline:
optimum 105.670, route 4(-6) 5(+5) 6(-5) 1(+6)
7(-4) 8(+4) 2(-7) 3(+7), exactly one surplus
bike stranded and one deficit dock short at
capacity 7, capacity 8 clears both (93.370),
capacity 11 saturates (89.639), do-nothing
299.000, nearest-neighbour 114.739, sweep
144.495, second trip buys nothing.
"""
import itertools
import math
import random
import sys
from functools import lru_cache

# x, y, current, target, dock capacity
ST = [(6, 3, 2, 8, 14), (9, -2, 12, 5, 14),
      (3, -6, 1, 9, 13), (-4, -5, 10, 4, 14),
      (-8, 2, 2, 7, 13), (-3, 7, 11, 6, 15),
      (5, 8, 9, 4, 13), (11, 5, 1, 5, 11)]
Q, K, CKM, H, PS, PE = 7, 1, 1.2, 0.35, 9.0, 4.0

CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    if not ok:
        print("FAIL", name)


def close(a, b, tol=1e-3):
    return abs(a - b) <= tol


def pen(inv, tgt, ps, pe):
    return ps * (tgt - inv) if inv < tgt \
        else pe * (inv - tgt)


def dist(st, a, b):
    pa = (0, 0) if a < 0 else st[a][:2]
    pb = (0, 0) if b < 0 else st[b][:2]
    return math.hypot(pa[0] - pb[0], pa[1] - pb[1])


def solve(st=ST, q=Q, ckm=CKM, h=H, ps=PS, pe=PE,
          k=K, full=True):
    """Backward recursion; returns (total, seq,
    deltas) with 1-based stations and 0 marking a
    depot return between trips."""
    n = len(st)
    pen0 = [pen(s[2], s[3], ps, pe) for s in st]
    choice = {}

    @lru_cache(maxsize=None)
    def f(mask, last, load, trip):
        # finish: return and pay standing penalties
        best = ckm * dist(st, last, -1) + sum(
            pen0[i] for i in range(n)
            if not mask >> i & 1)
        act = None
        if last >= 0 and trip < k:
            c = ckm * dist(st, last, -1) \
                + f(mask, -1, 0, trip + 1)
            if c < best - 1e-12:
                best, act = c, (0, 0, mask, -1, 0,
                                trip + 1)
        for j in range(n):
            if mask >> j & 1:
                continue
            cur, tgt, cap = st[j][2], st[j][3], st[j][4]
            if full:
                lo, hi = -cur, cap - cur
            else:
                lo = min(0, tgt - cur)
                hi = max(0, tgt - cur)
            leg = ckm * dist(st, last, j)
            for delta in range(lo, hi + 1):
                nl = load - delta
                if nl < 0 or nl > q:
                    continue
                c = leg + h * abs(delta) \
                    + pen(cur + delta, tgt, ps, pe) \
                    + f(mask | 1 << j, j, nl, trip)
                if c < best - 1e-12:
                    best = c
                    act = (j + 1, delta, mask | 1 << j,
                           j, nl, trip)
        choice[(mask, last, load, trip)] = act
        return best

    total = f(0, -1, 0, 1)
    seq, deltas = [], []
    state = (0, -1, 0, 1)
    while choice.get(state) is not None:
        j, delta, mask, last, load, trip = \
            choice[state]
        seq.append(j)
        deltas.append(delta)
        state = (mask, last, load, trip)
    return total, seq, deltas


def solve_instance(st, q, ckm, h, ps, pe, k):
    return solve(st, q, ckm, h, ps, pe, k,
                 full=True)[0]


def simulate(seq, deltas, st=ST, q=Q, ckm=CKM,
             h=H, ps=PS, pe=PE):
    load, last, km, hand, penv = 0, -1, 0.0, 0.0, 0.0
    inv = [s[2] for s in st]
    feasible = True
    for j, delta in zip(seq, deltas):
        km += dist(st, last, j - 1 if j else -1)
        if j:
            load -= delta
            inv[j - 1] += delta
            hand += h * abs(delta)
            penv += pen(inv[j - 1], st[j - 1][3],
                        ps, pe)
            if load < 0 or load > q:
                feasible = False
            if inv[j - 1] < 0 \
                    or inv[j - 1] > st[j - 1][4]:
                feasible = False
        else:
            load = 0
        last = j - 1 if j else -1
    km += dist(st, last, -1)
    seen = {j for j in seq if j}
    for i in range(len(st)):
        if i + 1 not in seen:
            penv += pen(st[i][2], st[i][3], ps, pe)
    return {"total": ckm * km + hand + penv,
            "km": km, "travel": ckm * km,
            "handling": hand, "penalty": penv,
            "inv": inv, "endload": load,
            "feasible": feasible}


def nn_greedy(st=ST, q=Q, ckm=CKM, h=H, ps=PS,
              pe=PE):
    n = len(st)
    visited, seq, deltas = set(), [], []
    load, last, total = 0, -1, 0.0
    while True:
        cand = []
        for j in range(n):
            if j in visited:
                continue
            need = st[j][3] - st[j][2]
            d = min(need, load) if need > 0 \
                else -min(-need, q - load)
            if d != 0:
                cand.append((dist(st, last, j), j, d))
        if not cand:
            break
        dd, j, d = min(cand)
        total += ckm * dd + h * abs(d) \
            + pen(st[j][2] + d, st[j][3], ps, pe)
        load -= d
        visited.add(j)
        seq.append(j + 1)
        deltas.append(d)
        last = j
    total += ckm * dist(st, last, -1)
    total += sum(pen(st[i][2], st[i][3], ps, pe)
                 for i in range(n)
                 if i not in visited)
    return total, seq, deltas


def sweep_greedy(st=ST, q=Q, ckm=CKM, h=H, ps=PS,
                 pe=PE):
    order = sorted(range(len(st)),
                   key=lambda i: math.atan2(st[i][1],
                                            st[i][0]))
    load, last, total, seq, deltas = 0, -1, 0.0, [], []
    for j in order:
        need = st[j][3] - st[j][2]
        d = min(need, load) if need > 0 \
            else -min(-need, q - load)
        total += ckm * dist(st, last, j) \
            + h * abs(d) \
            + pen(st[j][2] + d, st[j][3], ps, pe)
        load -= d
        seq.append(j + 1)
        deltas.append(d)
        last = j
    total += ckm * dist(st, last, -1)
    return total, seq, deltas


def perm_solve(st, q, ckm, h, ps, pe):
    """Exhaustive permutations x prefixes, full
    move range, one trip: a third method."""
    n = len(st)
    pen0 = [pen(s[2], s[3], ps, pe) for s in st]
    best = sum(pen0)
    for perm in itertools.permutations(range(n)):
        @lru_cache(maxsize=None)
        def g(pos, load, last):
            # finish here
            val = ckm * dist(st, last, -1) + sum(
                pen0[perm[t]] for t in range(pos, n))
            if pos == n:
                return val
            j = perm[pos]
            cur, tgt, cap = st[j][2], st[j][3], st[j][4]
            for delta in range(-cur, cap - cur + 1):
                nl = load - delta
                if nl < 0 or nl > q:
                    continue
                c = ckm * dist(st, last, j) \
                    + h * abs(delta) \
                    + pen(cur + delta, tgt, ps, pe) \
                    + g(pos + 1, nl, j)
                if c < val:
                    val = c
            return val
        best = min(best, g(0, 0, -1))
    return best


def main():
    surplus = sum(max(0, s[2] - s[3]) for s in ST)
    deficit = sum(max(0, s[3] - s[2]) for s in ST)
    check("surplus equals deficit 23",
          surplus == 23 and deficit == 23)

    total, seq, deltas = solve()
    check("optimum 105.670", close(total, 105.670))
    check("optimal route stations",
          seq == [4, 5, 6, 1, 7, 8, 2, 3])
    # two tied optima: the stranded surplus bike
    # may sit at station 7 (moves -4 there, -7 at
    # station 2) or at station 2 (-5, -6)
    check("optimal route moves (tied pair)",
          deltas in ([-6, 5, -5, 6, -4, 4, -7, 7],
                     [-6, 5, -5, 6, -5, 4, -6, 7]))
    sim = simulate(seq, deltas)
    check("printed route feasible", sim["feasible"])
    check("route simulation total",
          close(sim["total"], total, 1e-9))
    check("route km 64.392", close(sim["km"], 64.392))
    check("travel 77.270",
          close(sim["travel"], 77.270))
    check("handling 15.400",
          close(sim["handling"], 15.400))
    check("penalty 13.000",
          close(sim["penalty"], 13.000))
    check("final inventories (tied pair)",
          sim["inv"] in ([8, 5, 8, 4, 7, 6, 5, 5],
                         [8, 6, 8, 4, 7, 6, 4, 5]))
    short = sum(max(0, ST[i][3] - sim["inv"][i])
                for i in range(8))
    excess = sum(max(0, sim["inv"][i] - ST[i][3])
                 for i in range(8))
    check("exactly one short one excess",
          short == 1 and excess == 1)
    check("end load zero", sim["endload"] == 0)

    restr = solve(full=False)[0]
    check("toward-target restriction loses nothing",
          close(restr, total, 1e-9))

    bound, bseq, bdeltas = solve(q=Q + 4)
    check("capacity-11 bound 89.639",
          close(bound, 89.639))
    check("bound gap 17.9 percent",
          close(100 * (total / bound - 1), 17.9, 0.05))
    check("bound clears imbalance",
          close(simulate(bseq, bdeltas, q=Q + 4)
                ["penalty"], 0.0, 1e-9))

    nothing = sum(pen(s[2], s[3], PS, PE) for s in ST)
    check("do nothing 299.000",
          close(nothing, 299.000))
    check("do nothing gap 183.0",
          close(100 * (nothing / total - 1), 183.0,
                0.05))
    nn, nn_seq, _ = nn_greedy()
    check("nearest neighbour 114.739",
          close(nn, 114.739))
    check("nn route", nn_seq == [4, 3, 2, 1, 7, 8, 6, 5])
    check("nn gap 8.6",
          close(100 * (nn / total - 1), 8.6, 0.05))
    sw, sw_seq, _ = sweep_greedy()
    check("sweep 144.495", close(sw, 144.495))
    check("sweep route",
          sw_seq == [4, 3, 2, 8, 1, 7, 6, 5])
    check("sweep gap 36.7",
          close(100 * (sw / total - 1), 36.7, 0.05))

    for qv, want, want_pen in [(5, 140.692, 52.0),
                               (6, 116.092, 26.0),
                               (8, 93.370, 0.0),
                               (10, 93.370, 0.0)]:
        t, sq, dl = solve(q=qv, full=False)
        check("capacity %d total" % qv,
              close(t, want))
        check("capacity %d penalty" % qv,
              close(simulate(sq, dl, q=qv)["penalty"],
                    want_pen, 1e-9))
    cap11 = solve(q=11, full=False)[0]
    cap23 = solve(q=23, full=False)[0]
    cap10 = solve(q=10, full=False)[0]
    check("capacity saturates at 11",
          close(cap11, cap23, 1e-9)
          and cap10 > cap11 + 1.0)
    check("capacity 8 full-range agrees",
          close(solve(q=8)[0], 93.370))

    t25, seq25, _ = solve(ps=2.5, full=False)
    t28, seq28, _ = solve(ps=2.8, full=False)
    check("ps 2.5 total 97.874", close(t25, 97.874))
    check("ps 2.5 station 8 abandoned",
          8 not in seq25 and len(seq25) == 7)
    check("ps 2.8 total 99.470", close(t28, 99.470))
    check("ps 2.8 station 8 served",
          8 in seq28 and len(seq28) == 8)
    check("ps 14 total 110.670",
          close(solve(ps=14, full=False)[0], 110.670))

    check("ckm 2.4 total 182.941",
          close(solve(ckm=2.4, full=False)[0],
                182.941))
    t45, seq45, _ = solve(ckm=4.5, full=False)
    check("ckm 4.5 total 297.260",
          close(t45, 297.260))
    check("ckm 4.5 four stations",
          len([j for j in seq45 if j]) == 4)
    t5, seq5, _ = solve(ckm=5, full=False)
    check("ckm 5 truck stays home",
          close(t5, nothing, 1e-9) and seq5 == [])

    check("pe 9 total 108.734",
          close(solve(pe=9, full=False)[0], 108.734))
    check("h 1 total 134.270",
          close(solve(h=1, full=False)[0], 134.270))

    surge = [(x, y, c, min(cap, t + 2) if t > c else t,
              cap) for x, y, c, t, cap in ST]
    ts, sqs, dls = solve(st=surge, full=False)
    check("surge total 163.492", close(ts, 163.492))
    check("surge penalty 72",
          close(simulate(sqs, dls, st=surge)
                ["penalty"], 72.0, 1e-9))
    keep6 = [s for i, s in enumerate(ST) if i != 5]
    check("close station 6 total 121.959",
          close(solve(st=keep6, full=False)[0],
                121.959))
    keep8 = ST[:7]
    check("close station 8 total 98.970",
          close(solve(st=keep8, full=False)[0],
                98.970))
    check("second trip buys nothing",
          close(solve(k=2, full=False)[0], total,
                1e-9))
    check("second trip full-range agrees",
          close(solve(k=2)[0], total, 1e-9))

    rng = random.Random(1279)
    for trial in range(4):
        st = []
        for _ in range(6):
            cur = rng.randint(0, 12)
            tgt = rng.randint(0, 12)
            cap = max(cur, tgt) + rng.randint(0, 4)
            st.append((rng.randint(-10, 10),
                       rng.randint(-10, 10),
                       cur, tgt, cap))
        rec = solve(st=st, q=6)[0]
        perm = perm_solve(st, 6, CKM, H, PS, PE)
        check("seeded %d recursion = permutation"
              % trial, close(rec, perm, 1e-9))
        check("seeded %d restriction loses nothing"
              % trial,
              close(solve(st=st, q=6, full=False)[0],
                    rec, 1e-9))

    failed = [name for name, ok in CHECKS if not ok]
    print("PASS %d/%d" % (len(CHECKS) - len(failed),
                          len(CHECKS)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
