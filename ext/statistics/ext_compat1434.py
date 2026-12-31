# -*- coding: utf-8 -*-
"""Step 1434 (Lane 2, vertical toolbox depth): chi2gof.

Probe witness: chi2gof(1:15,'NBins',5) returned O=[6 3 2 4],
E=[6 3 3 3], chi2stat=0.667, df=1, p=0.414.  Root cause in the
core builtin: EMin pooling stopped while len(bins) > 2+nparams,
so the left tail pooled (E 3+3=6) but the right tail stayed at
E=3 < EMin=5.  Documented semantics (MathWorks chi2gof page):
a tail bin with expected count below EMin is combined with its
neighbour until each extreme bin reaches EMin, and if the
degrees of freedom then run out, p is NaN -- pooling is not
df-preserving.  After this module the probe case gives
O=[6 3 6], E=[6 3 6], chi2stat=0, df=0, p=NaN.

Other documented forms the core got wrong, fixed here as an
override through the ext_compat mechanism (chi2gof is a core
builtin; a plain ext_vertical module redefining it is a loader
error; ext_compat* modules load last and may override;
auto-discovered from ext/statistics/, no shared index edited,
mr.py untouched).  Witness: tests/statistics/test_vertical1434.py,
53 cases, 26/53 before and 53/53 after, oracles hand binning
with scipy norm ppf/cdf and chi2 sf plus the documented
MathWorks Poisson example values, all inside the guard:

- Default NBins is 10 (core: max(5,min(10,n//5)), invented).
  NBins is a positive integer; 1 and 2 are legal and give
  df<=0 with p=NaN instead of an error.
- NParams defaults: fitted normal 2; CDF handle 0; CDF cell
  array = number of parameters in the cell (core: 0, so
  {@normcdf,mu,sigma} gave df 9 instead of 7 at 10 bins);
  Expected 0; probability distribution object = estimated
  parameter count (fitdist object: NumParameters; makedist
  object: 0).  CDF as a pd object was rejected outright by the
  core; it is evaluated through cdf(pd,.) here.
- Ctrs bin edges are the midpoints with extrapolated finite
  outer edges (documented example edges [-0.5 0.5 ... 5.5] for
  Ctrs 0:5; core returned [-inf ... inf]).
- Frequency is a weight per x value (same length as x), usable
  with Edges/Ctrs/NBins (core required Ctrs and read it as the
  bin counts directly).  n and the fitted normal are weighted.
- Expected is nonnegative (zero allowed: O=0 contributes 0,
  O>0 gives chi2stat=Inf, p=0) and may accompany NBins.
- Conflicts NBins/Ctrs/Edges (pairwise) and CDF/Expected are
  named errors instead of silently picking one; duplicate
  options, non-integer NBins/NParams/EMin/Frequency, matrix x
  and Inf in x error by name.  The invented five-observation
  minimum is gone.

Kept from the core (documented or previously verified):
equiprobable bins under the null CDF for NBins, fitted-normal
default null, E = n*diff(F(edges)) for Edges/Ctrs, Expected
used as given, right-closed bins with the first bin taking
values at edges(1), NaN in x ignored, stats fields
chi2stat/df/edges/O/E, h = (p < Alpha).

Honest remainder: pooling order when both tails are below EMin
is smaller-expected tail first (the documentation does not pin
the order; equal tails pool left-then-right, matching the
documented examples); values outside finite Edges/Ctrs edges
are clipped into the tail bins so O sums to n (unverified
against MATLAB, which is not on this machine; Octave is not
installed either, so no Octave differential -- its published
doc agrees on NBins=10, EMin pooling and cell-CDF NParams);
equiprobable edges under a discrete CDF can duplicate, in
which case interior zero-E bins follow the Expected-zero rule
above.  Semantics from the MathWorks documentation; no MATLAB
code copied.  No new dependency beyond numpy/scipy.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    multi_out = H["multi_out"]
    logical_scalar = H["logical_scalar"]

    import mr as _mr

    def err(msg):
        raise EvalError(f"chi2gof: {msg}")

    def numeric(v, what):
        if isinstance(v, (StructArray, CellArray, StringArray)) \
                or text_of(v) is not None:
            err(f"{what} عددی باشد")
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            err(f"{what} عددی باشد")
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(f"{what} حقیقی باشد")
            a = a.real
        return np.asarray(a, dtype=float)

    def scalar_int(v, what, lo):
        a = numeric(v, what)
        if a.size != 1:
            err(f"{what} اسکالر باشد")
        val = float(a.ravel()[0])
        if not math.isfinite(val) or val != int(val) or val < lo:
            err(f"{what} عدد صحیح دست‌کم {lo} باشد")
        return int(val)

    def pdobj_of(v):
        """Distribution-object struct -> (object, estimated
        parameter count) or None.

        غلام: شیء fitdist فیلد NumObservations دارد و پارامترهاش
        برآوردشده‌اند؛ شیء makedist ندارد و صفر است (مستند:
        NParams شیء توزیع شمار پارامتر برآوردشده است).
        """
        if not isinstance(v, StructArray) or v.size != 1 \
                or "DistributionName" not in v.fields \
                or "ParameterValues" not in v.fields:
            return None
        row = v.data[0][0]
        dist = row["DistributionName"]
        dist = dist if isinstance(dist, str) else text_of(dist)
        if dist is None or not str(dist).strip():
            return None
        if "NumObservations" in v.fields \
                and "NumParameters" in v.fields:
            try:
                est = int(round(float(np.asarray(
                    row["NumParameters"], dtype=float).ravel()[0])))
            except (TypeError, ValueError, IndexError):
                est = 0
        else:
            est = 0
        return v, est

    def chi2gof(it, a):  # غلام: قرارداد رجیستری (it, args) است
        if not a:
            err("[h,p,stats] = chi2gof(x) داده می‌خواهد")
        # ---- name-value pairs, conflicts are errors ----------
        rest = list(a[1:])
        if len(rest) % 2:
            err("گزینه‌ها جفت نام-مقدار باشند")
        known = {"alpha", "edges", "expected", "nbins", "cdf",
                 "ctrs", "frequency", "nparams", "emin"}
        opts = {}
        for i in range(0, len(rest), 2):
            name = rest[i] if isinstance(rest[i], str) \
                else text_of(rest[i])
            if name is None:
                err("نام گزینه رشته باشد")
            key = str(name).strip().lower()
            if key not in known:
                err(f"گزینهٔ «{name}» برای chi2gof نیست")
            if key in opts:
                err(f"گزینهٔ «{name}» دوبار داده شده است")
            opts[key] = rest[i + 1]
        # غلام: تعارض‌های مستند خطای نام‌دارند، نه انتخاب خاموش
        # یکی از دو (هسته NBins+Edges و CDF+Expected را بی‌صدا
        # یکی را برمی‌داشت).
        bin_specs = [k for k in ("nbins", "ctrs", "edges")
                     if k in opts]
        if len(bin_specs) > 1:
            err("از NBins و Ctrs و Edges فقط یکی داده شود")
        if "cdf" in opts and "expected" in opts:
            err("CDF و Expected با هم داده نمی‌شوند")

        alpha = 0.05
        if "alpha" in opts:
            av = numeric(opts["alpha"], "Alpha")
            if av.size != 1:
                err("Alpha اسکالر باشد")
            alpha = float(av.ravel()[0])
            if not 0.0 < alpha < 1.0:
                err("Alpha در بازهٔ (0,1) باشد")
        emin = scalar_int(opts["emin"], "EMin", 0) \
            if "emin" in opts else 5
        nbins = scalar_int(opts["nbins"], "NBins", 1) \
            if "nbins" in opts else None
        nparams = scalar_int(opts["nparams"], "NParams", 0) \
            if "nparams" in opts else None

        # ---- data and weights --------------------------------
        x = numeric(a[0], "x")
        if x.ndim != 2 or min(x.shape) != 1:
            err("x بردار داده باشد")
        x = x.ravel()
        if "frequency" in opts:
            w = numeric(opts["frequency"], "Frequency").ravel()
            if w.size != x.size:
                err("Frequency هم‌طول x باشد")
            if np.any(~np.isfinite(w)) or np.any(w < 0) \
                    or np.any(w != np.round(w)):
                err("Frequency شمارش صحیح نامنفی هر مقدار x است")
        else:
            w = np.ones(x.size)
        if np.any(np.isinf(x)):
            err("x متناهی باشد (NaN نادیده گرفته می‌شود)")
        keep = ~np.isnan(x)
        x, w = x[keep], w[keep]
        if x.size == 0 or w.sum() <= 0:
            err("دادهٔ غیر NaN با وزن مثبت لازم است")
        n = float(w.sum())

        # ---- null CDF ----------------------------------------
        # cdf_at(pts) -> F(pts); default_nparams per documented
        # rule for how the null was specified.
        from scipy import special as _sp
        cdf_at = None
        default_nparams = None
        if "cdf" in opts:
            spec = opts["cdf"]
            pd = pdobj_of(spec)
            if pd is not None:
                obj, default_nparams = pd

                def cdf_at(pts, obj=obj):
                    # غلام: cdf شیء توزیع از مسیر خود تراز
                    # می‌گذرد تا truncate و خانواده‌های تازه هم
                    # درست بیایند.
                    out = it.call_named(
                        "cdf",
                        [obj, np.asarray(pts, dtype=float)
                         .reshape(1, -1)], 1)
                    return np.asarray(out, dtype=float).ravel()
            elif isinstance(spec, CellArray):
                flat = [spec.data[r][c]
                        for r in range(spec.shape[0])
                        for c in range(spec.shape[1])]
                if not flat or not isinstance(
                        flat[0], _mr.FunctionHandle):
                    err("CDF دستگیرهٔ تابع، سلول {@cdf, پارامترها} "
                        "یا شیء توزیع باشد")
                handle, params = flat[0], flat[1:]
                # غلام: پیش‌فرض مستند NParams برای سلول شمار
                # پارامترهای داخل سلول است (هسته صفر می‌گذاشت).
                default_nparams = len(params)
                cdf_at = lambda pts: handle_cdf(handle, params, pts)
            elif isinstance(spec, _mr.FunctionHandle):
                default_nparams = 0
                cdf_at = lambda pts: handle_cdf(spec, [], pts)
            else:
                err("CDF دستگیرهٔ تابع، سلول {@cdf, پارامترها} یا "
                    "شیء توزیع باشد")
        elif "expected" in opts:
            default_nparams = 0
        else:
            default_nparams = 2

        def handle_cdf(handle, params, pts):
            pts = np.asarray(pts, dtype=float)
            out = it.call_handle(
                handle, [pts.reshape(1, -1)] + list(params), 1)
            vals = np.asarray(
                getattr(out, "data", out), dtype=float).ravel()
            if vals.size != pts.size:
                vals = np.array([
                    float(np.asarray(
                        getattr(it.call_handle(
                            handle,
                            [np.array([[float(p)]])]
                            + list(params), 1), "data", 0),
                        dtype=float).ravel()[0]) for p in pts])
            return np.clip(vals, 0.0, 1.0)

        def fitted_normal():
            """(mu, sd) of the weighted sample; sd uses the
            n-1 denominator like std(x) in the documented
            default {@normcdf, mean(x), std(x)}."""
            mu = float(np.sum(w * x) / n)
            if n <= 1:
                err("داده ثابت است، برازش نرمال معنا ندارد")
            var = float(np.sum(w * (x - mu) ** 2) / (n - 1))
            if var <= 0:
                err("داده ثابت است، برازش نرمال معنا ندارد")
            return mu, math.sqrt(var)

        if cdf_at is None and "expected" not in opts:
            mu, sd = fitted_normal()
            cdf_at = lambda pts: _sp.ndtr(
                (np.asarray(pts, dtype=float) - mu) / sd)
            fitted = (mu, sd)
        else:
            fitted = None

        def equiprobable_edges(cdf, nb, data):
            # غلام: وارون CDF با bisection روی براکت رشدکننده
            # از بازهٔ داده؛ برای CDF گسسته لبه‌ها ممکن است
            # تکراری شوند (باقی‌ماندهٔ صادقانه در docstring).
            lo = float(np.min(data)) - 1.0
            hi = float(np.max(data)) + 1.0
            for _ in range(200):
                if cdf(np.array([lo]))[0] <= 0.0:
                    break
                lo -= max(1.0, abs(lo))
            for _ in range(200):
                if cdf(np.array([hi]))[0] >= 1.0:
                    break
                hi += max(1.0, abs(hi))
            out = [-np.inf]
            for i in range(1, nb):
                p = i / nb
                a_lo, a_hi = lo, hi
                for _ in range(200):
                    mid = 0.5 * (a_lo + a_hi)
                    if cdf(np.array([mid]))[0] < p:
                        a_lo = mid
                    else:
                        a_hi = mid
                out.append(0.5 * (a_lo + a_hi))
            out.append(np.inf)
            return np.array(out)

        # ---- bins --------------------------------------------
        if "edges" in opts:
            edges = numeric(opts["edges"], "Edges").ravel()
            if edges.size < 2 or np.any(np.diff(edges) <= 0) \
                    or np.any(np.isnan(edges)):
                err("Edges بردار صعودی لبهٔ بازه‌هاست")
        elif "ctrs" in opts:
            ctrs = numeric(opts["ctrs"], "Ctrs").ravel()
            if ctrs.size < 1 or np.any(~np.isfinite(ctrs)) \
                    or (ctrs.size > 1
                        and np.any(np.diff(ctrs) <= 0)):
                err("Ctrs بردار صعودی مرکز بازه‌هاست")
            if ctrs.size == 1:
                edges = np.array([ctrs[0] - 0.5, ctrs[0] + 0.5])
            else:
                # غلام: لبه‌های بیرونی برون‌یابی متناهی‌اند
                # (مثال مستند [-0.5 ... 5.5])، نه ±inf هسته.
                mid = 0.5 * (ctrs[:-1] + ctrs[1:])
                edges = np.concatenate(
                    [[ctrs[0] - (mid[0] - ctrs[0])], mid,
                     [ctrs[-1] + (ctrs[-1] - mid[-1])]])
        else:
            if nbins is None:
                # غلام: پیش‌فرض مستند NBins ده است؛ با Expected
                # تنها، طول Expected شمار بازه‌هاست.
                if "expected" in opts:
                    nbins = numeric(
                        opts["expected"], "Expected").size
                else:
                    nbins = 10
            if fitted is not None:
                mu, sd = fitted
                edges = mu + sd * _sp.ndtri(
                    np.linspace(0, 1, nbins + 1))
                edges[0], edges[-1] = -np.inf, np.inf
            elif cdf_at is not None:
                edges = equiprobable_edges(cdf_at, nbins, x)
            else:
                # Expected with NBins and no CDF: bins only
                # partition the data; equiprobable under the
                # fitted normal keeps O comparable to the
                # given E (documented form is Edges/Ctrs).
                mu, sd = fitted_normal()
                edges = mu + sd * _sp.ndtri(
                    np.linspace(0, 1, nbins + 1))
                edges[0], edges[-1] = -np.inf, np.inf

        # ---- observed / expected -----------------------------
        # غلام: بازه‌ها راست‌بسته‌اند (edges(i), edges(i+1)] و
        # اولی مقدار روی edges(1) را هم می‌گیرد؛ بیرون لبه‌های
        # متناهی به بازهٔ دم کلیپ می‌شود تا مجموع O برابر n
        # بماند.
        idx = np.clip(np.searchsorted(edges, x, side="left") - 1,
                      0, len(edges) - 2)
        observed = np.bincount(idx, weights=w,
                               minlength=len(edges) - 1) \
            .astype(float)
        if "expected" in opts:
            expected = numeric(opts["expected"],
                               "Expected").ravel()
            if expected.size != observed.size:
                err("Expected به شمار بازه‌ها عنصر می‌خواهد")
            if np.any(~np.isfinite(expected)) \
                    or np.any(expected < 0):
                err("Expected نامنفی باشد")
            expected = expected.astype(float)
        else:
            expected = n * np.diff(
                np.clip(cdf_at(edges), 0.0, 1.0))
        if nparams is None:
            nparams = default_nparams

        # ---- EMin pooling, both tails ------------------------
        # غلام: علت ریشه‌ای پروب همین‌جا بود: هسته پولینگ را
        # برای حفظ df>=1 متوقف می‌کرد و دم راست با E<EMin
        # می‌ماند. مستند: هر دو دم تا رسیدن به EMin پول
        # می‌شوند و اگر df تمام شد p برابر NaN است. دم با E
        # کوچک‌تر اول پول می‌شود؛ مساوی‌ها چپ بعد راست.
        tol = emin * (1 - 1e-9)
        while len(observed) > 1 and emin > 0 and (
                expected[0] < tol or expected[-1] < tol):
            pool_left = expected[0] < tol and (
                expected[-1] >= tol
                or expected[0] <= expected[-1])
            if pool_left:
                observed = np.concatenate(
                    [[observed[0] + observed[1]], observed[2:]])
                expected = np.concatenate(
                    [[expected[0] + expected[1]], expected[2:]])
                edges = np.delete(edges, 1)
            else:
                observed = np.concatenate(
                    [observed[:-2],
                     [observed[-2] + observed[-1]]])
                expected = np.concatenate(
                    [expected[:-2],
                     [expected[-2] + expected[-1]]])
                edges = np.delete(edges, -2)

        # ---- statistic ---------------------------------------
        # غلام: E صفر مستند مجاز است: O صفر سهم صفر و O مثبت
        # آمار Inf می‌دهد، نه خطای «Expected مثبت است» هسته.
        terms = np.where(
            expected > 0,
            (observed - expected) ** 2
            / np.where(expected > 0, expected, 1.0),
            np.where(observed > 0, np.inf, 0.0))
        chi2stat = float(np.sum(terms))
        df = len(observed) - 1 - nparams
        if df >= 1:
            p = float(_sp.gammaincc(df / 2, chi2stat / 2)) \
                if math.isfinite(chi2stat) else 0.0
        else:
            p = float("nan")
        stats = StructArray(
            ["chi2stat", "df", "edges", "O", "E"], [[{
                "chi2stat": np.array([[chi2stat]]),
                "df": np.array([[float(df)]]),
                "edges": edges.reshape(1, -1),
                "O": observed.reshape(1, -1),
                "E": expected.reshape(1, -1)}]])
        return multi_out(it, [logical_scalar(p < alpha),
                              np.array([[float(p)]]), stats])

    return {
        "chi2gof": (chi2gof,
                    "[h,p,stats] = chi2gof(x[,'NBins',k|'Ctrs',c|"
                    "'Edges',e][,'CDF',cdf|'Expected',exp]"
                    "[,'NParams',m,'EMin',emin,'Frequency',f,"
                    "'Alpha',a])\n"
                    "آزمون نیکویی برازش کای‌دو: پیش‌فرض نرمال "
                    "برازش‌شده با NBins=10 بازهٔ هم‌احتمال و "
                    "NParams=2؛ CDF دستگیره یا سلول {@cdf,پارامترها} "
                    "(NParams پیش‌فرض شمار پارامتر سلول) یا شیء "
                    "توزیع makedist/fitdist؛ بازه‌های دم با "
                    "E<EMin (پیش‌فرض ۵) تا رسیدن به EMin پول "
                    "می‌شوند و با تمام‌شدن df مقدار p برابر NaN "
                    "است؛ stats.chi2stat و df و edges و O و E "
                    "دارد.\n"
                    # غلام: مثال راهنما باید خودبسنده باشد
                    "مثال: [h,p,st] = chi2gof(1:100)",
                    (-1, 3), "Statistics"),
    }
