"""Step 1064 (IE depth): dialaride -- exact dial-a-ride
problem (demand-responsive paratransit: patient transport,
community shuttle, shared-ride taxi), the paired
pickup-and-delivery counterpart of the node-routing samples
(vrp.m, vrptw.m, tsp.m) and of the arc-routing rural
postman (step 1059).  No pickup-and-delivery workflow
existed in the course set: every routing sample visits
stops independently, none pairs a pickup with its own
delivery under precedence, a seat capacity shared by
passengers on board at the same time, and a maximum ride
time per passenger -- the defining structure of paratransit
scheduling, where sharing the vehicle is the saving and
the ride-time cap is the service promise that limits it.

Model: n requests, row i of P is [px py dx dy] (pickup and
delivery coordinates on a city grid); travel time between
two points is the Manhattan distance in minutes.  One
vehicle leaves the depot, serves every pickup before its
own delivery, never carries more than Q passengers at
once, keeps every passenger's ride time -- from the end of
boarding (3 minutes) to arrival at the delivery, before
alighting (2 minutes) -- at or below max_ride, and returns
to the depot.  Minimise route completion time; among
completion-optimal routes, minimise total passenger ride
time (lexicographic), because two routes can finish
together while one keeps passengers on board far longer.
Waiting is never useful here: with no time windows it only
delays every later event and lengthens the rides of
passengers already on board, so an earliest schedule for
any stop sequence dominates every delayed one.

Exact method: label-setting DP over (served-stop mask,
last stop).  A label carries the clock, the boarding-end
time of every passenger on board, and an adjusted ride
value adj = (ride time of delivered passengers) minus
(sum of boarding-end times of passengers on board); adj
falls by the boarding-end time at a pickup and rises by
the arrival time at a delivery, so at the full mask adj
is exactly total ride time.  Label A dominates label B at
the same (mask, last) when clock_A <= clock_B, every
on-board passenger boarded no earlier under A (more ride
budget left), and adj_A <= adj_B: any feasible completion
sequence from B is then feasible from A (every event no
later, on-board rides no longer, later passengers' ride
durations unchanged because their whole trip shifts by
the same offset), finishes no later, and its total ride
time differs by (adj_A - adj_B) minus (passengers on
board) times the clock advantage, so no worse.  Dominated
labels are discarded; every undominated label is expanded,
so the surviving full-mask label with smallest
(completion, total ride) is the exact lexicographic
optimum, not a heuristic.  Complexity is exponential in n;
n > 8 is refused with a named error rather than silently
approximated.  An infeasible instance (some passenger
cannot be served within max_ride even alone, or capacity
below one) returns cost Inf with an empty route instead of
raising, so scenario sweeps can price infeasibility.

Witness: tests/core/test_ie1064.py re-derives every optimum
by exhaustive depth-first enumeration of stop sequences
(precedence, capacity and ride-time pruning plus admissible
lower bounds) -- a different method sharing no code with
this module -- on the worked example, all its scenarios,
drops and two-vehicle splits, and on hundreds of random
small instances including infeasible ones.
"""

_MAX_REQUESTS = 8
_BOARD = 3.0
_ALIGHT = 2.0


