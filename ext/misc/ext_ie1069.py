"""Step 1069 (IE depth): truckdrone -- exact truck-drone
tandem delivery (the flying sidekick travelling salesman
problem, Murray and Chu 2015), the last-mile counterpart of
the node-routing samples (tsp.m, vrp.m, vrptw.m), the
arc-routing rural postman (step 1059) and the paired
dial-a-ride (step 1064).  No tandem workflow existed in the
course set: every routing sample sends one vehicle through
every stop, none lets a second, faster vehicle leave the
first, serve a customer on its own and be recovered at a
later stop -- the defining structure of drone-assisted
delivery, where the saving is the truck detour that never
happens and the limit is the drone's endurance and the
rendezvous the truck must still make.

Model: n customers, row i of C is [x y]; one truck and one
drone leave the depot together.  The truck drives the road
grid, so its travel time between two points is the
Manhattan distance over vt; the drone flies straight, so
its flight time is the Euclidean distance over vd.  A
sortie launches from a truck stop i (the depot or a
customer the truck serves), delivers to one customer j,
and is recovered at a later truck stop k (a customer the
truck serves, or the depot at the end of the tour); the
truck may serve other customers while the drone is away,
and waits at k if it arrives first.  Launch takes 1
minute of truck time, recovery 1, a truck delivery 2, a
drone drop 1 (the drop counts inside the flight).  A
sortie's whole flight -- launch point to j, drop, j to
rendezvous -- must fit the endurance E.  Every customer is
served exactly once, by truck or by drone; the truck tour
is a single route from depot back to depot.  Minimise the
makespan: when the truck is home with the drone recovered.
Waiting anywhere except a rendezvous is never useful, and
the truck never revisits a stop, exactly as in Murray and
Chu's formulation.

Exact method: label-setting DP over (served mask, truck
stop, rendezvous stop or aboard).  A label carries the
truck clock and the drone's arrival time at its rendezvous
(-1 while aboard).  Label A dominates label B at the same
state when clock_A <= clock_B and drone-arrival_A <=
drone-arrival_B: every continuation feasible from B --
same launches, same drives, same waits -- is feasible
from A and finishes no later, because nothing in the
future depends on the past except those two times.
Dominated labels are discarded, every undominated label
is expanded, and every action serves a new customer, so
masks grow strictly and one pass in mask order suffices;
the best terminal label is the exact optimum, not a
heuristic.  Complexity is exponential in n; n > 8 is
refused with a named error rather than silently
approximated.  The instance is always feasible (the truck
alone can serve everyone), so an endurance too small for
any sortie simply returns the exact truck-only tour.

Witness: tests/core/test_ie1069.py re-derives every
optimum by exhaustive depth-first enumeration of action
sequences (launch and drive choices, admissible return
bounds) -- a different method sharing no code with this
module -- on the worked example, all its scenarios and
customer drops, and on random small instances; it also
simulates every returned plan stop by stop to prove the
printed makespan and the endurance of each sortie.
"""

import math

_MAX_CUSTOMERS = 8
_TRUCK_SVC = 2.0
_DRONE_SVC = 1.0
_LAUNCH = 1.0
_RECOVER = 1.0


