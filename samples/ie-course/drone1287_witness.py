#!/usr/bin/env python3
"""Independent witness for drone1287.m (step 1287):
truck-and-drone delivery (flying-sidekick TSP).
One truck and one drone leave a depot to serve
8 customers; customer 7 is too heavy for the
drone.  The drone is launched from a truck stop
(depot or customer), delivers to one eligible
customer, and is recovered at a later truck stop
(customer or, finally, the depot); while it flies
the truck may serve other customers on its way
to the recovery stop.  Airborne time, including
hovering while waiting for the truck, may not
exceed endurance E.  Launch and recovery each
stop the truck for L = R = 1 min; a truck-served
customer takes svc = 2 min.  Truck time is
tt = 1.8 min/km (40 km/h with 1.2 road circuity),
drone time dt = 1.0 min/km (60 km/h straight),
E = 20 min.  Objective: makespan back at the
depot with the drone aboard.

This witness shares no code with the Taraz
solver.  The optimum is re-derived by backward
recursion over (served set, truck position) that
enumerates every sortie with every ordered
intermediate truck path (the Taraz script instead
precomputes shortest truck paths and runs a
forward DP, so that shortcut is certified, not
assumed); the printed plan is simulated from its
definition; heuristics are rebuilt from their
stated definitions (truck-only by permutation
enumeration, nearest neighbour, greedy sortie
insertion from both the optimal truck tour and
the NN tour, same tie-breaking); every scenario
is re-solved by the same recursion; thresholds
are certified by endurance 14.85 already giving
the full optimum while 14.7 does not, and by a
drone slowed to dt = 1.75 min/km being grounded
(optimum equals truck-only) while dt = 1.7 still
flies; and seeded small instances cross-check
the recursion against exhaustive enumeration of
truck subsets, permutations and sortie-interval
assignments.
"""
import itertools
import math
import random
import sys
from functools import lru_cache

# Node 0 = depot, 1..8 = customers, km.
XY = [(0, 0), (6, 3), (9, -2), (4, -6), (-3, -7),
      (-7, 1), (-4, 6), (11, 6), (2, 9)]
ELIG = [False, True, True, True, True, True,
        True, False, True]  # customer 7 too heavy
BASE = dict(tt=1.8, dt=1.0, E=20.0, L=1.0, R=1.0,
            svc=2.0)

CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    if not cond:
        print("FAIL", name)


def dist(xy, a, b):
    return math.hypot(xy[a][0] - xy[b][0],
                      xy[a][1] - xy[b][1])


def recursion(xy, elig, P):
    """Exact optimum by backward recursion.
    Returns (value, n_optimal_action_sequences).  A sortie is (launch p, drone
    customer j, recovery k, ordered intermediates);
    recovery at the depot only when it completes
    the set.  Truck-only moves serve one customer.
    Finish: drive back to the depot."""
    n = len(xy) - 1
    full = (1 << n) - 1

    @lru_cache(maxsize=None)
    def f(mask, p):
        if mask == full:
            return (dist(xy, p, 0) * P['tt']
                    if p else 0.0, 1)
        rem = [c for c in range(1, n + 1)
               if not mask >> (c - 1) & 1]
        best = [math.inf, 0]

        def offer(v, cnt):
            if v < best[0] - 1e-9:
                best[0], best[1] = v, cnt
            elif v <= best[0] + 1e-9:
                best[1] = best[1] + cnt

        for q in rem:  # truck-only move
            v, cnt = f(mask | 1 << (q - 1), q)
            offer(dist(xy, p, q) * P['tt']
                  + P['svc'] + v, cnt)
        for j in rem:  # sorties
            if not elig[j]:
                continue
            for k in rem + [0]:
                if k == j:
                    continue
                if k == 0 and (mask | 1 << (j - 1)
                               != full):
                    continue
                flight = (dist(xy, p, j)
                          + dist(xy, j, k)) * P['dt']
                if flight > P['E']:
                    continue
                others = [c for c in rem
                          if c != j and c != k]
                for r in range(len(others) + 1):
                    for T in itertools.combinations(
                            others, r):
                        for perm in itertools\
                                .permutations(T):
                            tarr = 0.0
                            prev = p
                            for c in perm:
                                tarr += (dist(xy, prev, c)
                                         * P['tt']
                                         + P['svc'])
                                prev = c
                            tarr += (dist(xy, prev, k)
                                     * P['tt'])
                            air = max(flight, tarr)
                            if air > P['E']:
                                continue
                            nm = mask | 1 << (j - 1)
                            for c in T:
                                nm |= 1 << (c - 1)
                            if k:
                                nm |= 1 << (k - 1)
                            v, cnt = f(nm, k)
                            seg = (P['L'] + air + P['R']
                                   + (P['svc'] if k
                                      else 0.0))
                            offer(seg + v, cnt)
        return best[0], best[1]

    return f(0, 0)


