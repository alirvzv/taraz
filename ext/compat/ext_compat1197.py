# -*- coding: utf-8 -*-
"""گام ۱۱۹۷ — دیسپچ متدهای شیء gmdistribution (لاین ۱).

رده‌های D11 و D12 از فازینگ ۱۱۹۲ (notes/fuzz/fuzz1192-fa.md):
شیء مخلوط گاوسی ساخته می‌شد (ext_fuzz346) و fitgmdist برازش
می‌کرد (ext_phase351 و ext_compat349)، اما هیچ متد مستند شیء
کار نمی‌کرد: pdf و cdf و random خطای «نام توزیع رشته است»
می‌دادند، posterior تعریف نشده بود، mahal(gm,X) خطای ساختار
می‌داد، ویژگی mu با حرف بزرگ Mu بود، NumVariables نبود،
صورت چهارخروجی cluster(gm,X) نبود و گزینهٔ Options در
fitgmdist رد می‌شد؛ ۱۲۴ + ۱۰ ناهمخوانی از ۵۲۸. بازتولید کمینهٔ
پیش از این گام: gm=gmdistribution([0;9],cat(3,1,1),[0.5 0.5]);
pdf(gm,0) خطا بود.

قرارداد (صورت‌های مستند MathWorks برای gmdistribution؛ متلب
زنده روی این ماشین نیست و نام متدها و ویژگی‌ها مستند-فرضی‌اند،
همان‌گونه که یادداشت ۱۱۹۲ ثبت کرده است؛ مقدارها در تست نگهبان
با فرم بستهٔ مستقل سنجیده می‌شوند): pdf(gm,X) چگالی مخلوط در
سطرهای X است (n در 1)، cdf(gm,x) فقط برای مخلوط یک‌بعدی و
هم‌اندازهٔ x است، posterior(gm,X) احتمال پسینی هر مؤلفه
(n در k، سطرها جمع 1)، mahal(gm,X) فاصلهٔ ماهالانوبیس مربع
به هر مؤلفه (n در k)، random(gm) یک مشاهده و random(gm,n)
ماتریس n در p از جریان rng مفسر، و [idx,nlogl,P,logpdf] =
cluster(gm,X) برچسب مؤلفهٔ بیشینهٔ پسینی و منفی لگاریتم
درست‌نمایی داده و پسینی و لگاریتم چگالی هر مشاهده است.
ویژگی‌های mu و NumVariables به ساختار شیء افزوده می‌شوند
(Mu و NumPredictors پیشین می‌مانند). گزینهٔ Options در
fitgmdist ساختار statset است: MaxIter و TolFun آن به
MaxIter و Tol برازش می‌روند و Display پذیرفته و بی‌چاپ است.

چرا دو راه: ترتیب بارگذاری لودر، نام فایل است و ext_compat1197
پیش از ext_compat349 می‌نشیند؛ 349 مالک نهایی cluster و
fitgmdist است و در cluster(gm,X) دوورودی و در fitgmdist با
Options پیش از واگذاری خطا می‌دهد، پس override سادهٔ این دو
نام در این فایل مرده است. از این رو pdf و cdf و random و
mahal و gmdistribution override می‌شوند (مالک پیشینشان
ext_compat1177 و هسته و ext_fuzz346 است و واگذاری به آن‌ها
دست‌نخورده می‌ماند)، posterior نام تازه است، و فقط برای
cluster و fitgmdist یک رهگیر باریک روی Interpreter.call_named
نصب می‌شود — همان سازوکار ext_compat1165 — که تنها وقتی
آرگومان نخست شیء مخلوط است یا fitgmdist صدا زده می‌شود
دخالت می‌کند و در غیر این صورت زنجیرهٔ پیشین بی‌تغییر اجرا
می‌گردد؛ تابع کاربر هم‌نام بر رهگیر مقدم است. mr.py دست
نخورد؛ وابستگی تازه‌ای نیست.
"""

