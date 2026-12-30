"""Step 1142 (IE depth): shelfspace -- retail shelf-space
allocation (planogram facings) under space elasticity
with a visibility threshold, the exact number of facings
each product earns on a fixed shelf.

The course set holds warehouse slotting (which SKU sits
in which forward slot) and assortment choice under a
logit model, but never the planogram question between
them: the shelf holds a fixed number of facings, each
product's daily sales saturate as facings grow (space
elasticity), and a product only becomes visible as a
display block once it reaches a threshold number of
facings, at which point its sales rate steps up.  How
many facings does each product get?  The shop rules --
add facings one at a time where the next facing earns
most (marginal greedy), share the shelf in proportion
to each product's sales potential, and give every
product the same facings -- all sound fair.  The first
is even exact when sales are purely concave.  The
threshold breaks that: the facings before a threshold
earn little, the facing that crosses it earns the whole
visibility step, and a greedy rule that prices facings
one at a time spreads the shelf thin and crosses no
threshold at all.  The defining lesson is that shelf
space is a concentration decision, not a sharing
decision: the optimum parks products exactly on their
thresholds and delists the weakest product outright,
while every sharing rule leaves all products visible
to nobody.

Model: n products, each row [A b margin threshold
uplift].  With x facings a product sells
A*x/(x+b) units a day (saturating space elasticity:
A is the saturation rate, b the facings at half of it),
earns margin per unit, and once x reaches the integer
threshold its sales rate is multiplied by (1+uplift),
the display-block visibility step.  Zero facings means
delisted and earns nothing.  Facings are integers, the
total may not exceed the shelf capacity, and adjacency,
eye-level position and replenishment labour are outside
the model because they do not rank facing counts on one
shelf run.  Malformed input is a named error, never a
silent approximation.

Method: exact dynamic programming over products and
facings used -- the state is facings committed so far,
each product contributes its exact profit curve, and
ties break toward the lexicographically smaller
allocation so the answer is deterministic.  Capped at
12 products and 200 facings, far beyond the course
instance.  The guard test certifies the optimum
independently: exhaustive enumeration of all 749398
allocations of the course instance, a facing-level
MILP (SciPy/HiGHS) for the scenarios, and brute-force
enumeration on 40 seeded small instances, none sharing
this solver's DP.
"""

_MAX_PRODUCTS = 12
_MAX_SHELF = 200


def _validate(products, shelf):
    products = [[float(v) for v in row]
                for row in products]
    if len(products) < 1:
        raise ValueError("need at least one product")
    if len(products) > _MAX_PRODUCTS:
        raise ValueError(
            "exact shelf allocation is capped at %d "
            "products" % _MAX_PRODUCTS)
    for row in products:
        if len(row) != 5:
            raise ValueError(
                "product rows are [A b margin "
                "threshold uplift]")
        for v in row:
            if v != v or v in (float("inf"),
                               float("-inf")):
                raise ValueError("products are finite")
        a, b, margin, threshold, uplift = row
        if a <= 0:
            raise ValueError(
                "saturation rate A is positive")
        if b <= 0:
            raise ValueError(
                "half-saturation facings b is positive")
        if margin <= 0:
            raise ValueError("margin is positive")
        if threshold < 1 or threshold != int(threshold):
            raise ValueError(
                "threshold is a positive integer")
        if uplift < 0:
            raise ValueError("uplift is nonnegative")
    shelf = float(shelf)
    if shelf != shelf or shelf in (float("inf"),
                                   float("-inf")):
        raise ValueError("shelf is finite")
    if shelf < 0 or shelf != int(shelf):
        raise ValueError(
            "shelf is a nonnegative integer")
    if shelf > _MAX_SHELF:
        raise ValueError(
            "exact shelf allocation is capped at %d "
            "facings" % _MAX_SHELF)
    return products, int(shelf)


def _profit(row, x):
    if x == 0:
        return 0.0
    a, b, margin, threshold, uplift = row
    rate = a * x / (x + b)
    if x >= threshold:
        rate *= 1.0 + uplift
    return margin * rate


