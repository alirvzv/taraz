"""Step 1075 (IE depth): orienteer -- exact orienteering
(selective travelling salesman, Tsiligirides 1984), the
profit-collecting counterpart of the routing samples
(tsp.m, vrp.m, vrptw.m, ruralpost1059.m, dialaride1064.m,
truckdrone1069).  Every routing sample in the course set
must serve everyone; none has the defining feature of
orienteering: the day is too short for every site, so the
decision is WHICH sites to visit at all, not only in what
order.  Skipping is the saving and the time budget is the
limit; a rich far cluster competes with many poor near
sites, and a greedy rule that never looks past the next
stop strands the budget in the wrong district.  This is
the scheduling problem of the field-service engineer, the
sales representative and the tourist with one afternoon.

Model: n sites, row i of C is [x y profit service]; one
vehicle leaves the depot, drives the road grid (Manhattan
travel time at speed 1), spends `service` minutes at each
site it visits, collects that site's profit, and must be
back at the depot within the budget T.  Each site is
visited at most once; unvisited sites earn nothing.
Maximise collected profit; among routes collecting the
same profit, minimise the finishing time (lexicographic),
so the returned plan is the earliest-finishing best plan.

Exact method: Held-Karp DP over (visited mask, last site)
holding the minimum elapsed time (travel + service) of any
route visiting exactly that mask and ending at that site.
Profit is a function of the mask alone, so for a fixed
mask only the fastest route to each last site can belong
to an optimum: every continuation of a slower route to the
same (mask, last) is feasible from the faster one and
finishes no later with the same profit.  The optimum is
the best mask whose fastest route plus the drive home
fits T, ties broken by finishing time.  Complexity is
exponential in n; n > 14 is refused with a named error
rather than silently approximated.  A budget too small for
any site returns profit 0 and the empty route [0 0]; the
instance is never infeasible, because staying home always
fits.

Witness: samples/ie-course/orienteer1075_witness.py
re-derives every optimum by exhaustive depth-first
enumeration of routes (every feasible ordered subset,
pruned only by the budget) -- a different method sharing
no code with this module -- on the worked example, its
budget sweep, congestion and depot scenarios and every
single-site drop, and on random small instances; it also
simulates every returned route stop by stop to prove the
printed profit, finishing time and budget fit.
"""

_MAX_SITES = 14