import math as _math


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]

    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    ORIG_CAT = {}
    for _t, _ns in _mr._HELP_CATEGORIES:
        for _n in _ns:
            ORIG_CAT[_n] = _t
    CAT = "آمار و احتمال"
    S = {}

    def override(name, fn, note, arity=None):
        help_text = ORIG_HELP.get(name, name)
        if "مثال:" in help_text:
            head, tail = help_text.split("مثال:", 1)
            help_text = (head.rstrip() + "\nگام ۱۱۹۷: " + note +
                         "\nمثال:" + tail)
        else:
            help_text = help_text + "\nگام ۱۱۹۷: " + note
        S[name] = (fn, help_text,
                   arity or ORIG_ARITY.get(name, (-1, 1)),
                   ORIG_CAT.get(name, CAT))

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ---------------------------------------------------- gm object
    def gm_of(v):
        """(mu k-by-p, [cov p-by-p], props k) or None.

        A Gaussian-mixture object in Taraz is the scalar struct
        gmdistribution (ext_fuzz346) and fitgmdist
        (ext_phase351/ext_compat349) return: ModelType
        'gmdistribution' or 'fitgmdist', Mu, Sigma as a k-by-1
        cell of covariances, ComponentProportion. Anything else
        is not claimed here and falls through unchanged."""
        if not isinstance(v, StructArray) or v.size != 1:
            return None
        d = v.data[0][0]
        model_type = d.get("ModelType")
        model_type = (model_type if isinstance(model_type, str)
                      else text_of(model_type))
        if model_type is None or model_type.strip().lower() \
                not in ("gmdistribution", "fitgmdist"):
            return None
        if not all(f in d for f in
                   ("Mu", "Sigma", "ComponentProportion")):
            return None
        try:
            mu = np.asarray(d["Mu"], dtype=float)
            props = np.asarray(d["ComponentProportion"],
                               dtype=float).ravel()
        except (TypeError, ValueError):
            return None
        if mu.ndim != 2 or mu.shape[0] == 0 \
                or props.shape != (mu.shape[0],):
            return None
        sigma = d["Sigma"]
        if isinstance(sigma, CellArray):
            cells = [row[0] for row in sigma.data
                     if row and row[0] is not None]
        else:
            cells = [sigma]
        if len(cells) != mu.shape[0]:
            return None
        covs = []
        for c in cells:
            try:
                cov = np.asarray(c, dtype=float)
            except (TypeError, ValueError):
                return None
            if cov.shape != (mu.shape[1], mu.shape[1]):
                return None
            covs.append(cov)
        return mu, covs, props

    def data_of(name, v, p):
        """X as an n-by-p float matrix, or a clear error."""
        if isinstance(v, (StructArray, CellArray, str)):
            err(name, "X ماتریس عددی n در p است")
        if np.iscomplexobj(np.asarray(v)):
            err(name, "X حقیقی است")
        try:
            X = np.asarray(v, dtype=float)
        except (TypeError, ValueError):
            err(name, "X ماتریس عددی n در p است")
        if X.ndim == 0:
            X = X.reshape(1, 1)
        if X.ndim != 2:
            err(name, "X ماتریس عددی n در p است")
        if p == 1 and X.shape[1] != 1 and X.shape[0] == 1:
            X = X.T
        if X.shape[1] != p:
            err(name, f"X باید {p} ستون داشته باشد، "
                      f"{X.shape[1]} دارد")
        return X

    def log_components(name, gm, X):
        """n-by-k log of prop_j * N(x; mu_j, Sigma_j), and the
        squared Mahalanobis distances n-by-k."""
        mu, covs, props = gm
        k, p = mu.shape
        logp = np.empty((X.shape[0], k))
        dist = np.empty((X.shape[0], k))
        for j in range(k):
            try:
                chol = np.linalg.cholesky(covs[j])
            except np.linalg.LinAlgError:
                err(name, "Sigma مؤلفه معین مثبت نیست")
            sol = np.linalg.solve(chol, (X - mu[j]).T)
            dist[:, j] = np.sum(sol ** 2, axis=0)
            logdet = 2.0 * float(np.sum(np.log(np.diag(chol))))
            log_prop = (_math.log(props[j]) if props[j] > 0
                        else -_math.inf)
            logp[:, j] = (log_prop - 0.5 * (
                p * _math.log(2.0 * _math.pi) + logdet
                + dist[:, j]))
        return logp, dist

    def logpdf_posterior(name, gm, X):
        logp, _dist = log_components(name, gm, X)
        mx = np.max(logp, axis=1, keepdims=True)
        with np.errstate(invalid="ignore", divide="ignore"):
            lse = mx + np.log(np.sum(np.exp(logp - mx), axis=1,
                                     keepdims=True))
            post = np.exp(logp - lse)
        return lse.ravel(), post

    def add_properties(obj):
        """mu / NumVariables aliases on a fresh gm struct."""
        if isinstance(obj, StructArray) and obj.size == 1 \
                and gm_of(obj) is not None:
            d = obj.data[0][0]
            mu, _covs, _props = gm_of(obj)
            for field, value in (
                    ("mu", np.array(mu, dtype=float)),
                    ("NumVariables",
                     np.array([[float(mu.shape[1])]]))):
                if field not in obj.fields:
                    obj.fields.append(field)
                d[field] = value
        return obj

    # ------------------------------------------------------- methods
    def make_eval(name):
        def f(it, a):
            if a:
                gm = gm_of(a[0])
                if gm is not None:
                    if len(a) != 2:
                        err(name, f"{name}(gm,X) دو ورودی "
                                  "می‌خواهد")
                    X = data_of(name, a[1], gm[0].shape[1])
                    if name == "pdf":
                        logpdf, _post = logpdf_posterior(
                            name, gm, X)
                        return np.exp(logpdf).reshape(-1, 1)
                    if name == "posterior":
                        _logpdf, post = logpdf_posterior(
                            name, gm, X)
                        return post
                    _logp, dist = log_components(name, gm, X)
                    return dist
            if name not in ORIG:
                err(name, f"{name}(gm,X): gm شیء gmdistribution "
                          "یا fitgmdist است")
            return ORIG[name](it, list(a))
        return f

    def b_cdf(it, a):
        if a:
            gm = gm_of(a[0])
            if gm is not None:
                if len(a) != 2:
                    err("cdf", "cdf(gm,x) دو ورودی می‌خواهد")
                mu, covs, props = gm
                if mu.shape[1] != 1:
                    err("cdf", "cdf فقط برای مخلوط یک‌بعدی است؛ "
                               "برای چندبعدی pdf هست")
                if isinstance(a[1], (StructArray, CellArray, str)):
                    err("cdf", "x عددی است")
                try:
                    x = np.asarray(a[1], dtype=float)
                except (TypeError, ValueError):
                    err("cdf", "x عددی است")
                if x.ndim == 0:
                    x = x.reshape(1, 1)
                sd = np.sqrt([covs[j][0, 0]
                              for j in range(mu.shape[0])])
                z = (x.ravel()[:, None] - mu[:, 0][None, :]) \
                    / sd[None, :]
                erf = np.array([_math.erf(v / _math.sqrt(2.0))
                                for v in z.ravel()]
                               ).reshape(z.shape)
                return (0.5 * (1.0 + erf) @ props).reshape(
                    x.shape)
        return ORIG["cdf"](it, list(a))

    def b_random(it, a):
        if a:
            gm = gm_of(a[0])
            if gm is not None:
                mu, covs, props = gm
                k, p = mu.shape
                if len(a) == 1:
                    n = 1
                elif len(a) == 2:
                    try:
                        nv = np.asarray(a[1], dtype=float).ravel()
                    except (TypeError, ValueError):
                        err("random", "random(gm,n): n شمار "
                                      "مشاهده‌هاست")
                    if nv.size != 1 or nv[0] != int(nv[0]) \
                            or nv[0] < 0:
                        err("random", "random(gm,n): n عدد صحیح "
                                      "نامنفی است")
                    n = int(nv[0])
                else:
                    err("random", "random(gm) یا random(gm,n)")
                rng = it._rng
                comp = rng.choice(k, size=n, p=props)
                out = np.empty((n, p))
                for j in range(k):
                    rows = comp == j
                    if np.any(rows):
                        chol = np.linalg.cholesky(covs[j])
                        out[rows] = mu[j] + rng.standard_normal(
                            (int(np.sum(rows)), p)) @ chol.T
                return out
        return ORIG["random"](it, list(a))

    def b_gmdistribution(it, a):
        return add_properties(ORIG["gmdistribution"](it, list(a)))

    override("pdf", make_eval("pdf"),
             "pdf(gm,X) چگالی مخلوط گاوسی در سطرهای X است.")
    override("cdf", b_cdf,
             "cdf(gm,x) تابع توزیع مخلوط گاوسی یک‌بعدی است.")
    override("random", b_random,
             "random(gm) و random(gm,n) از مخلوط گاوسی "
             "نمونه می‌گیرند.")
    override("mahal", make_eval("mahal"),
             "mahal(gm,X) فاصلهٔ ماهالانوبیس مربع هر سطر X "
             "به هر مؤلفه است (n در k).")
    override("gmdistribution", b_gmdistribution,
             "شیء ویژگی‌های mu و NumVariables نیز دارد و "
             "متدهای pdf و cdf و posterior و mahal و random "
             "و cluster روی آن کار می‌کنند.")
    S["posterior"] = (
        make_eval("posterior"),
        "P = posterior(gm,X)\n"
        "احتمال پسینی هر مؤلفهٔ مخلوط گاوسی gm برای هر سطر "
        "X؛ P ماتریس n در k است و هر سطرش جمع 1 دارد. gm "
        "از gmdistribution یا fitgmdist می‌آید.\n"
        "مثال: gm=gmdistribution([0;9],cat(3,1,1),[0.5 0.5]); "
        "P=posterior(gm,[0;9])",
        (2, 1), CAT)

    # ------------------------------------- cluster / fitgmdist hook
    def cluster_gm(it, a, requested):
        if len(a) != 2:
            err("cluster", "cluster(gm,X) دو ورودی می‌خواهد")
        gm = gm_of(a[0])
        X = data_of("cluster", a[1], gm[0].shape[1])
        if requested > 4:
            err("cluster", "cluster(gm,X) چهار خروجی دارد: "
                           "[idx,nlogl,P,logpdf]")
        logpdf, post = logpdf_posterior("cluster", gm, X)
        idx = (np.argmax(post, axis=1) + 1).astype(float)
        outs = [idx.reshape(-1, 1),
                np.array([[-float(np.sum(logpdf))]]),
                post,
                logpdf.reshape(-1, 1)]
        it._nout_stack.append(requested)
        try:
            return multi_out(it, outs)
        finally:
            it._nout_stack.pop()

    def fitgmdist_args(a):
        """Translate a statset 'Options' pair to MaxIter/Tol."""
        args = list(a)
        present = set()
        for v in args[1:]:
            t = v if isinstance(v, str) else text_of(v)
            if t is not None:
                present.add(t.strip().lower())
        out = [args[0]]
        i = 1
        while i < len(args):
            t = args[i] if isinstance(args[i], str) \
                else text_of(args[i])
            if t is not None and t.strip().lower() == "options":
                if i + 1 >= len(args):
                    err("fitgmdist", "'Options' مقدار statset "
                                     "می‌خواهد")
                opts = args[i + 1]
                if not isinstance(opts, StructArray) \
                        or opts.size != 1:
                    err("fitgmdist", "'Options' ساختار statset "
                                     "است، مانند "
                                     "statset('MaxIter',100)")
                d = opts.data[0][0]
                for field, key in (("MaxIter", "MaxIter"),
                                   ("TolFun", "Tol")):
                    value = d.get(field)
                    if value is None or isinstance(
                            value, (StructArray, CellArray)):
                        continue
                    try:
                        arr = np.asarray(value, dtype=float)
                    except (TypeError, ValueError):
                        continue
                    if arr.size == 1 and np.isfinite(arr.ravel()[0]) \
                            and key.lower() not in present:
                        out += [key, np.array(arr, dtype=float)]
                display = d.get("Display")
                display = (display if isinstance(display, str)
                           else text_of(display))
                if display is not None and display.strip() \
                        and display.strip().lower() not in (
                            "off", "final", "iter"):
                    err("fitgmdist", "Display در Options یکی از "
                                     "'off' و 'final' و 'iter' "
                                     "است")
                i += 2
            else:
                out.append(args[i])
                i += 1
        return out

    if not getattr(_mr, "_compat1197_installed", False):
        _mr._compat1197_installed = True
        orig_call_named = _mr.Interpreter.call_named

        def call_named(self, name, args, requested=1):
            if name in ("cluster", "fitgmdist") and args \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                if name == "cluster" \
                        and gm_of(args[0]) is not None:
                    return cluster_gm(self, list(args), requested)
                if name == "fitgmdist":
                    result = orig_call_named(
                        self, name, fitgmdist_args(list(args)),
                        requested)
                    return add_properties(result)
            return orig_call_named(self, name, args, requested)

        _mr.Interpreter.call_named = call_named

    return S
