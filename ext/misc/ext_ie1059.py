"""Step 1059 (IE depth): ruralpostman -- exact rural postman
problem (arc routing: snow plough / street sweeper / meter
reading), the required-edge counterpart of the node-routing
samples (vrp.m, vrptw.m, tsp.m) and of shortestpath-style
deadhead travel.  No arc-routing workflow existed in the
course set: every routing sample visits NODES, none must
traverse a named subset of EDGES while paying deadhead cost
on the rest, which is the defining structure of ploughing,
sweeping, refuse collection and pipeline inspection.

Model: undirected graph given as an edge list E with rows
[u v cost required]; a tour starts at the depot, must
traverse every required edge at least once (service), may
traverse any edge any number of times (deadhead), and --
unless 'open' is given -- returns to the depot.  Minimise
total traversed cost.  Costs must be positive; parallel
edges are allowed but the returned node route does not say
which parallel copy was used.

Exact method: shortest paths (Dijkstra) between the depot
and every required-edge endpoint, then DP over
(served subset, last required edge, orientation).  This is
exact, not a heuristic: any tour, read in order of first
service of each required edge, is a sequence of deadhead
paths each costing at least the shortest path between its
endpoints, so the DP value lower-bounds every tour; and the
DP solution itself expands to a real walk (concatenated
shortest paths plus the required traversals) of exactly
the DP cost serving every required edge.  Incidental
service during a deadhead shortest path only helps the
walk, never invalidates it.  Complexity O(2^k * k^2) in
the number k of required edges; k > 18 is refused with a
named error rather than silently approximated.

Witness: tests/core/test_ie1059.py re-derives the optimum
by Dijkstra over the (node, served-mask) state space of
the original graph -- a different state space sharing no
code with this module -- on the worked example, all its
scenarios, and hundreds of random small instances.
"""
import heapq

_MAX_REQUIRED = 18


def _dijkstra(adj, src):
    dist = {src: 0.0}
    parent = {src: None}
    pq = [(0.0, src)]
    while pq:
        d, n = heapq.heappop(pq)
        if d > dist.get(n, float("inf")):
            continue
        for w, c in adj.get(n, ()):
            nd = d + c
            if nd < dist.get(w, float("inf")) - 1e-12:
                dist[w] = nd
                parent[w] = n
                heapq.heappush(pq, (nd, w))
    return dist, parent


def _path(parent, src, dst):
    out = [dst]
    while out[-1] != src:
        out.append(parent[out[-1]])
    out.reverse()
    return out


