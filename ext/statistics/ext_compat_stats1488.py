# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف مستند copulaparam را می‌بندد که پروب روی
# درخت ۱۴۸۷ نشان داد تعریف‌نشده است، در حالی که copulastat و
# copulafit و copulacdf و copulapdf و copularnd موجودند. معناشناسی
# از صفحهٔ مستند MathWorks بازسازی شده، بی‌کپی کد.
"""Step 1488 (Lane A, vertical toolbox depth): copulaparam.

Probe witness before this module (mr.run_source, tree at step
1487): copulaparam('Gaussian',-0.5) errored as an undefined
function, although copulastat already covers the forward
direction (Gaussian/t correlation matrix, Archimedean scalar
theta; Kendall exact, Spearman arcsin form for Gaussian/t and
Simpson integral of the cdf for Archimedean families).
Guard: tests/statistics/test_vertical1488.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1488 sorts after _stats1487, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the one new name
only.

Documented semantics (MathWorks copulaparam reference page; no
MATLAB code copied):
- rho = copulaparam('Gaussian', r) and
  rho = copulaparam('t', r, nu): linear correlation parameter
  from Kendall's tau (default) or Spearman's rho
  ('Type','Spearman').  r is a scalar or a p-by-p matrix of
  pairwise rank correlations; the result has the same shape.
- alpha = copulaparam(family, r) for family 'Clayton',
  'Frank' or 'Gumbel': Archimedean parameter from a scalar
  rank correlation.
- Kendall inversions are exact: Gaussian/t
  rho = sin(pi*r/2); Clayton alpha = 2r/(1-r) for r in
  [0,1); Gumbel alpha = 1/(1-r) for r in [0,1); Frank inverts
  tau = 1 - (4/alpha)*(1 - D1(alpha)) with D1 the first Debye
  function, evaluated by scipy quad; alpha is signed for
  r < 0 and 0 at r = 0.
- Spearman: Gaussian rho = 2*sin(pi*r/6) exactly.
  Archimedean and t invert rho_s = 12*E[UV] - 3 numerically:
  Archimedean by Gauss-Legendre quadrature of
  12*int int C(u,v) du dv - 3 over the unit square, t by
  Gauss-Hermite x generalized Gauss-Laguerre quadrature over
  the latent normal/chi-square representation.

Honest remainder (MATLAB is not on this machine): MATLAB
documents a smooth-fit approximation for the Spearman
inversions without a closed form; ours is deterministic
quadrature instead, so last-digit agreement with MATLAB is
not claimed.  The t quadrature converges slowly for very
small nu (nu near 1), where the t cdf of the latent ratio is
nearly a step function.  Exact error texts, validation of an
asymmetric r matrix (transformed elementwise here) and of
positive-semidefiniteness of the returned rho are stated
assumptions, not verified facts.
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

    def err(msg):
        raise EvalError(f"copulaparam: {msg}")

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

    # Gholam: وارون‌سازی‌های عددی با brentq و کوادراتور قطعی؛
    # scipy فقط همین‌جا و تنبل وارد می‌شود تا بارگذاری ماژول
    # سبک بماند.
    _gl_cache = {}

    def arch_spearman(family, alpha):
        # Gholam: rho_s = 12*int int C(u,v) du dv - 3 با
        # گاوس-لژاندر ۹۶ نقطه‌ای روی مربع واحد.
        if alpha == 0 or (family == "gumbel" and alpha == 1):
            return 0.0
        if "grid" not in _gl_cache:
            x, w = np.polynomial.legendre.leggauss(96)
            u = 0.5 * (x + 1.0)
            _gl_cache["grid"] = (u, 0.5 * w)
        u, w = _gl_cache["grid"]
        U, V = np.meshgrid(u, u, indexing="ij")
        a = alpha
        if family == "clayton":
            if a <= 1.0:
                C = (U ** -a + V ** -a - 1.0) ** (-1.0 / a)
            else:
                # Gholam: فرم لگاریتمی پایدار برای alpha بزرگ
                # تا u^-alpha سرریز نکند.
                L = np.logaddexp(-a * np.log(U),
                                 -a * np.log(V))
                C = np.exp(-(L + np.log1p(-np.exp(-L))) / a)
        elif family == "gumbel":
            # Gholam: s=(x^a+y^a)^(1/a) با x=-log(u) در فرم
            # لگاریتمی تا توان بزرگ سرریز نکند.
            s = np.exp(np.logaddexp(a * np.log(-np.log(U)),
                                    a * np.log(-np.log(V))) / a)
            C = np.exp(-s)
        else:  # frank, alpha > 0 here (sign handled outside)
            C = -np.log1p(np.expm1(-a * U) * np.expm1(-a * V)
                          / np.expm1(-a)) / a
        return float(12.0 * (w @ C @ w) - 3.0)

    def frank_tau(alpha):
        # Gholam: tau = 1 - 4/alpha*(1 - D1(alpha)) و
        # D1(alpha) = (1/alpha)*int_0^alpha t/(e^t-1) dt.
        from scipy.integrate import quad
        if alpha == 0:
            return 0.0
        val, _ = quad(lambda t: t / np.expm1(t) if t != 0
                      else 1.0, 0.0, alpha, limit=200)
        return 1.0 - 4.0 / alpha * (1.0 - val / alpha)

    _t_cache = {}

    def t_spearman(rho, nu):
        # Gholam: نمایش نهفتهٔ t: ‏X=Z1/sqrt(W/nu) و
        # Y=(rho*Z1+sqrt(1-rho^2)*Z2)/sqrt(W/nu) با
        # W~chi2_nu؛ امید UV با گاوس-هرمیت روی Zها و
        # گاوس-لاگر تعمیم‌یافته روی W/2 گرفته می‌شود.
        from scipy import special
        key = float(nu)
        if key not in _t_cache:
            n = 72 if nu < 2.5 else 48
            xh, wh = np.polynomial.hermite_e.hermegauss(n)
            wh = wh / math.sqrt(2.0 * math.pi)
            alpha = nu / 2.0 - 1.0
            xl, _ = special.roots_genlaguerre(n, alpha)
            # Gholam: وزن‌های لاگر برای nu بزرگ سرریز می‌کنند؛
            # وزن نرمال‌شده از فرمول بسته در فضای لگاریتمی
            # ساخته می‌شود تا مجموعشان ۱ شود.
            lag = special.eval_genlaguerre(n + 1, alpha, xl)
            log_w = (math.lgamma(n + alpha + 1.0) + np.log(xl)
                     - math.lgamma(n + 1.0)
                     - 2.0 * math.log(n + 1.0)
                     - 2.0 * np.log(np.abs(lag)))
            wl = np.exp(log_w - special.logsumexp(log_w))
            s = np.sqrt(2.0 * xl / nu)
            _t_cache[key] = (xh, wh, wl, s)
        xh, wh, wl, s = _t_cache[key]
        U = special.stdtr(nu, xh[:, None] / s[None, :])
        Y = (rho * xh[:, None, None]
             + math.sqrt(max(0.0, 1.0 - rho * rho))
             * xh[None, :, None]) / s[None, None, :]
        V = special.stdtr(nu, Y)
        euv = np.einsum("i,j,k,ik,ijk->", wh, wh, wl, U, V)
        return float(12.0 * euv - 3.0)

    def invert_monotone(f, r, lo, hi):
        # Gholam: f صعودی است و f(lo)<=r؛ کران بالا با
        # دوبرابرشدن پیدا و بعد brentq حل می‌کند.
        from scipy.optimize import brentq
        while f(hi) < r:
            hi *= 2.0
            if hi > 2.0 ** 26:
                err("همبستگی رتبه‌ای به 1 زیادی نزدیک است")
        return float(brentq(lambda a: f(a) - r, lo, hi,
                            xtol=1e-11, rtol=1e-12))

    def arch_param(family, r, typ):
        if family in ("clayton", "gumbel"):
            if r < 0 or r >= 1:
                err(f"در {family} همبستگی رتبه‌ای در [0,1) "
                    "است")
            if typ == "kendall":
                return 2.0 * r / (1.0 - r) if family == "clayton" \
                    else 1.0 / (1.0 - r)
            if r == 0:
                return 0.0 if family == "clayton" else 1.0
            lo = 0.0 if family == "clayton" else 1.0
            return invert_monotone(
                lambda a: arch_spearman(family, a), r, lo,
                lo + 1.0)
        # frank: alpha علامت‌دار و tau و rho_s هر دو فردند
        if abs(r) >= 1:
            err("در Frank همبستگی رتبه‌ای در (-1,1) است")
        if r == 0:
            return 0.0
        if typ == "kendall":
            alpha = invert_monotone(frank_tau, abs(r), 0.0, 1.0)
        else:
            alpha = invert_monotone(
                lambda a: arch_spearman("frank", a), abs(r),
                0.0, 1.0)
        return math.copysign(alpha, r)

    def elliptic_param(family, r, nu, typ):
        # Gholam: یک درایهٔ r به rho؛ علامت فرد است و
        # |r|=1 حد rho=+-1 است.
        if abs(r) > 1:
            err("همبستگی رتبه‌ای در [-1,1] است")
        if typ == "kendall" or family == "gaussian":
            if typ == "kendall":
                return math.sin(math.pi * r / 2.0)
            return 2.0 * math.sin(math.pi * r / 6.0)
        if r == 0 or abs(r) == 1:
            return float(r)
        from scipy.optimize import brentq
        target = abs(r)
        rho = brentq(
            lambda x: t_spearman(x, nu) - target, 0.0, 1.0,
            xtol=1e-10, rtol=1e-11)
        return math.copysign(float(rho), r)

    def h_copulaparam(it, a, requested):
        if len(a) < 2:
            err("rho = copulaparam('Gaussian', r) می‌خواهد")
        family = text_of(a[0])
        if family is None or family.strip().lower() not in (
                "gaussian", "t", "clayton", "gumbel", "frank"):
            err("خانواده یکی از Gaussian، t، Clayton، "
                "Gumbel، Frank است")
        family = family.strip().lower()
        ra = numeric(a[1])
        if ra is None or ra.size == 0 \
                or not np.all(np.isfinite(ra)):
            err("r اسکالر یا ماتریس همبستگی رتبه‌ای است")
        rest = list(a[2:])
        nu = None
        if family == "t":
            # Gholam: nu ورودی موضعی سوم است، پیش از
            # جفت‌های نام-مقدار.
            if not rest or text_of(rest[0]) is not None:
                err("کوپولای t به nu نیاز دارد: "
                    "copulaparam('t', r, nu)")
            na = numeric(rest.pop(0))
            if na is None or na.size != 1 or na.ravel()[0] <= 0:
                err("nu اسکالر مثبت است")
            nu = float(na.ravel()[0])
        opts = name_value("copulaparam", rest, ["Type"])
        typ = "kendall"
        if "Type" in opts:
            if not isinstance(opts["Type"], str) \
                    or opts["Type"].strip().lower() not in (
                        "kendall", "spearman"):
                err("Type یا 'Kendall' است یا 'Spearman'")
            typ = opts["Type"].strip().lower()
        if family in ("clayton", "gumbel", "frank"):
            if ra.size != 1:
                err("در خانوادهٔ ارشمیدسی r اسکالر است")
            alpha = arch_param(family, float(ra.ravel()[0]), typ)
            return multi_out(it, [np.array([[alpha]])])
        if ra.size != 1 and ra.shape[0] != ra.shape[1]:
            err("r اسکالر یا ماتریس مربعی p در p است")
        # Gholam: درایه‌های هم‌قدرمطلق یک بار حل می‌شوند؛
        # قطر ماتریس و جفت‌های متقارن دوباره حساب نمی‌شوند.
        cache = {}
        out = np.empty_like(ra)
        for idx in np.ndindex(ra.shape):
            r = float(ra[idx])
            key = abs(r)
            if key not in cache:
                cache[key] = abs(elliptic_param(
                    family, key, nu, typ))
            out[idx] = math.copysign(cache[key], r)
        return multi_out(it, [out])

    HANDLERS = {"copulaparam": h_copulaparam}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1488_installed", False):
        _mr._statistics1488_installed = True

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
    out["copulaparam"] = (
        lambda it, a: h_copulaparam(it, list(a), 1),
        "rho = copulaparam('Gaussian', r)\n"
        "rho = copulaparam('t', r, nu)\n"
        "alpha = copulaparam(family, r)\n"
        "پارامتر کوپولا از همبستگی رتبه‌ای: r تاو کندال است "
        "(پیش‌فرض) یا با 'Type','Spearman' ‏rho اسپیرمن. "
        "برای Gaussian و t ‏r اسکالر یا ماتریس p در p است و "
        "rho هم‌قالبش برمی‌گردد (Kendall دقیق: "
        "rho=sin(pi*r/2)؛ Spearman گاوسی دقیق: "
        "rho=2*sin(pi*r/6)؛ Spearman ‏t با وارون‌سازی عددی "
        "12*E[UV]-3). برای Clayton و Frank و Gumbel ‏r "
        "اسکالر است؛ Kendall دقیق است (Clayton: "
        "alpha=2r/(1-r)، ‏Gumbel: ‏alpha=1/(1-r)، ‏Frank با "
        "وارون‌سازی عددی تابع Debye و alpha علامت‌دار) و "
        "Spearman با کوادراتور روی C(u,v) وارون می‌شود. "
        "وارون copulastat است.\n"
        "مثال: rho = copulaparam('Gaussian', -0.5); "
        "alpha = copulaparam('Clayton', 0.5903)",
        (-1, 1),
        CATEGORY.get("copulaparam",
                     CATEGORY.get("copulastat", "Statistics")))
    return out
