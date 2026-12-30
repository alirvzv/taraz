"""Step 1137 (IE depth): carseq -- mixed-model
assembly line sequencing (car sequencing / goal
chasing), the exact order in which models enter a
levelled line so that option work arrives evenly.

The course set holds line balancing, U-line balancing
and lot streaming, but never the sequencing question
behind a mixed-model line: the shift must build a
stated count of each model, models carry different
options (sunroof, all-wheel drive, tow package), and
each option station is staffed for the average rate
at which its option is consumed.  In what order do
the units enter the line so that cumulative option
use tracks its ideal level rate as closely as
possible?  The shop-floor rules -- Toyota goal
chasing (at each position pick the remaining model
whose options leave cumulative use closest to ideal),
levelling by model mix (keep each model's own share
level and ignore options), and batching each model
in one block -- all sound like levelling.  Only the
first even looks at options, and it looks one unit
ahead: a unit that perfects this position can spend
the model a later position needed, and the deviation
is paid back with interest.  The defining lesson is
that levelling is a horizon property, not a position
property: the optimum deliberately leaves early
positions off-ideal to keep the whole shift level,
and a greedy rule that is exact at every step it
takes can still lose by half over the shift.

Model: m models, each with a stated count to build
and an option-content row (how much of each option
one unit consumes, typically 0/1).  For option j
with total use T_j over N units, the ideal
cumulative use after k units is k*T_j/N; a sequence
pays, at every position, the weighted squared
deviation of actual cumulative use from ideal, with
weights for the option stations' workload.  This is
the Miltenburg levelling objective.  Every model is
built exactly its stated count; changeovers, spacing
rules and station overload beyond the deviation
proxy are outside the model because they do not rank
level sequences of the same shift mix.  Malformed
input is a named error, never a silent approximation.

Method: exact dynamic programming over the vector of
built counts per model -- the state is how many of
each model have entered, the step cost is the
position's weighted squared deviation, and ties break
toward the lexicographically smaller sequence so the
answer is deterministic.  Capped at 250000 states
(the product of count+1 over models), which covers
shift mixes far beyond the course instance.  The
guard test certifies the optimum independently:
exhaustive enumeration of all 900900 distinct
sequences of the course instance, Dijkstra over the
count-state graph for the scenarios, and brute-force
permutation enumeration on 40 seeded small instances,
none sharing this solver's DP.
"""

_MAX_STATES = 250000
_MAX_MODELS = 8
_MAX_OPTIONS = 8


def _validate(models, weights):
    models = [[float(v) for v in row] for row in models]
    if len(models) < 1:
        raise ValueError("need at least one model")
    if len(models) > _MAX_MODELS:
        raise ValueError(
            "exact sequencing is capped at %d models"
            % _MAX_MODELS)
    width = len(models[0])
    if width < 2:
        raise ValueError(
            "models rows are [count option1 ...]")
    if width - 1 > _MAX_OPTIONS:
        raise ValueError(
            "exact sequencing is capped at %d options"
            % _MAX_OPTIONS)
    counts = []
    options = []
    for row in models:
        if len(row) != width:
            raise ValueError(
                "models rows all have the same width")
        for v in row:
            if v != v or v in (float("inf"),
                               float("-inf")):
                raise ValueError("models are finite")
        if row[0] < 0 or row[0] != int(row[0]):
            raise ValueError(
                "model counts are nonnegative integers")
        for v in row[1:]:
            if v < 0:
                raise ValueError(
                    "option content is nonnegative")
        counts.append(int(row[0]))
        options.append(row[1:])
    if sum(counts) < 1:
        raise ValueError("need at least one unit")
    states = 1
    for c in counts:
        states *= c + 1
    if states > _MAX_STATES:
        raise ValueError(
            "exact sequencing is capped at %d states"
            % _MAX_STATES)
    weights = [float(v) for v in weights]
    if len(weights) != width - 1:
        raise ValueError(
            "weights has one entry per option")
    for v in weights:
        if v != v or v in (float("inf"),
                           float("-inf")):
            raise ValueError("weights are finite")
        if v <= 0:
            raise ValueError("weights are positive")
    return counts, options, weights


