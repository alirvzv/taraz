#!/usr/bin/env python3
"""Independent witness: electric vehicle routing
with battery-swap stations (step 1273, sample
samples/ie-course/evrp1273.m).  Eight customers
east and west of a depot, at most two electric
vans of capacity 14, range 34 km, speed
0.5 km/min, five minutes service, three swap
stations (east, west, south) at 6 minutes a
swap, objective total route time.

Shares no code with the Taraz solver, which
runs Pareto label-setting over (served set,
last customer) plus a set-partition DP.  Here
the optimum is re-derived by exhaustive
enumeration: every customer permutation, every
way of cutting it into at most K routes, and
for each fixed route sequence the optimal swap
insertion by recursion over legs with the
battery carried explicitly.  The diesel bound
and the no-station fleet are re-derived by
Held-Karp travelling-salesman DP per subset
plus set partition, a third method.  The
printed routes are simulated leg by leg from
their definition (battery never negative, loads
within capacity, customers partitioned), the
nearest-neighbour and Clarke-Wright heuristics
are rebuilt from their stated definitions with
the same tie-breaks, every scenario optimum is
re-solved by enumeration, the range threshold
is certified by equality with the diesel bound
at 44.5 km and strict excess at 44 km, the
swap-time threshold by the two- and three-van
optima tying at 22 minutes and separating at
23, and the south station's winter use by
closing it in winter and watching the optimum
rise.  Seeded small instances cross-check the
permutation enumeration against enumeration of
every ordered subset.  Headline: optimum
248.758 (east [4 1 2 3] swap after 1 at
station 1, 118.992; west [7 6 8 5] swap after 7
at station 2, 129.766), diesel 212.754,
nearest-neighbour 286.410, Clarke-Wright
251.259, no stations infeasible up to four
vans and 314.667 with five.
"""
import itertools
import math
import random

CUST = [(8, 2), (12, -2), (8, -7), (11, 8),
        (-11, 7), (-14, -3), (-6, -9), (-12, 2)]
DEM = [3, 4, 2, 5, 4, 3, 2, 4]
ST = [(6, 0), (-6, 0), (0, -7)]
Q, K, B, TAU, SPEED, SERV = 14, 2, 34, 6, 0.5, 5
ROUTES = [([4, 1, 2, 3], [(1, 1)]),
          ([7, 6, 8, 5], [(7, 2)])]
OPT = 248.7583472786547
DIESEL = 212.75360762509524

CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    if not ok:
        print("FAIL", name)


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol * max(1.0, abs(b))