def brute_force(xy, elig, P):
    """Exhaustive enumeration: every truck-visited
    subset, every truck permutation, every
    assignment of the remaining (drone) customers
    to non-overlapping launch/recovery intervals
    of the truck route.  Small instances only."""
    n = len(xy) - 1
    best = math.inf
    cust = list(range(1, n + 1))
    for m in range(n + 1):
        for truck_set in itertools.combinations(cust, m):
            drone_set = [c for c in cust
                         if c not in truck_set]
            if any(not elig[c] for c in drone_set):
                continue
            for tour in itertools.permutations(truck_set):
                route = [0] + list(tour) + [0]
                intervals = [(a, b)
                             for a in range(len(route))
                             for b in range(a + 1,
                                            len(route))]
                # assign drone customers one by one
                def rec(i, chosen):
                    nonlocal best
                    if i == len(drone_set):
                        v = simulate(xy, P, list(tour),
                                     chosen)
                        if v is not None:
                            best = min(best, v)
                        return
                    j = drone_set[i]
                    for (a, b) in intervals:
                        if any(not (b <= a2 or b2 <= a)
                               for (_, a2, b2) in chosen):
                            continue
                        rec(i + 1, chosen + [(j, a, b)])
                rec(0, [])
    return best


def simulate(xy, P, tour, sorties):
    """Makespan of a truck tour (customer list)
    with sorties [(j, a, b)] where a, b are
    indices into route [0]+tour+[0].  None if
    endurance is exceeded or the drone is asked
    to be in two places at once."""
    route = [0] + list(tour) + [0]
    t = 0.0
    airborne = None  # (launch-complete time, flight)
    for i, node in enumerate(route):
        if i > 0:
            t += dist(xy, route[i - 1], node) * P['tt']
        for (j, a, b) in sorties:
            if b == i:
                if airborne is None:
                    return None
                rend = max(t, airborne[0] + airborne[1])
                if rend - airborne[0] > P['E'] + 1e-9:
                    return None
                t = rend + P['R']
                airborne = None
        if node >= 1:
            t += P['svc']
        for (j, a, b) in sorties:
            if a == i:
                if airborne is not None:
                    return None
                flight = (dist(xy, node, j)
                          + dist(xy, j, route[b])) \
                    * P['dt']
                airborne = (t + P['L'], flight)
                t += P['L']
    if airborne is not None:
        return None
    return t


def truck_only(xy, P):
    n = len(xy) - 1
    best, btour = math.inf, None
    for tour in itertools.permutations(range(1, n + 1)):
        v = simulate(xy, P, list(tour), [])
        if v < best:
            best, btour = v, tour
    return best, btour


def nn_tour(xy, P):
    n = len(xy) - 1
    un = set(range(1, n + 1))
    tour, prev = [], 0
    while un:
        c = min(un, key=lambda c: dist(xy, prev, c))
        tour.append(c)
        un.remove(c)
        prev = c
    return simulate(xy, P, tour, []), tour


