"""Step 1096 (IE depth): fleetassign -- aircraft fleet
assignment (which aircraft type flies each leg of a day's
schedule) solved exactly as a time-space MILP.

The course set holds line balancing, QAP layout and queueing
networks, but no fleet-assignment workflow.  Its defining
lesson is that the cheapest type leg by leg is not a plan:
aircraft are conserved, so a type that flies into a station
must fly out again (flow balance per station and type), and
the overnight fleet at each station bounds how many
departures a type can open before arrivals replenish it.
The leg-by-leg cheapest assignment is typically infeasible
on both counts, and the rotation-pairing rule planners use
(same type on an out-and-back pair) is feasible but pays
for ignoring the network.  Exact fleet assignment is a
classic MILP (Abara 1989; Hane et al. 1995): binary
leg-type variables, balance and overnight-cover constraints,
operating cost plus spill cost for demand above capacity.

Model: legs l = [from, to, dep, arr, demand] (times in
minutes from midnight, dep < arr, same day), type capacities
cap_t, operating costs opcost[l, t], fleet sizes fleet_t
(aircraft of each type available overnight, summed over
stations), spill cost per passenger turned away, and a
minimum turnaround turn: an arrival at time a can cover a
departure at time d only when a + turn <= d.  The schedule
is a daily cycle: per station and type, departures equal
arrivals over the day, and overnight aircraft o[s, t] must
cover every prefix deficit (departures up to any time minus
usable arrivals up to that time); sum_s o[s, t] <= fleet_t.
Minimise operating + spill * max(0, demand - cap_t).

Method: MILP by HiGHS through scipy.optimize.milp, with the
LP relaxation of the same formulation returned as a lower
bound.  Infeasibility (fleet too small to cover the
schedule) is a named error, never a silent relaxation.

Witness: samples/ie-course/fleetassign1096_witness.py
re-derives every printed optimum by exhaustive enumeration
of all type assignments (no MILP), checking balance and
overnight cover from first principles, re-derives the LP
bound by an independently built linprog, reimplements the
two planner rules, and stresses this solver on random small
instances against enumeration, feasible and infeasible.
"""

_MAX_VARS = 30000


def _validate(legs, cap, opcost, fleet, spill, turn):
    legs = [list(map(float, row)) for row in legs]
    cap = [float(x) for x in cap]
    fleet = [float(x) for x in fleet]
    opcost = [list(map(float, row)) for row in opcost]
    spill = float(spill)
    turn = float(turn)
    if not legs:
        raise ValueError("legs must be nonempty")
    if any(len(r) != 5 for r in legs):
        raise ValueError(
            "legs rows are [from to dep arr demand]")
    if not cap or len(cap) != len(fleet):
        raise ValueError(
            "cap and fleet must be nonempty and the "
            "same length")
    if len(opcost) != len(legs) or any(
            len(r) != len(cap) for r in opcost):
        raise ValueError("opcost must be legs-by-types")
    if len(legs) * len(cap) > _MAX_VARS:
        raise ValueError(
            "legs*types exceeds %d" % _MAX_VARS)
    for r in legs:
        if r[0] != round(r[0]) or r[1] != round(r[1]) \
                or r[0] < 1 or r[1] < 1 or r[0] == r[1]:
            raise ValueError(
                "stations are distinct positive integers")
        if not r[2] < r[3]:
            raise ValueError("dep must precede arr")
        if r[4] < 0:
            raise ValueError("demand must be nonnegative")
    if any(c <= 0 for c in cap):
        raise ValueError("capacities must be positive")
    if any(f < 0 or f != round(f) for f in fleet):
        raise ValueError(
            "fleet sizes are nonnegative integers")
    if spill < 0 or turn < 0:
        raise ValueError("spill and turn are nonnegative")
    if any(x < 0 for row in opcost for x in row):
        raise ValueError("operating costs are nonnegative")
    return legs, cap, opcost, fleet, spill, turn


