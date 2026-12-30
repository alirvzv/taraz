"""Step 1187 (IE depth): kidneyx -- exact kidney
exchange cycle packing.

The course set holds assignment, matching and
fleet assignment but never the question a kidney
exchange programme opens its match run with: each
patient has a willing but incompatible donor, so
which patient-donor pairs exchange in directed
cycles -- donor of one pair gives to the patient
of the next -- so that the total match priority
is largest, when every cycle must be operated
simultaneously and is therefore capped at two or
three pairs?  The defining lesson is that the
third pair is where the transplants are: in the
course instance pairwise-only exchange (the
historical rule) matches 6 of 12 patients for a
total priority of 63, while allowing 3-cycles
matches all 12 for 122, and the planner's greedy
rule -- take the single best cycle first, repeat
-- strands three patients at 93, because the
best cycle in the pool steals one pair from each
of three different optimal cycles.  A cycle is a
packing decision, not a ranking.

Model: compat is an n-by-n matrix; compat(i, j)
above zero means the donor of pair i is
compatible with the patient of pair j and the
value is that transplant's priority weight
(waiting time, sensitisation, match quality,
folded into one number by the programme); zero
means incompatible.  maxCycle caps cycle length
(2 to 5; 3 is the usual operating-room limit).
The objective is total weight first and number
of transplants second, so among equally weighted
packings the one transplanting more patients
wins.  All data in the course instance are
synthetic and stated in the sample; weights are
modelling inputs, not measured claims.  Chains
started by a non-directed donor, blood-type
structure beyond the stated compatibilities, and
the risk that a pair withdraws after matching
belong to later stages and are outside the
model.  Malformed input is a named error, never
a silent approximation.

Method: enumerate every directed cycle of length
2..maxCycle (canonical rotation, smallest pair
first) and pack them exactly by dynamic
programming over subsets of pairs: branch on the
first unmatched pair, leave it unmatched or take
any feasible cycle through it.  Capped at 16
pairs and cycle length 5.  The guard test
certifies the optimum independently: a
mixed-integer program (SciPy/HiGHS: one binary
variable per cycle, one packing constraint per
pair) for the course instance and its scenarios
and on seeded small instances, sharing no code
with this solver's subset DP.
"""

import itertools

_MAX_PAIRS = 16
_MAX_CYCLE = 5


def _finite(v):
    return v == v and v not in (float("inf"),
                                 float("-inf"))


def _validate(compat, max_cycle):
    rows = [[float(x) for x in row] for row in compat]
    if not rows or not rows[0]:
        raise ValueError("compat is a nonempty matrix")
    n = len(rows)
    for row in rows:
        if len(row) != n:
            raise ValueError("compat is square, pairs "
                             "by pairs")
        for x in row:
            if not _finite(x):
                raise ValueError("compat is finite")
            if x < 0:
                raise ValueError(
                    "compat weights are nonnegative, "
                    "zero means incompatible")
    for i in range(n):
        if rows[i][i] != 0:
            raise ValueError(
                "compat diagonal is zero: a pair "
                "does not exchange with itself")
    if n > _MAX_PAIRS:
        raise ValueError(
            "exact kidney exchange is capped at %d "
            "pairs" % _MAX_PAIRS)
    mc = float(max_cycle)
    if not _finite(mc) or mc != int(mc):
        raise ValueError("maxCycle is a whole number")
    mc = int(mc)
    if mc < 2 or mc > _MAX_CYCLE:
        raise ValueError(
            "maxCycle is between 2 and %d" % _MAX_CYCLE)
    return rows, mc


def _cycles(compat, max_cycle):
    """Every directed cycle of length 2..max_cycle
    as (weight, mask, nodes), nodes rotated so the
    smallest pair leads; direction matters, so a
    3-cycle and its reverse are distinct."""
    n = len(compat)
    out = []
    for length in range(2, min(max_cycle, n) + 1):
        for nodes in itertools.combinations(
                range(n), length):
            for rest in itertools.permutations(
                    nodes[1:]):
                cyc = (nodes[0],) + rest
                weight = 0.0
                ok = True
                for a, b in zip(cyc,
                                cyc[1:] + cyc[:1]):
                    if compat[a][b] <= 0:
                        ok = False
                        break
                    weight += compat[a][b]
                if ok:
                    mask = 0
                    for x in cyc:
                        mask |= 1 << x
                    out.append((weight, mask, cyc))
    return out


