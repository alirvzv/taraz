"""Step 1107 (IE depth): blockreloc -- the container
block relocation problem (which stack a blocking box is
parked on while the box under it is retrieved) solved
exactly by A* search.

The course set holds berth allocation, cross-docking
and warehouse picking, but no yard-stacking workflow.
Its defining lesson is that where a blocking container
is parked today decides how many times the crane lifts
it again tomorrow: the nearest stack with room is not
a plan, because a box parked on top of an earlier
appointment must be lifted again when that appointment
arrives.  Block relocation is the classic yard model
(Kim & Hong 2006; Caserta, Schwarze & Voss 2012):
containers are retrieved in a fixed order, a container
can be retrieved only from the top of its stack, and
every container above the target must first be
relocated to another stack that is not full.

Model: stacks are lists of container labels, bottom to
top; labels are retrieval priorities, retrieved in
ascending order.  cap is the height limit of every
stack.  A reshuffle is one relocation of a blocking
container; retrievals are not counted.  Minimise the
number of reshuffles.  A yard with no empty slot and a
blocked target has no feasible plan and is a named
error, as is any malformed input.

Method: A* over yard states.  The admissible heuristic
counts the containers that have a smaller label below
them in their own stack: each such container must be
relocated at least once before that smaller container
can be retrieved, and distinct containers need
distinct relocations, so the count never overstates
the reshuffles still to come.  The same count on the
initial yard is returned as a lower bound; it does not
always certify (the step-1107 yard has bound 8 against
an optimum of 9), so optimality rests on the search,
and on the independent witness in the guard test,
which re-derives every printed optimum by plain
uninformed enumeration with no heuristic at all.
"""

_MAX_STATES = 1000000


def _lower_bound(stacks):
    return sum(1 for s in stacks for i, c in enumerate(s)
               if any(x < c for x in s[:i]))


def _validate(stacks, cap):
    stacks = [list(s) for s in stacks]
    if not stacks:
        raise ValueError("yard must have at least one stack")
    if cap < 1 or cap != round(cap):
        raise ValueError("cap is a positive integer")
    cap = int(cap)
    labels = []
    for s in stacks:
        if len(s) > cap:
            raise ValueError(
                "a stack is taller than cap")
        for c in s:
            if c < 1 or c != round(c):
                raise ValueError(
                    "container labels are positive integers")
            labels.append(int(c))
    if not labels:
        raise ValueError("yard must hold a container")
    if len(set(labels)) != len(labels):
        raise ValueError("container labels are distinct")
    return [[int(c) for c in s] for s in stacks], cap


