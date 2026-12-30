#!/usr/bin/env python3
"""Independent witness for step 1207: exact
reservoir operation by dynamic programming
(sample reservoir1207.m; no builtin exists yet,
the solver is backward DP over integer storage
levels written in the Taraz script itself).

Nothing here shares that dynamic program.  The
course optimum and the six scenario optima are
re-derived by a mixed-integer program (SciPy/
HiGHS: integer storage, release, spill and
shortage variables, one balance equation per
period), the MILP formulation itself is checked
against brute-force enumeration of every release
sequence on 20 seeded small instances, the two
operator rules are reimplemented from their
stated definitions, and the printed release plan
is re-priced and checked feasible from the data.
Headline: optimum 644 with releases
[0 6 12 12 14 16 14 10] and shortage 22, against
395 for demand-first (same delivered volume,
same shortage, worse timing) and 87 for
max-release.
"""
import os
import random

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))

INFLOW = [18, 22, 12, 4, 2, 2, 3, 6]
DEMAND = [14, 14, 12, 12, 14, 16, 14, 10]
PRICE = [1, 1, 3, 6, 10, 16, 13, 4]
CAP = 50
S0 = 15
RMAX = 18
QPEN = 4
VTERM = 3
OPT_TOTAL = 644
OPT_RELEASE = [0, 6, 12, 12, 14, 16, 14, 10]
OPT_STORAGE = [15, 33, 49, 49, 41, 29, 15, 4, 0]


def milp_optimum(inflow, demand, price, cap, s0,
                 rmax, qpen, vterm):
    """Exact optimum by MILP; returns the total.

    Variables per period t: release r_t, spill
    w_t, shortage h_t, and storage s_t for
    t = 0..T.  Release is capped at demand here:
    releasing above demand earns nothing, costs
    stored water worth vterm >= 0, and spill is
    free, so no optimal plan does it -- the
    brute-force check below, which allows release
    up to rmax regardless of demand, is what
    certifies that cap on the small instances.
    """
    import numpy as np
    from scipy.optimize import (Bounds,
                                LinearConstraint,
                                milp)
    periods = len(inflow)
    # Layout: r (T), w (T), h (T), s (T + 1).
    nvar = 3 * periods + periods + 1
    coeff = np.zeros(nvar)
    for t in range(periods):
        coeff[t] = -price[t]
        coeff[2 * periods + t] = qpen
    coeff[-1] = -vterm
    lb = np.zeros(nvar)
    ub = np.full(nvar, np.inf)
    for t in range(periods):
        ub[t] = min(rmax, demand[t])
        ub[2 * periods + t] = demand[t]
    for t in range(periods + 1):
        ub[3 * periods + t] = cap
    lb[3 * periods] = ub[3 * periods] = s0
    rows = []
    rhs = []
    for t in range(periods):
        # s_{t+1} = s_t + inflow - r_t - w_t
        row = np.zeros(nvar)
        row[3 * periods + t + 1] = 1
        row[3 * periods + t] = -1
        row[t] = 1
        row[periods + t] = 1
        rows.append(row)
        rhs.append(inflow[t])
        # h_t >= demand_t - r_t
        row = np.zeros(nvar)
        row[2 * periods + t] = 1
        row[t] = 1
        rows.append(row)
        rhs.append(None)  # lower-bounded below
    lower = []
    upper = []
    for t in range(periods):
        lower.append(rhs[2 * t])
        upper.append(rhs[2 * t])
        lower.append(demand[t])
        upper.append(np.inf)
    res = milp(
        coeff,
        integrality=np.ones(nvar),
        bounds=Bounds(lb, ub),
        constraints=LinearConstraint(
            np.array(rows), np.array(lower),
            np.array(upper)))
    if not res.success:
        raise RuntimeError("MILP failed: %s"
                           % res.message)
    return round(-res.fun)


def brute_optimum(inflow, demand, price, cap, s0,
                  rmax, qpen, vterm):
    """Exact optimum by enumerating every release
    sequence (release up to rmax, demand or not).
    Only for small instances."""
    periods = len(inflow)
    best = [None]

    def walk(t, storage, total):
        if t == periods:
            total += vterm * storage
            if best[0] is None or total > best[0]:
                best[0] = total
            return
        avail = storage + inflow[t]
        for r in range(min(rmax, avail) + 1):
            gain = (price[t] * min(r, demand[t])
                    - qpen * max(0, demand[t] - r))
            walk(t + 1, min(cap, avail - r),
                 total + gain)

    walk(0, s0, 0)
    return best[0]