def solve_rpp(edges, depot, open_tour=False):
    """Exact rural postman optimum.

    edges: iterable of (u, v, cost, required) with 0-based
    node ids; depot: 0-based node id.  Returns
    (cost, route, order): route is the node sequence of one
    optimal walk (starting at depot, ending at depot unless
    open_tour), order is the list of indices into edges of
    the required edges in the order the DP serves them.
    Raises ValueError on invalid input or when a required
    edge is unreachable from the depot.
    """
    edges = [(int(u), int(v), float(c), bool(r))
             for (u, v, c, r) in edges]
    depot = int(depot)
    for (u, v, c, r) in edges:
        if u == v:
            raise ValueError("self-loop edge")
        if not c > 0:
            raise ValueError("edge cost must be positive")
    req = [i for i, e in enumerate(edges) if e[3]]
    if len(req) > _MAX_REQUIRED:
        raise ValueError(
            "too many required edges for exact DP: %d > %d"
            % (len(req), _MAX_REQUIRED))
    if not req:
        return 0.0, [depot], []

    adj = {}
    for (u, v, c, r) in edges:
        adj.setdefault(u, []).append((v, c))
        adj.setdefault(v, []).append((u, c))
    for lst in adj.values():
        lst.sort()

    terminals = {depot}
    for i in req:
        terminals.add(edges[i][0])
        terminals.add(edges[i][1])
    dist, parent = {}, {}
    for t in terminals:
        dist[t], parent[t] = _dijkstra(adj, t)
    for i in req:
        if edges[i][0] not in dist[depot]:
            raise ValueError(
                "required edge %d unreachable from depot" % i)

    k = len(req)
    # state (mask, j, o): served set mask, last served is
    # req[j] traversed in orientation o (0: u->v, 1: v->u),
    # walk currently at the head endpoint.  Value
    # (cost, prev_state); strict-improvement updates with a
    # fixed iteration order make ties deterministic.
    INF = float("inf")
    dp = {}
    for j in range(k):
        u, v, c, _ = edges[req[j]]
        for o, (a, b) in enumerate(((u, v), (v, u))):
            dp[(1 << j, j, o)] = (dist[depot][a] + c, None)
    for mask in range(1 << k):
        for j in range(k):
            if not mask & (1 << j):
                continue
            uj, vj, _, _ = edges[req[j]]
            for o in (0, 1):
                cur = dp.get((mask, j, o))
                if cur is None:
                    continue
                head = vj if o == 0 else uj
                for m in range(k):
                    if mask & (1 << m):
                        continue
                    um, vm, cm, _ = edges[req[m]]
                    for om, (a, b) in enumerate(
                            ((um, vm), (vm, um))):
                        nc = cur[0] + dist[head][a] + cm
                        key = (mask | (1 << m), m, om)
                        if nc < dp.get(key, (INF, None))[0] \
                                - 1e-12:
                            dp[key] = (nc, (mask, j, o))
    full = (1 << k) - 1
    best_key, best_cost = None, INF
    for j in range(k):
        uj, vj, _, _ = edges[req[j]]
        for o in (0, 1):
            head = vj if o == 0 else uj
            tail = 0.0 if open_tour else dist[head][depot]
            total = dp[(full, j, o)][0] + tail
            if total < best_cost - 1e-12:
                best_cost, best_key = total, (full, j, o)

    # Rebuild the service sequence, then expand deadheads.
    seq = []
    key = best_key
    while key is not None:
        seq.append((key[1], key[2]))
        key = dp[key][1]
    seq.reverse()
    route = [depot]
    cur = depot
    order = []
    for (j, o) in seq:
        u, v, c, _ = edges[req[j]]
        a, b = (u, v) if o == 0 else (v, u)
        route.extend(_path(parent[cur], cur, a)[1:])
        route.append(b)
        cur = b
        order.append(req[j])
    if not open_tour:
        route.extend(_path(parent[cur], cur, depot)[1:])
    return best_cost, route, order


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    def ruralpostman_fn(it, a):
        if not 2 <= len(a) <= 3:
            err("ruralpostman دو یا سه ورودی می‌خواهد: "
                "[cost, route, order] = ruralpostman(E, depot)")
        E = H["as_array"](a[0])
        if isinstance(E, str) or not isinstance(E, np.ndarray) \
                or E.ndim != 2 or E.shape[1] != 4 \
                or np.iscomplexobj(E) \
                or not np.all(np.isfinite(E)):
            err("ruralpostman: E ماتریس متناهی با چهار ستون "
                "[u v cost required] است")
        dep = H["as_array"](a[1])
        if isinstance(dep, str) or dep.size != 1 \
                or np.iscomplexobj(dep) \
                or not np.all(np.isfinite(dep)):
            err("ruralpostman: depot گرهٔ آغاز به صورت اسکالر است")
        open_tour = False
        if len(a) == 3:
            t = H["text_of"](a[2])
            if t is None or t.strip().lower() not in (
                    "open", "closed"):
                err("ruralpostman: ورودی سوم 'open' یا 'closed' است")
            open_tour = t.strip().lower() == "open"
        edges = []
        for row in E:
            u, v, c, r = (float(row[0]), float(row[1]),
                          float(row[2]), float(row[3]))
            if u != int(u) or v != int(v) or u < 1 or v < 1 \
                    or u == v:
                err("ruralpostman: شمارهٔ گره‌ها صحیح و مثبت و "
                    "دو سر هر یال متفاوت است")
            if not c > 0:
                err("ruralpostman: هزینهٔ هر یال مثبت است")
            if r not in (0.0, 1.0):
                err("ruralpostman: ستون چهارم صفر یا یک است")
            edges.append((int(u) - 1, int(v) - 1, c, r == 1.0))
        d = float(dep.ravel()[0])
        if d != int(d) or d < 1:
            err("ruralpostman: depot شمارهٔ گرهٔ صحیح مثبت است")
        try:
            cost, route, order = solve_rpp(
                edges, int(d) - 1, open_tour)
        except ValueError as exc:
            err("ruralpostman: %s" % exc)
        return multi_out(it, [
            np.array([[cost]]),
            np.array([[n + 1 for n in route]], dtype=float),
            np.array([[i + 1 for i in order]], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "ruralpostman": (ruralpostman_fn,
                         "[cost, route, order] = ruralpostman(E, depot)\n"
                         "مسئلهٔ پستچی روستایی دقیق: E هر سطر "
                         "[u v cost required] است؛ تور از depot "
                         "آغاز می‌شود، هر یال required=1 را دست‌کم "
                         "یک بار می‌پیماید، روی بقیهٔ یال‌ها "
                         "هزینهٔ عبور خالی می‌دهد و به depot "
                         "بازمی‌گردد؛ 'open' بازگشت را حذف می‌کند. "
                         "route دنبالهٔ گره‌ها و order شمارهٔ "
                         "سطر یال‌های لازم به ترتیب خدمت است. "
                         "حل دقیق با DP روی زیرمجموعه‌ها؛ بیش از "
                         "۱۸ یال لازم رد می‌شود.\n"
                         "مثال: [c, r] = ruralpostman("
                         "[1 2 5 1; 2 3 5 0; 1 3 9 1], 1);",
                         (-1, 3), cat),
    }
