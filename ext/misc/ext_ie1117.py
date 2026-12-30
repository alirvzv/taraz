"""Step 1117 (IE depth): invroute -- the inventory
routing problem, solved exactly by dynamic programming
over the joint inventory state.

The course set holds vehicle routing and safety stock
as separate workflows, but never the decision that joins
them.  In vendor-managed inventory the supplier owns the
customer's tank level and the truck route at once: visit
too late and the tank runs dry, visit on a fixed round
and the truck drives half empty, wait for a reorder
point and every customer turns urgent on the same
morning.  The defining lesson is that a visit is cheap
exactly when the truck is already passing: a neighbour
topped up early, while its tank is still half full,
costs a few kilometres of detour, while the same
customer visited alone two days later costs a whole
dispatch.  Inventory routing (Bell et al. 1983;
Campbell et al. 1998) is that joint decision.

Model: one depot, n customers with known coordinates
(depot first), deterministic daily demand d[i], tank
capacity U[i] and starting inventory I0[i].  Over a
horizon of T days one vehicle of capacity Q may make at
most one route per day.  A visited customer is filled
to the brim (the order-up-to contract), so the delivery
is U[i] minus the morning inventory; the day's demand
is then consumed and no tank may end the day negative.
Costs are a fixed dispatch charge F plus a per-kilometre
rate on the route length, a holding charge h per unit
of end-of-day inventory, and a salvage credit s per
unit left in the tanks at the horizon end, so the last
days are not distorted by draining.  Product cost is
excluded: total demand is fixed, so it cannot rank
plans.  Malformed or infeasible input is a named error,
never a silent approximation.

Method: exact dynamic programming over days.  The state
is the joint morning-inventory vector; a transition
chooses the subset visited that day (a superset of the
customers who would otherwise run dry, within vehicle
capacity), pays the optimal tour of that subset
(Held-Karp, precomputed for every subset) plus holding,
and moves to the next morning's vector.  Every feasible
plan is a path in this graph and the DP keeps the
cheapest path to every state, so the result is the
exact optimum of the stated model.  The guard test
certifies it with an independent Dijkstra shortest-path
search over the same state graph (tours by permutation
enumeration, no Held-Karp, no day layering) and with
brute-force enumeration of every visit sequence on
seeded small instances.
"""
import math

_MAX_STATES = 400000


def _validate(coords, demand, tank, init, params):
    coords = [(float(x), float(y)) for x, y in coords]
    if len(coords) < 2:
        raise ValueError("need a depot and a customer")
    n = len(coords) - 1
    if n > 8:
        raise ValueError(
            "exact DP is capped at 8 customers")
    demand = [float(v) for v in demand]
    tank = [float(v) for v in tank]
    init = [float(v) for v in init]
    if not (len(demand) == len(tank) == len(init) == n):
        raise ValueError(
            "demand, tank and init match customers")
    for name, vals in (("coords", [c for p in coords
                                   for c in p]),
                       ("demand", demand),
                       ("tank", tank), ("init", init)):
        for v in vals:
            if v != v or v in (float("inf"),
                               float("-inf")):
                raise ValueError("%s is finite" % name)
    for i in range(n):
        if demand[i] <= 0:
            raise ValueError("demand is positive")
        if tank[i] < demand[i]:
            raise ValueError(
                "tank holds at least a day of demand")
        if not 0 <= init[i] <= tank[i]:
            raise ValueError(
                "starting inventory inside the tank")
    params = [float(v) for v in params]
    if len(params) != 6:
        raise ValueError(
            "params is [T Q F perkm hold salvage]")
    T, Q, F, perkm, hold, salvage = params
    if T != round(T) or not 1 <= T <= 14:
        raise ValueError("horizon T is 1..14 days")
    if Q <= 0:
        raise ValueError("vehicle capacity Q positive")
    if min(F, perkm, hold, salvage) < 0:
        raise ValueError("costs are nonnegative")
    return (coords, demand, tank, init,
            (int(T), Q, F, perkm, hold, salvage))