def solve_shelfspace(products, shelf):
    """Exact shelf-space allocation.

    Returns dict: alloc (facings per product), profit
    (total daily margin), shelf, used, products,
    listed (products with at least one facing).
    Raises ValueError on bad input."""
    products, shelf = _validate(products, shelf)
    # dp[used] = (best profit, allocation tuple)
    dp = [None] * (shelf + 1)
    dp[0] = (0.0, ())
    for row in products:
        curve = [_profit(row, x)
                 for x in range(shelf + 1)]
        nd = [None] * (shelf + 1)
        for used in range(shelf + 1):
            if dp[used] is None:
                continue
            base, alloc = dp[used]
            for x in range(shelf - used + 1):
                cand = (base + curve[x], alloc + (x,))
                cur = nd[used + x]
                if (cur is None
                        or cand[0] > cur[0] + 1e-9
                        or (abs(cand[0] - cur[0]) <= 1e-9
                            and cand[1] < cur[1])):
                    nd[used + x] = cand
        dp = nd
    best = None
    for used in range(shelf + 1):
        if dp[used] is None:
            continue
        cand = (dp[used][0], dp[used][1], used)
        if (best is None
                or cand[0] > best[0] + 1e-9
                or (abs(cand[0] - best[0]) <= 1e-9
                    and cand[1] < best[1])):
            best = cand
    profit, alloc, used = best
    return {"alloc": list(alloc),
            "profit": profit,
            "shelf": shelf,
            "used": used,
            "products": len(products),
            "listed": sum(1 for x in alloc if x > 0)}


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
            err("shelfspace: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def shelfspace_fn(it, a):
        if len(a) != 2:
            err("shelfspace دو ورودی می‌خواهد: "
                "[alloc, profit, info] = "
                "shelfspace(products, shelf)")
        products = as_matrix(a[0], "products")
        shelf_arr = as_matrix(a[1], "shelf")
        if len(shelf_arr) != 1 or len(shelf_arr[0]) != 1:
            err("shelfspace: shelf اسکالر است")
        try:
            r = solve_shelfspace(products,
                                 shelf_arr[0][0])
        except ValueError as exc:
            err("shelfspace: %s" % exc)
        info = [float(r["shelf"]),
                float(r["products"]),
                float(r["listed"])]
        return multi_out(it, [
            np.array([r["alloc"]], dtype=float),
            np.array([[float(r["profit"])]]),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "shelfspace": (shelfspace_fn,
                   "[alloc, profit, info] = "
                   "shelfspace(products, shelf)\n"
                   "تخصیص دقیق فضای قفسهٔ خرده‌فروشی "
                   "(shelf-space allocation): قفسه شمار "
                   "ثابتی فی‌سینگ دارد، فروش روزانهٔ هر "
                   "محصول با فی‌سینگ اشباع می‌شود "
                   "(کشش فضا) و محصول تنها وقتی به "
                   "آستانهٔ فی‌سینگ برسد بلوک نمایشی "
                   "می‌شود و نرخ فروشش جهش می‌کند؛ هر "
                   "محصول چند فی‌سینگ بگیرد؟ products "
                   "ماتریسی است که هر سطرش [A b margin "
                   "threshold uplift] است: با x فی‌سینگ "
                   "محصول A*x/(x+b) واحد در روز "
                   "می‌فروشد و اگر x به threshold برسد "
                   "نرخ فروش در (1+uplift) ضرب می‌شود؛ "
                   "صفر فی‌سینگ یعنی حذف از قفسه. alloc "
                   "فی‌سینگ هر محصول، profit سود روزانهٔ "
                   "کل و info = [shelf products listed] "
                   "است. درس تعریف‌کننده این است که فضای "
                   "قفسه تصمیم تمرکز است نه تقسیم: بهینه "
                   "محصول‌ها را دقیقاً بر آستانه‌شان "
                   "می‌نشاند و ضعیف‌ترین را حذف می‌کند، "
                   "حال آن‌که قاعدهٔ حریصانهٔ فی‌سینگ‌به‌"
                   "فی‌سینگ و تقسیم متناسب با فروش قفسه "
                   "را نازک پخش می‌کنند و هیچ آستانه‌ای "
                   "را نمی‌گذرانند. حل دقیق با "
                   "برنامه‌ریزی پویا بر محصول و فی‌سینگ "
                   "مصرف‌شده است، تا ۱۲ محصول و ۲۰۰ "
                   "فی‌سینگ، و ورودی نادرست خطای نام‌دار "
                   "می‌دهد، نه تقریب خاموش.\n"
                   "مثال: [alloc, profit] = "
                   "shelfspace([100 2 2 3 0.5; "
                   "100 2 2 3 0.5], 4);",
                   (2, 3), cat),
    }
