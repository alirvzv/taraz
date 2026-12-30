"""Step 1168 (IE depth): vaccalloc -- exact vaccine
dose allocation across regions when benefit is
concave in coverage and equity floors and cold-chain
caps bind.

The course set holds inventory rationing between two
demand classes (ration) and perishable blood stock
(platelet) but never the allocation question a
vaccination campaign opens with: a fixed supply of
dose batches, regions of different size and risk, and
where the next batch averts the most severe cases.
Benefit in a region is concave in coverage -- the
first batches reach the highest-risk people and
indirect protection saturates -- so the marginal
batch is worth less the more a region already has,
and worth more in a high-risk region than in a large
low-risk one.  The defining lesson is marginal
equalisation: at the optimum every region that is
neither floored nor capped has (nearly) the same
marginal benefit for its last batch, about 8.5
expected severe cases averted per batch in the
course instance, while the floored low-risk region
sits below that level and a capped region above it.
The two rules a planner reaches for -- batches in
proportion to population, and the same number of
batches to every region -- both ignore risk and
saturation and lose 13.8% and 3.2% of the benefit.
The third rule, always give the next batch to the
region whose marginal benefit is highest, is not a
heuristic here at all: for a separable concave
benefit under one supply constraint it is exact, and
the guard test certifies that it lands on the DP
optimum.  Equity is priced, not asserted: raising
every floor to 10% of population costs 80.90
expected cases (1.0% of the benefit), a number a
planner can weigh instead of arguing about fairness
in the abstract.

Model: region rows are [pop risk floor cap], pop in
thousands of people, risk the expected severe cases
per thousand unvaccinated over the season, floor and
cap the fewest and most batches the region may
receive (an equity floor and a cold-chain /
administration cap); params is [supply batch eff],
supply dose batches available, batch the batch size
in thousands of doses, eff a dimensionless
effectiveness including indirect protection.  With x
batches coverage is x*batch/pop and expected severe
cases averted are pop*risk*(1-exp(-eff*coverage)):
zero at no doses, saturating at pop*risk.  All data
in the course instance are synthetic and stated in
the sample; eff and risk are modelling inputs, not
measured epidemiological claims.  Wastage, two-dose
schedules, delivery routing and within-region
targeting belong to later stages and are outside the
model.  Malformed input and floors that exceed the
supply are named errors, never a silent
approximation.

Method: exact dynamic programming over regions and
batches used, one multiple-choice transition per
region; ties break to fewer batches used, then to
the lexicographically smallest allocation, so the
answer is deterministic.  Capped at 12 regions and
1000 supply batches, far beyond the course instance.
The guard test certifies the optimum independently:
an incremental-binary MILP (SciPy/HiGHS: one binary
per batch above the floor, marginal-benefit
coefficients, precedence between consecutive batches
of a region) for the course instance and its
scenarios, and exhaustive enumeration over allocation
vectors on seeded small instances, neither sharing
this solver's DP.
"""

import math

_MAX_REGIONS = 12
_MAX_SUPPLY = 1000
_EPS = 1e-9


def _finite(v):
    return v == v and v not in (float("inf"),
                                 float("-inf"))


def _validate(regions, params):
    regions = [[float(v) for v in row]
               for row in regions]
    params = [float(v) for v in params]
    if len(regions) < 1:
        raise ValueError("need at least one region")
    if len(regions) > _MAX_REGIONS:
        raise ValueError(
            "exact vaccine allocation is capped at "
            "%d regions" % _MAX_REGIONS)
    for row in regions:
        if len(row) != 4:
            raise ValueError(
                "region rows are [pop risk floor cap]")
        for v in row:
            if not _finite(v):
                raise ValueError("regions are finite")
        pop, risk, floor, cap = row
        if pop <= 0:
            raise ValueError("pop is positive")
        if risk < 0:
            raise ValueError("risk is nonnegative")
        if floor != int(floor) or floor < 0:
            raise ValueError(
                "floor is a nonnegative whole number "
                "of batches")
        if cap != int(cap) or cap < floor:
            raise ValueError(
                "cap is a whole number of batches, "
                "at least the floor")
    if len(params) != 3:
        raise ValueError(
            "params is [supply batch eff]")
    for v in params:
        if not _finite(v):
            raise ValueError("params are finite")
    supply, batch, eff = params
    if supply != int(supply) or supply < 0:
        raise ValueError(
            "supply is a nonnegative whole number "
            "of batches")
    if supply > _MAX_SUPPLY:
        raise ValueError(
            "exact vaccine allocation is capped at "
            "%d supply batches" % _MAX_SUPPLY)
    if batch <= 0:
        raise ValueError("batch is positive")
    if eff <= 0:
        raise ValueError("eff is positive")
    if sum(row[2] for row in regions) > supply:
        raise ValueError(
            "equity floors exceed the supply: no "
            "feasible allocation")
    return regions, params


def _benefit(row, x, batch, eff):
    pop, risk = row[0], row[1]
    return pop * risk * (1.0 - math.exp(
        -eff * x * batch / pop))


