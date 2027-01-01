# -*- coding: utf-8 -*-
# Gholam: این فایل دو شکاف مستند mvtpdf و mvtrnd را می‌بندد که
# پروب روی درخت ۱۴۸۸ نشان داد تعریف‌نشده‌اند، در حالی که
# mvnpdf و mvnrnd و mvncdf موجودند و خانوادهٔ t چندمتغیره فقط
# mvtcdf را هم کم دارد. معناشناسی از صفحه‌های مستند MathWorks
# بازسازی شده، بی‌کپی کد.
"""Step 1489 (vertical toolbox depth): mvtpdf + mvtrnd.

Probe witness before this module (mr.run_source, tree at step
1488): mvtpdf([0 0],[1 0.5;0.5 1],3) and
mvtrnd([1 0.5;0.5 1],3,5) both errored as undefined functions,
although mvnpdf/mvnrnd/mvncdf already cover the multivariate
normal family.  Guard: tests/statistics/test_vertical1489.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1489 sorts after _stats1488b, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the two new names
only.

Documented semantics (MathWorks mvtpdf/mvtrnd reference pages;
no MATLAB code copied):
- y = mvtpdf(X, C, df): multivariate Student's t density with
  zero mean, correlation parameters C and degrees of freedom
  df, at each row of the n-by-d matrix X; y is n-by-1.  C is
  symmetric positive definite d-by-d, typically a correlation
  matrix; if its diagonal is not 1, C is scaled to correlation
  form and X is not rescaled.  df is a positive scalar or a
  vector with n elements.  Density:
  Gamma((df+d)/2) / (Gamma(df/2) (df*pi)^(d/2) sqrt(det C))
  * (1 + x' C^-1 x / df)^(-(df+d)/2), with C in correlation
  form.  For d = 1 this is exactly the univariate t density.
- r = mvtrnd(C, df, cases): cases-by-d random vectors from
  the same distribution; cases defaults to 1 and df is a
  positive scalar or a vector with cases elements.  C is
  scaled to correlation form as above, so for df > 2 the
  covariance of r is df/(df-2) times the correlation form of
  C, not C itself.  Draws use the latent representation
  Z / sqrt(W/df) with Z normal with covariance C (correlation
  form) and W chi-square with df degrees of freedom, from the
  interpreter rng stream.

Honest remainder (MATLAB is not on this machine): exact error
texts, NaN propagation in X (NaN rows give NaN here), df = Inf
(rejected here as non-finite), cases = 0 (rejected here, as
mvnrnd rejects n < 1 in this tree) and mvtrnd with a df vector
but no cases argument (cases taken as numel(df) here) are
stated assumptions, not verified facts.  Random streams do not
match MATLAB's, as with every rng builtin in this tree.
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

    # Gholam: آماده‌سازی مشترک C برای هر دو تابع: متقارن و
    # معین مثبت بودن چک می‌شود و بعد C به فرم همبستگی مقیاس
    # می‌شود (قطر ۱)؛ X و خروجی مقیاس نمی‌شوند، طبق مستند.
    def corr_form(name, v):
        C = numeric(v)
        if C is None or C.shape[0] != C.shape[1] \
                or C.shape[0] == 0 \
                or not np.all(np.isfinite(C)):
            raise EvalError(
                f"{name}: C ماتریس مربعی متناهی است")
        if not np.allclose(C, C.T, atol=1e-10):
            raise EvalError(f"{name}: C متقارن است")
        C = (C + C.T) / 2.0
        d = np.diag(C).copy()
        if np.any(d <= 0):
            raise EvalError(
                f"{name}: قطر C مثبت است (معین مثبت)")
        s = np.sqrt(d)
        R = C / np.outer(s, s)
        try:
            chol = np.linalg.cholesky(R)
        except np.linalg.LinAlgError:
            raise EvalError(
                f"{name}: C معین مثبت نیست")
        return R, chol

    def df_vector(name, v, n):
        # Gholam: df اسکالر یا بردار nتایی مثبت متناهی؛
        # خروجی همیشه بردار ستونی nتایی است.
        a = numeric(v)
        if a is None or a.size == 0 \
                or not np.all(np.isfinite(a)) \
                or np.any(a <= 0):
            raise EvalError(
                f"{name}: df اسکالر یا بردار مثبت است")
        a = a.ravel()
        if a.size == 1:
            return np.full(n, a[0])
        if a.size != n:
            raise EvalError(
                f"{name}: df اسکالر است یا به شمار سطرها "
                f"({n}) درایه دارد")
        return a

    def h_mvtpdf(it, a, requested):
        if len(a) != 3:
            raise EvalError(
                "mvtpdf سه ورودی می‌خواهد: "
                "y = mvtpdf(X, C, df)")
        X = numeric(a[0])
        if X is None or X.shape[1] == 0:
            raise EvalError(
                "mvtpdf: X ماتریس عددی n در d است")
        R, chol = corr_form("mvtpdf", a[1])
        n, d = X.shape
        if R.shape[0] != d:
            raise EvalError(
                "mvtpdf: بعد C با ستون‌های X نمی‌خواند")
        df = df_vector("mvtpdf", a[2], n)
        # Gholam: فرم درجهٔ دوم x'R^-1x با حل مثلثی کولسکی و
        # چگالی در فضای لگاریتمی تا df یا d بزرگ سرریز نکند.
        sol = np.linalg.solve(chol, X.T)
        q = np.sum(sol * sol, axis=0)
        logdet = 2.0 * float(np.sum(np.log(np.diag(chol))))
        lgamma = np.vectorize(math.lgamma)
        logy = (lgamma((df + d) / 2.0) - lgamma(df / 2.0)
                - 0.5 * d * np.log(df * math.pi)
                - 0.5 * logdet
                - 0.5 * (df + d) * np.log1p(q / df))
        y = np.exp(logy)
        # Gholam: سطر NaN چگالی NaN می‌دهد و سطر بی‌نهایت
        # چگالی صفر؛ q برای هر دو NaN/inf می‌شود و exp همان
        # را می‌سازد، این‌جا صریح نگه داشته می‌شود.
        y = np.where(np.isnan(q), np.nan, y)
        return multi_out(it, [y.reshape(-1, 1)])

    def h_mvtrnd(it, a, requested):
        if not 2 <= len(a) <= 3:
            raise EvalError(
                "mvtrnd دو یا سه ورودی می‌خواهد: "
                "r = mvtrnd(C, df, cases)")
        R, chol = corr_form("mvtrnd", a[0])
        d = R.shape[0]
        cases = None
        if len(a) == 3:
            ca = numeric(a[2])
            if ca is None or ca.size != 1 \
                    or not np.isfinite(ca.ravel()[0]) \
                    or ca.ravel()[0] != int(ca.ravel()[0]) \
                    or ca.ravel()[0] < 1:
                raise EvalError(
                    "mvtrnd: cases عدد صحیح مثبت است")
            cases = int(ca.ravel()[0])
        if cases is None:
            # Gholam: بی cases، df برداری شمار سطرها را
            # می‌سازد و df اسکالر یک سطر می‌دهد (فرض صریح).
            da = numeric(a[1])
            cases = int(da.size) if da is not None \
                and da.size > 1 else 1
        df = df_vector("mvtrnd", a[1], cases)
        # Gholam: نمایش نهفتهٔ مستند: Z نرمال با کوواریانس
        # فرم همبستگی C تقسیم بر sqrt(W/df) با W کای‌دو؛
        # هر دو از جریان rng مفسر می‌آیند تا rng(seed) کار کند.
        rng = getattr(it, "_rng", None)
        if rng is None:
            rng = np.random.default_rng()
        z = rng.standard_normal((cases, d)) @ chol.T
        w = rng.chisquare(df)
        r = z / np.sqrt(w / df).reshape(-1, 1)
        return multi_out(it, [r])

    HANDLERS = {"mvtpdf": h_mvtpdf, "mvtrnd": h_mvtrnd}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1489_installed", False):
        _mr._statistics1489_installed = True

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
    out["mvtpdf"] = (
        lambda it, a: h_mvtpdf(it, list(a), 1),
        "y = mvtpdf(X, C, df)\n"
        "چگالی t چندمتغیره با میانگین صفر، پارامتر همبستگی C "
        "و درجهٔ آزادی df در هر سطر ماتریس n در d ‏X؛ y ستونی "
        "nتایی است. C متقارن و معین مثبت d در d است و اگر قطرش "
        "۱ نباشد به فرم همبستگی مقیاس می‌شود و X مقیاس نمی‌شود. "
        "df اسکالر مثبت یا بردار nتایی است. در d=1 همان چگالی "
        "t تک‌متغیره (tpdf) است.\n"
        "مثال: y = mvtpdf([0 0], [1 0.6; 0.6 1], 5)",
        (-1, 1),
        CATEGORY.get("mvtpdf",
                     CATEGORY.get("mvnpdf", "Statistics")))
    out["mvtrnd"] = (
        lambda it, a: h_mvtrnd(it, list(a), 1),
        "r = mvtrnd(C, df, cases)\n"
        "عددهای تصادفی t چندمتغیره با میانگین صفر، پارامتر "
        "همبستگی C و درجهٔ آزادی df؛ r ماتریس cases در d است "
        "و cases پیش‌فرض ۱ است. C اگر قطرش ۱ نباشد به فرم "
        "همبستگی مقیاس می‌شود، پس کوواریانس r برای df>2 برابر "
        "df/(df-2) ضرب‌در فرم همبستگی C است. df اسکالر مثبت "
        "یا بردار casesتایی است و قرعه از جریان rng می‌آید.\n"
        "مثال: rng(1); r = mvtrnd([1 0.5; 0.5 1], 3, 100)",
        (-1, 1),
        CATEGORY.get("mvtrnd",
                     CATEGORY.get("mvnrnd", "Statistics")))
    return out