def _tours(coords, n):
    """Optimal tour length and order for every subset,
    Held-Karp.  Customers are 0-based here; the route
    order returned is 1-based customer numbers."""
    dist = [[math.hypot(coords[i][0] - coords[j][0],
                        coords[i][1] - coords[j][1])
             for j in range(n + 1)]
            for i in range(n + 1)]
    length = [0.0] * (1 << n)
    order = [[] for _ in range(1 << n)]
    # dp[mask][last] = (cost, prev) path depot -> ... ->
    # last visiting exactly mask (customers 0-based,
    # node index in dist is customer + 1).
    dp = {}
    for i in range(n):
        dp[(1 << i, i)] = (dist[0][i + 1], -1)
    for mask in range(1, 1 << n):
        for last in range(n):
            if not mask >> last & 1:
                continue
            if mask == 1 << last:
                continue
            best = None
            prev_mask = mask ^ (1 << last)
            for prev in range(n):
                if not prev_mask >> prev & 1:
                    continue
                cand = dp[(prev_mask, prev)][0] \
                    + dist[prev + 1][last + 1]
                if best is None or cand < best[0]:
                    best = (cand, prev)
            dp[(mask, last)] = best
    for mask in range(1, 1 << n):
        best = None
        for last in range(n):
            if not mask >> last & 1:
                continue
            cand = dp[(mask, last)][0] \
                + dist[last + 1][0]
            if best is None or cand < best[0]:
                best = (cand, last)
        length[mask] = best[0]
        route = []
        cur_mask, cur = mask, best[1]
        while cur >= 0:
            route.append(cur + 1)
            prev = dp[(cur_mask, cur)][1]
            cur_mask ^= 1 << cur
            cur = prev
        order[mask] = route[::-1]
    return length, order