def greedy_insertion(xy, elig, P, tour):
    """Repeatedly convert the truck customer whose
    removal plus best feasible non-overlapping
    sortie insertion most reduces the makespan;
    ties by tour order, then launch index, then
    recovery index (first strict improvement of
    the incumbent candidate wins).  A customer
    that is a launch/recovery node of an existing
    sortie cannot be converted."""
    tour = list(tour)
    sorties = []
    cur = simulate(xy, P, tour, sorties)
    while True:
        best = None
        for j in list(tour):
            if not elig[j]:
                continue
            route_old = [0] + tour + [0]
            if any(j in (route_old[a], route_old[b])
                   for (_, a, b) in sorties):
                continue
            nt = [c for c in tour if c != j]
            route_new = [0] + nt + [0]
            mapped = []
            for (jj, a, b) in sorties:
                la, lb = route_old[a], route_old[b]
                ia = 0 if la == 0 else route_new.index(la)
                ib = (len(route_new) - 1 if lb == 0
                      else route_new.index(lb))
                mapped.append((jj, ia, ib))
            m = len(route_new)
            for a in range(m):
                for b in range(a + 1, m):
                    if any(not (b <= a2 or b2 <= a)
                           for (_, a2, b2) in mapped):
                        continue
                    cand = mapped + [(j, a, b)]
                    v = simulate(xy, P, nt, cand)
                    if (v is not None and v < cur - 1e-9
                            and (best is None
                                 or v < best[0] - 1e-9)):
                        best = (v, nt, cand)
        if best is None:
            return cur, tour, sorties
        cur, tour, sorties = best


def solve_instance(xy, elig, P):
    """Ground truth for the guard's seeded small
    instances: exhaustive enumeration."""
    return brute_force(xy, elig, P)