def solve_kidneyx(compat, max_cycle=3):
    """Exact maximum-weight cycle packing.

    Returns dict: total (summed priority weight),
    matched (patients transplanted), ncycles,
    cycles (list of tuples of 0-based pairs in
    donation order), unmatched (0-based pairs).
    Ties break toward more transplants, then the
    lexicographically smallest cycle list, so the
    answer is deterministic.  Raises ValueError
    on bad input."""
    compat, max_cycle = _validate(compat, max_cycle)
    n = len(compat)
    by_first = {}
    for weight, mask, cyc in _cycles(compat,
                                     max_cycle):
        by_first.setdefault(cyc[0], []).append(
            (weight, mask, cyc))
    full = (1 << n) - 1
    memo = {}

    def dp(mask):
        if mask == full:
            return (0.0, 0, ())
        if mask in memo:
            return memo[mask]
        first = next(i for i in range(n)
                     if not mask >> i & 1)
        best = dp(mask | (1 << first))
        for weight, cmask, cyc in by_first.get(
                first, []):
            if cmask & mask:
                continue
            sub = dp(mask | cmask)
            cand = (weight + sub[0],
                    len(cyc) + sub[1],
                    (cyc,) + sub[2])
            if (cand[0], cand[1]) > (best[0], best[1]) \
                    or ((cand[0], cand[1])
                        == (best[0], best[1])
                        and cand[2] < best[2]):
                best = cand
        memo[mask] = best
        return best

    total, matched, cycles = dp(0)
    used = set()
    for cyc in cycles:
        used.update(cyc)
    return {
        "total": total,
        "matched": matched,
        "ncycles": len(cycles),
        "cycles": [tuple(c) for c in cycles],
        "unmatched": [i for i in range(n)
                      if i not in used],
        "pairs": n,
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
            err("kidneyx: %s ماتریس متناهی است" % name)
        return [[float(x) for x in row]
                for row in np.atleast_2d(arr)]

    def kidneyx_fn(it, a):
        if len(a) not in (1, 2):
            err("kidneyx یک یا دو ورودی می‌خواهد: "
                "[total, matched, ncycles, cycles] = "
                "kidneyx(compat, maxCycle)")
        compat = as_matrix(a[0], "compat")
        max_cycle = 3
        if len(a) == 2:
            rows = as_matrix(a[1], "maxCycle")
            if len(rows) != 1 or len(rows[0]) != 1:
                err("kidneyx: maxCycle عدد است")
            max_cycle = rows[0][0]
        try:
            r = solve_kidneyx(compat, max_cycle)
        except ValueError as exc:
            err("kidneyx: %s" % exc)
        width = int(max_cycle)
        cycles = np.zeros((r["ncycles"], width))
        for i, cyc in enumerate(r["cycles"]):
            for j, pair in enumerate(cyc):
                cycles[i, j] = pair + 1
        return multi_out(it, [
            np.array([[float(r["total"])]]),
            np.array([[float(r["matched"])]]),
            np.array([[float(r["ncycles"])]]),
            cycles,
        ])

    cat = "مهندسی صنایع"
    return {
        "kidneyx": (kidneyx_fn,
                    "[total, matched, ncycles, "
                    "cycles] = kidneyx(compat, "
                    "maxCycle)\n"
                    "تبادل دقیق کلیه (kidney "
                    "exchange): هر بیمار اهداکنندهٔ "
                    "همراه ناسازگار دارد، پس کدام "
                    "جفت‌های بیمارـاهداکننده در "
                    "چرخه‌های جهت‌دار مبادله کنند — "
                    "اهداکنندهٔ هر جفت به بیمار جفت "
                    "بعدی می‌دهد — تا مجموع اولویت "
                    "پیوند بیشینه شود، وقتی هر چرخه "
                    "باید هم‌زمان عمل شود و از این رو "
                    "سقف طول دارد؟ compat ماتریس "
                    "جفت در جفت است: compat(i, j) "
                    "مثبت یعنی اهداکنندهٔ جفت i با "
                    "بیمار جفت j سازگار است و مقدارش "
                    "وزن اولویت آن پیوند است و صفر "
                    "یعنی ناسازگار؛ قطر صفر است. "
                    "maxCycle سقف طول چرخه است، ۲ تا "
                    "۵ و پیش‌فرض ۳، سقف معمول اتاق "
                    "عمل. هدف نخست مجموع وزن است و "
                    "دوم شمار پیوندها. total مجموع "
                    "وزن، matched شمار بیماران "
                    "پیوندشده، ncycles شمار چرخه‌ها و "
                    "cycles ماتریسی است که هر سطرش یک "
                    "چرخه به ترتیب اهداست و با صفر "
                    "پر شده است. درس تعریف‌کننده: جفت "
                    "سوم جایی است که پیوندها آنجایند "
                    "— تبادل فقط‌جفتی نیمی از "
                    "بیماران را جا می‌گذارد و قاعدهٔ "
                    "حریصانهٔ بهترین چرخهٔ نخست از "
                    "هر چرخهٔ بهینه یک جفت می‌دزدد و "
                    "سه بیمار را بی‌پیوند می‌گذارد؛ "
                    "چرخه تصمیم بسته‌بندی است، نه "
                    "رتبه‌بندی. حل دقیق برنامه‌ریزی "
                    "پویا بر زیرمجموعه‌های جفت‌هاست، "
                    "تا ۱۶ جفت و چرخهٔ ۵تایی، و ورودی "
                    "نادرست خطای نام‌دار می‌دهد، نه "
                    "تقریب خاموش.\n"
                    "مثال: [total, matched] = "
                    "kidneyx([0 10 0; 0 0 10; "
                    "10 0 0], 3);",
                    (-2, 4), cat),
    }
