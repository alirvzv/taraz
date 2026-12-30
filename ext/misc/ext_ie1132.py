"""Step 1132 (IE depth): shipconsol -- shipment
consolidation / vehicle dispatching, the exact choice
of which orders ride together and when each truck
leaves, solved exactly as a set partition.

The course set holds vehicle routing, inventory
routing and trip chaining, but never the dock question
behind them: orders become ready through the day, each
takes pallets of truck space, a dispatch costs a fixed
sum and every pallet-hour an order waits costs holding
(or service-penalty) money -- which orders share a
truck, and when does each truck leave?  The dock rules
of thumb -- load first-in-first-out until the next
order does not fit, dispatch on a fixed clock, dispatch
when the oldest order has waited long enough -- all
treat the queue as the packing.  They strand capacity:
a 7-pallet order arriving after two 4-pallet orders
leaves both trucks part-empty, while the optimum holds
one 4 back to ride with the 7 and fills every truck.
The defining lesson is that consolidation is bin
packing over time, not a queue discipline: an order
skipped by one truck is not delayed by neglect, it is
the piece that fills a later truck exactly, and the
fixed dispatch cost is bought back with holding money
only where the exchange pays.

Model: n orders, each with a ready time (hours) and a
size (pallets, indivisible -- an order is never split
across trucks).  A truck carries at most the stated
capacity, costs the stated fixed dispatch sum, and
leaves when its last order is ready: leaving later
only adds holding, leaving earlier is impossible, so
dispatch time is the maximum ready time in the load.
Holding is charged per pallet-hour waited.  Every
order ships exactly once; routing after dispatch,
truck return and driver hours are outside the model
because they do not rank consolidations of the same
day's orders.  Malformed or infeasible input (an order
larger than the truck) is a named error, never a
silent approximation.

Method: exact set partition over order subsets by
memoised DP on the uncovered mask -- take the lowest
uncovered order, enumerate every capacity-feasible
load containing it (pruned by capacity during
generation), price each load from the model, recurse.
Ties break toward fewer trucks, then the
lexicographically smaller load, so the answer is
deterministic.  Capped at 16 orders, where the subset
space is 65536 masks.  The guard test and the fuzz
witness certify the optimum with an independent MILP
set partition (scipy/HiGHS branch-and-bound) and with
brute-force partition enumeration on seeded small
instances, neither sharing this solver's DP.
"""

_MAX_N = 16


def _validate(orders, params):
    orders = [[float(v) for v in row] for row in orders]
    if len(orders) < 1:
        raise ValueError("need at least one order")
    if len(orders) > _MAX_N:
        raise ValueError(
            "exact set partition is capped at %d orders"
            % _MAX_N)
    for row in orders:
        if len(row) != 2:
            raise ValueError(
                "orders rows are [ready size]")
        for v in row:
            if v != v or v in (float("inf"),
                               float("-inf")):
                raise ValueError("orders are finite")
        if row[0] < 0:
            raise ValueError("ready times are nonnegative")
        if row[1] <= 0:
            raise ValueError("order sizes are positive")
    params = [float(v) for v in params]
    if len(params) != 3:
        raise ValueError(
            "params is [capacity fixed holding]")
    capacity, fixed, holding = params
    for v in params:
        if v != v or v in (float("inf"),
                           float("-inf")):
            raise ValueError("params are finite")
    if capacity <= 0:
        raise ValueError("capacity is positive")
    if fixed < 0:
        raise ValueError("fixed cost is nonnegative")
    if holding < 0:
        raise ValueError("holding cost is nonnegative")
    for row in orders:
        if row[1] > capacity:
            raise ValueError(
                "an order larger than the truck "
                "cannot ship")
    return orders, capacity, fixed, holding