def solve_orienteer(sites, depot, budget):
    """Exact orienteering optimum (lexicographic).

    sites: iterable of (x, y, profit, service); depot:
    (x, y); budget: positive time limit for the whole
    tour, depot to depot.  Returns (profit, route, time):
    route is the stop sequence (0 = depot at both ends,
    i = site i), time the finishing time.  Raises
    ValueError on invalid input.
    """
    sites = [(float(x), float(y), float(p), float(s))
             for (x, y, p, s) in sites]
    depot = (float(depot[0]), float(depot[1]))
    n = len(sites)
    if n > _MAX_SITES:
        raise ValueError(
            "too many sites for exact subset DP: %d > %d"
            % (n, _MAX_SITES))
    budget = float(budget)
    if not budget > 0:
        raise ValueError("budget must be positive")
    for i, (_x, _y, p, s) in enumerate(sites):
        if p < 0:
            raise ValueError(
                "site %d profit must be non-negative"
                % (i + 1))
        if s < 0:
            raise ValueError(
                "site %d service must be non-negative"
                % (i + 1))
    if n == 0:
        return 0.0, [0, 0], 0.0

    pts = [depot] + [(x, y) for (x, y, _p, _s) in sites]
    dist = [[abs(a[0] - b[0]) + abs(a[1] - b[1])
             for b in pts] for a in pts]
    profit = [p for (_x, _y, p, _s) in sites]
    service = [s for (_x, _y, _p, s) in sites]

    size = 1 << n
    mask_profit = [0.0] * size
    for mask in range(1, size):
        low = mask & (-mask)
        bit = low.bit_length() - 1
        mask_profit[mask] = (mask_profit[mask ^ low]
                             + profit[bit])

    inf = float("inf")
    # dp[mask * n + last]: fastest elapsed time visiting
    # exactly mask and ending at site last (0-based);
    # par: previous site, -1 for the first stop.
    dp = [inf] * (size * n)
    par = [-2] * (size * n)
    for i in range(n):
        dp[(1 << i) * n + i] = dist[0][i + 1] + service[i]
        par[(1 << i) * n + i] = -1
    for mask in range(size):
        base = mask * n
        for last in range(n):
            cur = dp[base + last]
            if cur == inf:
                continue
            row = dist[last + 1]
            rest = (~mask) & (size - 1)
            j = 0
            while rest:
                if rest & 1:
                    nt = cur + row[j + 1] + service[j]
                    key = (mask | (1 << j)) * n + j
                    if nt < dp[key]:
                        dp[key] = nt
                        par[key] = last
                rest >>= 1
                j += 1

    best_profit = 0.0
    best_time = 0.0
    best_key = None
    for mask in range(1, size):
        mp = mask_profit[mask]
        if mp < best_profit:
            continue
        base = mask * n
        for last in range(n):
            cur = dp[base + last]
            if cur == inf:
                continue
            total = cur + dist[last + 1][0]
            if total > budget + 1e-12:
                continue
            if (mp > best_profit
                    or total < best_time - 1e-12):
                best_profit = mp
                best_time = total
                best_key = (mask, last)
    if best_key is None:
        return 0.0, [0, 0], 0.0

    route = []
    mask, last = best_key
    while last != -1:
        route.append(last + 1)
        prev = par[mask * n + last]
        mask ^= 1 << last
        last = prev
    route = [0] + route[::-1] + [0]
    return best_profit, route, best_time


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    def orienteer_fn(it, a):
        if len(a) != 3:
            err("orienteer سه ورودی می‌خواهد: "
                "[profit, route, time] = "
                "orienteer(C, depot, T)")
        C = H["as_array"](a[0])
        if isinstance(C, str) \
                or not isinstance(C, np.ndarray) \
                or C.ndim != 2 or C.shape[1] != 4 \
                or np.iscomplexobj(C) \
                or not np.all(np.isfinite(C)):
            err("orienteer: C ماتریس متناهی با چهار ستون "
                "[x y profit service] است، هر سطر یک سایت")
        dep = H["as_array"](a[1])
        if isinstance(dep, str) or dep.size != 2 \
                or np.iscomplexobj(dep) \
                or not np.all(np.isfinite(dep)):
            err("orienteer: depot مختصات انبار [x y] است")
        Tv = H["as_array"](a[2])
        if isinstance(Tv, str) or Tv.size != 1 \
                or np.iscomplexobj(Tv) \
                or not np.all(np.isfinite(Tv)):
            err("orienteer: T بودجهٔ زمانی اسکالر متناهی است")
        budget = float(Tv.ravel()[0])
        if not budget > 0:
            err("orienteer: T مثبت است")
        sites = [(float(r[0]), float(r[1]),
                  float(r[2]), float(r[3])) for r in C]
        dxy = dep.ravel()
        try:
            prof, route, total = solve_orienteer(
                sites, (float(dxy[0]), float(dxy[1])),
                budget)
        except ValueError as exc:
            err("orienteer: %s" % exc)
        return multi_out(it, [
            np.array([[prof]]),
            np.array([[float(s) for s in route]],
                     dtype=float),
            np.array([[total]]),
        ])

    cat = "مهندسی صنایع"
    return {
        "orienteer": (orienteer_fn,
                      "[profit, route, time] = "
                      "orienteer(C, depot, T)\n"
                      "جهت‌یابی دقیق (orienteering): هر سطر "
                      "C یک سایت [x y profit service] است؛ "
                      "وسیله از انبار روی شبکهٔ خیابان "
                      "(منهتن، سرعت ۱) می‌راند، در هر سایت "
                      "service دقیقه می‌ماند و profit آن را "
                      "می‌گیرد و باید در بودجهٔ T به انبار "
                      "برگردد؛ هر سایت حداکثر یک بار و "
                      "سایتِ نرفته هیچ نمی‌آورد. سود "
                      "بیشینه می‌شود و میان مسیرهای هم‌سود "
                      "زودتر تمام‌شونده برگزیده می‌شود. "
                      "route توقف‌هاست (۰ انبار در دو سر) و "
                      "time زمان پایان. حل دقیق با DP "
                      "زیرمجموعه‌ای؛ بیش از ۱۴ سایت رد "
                      "می‌شود و بودجهٔ بسیار کوچک سود صفر و "
                      "مسیر تهی [0 0] می‌دهد.\n"
                      "مثال: [p, r, t] = orienteer("
                      "[3 4 10 5; 6 0 12 5], [0 0], 40);",
                      (-1, 3), cat),
    }