class Inst:
    """One EVRP instance priced from definitions."""

    def __init__(self, cust, dem, st, q, k, batt,
                 tau, speed=SPEED, serv=SERV):
        self.cust, self.dem, self.st = cust, dem, st
        self.q, self.k, self.batt = q, k, batt
        self.tau, self.speed, self.serv = tau, speed, serv
        self.pts = [(0, 0)] + list(cust)
        self._route_cache = {}

    def d(self, a, b):
        """Node 0 depot, customer j node j."""
        pa, pb = self.pts[a], self.pts[b]
        return math.hypot(pa[0] - pb[0], pa[1] - pb[1])

    def ds(self, a, s):
        pa = self.pts[a]
        return math.hypot(pa[0] - self.st[s][0],
                          pa[1] - self.st[s][1])

    def insertion_cost(self, seq):
        """Optimal swap insertion into a fixed
        sequence, recursion over legs carrying the
        battery; inf when no insertion is feasible."""
        seq = tuple(seq)
        if seq in self._route_cache:
            return self._route_cache[seq]
        v = (0,) + seq + (0,)
        best = [math.inf]

        def rec(p, batt, t):
            if t >= best[0]:
                return
            if p == len(v) - 1:
                best[0] = t
                return
            a, b = v[p], v[p + 1]
            add_serv = self.serv if b else 0
            leg = self.d(a, b)
            if batt >= leg:
                rec(p + 1, batt - leg,
                    t + leg / self.speed + add_serv)
            for s in range(len(self.st)):
                d1, d2 = self.ds(a, s), self.ds(b, s)
                if batt >= d1 and self.batt >= d2:
                    rec(p + 1, self.batt - d2,
                        t + (d1 + d2) / self.speed
                        + self.tau + add_serv)

        rec(0, self.batt, 0.0)
        self._route_cache[seq] = best[0]
        return best[0]

    def brute(self):
        """Exact optimum by permutation x cut into
        at most K routes, route cost by insertion."""
        n = len(self.cust)
        best = math.inf
        for perm in itertools.permutations(
                range(1, n + 1)):
            for cuts in itertools.combinations_with_replacement(
                    range(n + 1), self.k - 1):
                bounds = (0,) + cuts + (n,)
                total = 0.0
                for a, b in zip(bounds, bounds[1:]):
                    seq = perm[a:b]
                    if not seq:
                        continue
                    if sum(self.dem[j - 1]
                           for j in seq) > self.q:
                        total = math.inf
                        break
                    c = self.insertion_cost(seq)
                    if c == math.inf:
                        total = math.inf
                        break
                    total += c
                    if total >= best:
                        break
                if total < best:
                    best = total
        return best

    def brute_ordered_subsets(self):
        """Exact optimum by enumerating every
        ordered subset as a route, then exact
        cover of the customer set with <= K routes
        by recursion over the lowest uncovered
        customer.  Independent of brute()."""
        n = len(self.cust)
        routes = []          # (mask, cost)
        for size in range(1, n + 1):
            for seq in itertools.permutations(
                    range(1, n + 1), size):
                if sum(self.dem[j - 1]
                       for j in seq) > self.q:
                    continue
                c = self.insertion_cost(seq)
                if c < math.inf:
                    mask = 0
                    for j in seq:
                        mask |= 1 << (j - 1)
                    routes.append((mask, c))
        full = (1 << n) - 1
        memo = {}

        def cover(covered, left):
            if covered == full:
                return 0.0
            if left == 0:
                return math.inf
            key = (covered, left)
            if key in memo:
                return memo[key]
            j = next(j for j in range(n)
                     if not covered >> j & 1)
            best = math.inf
            for mask, c in routes:
                if mask >> j & 1 and not mask & covered:
                    v = c + cover(covered | mask,
                                  left - 1)
                    if v < best:
                        best = v
            memo[key] = best
            return best

        return cover(0, self.k)

    def held_karp_fleet(self, range_limit):
        """Fleet optimum with no stations and a
        per-route length limit (inf for diesel):
        Held-Karp shortest tour per subset, then
        set partition into at most K routes."""
        n = len(self.cust)
        # dp[(mask, last)] shortest path depot->...->last
        dp = {}
        for j in range(1, n + 1):
            dp[(1 << (j - 1), j)] = self.d(0, j)
        for size in range(2, n + 1):
            for mask in range(1 << n):
                if bin(mask).count("1") != size:
                    continue
                for last in range(1, n + 1):
                    if not mask >> (last - 1) & 1:
                        continue
                    prev = mask ^ (1 << (last - 1))
                    vals = [dp[(prev, i)] + self.d(i, last)
                            for i in range(1, n + 1)
                            if prev >> (i - 1) & 1
                            and (prev, i) in dp]
                    if vals:
                        dp[(mask, last)] = min(vals)
        route = {}
        for mask in range(1, 1 << n):
            if sum(self.dem[j - 1] for j in range(1, n + 1)
                   if mask >> (j - 1) & 1) > self.q:
                continue
            tours = [dp[(mask, last)] + self.d(last, 0)
                     for last in range(1, n + 1)
                     if mask >> (last - 1) & 1
                     and (mask, last) in dp]
            if tours and min(tours) <= range_limit:
                k = bin(mask).count("1")
                route[mask] = (min(tours) / self.speed
                               + self.serv * k)
        full = (1 << n) - 1
        F = [math.inf] * (1 << n)
        F[0] = 0.0
        for _ in range(self.k):
            G = list(F)
            for mask, c in route.items():
                for covered in range(1 << n):
                    if not mask & covered and F[covered] < math.inf:
                        v = F[covered] + c
                        if v < G[covered | mask]:
                            G[covered | mask] = v
            F = G
        return F[full]

    def simulate(self, seq, swaps):
        """Price one printed route leg by leg;
        swaps are (after_customer, station) with
        1-based station, after 0 meaning out of
        the depot.  Returns (time, min_battery)."""
        swap_after = dict(swaps)
        batt, t, pos = self.batt, 0.0, 0
        min_batt = batt
        for nxt in list(seq) + [0]:
            if pos in swap_after:
                s = swap_after[pos] - 1
                d1, d2 = self.ds(pos, s), self.ds(nxt, s)
                batt -= d1
                min_batt = min(min_batt, batt)
                batt = self.batt - d2
                t += (d1 + d2) / self.speed + self.tau
            else:
                leg = self.d(pos, nxt)
                batt -= leg
                t += leg / self.speed
            min_batt = min(min_batt, batt)
            if nxt:
                t += self.serv
            pos = nxt
        return t, min_batt

    def can_return(self, j, batt):
        if batt >= self.d(j, 0):
            return True
        return any(batt >= self.ds(j, s)
                   and self.batt >= self.ds(0, s)
                   for s in range(len(self.st)))

    def nn_greedy(self):
        """Nearest-neighbour dispatch from its
        stated definition and tie-breaks."""
        unserved = set(range(1, len(self.cust) + 1))
        total, routes, swaps = 0.0, 0, 0
        while unserved:
            routes += 1
            pos, batt, load, t = 0, self.batt, 0, 0.0
            while True:
                best = None
                for j in sorted(unserved):
                    if load + self.dem[j - 1] > self.q:
                        continue
                    for via in range(len(self.st) + 1):
                        if via == 0:
                            leg = self.d(pos, j)
                            if batt < leg:
                                continue
                            nb = batt - leg
                            add = leg / self.speed + self.serv
                        else:
                            s = via - 1
                            d1 = self.ds(pos, s)
                            d2 = self.ds(j, s)
                            if batt < d1 or self.batt < d2:
                                continue
                            nb = self.batt - d2
                            add = ((d1 + d2) / self.speed
                                   + self.tau + self.serv)
                        if not self.can_return(j, nb):
                            continue
                        if best is None or add < best[0] - 1e-9:
                            best = (add, j, nb, via)
                if best is None:
                    break
                add, j, batt, via = best
                t += add
                swaps += 1 if via else 0
                load += self.dem[j - 1]
                pos = j
                unserved.remove(j)
            if pos:
                if batt >= self.d(pos, 0):
                    t += self.d(pos, 0) / self.speed
                else:
                    leg = min(self.ds(pos, s) + self.ds(0, s)
                              for s in range(len(self.st))
                              if batt >= self.ds(pos, s)
                              and self.batt >= self.ds(0, s))
                    t += leg / self.speed + self.tau
                    swaps += 1
            total += t
        return total, routes, swaps

    def cw_savings(self):
        """Clarke-Wright savings blind to battery,
        then optimal insertion per route."""
        n = len(self.cust)
        pairs = []
        for i in range(1, n + 1):
            for j in range(i + 1, n + 1):
                sav = (self.d(i, 0) + self.d(0, j)
                       - self.d(i, j))
                pairs.append((-sav, i, j))
        pairs.sort()
        routes = [[i] for i in range(1, n + 1)]
        for _, i, j in pairs:
            ri = next(r for r in routes if i in r)
            rj = next(r for r in routes if j in r)
            if ri is rj:
                continue
            if (sum(self.dem[x - 1] for x in ri)
                    + sum(self.dem[x - 1] for x in rj)
                    > self.q):
                continue
            merged = None
            for a in (ri, ri[::-1]):
                for b in (rj, rj[::-1]):
                    if (a[-1] == i and b[0] == j) or \
                            (a[-1] == j and b[0] == i):
                        merged = a + b
            if merged:
                routes = [r for r in routes
                          if r is not ri and r is not rj]
                routes.append(merged)
        total = sum(self.insertion_cost(r) for r in routes)
        return total, len(routes)