def solve_shipconsol(orders, params):
    """Exact shipment consolidation.

    Returns dict: assign (1-based truck per order,
    trucks numbered by dispatch time), batches (list of
    1-based order lists in dispatch order), dispatch
    (time per truck), loads (pallets per truck), cost,
    vehicles, holding (holding part of cost), orders.
    Raises ValueError on bad input."""
    orders, capacity, fixed, holding = _validate(
        orders, params)
    n = len(orders)
    ready = [r[0] for r in orders]
    size = [r[1] for r in orders]

    def batch_cost(idxs):
        t = max(ready[i] for i in idxs)
        hold = holding * sum(
            size[i] * (t - ready[i]) for i in idxs)
        return fixed + hold, t, hold

    memo = {0: (0.0, 0, ())}

    def dp(mask):
        # mask = orders still uncovered.  Returns
        # (cost, vehicles, batches as index tuples).
        if mask in memo:
            return memo[mask]
        first = (mask & -mask).bit_length() - 1
        rest = [i for i in range(n)
                if i != first and (mask >> i) & 1]
        best = [None]

        def gen(k, chosen, load):
            # Every feasible load containing `first`,
            # generated with capacity pruning.
            idxs = tuple(sorted(chosen))
            c, _t, _h = batch_cost(idxs)
            sub_mask = mask
            for i in idxs:
                sub_mask &= ~(1 << i)
            sub_cost, sub_veh, sub_batches = dp(sub_mask)
            cand = (c + sub_cost, 1 + sub_veh,
                    (idxs,) + sub_batches)
            cur = best[0]
            if (cur is None
                    or cand[0] < cur[0] - 1e-9
                    or (abs(cand[0] - cur[0]) <= 1e-9
                        and (cand[1], cand[2])
                        < (cur[1], cur[2]))):
                best[0] = cand
            for j in range(k, len(rest)):
                i = rest[j]
                if load + size[i] <= capacity + 1e-9:
                    chosen.append(i)
                    gen(j + 1, chosen, load + size[i])
                    chosen.pop()

        gen(0, [first], size[first])
        memo[mask] = best[0]
        return best[0]

    total, vehicles, batches_idx = dp((1 << n) - 1)
    # Number trucks by dispatch time, then smallest
    # order number, so output reads as a dock schedule.
    priced = []
    for idxs in batches_idx:
        c, t, hold = batch_cost(idxs)
        priced.append((t, idxs[0], idxs, c, hold))
    priced.sort()
    assign = [0] * n
    batches = []
    dispatch = []
    loads = []
    hold_total = 0.0
    for truck, (t, _first, idxs, _c, hold) in enumerate(
            priced, start=1):
        batches.append([i + 1 for i in idxs])
        dispatch.append(t)
        loads.append(sum(size[i] for i in idxs))
        hold_total += hold
        for i in idxs:
            assign[i] = truck
    return {"assign": assign,
            "batches": batches,
            "dispatch": dispatch,
            "loads": loads,
            "cost": total,
            "vehicles": vehicles,
            "holding": hold_total,
            "orders": n}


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
            err("shipconsol: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def shipconsol_fn(it, a):
        if len(a) != 2:
            err("shipconsol دو ورودی می‌خواهد: "
                "[assign, cost, vehicles, dispatch, "
                "info] = shipconsol(orders, params)")
        orders = as_matrix(a[0], "orders")
        if any(len(row) != 2 for row in orders):
            err("shipconsol: orders ماتریس n×2 است؛ "
                "هر سطر [ready size] یک سفارش")
        params = [x for row in as_matrix(a[1], "params")
                  for x in row]
        try:
            r = solve_shipconsol(orders, params)
        except ValueError as exc:
            err("shipconsol: %s" % exc)
        info = [float(r["orders"]),
                float(r["vehicles"]),
                float(r["holding"])]
        return multi_out(it, [
            np.array([r["assign"]], dtype=float),
            np.array([[float(r["cost"])]]),
            np.array([[float(r["vehicles"])]]),
            np.array([r["dispatch"]], dtype=float),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "shipconsol": (shipconsol_fn,
                       "[assign, cost, vehicles, "
                       "dispatch, info] = "
                       "shipconsol(orders, params)\n"
                       "تجمیع محموله و اعزام دقیق خودرو: "
                       "سفارش‌ها در طول روز آماده می‌شوند، "
                       "هر یک چند پالت جا می‌گیرد و "
                       "تقسیم‌ناپذیر است؛ هر کامیون حداکثر "
                       "ظرفیت داده‌شده را می‌برد، هزینهٔ "
                       "ثابت اعزام دارد و هنگام آماده‌شدن "
                       "آخرین سفارش بارش راه می‌افتد و "
                       "انتظار هر پالت در هر ساعت هزینهٔ "
                       "نگهداری دارد. orders ماتریس n×2 "
                       "است و هر سطر [ready size] ساعت "
                       "آمادگی و شمار پالت یک سفارش است و "
                       "params = [capacity fixed holding] "
                       "ظرفیت کامیون و هزینهٔ ثابت اعزام "
                       "و هزینهٔ نگهداری هر پالت‌ساعت "
                       "است. assign کامیون هر سفارش است "
                       "(شماره‌گذاری به ترتیب ساعت اعزام)، "
                       "cost هزینهٔ کل، vehicles شمار "
                       "کامیون، dispatch ساعت اعزام هر "
                       "کامیون و info = [n vehicles "
                       "holding] است. درس تعریف‌کننده این "
                       "است که تجمیع، بسته‌بندی در زمان "
                       "است نه نظم صف: سفارشی که یک کامیون "
                       "از آن می‌گذرد قطعه‌ای است که "
                       "کامیون بعدی را دقیق پر می‌کند و "
                       "قاعده‌های صف — نخست‌ورود، ساعت "
                       "ثابت، بیشینهٔ انتظار — ظرفیت را "
                       "سرگردان می‌کنند. حل دقیق با "
                       "پارتیشن‌بندی مجموعه‌ای بر "
                       "زیرمجموعه‌های سفارش است، تا ۱۶ "
                       "سفارش، و ورودی نادرست یا سفارش "
                       "بزرگ‌تر از کامیون خطای نام‌دار "
                       "می‌دهد، نه تقریب خاموش.\n"
                       "مثال: [assign, cost] = "
                       "shipconsol([0 6; 1 4; 2 6], "
                       "[10 180 4]);",
                       (5, 5), cat),
    }
