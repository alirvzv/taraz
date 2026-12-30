"""Step 1173 (IE depth): repairkit -- exact spare
parts stocking for a technician's van under two
scarcities at once, weight and volume.

The course set holds warehouse slotting (slotting),
spare-parts pooling (metric) and inventory rationing
(ration) but never the repair-kit question a field
service operation opens with: which parts ride in
the van, how many of each, when the van is limited
by kilograms and by litres at the same time and a
missing part means a second visit.  Demand for each
part over the week is Poisson with its own failure
rate, and the expected shortage cost of stocking x
units is the shortage price times E[(D-x)+], a
decreasing convex function of x: the first unit of
a part saves far more than the fifth.  With one
scarcity that convexity would make marginal greedy
exact, as in vaccalloc (step 1168).  The defining
lesson here is that two scarcities break it: the
next unit with the highest expected saving may be
heavy and bulky, and taking it blocks two lighter
units whose combined saving is larger, so marginal
greedy finishes 17.6% above the exact optimum in
the course instance and even benefit-per-kilogram
greedy, which prices one scarcity and ignores the
other, finishes 8.8% above.  Only pricing both
scarcities together -- here exact dynamic
programming over the (weight, volume) grid -- sees
the trade.  The frequent cheap part (filters,
5.1 failures a week at 120 a shortage) is stocked
zero deep at the optimum while the rare expensive
motor (0.7 a week at 5200) rides along: frequency
is not value.

Model: part rows are [lambda cost weight volume
cap], lambda the mean failures per week, cost the
price of one unit short (second visit, downtime,
penalty), weight and volume of one unit in whole
hectograms and decilitres, cap the most units that
may ride; caps is [W V], the van's weight and
volume limits in the same whole units.  All data in
the course instance are synthetic and stated in the
sample; lambda and cost are modelling inputs, not
measured field claims.  Routing, replenishment
lead time, part commonality across van models and
technician skill belong to later stages and are
outside the model.  Malformed input is a named
error, never a silent approximation.

Method: exact dynamic programming over parts and
the (weight used, volume used) grid, one
multiple-choice transition per part; ties break to
less total resource used, then to the
lexicographically smallest stock vector, so the
answer is deterministic.  Capped at 12 parts, 30
units per part and 500 whole units of each
scarcity, far beyond the course instance.  The
guard test certifies the optimum independently: an
incremental-binary MILP (SciPy/HiGHS: one binary
per stocked unit, marginal-saving coefficients,
precedence between consecutive units of a part, one
weight and one volume constraint) for the course
instance and its scenarios, and exhaustive
enumeration over stock vectors on seeded small
instances, neither sharing this solver's DP.
"""

import math

_MAX_PARTS = 12
_MAX_CAP = 30
_MAX_LIMIT = 500
_EPS = 1e-9


def _finite(v):
    return v == v and v not in (float("inf"),
                                 float("-inf"))


def _validate(parts, caps):
    parts = [[float(v) for v in row] for row in parts]
    caps = [float(v) for v in caps]
    if len(parts) < 1:
        raise ValueError("need at least one part")
    if len(parts) > _MAX_PARTS:
        raise ValueError(
            "exact repair-kit stocking is capped at "
            "%d parts" % _MAX_PARTS)
    for row in parts:
        if len(row) != 5:
            raise ValueError(
                "part rows are [lambda cost weight "
                "volume cap]")
        for v in row:
            if not _finite(v):
                raise ValueError("parts are finite")
        lam, cost, weight, volume, cap = row
        if lam < 0:
            raise ValueError("lambda is nonnegative")
        if cost < 0:
            raise ValueError("cost is nonnegative")
        if weight != int(weight) or weight <= 0:
            raise ValueError(
                "weight is a positive whole number "
                "of hectograms")
        if volume != int(volume) or volume <= 0:
            raise ValueError(
                "volume is a positive whole number "
                "of decilitres")
        if cap != int(cap) or cap < 0:
            raise ValueError(
                "cap is a nonnegative whole number "
                "of units")
        if cap > _MAX_CAP:
            raise ValueError(
                "exact repair-kit stocking is capped "
                "at %d units per part" % _MAX_CAP)
    if len(caps) != 2:
        raise ValueError("caps is [W V]")
    for v in caps:
        if not _finite(v):
            raise ValueError("caps are finite")
        if v != int(v) or v < 0:
            raise ValueError(
                "caps are nonnegative whole numbers")
        if v > _MAX_LIMIT:
            raise ValueError(
                "exact repair-kit stocking is capped "
                "at %d whole units of each scarcity"
                % _MAX_LIMIT)
    return parts, caps


def _shortage_table(lam, cap):
    """E[(D-x)+] for x = 0..cap, D ~ Poisson(lam),
    from the pmf recurrence in one pass."""
    pmf = [math.exp(-lam)]
    d = 0
    while d < cap or pmf[-1] > 1e-16 or d <= lam:
        d += 1
        pmf.append(pmf[-1] * lam / d if lam > 0 else 0.0)
        if d > 10000:
            break
    return [sum((k - x) * pmf[k]
                for k in range(x + 1, len(pmf)))
            for x in range(cap + 1)]