def solve_vaccalloc(regions, params):
    """Exact maximum-benefit vaccine allocation.

    Returns dict: alloc (batches per region, in row
    order), benefit (expected severe cases averted),
    used (batches allocated), supply, regions.
    Raises ValueError on bad input or when the floors
    exceed the supply."""
    regions, params = _validate(regions, params)
    supply = int(params[0])
    batch, eff = params[1], params[2]
    # dp[used] = (benefit, allocation tuple) for the
    # regions processed so far; better = more benefit,
    # then lexicographically smaller allocation.
    dp = {0: (0.0, ())}
    for row in regions:
        floor, cap = int(row[2]), int(row[3])
        cap = min(cap, supply)
        gains = [_benefit(row, x, batch, eff)
                 for x in range(floor, cap + 1)]
        ndp = {}
        for used, (ben, alloc) in dp.items():
            for k, gain in enumerate(gains):
                x = floor + k
                if used + x > supply:
                    break
                cand = (ben + gain, alloc + (x,))
                cur = ndp.get(used + x)
                if cur is None or cand[0] > cur[0] + _EPS \
                        or (abs(cand[0] - cur[0]) <= _EPS
                            and cand[1] < cur[1]):
                    ndp[used + x] = cand
        dp = ndp
    # Best over used <= supply: more benefit, then
    # fewer batches, then lexicographically smaller.
    best_used = None
    best = None
    for used in sorted(dp):
        cand = dp[used]
        if best is None or cand[0] > best[0] + _EPS \
                or (abs(cand[0] - best[0]) <= _EPS
                    and cand[1] < best[1]):
            best, best_used = cand, used
    return {
        "alloc": list(best[1]),
        "benefit": best[0],
        "used": best_used,
        "supply": supply,
        "regions": len(regions),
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
            err("vaccalloc: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def as_vector(v, name):
        rows = as_matrix(v, name)
        if len(rows) == 1:
            return rows[0]
        if all(len(row) == 1 for row in rows):
            return [row[0] for row in rows]
        err("vaccalloc: %s بردار است" % name)

    def vaccalloc_fn(it, a):
        if len(a) != 2:
            err("vaccalloc دو ورودی می‌خواهد: "
                "[alloc, benefit, used] = "
                "vaccalloc(regions, params)")
        regions = as_matrix(a[0], "regions")
        params = as_vector(a[1], "params")
        try:
            r = solve_vaccalloc(regions, params)
        except ValueError as exc:
            err("vaccalloc: %s" % exc)
        return multi_out(it, [
            np.array([[float(v)] for v in r["alloc"]],
                     dtype=float),
            np.array([[float(r["benefit"])]]),
            np.array([[float(r["used"])]]),
        ])

    cat = "مهندسی صنایع"
    return {
        "vaccalloc": (vaccalloc_fn,
                      "[alloc, benefit, used] = "
                      "vaccalloc(regions, params)\n"
                      "تخصیص دقیق دوز واکسن میان "
                      "منطقه‌ها (vaccine allocation): "
                      "بسته‌های دوز محدود کجا بیشترین "
                      "مورد شدید را پیشگیری می‌کنند، "
                      "وقتی سود در پوشش مقعر است و کف "
                      "عدالت و سقف زنجیرهٔ سرد "
                      "می‌بندند؟ هر سطر regions "
                      "به‌صورت [pop risk floor cap] "
                      "است: pop جمعیت به هزار نفر، "
                      "risk موارد شدید مورد انتظار بر "
                      "هزار فرد واکسینه‌نشده در فصل، "
                      "floor و cap کمترین و بیشترین "
                      "بستهٔ منطقه، و params بردار "
                      "[supply batch eff] است: بسته‌های "
                      "موجود، اندازهٔ بسته به هزار دوز "
                      "و اثربخشی بی‌بُعد با حفاظت "
                      "غیرمستقیم. سود منطقه با x بسته "
                      "برابر pop*risk*(1-exp(-eff*x*"
                      "batch/pop)) است. alloc بسته‌های "
                      "هر منطقه به ترتیب سطرهاست، "
                      "benefit موارد شدید پیشگیری‌شدهٔ "
                      "مورد انتظار و used بسته‌های "
                      "تخصیص‌یافته. درس تعریف‌کننده "
                      "برابرشدن حاشیه‌ای است: در بهینه "
                      "سود حاشیه‌ای آخرین بستهٔ هر "
                      "منطقهٔ بی‌کف و بی‌سقف تقریباً "
                      "یکسان است؛ قاعدهٔ متناسب با "
                      "جمعیت و قاعدهٔ بستهٔ برابر برای "
                      "همه، خطر و اشباع را نادیده "
                      "می‌گیرند و می‌بازند، حال آن‌که "
                      "دادن بستهٔ بعدی به بالاترین سود "
                      "حاشیه‌ای برای سود جدایی‌پذیر "
                      "مقعر زیر یک قید عرضه دقیق است. "
                      "حل دقیق برنامه‌ریزی پویا بر "
                      "منطقه‌ها و بسته‌های مصرف‌شده "
                      "است، تا ۱۲ منطقه و ۱۰۰۰ بستهٔ "
                      "عرضه، و ورودی نادرست یا کف‌های "
                      "بیش از عرضه خطای نام‌دار "
                      "می‌دهد، نه تقریب خاموش.\n"
                      "مثال: [alloc, benefit] = "
                      "vaccalloc([100 10 0 50; "
                      "100 5 0 50], [50 1 2]);",
                      (3, 3), cat),
    }