def solve_darp(reqs, depot, capacity, max_ride):
    """Exact dial-a-ride optimum, lexicographic in
    (completion time, total ride time).

    reqs: iterable of (px, py, dx, dy); depot: (x, y);
    capacity: seats Q >= 1; max_ride: minutes, may be inf.
    Returns (cost, route, rides): route is the signed stop
    sequence (+i pickup of request i, -i its delivery,
    1-based), rides[i] that passenger's ride time.  An
    infeasible instance returns (inf, [], []).
    Raises ValueError on invalid input.
    """
    reqs = [(float(px), float(py), float(dx), float(dy))
            for (px, py, dx, dy) in reqs]
    depot = (float(depot[0]), float(depot[1]))
    n = len(reqs)
    if n > _MAX_REQUESTS:
        raise ValueError(
            "too many requests for exact label DP: %d > %d"
            % (n, _MAX_REQUESTS))
    if int(capacity) != capacity or capacity < 1:
        raise ValueError("capacity must be a positive integer")
    capacity = int(capacity)
    max_ride = float(max_ride)
    if not max_ride > 0:
        raise ValueError("max_ride must be positive")
    if n == 0:
        return 0.0, [], []

    # Nodes: 0 depot, 1..n pickups, n+1..2n deliveries.
    pts = [depot] + [(r[0], r[1]) for r in reqs] \
        + [(r[2], r[3]) for r in reqs]
    size = 2 * n + 1
    dist = [[abs(pts[a][0] - pts[b][0])
             + abs(pts[a][1] - pts[b][1])
             for b in range(size)] for a in range(size)]
    svc = [0.0] + [_BOARD] * n + [_ALIGHT] * n

    def onboard(mask):
        return [i for i in range(n)
                if mask >> i & 1 and not mask >> (n + i) & 1]

    # labels[(mask, last)] = list of
    # (clock, adj, pickups tuple, path tuple of nodes).
    # Bit i of mask: pickup i served; bit n+i: delivery i.
    labels = {(0, 0): [(0.0, 0.0, (-1.0,) * n, ())]}
    masks = sorted(range(1 << (2 * n)),
                   key=lambda m: bin(m).count("1"))
    for mask in masks:
        onb = onboard(mask)
        cands = []
        for i in range(n):
            if not mask >> i & 1 and len(onb) < capacity:
                cands.append(1 + i)
            if mask >> i & 1 and not mask >> (n + i) & 1:
                cands.append(1 + n + i)
        if not cands:
            continue
        for last in range(size):
            labs = labels.get((mask, last))
            if not labs:
                continue
            for clock, adj, pick, path in labs:
                for nxt in cands:
                    arr = clock + dist[last][nxt]
                    npick = list(pick)
                    if nxt > n:  # delivery of request i
                        i = nxt - 1 - n
                        if arr - pick[i] > max_ride + 1e-12:
                            continue
                        nmask = mask | (1 << (n + i))
                        nadj = adj + arr
                    else:  # pickup of request i
                        i = nxt - 1
                        nmask = mask | (1 << i)
                        nadj = adj - (arr + svc[nxt])
                        npick[i] = arr + svc[nxt]
                    nclock = arr + svc[nxt]
                    npick_t = tuple(npick)
                    nonb = onboard(nmask)
                    key = (nmask, nxt)
                    keep = []
                    dominated = False
                    for e in labels.get(key, ()):
                        if e[0] <= nclock + 1e-12 \
                                and e[1] <= nadj + 1e-12 \
                                and all(e[2][j] >= npick_t[j]
                                        - 1e-12
                                        for j in nonb):
                            dominated = True
                            keep.append(e)
                            continue
                        if nclock <= e[0] + 1e-12 \
                                and nadj <= e[1] + 1e-12 \
                                and all(npick_t[j] >= e[2][j]
                                        - 1e-12
                                        for j in nonb):
                            continue  # new label dominates e
                        keep.append(e)
                    if not dominated:
                        keep.append((nclock, nadj, npick_t,
                                     path + (nxt,)))
                    labels[key] = keep

    full = (1 << (2 * n)) - 1
    best = None
    for last in range(1, size):
        for clock, adj, pick, path in labels.get(
                (full, last), ()):
            total = clock + dist[last][0]
            cand = (total, adj, path)
            if best is None or cand < best:
                best = cand
    if best is None:
        return float("inf"), [], []
    cost, _total_ride, path = best
    route = [(node if node <= n else -(node - n))
             for node in path]
    rides = [0.0] * n
    clock = 0.0
    last = 0
    boarded = {}
    for node in path:
        arr = clock + dist[last][node]
        if node > n:
            rides[node - 1 - n] = arr - boarded[node - 1 - n]
        clock = arr + svc[node]
        if node <= n:
            boarded[node - 1] = clock
        last = node
    return cost, route, rides


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    def dialaride_fn(it, a):
        if len(a) != 4:
            err("dialaride چهار ورودی می‌خواهد: "
                "[cost, route, rides] = "
                "dialaride(P, depot, Q, maxRide)")
        P = H["as_array"](a[0])
        if isinstance(P, str) or not isinstance(P, np.ndarray) \
                or P.ndim != 2 or P.shape[1] != 4 \
                or np.iscomplexobj(P) \
                or not np.all(np.isfinite(P)):
            err("dialaride: P ماتریس متناهی با چهار ستون "
                "[px py dx dy] است، هر سطر یک درخواست")
        dep = H["as_array"](a[1])
        if isinstance(dep, str) or dep.size != 2 \
                or np.iscomplexobj(dep) \
                or not np.all(np.isfinite(dep)):
            err("dialaride: depot مختصات انبار [x y] است")
        cap = H["as_array"](a[2])
        if isinstance(cap, str) or cap.size != 1 \
                or np.iscomplexobj(cap) \
                or not np.all(np.isfinite(cap)):
            err("dialaride: Q ظرفیت صندلی به صورت اسکالر است")
        mr = H["as_array"](a[3])
        if isinstance(mr, str) or mr.size != 1 \
                or np.iscomplexobj(mr):
            err("dialaride: maxRide سقف زمان سفر مسافر "
                "به صورت اسکالر است (Inf یعنی بی‌سقف)")
        q = float(cap.ravel()[0])
        if q != int(q) or q < 1:
            err("dialaride: Q عدد صحیح مثبت است")
        max_ride = float(mr.ravel()[0])
        if not max_ride > 0:
            err("dialaride: maxRide مثبت است")
        reqs = [(float(r[0]), float(r[1]),
                 float(r[2]), float(r[3])) for r in P]
        dxy = dep.ravel()
        try:
            cost, route, rides = solve_darp(
                reqs, (float(dxy[0]), float(dxy[1])),
                int(q), max_ride)
        except ValueError as exc:
            err("dialaride: %s" % exc)
        return multi_out(it, [
            np.array([[cost]]),
            np.array([[float(s) for s in route]], dtype=float),
            np.array([[float(r) for r in rides]], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "dialaride": (dialaride_fn,
                      "[cost, route, rides] = "
                      "dialaride(P, depot, Q, maxRide)\n"
                      "مسئلهٔ دیال-ا-راید دقیق (حمل‌ونقل "
                      "تقاضامحور): هر سطر P یک درخواست "
                      "[px py dx dy] است؛ یک وسیله با Q صندلی "
                      "از depot حرکت می‌کند، هر مسافر را پیش "
                      "از پیاده‌کردنش سوار می‌کند، زمان سفر هر "
                      "مسافر از maxRide دقیقه بیشتر نمی‌شود و "
                      "به انبار بازمی‌گردد. زمان سفر منهتن "
                      "است، سوارشدن ۳ و پیاده‌شدن ۲ دقیقه. "
                      "route دنبالهٔ توقف‌هاست (+i سوارشدن و "
                      "-i پیاده‌شدن درخواست i) و rides زمان "
                      "سفر هر مسافر. کمینه‌سازی نخست زمان "
                      "پایان مسیر و سپس مجموع زمان سفر "
                      "مسافران است؛ نمونهٔ نشدنی cost=Inf "
                      "می‌دهد. حل دقیق با DP برچسبی روی "
                      "زیرمجموعه‌ها؛ بیش از ۸ درخواست رد "
                      "می‌شود.\n"
                      "مثال: [c, r] = dialaride("
                      "[1 0 4 0; 2 0 5 0], [0 0], 2, 30);",
                      (-1, 3), cat),
    }
