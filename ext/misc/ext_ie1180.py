"""Step 1180 (IE depth): emptyrepo -- exact empty
container repositioning over a time-expanded port
network.

The course set holds vehicle routing, inventory
rationing and fleet assignment but never the
question every container line opens its week with:
imports unload full and leave empties where they
are not wanted, exports need empties where none
arrive, so which empties sail empty to which port
in which week, which are held in the yard, and
where is leasing a box cheaper than moving one?
The defining lesson is prepositioning under a
capped cheap lane: the cheap backhaul lane into
the peak port can carry only a few boxes a week,
so the optimum sails it full every week from the
first week and holds boxes at the peak port,
weeks before the peak, while a planner who only
balances next week's deficit discovers the peak
when the cheap lane is already full and pays the
expensive lane instead.  In the course instance
the lease count is fixed by arithmetic -- total
demand exceeds total supply by 23 and every
supplied box is used -- so the whole decision is
routing cost, and next-week greedy pays 7.4% more
for the same 23 leases.

Model: supply and demand are P-by-T matrices of
whole containers per port and week (empties
becoming available, empties needed for export);
cost and cap are P-by-P lane matrices (cost of
sailing one empty from row port to column port,
vessel slots per week on that lane; diagonal
ignored); params is [lease hold salvage dispose]:
leasing one box for one week's demand, holding
one box in a yard for one week, the credit for a
box left at the horizon end, and the cost of
disposing of a surplus box (returning it to the
lessor).  A box sent in week t arrives in week
t+1.  Demand must be met; leased boxes serve
that week's demand and leave the system.  All
data in the course instance are synthetic and
stated in the sample; rates are modelling inputs,
not measured claims.  Loaded routing, vessel
scheduling, container type substitution and
demand uncertainty belong to later stages and are
outside the model.  Malformed input is a named
error, never a silent approximation.

Method: exact min-cost flow on the time-expanded
network (one node per port-week, carry arcs at
the holding rate, lane arcs to next week at lane
cost under lane cap, lease arcs into each
port-week, dispose and terminal-salvage arcs out),
solved by successive shortest paths with
potentials; integer data give an integer plan.
Capped at 8 ports, 8 weeks and 1000 supplied plus
demanded boxes.  The guard test certifies the
optimum independently: a mixed-integer program
(SciPy/HiGHS: integer lease, carry, move, dispose
and terminal variables under one balance equation
per port-week) for the course instance and its
scenarios and on seeded small instances, sharing
no code with this solver's flow algorithm.
"""

import heapq

_MAX_PORTS = 8
_MAX_WEEKS = 8
_MAX_BOXES = 1000
_INF = 10 ** 9


def _finite(v):
    return v == v and v not in (float("inf"),
                                 float("-inf"))


def _matrix(v, name):
    rows = [[float(x) for x in row] for row in v]
    if not rows or not rows[0]:
        raise ValueError("%s is a nonempty matrix"
                         % name)
    width = len(rows[0])
    for row in rows:
        if len(row) != width:
            raise ValueError("%s rows have one width"
                             % name)
        for x in row:
            if not _finite(x):
                raise ValueError("%s is finite" % name)
    return rows


def _validate(supply, demand, cost, cap, params):
    supply = _matrix(supply, "supply")
    demand = _matrix(demand, "demand")
    cost = _matrix(cost, "cost")
    cap = _matrix(cap, "cap")
    params = [float(v) for v in params]
    ports = len(supply)
    weeks = len(supply[0])
    if len(demand) != ports \
            or len(demand[0]) != weeks:
        raise ValueError(
            "demand matches supply port by week")
    if ports > _MAX_PORTS:
        raise ValueError(
            "exact empty repositioning is capped at "
            "%d ports" % _MAX_PORTS)
    if weeks > _MAX_WEEKS:
        raise ValueError(
            "exact empty repositioning is capped at "
            "%d weeks" % _MAX_WEEKS)
    if len(cost) != ports or len(cost[0]) != ports:
        raise ValueError("cost is ports by ports")
    if len(cap) != ports or len(cap[0]) != ports:
        raise ValueError("cap is ports by ports")
    for name, mat in (("supply", supply),
                      ("demand", demand)):
        for row in mat:
            for x in row:
                if x != int(x) or x < 0:
                    raise ValueError(
                        "%s counts whole containers"
                        % name)
    boxes = sum(sum(r) for r in supply) \
        + sum(sum(r) for r in demand)
    if boxes > _MAX_BOXES:
        raise ValueError(
            "exact empty repositioning is capped at "
            "%d supplied plus demanded boxes"
            % _MAX_BOXES)
    for row in cost:
        for x in row:
            if x < 0:
                raise ValueError(
                    "lane costs are nonnegative")
    for row in cap:
        for x in row:
            if x != int(x) or x < 0:
                raise ValueError(
                    "lane caps count whole slots")
    if len(params) != 4:
        raise ValueError(
            "params is [lease hold salvage dispose]")
    for x in params:
        if not _finite(x) or x < 0:
            raise ValueError(
                "params are finite and nonnegative")
    if params[2] > params[0]:
        raise ValueError(
            "salvage does not exceed lease, else "
            "leasing to salvage would print money")
    return supply, demand, cost, cap, params