def solve_invroute(coords, demand, tank, init, params):
    """Exact inventory routing optimum.

    Returns dict: plan (list of visit masks, one per
    day), routes (1-based customer order per day),
    total, transport, holding, salvage (credit, positive
    number subtracted), dispatches, visits, states.
    Raises ValueError on bad or infeasible input."""
    coords, demand, tank, init, par = _validate(
        coords, demand, tank, init, params)
    T, Q, F, perkm, hold, salvage = par
    n = len(demand)
    tour_len, tour_order = _tours(coords, n)
    route_cost = [0.0] * (1 << n)
    for mask in range(1, 1 << n):
        route_cost[mask] = F + perkm * tour_len[mask]
    bits = [[i for i in range(n) if mask >> i & 1]
            for mask in range(1 << n)]
    # states: morning inventory tuple -> (cost, plan)
    states = {tuple(init): (0.0, ())}
    seen = 1
    for _day in range(T):
        nxt = {}
        for inv, (cost, plan) in states.items():
            must = 0
            optional = []
            for i in range(n):
                if inv[i] < demand[i]:
                    must |= 1 << i
                elif inv[i] < tank[i]:
                    optional.append(i)
            # enumerate supersets of must within the
            # optional customers (a full tank gains
            # nothing from a visit)
            for sub in range(1 << len(optional)):
                mask = must
                for k, i in enumerate(optional):
                    if sub >> k & 1:
                        mask |= 1 << i
                fill = 0.0
                for i in bits[mask]:
                    fill += tank[i] - inv[i]
                if fill > Q + 1e-9:
                    continue
                end = tuple(
                    (tank[i] if mask >> i & 1 else inv[i])
                    - demand[i] for i in range(n))
                new_cost = cost + route_cost[mask] \
                    + hold * sum(end)
                old = nxt.get(end)
                if old is None or new_cost < old[0] - 1e-12:
                    nxt[end] = (new_cost, plan + (mask,))
        if not nxt:
            raise ValueError(
                "no feasible plan: tanks run dry or "
                "the vehicle cannot carry the fills")
        seen += len(nxt)
        if seen > _MAX_STATES:
            raise ValueError(
                "instance too large for exact DP")
        states = nxt
    best = None
    for inv, (cost, plan) in states.items():
        total = cost - salvage * sum(inv)
        if best is None or total < best[0] - 1e-12:
            best = (total, plan, inv)
    total, plan, final_inv = best
    # recompute the split from the plan, from scratch
    inv = list(init)
    transport = holding = 0.0
    for mask in plan:
        transport += route_cost[mask]
        inv = [(tank[i] if mask >> i & 1 else inv[i])
               - demand[i] for i in range(n)]
        holding += hold * sum(inv)
    return {"plan": list(plan),
            "routes": [tour_order[m] for m in plan],
            "total": total, "transport": transport,
            "holding": holding,
            "salvage": salvage * sum(final_inv),
            "dispatches": sum(1 for m in plan if m),
            "visits": sum(len(bits[m]) for m in plan),
            "states": seen, "customers": n, "days": T}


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
            err("invroute: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def invroute_fn(it, a):
        if len(a) != 5:
            err("invroute پنج ورودی می‌خواهد: "
                "[plan, routes, total, split, info] = "
                "invroute(coords, demand, tank, init, "
                "params)")
        coords = as_matrix(a[0], "coords")
        if any(len(row) != 2 for row in coords):
            err("invroute: coords ماتریس (n+1)×2 است؛ "
                "سطر نخست انبار و هر سطر دیگر یک مشتری")
        demand = [x for row in as_matrix(a[1], "demand")
                  for x in row]
        tank = [x for row in as_matrix(a[2], "tank")
                for x in row]
        init = [x for row in as_matrix(a[3], "init")
                for x in row]
        params = [x for row in as_matrix(a[4], "params")
                  for x in row]
        try:
            r = solve_invroute(coords, demand, tank,
                               init, params)
        except ValueError as exc:
            err("invroute: %s" % exc)
        n, T = r["customers"], r["days"]
        plan = [[1.0 if mask >> i & 1 else 0.0
                 for i in range(n)] for mask in r["plan"]]
        routes = []
        for route in r["routes"]:
            row = [0.0] + [float(c) for c in route] \
                + [0.0]
            row += [0.0] * (n + 2 - len(row))
            routes.append(row)
        split = [r["transport"], r["holding"],
                 r["salvage"]]
        info = [float(n), float(T),
                float(r["dispatches"]),
                float(r["visits"]), float(r["states"])]
        return multi_out(it, [
            np.array(plan, dtype=float),
            np.array(routes, dtype=float),
            np.array([[float(r["total"])]]),
            np.array([split], dtype=float),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "invroute": (invroute_fn,
                     "[plan, routes, total, split, info] "
                     "= invroute(coords, demand, tank, "
                     "init, params)\n"
                     "مسیریابی موجودی دقیق: تأمین‌کننده هم "
                     "سطح مخزن مشتری و هم مسیر کامیون را با "
                     "هم تصمیم می‌گیرد. coords ماتریس "
                     "(n+1)×2 است و سطر نخست انبار است؛ "
                     "demand مصرف روزانه، tank گنجایش مخزن "
                     "و init موجودی آغازین هر مشتری است؛ "
                     "params = [T Q F perkm hold salvage] "
                     "افق روزها، گنجایش کامیون، هزینهٔ ثابت "
                     "اعزام، هزینهٔ هر کیلومتر، هزینهٔ "
                     "نگهداری هر واحد در روز و اعتبار "
                     "موجودی پایانی هر واحد است. مشتری "
                     "بازدیدشده تا لبه پر می‌شود، مصرف روز "
                     "پس از آن کم می‌گردد و هیچ مخزنی پایان "
                     "روز منفی نمی‌شود؛ کامیون روزی بیش از "
                     "یک مسیر نمی‌رود. plan ماتریس T×n "
                     "بازدیدها، routes ترتیب مشتریان هر "
                     "روز با صفر انبار در دو سر و صفرهای "
                     "پایانی، total هزینهٔ بهینه، split = "
                     "[transport holding salvage] و info = "
                     "[n T dispatches visits states] است. "
                     "حل دقیق با برنامه‌ریزی پویا روی بردار "
                     "موجودی مشترک است و ورودی نادرست یا "
                     "ناشدنی خطای نام‌دار می‌دهد، نه تقریب "
                     "خاموش.\n"
                     "مثال: [plan, routes, tot] = invroute("
                     "[0 0; 10 0; 12 3], [10 5], [30 20], "
                     "[15 12], [3 40 20 1 0.1 1]);",
                     (5, 5), cat),
    }
