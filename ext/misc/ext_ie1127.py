"""Step 1127 (IE depth): tripchain -- transit vehicle
scheduling, the minimum fleet that can work a fixed
timetable, solved exactly as a minimum path cover.

The course set holds vehicle routing, fleet assignment
(which aircraft type flies each leg) and gate assignment,
but never the question every bus depot answers before
dawn: given the trips the timetable promises, how few
vehicles can work them all, and which trip follows
which on each vehicle?  The dispatcher rules of thumb
-- send the first free bus, send the nearest free bus --
both strand vehicles at the wrong terminal: a bus sent
on a trip it could reach is a bus missing from the trip
only it could reach, and the depot pays for a whole
extra vehicle and driver all morning to save a few
deadhead minutes.  The defining lesson is that fleet
size is a matching, not a dispatch order: every link
that chains one trip to the next deletes one vehicle,
so the minimum fleet is the trips minus the largest
set of feasible links, and deadhead is only the
tie-break among maximum link sets.

Model: n trips, each with a start minute, an end
minute, a start terminal and an end terminal (km
coordinates).  A vehicle finishing trip i may work
trip j next when it can deadhead from i's end terminal
to j's start terminal at the stated speed and still
keep the stated layover buffer before j starts.  Every
trip is worked exactly once, vehicles are identical,
and pull-out/pull-in from the depot is excluded: it is
the same for every chaining with the same fleet and
cannot rank them.  The objective is lexicographic --
fewest vehicles first, then least total deadhead
minutes -- because a vehicle and driver for the peak
cost orders of magnitude more than deadhead minutes.
Malformed input is a named error, never a silent
approximation.

Method: exact minimum path cover in the DAG of
feasible links, as a minimum-cost maximum-cardinality
bipartite matching (trips as predecessors against trips
as successors) by successive shortest augmenting paths
with potentials.  Each feasible link carries cost
deadhead - BIG, with BIG larger than every feasible
deadhead sum, so an augmentation is taken exactly
while it adds a link, and among maximum link sets the
cheapest deadhead wins.  Feasibility already forces
start times to increase along a link, so chains cannot
cycle.  Capped at 80 trips.  The guard test certifies
the optimum with an independent Hungarian assignment
on the dummy-augmented matrix and with brute-force
matching enumeration on seeded small instances,
neither sharing this solver's augmenting-path method.
"""
import heapq
import math

_MAX_N = 80


def _validate(trips, params):
    trips = [[float(v) for v in row] for row in trips]
    if len(trips) < 1:
        raise ValueError("need at least one trip")
    if len(trips) > _MAX_N:
        raise ValueError(
            "exact matching is capped at %d trips"
            % _MAX_N)
    for row in trips:
        if len(row) != 6:
            raise ValueError(
                "trips rows are [start end x1 y1 x2 y2]")
        for v in row:
            if v != v or v in (float("inf"),
                               float("-inf")):
                raise ValueError("trips are finite")
        if not row[0] < row[1]:
            raise ValueError(
                "each trip starts before it ends")
    params = [float(v) for v in params]
    if len(params) != 2:
        raise ValueError("params is [speed buffer]")
    speed, buffer = params
    for v in params:
        if v != v or v in (float("inf"),
                           float("-inf")):
            raise ValueError("params are finite")
    if speed <= 0:
        raise ValueError("speed is positive")
    if buffer < 0:
        raise ValueError("buffer is nonnegative")
    return trips, speed, buffer


def _deadhead(trips, speed):
    n = len(trips)
    return [[math.hypot(trips[i][4] - trips[j][2],
                        trips[i][5] - trips[j][3])
             / speed
             for j in range(n)]
            for i in range(n)]


