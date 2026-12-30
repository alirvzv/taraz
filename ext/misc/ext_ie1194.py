"""Step 1194 (IE depth): greenwave -- exact
two-way arterial signal offset coordination
(MAXBAND-style bandwidth maximisation).

The course set holds ambulance location, berth
allocation and fleet assignment but never the
question an arterial signal engineer opens a
retiming study with: five signalised
intersections share one cycle, so what offset
(start of green) should each controller carry so
that a platoon can ride a green wave in BOTH
directions at once?  The defining lesson is that
one-way synchronisation is not a two-way plan:
offsets set to perfect the outbound progression
(the planner's greedy rule, each green starting
exactly when the outbound platoon arrives) give
the full 22 s outbound band and strand the
inbound platoon at 12 s, total 34 s, while the
exact optimum keeps the outbound band whole at
22 s and lifts the inbound band to 20 s, total
42 s, by shifting only the last two offsets
8 s earlier than the greedy rule sets them.
Same-clock offsets (every controller starting
green together) give no band at all.  An offset
is a two-direction decision, not a one-direction
alignment.

Model: cycle is the common cycle length in whole
seconds (offsets are set in whole seconds, so
the search grid is exact for the stated model);
greens(i) is the arterial green duration at
intersection i, the same green serving both
directions; travelOut(i) and travelIn(i) are
the platoon travel times on link i outbound
(i to i+1) and inbound (i+1 to i), so the two
directions may differ by grade or speed.  The
bandwidth in one direction is the widest time
window whose platoon passes every intersection
inside its green; the objective is the weighted
sum of the two bandwidths, weights defaulting
to [1 1] and set to favour the peak direction
when the flows are unbalanced.  All data in the
course instance are synthetic and stated in the
note; travel times are modelling inputs at the
progression speed, not measured claims.  Queue
clearance, turning traffic, pedestrian phases
and cycle-by-cycle actuated control belong to
later stages and are outside the model.
Malformed input is a named error, never a
silent approximation.

Method: exact branch and bound over whole-second
offsets with the first offset fixed at zero
(shifting every offset by a constant rotates
both bands without changing their widths).  A
direction's band is the intersection of its
green arcs on the cycle circle, kept as a list
of intervals with wrap-around width; adding an
intersection can only shrink each partial band,
so the weighted sum of the two partial widths
is an upper bound and prunes the search.  The
incumbent comes from same-clock, outbound-greedy
and inbound-greedy offsets, each polished by
coordinate ascent; exactness rests on the bound,
not on the incumbent.  Capped at 6 intersections
and a 90 s cycle.  The guard test certifies the
optimum independently: a mixed-integer program
(SciPy/HiGHS, MAXBAND-style loop integers with a
band-active binary per direction) for the course
instance and its scenarios, plus exhaustive
enumeration on seeded small instances, sharing
no code with this solver's interval search.
"""


_MAX_INTERSECTIONS = 6
_MAX_CYCLE = 90
_MAX_NODES = 2000000
_EPS = 1e-9


def _finite(v):
    return v == v and v not in (float("inf"),
                                 float("-inf"))


def _validate(cycle, greens, travel_out,
              travel_in, weights):
    c = float(cycle)
    if not _finite(c) or c != int(c):
        raise ValueError("cycle is a whole number "
                         "of seconds")
    c = int(c)
    if c < 2 or c > _MAX_CYCLE:
        raise ValueError("cycle is between 2 and "
                         "%d seconds" % _MAX_CYCLE)
    g = [float(x) for x in greens]
    n = len(g)
    if n < 2:
        raise ValueError("greens names at least "
                         "two intersections")
    if n > _MAX_INTERSECTIONS:
        raise ValueError(
            "exact green wave is capped at %d "
            "intersections" % _MAX_INTERSECTIONS)
    for x in g:
        if not _finite(x) or x <= 0 or x > c:
            raise ValueError(
                "each green is positive and no "
                "longer than the cycle")
    travels = []
    for name, seq in (("travelOut", travel_out),
                      ("travelIn", travel_in)):
        t = [float(x) for x in seq]
        if len(t) != n - 1:
            raise ValueError(
                "%s holds one travel time per "
                "link, %d for %d intersections"
                % (name, n - 1, n))
        for x in t:
            if not _finite(x) or x < 0:
                raise ValueError(
                    "%s times are nonnegative"
                    % name)
        travels.append(t)
    w = [float(x) for x in weights]
    if len(w) != 2:
        raise ValueError("weights is [wOut wIn]")
    for x in w:
        if not _finite(x) or x <= 0:
            raise ValueError("weights are positive")
    return c, g, travels[0], travels[1], w


