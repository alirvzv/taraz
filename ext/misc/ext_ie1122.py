"""Step 1122 (IE depth): minlatency -- the weighted
minimum latency problem (traveling repairman), solved
exactly by subset dynamic programming.

The course set holds the traveling salesman tour,
vehicle routing, dial-a-ride and orienteering, but
never the objective that field service actually pays.
A repair technician leaving the depot does not bill
kilometres; every customer with a stopped line bills
waiting, at its own downtime rate per minute, from the
moment the shift starts until the technician arrives.
The shortest tour and the nearest-neighbour round both
minimise the wrong thing: they clear the cheap
workshops near the depot first while the expensive
plant across town bleeds, and they finish earliest
precisely because they made the costly customers wait
longest.  The defining lesson is that the cheapest
route can be the longest drive that finishes last --
what is minimised is weighted waiting, not distance
and not makespan.  Minimum latency (Sahni and Gonzalez
1976; Blum et al. 1994) is that objective.

Model: one depot, n customers with known coordinates
(depot first), a downtime weight w[i] (cost per minute
of waiting) and a service time s[i] at each customer.
The technician starts at the depot at time zero,
travels at constant speed, and serves every customer
exactly once; customer i pays w[i] times its arrival
time, so service at earlier stops delays everyone
still waiting.  The return leg is excluded: nobody is
waiting on it, so it cannot rank routes.  Malformed
input is a named error, never a silent approximation.

Method: exact dynamic programming over subsets.  The
state is (visited set, last customer); the clock is
never stored, because every minute spent travelling
or serving while a set R of customers is still
unvisited adds exactly that minute times the total
weight of R to the bill.  Charging each leg to the
customers still waiting turns weighted latency into
an additive subset DP, O(n^2 2^n), capped at 14
customers.  The guard test certifies the optimum with
an independent branch-and-bound enumeration that
carries the explicit clock and shares no recurrence
with this solver, and with brute-force permutation
enumeration on seeded small instances.
"""
import math

_MAX_N = 14


def _validate(coords, weights, service, params):
    coords = [(float(x), float(y)) for x, y in coords]
    if len(coords) < 2:
        raise ValueError("need a depot and a customer")
    n = len(coords) - 1
    if n > _MAX_N:
        raise ValueError(
            "exact subset DP is capped at %d customers"
            % _MAX_N)
    weights = [float(v) for v in weights]
    service = [float(v) for v in service]
    if not (len(weights) == len(service) == n):
        raise ValueError(
            "weights and service match customers")
    for name, vals in (("coords", [c for p in coords
                                   for c in p]),
                       ("weights", weights),
                       ("service", service)):
        for v in vals:
            if v != v or v in (float("inf"),
                               float("-inf")):
                raise ValueError("%s is finite" % name)
    if min(weights) < 0:
        raise ValueError("weights are nonnegative")
    if sum(weights) <= 0:
        raise ValueError("some weight is positive")
    if min(service) < 0:
        raise ValueError("service times nonnegative")
    params = [float(v) for v in params]
    if len(params) != 1:
        raise ValueError("params is [speed]")
    speed = params[0]
    if speed != speed or speed in (float("inf"),
                                   float("-inf")):
        raise ValueError("speed is finite")
    if speed <= 0:
        raise ValueError("speed is positive")
    return coords, weights, service, speed


