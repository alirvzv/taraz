"""Step 1155 (IE depth): stembuck -- optimal stem
bucking: where to cross-cut a felled tree stem into
logs when the stem tapers, carries defect segments,
and every product in the price list wants its own
length, small-end diameter and defect allowance.

The course set holds cutting as a stock question
(cutstock: how many rolls to open for a demand list)
but never the bucking question inside one stem that
is already felled.  A harvester head measures the
stem segment by segment and must commit to cut
positions in one pass; the value of the stem is
decided by where the cuts fall relative to the taper
and the defects, not by how much wood is used.  The
two rules an operator reaches for -- always take the
longest log that fits, and always take the log with
the highest price per unit length -- both sound like
thrift.  Both are myopic in the same way: they cut
where they stand, so the longest-first rule spends
the clear butt on a long low-density beam and the
density rule fills the defect segment into a short
log instead of stepping over it.  The defining
lesson is that wasting wood can raise value: the
optimum deliberately throws away the defect segment
(and the tip) to keep the next sawlog clear, and a
plan with zero waste is worth less.

Model: the stem is N equal segments (the course
instance uses 0.5 m segments); diameter(i) is the
diameter at segment i, defect(i) is 1 when segment
i carries a defect (knot cluster, rot, sweep), and
each product row is [length min_diameter price
max_defects]: a log of that product occupies length
consecutive segments, its small-end diameter -- the
diameter at its last segment, since the stem tapers
toward the top -- must reach min_diameter, the
defect segments inside it must not exceed
max_defects, and it earns price.  A segment may also
be wasted (left in the forest) for no value.  Saw
kerf, bark, volume-based pricing and demand caps on
each product are outside the model because they do
not change where the cuts fall in the single-stem
bucking problem; a price list with demand caps is a
different, multi-stem problem.  Malformed input is
a named error, never a silent approximation.

Method: exact dynamic programming over cut
positions.  dp[i] is the best (value, waste, plan)
for the suffix starting at segment i; the choices
at i are waste one segment or cut any feasible
product, and ties break to less waste, then to the
plan that cuts earlier, so the answer is
deterministic.  Capped at 200 segments and 20
products, far beyond the course instance.  The
guard test certifies the optimum independently: a
set-covering MILP (SciPy/HiGHS, every segment
covered exactly once) for the course instance and
its scenarios, and exhaustive cut-or-waste
enumeration on seeded small instances, neither
sharing this solver's DP.
"""

_MAX_SEGMENTS = 200
_MAX_PRODUCTS = 20
_EPS = 1e-9


def _finite(v):
    return v == v and v not in (float("inf"),
                                 float("-inf"))


def _validate(diameter, products, defect):
    diameter = [float(v) for v in diameter]
    defect = [float(v) for v in defect]
    products = [[float(v) for v in row]
                for row in products]
    if len(diameter) < 1:
        raise ValueError("need at least one segment")
    if len(diameter) > _MAX_SEGMENTS:
        raise ValueError(
            "exact stem bucking is capped at %d "
            "segments" % _MAX_SEGMENTS)
    for v in diameter:
        if not _finite(v):
            raise ValueError("diameters are finite")
        if v <= 0:
            raise ValueError("diameters are positive")
    if len(defect) != len(diameter):
        raise ValueError(
            "defect has one entry per segment")
    for v in defect:
        if v not in (0.0, 1.0):
            raise ValueError("defect entries are 0 or 1")
    if len(products) < 1:
        raise ValueError("need at least one product")
    if len(products) > _MAX_PRODUCTS:
        raise ValueError(
            "exact stem bucking is capped at %d "
            "products" % _MAX_PRODUCTS)
    for row in products:
        if len(row) != 4:
            raise ValueError(
                "product rows are [length "
                "min_diameter price max_defects]")
        length, min_diam, price, max_def = row
        for v in row:
            if not _finite(v):
                raise ValueError("products are finite")
        if length != int(length) or length < 1:
            raise ValueError(
                "product length is a positive "
                "whole number of segments")
        if min_diam < 0:
            raise ValueError(
                "min_diameter is nonnegative")
        if price < 0:
            raise ValueError("price is nonnegative")
        if max_def != int(max_def) or max_def < 0:
            raise ValueError(
                "max_defects is a nonnegative "
                "whole number")
    return diameter, products, defect


def _feasible(diameter, defect, product, i):
    length = int(product[0])
    if i + length > len(diameter):
        return False
    if diameter[i + length - 1] < product[1] - _EPS:
        return False
    if sum(defect[i:i + length]) > product[3] + _EPS:
        return False
    return True


