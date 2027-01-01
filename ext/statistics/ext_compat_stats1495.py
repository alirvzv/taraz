# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف مستند خانوادهٔ گاوسی وارون را
# می‌بندد که پروب روی درخت ۱۴۹۴ نشان داد هر پنج‌تایش
# تعریف‌نشده‌اند، در حالی که makedist('InverseGaussian')
# از پیش هست. معناشناسی از صفحه‌های مستند MathWorks
# بازسازی شده، بی‌کپی کد.
"""Step 1495 (vertical toolbox depth): Inverse Gaussian family.

Probe witness before this module (mr.run_source, tree at step
1494): inversegaussianpdf(1,1,1) errored as an undefined
function (likewise the rician family), although
makedist('InverseGaussian','mu',2,'lambda',3) already
evaluates (pdf 0.47490885 at x=1, mean 2, var 8/3).
Guard: tests/statistics/test_vertical1495.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1495 sorts after _stats1494, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the five new
names only.  makedist itself is not touched.

Documented semantics (MathWorks inversegaussianpdf/
inversegaussiancdf/inversegaussianinv/
inversegaussianrnd/inversegaussianstat reference pages;
no MATLAB code copied):
- y = inversegaussianpdf(x, mu, lambda): density of the
  inverse Gaussian distribution with mean mu > 0 and shape
  lambda > 0; support is x > 0:
  sqrt(lambda/(2*pi*x^3)) * exp(-lambda*(x-mu)^2/(2*mu^2*x)).
- y = inversegaussiancdf(x, mu, lambda): cumulative
  probability Phi(sqrt(lambda/x)*(x/mu-1)) +
  exp(2*lambda/mu) * Phi(-sqrt(lambda/x)*(x/mu+1)).
- x = inversegaussianinv(p, mu, lambda): inverse cdf,
  p in [0, 1].
- r = inversegaussianrnd(mu, lambda), with optional size
  forms as in the other families of this tree.
- [m, v] = inversegaussianstat(mu, lambda): mean mu,
  variance mu^3/lambda.
- x/p and mu/lambda broadcast elementwise, as with betapdf.
  Invalid parameters (mu <= 0 or lambda <= 0 or non-finite,
  or p outside [0, 1]) give NaN elementwise, the betapdf
  convention in this tree, not an error.

Method here: pdf in log space, cdf with the second term in
log space so exp(2*lambda/mu) cannot overflow (log Phi(-t)
via erfc, asymptotic tail past t=26), inv by bisection on
log x against this cdf (monotone), rnd by the documented
Michael-Schucany-Haas algorithm from the interpreter rng
stream (so rng(seed) reproduces them; the stream itself
does not match MATLAB's, as with every rng builtin here).
Formulas verified differentially against SciPy invgauss
(shape mu/lambda, scale lambda) before use, not memory.

Honest remainder (MATLAB is not on this machine): exact
error texts; NaN for invalid parameters follows this tree's
other distribution families.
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

    # Gholam: پخش عنصری x/p و mu و lambda مثل betapdf؛
    # ناسازگاری شکل خطاست، ولی پارامتر نامعتبر NaN می‌شود.
    def bcast(name, vals):
        try:
            return np.broadcast_arrays(*vals)
        except ValueError:
            raise EvalError(
                f"{name}: شکل ورودی‌ها با هم نمی‌خواند")

    def valid(mu, lam):
        # Gholam: قرارداد مستند: mu>0 و lambda>0، هر دو
        # متناهی.
        return (np.isfinite(mu) & np.isfinite(lam)
                & (mu > 0) & (lam > 0))

    def log_phi_neg(t):
        # Gholam: log Phi(-t) برای t>=0؛ erfc تا 26 و دم
        # مجانبی پس از آن تا سرریز exp(2*lam/mu) رخ ندهد.
        out = np.empty(t.shape, dtype=float)
        flat_t = t.ravel()
        flat_o = out.ravel()
        for i, tv in enumerate(flat_t):
            if tv <= 26.0:
                flat_o[i] = math.log(
                    0.5 * math.erfc(tv / math.sqrt(2.0)))
            else:
                inv2 = 1.0 / (tv * tv)
                flat_o[i] = (-0.5 * tv * tv - math.log(tv)
                             - 0.5 * math.log(2.0 * math.pi)
                             + math.log1p(-inv2 + 3.0 * inv2 ** 2
                                          - 15.0 * inv2 ** 3))
        return out

    def cdf_vals(x, mu, lam):
        y = np.full(x.shape, np.nan)
        ok = valid(mu, lam)
        if not np.any(ok):
            return y
        y = np.where(ok & (x <= 0), 0.0, y)
        pos = ok & (x > 0) & np.isfinite(x)
        if np.any(pos):
            # Gholam: cdf مستند دو جمله دارد؛ جملهٔ دوم در
            # فضای لگاریتمی حساب می‌شود.
            xs = np.where(pos, x, 1.0)
            ms = np.where(pos, mu, 1.0)
            ls = np.where(pos, lam, 1.0)
            root = np.sqrt(ls / xs)
            a = root * (xs / ms - 1.0)
            b = root * (xs / ms + 1.0)
            first = np.array(
                [0.5 * math.erfc(-float(t) / math.sqrt(2.0))
                 for t in a.ravel()]).reshape(a.shape)
            second = np.exp(
                np.minimum(0.0, 2.0 * ls / ms
                           + log_phi_neg(np.abs(b))))
            y = np.where(pos, np.minimum(1.0, first + second), y)
        y = np.where(ok & (x == np.inf), 1.0, y)
        y = np.where(ok & np.isnan(x), np.nan, y)
        return y

    def pdf_vals(x, mu, lam):
        y = np.full(x.shape, np.nan)
        ok = valid(mu, lam)
        if not np.any(ok):
            return y
        y = np.where(ok & (x <= 0), 0.0, y)
        pos = ok & (x > 0) & np.isfinite(x)
        if np.any(pos):
            # Gholam: pdf مستند در فضای لگاریتمی تا دم‌ها
            # زیرریز/سرریز ندهند.
            xs = np.where(pos, x, 1.0)
            ms = np.where(pos, mu, 1.0)
            ls = np.where(pos, lam, 1.0)
            log_dens = (0.5 * (np.log(ls)
                               - math.log(2.0 * math.pi)
                               - 3.0 * np.log(xs))
                        - ls * (xs - ms) ** 2
                        / (2.0 * ms * ms * xs))
            y = np.where(pos, np.exp(log_dens), y)
        y = np.where(ok & (x == np.inf), 0.0, y)
        y = np.where(ok & np.isnan(x), np.nan, y)
        return y

    def inv_vals(p, mu, lam):
        y = np.full(p.shape, np.nan)
        ok = valid(mu, lam) & (p >= 0.0) & (p <= 1.0)
        if not np.any(ok):
            return y
        inner = ok & (p > 0.0) & (p < 1.0)
        if np.any(inner):
            # Gholam: وارون بسته ندارد؛ دوبخشی روی log x
            # در برابر cdf یکنوا، با براکت پهن حول mu.
            ms = np.where(inner, mu, 1.0)
            ls = np.where(inner, lam, 1.0)
            lo = np.log(ms) - 60.0
            hi = np.log(ms) + 60.0
            for _ in range(200):
                mid = 0.5 * (lo + hi)
                c = cdf_vals(np.exp(mid), ms, ls)
                too_low = c < p
                lo = np.where(too_low, mid, lo)
                hi = np.where(too_low, hi, mid)
            y = np.where(inner, np.exp(0.5 * (lo + hi)), y)
        y = np.where(ok & (p == 0.0), 0.0, y)
        y = np.where(ok & (p == 1.0), np.inf, y)
        return y

    def eval3(it, name, a, fn):
        if len(a) != 3:
            raise EvalError(
                f"{name} سه ورودی می‌خواهد: "
                f"y = {name}(x, mu, lambda)")
        x, mu, lam = bcast(
            name, [numeric(name, v) for v in a])
        return multi_out(it, [fn(x, mu, lam)])

    def h_pdf(it, a, requested):
        return eval3(it, "inversegaussianpdf", a, pdf_vals)

    def h_cdf(it, a, requested):
        return eval3(it, "inversegaussiancdf", a, cdf_vals)

    def h_inv(it, a, requested):
        return eval3(it, "inversegaussianinv", a, inv_vals)

    def h_stat(it, a, requested):
        if len(a) != 2:
            raise EvalError(
                "inversegaussianstat دو ورودی می‌خواهد: "
                "[m, v] = inversegaussianstat(mu, lambda)")
        mu, lam = bcast(
            "inversegaussianstat",
            [numeric("inversegaussianstat", v) for v in a])
        ok = valid(mu, lam)
        # Gholam: میانگین و واریانس مستند؛ پارامتر نامعتبر
        # NaN می‌دهد.
        bs = np.where(ok, mu, 1.0)
        gs = np.where(ok, lam, 1.0)
        mean = np.where(ok, bs, np.nan)
        var = np.where(
            ok, bs ** 3 / gs,
            np.nan)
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

    def h_rnd(it, a, requested):
        name = "inversegaussianrnd"
        if len(a) < 2:
            raise EvalError(
                f"{name} دست‌کم دو ورودی می‌خواهد: "
                f"r = {name}(mu, lambda)")
        rng = getattr(it, "_rng", None)
        if rng is None:
            rng = np.random.default_rng()
        if len(a) > 2:
            # Gholam: با اندازهٔ خروجی پارامترها اسکالرند،
            # مثل unifrnd همین درخت.
            pars = [numeric(name, v) for v in a[:2]]
            if any(p.size != 1 for p in pars):
                raise EvalError(
                    f"{name}: با اندازهٔ خروجی، "
                    "پارامترها اسکالرند")
            shape = size_of(name, list(a[2:]))
            mu, lam = [np.full(shape, float(p.ravel()[0]))
                           for p in pars]
        else:
            mu, lam = bcast(
                name, [numeric(name, v) for v in a])
            shape = mu.shape
        # Gholam: قرعه از جریان rng مفسر است تا rng(seed)
        # تکرارش کند؛ پارامتر نامعتبر NaN می‌دهد.
        # Gholam: الگوریتم Michael-Schucany-Haas مستند با
        # نرمال و یکنواخت از جریان rng مفسر.
        ok = valid(mu, lam)
        ms = np.where(ok, mu, 1.0)
        ls = np.where(ok, lam, 1.0)
        nu = rng.standard_normal(shape)
        yy = nu * nu
        x1 = (ms + ms * ms * yy / (2.0 * ls)
              - ms / (2.0 * ls)
              * np.sqrt(4.0 * ms * ls * yy + ms * ms * yy * yy))
        z = rng.random(shape) if hasattr(rng, "random") \
            else rng.random_sample(shape)
        r = np.where(z <= ms / (ms + x1), x1, ms * ms / x1)
        return multi_out(it, [np.where(ok, r, np.nan)])

    HANDLERS = {"inversegaussianpdf": h_pdf,
                "inversegaussiancdf": h_cdf,
                "inversegaussianinv": h_inv,
                "inversegaussianrnd": h_rnd,
                "inversegaussianstat": h_stat}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1495_installed", False):
        _mr._statistics1495_installed = True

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
                       CATEGORY.get("birnbaumsaunderspdf",
                                    "Statistics"))
    out = {}
    out["inversegaussianpdf"] = (
        lambda it, a: h_pdf(it, list(a), 1),
        "y = inversegaussianpdf(x, mu, lambda)\n"
        "چگالی توزیع گاوسی وارون با میانگین "
        "mu>0 و شکل lambda>0؛ پشتیبانی x>0 و بیرون آن "
        "صفر. x و پارامترها عنصری پخش می‌شوند و پارامتر "
        "نامعتبر NaN می‌دهد.\n"
        "مثال: y = inversegaussianpdf(1, 1, 1)",
        (3, 1), cat)
    out["inversegaussiancdf"] = (
        lambda it, a: h_cdf(it, list(a), 1),
        "y = inversegaussiancdf(x, mu, lambda)\n"
        "احتمال تجمعی توزیع گاوسی وارون با میانگین mu>0 و "
        "شکل lambda>0. x و پارامترها عنصری پخش می‌شوند و "
        "پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: y = inversegaussiancdf(1, 1, 1)",
        (3, 1), cat)
    out["inversegaussianinv"] = (
        lambda it, a: h_inv(it, list(a), 1),
        "x = inversegaussianinv(p, mu, lambda)\n"
        "وارون تابع توزیع تجمعی گاوسی وارون با میانگین "
        "mu>0 و شکل lambda>0 برای p میان 0 و 1؛ p بیرون "
        "بازه یا پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: x = inversegaussianinv(0.5, 1, 1)",
        (3, 1), cat)
    out["inversegaussianrnd"] = (
        lambda it, a: h_rnd(it, list(a), 1),
        "r = inversegaussianrnd(mu, lambda)  یا  "
        "r = inversegaussianrnd(mu, lambda, m, n)  یا  "
        "r = inversegaussianrnd(mu, lambda, [m n])\n"
        "نمونهٔ تصادفی توزیع گاوسی وارون با میانگین mu>0 "
        "و شکل lambda>0 از جریان rng؛ با اندازهٔ خروجی "
        "پارامترها اسکالرند و بی‌اندازه عنصری پخش می‌شوند. "
        "پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: rng(1); r = inversegaussianrnd(2, 3, 2, 2)",
        (-1, 1), cat)
    out["inversegaussianstat"] = (
        lambda it, a: h_stat(it, list(a), 2),
        "[m, v] = inversegaussianstat(mu, lambda)\n"
        "میانگین و واریانس توزیع گاوسی وارون با میانگین "
        "mu>0 و شکل lambda>0؛ پارامتر نامعتبر NaN "
        "می‌دهد.\n"
        "مثال: [m, v] = inversegaussianstat(1, 1)",
        (2, 2), cat)
    return out
