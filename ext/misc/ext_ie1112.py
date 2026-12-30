"""Step 1112 (IE depth): pitclosure -- the open-pit
ultimate pit limit as a maximum closure of a directed
graph, solved exactly by a minimum s-t cut.

The course set holds berth, gate and fleet assignment
and container block relocation, but no mining workflow.
Its defining lesson is that a block's value is not its
own: an ore block can be mined only after every block
above it is stripped, so the decision is never "is this
block profitable" but "is this block profitable together
with everything it drags along -- and with everything
that shares the waste it drags along".  Two ore blocks
under one waste block can each look like a loss alone
and be a gain together, and one rich block under thick
waste can look like the prize of the pit and be a loss
once its stripping is charged.  The ultimate pit limit
is the classic maximum-closure model (Lerchs &
Grossmann 1965; Picard 1976): each block carries a net
value (revenue minus mining and processing cost,
negative for waste), precedence arcs say "to mine me,
mine my predecessors first", and the pit is the
precedence-closed set of blocks of maximum total value.

Model: values[i] is the net value of block i (any sign,
finite); prec holds (block, predecessor) pairs, 0-based
here.  A set is feasible (closed) when every selected
block's predecessors are selected too.  Maximise the
sum of selected values; the empty pit (value 0) is
always feasible, so the optimum is never negative.
Malformed input is a named error, never a silent
approximation.

Method: Picard's reduction to a minimum s-t cut.
Source arcs carry the positive values, sink arcs the
absolute negative values, and every precedence arc has
infinite capacity, so a finite cut never separates a
block from a predecessor: the source side of a minimum
cut is a maximum closure, and its value is the sum of
positive values minus the cut capacity.  Max flow is
Dinic's algorithm.  Optimality rests on the max-flow
min-cut theorem, and on the independent witness in the
guard test, which re-derives every printed optimum by
brute-force enumeration of all subsets -- no flow, no
cut, no shared method.
"""


def _validate(values, prec):
    values = [float(v) for v in values]
    if not values:
        raise ValueError("pit must have at least one block")
    for v in values:
        if v != v or v in (float("inf"), float("-inf")):
            raise ValueError("block values are finite")
    n = len(values)
    pairs = []
    seen = set()
    for pair in prec:
        a, b = pair
        if a != round(a) or b != round(b):
            raise ValueError(
                "precedence indices are integers")
        a, b = int(a), int(b)
        if not (0 <= a < n and 0 <= b < n):
            raise ValueError(
                "precedence index out of range")
        if a == b:
            raise ValueError(
                "a block is not its own predecessor")
        if (a, b) not in seen:
            seen.add((a, b))
            pairs.append((a, b))
    return values, pairs


def _dinic(n_nodes, arcs, source, sink):
    """Max flow by Dinic; returns (flow, reachable set
    from source in the residual graph)."""
    graph = [[] for _ in range(n_nodes)]

    def add(u, v, cap):
        graph[u].append([v, cap, len(graph[v])])
        graph[v].append([u, 0.0, len(graph[u]) - 1])

    for u, v, cap in arcs:
        add(u, v, cap)
    flow = 0.0
    eps = 1e-9
    while True:
        level = [-1] * n_nodes
        level[source] = 0
        queue = [source]
        for u in queue:
            for v, cap, _rev in graph[u]:
                if cap > eps and level[v] < 0:
                    level[v] = level[u] + 1
                    queue.append(v)
        if level[sink] < 0:
            break
        it = [0] * n_nodes

        def dfs(u, f):
            if u == sink:
                return f
            while it[u] < len(graph[u]):
                edge = graph[u][it[u]]
                v, cap, rev = edge
                if cap > eps and level[v] == level[u] + 1:
                    pushed = dfs(v, min(f, cap))
                    if pushed > eps:
                        edge[1] -= pushed
                        graph[v][rev][1] += pushed
                        return pushed
                it[u] += 1
            return 0.0

        while True:
            pushed = dfs(source, float("inf"))
            if pushed <= eps:
                break
            flow += pushed
    reachable = [False] * n_nodes
    stack = [source]
    reachable[source] = True
    while stack:
        u = stack.pop()
        for v, cap, _rev in graph[u]:
            if cap > eps and not reachable[v]:
                reachable[v] = True
                stack.append(v)
    return flow, reachable


