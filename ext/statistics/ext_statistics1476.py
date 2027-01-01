# -*- coding: utf-8 -*-
# Gholam: این فایل خانوادهٔ نمودارهای تشخیصی توزیع را می‌بندد که
# پس از بسته‌شدن جدول توزیع‌ها (گام‌های ۱۴۶۹ تا ۱۴۷۵) بزرگ‌ترین
# سطح بی‌پوشش آمار بود: probplot و normplot و wblplot/weibplot و
# cdfplot و histfit هر شش تعریف‌نشده بودند. قرارداد خروجی مثل
# qqplot و boxplot همین درخت داده‌ای است، نه دستگیرهٔ گرافیکی:
# نقطه‌های نمودار و خط مرجع برمی‌گردند تا اسکریپت بتواند رویشان
# حساب کند. موقعیت رسم (i-0.5)/N و خط مرجع گذرنده از چارک‌ها از
# مستند MathWorks است؛ سانسور با Kaplan-Meier می‌آید.
"""Step 1476 (Lane 2, vertical toolbox depth): distribution
diagnostic plots -- probplot, normplot, wblplot/weibplot,
cdfplot and histfit.

Probe witness before this module (mr.run_source, tree at step
1475): all six names errored "undefined function" (probplot,
normplot, wblplot, weibplot, cdfplot, histfit).  The fixed
corpus was re-measured first on the same tree: 144/144.
Guard: tests/statistics/test_vertical1476.py.

Documented semantics (MathWorks probplot / normplot / wblplot /
cdfplot / histfit pages; no MATLAB code copied):
- probplot(y), probplot(dist,y), probplot(y,cens),
  probplot(y,cens,freq), probplot(dist,___) and a trailing
  'noref'.  dist is one of 'normal' (default), 'exponential',
  'extreme value', 'half normal', 'lognormal', 'logistic',
  'loglogistic', 'rayleigh', 'weibull', or a distribution
  object whose family is one of those; data outside the
  documented range for the distribution (positive for
  lognormal/loglogistic/rayleigh/weibull, nonnegative for
  exponential) is a named error.  A matrix y is one series per
  column.  normplot(X) is the normal form, wblplot(X) (and its
  old name weibplot) the Weibull form.
- cdfplot(x): empirical cdf of a vector; the documented stats
  struct fields min/max/mean/median/std are returned.
- histfit(data), histfit(data,nbins), histfit(data,nbins,dist),
  histfit(data,[],dist): histogram plus a density fitted with
  fitdist (default nbins = ceil(sqrt(n)), default dist
  'normal'; the documented dist names and aliases map onto the
  tree's fitdist families).

Taraz output convention (the qqplot/boxplot precedent in this
tree, stated in every help text): no graphics handles exist, so
the plotted data is returned -- [p,ysorted,ref] for the
probability plots (p = plotting positions, ref = the two
reference-line endpoints [x p] per column, [] with 'noref'),
[f,xsorted,stats] for cdfplot and [counts,edges,xcurve,ycurve]
for histfit, where ycurve is the fitted density scaled by
n*binwidth so its area matches the histogram counts.

Plotting positions follow the documented algorithm: sorted
data on x, and for the i-th of N uncensored points the
midpoint of the empirical cdf, (i-0.5)/N.  Frequency weights
use the weighted midpoint; censoring uses the Kaplan-Meier
midpoint 1-(S_before+S_after)/2 at each event time (censored
points sit at 1-S_after of their time).  The reference line
connects the first and third quartiles of the data and extends
to the ends of the data; for 'half normal' it goes through the
origin and the median instead (the documented zeroth/second
quartile rule).  NaN data is dropped (with its cens/freq row).

Honest remainder (MATLAB is not on this machine): the exact
quartile definition behind the reference line (type-7
percentile here, KM quartiles under censoring), the censored
plotting position at tied event/censor times, the curve grid
for histfit (100 points over the data range, the documented
kernel grid), and the exact error texts are stated assumptions,
not verified facts.  Axes forms probplot(ax,...) and
histfit(ax,...) are not added: there is no axes object to add
to, and a fake one would be a silent wrong answer.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]

    # Gholam: نام‌های مستند probplot و بازهٔ دادهٔ هر کدام
    DIST_RANGE = {
        "normal": "all",
        "exponential": "nonneg",
        "extreme value": "all",
        "half normal": "all",
        "lognormal": "positive",
        "logistic": "all",
        "loglogistic": "positive",
        "rayleigh": "positive",
        "weibull": "positive",
    }
    DIST_ALIAS = {
        "normal": "normal",
        "exponential": "exponential",
        "extremevalue": "extreme value",
        "extreme value": "extreme value",
        "ev": "extreme value",
        "halfnormal": "half normal",
        "half normal": "half normal",
        "lognormal": "lognormal",
        "logistic": "logistic",
        "loglogistic": "loglogistic",
        "rayleigh": "rayleigh",
        "weibull": "weibull",
        "wbl": "weibull",
    }
    # Gholam: خانوادهٔ شیء توزیع به نام probplot برمی‌گردد
    PD_FAMILY = {
        "normal": "normal",
        "exponential": "exponential",
        "extremevalue": "extreme value",
        "halfnormal": "half normal",
        "lognormal": "lognormal",
        "logistic": "logistic",
        "loglogistic": "loglogistic",
        "rayleigh": "rayleigh",
        "weibull": "weibull",
    }
    # Gholam: نام‌های مستند histfit روی خانواده‌های fitdist درخت
    HISTFIT_DIST = {
        "beta": "Beta",
        "birnbaumsaunders": "BirnbaumSaunders",
        "burr": "Burr",
        "exponential": "Exponential",
        "extreme value": "ExtremeValue",
        "ev": "ExtremeValue",
        "gamma": "Gamma",
        "generalized extreme value": "GeneralizedExtremeValue",
        "gev": "GeneralizedExtremeValue",
        "generalized pareto": "GeneralizedPareto",
        "gp": "GeneralizedPareto",
        "inversegaussian": "InverseGaussian",
        "logistic": "Logistic",
        "loglogistic": "Loglogistic",
        "lognormal": "Lognormal",
        "nakagami": "Nakagami",
        "negative binomial": "NegativeBinomial",
        "nbin": "NegativeBinomial",
        "normal": "Normal",
        "poisson": "Poisson",
        "rayleigh": "Rayleigh",
        "rician": "Rician",
        "tlocationscale": "tLocationScale",
        "weibull": "Weibull",
        "wbl": "Weibull",
        "kernel": "Kernel",
    }

    def err(fname, msg):
        raise EvalError(f"{fname}: {msg}")

    def numeric(v):
        if text_of(v) is not None:
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def check_range(fname, dist, vals):
        kind = DIST_RANGE[dist]
        if kind == "positive" and np.any(vals <= 0):
            err(fname, f"دادهٔ {dist} باید مثبت باشد")
        if kind == "nonneg" and np.any(vals < 0):
            err(fname, f"دادهٔ {dist} باید نامنفی باشد")

    def plotting_positions(fname, y, cens, freq):
        # Gholam: y مرتب است؛ موقعیت رسم هر مشاهده برمی‌گردد.
        # بی‌سانسور میان‌نقطهٔ cdf تجربی وزن‌دار، با سانسور
        # میان‌نقطهٔ Kaplan-Meier در زمان رویداد.
        order = np.argsort(y, kind="stable")
        ys, cs, fs = y[order], cens[order], freq[order]
        p = np.empty_like(ys)
        if not np.any(cs > 0):
            total = fs.sum()
            before = np.concatenate(([0.0], np.cumsum(fs)[:-1]))
            p = (before + 0.5 * fs) / total
            return ys, p, order
        surv = 1.0
        i = 0
        n = ys.size
        while i < n:
            j = i
            while j < n and ys[j] == ys[i]:
                j += 1
            at_risk = fs[i:].sum()
            events = fs[i:j][cs[i:j] == 0].sum()
            before = surv
            if at_risk > 0 and events > 0:
                surv = before * (1.0 - events / at_risk)
            for k in range(i, j):
                if cs[k] == 0:
                    p[k] = 1.0 - 0.5 * (before + surv)
                else:
                    p[k] = 1.0 - surv
            i = j
        return ys, p, order

    def quartiles(y, cens, freq, ys, p):
        # Gholam: چارک خط مرجع؛ با سانسور از روی KM خوانده می‌شود
        if np.any(cens > 0):
            def km_q(prob):
                hit = np.nonzero(p >= prob)[0]
                return float(ys[hit[0]]) if hit.size \
                    else float(ys[-1])
            return km_q(0.25), km_q(0.5), km_q(0.75)
        if np.all(freq == freq[0]):
            q1, med, q3 = np.percentile(y, [25, 50, 75])
            return float(q1), float(med), float(q3)
        # Gholam: صدک وزن‌دار با درون‌یابی روی cdf تجربی
        order = np.argsort(y, kind="stable")
        ys_w, fs = y[order], freq[order]
        cdf = (np.cumsum(fs) - 0.5 * fs) / fs.sum()
        q = np.interp([0.25, 0.5, 0.75], cdf, ys_w)
        return float(q[0]), float(q[1]), float(q[2])

    def prob_series(fname, dist, y, cens, freq):
        keep = ~np.isnan(y)
        y, cens, freq = y[keep], cens[keep], freq[keep]
        if y.size == 0:
            err(fname, "دادهٔ غیر NaN لازم است")
        if not np.all(np.isfinite(y)):
            err(fname, "داده متناهی باشد (NaN نادیده گرفته می‌شود)")
        check_range(fname, dist, y)
        ys, p, _order = plotting_positions(fname, y, cens, freq)
        q1, med, q3 = quartiles(y, cens, freq, ys, p)
        lo, hi = float(ys[0]), float(ys[-1])
        if dist == "half normal":
            # Gholam: خط از مبدأ و میانه می‌گذرد (چارک صفرم و دوم)
            if med > 0:
                ref = np.array([[lo, 0.5 * lo / med],
                                [hi, 0.5 * hi / med]])
            else:
                ref = np.array([[lo, 0.0], [hi, 0.5]])
        elif q3 > q1:
            slope = 0.5 / (q3 - q1)
            ref = np.array([[lo, 0.25 + slope * (lo - q1)],
                            [hi, 0.25 + slope * (hi - q1)]])
        else:
            ref = np.array([[lo, 0.25], [hi, 0.75]])
        return p, ys, ref

    def parse_probplot(fname, a, forced_dist=None):
        args = list(a)
        noref = False
        if args:
            tail = text_of(args[-1])
            if tail is not None and tail.strip().lower() == "noref":
                noref = True
                args = args[:-1]
        dist = forced_dist
        if dist is None and args:
            head = text_of(args[0])
            if head is not None:
                key = head.strip().lower()
                if key not in DIST_ALIAS:
                    err(fname, f"توزیع «{head}» برای probplot نیست؛ "
                               "یکی از normal و exponential و "
                               "extreme value و half normal و "
                               "lognormal و logistic و loglogistic "
                               "و rayleigh و weibull")
                dist = DIST_ALIAS[key]
                args = args[1:]
            elif isinstance(args[0], StructArray):
                # Gholam: شیء توزیع؛ خانواده‌اش نوع نمودار است
                try:
                    name = args[0].data[0][0]["DistributionName"]
                except Exception:
                    name = None
                key = str(name).strip().lower() \
                    if name is not None else ""
                if key not in PD_FAMILY:
                    err(fname, "شیء توزیع از خانواده‌های probplot "
                               "باشد")
                dist = PD_FAMILY[key]
                args = args[1:]
        if dist is None:
            dist = "normal"
        if not args:
            err(fname, f"{fname}([dist,]y[,cens[,freq]])")
        y = numeric(args[0])
        if y is None or y.size == 0:
            err(fname, "y عددی ناتهی باشد")
        rest = args[1:]
        if len(rest) > 2:
            err(fname, "حداکثر y و cens و freq")
        vector = 1 in y.shape
        if rest and not vector:
            err(fname, "cens و freq فقط با y برداری‌اند")
        cens = np.zeros(y.size)
        freq = np.ones(y.size)
        if len(rest) >= 1:
            c = numeric(rest[0])
            if c is None:
                err(fname, "cens عددی باشد یا []")
            if c.size:
                if c.size != y.size:
                    err(fname, "cens هم‌طول y باشد")
                cens = c.ravel(order="F")
                if not np.all(np.isfinite(cens)) or \
                        np.any((cens != 0) & (cens != 1)):
                    err(fname, "cens فقط صفر و یک باشد")
        if len(rest) >= 2:
            f = numeric(rest[1])
            if f is None:
                err(fname, "freq عددی باشد یا []")
            if f.size:
                if f.size != y.size:
                    err(fname, "freq هم‌طول y باشد")
                freq = f.ravel(order="F")
                if not np.all(np.isfinite(freq)) or \
                        np.any(freq < 0) or \
                        np.any(freq != np.round(freq)):
                    err(fname, "freq صحیح نامنفی باشد")
                if freq.sum() <= 0:
                    err(fname, "freq مثبت لازم است")
        return dist, y, cens, freq, noref

    def probplot_impl(fname, forced_dist=None):
        def fn(it, a):
            dist, y, cens, freq, noref = parse_probplot(
                fname, a, forced_dist)
            if 1 in y.shape:
                p, ys, ref = prob_series(
                    fname, dist, y.ravel(order="F"), cens, freq)
                p_out = p.reshape(-1, 1)
                y_out = ys.reshape(-1, 1)
                ref_out = np.empty((0, 0)) if noref else ref
            else:
                cols_p, cols_y, refs = [], [], []
                for j in range(y.shape[1]):
                    col = y[:, j]
                    keep = ~np.isnan(col)
                    if not np.any(keep):
                        err(fname, "ستونی بدون دادهٔ غیر NaN است")
                    p, ys, ref = prob_series(
                        fname, dist, col,
                        np.zeros(col.size), np.ones(col.size))
                    # Gholam: ستون‌ها هم‌طول می‌مانند؛ NaN حذف‌شده
                    # با NaN در انتهای ستون جبران می‌شود.
                    pad = col.size - ys.size
                    cols_p.append(np.concatenate(
                        [p, np.full(pad, np.nan)]))
                    cols_y.append(np.concatenate(
                        [ys, np.full(pad, np.nan)]))
                    refs.append(ref)
                p_out = np.column_stack(cols_p)
                y_out = np.column_stack(cols_y)
                ref_out = np.empty((0, 0)) if noref \
                    else np.hstack(refs)
            return multi_out(it, [p_out, y_out, ref_out])
        return fn

    def cdfplot(it, a):
        if len(a) != 1:
            err("cdfplot", "cdfplot(x)")
        x = numeric(a[0])
        if x is None or x.size == 0 or 1 not in x.shape:
            err("cdfplot", "x بردار عددی ناتهی باشد")
        vals = x.ravel(order="F")
        vals = vals[~np.isnan(vals)]
        if vals.size == 0:
            err("cdfplot", "دادهٔ غیر NaN لازم است")
        if not np.all(np.isfinite(vals)):
            err("cdfplot", "داده متناهی باشد (NaN نادیده گرفته "
                           "می‌شود)")
        xs = np.sort(vals)
        n = xs.size
        f = (np.arange(1, n + 1) / n).reshape(-1, 1)
        num = lambda v: np.array([[float(v)]])
        stats = StructArray(
            ["min", "max", "mean", "median", "std"],
            [[{"min": num(xs[0]), "max": num(xs[-1]),
               "mean": num(xs.mean()),
               "median": num(np.median(xs)),
               "std": num(xs.std(ddof=1) if n > 1 else 0.0)}]])
        return multi_out(it, [f, xs.reshape(-1, 1), stats])

    def histfit(it, a):
        if not 1 <= len(a) <= 3:
            err("histfit", "histfit(data[,nbins[,dist]])")
        data = numeric(a[0])
        if data is None or data.size == 0 or 1 not in data.shape:
            err("histfit", "data بردار عددی ناتهی باشد")
        vals = data.ravel(order="F")
        vals = vals[~np.isnan(vals)]
        if vals.size == 0:
            err("histfit", "دادهٔ غیر NaN لازم است")
        if not np.all(np.isfinite(vals)):
            err("histfit", "داده متناهی باشد (NaN نادیده گرفته "
                           "می‌شود)")
        n = vals.size
        nbins = int(math.ceil(math.sqrt(n)))
        if len(a) >= 2:
            b = numeric(a[1])
            if b is None:
                err("histfit", "nbins عددی باشد یا []")
            if b.size:
                if b.size != 1 or not np.isfinite(b.ravel()[0]) \
                        or b.ravel()[0] != int(b.ravel()[0]) \
                        or b.ravel()[0] < 1:
                    err("histfit", "nbins صحیح مثبت باشد")
                nbins = int(b.ravel()[0])
        dist = "Normal"
        if len(a) >= 3:
            name = text_of(a[2])
            if name is None or \
                    name.strip().lower() not in HISTFIT_DIST:
                err("histfit", "dist نام توزیع مستند histfit باشد "
                               "(مثل 'normal' و 'weibull' و "
                               "'kernel')")
            dist = HISTFIT_DIST[name.strip().lower()]
        lo, hi = float(vals.min()), float(vals.max())
        if hi == lo:
            # Gholam: دادهٔ ثابت یک خانهٔ واحد می‌گیرد
            lo, hi = lo - 0.5, hi + 0.5
            nbins = 1
        edges = np.linspace(lo, hi, nbins + 1)
        counts, _ = np.histogram(vals, bins=edges)
        # Gholam: برازش از مسیر fitdist خود درخت می‌گذرد تا همهٔ
        # خانواده‌ها و خطاهایشان یکدست بمانند.
        pd = it.call_named(
            "fitdist", [vals.reshape(-1, 1), dist], 1)
        xcurve = np.linspace(lo, hi, 100)
        dens = np.asarray(it.call_named(
            "pdf", [pd, xcurve.reshape(1, -1)], 1),
            dtype=float).ravel()
        binwidth = (hi - lo) / nbins
        ycurve = dens * n * binwidth
        return multi_out(it, [
            counts.astype(float).reshape(1, -1),
            edges.reshape(1, -1),
            xcurve.reshape(1, -1),
            ycurve.reshape(1, -1)])

    prob_help = (
        "[p, ysorted, ref] = probplot([dist,] y [, cens [, freq]]"
        " [, 'noref'])\n"
        "نمودار احتمال داده در برابر توزیع dist (پیش‌فرض normal؛ "
        "exponential و extreme value و half normal و lognormal و "
        "logistic و loglogistic و rayleigh و weibull هم هست و شیء "
        "توزیع هم قبول است): p موقعیت رسم (i-0.5)/N دادهٔ مرتب و "
        "ref دو سر خط مرجع گذرنده از چارک‌هاست؛ ماتریس y هر ستون "
        "یک سری است و cens سانسور راست و freq فرکانس است. خروجی "
        "داده‌ای است، دستگیرهٔ گرافیکی نیست.\n"
        "مثال: [p, y] = probplot('weibull', [1 2 3 4 5]')")
    return {
        "probplot": (probplot_impl("probplot"), prob_help,
                     (-1, 3), "Statistics"),
        "normplot": (
            probplot_impl("normplot", "normal"),
            "[p, ysorted, ref] = normplot(X)\n"
            "نمودار احتمال نرمال: p موقعیت رسم (i-0.5)/N دادهٔ مرتب "
            "هر ستون و ref دو سر خط مرجع گذرنده از چارک‌هاست؛ خروجی "
            "داده‌ای است، دستگیرهٔ گرافیکی نیست.\n"
            "مثال: [p, y] = normplot([1 2 3 4 5]')",
            (-1, 3), "Statistics"),
        "wblplot": (
            probplot_impl("wblplot", "weibull"),
            "[p, ysorted, ref] = wblplot(X)\n"
            "نمودار احتمال Weibull برای دادهٔ مثبت: p موقعیت رسم "
            "(i-0.5)/N دادهٔ مرتب هر ستون و ref دو سر خط مرجع "
            "گذرنده از چارک‌هاست؛ خروجی داده‌ای است، دستگیرهٔ "
            "گرافیکی نیست.\n"
            "مثال: [p, y] = wblplot([1 2 3 4 5]')",
            (-1, 3), "Statistics"),
        "weibplot": (
            probplot_impl("weibplot", "weibull"),
            "[p, ysorted, ref] = weibplot(X)\n"
            "نام قدیمی wblplot: نمودار احتمال Weibull برای دادهٔ "
            "مثبت با همان خروجی داده‌ای [p, ysorted, ref].\n"
            "مثال: [p, y] = weibplot([1 2 3 4 5]')",
            (-1, 3), "Statistics"),
        "cdfplot": (
            cdfplot,
            "[f, xsorted, stats] = cdfplot(x)\n"
            "نمودار cdf تجربی بردار x: f برابر i/n روی دادهٔ مرتب و "
            "stats ساختار min و max و mean و median و std است؛ "
            "خروجی داده‌ای است، دستگیرهٔ گرافیکی نیست.\n"
            "مثال: [f, x, stats] = cdfplot([1 2 2 4])",
            (-1, 3), "Statistics"),
        "histfit": (
            histfit,
            "[counts, edges, xcurve, ycurve] = histfit(data"
            " [, nbins [, dist]])\n"
            "هیستوگرام با چگالی برازش‌شدهٔ fitdist (nbins پیش‌فرض "
            "ceil(sqrt(n)) و dist پیش‌فرض 'normal'؛ [] یعنی "
            "پیش‌فرض): ycurve چگالی در xcurve ضرب در n*binwidth "
            "است تا مساحتش با شمارش خانه‌ها بخواند؛ خروجی داده‌ای "
            "است، دستگیرهٔ گرافیکی نیست.\n"
            "مثال: [counts, edges, xc, yc] = histfit(randn(100,1),"
            " 10)",
            (-1, 4), "Statistics"),
    }
