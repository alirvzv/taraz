# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف مستند خانوادهٔ رایسی را می‌بندد
# که پروب روی درخت ۱۴۹۵ نشان داد هر پنج‌تایش
# تعریف‌نشده‌اند، در حالی که makedist('Rician') از پیش
# هست. معناشناسی از صفحه‌های مستند MathWorks بازسازی
# شده، بی‌کپی کد.
"""Step 1496 (vertical toolbox depth): Rician family.

Probe witness before this module (mr.run_source, tree at step
1495): ricianpdf(1,1,1) and ricianstat(1,1) errored as
undefined functions, although makedist('Rician','s',2,
'sigma',0.5) already evaluates (pdf 0.07764552 at x=1, mean
2.06359677, var 0.24156837, matching SciPy rice).  Guard:
tests/statistics/test_vertical1496.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1496 sorts after _stats1495, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the five new
names only.  makedist itself is not touched.

Documented semantics (MathWorks ricianpdf/riciancdf/
ricianinv/ricianrnd/ricianstat reference pages; no MATLAB
code copied):
- y = ricianpdf(x, s, sigma): density of the Rician
  distribution with noncentrality s >= 0 and scale
  sigma > 0; support is x >= 0:
  (x/sigma^2) * exp(-(x^2+s^2)/(2*sigma^2))
  * I0(x*s/sigma^2), I0 the modified Bessel function.
  s = 0 reduces to Rayleigh with scale sigma.
- y = riciancdf(x, s, sigma): cumulative probability
  1 - Q1(s/sigma, x/sigma), Q1 the Marcum Q-function.
- x = ricianinv(p, s, sigma): inverse cdf, p in [0, 1].
- r = ricianrnd(s, sigma), with optional size forms as in
  the other families of this tree.
- [m, v] = ricianstat(s, sigma): mean
  sigma*sqrt(pi/2)*L_{1/2}(-s^2/(2*sigma^2)) and variance
  2*sigma^2 + s^2 - m^2.
- x/p and s/sigma broadcast elementwise, as with betapdf.
  Invalid parameters (s < 0 or sigma <= 0 or non-finite,
  or p outside [0, 1]) give NaN elementwise, the betapdf
  convention in this tree, not an error.

Method here: pdf in log space with the exponentially scaled
Bessel i0e from scipy.special, so the exponent collapses to
-(x-s)^2/(2*sigma^2) and cannot overflow at large s/sigma;
cdf through the noncentral chi-square identity
(X/sigma)^2 ~ ncx2(df=2, nc=(s/sigma)^2) via
scipy.special.chndtr, the same 1-Q1 value by a different
route than the SciPy rice oracle; inv by bisection on x
against this cdf (monotone); mean by the i0e/i1e closed
form of L_{1/2}, which stays finite where SciPy rice.mean
returns NaN at large s/sigma; rnd as
sqrt((s+sigma*N1)^2+(sigma*N2)^2) from the interpreter rng
stream (so rng(seed) reproduces them; the stream itself
does not match MATLAB's, as with every rng builtin here).
Formulas verified differentially against SciPy rice
(b=s/sigma, scale=sigma) before use, not memory.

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

    # Gholam: پخش عنصری x/p و s و sigma مثل betapdf؛
    # ناسازگاری شکل خطاست، ولی پارامتر نامعتبر NaN می‌شود.
    def bcast(name, vals):
        try:
            return np.broadcast_arrays(*vals)
        except ValueError:
            raise EvalError(
                f"{name}: شکل ورودی‌ها با هم نمی‌خواند")

    def valid(s, sig):
        # Gholam: قرارداد مستند: s>=0 و sigma>0، هر دو
        # متناهی.
        return (np.isfinite(s) & np.isfinite(sig)
                & (s >= 0) & (sig > 0))

    def cdf_vals(x, s, sig):
        y = np.full(x.shape, np.nan)
        ok = valid(s, sig)
        if not np.any(ok):
            return y
        y = np.where(ok & (x <= 0), 0.0, y)
        pos = ok & (x > 0) & np.isfinite(x)
        if np.any(pos):
            # Gholam: cdf مستند 1-Q1 است؛ از همانی
            # کای‌دو نامرکزی (x/sigma)^2 با درجهٔ 2 و
            # نامرکزیت (s/sigma)^2 حساب می‌شود.
            from scipy import special as _sp
            xs = np.where(pos, x, 1.0)
            ss = np.where(pos, s, 0.0)
            gs = np.where(pos, sig, 1.0)
            y = np.where(
                pos,
                _sp.chndtr((xs / gs) ** 2, 2.0, (ss / gs) ** 2),
                y)
        y = np.where(ok & (x == np.inf), 1.0, y)
        y = np.where(ok & np.isnan(x), np.nan, y)
        return y

    def pdf_vals(x, s, sig):
        y = np.full(x.shape, np.nan)
        ok = valid(s, sig)
        if not np.any(ok):
            return y
        y = np.where(ok & (x <= 0), 0.0, y)
        pos = ok & (x > 0) & np.isfinite(x)
        if np.any(pos):
            # Gholam: pdf مستند در فضای لگاریتمی با i0e
            # مقیاس‌خورده؛ توان به -(x-s)^2/(2*sigma^2)
            # فرومی‌کاهد و سرریز نمی‌کند.
            from scipy import special as _sp
            xs = np.where(pos, x, 1.0)
            ss = np.where(pos, s, 0.0)
            gs = np.where(pos, sig, 1.0)
            log_dens = (np.log(xs) - 2.0 * np.log(gs)
                        - (xs - ss) ** 2 / (2.0 * gs * gs)
                        + np.log(_sp.i0e(xs * ss / (gs * gs))))
            y = np.where(pos, np.exp(log_dens), y)
        y = np.where(ok & (x == np.inf), 0.0, y)
        y = np.where(ok & np.isnan(x), np.nan, y)
        return y

    def inv_vals(p, s, sig):
        y = np.full(p.shape, np.nan)
        ok = valid(s, sig) & (p >= 0.0) & (p <= 1.0)
        if not np.any(ok):
            return y
        inner = ok & (p > 0.0) & (p < 1.0)
        if np.any(inner):
            # Gholam: وارون بسته ندارد؛ دوبخشی روی x در
            # برابر cdf یکنوا، با براکت پهن حول s و sigma.
            ss = np.where(inner, s, 0.0)
            gs = np.where(inner, sig, 1.0)
            lo = np.zeros(p.shape)
            hi = ss + 40.0 * gs + 1.0
            for _ in range(200):
                mid = 0.5 * (lo + hi)
                c = cdf_vals(mid, ss, gs)
                too_low = c < p
                lo = np.where(too_low, mid, lo)
                hi = np.where(too_low, hi, mid)
            # Gholam: چند گام نیوتن با pdf پس از دوبخشی تا
            # وارون از دقت cdf تنها دقیق‌تر شود.
            xv = 0.5 * (lo + hi)
            for _ in range(3):
                dens = pdf_vals(xv, ss, gs)
                step = np.where(
                    dens > 0,
                    (cdf_vals(xv, ss, gs) - p)
                    / np.where(dens > 0, dens, 1.0),
                    0.0)
                xv = np.maximum(0.0, xv - step)
            y = np.where(inner, xv, y)
        y = np.where(ok & (p == 0.0), 0.0, y)
        y = np.where(ok & (p == 1.0), np.inf, y)
        return y

    def eval3(it, name, a, fn):
        if len(a) != 3:
            raise EvalError(
                f"{name} سه ورودی می‌خواهد: "
                f"y = {name}(x, s, sigma)")
        x, s, sig = bcast(
            name, [numeric(name, v) for v in a])
        return multi_out(it, [fn(x, s, sig)])

    def h_pdf(it, a, requested):
        return eval3(it, "ricianpdf", a, pdf_vals)

    def h_cdf(it, a, requested):
        return eval3(it, "riciancdf", a, cdf_vals)

    def h_inv(it, a, requested):
        return eval3(it, "ricianinv", a, inv_vals)

    def h_stat(it, a, requested):
        if len(a) != 2:
            raise EvalError(
                "ricianstat دو ورودی می‌خواهد: "
                "[m, v] = ricianstat(s, sigma)")
        s, sig = bcast(
            "ricianstat",
            [numeric("ricianstat", v) for v in a])
        ok = valid(s, sig)
        # Gholam: میانگین مستند با فرم بستهٔ i0e/i1e
        # لاگر L_{1/2}؛ واریانس 2*sigma^2+s^2-m^2 و
        # پارامتر نامعتبر NaN می‌دهد.
        from scipy import special as _sp
        ss = np.where(ok, s, 0.0)
        gs = np.where(ok, sig, 1.0)
        nu = ss * ss / (2.0 * gs * gs)
        mean = (gs * math.sqrt(math.pi / 2.0)
                * ((1.0 + nu) * _sp.i0e(nu / 2.0)
                   + nu * _sp.i1e(nu / 2.0)))
        var = 2.0 * gs * gs + ss * ss - mean ** 2
        outs = [np.where(ok, mean, np.nan)]
        if requested and requested >= 2:
            outs.append(np.where(ok, var, np.nan))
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
        name = "ricianrnd"
        if len(a) < 2:
            raise EvalError(
                f"{name} دست‌کم دو ورودی می‌خواهد: "
                f"r = {name}(s, sigma)")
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
            s, sig = [np.full(shape, float(p.ravel()[0]))
                      for p in pars]
        else:
            s, sig = bcast(
                name, [numeric(name, v) for v in a])
            shape = s.shape
        # Gholam: قرعه از جریان rng مفسر است تا rng(seed)
        # تکرارش کند؛ پارامتر نامعتبر NaN می‌دهد.
        # Gholam: ساخت مستند رایسی: ریشهٔ مجموع مربع دو
        # نرمال، یکی با میانگین s و هر دو با انحراف sigma.
        ok = valid(s, sig)
        ss = np.where(ok, s, 0.0)
        gs = np.where(ok, sig, 1.0)
        n1 = rng.standard_normal(shape)
        n2 = rng.standard_normal(shape)
        r = np.sqrt((ss + gs * n1) ** 2 + (gs * n2) ** 2)
        return multi_out(it, [np.where(ok, r, np.nan)])

    HANDLERS = {"ricianpdf": h_pdf,
                "riciancdf": h_cdf,
                "ricianinv": h_inv,
                "ricianrnd": h_rnd,
                "ricianstat": h_stat}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1496_installed", False):
        _mr._statistics1496_installed = True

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
                       CATEGORY.get("inversegaussianpdf",
                                    "Statistics"))
    out = {}
    out["ricianpdf"] = (
        lambda it, a: h_pdf(it, list(a), 1),
        "y = ricianpdf(x, s, sigma)\n"
        "چگالی توزیع رایسی با نامرکزیت s>=0 و مقیاس "
        "sigma>0؛ پشتیبانی x>=0 و بیرون آن صفر. x و "
        "پارامترها عنصری پخش می‌شوند و پارامتر نامعتبر "
        "NaN می‌دهد.\n"
        "مثال: y = ricianpdf(1, 0, 1)",
        (3, 1), cat)
    out["riciancdf"] = (
        lambda it, a: h_cdf(it, list(a), 1),
        "y = riciancdf(x, s, sigma)\n"
        "احتمال تجمعی توزیع رایسی با نامرکزیت s>=0 و "
        "مقیاس sigma>0. x و پارامترها عنصری پخش می‌شوند "
        "و پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: y = riciancdf(1, 0, 1)",
        (3, 1), cat)
    out["ricianinv"] = (
        lambda it, a: h_inv(it, list(a), 1),
        "x = ricianinv(p, s, sigma)\n"
        "وارون تابع توزیع تجمعی رایسی با نامرکزیت s>=0 و "
        "مقیاس sigma>0 برای p میان 0 و 1؛ p بیرون بازه یا "
        "پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: x = ricianinv(0.5, 0, 1)",
        (3, 1), cat)
    out["ricianrnd"] = (
        lambda it, a: h_rnd(it, list(a), 1),
        "r = ricianrnd(s, sigma)  یا  "
        "r = ricianrnd(s, sigma, m, n)  یا  "
        "r = ricianrnd(s, sigma, [m n])\n"
        "نمونهٔ تصادفی توزیع رایسی با نامرکزیت s>=0 و "
        "مقیاس sigma>0 از جریان rng؛ با اندازهٔ خروجی "
        "پارامترها اسکالرند و بی‌اندازه عنصری پخش می‌شوند. "
        "پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: rng(1); r = ricianrnd(2, 0.5, 2, 2)",
        (-1, 1), cat)
    out["ricianstat"] = (
        lambda it, a: h_stat(it, list(a), 2),
        "[m, v] = ricianstat(s, sigma)\n"
        "میانگین و واریانس توزیع رایسی با نامرکزیت s>=0 و "
        "مقیاس sigma>0؛ پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: [m, v] = ricianstat(0, 1)",
        (2, 2), cat)
    return out