def solve_tripchain(trips, params):
    """Exact minimum-fleet trip chaining.

    Returns dict: succ (1-based next trip per trip, 0
    when the vehicle stops), pred, chains (list of
    1-based trip lists), fleet, deadhead (minutes),
    links, trips.  Raises ValueError on bad input."""
    trips, speed, buffer = _validate(trips, params)
    n = len(trips)
    dh = _deadhead(trips, speed)
    feasible = [[i != j
                 and trips[i][1] + dh[i][j] + buffer
                 <= trips[j][0] + 1e-9
                 for j in range(n)]
                for i in range(n)]
    big = 1.0 + sum(dh[i][j] for i in range(n)
                    for j in range(n)
                    if feasible[i][j])
    # Nodes: 0 source, 1..n predecessors, n+1..2n
    # successors, 2n+1 sink.  Edge: [to, rev, cap, cost,
    # link_i, link_j]; link fields -1 off link edges.
    size = 2 * n + 2
    src, sink = 0, 2 * n + 1
    graph = [[] for _ in range(size)]

    def add_edge(u, v, cap, cost, li=-1, lj=-1):
        graph[u].append([v, len(graph[v]), cap, cost,
                         li, lj])
        graph[v].append([u, len(graph[u]) - 1, 0, -cost,
                         -1, -1])

    for i in range(n):
        add_edge(src, 1 + i, 1, 0.0)
        add_edge(1 + n + i, sink, 1, 0.0)
        for j in range(n):
            if feasible[i][j]:
                add_edge(1 + i, 1 + n + j, 1,
                         dh[i][j] - big, i, j)
    # Initial potentials make every reduced cost
    # nonnegative: link edges cost deadhead - BIG, so
    # successor nodes and the sink sit at -BIG.
    pot = [0.0] * size
    for j in range(n):
        pot[1 + n + j] = -big
    pot[sink] = -big
    inf = float("inf")
    while True:
        dist = [inf] * size
        prev = [None] * size
        dist[src] = 0.0
        pq = [(0.0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u] + 1e-12:
                continue
            for ei, e in enumerate(graph[u]):
                if e[2] <= 0:
                    continue
                nd = d + e[3] + pot[u] - pot[e[0]]
                if nd < dist[e[0]] - 1e-12:
                    dist[e[0]] = nd
                    prev[e[0]] = (u, ei)
                    heapq.heappush(pq, (nd, e[0]))
        if dist[sink] == inf:
            break
        real = dist[sink] + pot[sink] - pot[src]
        if real >= -1e-9:
            break
        for v in range(size):
            if dist[v] < inf:
                pot[v] += dist[v]
        v = sink
        while v != src:
            u, ei = prev[v]
            e = graph[u][ei]
            e[2] -= 1
            graph[v][e[1]][2] += 1
            v = u
    succ = [0] * n
    pred = [0] * n
    deadhead = 0.0
    links = 0
    for i in range(n):
        for e in graph[1 + i]:
            if e[4] == i and e[5] >= 0 and e[2] == 0:
                j = e[5]
                succ[i] = j + 1
                pred[j] = i + 1
                deadhead += dh[i][j]
                links += 1
    chains = []
    for i in range(n):
        if pred[i] == 0:
            chain = []
            k = i
            while True:
                chain.append(k + 1)
                if succ[k] == 0:
                    break
                k = succ[k] - 1
            chains.append(chain)
    return {"succ": succ,
            "pred": pred,
            "chains": chains,
            "fleet": len(chains),
            "deadhead": deadhead,
            "links": links,
            "trips": n}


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
            err("tripchain: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def tripchain_fn(it, a):
        if len(a) != 2:
            err("tripchain دو ورودی می‌خواهد: "
                "[succ, fleet, deadhead, info] = "
                "tripchain(trips, params)")
        trips = as_matrix(a[0], "trips")
        if any(len(row) != 6 for row in trips):
            err("tripchain: trips ماتریس n×6 است؛ هر سطر "
                "[start end x1 y1 x2 y2] یک سفر")
        params = [x for row in as_matrix(a[1], "params")
                  for x in row]
        try:
            r = solve_tripchain(trips, params)
        except ValueError as exc:
            err("tripchain: %s" % exc)
        info = [float(r["trips"]),
                float(r["links"]),
                float(r["fleet"])]
        return multi_out(it, [
            np.array([r["succ"]], dtype=float),
            np.array([[float(r["fleet"])]]),
            np.array([[float(r["deadhead"])]]),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "tripchain": (tripchain_fn,
                      "[succ, fleet, deadhead, info] = "
                      "tripchain(trips, params)\n"
                      "کمینهٔ ناوگان برای جدول زمانی ثابت "
                      "(زمان‌بندی خودروی حمل‌ونقل عمومی): "
                      "هر سفر دقیقاً یک بار رانده می‌شود و "
                      "خودرویی که سفر i را تمام کرده است "
                      "می‌تواند سفر j را براند هرگاه با "
                      "سرعت داده‌شده از پایانهٔ پایان i به "
                      "پایانهٔ آغاز j خالی برود و هنوز "
                      "حاشیهٔ توقف داده‌شده پیش از آغاز j "
                      "بماند. trips ماتریس n×6 است و هر سطر "
                      "[start end x1 y1 x2 y2] دقیقهٔ آغاز و "
                      "پایان و مختصات پایانهٔ آغاز و پایان "
                      "یک سفر است و params = [speed buffer] "
                      "سرعت خالی‌روی و حاشیهٔ توقف است. هدف "
                      "واژه‌نامه‌ای است: نخست کمترین شمار "
                      "خودرو و راننده، سپس کمترین دقیقهٔ "
                      "خالی‌روی؛ زیرا هر پیوند میان دو سفر "
                      "یک خودرو را حذف می‌کند و اندازهٔ "
                      "ناوگان، شمار سفرها منهای بزرگ‌ترین "
                      "مجموعهٔ پیوندهای شدنی است، نه حاصل "
                      "ترتیب اعزام. succ سفر بعدی هر سفر "
                      "است و صفر یعنی خودرو می‌ایستد، fleet "
                      "شمار خودرو، deadhead مجموع دقیقهٔ "
                      "خالی‌روی و info = [n links fleet] "
                      "است. حل دقیق با تطبیق کمینه‌هزینهٔ "
                      "بیشینه‌کاردینالیته بر گراف پیوندهای "
                      "شدنی است، تا ۸۰ سفر، و ورودی نادرست "
                      "خطای نام‌دار می‌دهد، نه تقریب خاموش.\n"
                      "مثال: [succ, fleet, dh] = "
                      "tripchain([0 30 0 0 6 0; "
                      "45 75 6 0 0 0], [0.5 5]);",
                      (4, 4), cat),
    }