def solve_instance(cust, dem, st, q, k, batt, tau,
                   speed=SPEED, serv=SERV):
    """Exact optimum for the guard's seeded
    instances, by permutation enumeration."""
    return Inst(cust, dem, st, q, k, batt, tau,
                speed, serv).brute()


def main():
    base = Inst(CUST, DEM, ST, Q, K, B, TAU)

    check("main optimum by enumeration",
          close(base.brute(), OPT))
    check("main optimum by ordered subsets",
          close(base.brute_ordered_subsets(), OPT))

    served = sorted(j for seq, _ in ROUTES for j in seq)
    check("printed routes partition customers",
          served == list(range(1, 9)))
    loads = [sum(DEM[j - 1] for j in seq)
             for seq, _ in ROUTES]
    check("printed loads 14 and 13 within Q",
          loads == [14, 13])
    times = []
    feasible = True
    for seq, swaps in ROUTES:
        t, min_batt = base.simulate(seq, swaps)
        times.append(t)
        feasible = feasible and min_batt >= -1e-9
    check("printed routes battery-feasible", feasible)
    check("east route time 118.992",
          close(times[0], 118.99185387297052))
    check("west route time 129.766",
          close(times[1], 129.76649340568417))
    check("route times sum to optimum",
          close(sum(times), OPT))
    check("makespan is west route",
          close(max(times), times[1]))
    used = sorted(s for _, swaps in ROUTES
                  for _, s in swaps)
    check("south station unused in base plan",
          used == [1, 2])

    diesel = base.held_karp_fleet(math.inf)
    check("diesel bound by Held-Karp",
          close(diesel, DIESEL))
    check("electrification penalty 16.9 percent",
          round(100 * (OPT / diesel - 1), 1) == 16.9)

    nn, nn_routes, nn_swaps = base.nn_greedy()
    check("nearest-neighbour total",
          close(nn, 286.41040139959375))
    check("nearest-neighbour routes and swaps",
          (nn_routes, nn_swaps) == (2, 2))
    check("nearest-neighbour gap 15.1 percent",
          round(100 * (nn / OPT - 1), 1) == 15.1)
    cw, cw_routes = base.cw_savings()
    check("Clarke-Wright total",
          close(cw, 251.25893677827528))
    check("Clarke-Wright routes", cw_routes == 2)
    check("Clarke-Wright gap 1.0 percent",
          round(100 * (cw / OPT - 1), 1) == 1.0)

    def scen(cust=CUST, dem=DEM, st=ST, q=Q, k=K,
             batt=B, tau=TAU, speed=SPEED):
        return Inst(cust, dem, st, q, k, batt, tau,
                    speed).brute()

    check("range 28", close(scen(batt=28),
                            257.88618819192936))
    check("range 38", close(scen(batt=38),
                            240.06168327328123))
    check("range 42", close(scen(batt=42),
                            229.04588028539166))
    check("range 44 still above diesel",
          scen(batt=44) > diesel + 1)
    check("range 44.5 equals diesel, swaps gone",
          close(scen(batt=44.5), diesel))
    check("range 46 equals diesel",
          close(scen(batt=46), diesel))
    check("tau 0", close(scen(tau=0),
                         234.30597501584379))
    check("tau 12", close(scen(tau=12),
                          260.7583472786547))
    check("tau 24", close(scen(tau=24),
                          284.7583472786547))
    check("tau 22 two and three vans tie",
          close(scen(tau=22, k=2), scen(tau=22, k=3)))
    check("tau 23 third van wins",
          scen(tau=23, k=3) < scen(tau=23, k=2) - 0.1)
    check("tau 23 three-van value",
          close(scen(tau=23, k=3), 282.2758550121523))
    check("close east station",
          close(scen(st=ST[1:]), 273.606330041797))
    check("close west station",
          close(scen(st=[ST[0], ST[2]]),
                272.5514552881929))
    check("close south station free in base case",
          close(scen(st=ST[:2]), OPT))
    winter = scen(batt=B / 1.25)
    check("winter consumption", close(
        winter, 263.6529312929488))
    check("south station used in winter",
          scen(batt=B / 1.25, st=ST[:2]) > winter + 5)
    check("battery degradation 85 percent",
          close(scen(batt=B * 0.85),
                257.88618819192936))
    surge = [d + 1 for d in DEM]
    check("surge two vans infeasible",
          scen(dem=surge, k=2) == math.inf)
    check("surge three vans",
          close(scen(dem=surge, k=3),
                272.66467402735657))
    nost4 = Inst(CUST, DEM, [], Q, 4, B, TAU)
    nost5 = Inst(CUST, DEM, [], Q, 5, B, TAU)
    check("no stations four vans infeasible",
          nost4.held_karp_fleet(B) == math.inf)
    check("no stations five vans",
          close(nost5.held_karp_fleet(B),
                314.6666180156718))
    keep = [0, 1, 2, 4, 5, 6, 7]
    check("drop customer 4", close(
        scen(cust=[CUST[i] for i in keep],
             dem=[DEM[i] for i in keep]),
        206.63916450747456))
    check("traffic speed 0.4",
          close(scen(speed=0.4), 297.94793409831834))
    check("third van changes nothing in base case",
          close(scen(k=3), OPT))

    rng = random.Random(1273)
    for trial in range(4):
        cust = [(rng.randint(-12, 12),
                 rng.randint(-12, 12))
                for _ in range(6)]
        dem = [rng.randint(1, 5) for _ in range(6)]
        st = [(rng.randint(-8, 8), rng.randint(-8, 8))
              for _ in range(2)]
        inst = Inst(cust, dem, st, 12, 2, 34, 6)
        check("seeded instance %d enumeration agrees"
              % trial,
              close(inst.brute(),
                    inst.brute_ordered_subsets())
              or (inst.brute() == math.inf
                  and inst.brute_ordered_subsets()
                  == math.inf))

    failed = [name for name, ok in CHECKS if not ok]
    print("PASS %d/%d" % (len(CHECKS) - len(failed),
                          len(CHECKS)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