def solve_carseq(models, weights):
    """Exact mixed-model line sequencing.

    Returns dict: seq (1-based model per position),
    cost (weighted squared deviation from ideal level
    option use, summed over positions), units, models,
    options, totals (total use per option).
    Raises ValueError on bad input."""
    counts, options, weights = _validate(models, weights)
    m = len(counts)
    n_opt = len(weights)
    units = sum(counts)
    totals = [sum(counts[i] * options[i][j]
                  for i in range(m))
              for j in range(n_opt)]
    rate = [t / units for t in totals]

    memo = {tuple(counts): (0.0, ())}

    def dp(done):
        # done = units of each model already sequenced.
        # Returns (cost from here, remaining sequence).
        if done in memo:
            return memo[done]
        k = sum(done)
        cum = [sum(done[i] * options[i][j]
                   for i in range(m))
               for j in range(n_opt)]
        best = None
        for i in range(m):
            if done[i] >= counts[i]:
                continue
            step = sum(
                weights[j]
                * (cum[j] + options[i][j]
                   - (k + 1) * rate[j]) ** 2
                for j in range(n_opt))
            nxt = list(done)
            nxt[i] += 1
            sub_cost, sub_seq = dp(tuple(nxt))
            cand = (step + sub_cost, (i,) + sub_seq)
            if (best is None
                    or cand[0] < best[0] - 1e-9
                    or (abs(cand[0] - best[0]) <= 1e-9
                        and cand[1] < best[1])):
                best = cand
        memo[done] = best
        return best

    cost, seq = dp(tuple([0] * m))
    return {"seq": [i + 1 for i in seq],
            "cost": cost,
            "units": units,
            "models": m,
            "options": n_opt,
            "totals": totals}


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
            err("carseq: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def carseq_fn(it, a):
        if len(a) != 2:
            err("carseq دو ورودی می‌خواهد: "
                "[seq, cost, info] = "
                "carseq(models, weights)")
        models = as_matrix(a[0], "models")
        weights = [x for row in as_matrix(a[1], "weights")
                   for x in row]
        try:
            r = solve_carseq(models, weights)
        except ValueError as exc:
            err("carseq: %s" % exc)
        info = [float(r["units"]),
                float(r["models"]),
                float(r["options"])]
        return multi_out(it, [
            np.array([r["seq"]], dtype=float),
            np.array([[float(r["cost"])]]),
            np.array([info], dtype=float),
        ])

    cat = "مهندسی صنایع"
    return {
        "carseq": (carseq_fn,
                   "[seq, cost, info] = "
                   "carseq(models, weights)\n"
                   "توالی‌سازی دقیق خط مونتاژ "
                   "مدل‌مخلوط (car sequencing): شیفت "
                   "باید شمار معینی از هر مدل بسازد و "
                   "هر مدل آپشن‌های متفاوتی دارد و هر "
                   "ایستگاه آپشن برای نرخ میانگین مصرف "
                   "آپشنش نیرو دارد؛ واحدها با چه "
                   "ترتیبی وارد خط شوند تا مصرف تجمعی "
                   "هر آپشن در هر جایگاه تا حد ممکن "
                   "نزدیک نرخ ایده‌آل هم‌تراز بماند؟ "
                   "models ماتریسی است که هر سطرش "
                   "[count option1 ...] شمار ساخت یک "
                   "مدل و محتوای آپشن هر واحد آن است و "
                   "weights وزن بار کاری هر ایستگاه "
                   "آپشن است. seq مدل هر جایگاه، cost "
                   "مجموع مجذور انحراف وزن‌دار مصرف "
                   "تجمعی از ایده‌آل در همهٔ جایگاه‌ها "
                   "(هدف هم‌ترازسازی میلتنبرگ) و "
                   "info = [units models options] است. "
                   "درس تعریف‌کننده این است که "
                   "هم‌ترازی ویژگی افق است نه جایگاه: "
                   "بهینه جایگاه‌های نخست را عمداً از "
                   "ایده‌آل دور نگه می‌دارد تا کل شیفت "
                   "هم‌تراز بماند، حال آن‌که هدف‌چینی "
                   "حریصانه که در هر گام دقیق است در "
                   "کل شیفت می‌بازد، چون مدلی را خرج "
                   "می‌کند که جایگاه بعدی لازم داشت. "
                   "حل دقیق با برنامه‌ریزی پویا بر "
                   "بردار شمار ساخته‌شدهٔ هر مدل است، "
                   "تا ۲۵۰٬۰۰۰ حالت، و ورودی نادرست "
                   "خطای نام‌دار می‌دهد، نه تقریب "
                   "خاموش.\n"
                   "مثال: [seq, cost] = "
                   "carseq([2 1; 2 0], [1]);",
                   (3, 3), cat),
    }
