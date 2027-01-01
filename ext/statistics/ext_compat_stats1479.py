# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف نام‌بردهٔ پایان گام ۱۴۷۸ را می‌بندد:
# عمق نوع‌های controlchart. هسته charttype و rules و display را
# بی‌صدا می‌پذیرفت و برای هر نوعی همان آمار و حدود xbar را
# برمی‌گرداند (حتی 'bogus' و 'cusum') و گزینه‌های مستند unit و
# lambda و width و nsigma و mean و sigma عددی و limits و label
# و specs و آرگومان group را با «گزینهٔ ناشناخته» رد می‌کرد و
# controlrules اصلاً تعریف‌نشده بود.
"""Step 1479 (Lane 2, vertical toolbox depth): controlchart
chart-type depth plus controlrules.

Probe witness before this module (mr.run_source, tree at step
1478): controlchart(X,'charttype',t) returned the identical
xbar stats struct for t in p/np/u/c/ewma/cusum/r/s/i/mr/ma and
even 'bogus'; 'unit', 'lambda', 'width', 'nsigma', 'mean',
numeric 'sigma', 'limits', 'label' and 'specs' all errored as
unknown options; the documented group argument errored; and
controlrules was undefined.  The fixed corpus was re-measured
first on the same tree: 144/144 (11 domains in parallel).
Guard: tests/statistics/test_vertical1479.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1479 sorts after _stats1478, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched.

Documented semantics (MathWorks controlchart/controlrules
reference; no MATLAB code copied):
- charttype one of 'xbar','s','r','ewma' (subgroup variables),
  'i','mr','ma' (individuals), 'p','np' (proportion/number
  defective, 'unit' required), 'u','c' (defects per unit /
  count of defects, 'unit' default 1), or a cell array of
  compatible types from one of those four sets.  'chart' is
  the documented example alias.  There is no 'cusum' chart
  type in controlchart.
- controlchart(x,group): consecutive equal group values form
  subgroups of possibly different sizes; with a matrix X the
  group only labels rows.
- 'mean' fixes the process mean (the p parameter for p/np,
  mean defects per unit for u/c, mu otherwise); [] estimates.
  'sigma' is a positive value or 'std' (default) / 'range' /
  'variance' estimation; for i/mr/ma the estimate is always
  from moving ranges of 'width' (default 5).  'nsigma' is the
  limit width in standard errors (default 3), 'lambda' the
  EWMA weight (default 0.4), 'limits' a [lcl cl ucl] vector
  for a single chart, 'label' one label per subgroup,
  'display' 'on'/'off', 'specs' specification limits.
- stats fields follow the documented selection: mean/std/
  range/n/mu/sigma for subgroup variables, i/ma/mr/n/mu/sigma
  for individuals, count/n/p for p/np and count/n/m for u/c.
  plotdata has one record per chart with pts/cl/lcl/ucl/se/
  n/ooc; a field that is constant across points is a scalar,
  otherwise a column vector.  No figure is drawn.
- 'rules' names Western Electric (we1..we8, 'we') or Nelson
  (n1..n8, 'n') rules; they apply to level charts (xbar, i,
  c, u, p, np), not to r/s or moving-statistic charts, and a
  point is out of control when it is outside the limits or
  violates a rule.  controlrules(rules,pts,cl,se) returns the
  logical violation matrix, one column per rule; a point is
  marked only when it is one of the points violating the
  rule, and NaN points never violate.

Chart formulas are the standard Shewhart ones (Montgomery):
xbar mu +/- k sigma/sqrt(n); s centre c4(n) sigma with
se sigma sqrt(1-c4(n)^2); r centre d2(n) sigma with
se d3(n) sigma; EWMA z_i = lambda xbar_i + (1-lambda)
z_{i-1}, z_0 = mu, with exact Var(z_i) recursion; i mu +/-
k sigma; mr window range with centre d2(width) sigma and
se d3(width) sigma; ma window mean with se sigma/sqrt(width);
p pbar +/- k sqrt(pbar(1-pbar)/unit); np unit pbar +/-
k sqrt(unit pbar(1-pbar)); u mbar +/- k sqrt(mbar/unit);
c mbar unit +/- k sqrt(mbar unit).  Lower limits of
nonnegative statistics are clipped at 0 (p also at 1 above).

Honest remainder (MATLAB is not on this machine): which stats
fields each type carries beyond the documented list, scalar
vs vector shape of constant plotdata fields, the varying-
subgroup-size sigma weighting (plain mean of per-subgroup
estimates), ma/mr head points (NaN until the window fills),
limit clipping, and exact error texts are stated assumptions,
not verified facts.  'parent' (an axes handle) raises a named
error because there are no axes here.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    # Gholam: ثابت‌های نمودار کنترل (جدول Montgomery)؛ d2 همان
    # جدول هسته است و d3 کنارش می‌نشیند تا حدود r و mr از se
    # واقعی بیایند، نه از تقریب.
    D2 = {2: 1.128, 3: 1.693, 4: 2.059, 5: 2.326, 6: 2.534,
          7: 2.704, 8: 2.847, 9: 2.970, 10: 3.078, 11: 3.173,
          12: 3.258, 13: 3.336, 14: 3.407, 15: 3.472}
    D3 = {2: 0.853, 3: 0.888, 4: 0.880, 5: 0.864, 6: 0.848,
          7: 0.833, 8: 0.820, 9: 0.808, 10: 0.797, 11: 0.787,
          12: 0.778, 13: 0.770, 14: 0.763, 15: 0.756}

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def numeric(v):
        if text_of(v) is not None or isinstance(
                v, (StructArray, CellArray)):
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def scalar(v):
        a = numeric(v)
        if a is None or a.size != 1:
            return None
        return float(a.ravel()[0])

    def text(v):
        t = v if isinstance(v, str) else text_of(v)
        return str(t).strip() if t is not None else None

    def cell_texts(v):
        if not isinstance(v, CellArray):
            return None
        out = []
        for row in v.data:
            for item in row:
                t = text(item)
                if t is None:
                    return None
                out.append(t)
        return out

    def col(v):
        return np.asarray(v, dtype=float).reshape(-1, 1)

    def maybe_scalar(v):
        a = np.asarray(v, dtype=float).ravel()
        if a.size and np.all(a == a[0]):
            return np.array([[float(a[0])]])
        return col(a)

    def c4(n):
        return math.sqrt(2.0 / (n - 1)) * math.gamma(n / 2.0) \
            / math.gamma((n - 1) / 2.0)

    # ------------------------------------------------------ rules
    WE = ["we%d" % i for i in range(1, 9)]
    NELSON = ["n%d" % i for i in range(1, 9)]

    def expand_rules(name, v):
        names = cell_texts(v)
        if names is None:
            t = text(v)
            names = [t] if t is not None else None
        if not names:
            err(name, "rules نام قانون یا سل‌آرایهٔ نام‌ها باشد: "
                      "'we1' تا 'we8'، 'we'، 'n1' تا 'n8' یا 'n'")
        out = []
        for raw in names:
            key = raw.strip().lower()
            if key == "we":
                out.extend(WE)
            elif key == "n":
                out.extend(NELSON)
            elif key in WE or key in NELSON:
                out.append(key)
            else:
                err(name, f"قانون ناشناخته {raw!r}؛ قانون‌ها "
                          "'we1' تا 'we8' و 'n1' تا 'n8' و "
                          "'we' و 'n' هستند")
        return out

    def rule_marks(rule, pts, cl, se):
        # Gholam: فقط نقطه‌هایی علامت می‌خورند که خودشان جزو
        # نقض‌اند؛ NaN هیچ‌وقت نقض نیست.
        z = (pts - cl) / se
        m = len(pts)
        marks = np.zeros(m, dtype=bool)

        def windows(width):
            for start in range(0, m - width + 1):
                yield start, slice(start, start + width)

        def count_rule(width, need, cond):
            for start, sl in windows(width):
                hit = cond(sl)
                if hit.sum() >= need:
                    idx = np.arange(start, start + width)[hit]
                    marks[idx] = True

        def all_rule(width, cond):
            for start, sl in windows(width):
                if np.all(cond(sl)):
                    marks[sl] = True

        if rule == "we1":
            marks = z > 3
        elif rule == "we5":
            marks = z < -3
        elif rule == "we2":
            count_rule(3, 2, lambda sl: z[sl] > 2)
        elif rule == "we6":
            count_rule(3, 2, lambda sl: z[sl] < -2)
        elif rule == "we3":
            count_rule(5, 4, lambda sl: z[sl] > 1)
        elif rule == "we7":
            count_rule(5, 4, lambda sl: z[sl] < -1)
        elif rule == "we4":
            all_rule(8, lambda sl: z[sl] > 0)
        elif rule == "we8":
            all_rule(8, lambda sl: z[sl] < 0)
        elif rule == "n1":
            marks = np.abs(z) > 3
        elif rule == "n2":
            all_rule(9, lambda sl: z[sl] > 0)
            all_rule(9, lambda sl: z[sl] < 0)
        elif rule == "n3":
            for start, sl in windows(6):
                d = np.diff(pts[sl])
                if np.all(d > 0) or np.all(d < 0):
                    marks[sl] = True
        elif rule == "n4":
            for start, sl in windows(14):
                d = np.diff(pts[sl])
                if np.all(d != 0) and np.all(
                        np.sign(d[1:]) == -np.sign(d[:-1])):
                    marks[sl] = True
        elif rule == "n5":
            count_rule(3, 2, lambda sl: np.abs(z[sl]) > 2)
            # Gholam: n5 هم‌طرف می‌خواهد؛ شمارش مطلق بالا را
            # با دو شمارش یک‌طرفه جایگزین کن.
            marks = np.zeros(m, dtype=bool)
            count_rule(3, 2, lambda sl: z[sl] > 2)
            count_rule(3, 2, lambda sl: z[sl] < -2)
        elif rule == "n6":
            count_rule(5, 4, lambda sl: z[sl] > 1)
            count_rule(5, 4, lambda sl: z[sl] < -1)
        elif rule == "n7":
            all_rule(15, lambda sl: np.abs(z[sl]) < 1)
        elif rule == "n8":
            all_rule(8, lambda sl: np.abs(z[sl]) > 1)
        return np.asarray(marks, dtype=bool)

    def h_controlrules(it, args, requested):
        if len(args) != 4:
            err("controlrules",
                "controlrules(rules, pts, cl, se) چهار آرگومان "
                "می‌گیرد")
        rules = expand_rules("controlrules", args[0])
        pts_a = numeric(args[1])
        if pts_a is None or pts_a.size == 0 \
                or 1 not in pts_a.shape:
            err("controlrules", "pts بردار عددی ناتهی باشد")
        pts = pts_a.ravel(order="F")
        m = len(pts)

        def broadcast(v, what):
            a = numeric(v)
            if a is None or a.size == 0 or 1 not in a.shape:
                err("controlrules", f"{what} اسکالر یا بردار "
                                    "هم‌طول pts باشد")
            a = a.ravel(order="F")
            if a.size == 1:
                return np.full(m, float(a[0]))
            if a.size != m:
                err("controlrules", f"{what} اسکالر یا بردار "
                                    "هم‌طول pts باشد")
            return a

        cl = broadcast(args[2], "cl")
        se = broadcast(args[3], "se")
        if np.any(se <= 0):
            err("controlrules", "se مثبت باشد")
        cols = [rule_marks(r, pts, cl, se) for r in rules]
        return np.column_stack(cols)

    # ------------------------------------------------- controlchart
    SETS = ({"xbar", "s", "r", "ewma"}, {"i", "mr", "ma"},
            {"p", "np"}, {"u", "c"})
    LEVEL = {"xbar", "i", "c", "u", "p", "np"}

    def parse_types(v):
        names = cell_texts(v)
        if names is None:
            t = text(v)
            names = [t] if t is not None else None
        if not names:
            err("controlchart",
                "charttype نام نوع یا سل‌آرایهٔ نوع‌های سازگار "
                "باشد")
        types = []
        for raw in names:
            key = raw.strip().lower()
            if key == "cusum":
                err("controlchart",
                    "'cusum' نوع نمودار controlchart نیست؛ "
                    "نوع‌ها xbar و s و r و ewma و i و mr و ma "
                    "و p و np و u و c هستند")
            if not any(key in s for s in SETS):
                err("controlchart",
                    f"نوع نمودار ناشناخته {raw!r}؛ نوع‌ها xbar "
                    "و s و r و ewma و i و mr و ma و p و np و "
                    "u و c هستند")
            if key not in types:
                types.append(key)
        if not any(set(types) <= s for s in SETS):
            err("controlchart",
                "نوع‌های چندگانه باید از یک مجموعهٔ سازگار "
                "باشند: {xbar,s,r,ewma} یا {i,mr,ma} یا "
                "{p,np} یا {u,c}")
        return types

    def subgroups(x, group):
        """Return (list of subgroup arrays, is_matrix)."""
        if group is None:
            if min(x.shape) == 1:
                return [np.array([v]) for v in x.ravel(
                    order="F")], False
            return [row.copy() for row in x], True
        g_texts = cell_texts(group)
        g_num = numeric(group)
        if min(x.shape) > 1:
            # Gholam: با ماتریس، group فقط برچسب سطرهاست.
            glen = len(g_texts) if g_texts is not None else (
                g_num.size if g_num is not None else -1)
            if glen not in (0, x.shape[0]):
                err("controlchart",
                    "group با ماتریس X یک برچسب برای هر سطر "
                    "می‌خواهد")
            return [row.copy() for row in x], True
        vals = x.ravel(order="F")
        if g_texts is not None:
            keys = g_texts
        elif g_num is not None and g_num.size:
            if 1 not in g_num.shape:
                err("controlchart", "group بردار باشد")
            keys = list(g_num.ravel(order="F"))
        elif g_num is not None and g_num.size == 0:
            return [np.array([v]) for v in vals], False
        else:
            err("controlchart",
                "group بردار عددی یا سل‌آرایهٔ رشته‌ای هم‌طول "
                "x باشد")
        if len(keys) != len(vals):
            err("controlchart", "group هم‌طول x باشد")
        groups = []
        start = 0
        for i in range(1, len(vals) + 1):
            if i == len(vals) or keys[i] != keys[start]:
                groups.append(vals[start:i].copy())
                start = i
        return groups, False

    def plot_record(pts, cl, se, nvec, k, rules, floor=None,
                    ceil=None, limits=None):
        pts = np.asarray(pts, dtype=float).ravel()
        cl = np.broadcast_to(np.asarray(cl, dtype=float),
                             pts.shape).astype(float).copy()
        se = np.broadcast_to(np.asarray(se, dtype=float),
                             pts.shape).astype(float).copy()
        ucl = cl + k * se
        lcl = cl - k * se
        if floor is not None:
            lcl = np.maximum(lcl, floor)
        if ceil is not None:
            ucl = np.minimum(ucl, ceil)
        if limits is not None:
            lcl = np.full(pts.shape, limits[0])
            cl = np.full(pts.shape, limits[1])
            ucl = np.full(pts.shape, limits[2])
        ooc = (pts > ucl) | (pts < lcl)
        ooc = np.where(np.isnan(pts), False, ooc)
        for rule in rules:
            ooc = ooc | rule_marks(rule, pts, cl, se)
        fields = {"pts": col(pts), "cl": maybe_scalar(cl),
                  "lcl": maybe_scalar(lcl),
                  "ucl": maybe_scalar(ucl),
                  "se": maybe_scalar(se),
                  "n": maybe_scalar(nvec),
                  "ooc": np.asarray(ooc, dtype=bool)
                  .reshape(-1, 1)}
        return fields

    def h_controlchart(it, args, requested):
        if not args:
            err("controlchart",
                "controlchart(X) ماتریس زیرگروه یا بردار "
                "اندازه‌گیری می‌خواهد")
        x = numeric(args[0])
        if x is None or x.size == 0 \
                or not np.all(np.isfinite(x)):
            err("controlchart",
                "X ماتریس یا بردار حقیقی متناهی است و سطرهایش "
                "زیرگروه‌اند")
        rest = list(args[1:])
        group = None
        if rest and text(rest[0]) is None:
            group = rest.pop(0)
        if len(rest) % 2:
            err("controlchart",
                "گزینه‌ها جفت نام-مقدارند: controlchart(X, "
                "'charttype', 'r')")
        opt = {}
        known = {"charttype", "chart", "display", "label",
                 "lambda", "limits", "mean", "nsigma", "parent",
                 "rules", "sigma", "specs", "unit", "width"}
        for i in range(0, len(rest), 2):
            key = text(rest[i])
            if key is None:
                err("controlchart", "نام گزینه رشته است")
            key = key.lower()
            if key not in known:
                err("controlchart", f"گزینهٔ ناشناخته "
                                    f"{rest[i]!r}")
            opt[key] = rest[i + 1]
        if "parent" in opt:
            err("controlchart",
                "'parent' دستگیرهٔ محور می‌خواهد و این‌جا "
                "محوری نیست؛ خروجی plotdata داده‌ای است")
        types = parse_types(opt.get("charttype",
                                    opt.get("chart", "xbar")))
        family = next(s for s in SETS if set(types) <= s)
        if "display" in opt:
            disp = text(opt["display"])
            if disp is None or disp.lower() not in ("on", "off"):
                err("controlchart",
                    "display برابر 'on' یا 'off' است")
        k = 3.0
        if "nsigma" in opt:
            k = scalar(opt["nsigma"])
            if k is None or not math.isfinite(k) or k <= 0:
                err("controlchart", "nsigma اسکالر مثبت باشد")
        mean_given = None
        if "mean" in opt:
            a = numeric(opt["mean"])
            if a is not None and a.size == 0:
                mean_given = None
            else:
                mean_given = scalar(opt["mean"])
                if mean_given is None \
                        or not math.isfinite(mean_given):
                    err("controlchart",
                        "mean اسکالر متناهی یا [] برای برآورد "
                        "باشد")
        limits = None
        if "limits" in opt:
            a = numeric(opt["limits"])
            if a is None or a.size != 3 \
                    or not np.all(np.isfinite(a)):
                err("controlchart",
                    "limits بردار سه‌عنصری [lcl cl ucl] باشد")
            limits = [float(v) for v in a.ravel(order="F")]
            if not limits[0] <= limits[1] <= limits[2]:
                err("controlchart",
                    "limits باید lcl <= cl <= ucl باشد")
            if len(types) > 1:
                err("controlchart",
                    "limits با چند نوع نمودار مجاز نیست")
        if "specs" in opt:
            a = numeric(opt["specs"])
            if a is None or a.size != 2:
                err("controlchart",
                    "specs بردار [LSL USL] باشد")
            lo, hi = [float(v) for v in a.ravel(order="F")]
            if math.isnan(lo) or math.isnan(hi) or not lo < hi:
                err("controlchart", "LSL باید از USL کوچک‌تر "
                                    "باشد")
        rules = []
        if "rules" in opt:
            rules = expand_rules("controlchart", opt["rules"])
            if not any(t in LEVEL for t in types):
                err("controlchart",
                    "rules فقط روی نمودارهای سطح (xbar و i و "
                    "c و u و p و np) اعمال می‌شود، نه r و s "
                    "و ma و mr و ewma")
        lam = 0.4
        if "lambda" in opt:
            if "ewma" not in types:
                err("controlchart",
                    "lambda فقط برای نمودار ewma است")
            lam = scalar(opt["lambda"])
            if lam is None or not 0 < lam <= 1:
                err("controlchart", "lambda بین صفر و یک باشد")
        width = 5
        if "width" in opt:
            if family is not SETS[1]:
                err("controlchart",
                    "width فقط برای نمودارهای i و mr و ma است")
            w = scalar(opt["width"])
            if w is None or w != int(w) or w < 2:
                err("controlchart",
                    "width عدد صحیح دست‌کم ۲ باشد")
            width = int(w)
        sigma_given = None
        sigma_method = "std"
        if "sigma" in opt:
            t = text(opt["sigma"])
            if t is not None:
                sigma_method = t.lower()
                if sigma_method not in ("std", "range",
                                        "variance"):
                    err("controlchart",
                        "sigma مقدار مثبت یا 'std' یا 'range' "
                        "یا 'variance' است")
            else:
                sigma_given = scalar(opt["sigma"])
                if sigma_given is None \
                        or not math.isfinite(sigma_given) \
                        or sigma_given <= 0:
                    err("controlchart",
                        "sigma مقدار مثبت یا 'std' یا 'range' "
                        "یا 'variance' است")

        def check_label(count):
            if "label" not in opt:
                return
            labels = cell_texts(opt["label"])
            if labels is None or len(labels) != count:
                err("controlchart",
                    "label سل‌آرایهٔ رشته‌ای با یک برچسب "
                    "برای هر زیرگروه باشد")

        def finish(stats_fields, records):
            plotdata = StructArray(
                ["pts", "cl", "lcl", "ucl", "se", "n", "ooc"],
                [records])
            stats = StructArray(list(stats_fields),
                                [[stats_fields]])
            return multi_out(it, [stats, plotdata])

        # -------------------------------------- attribute charts
        if family in (SETS[2], SETS[3]):
            if "sigma" in opt:
                err("controlchart",
                    "sigma برای نمودارهای وصفی p و np و u و c "
                    "معنا ندارد؛ پارامتر با 'mean' داده می‌شود")
            if min(x.shape) > 1:
                err("controlchart",
                    "برای نمودارهای وصفی X بردار شمارش هر "
                    "زیرگروه است")
            counts = x.ravel(order="F")
            if np.any(counts < 0):
                err("controlchart", "شمارش منفی نمی‌شود")
            check_label(len(counts))
            if "unit" in opt:
                ua = numeric(opt["unit"])
                if ua is None or ua.size == 0 \
                        or 1 not in ua.shape:
                    err("controlchart",
                        "unit اسکالر مثبت یا بردار هم‌طول X "
                        "باشد")
                unit = ua.ravel(order="F").astype(float)
                if unit.size == 1:
                    unit = np.full(len(counts), float(unit[0]))
                elif unit.size != len(counts):
                    err("controlchart",
                        "unit اسکالر مثبت یا بردار هم‌طول X "
                        "باشد")
                if np.any(unit <= 0) \
                        or not np.all(np.isfinite(unit)):
                    err("controlchart", "unit مثبت باشد")
            elif family is SETS[2]:
                err("controlchart",
                    "برای نمودارهای p و np گزینهٔ 'unit' "
                    "(شمار بازرسی‌شده) لازم است")
            else:
                unit = np.ones(len(counts))
            if family is SETS[2]:
                if np.any(counts > unit):
                    err("controlchart",
                        "شمار معیوب از unit بیشتر نمی‌شود")
                pbar = mean_given if mean_given is not None \
                    else float(counts.sum() / unit.sum())
                if not 0 < pbar < 1:
                    err("controlchart",
                        "p برآوردشده یا داده‌شده بین صفر و یک "
                        "باشد")
                stats_fields = {"count": col(counts),
                                "n": maybe_scalar(unit),
                                "p": np.array([[pbar]])}
                records = []
                for t in types:
                    if t == "p":
                        records.append(plot_record(
                            counts / unit, pbar,
                            np.sqrt(pbar * (1 - pbar) / unit),
                            unit, k, rules, floor=0.0,
                            ceil=1.0, limits=limits))
                    else:
                        records.append(plot_record(
                            counts, unit * pbar,
                            np.sqrt(unit * pbar * (1 - pbar)),
                            unit, k, rules, floor=0.0,
                            limits=limits))
                return finish(stats_fields, records)
            mbar = mean_given if mean_given is not None \
                else float(counts.sum() / unit.sum())
            if mbar <= 0:
                err("controlchart",
                    "میانگین نقص در واحد مثبت باشد")
            stats_fields = {"count": col(counts),
                            "n": maybe_scalar(unit),
                            "m": np.array([[mbar]])}
            records = []
            for t in types:
                if t == "u":
                    records.append(plot_record(
                        counts / unit, mbar,
                        np.sqrt(mbar / unit), unit, k, rules,
                        floor=0.0, limits=limits))
                else:
                    records.append(plot_record(
                        counts, mbar * unit,
                        np.sqrt(mbar * unit), unit, k, rules,
                        floor=0.0, limits=limits))
            return finish(stats_fields, records)

        if "unit" in opt:
            err("controlchart",
                "unit فقط برای نمودارهای وصفی p و np و u و "
                "c است")

        # ------------------------------------- individuals charts
        if family is SETS[1]:
            if min(x.shape) > 1:
                err("controlchart",
                    "برای نمودارهای i و mr و ma داده بردار "
                    "مشاهده‌های تکی است")
            vals = x.ravel(order="F")
            check_label(len(vals))
            if "sigma" in opt and sigma_given is None \
                    and sigma_method != "range":
                err("controlchart",
                    "برای i و mr و ma برآورد sigma همیشه از "
                    "دامنهٔ متحرک است؛ 'sigma' مقدار مثبت "
                    "باشد")
            mu = mean_given if mean_given is not None \
                else float(vals.mean())
            win_range = np.full(len(vals), np.nan)
            win_mean = np.full(len(vals), np.nan)
            for i in range(width - 1, len(vals)):
                window = vals[i - width + 1:i + 1]
                win_range[i] = window.max() - window.min()
                win_mean[i] = window.mean()
            if sigma_given is not None:
                sigma = sigma_given
            else:
                if width not in D2:
                    err("controlchart",
                        "width برای برآورد sigma از دامنهٔ "
                        "متحرک ۲ تا ۱۵ است")
                good = win_range[~np.isnan(win_range)]
                if good.size == 0:
                    err("controlchart",
                        "داده از width کوتاه‌تر است و sigma "
                        "برآورد نمی‌شود")
                sigma = float(good.mean() / D2[width])
            stats_fields = {"i": col(vals), "ma": col(win_mean),
                            "mr": col(win_range),
                            "n": np.array([[1.0]]),
                            "mu": np.array([[mu]]),
                            "sigma": np.array([[sigma]])}
            records = []
            for t in types:
                if t == "i":
                    records.append(plot_record(
                        vals, mu, sigma, np.ones(len(vals)),
                        k, rules, limits=limits))
                elif t == "mr":
                    if width not in D2:
                        err("controlchart",
                            "width برای نمودار mr ‏۲ تا ۱۵ است")
                    records.append(plot_record(
                        win_range, D2[width] * sigma,
                        D3[width] * sigma,
                        np.full(len(vals), float(width)), k,
                        [], floor=0.0, limits=limits))
                else:
                    se = np.where(np.isnan(win_mean), np.nan,
                                  sigma / math.sqrt(width))
                    records.append(plot_record(
                        win_mean, mu, se,
                        np.full(len(vals), float(width)), k,
                        [], limits=limits))
            return finish(stats_fields, records)

        # --------------------------------------- subgroup variables
        groups, _is_matrix = subgroups(x, group)
        check_label(len(groups))
        means = np.array([g.mean() for g in groups])
        stds = np.array([g.std(ddof=1) if len(g) > 1 else 0.0
                         for g in groups])
        ranges = np.array([g.max() - g.min() for g in groups])
        ns = np.array([float(len(g)) for g in groups])
        mu = mean_given if mean_given is not None else float(
            sum(g.sum() for g in groups)
            / sum(len(g) for g in groups))
        if sigma_given is not None:
            sigma = sigma_given
        elif np.all(ns == 1):
            # Gholam: مشاهدهٔ تکی مثل هسته؛ sigma از دامنهٔ
            # متحرک دوتایی، مگر variance که صفر می‌ماند.
            if sigma_method == "variance":
                sigma = 0.0
            else:
                flat = np.array([g[0] for g in groups])
                sigma = float(np.mean(np.abs(np.diff(flat)))
                              / D2[2]) if len(flat) > 1 else 0.0
        elif sigma_method == "range":
            if np.any(ns > 15) or np.any(ns < 2):
                err("controlchart",
                    "روش range برای اندازهٔ زیرگروه ۲ تا ۱۵ "
                    "است")
            sigma = float(np.mean(
                [ranges[i] / D2[int(ns[i])]
                 for i in range(len(groups))]))
        elif sigma_method == "variance":
            dof = float(np.sum(ns - 1))
            sigma = float(math.sqrt(
                np.sum((ns - 1) * stds ** 2) / dof)) \
                if dof > 0 else 0.0
        else:
            sigma = float(np.mean(
                [stds[i] / c4(int(ns[i])) if ns[i] > 1 else 0.0
                 for i in range(len(groups))]))
        stats_fields = {"mean": col(means), "std": col(stds),
                        "range": col(ranges),
                        "n": maybe_scalar(ns),
                        "mu": np.array([[mu]]),
                        "sigma": np.array([[sigma]])}
        records = []
        for t in types:
            if t == "xbar":
                records.append(plot_record(
                    means, mu, sigma / np.sqrt(ns), ns, k,
                    rules, limits=limits))
            elif t == "s":
                if np.any(ns < 2):
                    err("controlchart",
                        "نمودار s زیرگروه دست‌کم دوتایی "
                        "می‌خواهد")
                c4s = np.array([c4(int(n)) for n in ns])
                records.append(plot_record(
                    stds, c4s * sigma,
                    sigma * np.sqrt(1 - c4s ** 2), ns, k, [],
                    floor=0.0, limits=limits))
            elif t == "r":
                if np.any(ns < 2) or np.any(ns > 15):
                    err("controlchart",
                        "نمودار r برای اندازهٔ زیرگروه ۲ تا "
                        "۱۵ است")
                d2s = np.array([D2[int(n)] for n in ns])
                d3s = np.array([D3[int(n)] for n in ns])
                records.append(plot_record(
                    ranges, d2s * sigma, d3s * sigma, ns, k,
                    [], floor=0.0, limits=limits))
            else:  # ewma
                z = np.empty(len(groups))
                var = np.empty(len(groups))
                prev, prev_var = mu, 0.0
                for i in range(len(groups)):
                    z[i] = lam * means[i] + (1 - lam) * prev
                    var[i] = lam ** 2 * sigma ** 2 / ns[i] \
                        + (1 - lam) ** 2 * prev_var
                    prev, prev_var = z[i], var[i]
                records.append(plot_record(
                    z, mu, np.sqrt(var), ns, k, [],
                    limits=limits))
        return finish(stats_fields, records)

    HANDLERS = {"controlchart": h_controlchart,
                "controlrules": h_controlrules}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1479_installed", False):
        _mr._statistics1479_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if name in HANDLERS and guarded(self, name):
                out = HANDLERS[name](self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    out = {}
    out["controlchart"] = (
        lambda it, a: h_controlchart(it, list(a), 2),
        "[stats, plotdata] = controlchart(X, 'charttype', type)\n"
        "نمودار کنترل Shewhart: سطرهای X زیرگروه‌اند یا "
        "controlchart(x, group) با گروه‌های پیاپی هم‌مقدار "
        "زیرگروه می‌سازد. type یکی از 'xbar' و 's' و 'r' و "
        "'ewma' و 'i' و 'mr' و 'ma' و 'p' و 'np' و 'u' و 'c' "
        "یا سل‌آرایهٔ نوع‌های سازگار است؛ برای p و np گزینهٔ "
        "'unit' لازم است. گزینه‌ها: 'mean' میانگین فرایند "
        "(پارامتر p برای p و np و میانگین نقص در واحد برای "
        "u و c)، 'sigma' مقدار مثبت یا 'std' و 'range' و "
        "'variance'، 'nsigma' پهنای حدود (پیش‌فرض ۳)، "
        "'lambda' وزن ewma (پیش‌فرض ۰٫۴)، 'width' پنجرهٔ "
        "mr و ma (پیش‌فرض ۵)، 'limits' بردار [lcl cl ucl]، "
        "'rules' قانون‌های we و n، 'label' و 'specs' و "
        "'display'. stats برای متغیرها mean و std و range و "
        "n و mu و sigma، برای تکی‌ها i و ma و mr و n و mu و "
        "sigma و برای وصفی‌ها count و n و p یا m است؛ "
        "plotdata برای هر نمودار یک رکورد pts و cl و lcl و "
        "ucl و se و n و ooc دارد و شکلی کشیده نمی‌شود.\n"
        "مثال: [st, pd] = controlchart([1 2 3; 2 3 4], "
        "'chart', {'xbar', 'r'})",
        (-1, 2), CATEGORY.get("controlchart", "Statistics"))
    out["controlrules"] = (
        lambda it, a: h_controlrules(it, list(a), 1),
        "R = controlrules(rules, pts, cl, se)\n"
        "قانون‌های کنترل Western Electric ‏('we1' تا 'we8' و "
        "'we') و Nelson ‏('n1' تا 'n8' و 'n') روی نقطه‌های "
        "pts با خط مرکزی cl و خطای معیار se (اسکالر یا بردار "
        "هم‌طول)؛ R ماتریس منطقی با یک ستون برای هر قانون "
        "است و فقط نقطه‌های جزو نقض علامت می‌خورند و NaN "
        "نقض نیست.\n"
        "مثال: R = controlrules('we1', [0 4 0], 0, 1)",
        (4, 1), "Statistics")
    return out
