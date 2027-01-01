# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف مستند خانوادهٔ مثلثی را می‌بندد که
# پروب روی درخت ۱۴۹۱ نشان داد هر پنج‌تایش تعریف‌نشده‌اند:
# triangpdf و triangcdf و trianginv و triangrnd و
# triangstat، در حالی که makedist('Triangular') و فرم عمومی
# pdf('Triangular',...) از گام ۱۴۶۷ هست. معناشناسی از
# صفحه‌های مستند MathWorks بازسازی شده، بی‌کپی کد.
"""Step 1492 (vertical toolbox depth): triangular family.

Probe witness before this module (mr.run_source, tree at step
1491): triangpdf(1,0,2,3), triangcdf(1,0,2,3),
trianginv(0.5,0,2,3), triangrnd(0,2,3) and triangstat(0,2,3)
all errored as undefined functions, although
makedist('Triangular','a',0,'b',2,'c',3) already evaluates
(pdf 1/3, cdf 1/6, icdf sqrt(3), mean 5/3, var 7/18 at the
probe point).  Guard: tests/statistics/test_vertical1492.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1492 sorts after _stats1491, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the five new
names only.

Documented semantics (MathWorks triangpdf/triangcdf/
trianginv/triangrnd/triangstat reference pages; no MATLAB
code copied):
- y = triangpdf(x, a, b, c): density of the triangular
  distribution with lower limit a, peak location b and upper
  limit c (a <= b <= c, a < c); piecewise linear, peak
  height 2/(c-a) at x = b, zero outside [a, c].
- y = triangcdf(x, a, b, c): cumulative probability.
- x = trianginv(p, a, b, c): inverse cdf for p in [0, 1].
- r = triangrnd(a, b, c), r = triangrnd(a, b, c, m, n, ...)
  and r = triangrnd(a, b, c, [m n ...]): random draws; with
  a size, a/b/c are scalars (the unifrnd/betarnd contract in
  this tree), without a size array parameters broadcast.
- [m, v] = triangstat(a, b, c): mean (a+b+c)/3 and variance
  (a^2+b^2+c^2-a*b-a*c-b*c)/18.
- x/p and a/b/c broadcast elementwise, as with betapdf.
  Invalid parameters (not a <= b <= c with a < c, or p
  outside [0, 1]) give NaN elementwise, the betapdf/unifpdf
  convention in this tree, not an error.

Method here: closed forms.  With F(b) = (b-a)/(c-a), the cdf
is (x-a)^2/((c-a)(b-a)) left of the peak and
1-(c-x)^2/((c-a)(c-b)) right of it; the inverse cdf and the
rnd draws (inverse transform of the interpreter rng stream,
so rng(seed) reproduces them; the stream itself does not
match MATLAB's, as with every rng builtin in this tree)
follow from those.  Peak-at-an-endpoint cases (b = a or
b = c) use the surviving one-sided formula.

Honest remainder (MATLAB is not on this machine): exact
error texts; NaN for invalid parameters follows this tree's
other distribution families and the generic
pdf('Triangular',...) path.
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

    # Gholam: پخش عنصری x/p و a و b و c مثل betapdf؛
    # ناسازگاری شکل خطاست، ولی پارامتر نامعتبر NaN می‌شود.
    def bcast(name, vals):
        try:
            return np.broadcast_arrays(*vals)
        except ValueError:
            raise EvalError(
                f"{name}: شکل ورودی‌ها با هم نمی‌خواند")

    def valid(a, b, c):
        # Gholam: قرارداد مستند و makedist گام ۱۴۶۷:
        # a<=b<=c و a<c و هر سه متناهی.
        return (np.isfinite(a) & np.isfinite(b)
                & np.isfinite(c) & (a <= b) & (b <= c)
                & (a < c))

    def pdf_vals(x, a, b, c):
        y = np.full(x.shape, np.nan)
        ok = valid(a, b, c)
        if not np.any(ok):
            return y
        y = np.where(ok, 0.0, y)
        # Gholam: سمت چپ قله فقط وقتی b>a پهناست و سمت
        # راست فقط وقتی c>b؛ قله روی سر بازه با فرمول
        # سمت دیگر ارتفاع 2/(c-a) می‌گیرد.
        left = ok & (b > a) & (x >= a) & (x <= b)
        y = np.where(
            left,
            2.0 * (x - a) / ((c - a) * np.where(b > a, b - a, 1.0)),
            y)
        right = ok & (c > b) & (x > b) & (x <= c)
        # Gholam: در x=b وقتی b=a است، نقطه روی سر چپ
        # است و باید ارتفاع قله را بگیرد، نه صفر سمت چپ.
        right = right | (ok & (b == a) & (x == a))
        y = np.where(
            right,
            2.0 * (c - x) / ((c - a) * np.where(c > b, c - b, 1.0)),
            y)
        y = np.where(ok & ~np.isfinite(x), np.nan, y)
        return y

    def cdf_vals(x, a, b, c):
        y = np.full(x.shape, np.nan)
        ok = valid(a, b, c)
        if not np.any(ok):
            return y
        y = np.where(ok & (x <= a), 0.0, y)
        y = np.where(ok & (x >= c), 1.0, y)
        left = ok & (b > a) & (x > a) & (x <= b)
        y = np.where(
            left,
            (x - a) ** 2
            / ((c - a) * np.where(b > a, b - a, 1.0)),
            y)
        right = ok & (c > b) & (x > b) & (x < c)
        y = np.where(
            right,
            1.0 - (c - x) ** 2
            / ((c - a) * np.where(c > b, c - b, 1.0)),
            y)
        y = np.where(ok & ~np.isfinite(x), np.nan, y)
        return y

    def inv_vals(p, a, b, c):
        y = np.full(p.shape, np.nan)
        ok = valid(a, b, c) & (p >= 0.0) & (p <= 1.0)
        if not np.any(ok):
            return y
        # Gholam: آستانهٔ دو شاخه F(b)=(b-a)/(c-a) است؛
        # هر شاخه وارون فرم بستهٔ cdf همان سمت است.
        fc = np.where(ok, (b - a) / np.where(ok, c - a, 1.0), 0.0)
        left = ok & (p <= fc)
        y = np.where(
            left,
            a + np.sqrt(np.maximum(p, 0.0) * (c - a) * (b - a)),
            y)
        right = ok & (p > fc)
        y = np.where(
            right,
            c - np.sqrt(
                np.maximum(1.0 - p, 0.0) * (c - a) * (c - b)),
            y)
        return y

    def eval4(it, name, a, fn):
        if len(a) != 4:
            raise EvalError(
                f"{name} چهار ورودی می‌خواهد: "
                f"y = {name}(x, a, b, c)")
        x, lo, peak, hi = bcast(
            name, [numeric(name, v) for v in a])
        return multi_out(it, [fn(x, lo, peak, hi)])

    def h_triangpdf(it, a, requested):
        return eval4(it, "triangpdf", a, pdf_vals)

    def h_triangcdf(it, a, requested):
        return eval4(it, "triangcdf", a, cdf_vals)

    def h_trianginv(it, a, requested):
        return eval4(it, "trianginv", a, inv_vals)

    def h_triangstat(it, a, requested):
        if len(a) != 3:
            raise EvalError(
                "triangstat سه ورودی می‌خواهد: "
                "[m, v] = triangstat(a, b, c)")
        lo, peak, hi = bcast(
            "triangstat",
            [numeric("triangstat", v) for v in a])
        ok = valid(lo, peak, hi)
        # Gholam: میانگین و واریانس مستند؛ همان فرمول
        # makedist گام ۱۴۶۷ تا دو سطح یکی بمانند.
        mean = np.where(ok, (lo + peak + hi) / 3.0, np.nan)
        var = np.where(
            ok,
            (lo * lo + peak * peak + hi * hi
             - lo * peak - lo * hi - peak * hi) / 18.0,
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

    def h_triangrnd(it, a, requested):
        if len(a) < 3:
            raise EvalError(
                "triangrnd دست‌کم سه ورودی می‌خواهد: "
                "r = triangrnd(a, b, c)")
        rng = getattr(it, "_rng", None)
        if rng is None:
            rng = np.random.default_rng()
        if len(a) > 3:
            # Gholam: با اندازهٔ خروجی پارامترها اسکالرند،
            # مثل unifrnd همین درخت.
            pars = [numeric("triangrnd", v) for v in a[:3]]
            if any(p.size != 1 for p in pars):
                raise EvalError(
                    "triangrnd: با اندازهٔ خروجی، "
                    "پارامترها اسکالرند")
            shape = size_of("triangrnd", list(a[3:]))
            lo, peak, hi = [np.full(shape, float(p.ravel()[0]))
                            for p in pars]
        else:
            lo, peak, hi = bcast(
                "triangrnd",
                [numeric("triangrnd", v) for v in a])
            shape = lo.shape
        # Gholam: قرعه با تبدیل وارون از جریان rng مفسر
        # است تا rng(seed) تکرارش کند؛ پارامتر نامعتبر
        # NaN می‌دهد مثل betarnd.
        u = rng.random(shape) if hasattr(rng, "random") \
            else rng.random_sample(shape)
        return multi_out(it, [inv_vals(u, lo, peak, hi)])

    HANDLERS = {"triangpdf": h_triangpdf,
                "triangcdf": h_triangcdf,
                "trianginv": h_trianginv,
                "triangrnd": h_triangrnd,
                "triangstat": h_triangstat}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1492_installed", False):
        _mr._statistics1492_installed = True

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
                       CATEGORY.get("wishrnd", "Statistics"))
    out = {}
    out["triangpdf"] = (
        lambda it, a: h_triangpdf(it, list(a), 1),
        "y = triangpdf(x, a, b, c)\n"
        "چگالی توزیع مثلثی با حد پایین a، قله b و حد بالا c "
        "(a<=b<=c و a<c)؛ خطی تکه‌ای با ارتفاع قلهٔ 2/(c-a) "
        "در x=b و صفر بیرون [a,c]. x و پارامترها عنصری پخش "
        "می‌شوند و پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: y = triangpdf(1, 0, 2, 3)",
        (4, 1), cat)
    out["triangcdf"] = (
        lambda it, a: h_triangcdf(it, list(a), 1),
        "y = triangcdf(x, a, b, c)\n"
        "احتمال تجمعی توزیع مثلثی با حد پایین a، قله b و حد "
        "بالا c (a<=b<=c و a<c). x و پارامترها عنصری پخش "
        "می‌شوند و پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: y = triangcdf(1, 0, 2, 3)",
        (4, 1), cat)
    out["trianginv"] = (
        lambda it, a: h_trianginv(it, list(a), 1),
        "x = trianginv(p, a, b, c)\n"
        "وارون تابع توزیع تجمعی مثلثی با حد پایین a، قله b و "
        "حد بالا c برای p میان 0 و 1؛ p بیرون بازه یا "
        "پارامتر نامعتبر NaN می‌دهد.\n"
        "مثال: x = trianginv(0.5, 0, 2, 3)",
        (4, 1), cat)
    out["triangrnd"] = (
        lambda it, a: h_triangrnd(it, list(a), 1),
        "r = triangrnd(a, b, c)  یا  r = triangrnd(a, b, c, m, n)  "
        "یا  r = triangrnd(a, b, c, [m n])\n"
        "نمونهٔ تصادفی توزیع مثلثی با حد پایین a، قله b و حد "
        "بالا c از جریان rng؛ با اندازهٔ خروجی پارامترها "
        "اسکالرند و بی‌اندازه عنصری پخش می‌شوند. پارامتر "
        "نامعتبر NaN می‌دهد.\n"
        "مثال: rng(1); r = triangrnd(0, 2, 3, 2, 2)",
        (-1, 1), cat)
    out["triangstat"] = (
        lambda it, a: h_triangstat(it, list(a), 2),
        "[m, v] = triangstat(a, b, c)\n"
        "میانگین (a+b+c)/3 و واریانس "
        "(a^2+b^2+c^2-a*b-a*c-b*c)/18 توزیع مثلثی با حد "
        "پایین a، قله b و حد بالا c؛ پارامتر نامعتبر NaN "
        "می‌دهد.\n"
        "مثال: [m, v] = triangstat(0, 2, 3)",
        (3, 2), cat)
    return out
