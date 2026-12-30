"""Step 1149 (IE depth): berthalloc -- discrete berth
allocation at a container terminal: which vessel takes
which berth, and in what order, when berths differ in
crane speed and every vessel pays for every hour it
spends in port.

The course set holds berth capacity as a queueing
question (berthcap: how many berths a traffic level
needs) but never the allocation question inside a
terminal that already has its berths.  Vessels arrive
over the planning horizon, each berth handles a vessel
in its own time (crane count, draft, gear), and a
vessel's delay cost runs from arrival to departure.
The terminal rules -- first come first served onto the
berth that finishes it earliest, and priority by
weight-over-handling (WSPT) onto the earliest-finishing
berth -- both sound like seamanship.  Both are myopic
in the same way: they commit the fast berth to whoever
is in front of them, so an early light vessel occupies
the deep berth while a heavy vessel arriving an hour
later queues behind it or crawls on the slow berth.
The defining lesson is that a berth plan is a
reservation decision, not a dispatch decision: the
optimum deliberately sends the first vessel of the day
to the slowest berth and keeps the fast berth's early
hours for the heavy vessels that have not arrived yet.

Model: n vessels, each row [arrival weight] (arrival
hour, delay cost per hour in port), and an n-by-m
handling matrix whose (i, j) entry is the hours berth
j needs for vessel i.  A vessel starts no earlier than
its arrival and no earlier than its berth frees, runs
without preemption, and pays weight * (finish -
arrival).  Tides, crane interference between adjacent
berths and yard capacity are outside the model because
they do not rank berth assignments in the discrete
berth allocation problem.  Malformed input is a named
error, never a silent approximation.

Method: exact subset dynamic programming.  For each
berth, every vessel subset keeps its Pareto frontier of
(finish time, cost) over all sequences -- with release
dates the finish time of a subset depends on its order,
so one number per subset would be wrong -- and a
second DP partitions the vessel set across berths.
Capped at 12 vessels and 5 berths, far beyond the
course instance.  The guard test certifies the optimum
independently: a time-indexed MILP (SciPy/HiGHS)
for the course instance and its scenarios, and
exhaustive assignment-and-permutation enumeration on
seeded small instances, neither sharing this solver's
subset DP.
"""

_MAX_VESSELS = 12
_MAX_BERTHS = 5
_EPS = 1e-9


def _validate(vessels, handling):
    vessels = [[float(v) for v in row] for row in vessels]
    handling = [[float(v) for v in row]
                for row in handling]
    if len(vessels) < 1:
        raise ValueError("need at least one vessel")
    if len(vessels) > _MAX_VESSELS:
        raise ValueError(
            "exact berth allocation is capped at %d "
            "vessels" % _MAX_VESSELS)
    for row in vessels:
        if len(row) != 2:
            raise ValueError(
                "vessel rows are [arrival weight]")
        for v in row:
            if v != v or v in (float("inf"),
                               float("-inf")):
                raise ValueError("vessels are finite")
        if row[0] < 0:
            raise ValueError("arrival is nonnegative")
        if row[1] <= 0:
            raise ValueError("weight is positive")
    if len(handling) != len(vessels):
        raise ValueError(
            "handling has one row per vessel")
    berths = len(handling[0]) if handling else 0
    if berths < 1:
        raise ValueError("need at least one berth")
    if berths > _MAX_BERTHS:
        raise ValueError(
            "exact berth allocation is capped at %d "
            "berths" % _MAX_BERTHS)
    for row in handling:
        if len(row) != berths:
            raise ValueError(
                "handling rows share one berth count")
        for v in row:
            if v != v or v in (float("inf"),
                               float("-inf")):
                raise ValueError("handling is finite")
            if v <= 0:
                raise ValueError(
                    "handling times are positive")
    return vessels, handling


def _berth_best(vessels, handling, j):
    """For berth j, best[mask] = (cost, sequence) of the
    cheapest sequence serving exactly mask, from the
    Pareto frontier of (finish, cost, sequence)."""
    n = len(vessels)
    # frontier[mask]: list of (finish, cost, seq tuple),
    # finish ascending, cost strictly descending.
    frontier = [[] for _ in range(1 << n)]
    frontier[0] = [(0.0, 0.0, ())]
    for mask in range(1 << n):
        for finish, cost, seq in frontier[mask]:
            for i in range(n):
                if mask & (1 << i):
                    continue
                start = max(finish, vessels[i][0])
                fin = start + handling[i][j]
                add = vessels[i][1] * (fin - vessels[i][0])
                cand = (fin, cost + add, seq + (i,))
                _frontier_add(frontier[mask | (1 << i)],
                              cand)
    best = []
    for mask in range(1 << n):
        # Cheapest frontier point; ties to the earlier
        # finish, then the lexicographically smaller
        # sequence, so the answer is deterministic.
        best.append(min(frontier[mask],
                        key=lambda p: (round(p[1], 9),
                                       p[0], p[2])))
    return [(cost, seq) for _fin, cost, seq in best]