def _build(legs, cap, opcost, fleet, spill, turn):
    """Objective and constraints of the time-space MILP.

    Variables: x[l, t] binary (leg-major), then overnight
    o[s, t] integer.  Returns (c, A, lb, ub, n, T, S)."""
    import numpy as np

    n = len(legs)
    T = len(cap)
    S = int(max(max(r[0], r[1]) for r in legs))
    nx = n * T
    nv = nx + S * T
    c = np.zeros(nv)
    for l in range(n):
        for t in range(T):
            c[l * T + t] = opcost[l][t] + spill * max(
                0.0, legs[l][4] - cap[t])
    rows, lb, ub = [], [], []

    def add(coefs, lo, hi):
        row = np.zeros(nv)
        for j, v in coefs:
            row[j] += v
        rows.append(row)
        lb.append(lo)
        ub.append(hi)

    for l in range(n):  # one type per leg
        add([(l * T + t, 1.0) for t in range(T)], 1.0, 1.0)
    for s in range(1, S + 1):
        for t in range(T):
            dep = [l for l in range(n) if legs[l][0] == s]
            arr = [l for l in range(n) if legs[l][1] == s]
            # daily-cycle balance per station and type
            add([(l * T + t, 1.0) for l in dep]
                + [(l * T + t, -1.0) for l in arr],
                0.0, 0.0)
            # overnight cover of every prefix deficit
            for tau in sorted(set(legs[l][2] for l in dep)):
                coefs = [(nx + (s - 1) * T + t, -1.0)]
                coefs += [(l * T + t, 1.0) for l in dep
                          if legs[l][2] <= tau]
                coefs += [(l * T + t, -1.0) for l in arr
                          if legs[l][3] + turn <= tau]
                add(coefs, -np.inf, 0.0)
    for t in range(T):  # fleet size per type
        add([(nx + s * T + t, 1.0) for s in range(S)],
            -np.inf, fleet[t])
    return c, np.array(rows), np.array(lb), np.array(ub), \
        n, T, S


