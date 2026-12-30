"""Step 1101 (IE depth): gateassign -- airport gate
assignment (which gate each arriving flight parks at)
solved exactly as a conflict-graph MILP.

The course set holds fleet assignment, berth allocation
and runway scheduling, but no gate-assignment workflow.
Its defining lesson is that the cheapest gate for the
flight in front of you is not a plan: a narrow flight
that takes the close wide-body gate because it is cheap
for its own passengers forces the wide flight behind it
onto the apron, where every passenger pays the bus.
Gate assignment is a classic OR model (Babic, Teodorovic
& Tosic 1984; Mangoubi & Mathaisel 1985): binary
flight-gate variables, one gate per flight, and a
conflict constraint for every pair of flights that
cannot share a gate.

Model: flights i = [arr, dep, size, pax] (times in
minutes from midnight, arr < dep; size 1 narrow, 2 wide,
in general a positive class), gate capacities gatecap_g
(a flight fits gate g when size_i <= gatecap_g), a cost
matrix cost[i, g] with G + 1 columns whose last column
is the apron (remote stand, always available, no
conflicts), and a buffer: two flights may share a gate
only when one departs at least buffer minutes before
the other arrives.  Minimise total cost.  The apron
column makes every instance feasible; what is at stake
is who pays for it.

Method: MILP by HiGHS through scipy.optimize.milp, with
the LP relaxation of the same formulation returned as a
lower bound.  Bad input is a named error, never a
silent relaxation.

Witness: fuzz/fuzz1101_gateassign_witness.py re-derives
every printed optimum by subset DP over flight masks,
gate by gate (no MILP anywhere in the witness optimum),
re-derives the LP bound by an independently built
linprog, reimplements the planner rules, and stresses
this solver on random small instances against the DP.
"""

_MAX_VARS = 30000


def _validate(flights, gatecap, cost, buffer):
    flights = [list(map(float, row)) for row in flights]
    gatecap = [float(x) for x in gatecap]
    cost = [list(map(float, row)) for row in cost]
    buffer = float(buffer)
    if not flights:
        raise ValueError("flights must be nonempty")
    if any(len(r) != 4 for r in flights):
        raise ValueError(
            "flights rows are [arr dep size pax]")
    if not gatecap:
        raise ValueError("gatecap must be nonempty")
    if len(cost) != len(flights) or any(
            len(r) != len(gatecap) + 1 for r in cost):
        raise ValueError(
            "cost must be flights-by-(gates+1), "
            "last column the apron")
    if len(flights) * (len(gatecap) + 1) > _MAX_VARS:
        raise ValueError(
            "flights*(gates+1) exceeds %d" % _MAX_VARS)
    for r in flights:
        if not r[0] < r[1]:
            raise ValueError("arr must precede dep")
        if r[2] < 1 or r[2] != round(r[2]):
            raise ValueError(
                "aircraft size is a positive integer")
        if r[3] < 0:
            raise ValueError("pax must be nonnegative")
    if any(g < 1 or g != round(g) for g in gatecap):
        raise ValueError(
            "gate capacities are positive integers")
    if buffer < 0:
        raise ValueError("buffer is nonnegative")
    if any(x < 0 for row in cost for x in row):
        raise ValueError("costs are nonnegative")
    return flights, gatecap, cost, buffer


def _conflict(flights, buffer, i, j):
    return not (flights[i][1] + buffer <= flights[j][0]
                or flights[j][1] + buffer <= flights[i][0])


def _build(flights, gatecap, cost, buffer):
    """Objective, constraints and variable bounds of the
    conflict MILP.  Variables x[i, g], flight-major,
    g = G is the apron.  Returns (c, A, lb, ub, ub_var,
    n, G)."""
    import numpy as np

    n = len(flights)
    G = len(gatecap)
    nv = n * (G + 1)
    c = np.array([cost[i][g] for i in range(n)
                  for g in range(G + 1)], dtype=float)
    ub_var = np.ones(nv)
    for i in range(n):
        for g in range(G):
            if flights[i][2] > gatecap[g]:
                ub_var[i * (G + 1) + g] = 0.0
    rows, lb, ub = [], [], []

    def add(coefs, lo, hi):
        row = np.zeros(nv)
        for j, v in coefs:
            row[j] += v
        rows.append(row)
        lb.append(lo)
        ub.append(hi)

    for i in range(n):  # one stand per flight
        add([(i * (G + 1) + g, 1.0)
             for g in range(G + 1)], 1.0, 1.0)
    for i in range(n):
        for j in range(i + 1, n):
            if _conflict(flights, buffer, i, j):
                for g in range(G):
                    if ub_var[i * (G + 1) + g] \
                            and ub_var[j * (G + 1) + g]:
                        add([(i * (G + 1) + g, 1.0),
                             (j * (G + 1) + g, 1.0)],
                            -np.inf, 1.0)
    return c, np.array(rows), np.array(lb), np.array(ub), \
        ub_var, n, G