def main():
    opt, nopt = recursion(XY, ELIG, BASE)
    check("opt value", abs(opt - 99.186696) < 1e-6)
    check("opt four tied plans", nopt == 4)

    # Printed plan, simulated from its definition:
    # truck 0-3-2-7-8-6-0, sorties drone 4 launched
    # at depot recovered at 3, drone 1 launched at
    # 7 recovered at 8, drone 5 launched at 6
    # recovered at depot.
    tour = [3, 2, 7, 8, 6]
    sorties = [(4, 0, 1), (1, 3, 4), (5, 5, 6)]
    plan = simulate(XY, BASE, tour, sorties)
    check("plan simulates to opt",
          plan is not None and abs(plan - opt) < 1e-9)
    check("plan covers all",
          sorted(tour + [j for j, _, _ in sorties])
          == list(range(1, 9)))
    truck_km = sum(dist(XY, a, b) for a, b in
                   zip([0] + tour, tour + [0]))
    drone_km = (dist(XY, 0, 4) + dist(XY, 4, 3)
                + dist(XY, 7, 1) + dist(XY, 1, 8)
                + dist(XY, 6, 5) + dist(XY, 5, 0))
    check("truck km", abs(truck_km - 45.267) < 1e-3)
    check("drone km", abs(drone_km - 40.631) < 1e-3)
    # Waits: sortie 1 truck waits, sorties 2-3
    # drone hovers; airborne times within E.
    f1 = dist(XY, 0, 4) + dist(XY, 4, 3)
    t1 = dist(XY, 0, 3) * BASE['tt']
    f2 = dist(XY, 7, 1) + dist(XY, 1, 8)
    t2 = dist(XY, 7, 8) * BASE['tt']
    f3 = dist(XY, 6, 5) + dist(XY, 5, 0)
    t3 = dist(XY, 6, 0) * BASE['tt']
    check("sortie1 truck waits 1.707",
          abs((f1 - t1) - 1.707) < 1e-3)
    check("sortie2 hover 4.034",
          abs((t2 - f2) - 4.034) < 1e-3)
    check("sortie3 hover 0.078",
          abs((t3 - f3) - 0.078) < 1e-3)
    check("airborne within E",
          max(f1, t2, t3) <= BASE['E'])

    # Endurance-relaxed bound.
    bound, _ = recursion(XY, ELIG, dict(BASE, E=999.0))
    check("bound value", abs(bound - 89.631) < 1e-3)
    check("bound below opt", bound < opt)
    check("bound gap 10.7",
          abs(100 * (opt / bound - 1) - 10.7) < 0.05)

    # Baselines / heuristics from definitions.
    to_val, to_tour = truck_only(XY, BASE)
    check("truckonly value",
          abs(to_val - 127.328) < 1e-3)
    check("truckonly tour",
          to_tour == (4, 3, 2, 1, 7, 8, 6, 5))
    check("truckonly gap 28.4",
          abs(100 * (to_val / opt - 1) - 28.4) < 0.05)
    nn_val, nn = nn_tour(XY, BASE)
    check("nn value", abs(nn_val - 141.124) < 1e-3)
    check("nn tour", nn == [1, 2, 3, 4, 5, 6, 8, 7])
    g_nn = greedy_insertion(XY, ELIG, BASE, nn)
    check("greedy-from-nn value",
          abs(g_nn[0] - 135.149) < 1e-3)
    check("greedy-from-nn tour",
          g_nn[1] == [2, 3, 4, 5, 6, 8, 7]
          and g_nn[2] == [(1, 0, 1)])
    g_tsp = greedy_insertion(XY, ELIG, BASE,
                             list(to_tour))
    check("greedy-from-tsp reaches opt",
          abs(g_tsp[0] - opt) < 1e-9)
    check("greedy-from-tsp tour",
          g_tsp[1] == [3, 2, 7, 8, 6])

    # Scenarios, each re-solved exactly.
    scen = [
        ("E14", dict(E=14.0), 117.084),
        ("E15", dict(E=15.0), 99.187),
        ("E22", dict(E=22.0), 97.877),
        ("E26", dict(E=26.0), 94.647),
        ("dt0.8", dict(dt=0.8), 87.538),
        ("dt1.6", dict(dt=1.6), 124.881),
        ("dt1.7", dict(dt=1.7), 126.162),
        ("LR0", dict(L=0.0, R=0.0), 93.187),
        ("LR2.5", dict(L=2.5, R=2.5), 108.187),
        ("tt2.4", dict(tt=2.4), 116.341),
        ("svc5", dict(svc=5.0), 113.543),
    ]
    for name, mod, want in scen:
        v, _ = recursion(XY, ELIG, dict(BASE, **mod))
        check("scen " + name, abs(v - want) < 1e-3)
    elig7 = list(ELIG)
    elig7[7] = True
    v, _ = recursion(XY, elig7, BASE)
    check("scen elig7", abs(v - 87.655) < 1e-3)

    # Thresholds.
    v, _ = recursion(XY, ELIG, dict(BASE, E=14.85))
    check("E14.85 full optimum",
          abs(v - opt) < 1e-9)
    v, _ = recursion(XY, ELIG, dict(BASE, E=14.7))
    check("E14.7 above optimum",
          abs(v - 103.490) < 1e-3 and v > opt + 1)
    v, _ = recursion(XY, ELIG, dict(BASE, dt=1.75))
    check("dt1.75 drone grounded",
          abs(v - to_val) < 1e-9)
    v, _ = recursion(XY, ELIG, dict(BASE, dt=1.7))
    check("dt1.7 drone still flies", v < to_val - 0.5)

    # Seeded small instances: recursion against
    # exhaustive enumeration.
    rng = random.Random(1287)
    for trial in range(4):
        nn_cust = 5 if trial < 3 else 6
        xy = [(0, 0)] + [(rng.randint(-9, 9),
                          rng.randint(-9, 9))
                         for _ in range(nn_cust)]
        elig = [False] + [rng.random() < 0.85
                          for _ in range(nn_cust)]
        P = dict(tt=1.8, dt=1.0,
                 E=rng.choice([14.0, 18.0, 24.0]),
                 L=1.0, R=1.0, svc=2.0)
        v_rec, _ = recursion(xy, elig, P)
        v_bf = brute_force(xy, elig, P)
        check("seeded %d recursion=brute" % trial,
              abs(v_rec - v_bf) < 1e-9)

    n_pass = sum(1 for _, ok in CHECKS if ok)
    print("PASS %d/%d" % (n_pass, len(CHECKS)))
    return 0 if n_pass == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