def solve_blockreloc(stacks, cap):
    """Exact block relocation.

    Returns dict: moves (list of (container, from, to),
    0-based stacks, to = -1 for a retrieval), total
    (reshuffles), bound (initial lower bound),
    containers, stacks, expanded (A* states expanded).
    Raises ValueError on bad input, on a yard with no
    feasible retrieval plan, or past the state limit."""
    from heapq import heappop, heappush

    stacks, cap = _validate(stacks, cap)
    start = tuple(tuple(s) for s in stacks)
    bound = _lower_bound(start)
    dist = {start: 0}
    parent = {start: None}
    move = {}
    counter = 0
    pq = [(bound, 0, counter, start)]
    expanded = 0
    while pq:
        _f, negd, _k, st = heappop(pq)
        d = -negd
        if d != dist.get(st):
            continue
        expanded += 1
        if expanded > _MAX_STATES:
            raise ValueError(
                "block relocation search exceeds %d states"
                % _MAX_STATES)
        remaining = [c for s in st for c in s]
        if not remaining:
            seq = []
            cur = st
            while parent[cur] is not None:
                seq.append(move[cur])
                cur = parent[cur]
            seq.reverse()
            return {"moves": seq, "total": d,
                    "bound": bound,
                    "containers": sum(len(s) for s in stacks),
                    "stacks": len(stacks),
                    "expanded": expanded}
        target = min(remaining)
        src = next(i for i, s in enumerate(st)
                   if target in s)
        if st[src][-1] == target:
            ns = list(st)
            ns[src] = st[src][:-1]
            ns = tuple(ns)
            if ns not in dist or d < dist[ns]:
                dist[ns] = d
                parent[ns] = st
                move[ns] = (target, src, -1)
                counter += 1
                heappush(pq, (d + _lower_bound(ns), -d,
                              counter, ns))
        else:
            blocker = st[src][-1]
            for dst in range(len(st)):
                if dst == src or len(st[dst]) >= cap:
                    continue
                ns = [list(s) for s in st]
                ns[src].pop()
                ns[dst].append(blocker)
                ns = tuple(tuple(s) for s in ns)
                if ns not in dist or d + 1 < dist[ns]:
                    dist[ns] = d + 1
                    parent[ns] = st
                    move[ns] = (blocker, src, dst)
                    counter += 1
                    heappush(pq, (d + 1 + _lower_bound(ns),
                                  -(d + 1), counter, ns))
    raise ValueError(
        "no feasible retrieval plan: a blocked target "
        "has no stack with room")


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
            err("blockreloc: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def blockreloc_fn(it, a):
        if len(a) != 2:
            err("blockreloc دو ورودی می‌خواهد: "
                "[moves, total, bound, info] = "
                "blockreloc(yard, cap)")
        yard = as_matrix(a[0], "yard")
        capvals = [x for row in as_matrix(a[1], "cap")
                   for x in row]
        if len(capvals) != 1:
            err("blockreloc: cap اسکالر است")
        rows = len(yard)
        cols = len(yard[0]) if rows else 0
        stacks = []
        for j in range(cols):
            col = [yard[i][j] for i in range(rows)]
            stack = []
            seen_zero = False
            for x in col:
                if x == 0:
                    seen_zero = True
                elif seen_zero:
                    err("blockreloc: در هر ستون صفرها "
                        "فقط بالای کانتینرها می‌آیند")
                else:
                    stack.append(x)
            stacks.append(stack)
        try:
            r = solve_blockreloc(stacks, capvals[0])
        except ValueError as exc:
            err("blockreloc: %s" % exc)
        moves = [[float(c), float(f + 1),
                  float(t + 1) if t >= 0 else 0.0]
                 for c, f, t in r["moves"]]
        info = [float(r["containers"]), float(r["stacks"]),
                float(len(r["moves"])),
                float(r["expanded"])]
        return multi_out(it, [
            np.array(moves, dtype=float),
            np.array([[float(r["total"])]]),
            np.array([[float(r["bound"])]]),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "blockreloc": (blockreloc_fn,
                       "[moves, total, bound, info] = "
                       "blockreloc(yard, cap)\n"
                       "جابه‌جایی دقیق بلوکی کانتینر در "
                       "محوطه: هر ستون yard یک پشته است و "
                       "سطر نخست کف پشته و صفر جای خالی "
                       "بالای آن است؛ برچسب هر کانتینر "
                       "نوبت برداشتش است و برداشت به ترتیب "
                       "صعودی برچسب انجام می‌شود. کانتینر "
                       "فقط از سر پشته برداشته می‌شود و هر "
                       "کانتینر روی هدف باید نخست به پشتهٔ "
                       "دیگری برود که پر نیست؛ cap سقف "
                       "ارتفاع هر پشته است. شمار جابه‌جایی‌های "
                       "اضافی (reshuffle) کمینه می‌شود؛ هر "
                       "سطر moves به صورت [container from "
                       "to] است و to صفر یعنی برداشت، "
                       "bound کران پایین و info = "
                       "[containers stacks moves expanded] "
                       "است. محوطهٔ بی‌جای خالی و ورودی "
                       "نادرست خطای نام‌دار می‌دهد، نه تقریب "
                       "خاموش.\n"
                       "مثال: [mv, tot] = blockreloc("
                       "[1 3; 2 0], 2);",
                       (2, 4), cat),
    }