def solve_minlatency(coords, weights, service, params):
    """Exact weighted minimum latency optimum.

    Returns dict: route (1-based customer order),
    arrivals (arrival minute per stop, route order),
    total (weighted waiting cost), travel (km driven,
    open route), finish (minute the last service ends),
    customers.  Raises ValueError on bad input."""
    coords, weights, service, speed = _validate(
        coords, weights, service, params)
    n = len(weights)
    # dist[i][j] in minutes; node 0 is the depot,
    # customer i (0-based) is node i + 1.
    dist = [[math.hypot(coords[i][0] - coords[j][0],
                        coords[i][1] - coords[j][1])
             / speed
             for j in range(n + 1)]
            for i in range(n + 1)]
    total_w = sum(weights)
    wmask = [0.0] * (1 << n)
    for mask in range(1, 1 << n):
        low = mask & (-mask)
        bit = low.bit_length() - 1
        wmask[mask] = wmask[mask ^ low] + weights[bit]
    inf = float("inf")
    # dp[mask][last]: cheapest weighted waiting for
    # having served exactly mask and standing at last
    # (service there not yet charged; it is charged to
    # the still-unvisited on the next leg).
    dp = [[inf] * n for _ in range(1 << n)]
    par = [[-1] * n for _ in range(1 << n)]
    for j in range(n):
        dp[1 << j][j] = dist[0][j + 1] * total_w
    for mask in range(1 << n):
        # waiting may be zero (only zero-weight
        # customers remain); those legs are free but
        # must still be taken to complete the route.
        waiting = total_w - wmask[mask]
        row = dp[mask]
        for last in range(n):
            base = row[last]
            if base == inf:
                continue
            leg0 = service[last]
            drow = dist[last + 1]
            for j in range(n):
                if mask >> j & 1:
                    continue
                cand = base + (leg0 + drow[j + 1]) \
                    * waiting
                nmask = mask | (1 << j)
                if cand < dp[nmask][j] - 1e-12:
                    dp[nmask][j] = cand
                    par[nmask][j] = last
    full = (1 << n) - 1
    last = min(range(n), key=lambda l: dp[full][l])
    route = []
    mask = full
    while last >= 0:
        route.append(last)
        prev = par[mask][last]
        mask ^= 1 << last
        last = prev
    route = route[::-1]
    # Recompute arrivals and the bill from the route
    # and the model definition, from scratch.
    clock = 0.0
    prev = 0
    arrivals = []
    total = 0.0
    travel_min = 0.0
    for j in route:
        leg = dist[prev][j + 1]
        travel_min += leg
        clock += leg
        arrivals.append(clock)
        total += weights[j] * clock
        clock += service[j]
        prev = j + 1
    return {"route": [j + 1 for j in route],
            "arrivals": arrivals,
            "total": total,
            "travel": travel_min * speed,
            "finish": clock,
            "customers": n}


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
            err("minlatency: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def minlatency_fn(it, a):
        if len(a) != 4:
            err("minlatency چهار ورودی می‌خواهد: "
                "[route, arrivals, total, info] = "
                "minlatency(coords, weights, service, "
                "params)")
        coords = as_matrix(a[0], "coords")
        if any(len(row) != 2 for row in coords):
            err("minlatency: coords ماتریس (n+1)×2 است؛ "
                "سطر نخست انبار و هر سطر دیگر یک مشتری")
        weights = [x for row in as_matrix(a[1],
                                          "weights")
                   for x in row]
        service = [x for row in as_matrix(a[2],
                                          "service")
                   for x in row]
        params = [x for row in as_matrix(a[3], "params")
                  for x in row]
        try:
            r = solve_minlatency(coords, weights,
                                 service, params)
        except ValueError as exc:
            err("minlatency: %s" % exc)
        info = [float(r["customers"]),
                float(r["travel"]),
                float(r["finish"])]
        return multi_out(it, [
            np.array([r["route"]], dtype=float),
            np.array([r["arrivals"]], dtype=float),
            np.array([[float(r["total"])]]),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "minlatency": (minlatency_fn,
                       "[route, arrivals, total, info] = "
                       "minlatency(coords, weights, "
                       "service, params)\n"
                       "کمینهٔ تأخیر وزنی دقیق (تعمیرکار "
                       "سیار): تکنسین از انبار آغاز می‌کند و "
                       "هر مشتری به‌اندازهٔ نرخ توقفش در "
                       "دقیقه، از آغاز شیفت تا رسیدن تکنسین، "
                       "هزینهٔ انتظار می‌دهد؛ پس ارزان‌ترین "
                       "مسیر می‌تواند بلندترین رانندگی و "
                       "دیرترین پایان باشد. coords ماتریس "
                       "(n+1)×2 است و سطر نخست انبار است؛ "
                       "weights نرخ توقف هر مشتری در دقیقه، "
                       "service زمان خدمت در هر مشتری و "
                       "params = [speed] سرعت سفر است. "
                       "خدمت در هر توقف همهٔ منتظران را عقب "
                       "می‌اندازد و برگشت به انبار بیرون است، "
                       "چون کسی بر آن منتظر نیست. route "
                       "ترتیب مشتریان، arrivals دقیقهٔ رسیدن "
                       "به هر توقف به همان ترتیب، total "
                       "هزینهٔ بهینهٔ انتظار وزنی و info = "
                       "[n travel finish] شمار مشتریان، "
                       "کیلومتر رانندگی و دقیقهٔ پایان خدمت "
                       "آخر است. حل دقیق با برنامه‌ریزی پویا "
                       "بر زیرمجموعه‌هاست، تا ۱۴ مشتری، و "
                       "ورودی نادرست خطای نام‌دار می‌دهد، نه "
                       "تقریب خاموش.\n"
                       "مثال: [route, arr, tot] = "
                       "minlatency([0 0; 10 0; 12 3], "
                       "[10 5], [20 10], [1]);",
                       (4, 4), cat),
    }