def _frontier_add(front, cand):
    for fin, cost, _seq in front:
        if fin <= cand[0] + _EPS \
                and cost <= cand[1] + _EPS:
            return  # dominated
    front[:] = [p for p in front
                if not (cand[0] <= p[0] + _EPS
                        and cand[1] <= p[1] + _EPS)]
    front.append(cand)
    front.sort(key=lambda p: (p[0], p[1]))


def solve_berthalloc(vessels, handling):
    """Exact discrete berth allocation.

    Returns dict: assign (1-based berth per vessel),
    cost (total weighted time in port), start, finish,
    seq (vessel order per berth, 1-based), vessels,
    berths, makespan.  Raises ValueError on bad input."""
    vessels, handling = _validate(vessels, handling)
    n = len(vessels)
    m = len(handling[0])
    per_berth = [_berth_best(vessels, handling, j)
                 for j in range(m)]
    full = (1 << n) - 1
    # dp[mask] = (cost, assign tuple so far with -1 for
    # unassigned, per-berth sequences tuple)
    dp = {0: (0.0, tuple([-1] * n), ())}
    for j in range(m):
        nd = {}
        for mask, (cost, assign, seqs) in dp.items():
            rest = full & ~mask
            sub = rest
            while True:
                bcost, bseq = per_berth[j][sub]
                nassign = list(assign)
                for i in bseq:
                    nassign[i] = j
                cand = (cost + bcost, tuple(nassign),
                        seqs + (bseq,))
                key = mask | sub
                cur = nd.get(key)
                if cur is None or _better(cand, cur):
                    nd[key] = cand
                if sub == 0:
                    break
                sub = (sub - 1) & rest
        dp = nd
    cost, assign, seqs = dp[full]
    start = [0.0] * n
    finish = [0.0] * n
    for j, seq in enumerate(seqs):
        t = 0.0
        for i in seq:
            start[i] = max(t, vessels[i][0])
            finish[i] = start[i] + handling[i][j]
            t = finish[i]
    return {"assign": [j + 1 for j in assign],
            "cost": cost,
            "start": start,
            "finish": finish,
            "seq": [[i + 1 for i in seq] for seq in seqs],
            "vessels": n,
            "berths": m,
            "makespan": max(finish) if finish else 0.0}


def _better(cand, cur):
    if cand[0] < cur[0] - _EPS:
        return True
    if cand[0] > cur[0] + _EPS:
        return False
    return (cand[1], cand[2]) < (cur[1], cur[2])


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
            err("berthalloc: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def berthalloc_fn(it, a):
        if len(a) != 2:
            err("berthalloc دو ورودی می‌خواهد: "
                "[assign, cost, sched] = "
                "berthalloc(vessels, handling)")
        vessels = as_matrix(a[0], "vessels")
        handling = as_matrix(a[1], "handling")
        try:
            r = solve_berthalloc(vessels, handling)
        except ValueError as exc:
            err("berthalloc: %s" % exc)
        sched = [[float(i + 1), float(r["assign"][i]),
                  float(r["start"][i]),
                  float(r["finish"][i])]
                 for i in range(r["vessels"])]
        return multi_out(it, [
            np.array([r["assign"]], dtype=float),
            np.array([[float(r["cost"])]]),
            np.array(sched, dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "berthalloc": (berthalloc_fn,
                       "[assign, cost, sched] = "
                       "berthalloc(vessels, handling)\n"
                       "تخصیص دقیق اسکلهٔ گسسته "
                       "(discrete berth allocation): "
                       "کشتی‌ها در افق برنامه‌ریزی "
                       "می‌رسند، هر اسکله هر کشتی را در "
                       "زمان خودش تخلیه می‌کند و هزینهٔ "
                       "تأخیر هر کشتی از رسیدن تا خروج "
                       "می‌دود؛ کدام کشتی کدام اسکله و با "
                       "چه ترتیبی؟ vessels ماتریسی است که "
                       "هر سطرش [arrival weight] است و "
                       "handling ماتریس n در m زمان "
                       "تخلیهٔ هر کشتی در هر اسکله. assign "
                       "اسکلهٔ هر کشتی، cost هزینهٔ وزنی "
                       "کل ماندن در بندر و sched سطرهای "
                       "[vessel berth start finish] است. "
                       "درس تعریف‌کننده این است که برنامهٔ "
                       "اسکله تصمیم رزرو است نه اعزام: "
                       "بهینه نخستین کشتی روز را آگاهانه "
                       "به کندترین اسکله می‌فرستد تا ساعت‌های "
                       "نخست اسکلهٔ سریع برای کشتی‌های "
                       "سنگینی بماند که هنوز نرسیده‌اند، حال "
                       "آن‌که قاعدهٔ نخست‌رسیده و اولویت "
                       "وزن‌برزمان اسکلهٔ سریع را به کشتی "
                       "روبرویشان می‌سپارند. حل دقیق با "
                       "برنامه‌ریزی پویای زیرمجموعه‌ای است، "
                       "تا ۱۲ کشتی و ۵ اسکله، و ورودی "
                       "نادرست خطای نام‌دار می‌دهد، نه "
                       "تقریب خاموش.\n"
                       "مثال: [assign, cost] = "
                       "berthalloc([0 1; 0 10], "
                       "[5 9; 5 6]);",
                       (2, 3), cat),
    }