def solve_fleetassign(legs, cap, opcost, fleet, spill,
                      turn=0.0):
    """Exact fleet assignment.

    Returns dict: assign (type index 0-based per leg),
    total, bound (LP relaxation), op_cost, spill_cost,
    spilled (passengers), overnight (per type, summed over
    stations).  Raises ValueError on bad input or when the
    fleet cannot cover the schedule."""
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)

    legs, cap, opcost, fleet, spill, turn = _validate(
        legs, cap, opcost, fleet, spill, turn)
    c, A, lb, ub, n, T, S = _build(
        legs, cap, opcost, fleet, spill, turn)
    nx = n * T
    res = milp(c, integrality=np.ones(len(c)),
               constraints=LinearConstraint(A, lb, ub),
               bounds=Bounds(
                   np.zeros(len(c)),
                   np.concatenate([np.ones(nx),
                                   np.full(S * T, np.inf)])))
    if not res.success:
        raise ValueError(
            "no feasible assignment: the fleet cannot "
            "cover this schedule (%s)" % res.message)
    x = res.x[:nx].reshape(n, T)
    assign = [int(np.argmax(x[l])) for l in range(n)]
    op_cost = sum(opcost[l][assign[l]] for l in range(n))
    spilled = sum(max(0.0, legs[l][4] - cap[assign[l]])
                  for l in range(n))
    # overnight actually needed by this assignment, from
    # first principles (max prefix deficit per station)
    overnight = [0] * T
    for s in range(1, S + 1):
        dep = [l for l in range(n) if legs[l][0] == s]
        arr = [l for l in range(n) if legs[l][1] == s]
        for t in range(T):
            need = 0
            for tau in sorted(set(legs[l][2] for l in dep)):
                d = sum(1 for l in dep
                        if assign[l] == t
                        and legs[l][2] <= tau)
                a = sum(1 for l in arr
                        if assign[l] == t
                        and legs[l][3] + turn <= tau)
                need = max(need, d - a)
            overnight[t] += need
    # LP relaxation bound, same formulation relaxed
    lp = milp(c, integrality=np.zeros(len(c)),
              constraints=LinearConstraint(A, lb, ub),
              bounds=Bounds(
                  np.zeros(len(c)),
                  np.concatenate([np.ones(nx),
                                  np.full(S * T, np.inf)])))
    if not lp.success:
        raise ValueError("LP relaxation failed: %s"
                         % lp.message)
    return {"assign": assign,
            "total": float(op_cost + spill * spilled),
            "bound": float(lp.fun),
            "op_cost": float(op_cost),
            "spill_cost": float(spill * spilled),
            "spilled": float(spilled),
            "overnight": overnight}


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    def as_matrix(v, name):
        arr = H["as_array"](v)
        if isinstance(arr, str) \
                or not isinstance(arr, np.ndarray) \
                or np.iscomplexobj(arr) \
                or not np.all(np.isfinite(arr)):
            err("fleetassign: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def as_vector(v, name):
        rows = as_matrix(v, name)
        return [x for row in rows for x in row]

    def as_scalar(v, name):
        vals = as_vector(v, name)
        if len(vals) != 1:
            err("fleetassign: %s اسکالر است" % name)
        return vals[0]

    def fleetassign_fn(it, a):
        if len(a) != 6:
            err("fleetassign شش ورودی می‌خواهد: "
                "[assign, total, bound, info] = "
                "fleetassign(legs, cap, opcost, fleet, "
                "spill, turn)")
        legs = as_matrix(a[0], "legs")
        cap = as_vector(a[1], "cap")
        opcost = as_matrix(a[2], "opcost")
        fleet = as_vector(a[3], "fleet")
        spill = as_scalar(a[4], "spill")
        turn = as_scalar(a[5], "turn")
        try:
            r = solve_fleetassign(legs, cap, opcost,
                                  fleet, spill, turn)
        except ValueError as exc:
            err("fleetassign: %s" % exc)
        info = [r["op_cost"], r["spill_cost"],
                r["spilled"]] + [float(x)
                                  for x in r["overnight"]]
        return multi_out(it, [
            np.array([[float(t + 1)] for t in r["assign"]]),
            np.array([[r["total"]]]),
            np.array([[r["bound"]]]),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "fleetassign": (fleetassign_fn,
                        "[assign, total, bound, info] = "
                        "fleetassign(legs, cap, opcost, "
                        "fleet, spill, turn)\n"
                        "تخصیص دقیق ناوگان هواپیما به "
                        "پروازهای یک روز: هر سطر legs به "
                        "صورت [from to dep arr demand] است "
                        "(زمان‌ها دقیقه از نیمه‌شب)، cap "
                        "ظرفیت هر نوع، opcost هزینهٔ "
                        "عملیاتی هر پرواز و نوع، fleet شمار "
                        "هواپیمای هر نوع، spill بهای هر "
                        "مسافر برگشته و turn کمینهٔ زمان "
                        "چرخش روی زمین است. تراز جریان هر "
                        "ایستگاه و نوع و پوشش شبانهٔ ناوگان "
                        "رعایت می‌شود و مجموع هزینهٔ عملیاتی "
                        "و سرریز کمینه می‌گردد؛ assign نوع "
                        "هر پرواز، bound کران پایین LP و "
                        "info = [op spillcost spilled "
                        "overnight...] است. ناوگان ناکافی "
                        "خطای نام‌دار می‌دهد، نه تقریب "
                        "خاموش.\n"
                        "مثال: [a, tot] = fleetassign("
                        "[1 2 360 450 165; 2 1 495 585 60], "
                        "[70 180], [5700 10700; 5700 10700], "
                        "[1 1], 220, 45);",
                        (6, 4), cat),
    }