def solve_truckdrone(customers, depot, vt, vd, endurance):
    """Exact truck-drone tandem optimum (makespan).

    customers: iterable of (x, y); depot: (x, y); vt, vd:
    truck and drone speeds, both positive; endurance: the
    longest allowed sortie flight, positive (a tiny value
    forbids every sortie and yields the truck-only tour).
    Returns (cost, route, sorties): route is the truck stop
    sequence (0 = depot, i = customer i, depot at both
    ends), sorties a list of (launch, customer, rendezvous)
    in the same numbering, in launch order.  Raises
    ValueError on invalid input.
    """
    customers = [(float(x), float(y)) for (x, y) in customers]
    depot = (float(depot[0]), float(depot[1]))
    n = len(customers)
    if n > _MAX_CUSTOMERS:
        raise ValueError(
            "too many customers for exact label DP: %d > %d"
            % (n, _MAX_CUSTOMERS))
    vt = float(vt)
    vd = float(vd)
    endurance = float(endurance)
    if not vt > 0:
        raise ValueError("vt must be positive")
    if not vd > 0:
        raise ValueError("vd must be positive")
    if not endurance > 0:
        raise ValueError("endurance must be positive")
    if n == 0:
        return 0.0, [0, 0], []

    pts = [depot] + customers

    def truck_time(a, b):
        return (abs(pts[a][0] - pts[b][0])
                + abs(pts[a][1] - pts[b][1])) / vt

    def flight_time(a, b):
        return math.hypot(pts[a][0] - pts[b][0],
                          pts[a][1] - pts[b][1]) / vd

    full = (1 << n) - 1
    # labels[(mask, node, dk)] = list of
    # (clock, drone_arrival, route, sorties); dk = -1 while
    # the drone is aboard, else its rendezvous stop.
    labels = {(0, 0, -1): [(0.0, -1.0, (0,), ())]}
    best = None

    def offer(key, cand):
        clock, darr = cand[0], cand[1]
        keep = []
        dominated = False
        for e in labels.get(key, ()):
            if e[0] <= clock + 1e-12 and e[1] <= darr + 1e-12:
                dominated = True
                keep.append(e)
                continue
            if clock <= e[0] + 1e-12 and darr <= e[1] + 1e-12:
                continue  # new label dominates e
            keep.append(e)
        if not dominated:
            keep.append(cand)
        labels[key] = keep

    masks = sorted(range(1 << n),
                   key=lambda m: bin(m).count("1"))
    for mask in masks:
        unserved = [j for j in range(1, n + 1)
                    if not mask >> (j - 1) & 1]
        for (m, node, dk), labs in list(labels.items()):
            if m != mask:
                continue
            for clock, darr, route, sorties in labs:
                if mask == full:
                    if dk == -1:
                        cand = (clock + truck_time(node, 0),
                                route + (0,), sorties)
                    elif dk == 0:
                        cand = (max(clock + truck_time(node, 0),
                                    darr) + _RECOVER,
                                route + (0,), sorties)
                    else:
                        continue  # rendezvous unserved: no
                    if best is None or cand[0] < best[0]:
                        best = cand
                    continue
                if dk == -1:
                    for j in unserved:
                        for k in unserved + [0]:
                            if k == j:
                                continue
                            flight = (flight_time(node, j)
                                      + _DRONE_SVC
                                      + flight_time(j, k))
                            if flight > endurance + 1e-12:
                                continue
                            offer(
                                (mask | (1 << (j - 1)), node, k),
                                (clock + _LAUNCH,
                                 clock + _LAUNCH + flight,
                                 route,
                                 sorties + ((node, j, k),)))
                for j in unserved:
                    arr = clock + truck_time(node, j)
                    ndk, ndarr = dk, darr
                    if dk == j:
                        arr = max(arr, darr) + _RECOVER
                        ndk, ndarr = -1, -1.0
                    offer((mask | (1 << (j - 1)), j, ndk),
                          (arr + _TRUCK_SVC, ndarr,
                           route + (j,), sorties))
    cost, route, sorties = best
    return cost, list(route), [tuple(s) for s in sorties]


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    def scalar(a, what):
        v = H["as_array"](a)
        if isinstance(v, str) or v.size != 1 \
                or np.iscomplexobj(v) \
                or not np.all(np.isfinite(v)):
            err("truckdrone: %s اسکالر متناهی است" % what)
        return float(v.ravel()[0])

    def truckdrone_fn(it, a):
        if len(a) != 5:
            err("truckdrone پنج ورودی می‌خواهد: "
                "[cost, route, sorties] = "
                "truckdrone(C, depot, vt, vd, E)")
        C = H["as_array"](a[0])
        if isinstance(C, str) or not isinstance(C, np.ndarray) \
                or C.ndim != 2 or C.shape[1] != 2 \
                or np.iscomplexobj(C) \
                or not np.all(np.isfinite(C)):
            err("truckdrone: C ماتریس متناهی با دو ستون "
                "[x y] است، هر سطر یک مشتری")
        dep = H["as_array"](a[1])
        if isinstance(dep, str) or dep.size != 2 \
                or np.iscomplexobj(dep) \
                or not np.all(np.isfinite(dep)):
            err("truckdrone: depot مختصات انبار [x y] است")
        vt = scalar(a[2], "vt سرعت کامیون")
        vd = scalar(a[3], "vd سرعت پهپاد")
        endur = scalar(a[4], "E برد پروازی پهپاد")
        if not vt > 0:
            err("truckdrone: vt مثبت است")
        if not vd > 0:
            err("truckdrone: vd مثبت است")
        if not endur > 0:
            err("truckdrone: E مثبت است")
        cust = [(float(r[0]), float(r[1])) for r in C]
        dxy = dep.ravel()
        try:
            cost, route, sorties = solve_truckdrone(
                cust, (float(dxy[0]), float(dxy[1])),
                vt, vd, endur)
        except ValueError as exc:
            err("truckdrone: %s" % exc)
        return multi_out(it, [
            np.array([[cost]]),
            np.array([[float(s) for s in route]], dtype=float),
            np.array([[float(v) for v in s] for s in sorties],
                     dtype=float).reshape(-1, 3),
        ])

    cat = "مهندسی صنایع"
    return {
        "truckdrone": (truckdrone_fn,
                       "[cost, route, sorties] = "
                       "truckdrone(C, depot, vt, vd, E)\n"
                       "تحویل هم‌زمان کامیون–پهپاد دقیق "
                       "(TSP-D): هر سطر C یک مشتری [x y] "
                       "است؛ کامیون روی شبکهٔ خیابان "
                       "(منهتن، سرعت vt) می‌راند و پهپاد "
                       "مستقیم پرواز می‌کند (اقلیدسی، سرعت "
                       "vd). هر پرواز از یک توقف کامیون "
                       "برمی‌خیزد، به یک مشتری می‌رساند و "
                       "در توقف بعدی کامیون یا انبار "
                       "بازیابی می‌شود؛ کامیون میان پرواز "
                       "مشتری‌های دیگر را خدمت می‌دهد و اگر "
                       "زودتر برسد در نقطهٔ بازیابی صبر "
                       "می‌کند. پرتاب ۱، بازیابی ۱، تحویل "
                       "کامیون ۲ و تحویل پهپاد ۱ دقیقه است "
                       "و کل پرواز از E دقیقه بیشتر "
                       "نمی‌شود. route توقف‌های کامیون است "
                       "(۰ انبار) و هر سطر sorties یک پرواز "
                       "[پرتاب مشتری بازیابی]؛ cost زمان "
                       "پایان کار هر دو وسیله. حل دقیق با "
                       "DP برچسبی روی زیرمجموعه‌ها؛ بیش از "
                       "۸ مشتری رد می‌شود و E بسیار کوچک "
                       "تور دقیق کامیون تنها را می‌دهد.\n"
                       "مثال: [c, r, s] = truckdrone("
                       "[4 -9; 14 13], [0 0], 1, 2, 30);",
                       (-1, 3), cat),
    }
