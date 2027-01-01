# -*- coding: utf-8 -*-
# Gholam: این فایل دو شکاف مستند جعبه‌ابزار آمار را می‌بندد که
# پروب روی درخت ۱۴۸۶ نشان داد تعریف‌نشده‌اند: mlecov (هم‌خانوادهٔ
# mle موجود) و ecdfhist (هم‌خانوادهٔ ecdf موجود). هر دو از
# معناشناسی مستند MathWorks بازسازی شده‌اند، بی‌کپی کد.
"""Step 1487 (Lane 2, vertical toolbox depth): mlecov and
ecdfhist.

Probe witness before this module (mr.run_source, tree at step
1486): mlecov([2 1],[1 2 3 4]) and
ecdfhist([0.25 0.5 0.75 1],[1 2 3 4]) both errored as
undefined functions, although mle and ecdf were already deep
(ecdf censoring and survivor form verified in the probe).
Corpus re-measured first on the same tree: 144/144.
Guard: tests/statistics/test_vertical1487.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1487 sorts after _stats1486, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the two new
names only.

Documented semantics (MathWorks mlecov reference page, read
2027-01-01; no MATLAB code copied):
- acov = mlecov(params,data,'pdf',pdf) / 'logpdf' / 'nloglf'
  returns the p-by-p asymptotic covariance of the MLEs: a
  finite-difference Hessian of the loglikelihood at params,
  negated and inverted.  The custom pdf/logpdf accepts the
  data vector then the parameters one by one (a cell array
  {handle, extra...} appends extra arguments); nloglf
  accepts (params, data, cens, freq) and, with
  'TruncationBounds', a fifth trunc argument.
- Name-values: 'cdf' and 'logsf' companions for censored or
  truncated data (both pdf+cdf, or both logpdf+logsf, are
  required then), 'Censoring' (0 observed, -1 left, 1 right),
  'Frequency', 'TruncationBounds', 'Options'.  data may be a
  two-column interval matrix ([t,t], [-Inf,t], [t,Inf],
  [t1,t2]); then 'Censoring' is ignored.  NaN rows in data,
  censoring or frequency are ignored.
- [n,c] = ecdfhist(f,x) / ecdfhist(f,x,m) /
  ecdfhist(f,x,centers): histogram heights and bin centres
  from ecdf output; default 10 bins, heights normalised so
  the histogram area is 1 (density estimate).  The mass of
  a bin is the sum of the cdf increments diff(f) at the
  points x(2:end) closest to its centre (ties to the lower
  centre), divided by the bin width.  'edges' name-value
  (the form generated code uses) bins by interval instead.

Honest remainder (MATLAB is not on this machine): exact
finite-difference steps and the singular-Hessian fallback
(pseudo-inverse here), the default-bin centre placement
(equally spaced from min(x) to max(x), the hist convention),
'Options'/GradObj handling (accepted, gradient unused), and
exact error texts are stated assumptions, not verified facts.
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    TableArray = H["TableArray"]
    name_value = H["name_value"]

    import mr as _mr
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    def err(fn, msg):
        raise EvalError(f"{fn}: {msg}")

    def numeric(v):
        if text_of(v) is not None or isinstance(
                v, (StructArray, CellArray, TableArray)):
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    # -------------------------------------------------- mlecov
    def split_handle(fn, v):
        # Gholam: فرم سلولی {handle, extra...} مستند است؛
        # آرگومان‌های اضافه پس از پارامترها می‌نشینند.
        if isinstance(v, CellArray):
            flat = [c for row in v.data for c in row]
            if not flat or not isinstance(
                    flat[0], _mr.FunctionHandle):
                err(fn, "سلول باید {handle, extra...} باشد")
            return flat[0], flat[1:]
        if isinstance(v, _mr.FunctionHandle):
            return v, []
        err(fn, "تابع سفارشی handle یا سلول {handle,...} است")

    def call_custom(it, fn, spec, data_col, params):
        handle, extra = spec
        args = [data_col] + [np.array([[p]]) for p in params] \
            + list(extra)
        out = it.call_handle(handle, args, 1)
        a = numeric(out)
        if a is None or a.size != len(data_col):
            err(fn, "تابع سفارشی باید برای هر داده یک مقدار "
                "برگرداند")
        return a.ravel(order="F")

    def h_mlecov(it, a, requested):
        if len(a) < 4:
            err("mlecov", "acov = mlecov(params, data, "
                "'pdf', pdf) می‌خواهد")
        pa = numeric(a[0])
        if pa is None or pa.size == 0 or min(pa.shape) != 1:
            err("mlecov", "params بردار پارامترهاست")
        params = pa.ravel(order="F")
        da = numeric(a[1])
        if da is None or da.size == 0:
            err("mlecov", "data بردار یا ماتریس دوس‌تونی است")
        interval = da.shape[1] == 2 and da.shape[0] != 1
        if not interval and min(da.shape) != 1:
            err("mlecov", "data بردار یا ماتریس دوس‌تونی است")
        # Gholam: جفت‌های نام-مقدار از آرگومان سوم؛ دقیقاً
        # یکی از pdf/logpdf/nloglf باید باشد.
        rest = list(a[2:])
        if len(rest) % 2:
            err("mlecov", "جفت نام-مقدار ناقص است")
        opts = {}
        for i in range(0, len(rest), 2):
            key = text_of(rest[i])
            if key is None:
                err("mlecov", "نام گزینه متن است")
            opts[key.lower()] = rest[i + 1]
        kinds = [k for k in ("pdf", "logpdf", "nloglf")
                 if k in opts]
        if len(kinds) != 1:
            err("mlecov", "دقیقاً یکی از 'pdf' و 'logpdf' و "
                "'nloglf' لازم است")
        kind = kinds[0]
        for key in opts:
            if key not in ("pdf", "logpdf", "nloglf", "cdf",
                           "logsf", "censoring", "frequency",
                           "truncationbounds", "options"):
                err("mlecov", f"گزینهٔ «{key}» برای mlecov "
                    "نیست")
        trunc = None
        if "truncationbounds" in opts:
            ta = numeric(opts["truncationbounds"])
            if ta is None or ta.size != 2:
                err("mlecov", "TruncationBounds دو عدد است")
            trunc = ta.ravel(order="F")
            if not trunc[0] < trunc[1]:
                err("mlecov", "در TruncationBounds باید "
                    "lo<hi باشد")
        n = da.shape[0] if interval else da.size
        cens = np.zeros(n)
        if "censoring" in opts and not interval:
            ca = numeric(opts["censoring"])
            if ca is None or ca.size != n:
                err("mlecov", "Censoring هم‌طول data است")
            cens = ca.ravel(order="F")
            if not set(np.unique(cens[~np.isnan(cens)])) \
                    <= {-1.0, 0.0, 1.0}:
                err("mlecov", "Censoring فقط 0 و ‎-1 و 1 است")
        freq = np.ones(n)
        if "frequency" in opts:
            fa = numeric(opts["frequency"])
            if fa is None or fa.size != n:
                err("mlecov", "Frequency هم‌طول data است")
            freq = fa.ravel(order="F")
        # Gholam: سطرهای NaN در data/censoring/frequency
        # طبق مستند نادیده گرفته می‌شوند.
        if interval:
            keep = ~np.isnan(da).any(axis=1) \
                & ~np.isnan(freq)
            data2 = da[keep]
            freq_k = freq[keep]
            cens_k = np.zeros(len(freq_k))
            data_arg = data2
        else:
            x = da.ravel(order="F")
            keep = ~np.isnan(x) & ~np.isnan(cens) \
                & ~np.isnan(freq)
            x, cens_k, freq_k = x[keep], cens[keep], freq[keep]
            data_arg = x.reshape(-1, 1)
        if len(freq_k) == 0:
            err("mlecov", "دادهٔ معتبر نمانده است")

        spec = split_handle("mlecov", opts[kind])
        cdf_spec = split_handle("mlecov", opts["cdf"]) \
            if "cdf" in opts else None
        logsf_spec = split_handle("mlecov", opts["logsf"]) \
            if "logsf" in opts else None

        def log_cdf_at(it_, pts, p):
            # Gholam: log F از cdf یا از logsf؛ هر کدام که
            # کاربر داده باشد.
            colv = np.asarray(pts, dtype=float).reshape(-1, 1)
            if cdf_spec is not None:
                v = call_custom(it_, "mlecov", cdf_spec,
                                colv, p)
                with np.errstate(divide="ignore",
                                 invalid="ignore"):
                    return np.log(np.clip(v, 0.0, 1.0))
            if logsf_spec is not None:
                ls = call_custom(it_, "mlecov", logsf_spec,
                                 colv, p)
                return np.log1p(-np.exp(np.minimum(ls, 0.0)))
            err("mlecov", "برای دادهٔ سانسورشده یا برش‌خورده "
                "'cdf' یا 'logsf' هم لازم است")

        def log_sf_at(it_, pts, p):
            colv = np.asarray(pts, dtype=float).reshape(-1, 1)
            if logsf_spec is not None:
                return call_custom(it_, "mlecov", logsf_spec,
                                   colv, p)
            if cdf_spec is not None:
                v = call_custom(it_, "mlecov", cdf_spec,
                                colv, p)
                with np.errstate(divide="ignore",
                                 invalid="ignore"):
                    return np.log(np.clip(1.0 - v, 0.0, 1.0))
            err("mlecov", "برای دادهٔ سانسورشده یا برش‌خورده "
                "'cdf' یا 'logsf' هم لازم است")

        def loglik(p):
            if kind == "nloglf":
                handle, extra = spec
                args = [np.array([p], dtype=float), data_arg,
                        cens_k.reshape(-1, 1),
                        freq_k.reshape(-1, 1)]
                if trunc is not None:
                    args.append(np.array([trunc], dtype=float))
                out = it.call_handle(handle, args + list(extra),
                                     1)
                va = numeric(out)
                if va is None or va.size != 1:
                    err("mlecov", "nloglf یک اسکالر برمی‌گرداند")
                return -float(va.ravel()[0])
            if interval:
                lo, hi = data2[:, 0], data2[:, 1]
                exact = lo == hi
                ll = np.zeros(len(lo))
                if exact.any():
                    ll[exact] = log_pdf_at(lo[exact], p)
                rest_m = ~exact
                if rest_m.any():
                    # Gholam: جرم بازه F(hi)-F(lo)؛ با
                    # logsf هم از sf(lo)-sf(hi) درمی‌آید.
                    f_hi = np.exp(log_cdf_at(it, hi[rest_m], p))
                    f_lo = np.exp(log_cdf_at(it, lo[rest_m], p))
                    with np.errstate(divide="ignore",
                                     invalid="ignore"):
                        ll[rest_m] = np.log(
                            np.clip(f_hi - f_lo, 0.0, None))
            else:
                ll = np.zeros(len(x))
                obs = cens_k == 0
                if obs.any():
                    ll[obs] = log_pdf_at(x[obs], p)
                if (cens_k == 1).any():
                    ll[cens_k == 1] = log_sf_at(
                        it, x[cens_k == 1], p)
                if (cens_k == -1).any():
                    ll[cens_k == -1] = log_cdf_at(
                        it, x[cens_k == -1], p)
            if trunc is not None:
                mass = np.exp(log_cdf_at(it, [trunc[1]], p)) \
                    - np.exp(log_cdf_at(it, [trunc[0]], p))
                if mass[0] <= 0:
                    err("mlecov", "برش جرم مثبت ندارد")
                ll = ll - math.log(mass[0])
            return float(np.sum(freq_k * ll))

        def log_pdf_at(pts, p):
            colv = np.asarray(pts, dtype=float).reshape(-1, 1)
            if kind == "logpdf":
                return call_custom(it, "mlecov", spec, colv, p)
            v = call_custom(it, "mlecov", spec, colv, p)
            with np.errstate(divide="ignore", invalid="ignore"):
                return np.log(v)

        # Gholam: هسین تفاضل محدود مرکزی لگ‌درست‌نمایی؛
        # گام eps^(1/4) نسبی، و acov منفیِ وارون هسین است.
        p = params
        k = len(p)
        h = (np.finfo(float).eps ** 0.25) \
            * np.maximum(np.abs(p), 1.0)
        f0 = loglik(p)
        hess = np.zeros((k, k))
        for i in range(k):
            pi = p.copy(); pi[i] += h[i]
            mi = p.copy(); mi[i] -= h[i]
            hess[i, i] = (loglik(pi) - 2.0 * f0
                          + loglik(mi)) / h[i] ** 2
            for j in range(i + 1, k):
                pp = p.copy(); pp[i] += h[i]; pp[j] += h[j]
                pm = p.copy(); pm[i] += h[i]; pm[j] -= h[j]
                mp = p.copy(); mp[i] -= h[i]; mp[j] += h[j]
                mm = p.copy(); mm[i] -= h[i]; mm[j] -= h[j]
                hess[i, j] = hess[j, i] = (
                    loglik(pp) - loglik(pm) - loglik(mp)
                    + loglik(mm)) / (4.0 * h[i] * h[j])
        try:
            acov = -np.linalg.inv(hess)
        except np.linalg.LinAlgError:
            acov = -np.linalg.pinv(hess)
        acov = (acov + acov.T) / 2.0
        return multi_out(it, [acov])

    # ------------------------------------------------ ecdfhist
    def h_ecdfhist(it, a, requested):
        if len(a) < 2:
            err("ecdfhist", "[n, c] = ecdfhist(f, x) "
                "می‌خواهد")
        fa, xa = numeric(a[0]), numeric(a[1])
        if fa is None or xa is None or fa.size != xa.size \
                or fa.size < 2 or min(fa.shape) != 1 \
                or min(xa.shape) != 1:
            err("ecdfhist", "f و x بردارهای هم‌طول خروجی "
                "ecdf اند")
        f = fa.ravel(order="F")
        x = xa.ravel(order="F")
        masses = np.diff(f)
        pts = x[1:]
        rest = list(a[2:])
        edges = None
        centers = None
        if rest and text_of(rest[0]) is not None:
            opts = name_value("ecdfhist", rest, ["edges"])
            ea = numeric(opts["edges"])
            if ea is None or ea.size < 2 \
                    or min(ea.shape) != 1:
                err("ecdfhist", "edges بردار لبه‌هاست")
            edges = ea.ravel(order="F")
            if np.any(np.diff(edges) <= 0):
                err("ecdfhist", "edges صعودی است")
        elif rest:
            if len(rest) != 1:
                err("ecdfhist", "آرگومان سوم m یا centers "
                    "است")
            ca = numeric(rest[0])
            if ca is None or ca.size == 0:
                err("ecdfhist", "m یا centers عددی است")
            if ca.size == 1:
                m = int(ca.ravel()[0])
                if m < 1 or ca.ravel()[0] != m:
                    err("ecdfhist", "m شمار بین‌هاست")
                centers = np.linspace(x.min(), x.max(), m) \
                    if m > 1 else np.array(
                        [(x.min() + x.max()) / 2.0])
            else:
                centers = ca.ravel(order="F")
                if np.any(np.diff(centers) <= 0):
                    err("ecdfhist", "centers صعودی است")
        else:
            centers = np.linspace(x.min(), x.max(), 10)
        if edges is not None:
            # Gholam: فرم edges کد تولیدشده؛ جرم هر بازه
            # [e_i, e_{i+1}) و بازهٔ آخر بسته است.
            widths = np.diff(edges)
            idx = np.clip(np.searchsorted(edges, pts,
                                          side="right") - 1,
                          0, len(widths) - 1)
            inside = (pts >= edges[0]) & (pts <= edges[-1])
            heights = np.zeros(len(widths))
            np.add.at(heights, idx[inside], masses[inside])
            heights = heights / widths
            centers_out = (edges[:-1] + edges[1:]) / 2.0
        else:
            if len(centers) == 1:
                width = x.max() - x.min()
                widths = np.array([width if width > 0 else 1.0])
            else:
                # Gholam: پهنای بین از فاصلهٔ مرکزها؛ برای
                # مرکزهای نابرابر میانگین دو همسایه است.
                d = np.diff(centers)
                widths = np.empty(len(centers))
                widths[0] = d[0]
                widths[-1] = d[-1]
                if len(centers) > 2:
                    widths[1:-1] = (d[:-1] + d[1:]) / 2.0
            # Gholam: هر جرم به نزدیک‌ترین مرکز می‌رود و
            # تساوی مال مرکز پایین‌تر است.
            dist = np.abs(pts[:, None] - centers[None, :])
            idx = np.argmin(dist, axis=1)
            heights = np.zeros(len(centers))
            np.add.at(heights, idx, masses)
            heights = heights / widths
            centers_out = centers
        return multi_out(it, [heights.reshape(1, -1),
                              centers_out.reshape(1, -1)])

    HANDLERS = {"mlecov": h_mlecov, "ecdfhist": h_ecdfhist}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1487_installed", False):
        _mr._statistics1487_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if name in HANDLERS and guarded(self, name):
                out = HANDLERS[name](self, list(args),
                                     requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    out = {}
    out["mlecov"] = (
        lambda it, a: h_mlecov(it, list(a), 1),
        "acov = mlecov(params, data, 'pdf', pdf)\n"
        "acov = mlecov(params, data, 'logpdf', logpdf, "
        "'logsf', logsf, 'Censoring', cens)\n"
        "کوواریانس مجانبی برآوردگرهای بیشینهٔ درست‌نمایی: "
        "هسین تفاضل محدود لگ‌درست‌نمایی در params، منفی و "
        "وارون‌شده؛ خروجی ماتریس p در p است و خطای معیار "
        "sqrt(diag(acov)) است. تابع سفارشی داده و پارامترها "
        "را یکی‌یکی می‌گیرد (فرم سلولی {handle, extra...} "
        "هم هست) و 'nloglf' فرم (params, data, cens, freq) "
        "را. برای دادهٔ سانسورشده یا برش‌خورده جفت pdf+cdf "
        "یا logpdf+logsf لازم است؛ 'Frequency' و "
        "'TruncationBounds' و دادهٔ بازه‌ای دوس‌تونی هم "
        "پشتیبانی می‌شوند و سطرهای NaN نادیده گرفته "
        "می‌شوند.\n"
        "مثال: phat = mle([1; 2; 3; 4]); acov = mlecov(phat, "
        "[1; 2; 3; 4], 'pdf', @(x, mu, sigma) "
        "normpdf(x, mu, sigma))",
        (-1, 1), CATEGORY.get("mlecov", "Statistics"))
    out["ecdfhist"] = (
        lambda it, a: h_ecdfhist(it, list(a), 1),
        "[n, c] = ecdfhist(f, x)\n"
        "[n, c] = ecdfhist(f, x, m)\n"
        "[n, c] = ecdfhist(f, x, centers)\n"
        "هیستوگرام از خروجی ecdf: ارتفاع n و مرکز c بین‌ها؛ "
        "پیش‌فرض ۱۰ بین و ارتفاع‌ها چنان نرمال‌اند که مساحت "
        "هیستوگرام ۱ شود (برآورد چگالی). جرم هر بین جمع "
        "افزایش‌های diff(f) در نقطه‌های x(2:end) نزدیک‌ترین "
        "به مرکزش است، تقسیم بر پهنای بین؛ فرم 'edges' هم "
        "هست.\n"
        "مثال: [f, x] = ecdf([1; 2; 3; 4]); [n, c] = "
        "ecdfhist(f, x, 4)",
        (-1, 2), CATEGORY.get("ecdfhist", "Statistics"))
    return out