def solve_emptyrepo(supply, demand, cost, cap,
                    params):
    """Exact minimum-cost empty repositioning plan.

    Returns dict: cost (total), leased (boxes),
    moved (boxes sailed empty), leftover (boxes at
    horizon end), disposed, lease (P-by-T matrix),
    moves (P-by-P matrix aggregated over weeks),
    move_detail (list of (from, to, week, boxes)
    with 0-based ports and week of sailing),
    endinv (boxes per port at horizon end).
    Raises ValueError on bad input."""
    supply, demand, cost, cap, params = _validate(
        supply, demand, cost, cap, params)
    ports = len(supply)
    weeks = len(supply[0])
    lease_c, hold_c, salvage_c, dispose_c = params
    # Nodes: port-week p*weeks+t, then R (the
    # outside: lease source, dispose and terminal
    # sink), then super source and super sink for
    # the node-imbalance reduction.  A port-week
    # with supply above demand must send the
    # surplus out net; a deficit port-week must
    # receive net, by lane, carry or lease.
    r_node = ports * weeks
    ss = r_node + 1
    tt = r_node + 2
    n_nodes = tt + 1

    def node(p, t):
        return p * weeks + t

    arcs = []          # [u, v, cap, weight, tag, flow, rev]
    adj = [[] for _ in range(n_nodes)]

    def add(u, v, c, w, tag):
        arcs.append([u, v, c, w, tag, 0, len(arcs) + 1])
        adj[u].append(len(arcs) - 1)
        arcs.append([v, u, 0, -w, ("rev", tag), 0,
                     len(arcs) - 1])
        adj[v].append(len(arcs) - 1)

    for p in range(ports):
        for t in range(weeks):
            add(r_node, node(p, t), int(demand[p][t]),
                lease_c, ("lease", p, t))
            add(node(p, t), r_node, _INF, dispose_c,
                ("dispose", p, t))
            if t + 1 < weeks:
                add(node(p, t), node(p, t + 1), _INF,
                    hold_c, ("carry", p, t))
                for q in range(ports):
                    if q != p and cap[p][q] > 0:
                        add(node(p, t), node(q, t + 1),
                            int(cap[p][q]), cost[p][q],
                            ("move", p, q, t))
            else:
                add(node(p, t), r_node, _INF,
                    -salvage_c, ("terminal", p, t))
    imbalance = [0] * n_nodes
    for p in range(ports):
        for t in range(weeks):
            imbalance[node(p, t)] = int(supply[p][t]) \
                - int(demand[p][t])
    imbalance[r_node] = -sum(imbalance[:r_node])
    total = 0
    for v in range(n_nodes):
        if imbalance[v] > 0:
            add(ss, v, imbalance[v], 0, ("ss", v))
            total += imbalance[v]
        elif imbalance[v] < 0:
            add(v, tt, -imbalance[v], 0, ("tt", v))
    # Initial potentials by Bellman-Ford: the
    # terminal arc weight is negative (salvage).
    pot = [0.0] * n_nodes
    for _ in range(n_nodes):
        changed = False
        for u, v, c, w, _tag, f, _rev in arcs:
            if c - f > 0 and pot[u] + w < pot[v]:
                pot[v] = pot[u] + w
                changed = True
        if not changed:
            break
    flow = 0
    total_cost = 0.0
    while flow < total:
        dist = [float("inf")] * n_nodes
        prev = [-1] * n_nodes
        dist[ss] = 0.0
        pq = [(0.0, ss)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for ai in adj[u]:
                a = arcs[ai]
                if a[2] - a[5] > 0:
                    nd = d + a[3] + pot[u] - pot[a[1]]
                    if nd < dist[a[1]]:
                        dist[a[1]] = nd
                        prev[a[1]] = ai
                        heapq.heappush(pq, (nd, a[1]))
        if prev[tt] < 0:
            raise ValueError(
                "no feasible repositioning plan")
        for v in range(n_nodes):
            if dist[v] < float("inf"):
                pot[v] += dist[v]
        aug = total - flow
        v = tt
        while v != ss:
            a = arcs[prev[v]]
            aug = min(aug, a[2] - a[5])
            v = a[0]
        v = tt
        while v != ss:
            a = arcs[prev[v]]
            a[5] += aug
            arcs[a[6]][5] -= aug
            total_cost += aug * a[3]
            v = a[0]
        flow += aug
    lease = [[0] * weeks for _ in range(ports)]
    moves = [[0] * ports for _ in range(ports)]
    detail = []
    endinv = [0] * ports
    disposed = 0
    dispose_detail = []
    for _u, _v, _c, _w, tag, f, _rev in arcs:
        if f <= 0:
            continue
        if tag[0] == "lease":
            lease[tag[1]][tag[2]] = f
        elif tag[0] == "move":
            moves[tag[1]][tag[2]] += f
            detail.append((tag[1], tag[2], tag[3], f))
        elif tag[0] == "terminal":
            endinv[tag[1]] = f
        elif tag[0] == "dispose":
            disposed += f
            dispose_detail.append((tag[1], tag[2], f))
    detail.sort()
    return {
        "cost": total_cost,
        "leased": sum(sum(r) for r in lease),
        "moved": sum(sum(r) for r in moves),
        "leftover": sum(endinv),
        "disposed": disposed,
        "dispose_detail": sorted(dispose_detail),
        "lease": lease,
        "moves": moves,
        "move_detail": detail,
        "endinv": endinv,
        "ports": ports,
        "weeks": weeks,
    }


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
            err("emptyrepo: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def as_vector(v, name):
        rows = as_matrix(v, name)
        if len(rows) == 1:
            return rows[0]
        if all(len(row) == 1 for row in rows):
            return [row[0] for row in rows]
        err("emptyrepo: %s بردار است" % name)

    def emptyrepo_fn(it, a):
        if len(a) != 5:
            err("emptyrepo پنج ورودی می‌خواهد: "
                "[cost, leased, moved, leftover, "
                "lease, moves] = emptyrepo(supply, "
                "demand, laneCost, laneCap, params)")
        supply = as_matrix(a[0], "supply")
        demand = as_matrix(a[1], "demand")
        lane_cost = as_matrix(a[2], "laneCost")
        lane_cap = as_matrix(a[3], "laneCap")
        params = as_vector(a[4], "params")
        try:
            r = solve_emptyrepo(supply, demand,
                                lane_cost, lane_cap,
                                params)
        except ValueError as exc:
            err("emptyrepo: %s" % exc)
        return multi_out(it, [
            np.array([[float(r["cost"])]]),
            np.array([[float(r["leased"])]]),
            np.array([[float(r["moved"])]]),
            np.array([[float(r["leftover"])]]),
            np.array(r["lease"], dtype=float),
            np.array(r["moves"], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "emptyrepo": (emptyrepo_fn,
                      "[cost, leased, moved, leftover, "
                      "lease, moves] = "
                      "emptyrepo(supply, demand, "
                      "laneCost, laneCap, params)\n"
                      "بازموقعیت‌دهی دقیق کانتینر "
                      "خالی (empty container "
                      "repositioning): واردات کانتینر "
                      "خالی را جایی می‌گذارد که خواسته "
                      "نیست و صادرات جایی کانتینر "
                      "می‌خواهد که خالی نمی‌رسد؛ کدام "
                      "خالی‌ها در کدام هفته به کدام "
                      "بندر بروند، کدام در محوطه "
                      "بمانند و کجا اجاره از جابه‌جایی "
                      "ارزان‌تر است؟ supply و demand "
                      "ماتریس بندر در هفتهٔ شمار "
                      "کانتینر درست‌اند، laneCost و "
                      "laneCap ماتریس بندر در بندرِ "
                      "بهای هر کانتینر و جای کشتی در "
                      "هفته در هر مسیرند (قطر نادیده) "
                      "و params بردار [lease hold "
                      "salvage dispose] است: اجارهٔ "
                      "یک کانتینر برای تقاضای یک "
                      "هفته، نگهداری یک کانتینر یک "
                      "هفته در محوطه، اعتبار کانتینر "
                      "مانده در پایان افق و بهای "
                      "واگذاری کانتینر مازاد. کانتینر "
                      "فرستاده‌شده در هفتهٔ t در "
                      "هفتهٔ t+1 می‌رسد و تقاضا باید "
                      "برآورده شود. cost هزینهٔ کل، "
                      "leased و moved و leftover شمار "
                      "اجاره‌شده و جابه‌جاشده و مانده، "
                      "lease ماتریس اجارهٔ بندر در "
                      "هفته و moves ماتریس جابه‌جایی "
                      "تجمیعی بندر در بندر است. درس "
                      "تعریف‌کننده: پیش‌موقعیت‌دهی زیر "
                      "مسیر ارزانِ سقف‌دار — مسیر "
                      "برگشتی ارزان به بندر اوج هر "
                      "هفته فقط چند کانتینر می‌برد، پس "
                      "بهینه آن را از هفتهٔ نخست پر "
                      "می‌فرستد و کانتینر را هفته‌ها "
                      "پیش از اوج در بندر اوج نگه "
                      "می‌دارد، حال آن‌که برنامه‌ریزِ "
                      "فقط هفتهٔ بعد اوج را وقتی "
                      "می‌بیند که مسیر ارزان پر شده و "
                      "بهای مسیر گران را می‌پردازد. حل "
                      "دقیق جریان کمینه‌هزینه بر "
                      "شبکهٔ زمانی بندر-هفته است، تا "
                      "۸ بندر و ۸ هفته و ۱۰۰۰ کانتینر "
                      "عرضه و تقاضا، و ورودی نادرست "
                      "خطای نام‌دار می‌دهد، نه تقریب "
                      "خاموش.\n"
                      "مثال: [cost, leased] = "
                      "emptyrepo([10 0; 0 0], "
                      "[2 2; 0 6], [0 40; 90 0], "
                      "[0 5; 5 0], [300 15 20 60]);",
                      (6, 6), cat),
    }
