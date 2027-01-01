# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف نام‌بردهٔ پایان گام ۱۴۷۹ را می‌بندد:
# خانوادهٔ قابلیت اطمینان. پروب روی درخت ۱۴۷۹ نشان داد هسته
# ecdf گزینهٔ مستند Bounds و IterationLimit و Tolerance و
# ICMFrequency را رد می‌کند، سانسور چپ (-1) را مثل سانسور
# راست حساب می‌کند، ماتریس دو ستونهٔ بازه‌ای را تخت می‌خواند
# و عددهای بی‌معنا می‌دهد، مقدار سانسور 2 و فرکانس 1.5 را
# بی‌صدا می‌پذیرد و NaN در بردار سانسور را نادیده نمی‌گیرد؛
# kmfit هم Frequency نداشت.
"""Step 1480 (Lane 2, vertical toolbox depth): reliability
family depth -- ecdf left/double/interval censoring plus
kmfit Frequency.

Probe witness before this module (mr.run_source, tree at step
1479): ecdf(y,'Bounds','on') and the documented
'IterationLimit' / 'Tolerance' / 'ICMFrequency' options all
errored as unknown; ecdf([1 2 3 4],'Censoring',[-1 0 0 1])
returned the right-censoring answer (f = 0, 1/3, 2/3 at
x = 1, 2, 3) although the left-censored observation puts its
mass at or below 1; the two-column interval form
ecdf([-Inf 2; 3 3; 4 Inf]) was flattened column-wise into
six fake observations; 'Censoring' value 2 and 'Frequency'
1.5 were silently accepted; a NaN in 'Censoring' was kept as
a phantom at-risk observation instead of dropping the row;
and kmfit(..., 'Frequency', ...) errored.  The fixed corpus
was re-measured first on the same tree: 144/144.
Guard: tests/statistics/test_vertical1480.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1480 sorts after _stats1479, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched.

Documented semantics (MathWorks ecdf reference; no MATLAB
code copied):
- ecdf(y) with 'Function' 'cdf' (default) / 'survivor' /
  'cumulative hazard', 'Alpha' (default 0.05), 'Frequency'
  (nonnegative integer counts), 'Censoring' (0 fully
  observed, -1 left-censored, 1 right-censored) and 'Bounds'
  'on'/'off' (plot only; no figure is drawn here).
- A two-column y is interval-censored data: each row is
  [t t] exact, [-Inf t] left-censored, [t Inf] right-censored
  or [t1 t2] with t1 < t2 interval-censored; the 'Censoring'
  value is then ignored.  x comes back as a two-column
  matrix of Turnbull intervals and f(i) is the function
  value after interval i (the change f(i-1) -> f(i) happens
  somewhere inside interval i).  Confidence bounds and
  'Alpha' do not apply to interval-censored data.
- NaN in y, 'Censoring' or 'Frequency' drops the row.
- 'IterationLimit' and 'Tolerance' are valid only for
  double-censored and interval-censored data;
  'ICMFrequency' only for interval-censored data.  The
  estimate itself is the Turnbull nonparametric MLE, found
  here by the self-consistency (EM) iteration over the
  elementary partition cells; ICM steps change the path,
  not the limit, so the option is validated and the EM
  limit is returned.
- Without left censoring the Kaplan-Meier / Greenwood
  formulas of the core are kept exactly.  With left or
  double censoring, confidence bounds use the observed
  information of the Turnbull likelihood (delta method on
  the cumulative mass), clipped to [0, 1] for cdf/survivor.
- kmfit gains 'Frequency' (nonnegative integer counts);
  every count, event total and the Greenwood sum is then
  frequency-weighted, and NaN rows drop out.

Honest remainder (MATLAB is not on this machine): the
defaults of 'IterationLimit' (1000 here), 'Tolerance'
(1e-6 here) and 'ICMFrequency' (10 here), whether 'Bounds'
'on' errors or is ignored for interval data (named error
here), the exact Turnbull-interval merging of adjacent
positive-mass cells, the observed-information bounds for
double censoring, and exact error texts are stated
assumptions, not verified facts.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    name_value = H["name_value"]

    import mr as _mr
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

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

    def col(v):
        return np.asarray(v, dtype=float).reshape(-1, 1)

    def zcrit(alpha):
        # Gholam: چندک نرمال با وارون erf، بی‌نیاز از scipy؛
        # alpha در (0,1) است و دقت erfinv برای این بازه کافی است.
        from statistics import NormalDist
        return NormalDist().inv_cdf(1.0 - alpha / 2.0)

    def parse_freq(name, opts, n_rows):
        # Gholam: فرکانس شمارش صحیح نامنفی است؛ NaN سطر را
        # حذف می‌کند (مستند)، مقدار کسری خطای نام‌دار است.
        if "Frequency" not in opts:
            return np.ones(n_rows)
        a = numeric(opts["Frequency"])
        if a is None or a.size != n_rows:
            err(name, "Frequency برداری هم‌طول داده است")
        freq = a.ravel(order="F")
        bad = ~np.isnan(freq) & ((freq < 0)
                                 | (freq != np.floor(freq))
                                 | ~np.isfinite(freq))
        if np.any(bad):
            err(name, "Frequency شمارش صحیح نامنفی است")
        return freq

    # -------------------------------------------------- Turnbull
    def turnbull(intervals, weights, iteration_limit, tol):
        """NPMLE masses over elementary partition cells.

        intervals: list of (lo, hi, kind) with kind 'exact'
        (lo == hi == t), 'left' (-inf, hi], 'right' (lo, inf)
        or 'interval' (lo, hi].  Cells are (-inf, e1), {e1},
        (e1, e2), {e2}, ..., (ek, inf) over the finite
        endpoints e.  Returns (cells, masses, A) where cells
        are (lo, hi) display bounds (lo may be -inf, hi inf)
        and A is the observation-by-cell incidence matrix.
        """
        ends = sorted({v for lo, hi, _k in intervals
                       for v in (lo, hi) if math.isfinite(v)})
        if not ends:
            err("ecdf", "دادهٔ متناهی لازم است")
        cells = [(-math.inf, ends[0], "open")]
        for i, e in enumerate(ends):
            cells.append((e, e, "point"))
            nxt = ends[i + 1] if i + 1 < len(ends) else math.inf
            cells.append((e, nxt, "open"))
        m = len(cells)
        A = np.zeros((len(intervals), m))
        for r, (lo, hi, kind) in enumerate(intervals):
            for j, (clo, chi, ckind) in enumerate(cells):
                if kind == "exact":
                    inside = ckind == "point" and clo == lo
                elif kind == "left":
                    inside = chi <= hi
                elif kind == "right":
                    inside = clo >= lo and not (
                        ckind == "point" and clo == lo)
                else:  # interval (lo, hi]
                    inside = clo >= lo and chi <= hi and not (
                        ckind == "point" and clo == lo)
                A[r, j] = 1.0 if inside else 0.0
        if np.any(A.sum(axis=1) == 0):
            err("ecdf", "بازهٔ مشاهده‌ای تهی است")
        # Gholam: سلول‌های مجاور با الگوی شمول یکسان در همهٔ
        # مشاهده‌ها از هم تشخیص‌پذیر نیستند؛ ادغامشان همان
        # بازه‌های درونی Turnbull است و EM روی آن‌ها می‌دود،
        # نه روی سلول‌های ریز. ستون صفر هم حذف می‌شود.
        groups = []
        j = 0
        while j < m:
            if A[:, j].sum() == 0:
                j += 1
                continue
            start = j
            while j + 1 < m and np.array_equal(A[:, j + 1],
                                               A[:, start]):
                j += 1
            groups.append((cells[start][0], cells[j][1],
                           A[:, start].copy()))
            j += 1
        cells = [(lo, hi, "group") for lo, hi, _c in groups]
        A = np.column_stack([c for _lo, _hi, c in groups])
        m = len(cells)
        w = np.asarray(weights, dtype=float)
        total = w.sum()
        # Gholam: شروع یکنواخت روی سلول‌هایی که دست‌کم یک
        # مشاهده پوشششان می‌دهد؛ سلول بی‌پوشش جرم صفر می‌ماند.
        covered = A.sum(axis=0) > 0
        p = np.where(covered, 1.0, 0.0)
        p = p / p.sum()
        for _step in range(iteration_limit):
            denom = A @ p
            grad = A.T @ (w / denom)
            new = p * grad / total
            new = new / new.sum()
            delta = np.max(np.abs(new - p))
            p = new
            if delta < tol:
                break
        return cells, p, A

    def merged_ranges(cells, masses, thresh=1e-9):
        """Positive-mass Turnbull intervals as
        (display_lo, display_hi, mass, group_index).  Adjacent
        groups stay separate rows: they differ in which
        observations cover them."""
        return [(cells[j][0], cells[j][1], float(masses[j]), j)
                for j in range(len(cells))
                if masses[j] > thresh]

    def transform(func, cdf_values):
        cdf = np.asarray(cdf_values, dtype=float)
        if func == "cdf":
            return cdf
        if func == "survivor":
            return 1.0 - cdf
        with np.errstate(divide="ignore"):
            return -np.log(np.maximum(1.0 - cdf, 0.0))

    def bounds_from_se(func, f, se_cdf, cdf, alpha):
        # Gholam: خطای cdf و survivor یکی است؛ خطر تجمعی با
        # مشتق -log(S) مقیاس می‌شود. برش روی [0,1] برای دو
        # تابع نخست و کف صفر برای خطر.
        z = zcrit(alpha)
        if func == "cumulative hazard":
            surv = np.maximum(1.0 - cdf, 0.0)
            with np.errstate(divide="ignore", invalid="ignore"):
                se = np.where(surv > 0, se_cdf / np.maximum(
                    surv, 1e-300), np.inf)
            with np.errstate(invalid="ignore"):
                # Gholam: f و se هر دو Inf یعنی کران همان f است؛
                # NaN میانی با where زیر جایگزین می‌شود.
                lo = np.maximum(0.0, f - z * se)
                hi = f + z * se
            lo = np.where(np.isfinite(f), lo, f)
            hi = np.where(np.isfinite(f), hi, f)
            return lo, hi
        return (np.clip(f - z * se_cdf, 0.0, 1.0),
                np.clip(f + z * se_cdf, 0.0, 1.0))

    # ------------------------------------------------------ ecdf
    def h_ecdf(it, a, requested):
        if not a:
            err("ecdf", "داده می‌خواهد: [f, x] = ecdf(y)")
        opts = name_value(
            "ecdf", list(a[1:]),
            ["Function", "Alpha", "Frequency", "Censoring",
             "Bounds", "IterationLimit", "Tolerance",
             "ICMFrequency"])
        func = opts.get("Function", "cdf")
        if not isinstance(func, str) or func.strip().lower() \
                not in ("cdf", "survivor", "cumulative hazard"):
            err("ecdf", "Function یکی از 'cdf' و 'survivor' و "
                        "'cumulative hazard' است")
        func = func.strip().lower()
        bounds_opt = opts.get("Bounds", "off")
        if not isinstance(bounds_opt, str) or \
                bounds_opt.strip().lower() not in ("on", "off"):
            err("ecdf", "Bounds یکی از 'on' و 'off' است")
        bounds_opt = bounds_opt.strip().lower()
        alpha = scalar(opts["Alpha"]) if "Alpha" in opts else 0.05
        if alpha is None or not 0 < alpha < 1:
            err("ecdf", "Alpha میان 0 و 1 است")
        iteration_limit = 1000
        if "IterationLimit" in opts:
            v = scalar(opts["IterationLimit"])
            if v is None or v < 1 or v != int(v) \
                    or not math.isfinite(v):
                err("ecdf", "IterationLimit عدد صحیح مثبت است")
            iteration_limit = int(v)
        tol = 1e-10
        if "Tolerance" in opts:
            v = scalar(opts["Tolerance"])
            if v is None or not (v > 0) or not math.isfinite(v):
                err("ecdf", "Tolerance اسکالر مثبت است")
            tol = v
        if "ICMFrequency" in opts:
            v = scalar(opts["ICMFrequency"])
            if v is None or v < 1 or v != int(v) \
                    or not math.isfinite(v):
                err("ecdf", "ICMFrequency عدد صحیح مثبت است")

        y = numeric(a[0])
        if y is None or y.size == 0:
            err("ecdf", "دادهٔ عددی حقیقی لازم است")
        interval_mode = y.shape[1] == 2 and y.shape[0] > 1
        if not interval_mode and min(y.shape) != 1:
            err("ecdf", "داده بردار یا ماتریس دو ستونهٔ بازه‌ای است")

        if interval_mode:
            if "Alpha" in opts:
                err("ecdf", "Alpha برای دادهٔ بازه‌ای معتبر نیست")
            if requested > 2:
                err("ecdf", "کران اطمینان برای دادهٔ بازه‌ای "
                            "تعریف نشده است")
            if bounds_opt == "on":
                err("ecdf", "Bounds برای دادهٔ بازه‌ای معتبر نیست")
            freq = parse_freq("ecdf", opts, y.shape[0])
            # Gholam: در حالت بازه‌ای مقدار Censoring نادیده
            # گرفته می‌شود (مستند) و اعتبارسنجی نمی‌شود.
            keep = ~np.isnan(y).any(axis=1) & ~np.isnan(freq) \
                & (freq > 0)
            rows, freq = y[keep], freq[keep]
            if len(rows) == 0:
                err("ecdf", "دادهٔ ناتهی لازم است")
            intervals = []
            for lo, hi in rows:
                if lo > hi or (math.isinf(lo) and math.isinf(hi)):
                    err("ecdf", "هر سطر بازه [t1 t2] با t1<=t2 است")
                if lo == hi:
                    if not math.isfinite(lo):
                        err("ecdf", "مشاهدهٔ دقیق متناهی است")
                    intervals.append((lo, hi, "exact"))
                elif math.isinf(lo):
                    intervals.append((lo, hi, "left"))
                elif math.isinf(hi):
                    intervals.append((lo, hi, "right"))
                else:
                    intervals.append((lo, hi, "interval"))
            cells, masses, _A = turnbull(
                intervals, freq, iteration_limit, tol)
            ranges = merged_ranges(cells, masses)
            # Gholam: جرم گروه‌های زیر آستانه حذف شده؛ cdf روی
            # جرم نگه‌داشته‌شده نرمال می‌شود تا سطر آخر دقیقاً
            # یک شود، نه 1 منهای جرم ریز حذف‌شده.
            cdf = np.cumsum([r[2] for r in ranges])
            cdf = np.minimum(cdf / cdf[-1], 1.0)
            x = np.array([[r[0], r[1]] for r in ranges],
                         dtype=float)
            f = transform(func, cdf)
            return multi_out(it, [col(f), x])

        # ---- vector data
        vals = y.ravel(order="F")
        freq = parse_freq("ecdf", opts, len(vals))
        if "Censoring" in opts:
            cens_arr = numeric(opts["Censoring"])
            if cens_arr is None or cens_arr.size != len(vals):
                err("ecdf", "Censoring هم‌اندازهٔ داده است")
            cens = cens_arr.ravel(order="F")
        else:
            cens = np.zeros(len(vals))
        keep = ~np.isnan(vals) & ~np.isnan(freq) \
            & ~np.isnan(cens) & (freq > 0)
        vals, freq, cens = vals[keep], freq[keep], cens[keep]
        if len(vals) == 0:
            err("ecdf", "دادهٔ ناتهی لازم است")
        if not np.all(np.isin(cens, [-1.0, 0.0, 1.0])):
            err("ecdf", "Censoring فقط 0 (کامل) و -1 (سانسور "
                        "چپ) و 1 (سانسور راست) است")
        has_left = bool(np.any(cens == -1.0))
        has_right = bool(np.any(cens == 1.0))
        double = has_left and has_right
        if "ICMFrequency" in opts:
            err("ecdf", "ICMFrequency فقط برای دادهٔ بازه‌ای است")
        if ("IterationLimit" in opts or "Tolerance" in opts) \
                and not double:
            err("ecdf", "IterationLimit و Tolerance فقط برای "
                        "دادهٔ سانسور دوگانه یا بازه‌ای‌اند")

        if not has_left:
            # Gholam: مسیر Kaplan-Meier و Greenwood هسته،
            # عیناً؛ فقط اعتبارسنجی و گزینه‌ها تازه‌اند.
            order = np.argsort(vals)
            v, fr, ce = vals[order], freq[order], cens[order]
            times = np.unique(v[ce == 0]) if np.any(ce == 0) \
                else np.unique(v)
            surv, greenwood = 1.0, 0.0
            xs = [float(v[0])]
            cdfs, ses = [0.0], [0.0]
            for t in times:
                at_risk = float(fr[v >= t].sum())
                deaths = float(fr[(v == t) & (ce == 0)].sum())
                if deaths > 0 and at_risk > 0:
                    if at_risk > deaths:
                        greenwood += deaths / (
                            at_risk * (at_risk - deaths))
                    surv *= 1.0 - deaths / at_risk
                xs.append(float(t))
                cdfs.append(1.0 - surv)
                ses.append(surv * math.sqrt(greenwood))
            cdf = np.array(cdfs)
            f = transform(func, cdf)
            flo, fup = bounds_from_se(
                func, f, np.array(ses), cdf, alpha)
            return multi_out(it, [col(f), col(xs), col(flo),
                                  col(fup)])

        # ---- left / double censoring: Turnbull NPMLE
        intervals = []
        for v, c in zip(vals, cens):
            if not math.isfinite(v):
                err("ecdf", "زمان مشاهده متناهی است")
            if c == 0:
                intervals.append((v, v, "exact"))
            elif c == -1.0:
                intervals.append((-math.inf, v, "left"))
            else:
                intervals.append((v, math.inf, "right"))
        cells, masses, A = turnbull(
            intervals, freq, iteration_limit, tol)
        ranges = merged_ranges(cells, masses)
        # Gholam: بازهٔ دمی (t, Inf) نقطهٔ ارزیابی متناهی
        # ندارد و مثل Kaplan-Meier در x نمی‌آید؛ جرمش در
        # survivor می‌ماند و cdf به یک نمی‌رسد.
        finite_ranges = [r for r in ranges
                         if math.isfinite(r[1])]
        if not finite_ranges:
            err("ecdf", "هیچ رویداد متناهی‌ای نیست")
        cdf_pts = np.minimum(
            np.cumsum([r[2] for r in finite_ranges]), 1.0)
        xs = [finite_ranges[0][1]] + [r[1] for r in finite_ranges]
        cdf = np.concatenate([[0.0], cdf_pts])
        f = transform(func, cdf)
        # Observed-information standard errors (delta method).
        denom = A @ masses
        Hmat = A.T @ ((freq / denom ** 2)[:, None] * A)
        m = len(masses)
        kkt = np.zeros((m + 1, m + 1))
        kkt[:m, :m] = Hmat
        kkt[:m, m] = 1.0
        kkt[m, :m] = 1.0
        cov = np.linalg.pinv(kkt)[:m, :m]
        ses = [0.0]
        for r in finite_ranges:
            g = np.zeros(m)
            g[:r[3] + 1] = 1.0
            var = float(g @ cov @ g)
            ses.append(math.sqrt(var) if var > 0 else 0.0)
        flo, fup = bounds_from_se(
            func, f, np.array(ses), cdf, alpha)
        return multi_out(it, [col(f), col(xs), col(flo),
                              col(fup)])

    # ----------------------------------------------------- kmfit
    def h_kmfit(it, a, requested):
        if not a:
            err("kmfit", "زمان‌ها را می‌خواهد: "
                         "[S, x] = kmfit(t, censored)")
        rest = list(a[1:])
        cens_value = None
        if rest and text_of(rest[0]) is None:
            cens_value = rest[0]
            rest = rest[1:]
        opts = name_value("kmfit", rest,
                          ["Alpha", "Censoring", "Frequency"])
        if "Censoring" in opts:
            if cens_value is not None:
                err("kmfit", "سانسور یا ورودی دوم است یا "
                             "'Censoring'، نه هر دو")
            cens_value = opts["Censoring"]
        alpha = scalar(opts["Alpha"]) if "Alpha" in opts else 0.05
        if alpha is None or not 0 < alpha < 1:
            err("kmfit", "Alpha میان 0 و 1 است")
        t_arr = numeric(a[0])
        if t_arr is None or t_arr.size == 0 \
                or min(t_arr.shape) != 1:
            err("kmfit", "زمان‌ها بردار متناهی نامنفی‌اند")
        t = t_arr.ravel(order="F")
        if cens_value is None:
            cens = np.zeros(len(t))
        else:
            c_arr = numeric(cens_value)
            if c_arr is None or c_arr.size != len(t):
                err("kmfit", "Censoring برای هر مشاهده 0 "
                             "(رویداد) یا 1 (سانسورشده) است")
            cens = c_arr.ravel(order="F")
        freq = parse_freq("kmfit", opts, len(t))
        keep = ~np.isnan(t) & ~np.isnan(cens) & ~np.isnan(freq) \
            & (freq > 0)
        t, cens, freq = t[keep], cens[keep], freq[keep]
        if len(t) == 0 or not np.all(np.isfinite(t)) \
                or np.any(t < 0):
            err("kmfit", "زمان‌ها بردار متناهی نامنفی‌اند")
        if not np.all(np.isin(cens, [0.0, 1.0])):
            err("kmfit", "Censoring برای هر مشاهده 0 (رویداد) "
                         "یا 1 (سانسورشده) است")
        event_times = np.unique(t[cens == 0])
        xs, survs, ses = [0.0], [1.0], [0.0]
        s_now, greenwood = 1.0, 0.0
        for time in event_times:
            at_risk = float(freq[t >= time].sum())
            events = float(freq[(t == time)
                                & (cens == 0)].sum())
            s_now *= 1.0 - events / at_risk
            if at_risk > events:
                greenwood += events / (at_risk
                                       * (at_risk - events))
            xs.append(float(time))
            survs.append(float(s_now))
            ses.append(float(s_now * math.sqrt(greenwood)))
        xs = np.array(xs)
        survs = np.array(survs)
        ses = np.array(ses)
        z = zcrit(alpha)
        lower, upper = survs.copy(), survs.copy()
        for idx in range(len(survs)):
            if 0 < survs[idx] < 1 and ses[idx] > 0:
                se_theta = (ses[idx] / survs[idx]) / abs(
                    math.log(survs[idx]))
                lower[idx] = survs[idx] ** math.exp(z * se_theta)
                upper[idx] = survs[idx] ** math.exp(-z * se_theta)
        below = np.nonzero(survs <= 0.5)[0]
        median = float(xs[below[0]]) if len(below) else np.nan
        fields = ["Median", "NumObservations", "NumEvents",
                  "NumCensored", "Lower", "Upper"]
        stats = StructArray(fields, [[{
            "Median": np.array([[median]]),
            "NumObservations": np.array([[float(freq.sum())]]),
            "NumEvents": np.array(
                [[float(freq[cens == 0].sum())]]),
            "NumCensored": np.array(
                [[float(freq[cens == 1].sum())]]),
            "Lower": col(lower),
            "Upper": col(upper)}]])
        return multi_out(it, [col(survs), col(xs), col(ses),
                              stats])

    HANDLERS = {"ecdf": h_ecdf, "kmfit": h_kmfit}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1480_installed", False):
        _mr._statistics1480_installed = True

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
    out["ecdf"] = (
        lambda it, a: h_ecdf(it, list(a), 4),
        "[f, x, flo, fup] = ecdf(y, 'Function', 'cdf')\n"
        "تابع توزیع تجربی: 'Function' یکی از 'cdf' (پیش‌فرض) و "
        "'survivor' و 'cumulative hazard'، 'Alpha' سطح معنی‌داری "
        "کران‌های اطمینان Greenwood (پیش‌فرض ۰٫۰۵)، 'Frequency' "
        "شمارش صحیح نامنفی هر مشاهده، 'Censoring' با 0 کامل و "
        "-1 سانسور چپ و 1 سانسور راست، و 'Bounds' ‏'on' و 'off' "
        "(فقط نمودار؛ شکلی کشیده نمی‌شود). y دو ستونه دادهٔ "
        "بازه‌ای است: هر سطر [t t] دقیق، [-Inf t] سانسور چپ، "
        "[t Inf] سانسور راست یا [t1 t2] بازه‌ای؛ آن‌گاه x ماتریس "
        "دو ستونهٔ بازه‌های Turnbull است و کران اطمینان و Alpha "
        "معتبر نیستند. 'IterationLimit' و 'Tolerance' فقط برای "
        "سانسور دوگانه و بازه‌ای و 'ICMFrequency' فقط برای "
        "بازه‌ای‌اند. NaN در داده یا سانسور یا فرکانس سطر را "
        "حذف می‌کند.\n"
        "مثال: [f, x] = ecdf([1 2 2 4])",
        (-1, 4), CATEGORY.get("ecdf", "Statistics"))
    out["kmfit"] = (
        lambda it, a: h_kmfit(it, list(a), 4),
        "[S, x, se, stats] = kmfit(t, censored)\n"
        "برآورد بقای Kaplan-Meier: censored ‏1 برای سانسور راست "
        "و 0 برای رویداد (پیش‌فرض همه رویداد)؛ گزینه‌ها 'Alpha' "
        "(پیش‌فرض ۰٫۰۵)، 'Censoring' و 'Frequency' شمارش صحیح "
        "نامنفی هر مشاهده. x از صفر و زمان‌های رویداد، S برآورد "
        "ضرب‌حدی، se خطای Greenwood و stats با Median و "
        "NumObservations و NumEvents و NumCensored و کران‌های "
        "Lower و Upper است.\n"
        "مثال: [S, x, se, stats] = kmfit([1; 2; 3; 4], "
        "[0; 0; 1; 0])",
        (-1, 4), CATEGORY.get("kmfit", "Statistics"))
    return out