def solve_gateassign(flights, gatecap, cost, buffer=0.0):
    """Exact airport gate assignment.

    Returns dict: assign (gate index 0-based per flight,
    G = apron), total, bound (LP relaxation), apron
    (flights on the apron), apron_pax, gate_cost,
    apron_cost.  Raises ValueError on bad input."""
    import numpy as np
    from scipy.optimize import (Bounds, LinearConstraint,
                                milp)

    flights, gatecap, cost, buffer = _validate(
        flights, gatecap, cost, buffer)
    c, A, lb, ub, ub_var, n, G = _build(
        flights, gatecap, cost, buffer)
    bounds = Bounds(np.zeros(len(c)), ub_var)
    res = milp(c, integrality=np.ones(len(c)),
               constraints=LinearConstraint(A, lb, ub),
               bounds=bounds)
    if not res.success:
        raise ValueError(
            "gate assignment failed (%s)" % res.message)
    x = res.x.reshape(n, G + 1)
    assign = [int(np.argmax(x[i])) for i in range(n)]
    gate_cost = sum(cost[i][assign[i]] for i in range(n)
                    if assign[i] < G)
    apron_cost = sum(cost[i][G] for i in range(n)
                     if assign[i] == G)
    lp = milp(c, integrality=np.zeros(len(c)),
              constraints=LinearConstraint(A, lb, ub),
              bounds=bounds)
    if not lp.success:
        raise ValueError("LP relaxation failed: %s"
                         % lp.message)
    return {"assign": assign,
            "total": float(gate_cost + apron_cost),
            "bound": float(lp.fun),
            "apron": sum(1 for a in assign if a == G),
            "apron_pax": float(sum(
                flights[i][3] for i in range(n)
                if assign[i] == G)),
            "gate_cost": float(gate_cost),
            "apron_cost": float(apron_cost)}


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
            err("gateassign: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def as_vector(v, name):
        rows = as_matrix(v, name)
        return [x for row in rows for x in row]

    def as_scalar(v, name):
        vals = as_vector(v, name)
        if len(vals) != 1:
            err("gateassign: %s اسکالر است" % name)
        return vals[0]

    def gateassign_fn(it, a):
        if len(a) != 4:
            err("gateassign چهار ورودی می‌خواهد: "
                "[assign, total, bound, info] = "
                "gateassign(flights, gatecap, cost, "
                "buffer)")
        flights = as_matrix(a[0], "flights")
        gatecap = as_vector(a[1], "gatecap")
        cost = as_matrix(a[2], "cost")
        buffer = as_scalar(a[3], "buffer")
        try:
            r = solve_gateassign(flights, gatecap, cost,
                                 buffer)
        except ValueError as exc:
            err("gateassign: %s" % exc)
        info = [float(r["apron"]), r["apron_pax"],
                r["gate_cost"], r["apron_cost"]]
        return multi_out(it, [
            np.array([[float(g + 1)]
                      for g in r["assign"]]),
            np.array([[r["total"]]]),
            np.array([[r["bound"]]]),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "gateassign": (gateassign_fn,
                       "[assign, total, bound, info] = "
                       "gateassign(flights, gatecap, "
                       "cost, buffer)\n"
                       "تخصیص دقیق گیت فرودگاه به "
                       "پروازهای ورودی: هر سطر flights "
                       "به صورت [arr dep size pax] است "
                       "(زمان‌ها دقیقه از نیمه‌شب، size "
                       "کلاس هواپیما)، gatecap ظرفیت هر "
                       "گیت، cost هزینهٔ هر پرواز و گیت "
                       "با ستون آخر برای اپرون (جایگاه "
                       "دور، همیشه در دسترس) و buffer "
                       "کمینهٔ فاصلهٔ میان دو پرواز در "
                       "یک گیت است. مجموع هزینه کمینه "
                       "می‌شود؛ assign گیت هر پرواز "
                       "(G+1 یعنی اپرون)، bound کران "
                       "پایین LP و info = [apron "
                       "apronpax gatecost aproncost] "
                       "است. ورودی نادرست خطای نام‌دار "
                       "می‌دهد، نه تقریب خاموش.\n"
                       "مثال: [a, tot] = gateassign("
                       "[360 455 1 90; 390 500 2 255], "
                       "[2 1], [180 450 3750; 510 0 "
                       "9525], 20);",
                       (4, 4), cat),
    }
