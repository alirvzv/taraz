# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف مستند خانوادهٔ بیرنباوم-ساندرز را
# می‌بندد که پروب روی درخت ۱۴۹۳ نشان داد هر پنج‌تایش
# تعریف‌نشده‌اند، در حالی که makedist('BirnbaumSaunders')
# از پیش هست. معناشناسی از صفحه‌های مستند MathWorks
# بازسازی شده، بی‌کپی کد.
"""Step 1494 (vertical toolbox depth): Birnbaum-Saunders family.

Probe witness before this module (mr.run_source, tree at step
1493): birnbaumsaunderspdf(1,1,1) errored as an undefined
function (likewise the inversegaussian and rician families),
although makedist('BirnbaumSaunders','beta',1,'gamma',1)
already evaluates (pdf 0.39894228 at x=1, mean 1.5, var 2.25).
Guard: tests/statistics/test_vertical1494.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1494 sorts after _stats1493, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the five new
names only.  makedist itself is not touched.

Documented semantics (MathWorks birnbaumsaunderspdf/
birnbaumsaunderscdf/birnbaumsaundersinv/
birnbaumsaundersrnd/birnbaumsaundersstat reference pages;
no MATLAB code copied):
- y = birnbaumsaunderspdf(x, beta, gamma): density of the
  Birnbaum-Saunders (fatigue life) distribution with scale
  beta > 0 and shape gamma > 0; support is x > 0.
- y = birnbaumsaunderscdf(x, beta, gamma): cumulative
  probability, Phi((sqrt(x/beta)-sqrt(beta/x))/gamma).
- x = birnbaumsaundersinv(p, beta, gamma): inverse cdf,
  p in [0, 1].
- r = birnbaumsaundersrnd(beta, gamma), with optional size
  forms as in the other families of this tree.
- [m, v] = birnbaumsaundersstat(beta, gamma): mean
  beta*(1+gamma^2/2), variance (beta*gamma)^2*(1+5*gamma^2/4).
- x/p and beta/gamma broadcast elementwise, as with betapdf.
  Invalid parameters (beta <= 0 or gamma <= 0 or non-finite,
  or p outside [0, 1]) give NaN elementwise, the betapdf
  convention in this tree, not an error.

Method here: with z = (sqrt(x/beta)-sqrt(beta/x))/gamma,
cdf = Phi(z) via math.erfc, pdf = phi(z)*(sqrt(x/beta)+
sqrt(beta/x))/(2*gamma*x) for x > 0 (zero for x <= 0),
inv solves sqrt(x/beta)-sqrt(beta/x) = gamma*Phi^-1(p)
in closed form, rnd by inverse transform of the interpreter
rng stream (so rng(seed) reproduces them; the stream itself
does not match MATLAB's, as with every rng builtin here).
Formulas verified differentially against SciPy fatiguelife
(c = gamma, scale = beta) before use, not taken on memory.

Honest remainder (MATLAB is not on this machine): exact
error texts; NaN for invalid parameters follows this tree's
other distribution families.
"""
import math
from statistics import NormalDist