def solve_pitclosure(values, prec):
    """Exact maximum closure (ultimate pit limit).

    Returns dict: sel (list of bool, one per block),
    total (optimum value), cut (minimum cut capacity =
    sum of positive values - total), posbound (sum of
    positive values, the naive ceiling), blocks, mined,
    arcs (precedence pairs kept).  Raises ValueError on
    bad input."""
    values, pairs = _validate(values, prec)
    n = len(values)
    source, sink = n, n + 1
    posbound = sum(v for v in values if v > 0)
    inf = sum(abs(v) for v in values) + 1.0
    arcs = []
    for i, v in enumerate(values):
        if v > 0:
            arcs.append((source, i, v))
        elif v < 0:
            arcs.append((i, sink, -v))
    for a, b in pairs:
        arcs.append((a, b, inf))
    flow, reachable = _dinic(n + 2, arcs, source, sink)
    sel = [bool(reachable[i]) for i in range(n)]
    total = sum(v for v, s in zip(values, sel) if s)
    return {"sel": sel, "total": total, "cut": flow,
            "posbound": posbound, "blocks": n,
            "mined": sum(sel), "arcs": len(pairs)}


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
            err("pitclosure: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def pitclosure_fn(it, a):
        if len(a) != 2:
            err("pitclosure دو ورودی می‌خواهد: "
                "[sel, total, cut, info] = "
                "pitclosure(values, prec)")
        vals = [x for row in as_matrix(a[0], "values")
                for x in row]
        prec_rows = as_matrix(a[1], "prec")
        pairs = []
        if prec_rows and len(prec_rows[0]) == 2:
            pairs = [(row[0] - 1, row[1] - 1)
                     for row in prec_rows]
        elif prec_rows and len(prec_rows[0]) != 0:
            err("pitclosure: prec ماتریس N×2 است؛ هر سطر "
                "[block predecessor] با شمارهٔ یک‌مبنا")
        try:
            r = solve_pitclosure(vals, pairs)
        except ValueError as exc:
            err("pitclosure: %s" % exc)
        info = [float(r["blocks"]), float(r["mined"]),
                float(r["arcs"]), float(r["posbound"])]
        return multi_out(it, [
            np.array([[1.0 if s else 0.0
                       for s in r["sel"]]], dtype=float),
            np.array([[float(r["total"])]]),
            np.array([[float(r["cut"])]]),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "pitclosure": (pitclosure_fn,
                       "[sel, total, cut, info] = "
                       "pitclosure(values, prec)\n"
                       "حد نهایی معدن روباز به‌صورت بستار "
                       "بیشینهٔ گراف جهت‌دار: values ارزش "
                       "خالص هر بلوک است (درآمد منهای هزینهٔ "
                       "استخراج و فرآوری؛ باطله منفی) و هر سطر "
                       "prec به صورت [block predecessor] با "
                       "شمارهٔ یک‌مبنا می‌گوید برای استخراج "
                       "block نخست predecessor باید برداشته "
                       "شود. مجموعهٔ شدنی بسته است: هر بلوک "
                       "برگزیده همهٔ پیش‌نیازهایش را نیز دارد. "
                       "sel بردار صفر و یک بلوک‌های معدن، "
                       "total ارزش بهینهٔ گودال، cut ظرفیت "
                       "برش کمینه (مجموع ارزش‌های مثبت منهای "
                       "total) و info = [blocks mined arcs "
                       "posbound] است؛ گودال خالی همیشه شدنی "
                       "است پس بهینه هرگز منفی نیست. حل دقیق "
                       "با کاهش پیکار به برش کمینه است و ورودی "
                       "نادرست خطای نام‌دار می‌دهد، نه تقریب "
                       "خاموش.\n"
                       "مثال: [sel, tot] = pitclosure("
                       "[20 20 -30], [1 3; 2 3]);",
                       (2, 4), cat),
    }