def _arc(start, length, cycle):
    """Green arc on the cycle circle as intervals
    inside [0, cycle]; a wrapping arc is two."""
    a = start % cycle
    if a + length <= cycle:
        return [(a, a + length)]
    return [(a, cycle), (0.0, a + length - cycle)]


def _intersect(left, right):
    out = []
    for l1, r1 in left:
        for l2, r2 in right:
            lo = max(l1, l2)
            hi = min(r1, r2)
            if hi > lo:
                out.append((lo, hi))
    return out


def _width(intervals, cycle):
    """Widest contained window; pieces touching
    both 0 and cycle join across the wrap."""
    best = 0.0
    head = None
    tail = None
    for lo, hi in intervals:
        if hi - lo > best:
            best = hi - lo
        if lo == 0.0:
            head = hi
        if hi == cycle:
            tail = lo
    if head is not None and tail is not None \
            and len(intervals) > 1:
        best = max(best, head + cycle - tail)
    return best


def solve_greenwave(cycle, greens, travel_out,
                    travel_in, weights=(1.0, 1.0)):
    """Exact maximum weighted two-way bandwidth.

    Returns dict: total (weighted bandwidth),
    band_out, band_in, offsets (whole seconds,
    first fixed at 0), intersections.  Ties keep
    the first optimum the stated search finds, so
    the answer is deterministic.  Raises
    ValueError on bad input."""
    cycle, greens, travel_out, travel_in, weights = \
        _validate(cycle, greens, travel_out,
                  travel_in, weights)
    n = len(greens)
    # Cumulative platoon arrival phases: outbound
    # from intersection 0, inbound from the last.
    out_phase = [0.0]
    for t in travel_out:
        out_phase.append(out_phase[-1] + t)
    in_phase = [0.0] * n
    for i in range(n - 2, -1, -1):
        in_phase[i] = in_phase[i + 1] + travel_in[i]

    def bands(offsets):
        io = [(0.0, float(cycle))]
        ii = [(0.0, float(cycle))]
        for i in range(n):
            io = _intersect(io, _arc(
                offsets[i] - out_phase[i],
                greens[i], cycle))
            ii = _intersect(ii, _arc(
                offsets[i] - in_phase[i],
                greens[i], cycle))
        return (_width(io, cycle),
                _width(ii, cycle))

    best = {"total": None, "offsets": None,
            "bands": None}

    def consider(offsets):
        bo, bi = bands(offsets)
        total = weights[0] * bo + weights[1] * bi
        if best["total"] is None \
                or total > best["total"] + _EPS:
            best["total"] = total
            best["offsets"] = list(offsets)
            best["bands"] = (bo, bi)
        return total

    # Incumbents: same-clock, one-way greedy each
    # way, each polished by coordinate ascent.
    starts = [
        [0] * n,
        [int(t % cycle) for t in out_phase],
        [int(t % cycle) for t in in_phase],
    ]
    # Greedy starts must sit on the whole-second
    # grid; floor is the stated rule when a travel
    # time is fractional.
    starts[1][0] = 0
    starts[2][0] = 0
    for start in starts:
        offsets = list(start)
        current = consider(offsets)
        improved = True
        while improved:
            improved = False
            for i in range(1, n):
                for v in range(cycle):
                    if v == offsets[i]:
                        continue
                    old = offsets[i]
                    offsets[i] = v
                    value = consider(offsets)
                    if value > current + _EPS:
                        current = value
                        improved = True
                    else:
                        offsets[i] = old

    nodes = [0]

    def dfs(i, io, ii, offsets):
        nodes[0] += 1
        if nodes[0] > _MAX_NODES:
            raise ValueError(
                "exact green wave search exceeded "
                "its node cap; shorten the cycle "
                "or drop an intersection")
        if weights[0] * _width(io, cycle) \
                + weights[1] * _width(ii, cycle) \
                <= best["total"] + _EPS:
            return
        if i == n:
            consider(offsets)
            return
        for v in range(cycle):
            jo = _intersect(io, _arc(
                v - out_phase[i], greens[i], cycle))
            ji = _intersect(ii, _arc(
                v - in_phase[i], greens[i], cycle))
            if weights[0] * _width(jo, cycle) \
                    + weights[1] * _width(ji, cycle) \
                    <= best["total"] + _EPS:
                continue
            offsets.append(v)
            dfs(i + 1, jo, ji, offsets)
            offsets.pop()

    dfs(1,
        _arc(-out_phase[0], greens[0], cycle),
        _arc(-in_phase[0], greens[0], cycle),
        [0])
    return {
        "total": best["total"],
        "band_out": best["bands"][0],
        "band_in": best["bands"][1],
        "offsets": best["offsets"],
        "intersections": n,
    }


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(msg)

    def as_vector(v, name):
        arr = H["as_array"](v)
        if isinstance(arr, str) \
                or not isinstance(arr, np.ndarray) \
                or np.iscomplexobj(arr) \
                or not np.all(np.isfinite(arr)):
            err("greenwave: %s بردار متناهی است"
                % name)
        return [float(x)
                for x in np.atleast_1d(arr).ravel()]

    def greenwave_fn(it, a):
        if len(a) not in (4, 5):
            err("greenwave چهار یا پنج ورودی "
                "می‌خواهد: [total, bandOut, "
                "bandIn, offsets] = greenwave("
                "cycle, greens, travelOut, "
                "travelIn, weights)")
        cycle = as_vector(a[0], "cycle")
        if len(cycle) != 1:
            err("greenwave: cycle عدد است")
        greens = as_vector(a[1], "greens")
        travel_out = as_vector(a[2], "travelOut")
        travel_in = as_vector(a[3], "travelIn")
        weights = (1.0, 1.0)
        if len(a) == 5:
            weights = as_vector(a[4], "weights")
        try:
            r = solve_greenwave(cycle[0], greens,
                                travel_out, travel_in,
                                weights)
        except ValueError as exc:
            err("greenwave: %s" % exc)
        return multi_out(it, [
            np.array([[float(r["total"])]]),
            np.array([[float(r["band_out"])]]),
            np.array([[float(r["band_in"])]]),
            np.array([[float(x)
                       for x in r["offsets"]]]),
        ])

    cat = "مهندسی صنایع"
    return {
        "greenwave": (greenwave_fn,
                      "[total, bandOut, bandIn, "
                      "offsets] = greenwave(cycle, "
                      "greens, travelOut, travelIn, "
                      "weights)\n"
                      "هماهنگی دقیق آفست چراغ‌های "
                      "شریانی دوطرفه (green wave): "
                      "پنج تقاطع چراغ‌دار یک چرخهٔ "
                      "مشترک دارند، پس آفست هر "
                      "کنترلر — آغاز سبز — چه باشد "
                      "تا دستهٔ خودرو در هر دو جهت "
                      "موج سبز سوار شود؟ cycle طول "
                      "چرخهٔ مشترک به ثانیهٔ کامل "
                      "است و آفست‌ها بر همان شبکهٔ "
                      "ثانیه‌ای جست‌وجو می‌شوند؛ "
                      "greens(i) مدت سبز شریانی "
                      "تقاطع i است که هر دو جهت را "
                      "خدمت می‌دهد؛ travelOut(i) و "
                      "travelIn(i) زمان سفر دسته "
                      "روی پیوند i در جهت رفت و "
                      "برگشت‌اند و می‌توانند نابرابر "
                      "باشند. پهنای باند هر جهت "
                      "پهن‌ترین پنجره‌ای است که "
                      "دسته‌اش از همهٔ تقاطع‌ها در "
                      "سبز می‌گذرد و هدف مجموع "
                      "وزن‌دار دو پهناست؛ weights "
                      "پیش‌فرض [1 1] است و برای "
                      "جهت اوج سنگین‌تر می‌شود. "
                      "total مجموع وزن‌دار، bandOut "
                      "و bandIn پهنای دو جهت و "
                      "offsets آفست‌های ثانیه‌ای‌اند "
                      "که نخستینشان صفر ثابت است. "
                      "درس تعریف‌کننده: هم‌زمان‌سازی "
                      "یک‌جهته برنامهٔ دوطرفه نیست "
                      "— آفست حریصانهٔ رفت باند رفت "
                      "را کامل می‌گیرد و برگشت را "
                      "جا می‌گذارد، حال آن‌که بهینهٔ "
                      "دقیق همان باند رفت را نگه "
                      "می‌دارد و برگشت را بالا "
                      "می‌کشد. حل دقیق شاخه‌وکران بر "
                      "آفست‌های ثانیه‌ای است، تا ۶ "
                      "تقاطع و چرخهٔ ۹۰ ثانیه‌ای، و "
                      "ورودی نادرست خطای نام‌دار "
                      "می‌دهد، نه تقریب خاموش.\n"
                      "مثال: [total, bandOut, "
                      "bandIn] = greenwave(20, "
                      "[10 10 10], [10 10], "
                      "[10 10]);",
                      (-2, 4), cat),
    }