_NORM = NormalDist()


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

    # Gholam: پخش عنصری x/p و beta و gamma مثل betapdf؛
    # ناسازگاری شکل خطاست، ولی پارامتر نامعتبر NaN می‌شود.
    def bcast(name, vals):
        try:
            return np.broadcast_arrays(*vals)
        except ValueError:
            raise EvalError(
                f"{name}: شکل ورودی‌ها با هم نمی‌خواند")

    def valid(beta, gamma):
        # Gholam: قرارداد مستند: beta>0 و gamma>0، هر دو
        # متناهی.
        return (np.isfinite(beta) & np.isfinite(gamma)
                & (beta > 0) & (gamma > 0))

    def z_vals(x, beta, gamma, pos):
        # Gholam: z مستند فقط روی x>0 حساب می‌شود؛ بیرون
        # آن مقدار بی‌خطر 0 می‌نشیند تا sqrt منفی نگیرد.
        xs = np.where(pos, x, 1.0)
        gs = np.where(pos, gamma, 1.0)
        bs = np.where(pos, beta, 1.0)
        return (np.sqrt(xs / bs) - np.sqrt(bs / xs)) / gs

    def cdf_vals(x, beta, gamma):
        y = np.full(x.shape, np.nan)
        ok = valid(beta, gamma)
        if not np.any(ok):
            return y
        y = np.where(ok & (x <= 0), 0.0, y)
        pos = ok & (x > 0)
        if np.any(pos):
            # Gholam: cdf همان Phi(z) است؛ erfc برای دم
            # چپ دقیق‌تر از erf است.
            z = z_vals(x, beta, gamma, pos)
            phi = np.array(
                [0.5 * math.erfc(-float(t) / math.sqrt(2.0))
                 for t in z.ravel()]).reshape(z.shape)
            y = np.where(pos, phi, y)
        y = np.where(ok & (x == np.inf), 1.0, y)
        y = np.where(ok & np.isnan(x), np.nan, y)
        return y

    def pdf_vals(x, beta, gamma):
        y = np.full(x.shape, np.nan)
        ok = valid(beta, gamma)
        if not np.any(ok):
            return y
        y = np.where(ok & (x <= 0), 0.0, y)
        pos = ok & (x > 0) & np.isfinite(x)
        if np.any(pos):
            # Gholam: pdf مستند phi(z) ضرب در
            # (sqrt(x/beta)+sqrt(beta/x))/(2*gamma*x) است.
            z = z_vals(x, beta, gamma, pos)
            xs = np.where(pos, x, 1.0)
            gs = np.where(pos, gamma, 1.0)
            bs = np.where(pos, beta, 1.0)
            dens = (np.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
                    * (np.sqrt(xs / bs) + np.sqrt(bs / xs))
                    / (2.0 * gs * xs))
            y = np.where(pos, dens, y)
        y = np.where(ok & (x == np.inf), 0.0, y)
        y = np.where(ok & np.isnan(x), np.nan, y)
        return y

    def inv_vals(p, beta, gamma):
        y = np.full(p.shape, np.nan)
        ok = valid(beta, gamma) & (p >= 0.0) & (p <= 1.0)
        if not np.any(ok):
            return y
        inner = ok & (p > 0.0) & (p < 1.0)
        if np.any(inner):
            # Gholam: حل بستهٔ sqrt(x/beta)-sqrt(beta/x)
            # = gamma*Phi^-1(p)؛ ریشهٔ مثبت درجه‌دو.
            zp = np.array(
                [_NORM.inv_cdf(float(t)) if 0.0 < t < 1.0
                 else 0.0 for t in p.ravel()]).reshape(p.shape)
            t = np.where(inner, gamma, 1.0) * zp
            root = 0.5 * (t + np.sqrt(t * t + 4.0))
            vals = np.where(inner, beta, 1.0) * root * root
            y = np.where(inner, vals, y)
        y = np.where(ok & (p == 0.0), 0.0, y)
        y = np.where(ok & (p == 1.0), np.inf, y)
        return y

    def eval3(it, name, a, fn):
        if len(a) != 3:
            raise EvalError(
                f"{name} سه ورودی می‌خواهد: "
                f"y = {name}(x, beta, gamma)")
        x, beta, gamma = bcast(
            name, [numeric(name, v) for v in a])
        return multi_out(it, [fn(x, beta, gamma)])

    def h_pdf(it, a, requested):
        return eval3(it, "birnbaumsaunderspdf", a, pdf_vals)

    def h_cdf(it, a, requested):
        return eval3(it, "birnbaumsaunderscdf", a, cdf_vals)

    def h_inv(it, a, requested):
        return eval3(it, "birnbaumsaundersinv", a, inv_vals)

    def h_stat(it, a, requested):
        if len(a) != 2:
            raise EvalError(
                "birnbaumsaundersstat دو ورودی می‌خواهد: "
                "[m, v] = birnbaumsaundersstat(beta, gamma)")
        beta, gamma = bcast(
            "birnbaumsaundersstat",
            [numeric("birnbaumsaundersstat", v) for v in a])
        ok = valid(beta, gamma)
        # Gholam: میانگین و واریانس مستند؛ پارامتر نامعتبر
        # NaN می‌دهد.
        bs = np.where(ok, beta, 1.0)
        gs = np.where(ok, gamma, 1.0)
        mean = np.where(ok, bs * (1.0 + gs * gs / 2.0), np.nan)
        var = np.where(
            ok, (bs * gs) ** 2 * (1.0 + 5.0 * gs * gs / 4.0),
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
        name = "birnbaumsaundersrnd"
        if len(a) < 2:
            raise EvalError(
                f"{name} دست‌کم دو ورودی می‌خواهد: "
                f"r = {name}(beta, gamma)")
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
            beta, gamma = [np.full(shape, float(p.ravel()[0]))
                           for p in pars]
        else:
            beta, gamma = bcast(
                name, [numeric(name, v) for v in a])
            shape = beta.shape
        # Gholam: قرعه با تبدیل وارون از جریان rng مفسر
        # است تا rng(seed) تکرارش کند؛ پارامتر نامعتبر
        # NaN می‌دهد مثل betarnd.
        u = rng.random(shape) if hasattr(rng, "random") \
            else rng.random_sample(shape)
        return multi_out(it, [inv_vals(u, beta, gamma)])

    HANDLERS = {"birnbaumsaunderspdf": h_pdf,
                "birnbaumsaunderscdf": h_cdf,
                "birnbaumsaundersinv": h_inv,
                "birnbaumsaundersrnd": h_rnd,
                "birnbaumsaundersstat": h_stat}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1494_installed", False):
        _mr._statistics1494_installed = True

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
                       CATEGORY.get("loglogisticpdf",
                                    "Statistics"))
    out = {}
    out["birnbaumsaunderspdf"] = (
        lambda it, a: h_pdf(it, list(a), 1),
        "y = birnbaumsaunderspdf(x, beta, gamma)\n"
        "چگالی توزیع بیرنباوم-ساندرز (عمر خستگی) با مقیاس "
        "beta>0 و شکل gamma>0؛ پشتیبانی x>0 و بیرون آن "
        "صفر. x و پارامترها عنصری پخش می‌شوند و پارامتر "
        "نامعتبر NaN می‌دهد.\n"
        "مثال: y = birnbaumsaunderspdf(1, 1, 1)",
        (3, 1), cat)
    out["birnbaumsaunderscdf"] = (
        lambda it, a: h_cdf(it, list(a), 1),
        "y = birnbaumsaunderscdf(x, beta, gamma)\n"
        "احتمال تجمعی توزیع بیرنباوم-ساندرز با مقیاس beta>0 و "
        "شکل gamma>0. x و پارامترها عنصری پخش می‌شوند و "
        "پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: y = birnbaumsaunderscdf(1, 1, 1)",
        (3, 1), cat)
    out["birnbaumsaundersinv"] = (
        lambda it, a: h_inv(it, list(a), 1),
        "x = birnbaumsaundersinv(p, beta, gamma)\n"
        "وارون تابع توزیع تجمعی بیرنباوم-ساندرز با مقیاس "
        "beta>0 و شکل gamma>0 برای p میان 0 و 1؛ p بیرون "
        "بازه یا پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: x = birnbaumsaundersinv(0.5, 1, 1)",
        (3, 1), cat)
    out["birnbaumsaundersrnd"] = (
        lambda it, a: h_rnd(it, list(a), 1),
        "r = birnbaumsaundersrnd(beta, gamma)  یا  "
        "r = birnbaumsaundersrnd(beta, gamma, m, n)  یا  "
        "r = birnbaumsaundersrnd(beta, gamma, [m n])\n"
        "نمونهٔ تصادفی توزیع بیرنباوم-ساندرز با مقیاس beta>0 "
        "و شکل gamma>0 از جریان rng؛ با اندازهٔ خروجی "
        "پارامترها اسکالرند و بی‌اندازه عنصری پخش می‌شوند. "
        "پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: rng(1); r = birnbaumsaundersrnd(0.5, 2, 2, 2)",
        (-1, 1), cat)
    out["birnbaumsaundersstat"] = (
        lambda it, a: h_stat(it, list(a), 2),
        "[m, v] = birnbaumsaundersstat(beta, gamma)\n"
        "میانگین و واریانس توزیع بیرنباوم-ساندرز با مقیاس "
        "beta>0 و شکل gamma>0؛ پارامتر نامعتبر NaN "
        "می‌دهد.\n"
        "مثال: [m, v] = birnbaumsaundersstat(1, 1)",
        (2, 2), cat)
    return out