def solve_stembuck(diameter, products, defect):
    """Exact optimal stem bucking.

    Returns dict: plan (product index per segment,
    1-based, 0 = waste), value (total price), logs
    (rows [start length product value], start
    1-based), segments, products, waste (wasted
    segment count).  Raises ValueError on bad
    input."""
    diameter, products, defect = _validate(
        diameter, products, defect)
    n = len(diameter)
    # dp[i] = (value, waste count, plan tuple) for the
    # suffix from segment i; better = more value, then
    # less waste, then the lexicographically larger
    # plan (cut earlier rather than waste earlier).
    dp = [None] * (n + 1)
    dp[n] = (0.0, 0, ())
    for i in range(n - 1, -1, -1):
        value, waste, plan = dp[i + 1]
        best = (value, waste + 1, (0,) + plan)
        for k, product in enumerate(products):
            if not _feasible(diameter, defect,
                             product, i):
                continue
            length = int(product[0])
            v2, w2, p2 = dp[i + length]
            cand = (v2 + product[2], w2,
                    tuple([k + 1] * length) + p2)
            if _better(cand, best):
                best = cand
        dp[i] = best
    value, waste, plan = dp[0]
    logs = []
    i = 0
    while i < n:
        if plan[i] == 0:
            i += 1
            continue
        k = plan[i] - 1
        length = int(products[k][0])
        logs.append([i + 1, length, k + 1,
                     products[k][2]])
        i += length
    return {"plan": list(plan),
            "value": value,
            "logs": logs,
            "segments": n,
            "products": len(products),
            "waste": waste}


def _better(cand, cur):
    if cand[0] > cur[0] + _EPS:
        return True
    if cand[0] < cur[0] - _EPS:
        return False
    if cand[1] != cur[1]:
        return cand[1] < cur[1]
    return cand[2] > cur[2]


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
            err("stembuck: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def as_vector(v, name):
        rows = as_matrix(v, name)
        if len(rows) == 1:
            return rows[0]
        if all(len(row) == 1 for row in rows):
            return [row[0] for row in rows]
        err("stembuck: %s بردار است" % name)

    def stembuck_fn(it, a):
        if len(a) != 3:
            err("stembuck سه ورودی می‌خواهد: "
                "[plan, value, logs] = "
                "stembuck(diameter, products, defect)")
        diameter = as_vector(a[0], "diameter")
        products = as_matrix(a[1], "products")
        defect = as_vector(a[2], "defect")
        try:
            r = solve_stembuck(diameter, products,
                               defect)
        except ValueError as exc:
            err("stembuck: %s" % exc)
        logs = [[float(v) for v in row]
                for row in r["logs"]]
        return multi_out(it, [
            np.array([r["plan"]], dtype=float),
            np.array([[float(r["value"])]]),
            np.array(logs, dtype=float).reshape(-1, 4),
        ])

    cat = "مهندسی صنایع"
    return {
        "stembuck": (stembuck_fn,
                     "[plan, value, logs] = "
                     "stembuck(diameter, products, "
                     "defect)\n"
                     "برش بهینهٔ دقیق تنهٔ درخت "
                     "(optimal stem bucking): تنهٔ "
                     "افتاده قطعه‌قطعه سنجیده شده، "
                     "باریک می‌شود و قطعه‌های معیوب "
                     "دارد و هر محصول فهرست قیمت طول "
                     "و قطر سر باریک و شمار عیب مجاز "
                     "خود را می‌خواهد؛ برش‌ها کجا "
                     "بیفتند تا ارزش تنه بیشینه شود؟ "
                     "diameter قطر هر قطعه، defect "
                     "برچسب ۰ و ۱ عیب هر قطعه و هر "
                     "سطر products به‌صورت [length "
                     "min_diameter price max_defects] "
                     "است. plan محصول هر قطعه است "
                     "(۰ یعنی دورریز)، value ارزش کل "
                     "و logs سطرهای [start length "
                     "product value] است. درس "
                     "تعریف‌کننده این است که دورریختن "
                     "چوب می‌تواند ارزش را بالا ببرد: "
                     "بهینه قطعهٔ معیوب را آگاهانه دور "
                     "می‌ریزد تا کندهٔ بعدی پاک "
                     "بماند، حال آن‌که قاعدهٔ "
                     "بلندترین کندهٔ ممکن و قاعدهٔ "
                     "بیشترین قیمت بر طول، هر دو "
                     "همان‌جا که ایستاده‌اند می‌برند و "
                     "برنامهٔ بی‌دورریز کمتر می‌ارزد. "
                     "حل دقیق با برنامه‌ریزی پویا بر "
                     "جای برش‌هاست، تا ۲۰۰ قطعه و ۲۰ "
                     "محصول، و ورودی نادرست خطای "
                     "نام‌دار می‌دهد، نه تقریب "
                     "خاموش.\n"
                     "مثال: [plan, value] = "
                     "stembuck([40 39 38 37 36 35], "
                     "[4 30 100 0; 3 30 90 0], "
                     "[0 0 0 0 0 0]);",
                     (3, 3), cat),
    }