def simulate(release, inflow, demand, price, cap,
             s0, rmax, qpen, vterm):
    """Re-price a release plan from the data;
    returns (total, storage path, spill list), or
    None if the plan is infeasible."""
    storage = [s0]
    spill = []
    total = 0
    s = s0
    for t, r in enumerate(release):
        if r < 0 or r > rmax or r > s + inflow[t]:
            return None
        total += (price[t] * min(r, demand[t])
                  - qpen * max(0, demand[t] - r))
        spill.append(max(0, s + inflow[t] - r - cap))
        s = min(cap, s + inflow[t] - r)
        storage.append(s)
    return total + vterm * s, storage, spill


def greedy(inflow, demand, price, cap, s0, rmax,
           qpen, vterm, mode):
    """Operator rules from their stated
    definitions: mode 1 demand-first, mode 2
    max-release.  Returns (total, release)."""
    release = []
    s = s0
    for t in range(len(inflow)):
        avail = s + inflow[t]
        if mode == 1:
            r = min(demand[t], rmax, avail)
        else:
            r = min(rmax, avail)
        release.append(r)
        s = min(cap, avail - r)
    total, _, _ = simulate(release, inflow, demand,
                           price, cap, s0, rmax,
                           qpen, vterm)
    return total, release


def scenarios():
    """(label, kwargs, expected total) for the six
    scenarios the sample re-solves."""
    base = dict(inflow=INFLOW, demand=DEMAND,
                price=PRICE, cap=CAP, s0=S0,
                rmax=RMAX, qpen=QPEN, vterm=VTERM)
    out = []
    for label, change, want in [
            ("cap35", dict(cap=35), 574),
            ("cap70", dict(cap=70), 644),
            ("drought",
             dict(inflow=[x // 2 for x in INFLOW]),
             374),
            ("vterm8", dict(vterm=8), 647),
            ("rmax12", dict(rmax=12), 542),
            ("peakEarly",
             dict(price=[16, 13, 10, 6, 3, 1, 1, 4]),
             600)]:
        args = dict(base)
        args.update(change)
        out.append((label, args, want))
    return out


def main():
    checks = []

    def check(ok, label):
        checks.append(bool(ok))
        if not ok:
            print("FAIL", label)

    base = dict(inflow=INFLOW, demand=DEMAND,
                price=PRICE, cap=CAP, s0=S0,
                rmax=RMAX, qpen=QPEN, vterm=VTERM)

    check(S0 + sum(INFLOW) == 84, "supply 84")
    check(sum(DEMAND) == 106, "demand 106")
    check(milp_optimum(**base) == OPT_TOTAL,
          "MILP optimum 644")

    priced = simulate(OPT_RELEASE, **base)
    check(priced is not None, "plan feasible")
    check(priced[0] == OPT_TOTAL, "plan reprices 644")
    check(priced[1] == OPT_STORAGE, "storage path")
    check(sum(priced[2]) == 0, "no spill")
    check(sum(max(0, d - r) for d, r in
              zip(DEMAND, OPT_RELEASE)) == 22,
          "shortage 22")
    check(sum(min(r, d) for r, d in
              zip(OPT_RELEASE, DEMAND)) == 84,
          "delivered 84")

    total, release = greedy(**base, mode=1)
    check(total == 395, "demand-first 395")
    check(sum(min(r, d) for r, d in
              zip(release, DEMAND)) == 84,
          "demand-first delivered 84")
    check(sum(max(0, d - r) for d, r in
              zip(DEMAND, release)) == 22,
          "demand-first shortage 22")
    total, release = greedy(**base, mode=2)
    check(total == 87, "max-release 87")
    check(sum(min(r, d) for r, d in
              zip(release, DEMAND)) == 65,
          "max-release delivered 65")

    for label, args, want in scenarios():
        check(milp_optimum(**args) == want,
              "scenario %s" % label)

    rng = random.Random(1207)
    for i in range(20):
        periods = rng.randint(3, 5)
        cap = rng.randint(4, 12)
        args = dict(
            inflow=[rng.randint(0, 8)
                    for _ in range(periods)],
            demand=[rng.randint(0, 8)
                    for _ in range(periods)],
            price=[rng.randint(0, 9)
                   for _ in range(periods)],
            cap=cap,
            s0=rng.randint(0, cap),
            rmax=rng.randint(1, 7),
            qpen=rng.randint(0, 5),
            vterm=rng.randint(0, 5))
        check(milp_optimum(**args)
              == brute_optimum(**args),
              "small %d MILP vs brute" % i)

    passed = sum(checks)
    print("PASS %d/%d" % (passed, len(checks)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