def solve_repairkit(parts, caps):
    """Exact minimum-expected-shortage-cost stock.

    Returns dict: stock (units per part, in row
    order), cost (expected shortage cost per week),
    wused, vused, parts.  Raises ValueError on bad
    input."""
    parts, caps = _validate(parts, caps)
    wlim, vlim = int(caps[0]), int(caps[1])
    # dp[(w, v)] = (cost, stock tuple) for the parts
    # processed so far; better = less cost, then
    # lexicographically smaller stock.
    dp = {(0, 0): (0.0, ())}
    for lam, cost, weight, volume, cap in parts:
        cap = int(cap)
        weight, volume = int(weight), int(volume)
        table = _shortage_table(lam, cap)
        ndp = {}
        for (w, v), (c, stock) in dp.items():
            for x in range(cap + 1):
                nw = w + x * weight
                nv = v + x * volume
                if nw > wlim or nv > vlim:
                    break
                cand = (c + cost * table[x],
                        stock + (x,))
                cur = ndp.get((nw, nv))
                if cur is None \
                        or cand[0] < cur[0] - _EPS \
                        or (abs(cand[0] - cur[0]) <= _EPS
                            and cand[1] < cur[1]):
                    ndp[(nw, nv)] = cand
        dp = ndp
    # Best over the whole grid: less cost, then less
    # total resource, then lexicographically smaller.
    best = None
    for (w, v), cand in dp.items():
        key = (cand[0], w + v, cand[1])
        if best is None or key[0] < best[0][0] - _EPS \
                or (abs(key[0] - best[0][0]) <= _EPS
                    and key[1:] < best[0][1:]):
            best = (key, w, v)
    (cost, _res, stock), wused, vused = best
    return {
        "stock": list(stock),
        "cost": cost,
        "wused": wused,
        "vused": vused,
        "parts": len(parts),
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
            err("repairkit: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def as_vector(v, name):
        rows = as_matrix(v, name)
        if len(rows) == 1:
            return rows[0]
        if all(len(row) == 1 for row in rows):
            return [row[0] for row in rows]
        err("repairkit: %s بردار است" % name)

    def repairkit_fn(it, a):
        if len(a) != 2:
            err("repairkit دو ورودی می‌خواهد: "
                "[stock, cost, wused, vused] = "
                "repairkit(parts, caps)")
        parts = as_matrix(a[0], "parts")
        caps = as_vector(a[1], "caps")
        try:
            r = solve_repairkit(parts, caps)
        except ValueError as exc:
            err("repairkit: %s" % exc)
        return multi_out(it, [
            np.array([[float(v)] for v in r["stock"]],
                     dtype=float),
            np.array([[float(r["cost"])]]),
            np.array([[float(r["wused"])]]),
            np.array([[float(r["vused"])]]),
        ])

    cat = "مهندسی صنایع"
    return {
        "repairkit": (repairkit_fn,
                      "[stock, cost, wused, vused] = "
                      "repairkit(parts, caps)\n"
                      "موجودی دقیق کیت تعمیرات ون "
                      "تکنسین (repair kit): کدام قطعه و "
                      "چند تا در ون بنشیند، وقتی ون هم "
                      "به وزن و هم به حجم بسته است و "
                      "نبود قطعه یعنی مراجعهٔ دوم؟ هر "
                      "سطر parts به‌صورت [lambda cost "
                      "weight volume cap] است: lambda "
                      "میانگین خرابی هفتگی، cost بهای "
                      "یک واحد کمبود، weight و volume "
                      "وزن و حجم یک واحد به هکتوگرم و "
                      "دسی‌لیترِ درست، cap بیشترین "
                      "واحد مجاز، و caps بردار [W V] "
                      "سقف وزن و حجم ون است. تقاضای "
                      "هر قطعه پواسون است و هزینهٔ "
                      "مورد انتظار کمبود با x واحد "
                      "برابر cost*E[(D-x)+] است. stock "
                      "واحدهای هر قطعه به ترتیب سطرها، "
                      "cost هزینهٔ مورد انتظار کمبود "
                      "هفتگی و wused و vused وزن و حجم "
                      "مصرف‌شده است. درس تعریف‌کننده: "
                      "دو کمیابی هم‌زمان حریصانهٔ "
                      "حاشیه‌ای را از دقیق‌بودن "
                      "می‌اندازد — واحد بعدیِ پُرسود "
                      "ممکن است سنگین و حجیم باشد و "
                      "راه دو واحد سبک‌ترِ پُرسودتر را "
                      "ببندد — و حریصانهٔ سود بر "
                      "کیلوگرم نیز کمیابی دوم را "
                      "نمی‌بیند؛ هر دو می‌بازند و فقط "
                      "قیمت‌گذاری هم‌زمان هر دو کمیابی "
                      "به بهینه می‌رسد. حل دقیق "
                      "برنامه‌ریزی پویا بر شبکهٔ (وزن، "
                      "حجم) است، تا ۱۲ قطعه و ۳۰ واحد "
                      "از هر قطعه و ۵۰۰ واحد درست از هر "
                      "کمیابی، و ورودی نادرست خطای "
                      "نام‌دار می‌دهد، نه تقریب "
                      "خاموش.\n"
                      "مثال: [stock, cost] = "
                      "repairkit([2 100 10 10 5; "
                      "1 300 20 10 5], [60 60]);",
                      (4, 4), cat),
    }
