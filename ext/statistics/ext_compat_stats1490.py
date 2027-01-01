# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف مستند mvtcdf را می‌بندد که پروب روی
# درخت ۱۴۸۹ نشان داد تعریف‌نشده است، در حالی که mvtpdf و
# mvtrnd و mvncdf موجودند و با آن خانوادهٔ t چندمتغیره کامل
# می‌شود. معناشناسی از صفحهٔ مستند MathWorks بازسازی شده،
# بی‌کپی کد.
"""Step 1490 (vertical toolbox depth): mvtcdf.

Probe witness before this module (mr.run_source, tree at step
1489): mvtcdf([0 0],[1 0.5;0.5 1],3) and the rectangle form
mvtcdf([-1 -1],[1 1],[1 0.5;0.5 1],3) both errored as
undefined functions, although mvtpdf/mvtrnd (step 1489) and
mvncdf already cover the rest of the family; statset('mvtcdf')
also errored as an unknown statset function.  Guard:
tests/statistics/test_vertical1490.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1490 sorts after _stats1489, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the one new name
only (statset already exists and is only intercepted for the
'mvtcdf' defaults request).

Documented semantics (MathWorks mvtcdf reference page; no
MATLAB code copied):
- y = mvtcdf(X, C, df): cumulative probability of the
  multivariate t with zero mean, correlation parameters C
  and degrees of freedom df at each row of the n-by-d matrix
  X, i.e. Pr{T(1)<=X(1), ..., T(d)<=X(d)}; y is n-by-1.
- y = mvtcdf(xl, xu, C, df): probability over the rectangle
  xl <= T <= xu, row by row; xl and xu have the same size
  and xl <= xu elementwise.
- [y, err] = mvtcdf(...): err is an estimate of the error
  in y, same size as y.
- C is symmetric positive definite d-by-d; if its diagonal
  is not 1, C is scaled to correlation form and X/xl/xu are
  not rescaled.  df is a positive scalar or a vector with n
  elements.
- [...] = mvtcdf(..., options): options from statset with
  'TolFun' (maximum absolute error tolerance; default 1e-8
  when d < 4, 1e-4 when d >= 4), 'MaxFunEvals' (default
  1e7, only when d >= 4) and 'Display' ('off' default,
  'iter', 'final'; ignored when d < 4).

Method here: d = 1 is the exact univariate t cdf difference.
d >= 2 uses the Genz sequential-conditioning transform of
the rectangle integral (Cholesky of the correlation form,
conditional t probabilities with df+i degrees of freedom at
step i), evaluated by scrambled Sobol quasi-Monte Carlo in
16 deterministic batches; err is the batch standard error,
so it is measured, not asserted.  The point count grows
with the requested TolFun and doubles while err > TolFun,
up to a cap of 2^18 points per row (and MaxFunEvals when
d >= 4).  Seeds are fixed, so repeated calls agree exactly;
the interpreter rng stream is not consumed.

Honest remainder (MATLAB is not on this machine): exact
error texts, NaN bounds (NaN y and err here), df = Inf
(rejected here as non-finite, as in mvtpdf), and the
statset('mvtcdf') struct shape (Display/MaxFunEvals/TolFun
only, TolFun empty meaning the d-dependent default) are
stated assumptions.  For d = 3 at the default TolFun 1e-8
the 2^18 cap can leave err a few times 1e-8; err reports
that honestly instead of claiming the tolerance.  Large n
is row-by-row and therefore slow, unlike MATLAB's adaptive
integrator for d < 4.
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

    import mr as _mr
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    # Gholam: نقاط Sobol هر (d, m) یک بار ساخته و کش می‌شوند
    # تا سطرهای بعدی و فراخوانی‌های بعدی همان را بازاستفاده
    # کنند؛ بذرها ثابت‌اند و خروجی قطعی است.
    _sobol_cache = {}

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

    # Gholam: آماده‌سازی C مثل mvtpdf گام ۱۴۸۹: متقارن و معین
    # مثبت چک می‌شود و به فرم همبستگی مقیاس می‌شود؛ کران‌ها
    # مقیاس نمی‌شوند، طبق مستند.
    def corr_form(v):
        C = numeric(v)
        if C is None or C.shape[0] != C.shape[1] \
                or C.shape[0] == 0 \
                or not np.all(np.isfinite(C)):
            raise EvalError(
                "mvtcdf: C ماتریس مربعی متناهی است")
        if not np.allclose(C, C.T, atol=1e-10):
            raise EvalError("mvtcdf: C متقارن است")
        C = (C + C.T) / 2.0
        diag = np.diag(C).copy()
        if np.any(diag <= 0):
            raise EvalError(
                "mvtcdf: قطر C مثبت است (معین مثبت)")
        s = np.sqrt(diag)
        R = C / np.outer(s, s)
        try:
            chol = np.linalg.cholesky(R)
        except np.linalg.LinAlgError:
            raise EvalError(
                "mvtcdf: C معین مثبت نیست")
        return R, chol

    def df_vector(v, n):
        a = numeric(v)
        if a is None or a.size == 0 \
                or not np.all(np.isfinite(a)) \
                or np.any(a <= 0):
            raise EvalError(
                "mvtcdf: df اسکالر یا بردار مثبت است")
        a = a.ravel()
        if a.size == 1:
            return np.full(n, a[0])
        if a.size != n:
            raise EvalError(
                f"mvtcdf: df اسکالر است یا به شمار سطرها "
                f"({n}) درایه دارد")
        return a

    # Gholam: گزینه‌های statset؛ فیلدهای شناخته‌شدهٔ statset
    # پذیرفته و جز سه فیلد مستند mvtcdf نادیده گرفته می‌شوند
    # تا struct ساختهٔ statset('TolFun',...) هم کار کند.
    _STATSET_FIELDS = {
        "display", "maxfunevals", "maxiter", "tolbnd",
        "tolfun", "toltypefun", "tolx", "toltypex", "gradobj",
        "jacobian", "derivstep", "funvalcheck", "robust",
        "robustwgtfun", "wgtfun", "tune", "useparallel",
        "usesubstreams", "streams", "outputfcn"}

    def parse_options(v, d):
        opts = {"tolfun": 1e-8 if d < 4 else 1e-4,
                "maxfunevals": 10_000_000,
                "display": "off"}
        if v is None:
            return opts
        a = numeric(v)
        if a is not None and a.size == 0:
            return opts
        if not isinstance(v, StructArray) or v.size != 1:
            raise EvalError(
                "mvtcdf: options ساختار statset است یا []")
        for key, val in dict(v.data[0][0]).items():
            low = str(key).lower()
            if low not in _STATSET_FIELDS:
                raise EvalError(
                    f"mvtcdf: فیلد «{key}» در options "
                    f"شناخته نیست؛ با statset بسازش")
            va = numeric(val)
            if va is not None and va.size == 0:
                continue  # empty field: documented default
            if low == "tolfun":
                if va is None or va.size != 1 \
                        or not np.isfinite(va.ravel()[0]) \
                        or va.ravel()[0] <= 0:
                    raise EvalError(
                        "mvtcdf: 'TolFun' مثبت باشد")
                opts["tolfun"] = float(va.ravel()[0])
            elif low == "maxfunevals":
                if va is None or va.size != 1 \
                        or not np.isfinite(va.ravel()[0]) \
                        or va.ravel()[0] != int(va.ravel()[0]) \
                        or va.ravel()[0] <= 0:
                    raise EvalError(
                        "mvtcdf: 'MaxFunEvals' صحیح مثبت باشد")
                opts["maxfunevals"] = int(va.ravel()[0])
            elif low == "display":
                t = text_of(val)
                if t is None or str(t).strip().lower() \
                        not in ("off", "iter", "final"):
                    raise EvalError(
                        "mvtcdf: 'Display' باید 'off' یا "
                        "'iter' یا 'final' باشد")
                opts["display"] = str(t).strip().lower()
        return opts

    def sobol_batches(d, m, row):
        # Gholam: ۱۶ دستهٔ Sobol به‌هم‌ریخته با بذر ثابت؛
        # میانگین دسته‌ها برآورد و انحرافشان خطای اندازه‌گیری‌شده
        # است. کش بر اساس (d, m) است و همهٔ سطرها همان نقاط را
        # بازاستفاده می‌کنند تا n بزرگ دوباره Sobol نسازد.
        key = (d, m)
        if key not in _sobol_cache:
            from scipy.stats import qmc
            batches = 16
            per = m // batches
            pts = []
            for b in range(batches):
                eng = qmc.Sobol(
                    d - 1, scramble=True,
                    seed=1000 + b)
                pts.append(eng.random_base2(
                    int(round(math.log2(per)))))
            _sobol_cache[key] = pts
        return _sobol_cache[key]

    def genz_row(xl, xu, chol, df, m, row):
        # Gholam: تبدیل Genz: در گام i احتمال شرطی t با
        # df+i درجهٔ آزادی است و y_i از وارون همان توزیع با
        # مقیاس sqrt((df+sum y_j^2)/(df+i)) ساخته می‌شود؛
        # انتگرال روی مکعب واحد (d-1)بعدی با Sobol گرفته
        # می‌شود. stdtr/stdtrit از scipy است (وابستگی مجاز).
        from scipy.special import stdtr, stdtrit
        d = len(xu)
        vals = []
        for W in sobol_batches(d, m, row):
            per = W.shape[0]
            f = np.ones(per)
            Y = np.zeros((per, d))
            ss = np.zeros(per)
            for i in range(d):
                off = Y[:, :i] @ chol[i, :i] if i else 0.0
                scale = np.sqrt((df + i) / (df + ss))
                dlo = stdtr(df + i,
                            (xl[i] - off) / chol[i, i] * scale)
                dhi = stdtr(df + i,
                            (xu[i] - off) / chol[i, i] * scale)
                f = f * np.maximum(dhi - dlo, 0.0)
                if i < d - 1:
                    u = np.clip(dlo + W[:, i] * (dhi - dlo),
                                1e-15, 1.0 - 1e-15)
                    Y[:, i] = stdtrit(df + i, u) / scale
                    ss = ss + Y[:, i] ** 2
            vals.append(float(f.mean()))
        vals = np.asarray(vals)
        err = float(vals.std(ddof=1) / math.sqrt(len(vals)))
        return float(vals.mean()), err

    def start_points(tol, d):
        # Gholam: شمار آغازین نقاط از TolFun می‌آید؛ d=3 در
        # تلرانس پیش‌فرض نقاط بیشتری می‌خواهد تا خطای دسته‌ای
        # به ۱e-8 نزدیک شود.
        if tol >= 1e-4:
            return 2 ** 12
        if tol >= 1e-6:
            return 2 ** 14
        if tol >= 1e-8:
            return 2 ** 18 if d == 3 else 2 ** 16
        return 2 ** 18

    def h_mvtcdf(it, a, requested):
        a = list(a)
        options = None
        # Gholam: options اگر باشد آخرین ورودی و struct یا []
        # است؛ فرم سه‌ورودی و چهارورودی هر دو آن را می‌گیرند.
        if len(a) in (4, 5) and (
                isinstance(a[-1], StructArray)
                or (numeric(a[-1]) is not None
                    and numeric(a[-1]).size == 0)):
            options = a.pop()
        if len(a) == 3:
            xu = numeric(a[0])
            xl = None
            c_arg, df_arg = a[1], a[2]
        elif len(a) == 4:
            xl = numeric(a[0])
            xu = numeric(a[1])
            c_arg, df_arg = a[2], a[3]
        else:
            raise EvalError(
                "mvtcdf سه یا چهار ورودی می‌خواهد: "
                "y = mvtcdf(X, C, df) یا "
                "y = mvtcdf(xl, xu, C, df)، با options "
                "اختیاری در پایان")
        if xu is None or xu.shape[1] == 0 or xu.shape[0] == 0:
            raise EvalError(
                "mvtcdf: X ماتریس عددی n در d است")
        if xl is None:
            xl = np.full_like(xu, -np.inf)
        elif xl.shape != xu.shape:
            raise EvalError(
                "mvtcdf: xl و xu هم‌اندازه‌اند")
        if np.any(xl > xu):
            raise EvalError(
                "mvtcdf: xl باید کوچک‌تر یا برابر xu باشد")
        _R, chol = corr_form(c_arg)
        n, d = xu.shape
        if chol.shape[0] != d:
            raise EvalError(
                "mvtcdf: بعد C با ستون‌های X نمی‌خواند")
        df = df_vector(df_arg, n)
        opts = parse_options(options, d)
        tol = opts["tolfun"]
        cap = 2 ** 18
        if d >= 4:
            # Gholam: MaxFunEvals فقط برای d>=4 مستند است و
            # سقف نقاط هر سطر را می‌بندد.
            cap = min(cap, 2 ** int(math.floor(
                math.log2(max(opts["maxfunevals"], 16)))))
        y = np.empty(n)
        err = np.empty(n)
        for r in range(n):
            lo, hi = xl[r], xu[r]
            if np.any(np.isnan(lo)) or np.any(np.isnan(hi)):
                y[r] = np.nan
                err[r] = np.nan
                continue
            if d == 1:
                # Gholam: d=1 همان tcdf تک‌متغیره است، دقیق و
                # بی‌خطای انتگرال‌گیری.
                from scipy.special import stdtr
                y[r] = float(stdtr(df[r], hi[0])
                             - stdtr(df[r], lo[0]))
                err[r] = 0.0
                continue
            m = min(start_points(tol, d), cap)
            val, e = genz_row(lo, hi, chol, df[r], m, r)
            while e > tol and m < cap:
                m = min(m * 2, cap)
                val, e = genz_row(lo, hi, chol, df[r], m, r)
            y[r] = min(max(val, 0.0), 1.0)
            err[r] = e
            if opts["display"] in ("iter", "final") and d >= 4:
                print(f"mvtcdf row {r + 1}: y={y[r]:.6g} "
                      f"err={e:.3g} points={m}")
        outs = [y.reshape(-1, 1)]
        if requested and requested >= 2:
            outs.append(err.reshape(-1, 1))
        return multi_out(it, outs)

    def h_statset_mvtcdf(it, a, requested):
        # Gholam: پیش‌فرض‌های مستند mvtcdf برای statset؛
        # TolFun خالی است چون پیش‌فرضش به d بستگی دارد و
        # خود mvtcdf آن را اعمال می‌کند.
        fields = {"Display": "off",
                  "MaxFunEvals": np.array([[10000000.0]]),
                  "TolFun": np.empty((0, 0))}
        return multi_out(
            it, [StructArray(list(fields), [[fields]])])

    HANDLERS = {"mvtcdf": h_mvtcdf}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1490_installed", False):
        _mr._statistics1490_installed = True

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
            if name == "statset" and guarded(self, name) \
                    and len(args) == 1:
                t = text_of(args[0])
                if t is not None and str(t).strip().lower() \
                        == "mvtcdf":
                    return h_statset_mvtcdf(
                        self, list(args), requested)
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    out = {}
    out["mvtcdf"] = (
        lambda it, a: h_mvtcdf(it, list(a), 1),
        "y = mvtcdf(X, C, df)  یا  y = mvtcdf(xl, xu, C, df)  "
        "یا  [y, err] = mvtcdf(...)\n"
        "احتمال تجمعی t چندمتغیره با میانگین صفر، پارامتر "
        "همبستگی C و درجهٔ آزادی df در هر سطر ماتریس n در d "
        "‏X، یعنی Pr{T<=X} درایه‌به‌درایه؛ با xl و xu احتمال "
        "مستطیل xl<=T<=xu است و err برآورد خطای y است. C "
        "متقارن و معین مثبت است و اگر قطرش ۱ نباشد به فرم "
        "همبستگی مقیاس می‌شود و کران‌ها مقیاس نمی‌شوند. df "
        "اسکالر مثبت یا بردار nتایی است. options ساختار "
        "statset با TolFun و MaxFunEvals و Display است و در "
        "پایان می‌آید؛ statset('mvtcdf') پیش‌فرض‌ها را می‌دهد.\n"
        "مثال: y = mvtcdf([0 0], [1 0.5; 0.5 1], 3)",
        (-1, 2),
        CATEGORY.get("mvtcdf",
                     CATEGORY.get("mvncdf", "Statistics")))
    return out
