# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف مستند خانوادهٔ لاگ‌لاجستیک را
# می‌بندد که پروب روی درخت ۱۴۹۲ نشان داد هر پنج‌تایش
# تعریف‌نشده‌اند: loglogisticpdf و loglogisticcdf و
# loglogisticinv و loglogisticrnd و loglogisticstat، در
# حالی که makedist('Loglogistic') و فرم عمومی
# pdf('Loglogistic',...) از پیش هست. معناشناسی از صفحه‌های
# مستند MathWorks بازسازی شده، بی‌کپی کد.
"""Step 1493 (vertical toolbox depth): log-logistic family.

Probe witness before this module (mr.run_source, tree at step
1492): loglogisticpdf(1,0,1), loglogisticcdf(1,0,1),
loglogisticinv(0.5,0,1), loglogisticrnd(0,1) and
loglogisticstat(0,1) all errored as undefined functions,
although makedist('Loglogistic','mu',0,'sigma',0.25) already
evaluates (pdf 1 at x=1, cdf 1/2, icdf 1, mean 1.11072073,
var 0.33709578) and pdf('Loglogistic',1,0,1) = 1/4.  Guard:
tests/statistics/test_vertical1493.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1493 sorts after _stats1492, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the five new
names only.  makedist itself is not touched.

Documented semantics (MathWorks loglogisticpdf/
loglogisticcdf/loglogisticinv/loglogisticrnd/
loglogisticstat reference pages; no MATLAB code copied):
- y = loglogisticpdf(x, mu, sigma): density of the
  log-logistic distribution with log scale mu and log shape
  sigma > 0; if Y ~ Logistic(mu, sigma) then X = exp(Y), so
  support is x > 0.
- y = loglogisticcdf(x, mu, sigma): cumulative probability.
- x = loglogisticinv(p, mu, sigma): inverse cdf, p in [0, 1].
- r = loglogisticrnd(mu, sigma), r = loglogisticrnd(mu,
  sigma, m, n, ...) and r = loglogisticrnd(mu, sigma,
  [m n ...]): random draws; with a size, mu/sigma are
  scalars (the unifrnd/betarnd contract in this tree),
  without a size array parameters broadcast.
- [m, v] = loglogisticstat(mu, sigma): mean
  exp(mu)*pi*sigma/sin(pi*sigma) for sigma < 1, Inf for
  sigma >= 1; variance exp(2*mu)*(2*pi*sigma/sin(2*pi*sigma)
  - (pi*sigma/sin(pi*sigma))^2) for sigma < 0.5, Inf for
  sigma >= 0.5.
- x/p and mu/sigma broadcast elementwise, as with betapdf.
  Invalid parameters (sigma <= 0 or non-finite mu/sigma, or p
  outside [0, 1]) give NaN elementwise, the betapdf/unifpdf
  convention in this tree, not an error.

Method here: closed forms through z = (ln x - mu)/sigma.
cdf = 1/(1+exp(-z)) computed in the stable branch, pdf =
cdf*(1-cdf)/(sigma*x) for x > 0 (zero for x <= 0), inv(p) =
exp(mu + sigma*ln(p/(1-p))), rnd by inverse transform of the
interpreter rng stream (so rng(seed) reproduces them; the
stream itself does not match MATLAB's, as with every rng
builtin in this tree).  The stat formulas were verified
differentially against SciPy fisk (c = 1/sigma,
scale = exp(mu)) before use, not taken on memory.

Honest remainder (MATLAB is not on this machine): exact
error texts; NaN for invalid parameters follows this tree's
other distribution families.  One known seam: the existing
makedist('Loglogistic') path returns var = NaN at sigma = 1
where this documented family returns Inf (sigma >= 0.5);
makedist was left untouched this step.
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

    def numeric(name, v):
        if text_of(v) is not None or isinstance(
                v, (StructArray, CellArray, TableArray)):
            raise EvalError(f"{name}: ورودی عددی است")
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            raise EvalError(f"{name}: ورودی عددی است")
        if a.ndim != 2 or np.iscomplexobj(a):
            raise EvalError(f"{name}: ورودی عددی حقیقی است")
        return np.asarray(a, dtype=float)

    # Gholam: پخش عنصری x/p و mu و sigma مثل betapdf؛
    # ناسازگاری شکل خطاست، ولی پارامتر نامعتبر NaN می‌شود.
    def bcast(name, vals):
        try:
            return np.broadcast_arrays(*vals)
        except ValueError:
            raise EvalError(
                f"{name}: شکل ورودی‌ها با هم نمی‌خواند")

    def valid(mu, sigma):
        # Gholam: قرارداد مستند: mu متناهی و sigma>0 متناهی.
        return np.isfinite(mu) & np.isfinite(sigma) & (sigma > 0)

    def cdf_vals(x, mu, sigma):
        y = np.full(x.shape, np.nan)
        ok = valid(mu, sigma)
        if not np.any(ok):
            return y
        y = np.where(ok & (x <= 0), 0.0, y)
        pos = ok & (x > 0)
        if np.any(pos):
            # Gholam: cdf همان سیگموید z است؛ شاخهٔ پایدار
            # برای z منفی بزرگ تا exp سرریز نکند.
            z = np.where(
                pos,
                (np.log(np.where(pos, x, 1.0)) - mu)
                / np.where(pos, sigma, 1.0),
                0.0)
            s = np.where(
                z >= 0,
                1.0 / (1.0 + np.exp(-np.abs(z))),
                np.exp(-np.abs(z)) / (1.0 + np.exp(-np.abs(z))))
            y = np.where(pos, s, y)
        y = np.where(ok & np.isnan(x), np.nan, y)
        return y

    def pdf_vals(x, mu, sigma):
        y = np.full(x.shape, np.nan)
        ok = valid(mu, sigma)
        if not np.any(ok):
            return y
        y = np.where(ok & (x <= 0), 0.0, y)
        pos = ok & (x > 0) & np.isfinite(x)
        if np.any(pos):
            # Gholam: pdf = cdf*(1-cdf)/(sigma*x) همان فرم
            # مستند است و از سرریز exp(-z) در z منفی دور است.
            s = cdf_vals(x, mu, sigma)
            y = np.where(
                pos,
                s * (1.0 - s)
                / (np.where(pos, sigma, 1.0)
                   * np.where(pos, x, 1.0)),
                y)
        y = np.where(ok & (x == np.inf), 0.0, y)
        y = np.where(ok & np.isnan(x), np.nan, y)
        return y

    def inv_vals(p, mu, sigma):
        y = np.full(p.shape, np.nan)
        ok = valid(mu, sigma) & (p >= 0.0) & (p <= 1.0)
        if not np.any(ok):
            return y
        # Gholam: inv(p)=exp(mu+sigma*ln(p/(1-p)))؛ سرهای
        # p=0 و p=1 به‌ترتیب 0 و Inf می‌شوند.
        with np.errstate(divide="ignore", invalid="ignore",
                         over="ignore"):
            logit = np.log(np.where(ok, p, 0.5)) \
                - np.log1p(-np.where(ok, p, 0.5))
            vals = np.exp(mu + sigma * logit)
        y = np.where(ok, vals, y)
        y = np.where(ok & (p == 0.0), 0.0, y)
        y = np.where(ok & (p == 1.0), np.inf, y)
        return y

    def eval3(it, name, a, fn):
        if len(a) != 3:
            raise EvalError(
                f"{name} سه ورودی می‌خواهد: "
                f"y = {name}(x, mu, sigma)")
        x, mu, sigma = bcast(
            name, [numeric(name, v) for v in a])
        return multi_out(it, [fn(x, mu, sigma)])

    def h_loglogisticpdf(it, a, requested):
        return eval3(it, "loglogisticpdf", a, pdf_vals)

    def h_loglogisticcdf(it, a, requested):
        return eval3(it, "loglogisticcdf", a, cdf_vals)

    def h_loglogisticinv(it, a, requested):
        return eval3(it, "loglogisticinv", a, inv_vals)

    def h_loglogisticstat(it, a, requested):
        if len(a) != 2:
            raise EvalError(
                "loglogisticstat دو ورودی می‌خواهد: "
                "[m, v] = loglogisticstat(mu, sigma)")
        mu, sigma = bcast(
            "loglogisticstat",
            [numeric("loglogisticstat", v) for v in a])
        ok = valid(mu, sigma)
        # Gholam: میانگین و واریانس مستند با آستانه‌های
        # sigma<1 و sigma<0.5؛ بیرون آن‌ها Inf است، نه NaN.
        with np.errstate(divide="ignore", invalid="ignore",
                         over="ignore"):
            ps = math.pi * np.where(ok, sigma, 0.25)
            mean_term = ps / np.sin(ps)
            mean = np.where(
                ok & (sigma < 1),
                np.exp(np.where(ok, mu, 0.0)) * mean_term,
                np.where(ok, np.inf, np.nan))
            var = np.where(
                ok & (sigma < 0.5),
                np.exp(2.0 * np.where(ok, mu, 0.0))
                * (2.0 * ps / np.sin(2.0 * ps) - mean_term ** 2),
                np.where(ok, np.inf, np.nan))
        outs = [mean]
        if requested and requested >= 2:
            outs.append(var)
        return multi_out(it, outs)

    def size_of(name, rest):
        # Gholam: قرارداد اندازهٔ unifrnd/betarnd همین
        # درخت: یک عدد n یعنی n در n، یک بردار [m n ...]
        # یا چند اسکالر m و n و ...؛ اندازهٔ نامعتبر خطا.
        if len(rest) == 1:
            v = numeric(name, rest[0])
            dims = [float(t) for t in v.ravel()]
            if len(dims) == 1:
                dims = dims * 2
        else:
            dims = []
            for v in rest:
                arr = numeric(name, v)
                if arr.size != 1:
                    raise EvalError(
                        f"{name}: اندازه اسکالر است")
                dims.append(float(arr.ravel()[0]))
        if not dims or any(
                not math.isfinite(d) or d < 0
                or d != int(d) for d in dims):
            raise EvalError(
                f"{name}: اندازه صحیح نامنفی است")
        return tuple(int(d) for d in dims)

    def h_loglogisticrnd(it, a, requested):
        if len(a) < 2:
            raise EvalError(
                "loglogisticrnd دست‌کم دو ورودی می‌خواهد: "
                "r = loglogisticrnd(mu, sigma)")
        rng = getattr(it, "_rng", None)
        if rng is None:
            rng = np.random.default_rng()
        if len(a) > 2:
            # Gholam: با اندازهٔ خروجی پارامترها اسکالرند،
            # مثل unifrnd همین درخت.
            pars = [numeric("loglogisticrnd", v) for v in a[:2]]
            if any(p.size != 1 for p in pars):
                raise EvalError(
                    "loglogisticrnd: با اندازهٔ خروجی، "
                    "پارامترها اسکالرند")
            shape = size_of("loglogisticrnd", list(a[2:]))
            mu, sigma = [np.full(shape, float(p.ravel()[0]))
                         for p in pars]
        else:
            mu, sigma = bcast(
                "loglogisticrnd",
                [numeric("loglogisticrnd", v) for v in a])
            shape = mu.shape
        # Gholam: قرعه با تبدیل وارون از جریان rng مفسر
        # است تا rng(seed) تکرارش کند؛ پارامتر نامعتبر
        # NaN می‌دهد مثل betarnd.
        u = rng.random(shape) if hasattr(rng, "random") \
            else rng.random_sample(shape)
        return multi_out(it, [inv_vals(u, mu, sigma)])

    HANDLERS = {"loglogisticpdf": h_loglogisticpdf,
                "loglogisticcdf": h_loglogisticcdf,
                "loglogisticinv": h_loglogisticinv,
                "loglogisticrnd": h_loglogisticrnd,
                "loglogisticstat": h_loglogisticstat}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1493_installed", False):
        _mr._statistics1493_installed = True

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

    cat = CATEGORY.get("betapdf",
                       CATEGORY.get("triangpdf", "Statistics"))
    out = {}
    out["loglogisticpdf"] = (
        lambda it, a: h_loglogisticpdf(it, list(a), 1),
        "y = loglogisticpdf(x, mu, sigma)\n"
        "چگالی توزیع لاگ‌لاجستیک با مقیاس لگاریتمی mu و شکل "
        "لگاریتمی sigma>0؛ پشتیبانی x>0 و بیرون آن صفر. x و "
        "پارامترها عنصری پخش می‌شوند و پارامتر نامعتبر NaN "
        "می‌دهد.\n"
        "مثال: y = loglogisticpdf(1, 0, 1)",
        (3, 1), cat)
    out["loglogisticcdf"] = (
        lambda it, a: h_loglogisticcdf(it, list(a), 1),
        "y = loglogisticcdf(x, mu, sigma)\n"
        "احتمال تجمعی توزیع لاگ‌لاجستیک با مقیاس لگاریتمی mu "
        "و شکل لگاریتمی sigma>0. x و پارامترها عنصری پخش "
        "می‌شوند و پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: y = loglogisticcdf(1, 0, 1)",
        (3, 1), cat)
    out["loglogisticinv"] = (
        lambda it, a: h_loglogisticinv(it, list(a), 1),
        "x = loglogisticinv(p, mu, sigma)\n"
        "وارون تابع توزیع تجمعی لاگ‌لاجستیک با مقیاس "
        "لگاریتمی mu و شکل لگاریتمی sigma>0 برای p میان 0 و "
        "1؛ p بیرون بازه یا پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: x = loglogisticinv(0.5, 0, 1)",
        (3, 1), cat)
    out["loglogisticrnd"] = (
        lambda it, a: h_loglogisticrnd(it, list(a), 1),
        "r = loglogisticrnd(mu, sigma)  یا  "
        "r = loglogisticrnd(mu, sigma, m, n)  یا  "
        "r = loglogisticrnd(mu, sigma, [m n])\n"
        "نمونهٔ تصادفی توزیع لاگ‌لاجستیک با مقیاس لگاریتمی "
        "mu و شکل لگاریتمی sigma>0 از جریان rng؛ با اندازهٔ "
        "خروجی پارامترها اسکالرند و بی‌اندازه عنصری پخش "
        "می‌شوند. پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: rng(1); r = loglogisticrnd(0, 0.25, 2, 2)",
        (-1, 1), cat)
    out["loglogisticstat"] = (
        lambda it, a: h_loglogisticstat(it, list(a), 2),
        "[m, v] = loglogisticstat(mu, sigma)\n"
        "میانگین و واریانس توزیع لاگ‌لاجستیک با مقیاس "
        "لگاریتمی mu و شکل لگاریتمی sigma>0؛ میانگین برای "
        "sigma>=1 و واریانس برای sigma>=0.5 بی‌نهایت است و "
        "پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: [m, v] = loglogisticstat(0, 0.25)",
        (2, 2), cat)
    return out
