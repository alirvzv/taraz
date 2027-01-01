# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف مستند خانوادهٔ Wishart را می‌بندد که
# پروب روی درخت ۱۴۹۰ نشان داد هر چهارتایش تعریف‌نشده‌اند:
# wishrnd و iwishrnd و wishpdf و iwishpdf. معناشناسی از
# صفحه‌های مستند MathWorks بازسازی شده، بی‌کپی کد.
"""Step 1491 (vertical toolbox depth): Wishart family.

Probe witness before this module (mr.run_source, tree at step
1490): wishrnd([1 0;0 1],3), iwishrnd([1 0;0 1],3),
wishpdf([2 0;0 2],[1 0;0 1],3) and iwishpdf([2 0;0 2],
[1 0;0 1],5) all errored as undefined functions, although the
multivariate normal/t families around them are complete.
Guard: tests/statistics/test_vertical1491.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1491 sorts after _stats1490, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the four new
names only.

Documented semantics (MathWorks wishrnd/iwishrnd/wishpdf/
iwishpdf reference pages; no MATLAB code copied):
- W = wishrnd(Sigma, nu): Wishart draw with covariance
  parameter Sigma (d-by-d symmetric positive definite) and
  nu degrees of freedom; E[W] = nu*Sigma.  Noninteger nu
  must be larger than d-1.
- [W, D] = wishrnd(Sigma, nu) also returns the (upper)
  Cholesky factor D of Sigma, Sigma = D'*D;
  W = wishrnd(Sigma, nu, D) uses the supplied D instead of
  computing it from Sigma.
- W = iwishrnd(Tau, nu): inverse Wishart draw; inv(W) is
  Wishart with covariance inv(Tau) and nu degrees of
  freedom, and E[W] = Tau/(nu-d-1).
- [W, DInv] = iwishrnd(Tau, nu) also returns the transpose
  of the inverse Cholesky factor of Tau, defined by
  DInv'*DInv = inv(Tau) with DInv lower triangular;
  W = iwishrnd(Tau, nu, DInv) uses the supplied DInv.
- y = wishpdf(W, Sigma, nu) / y = iwishpdf(W, Tau, nu):
  density at the d-by-d matrix W (zero outside the
  positive-definite cone).

Method here: Bartlett decomposition.  A lower-triangular A
with sqrt(chi-square_{nu-i+1}) diagonal and standard normal
below-diagonal entries gives A*A' ~ Wishart(I, nu), and
W = D'*A*A'*D ~ Wishart(Sigma, nu) for Sigma = D'*D.
iwishrnd inverts a Wishart(inv(Tau), nu) draw built from
DInv.  Draws come from the interpreter rng stream, so
rng(seed) reproduces them (the stream itself does not match
MATLAB's, as with every rng builtin in this tree).  The pdfs
are evaluated in log space with the multivariate gamma
function.

Honest remainder (MATLAB is not on this machine): exact
error texts; nu <= d-1 is rejected here for all four (the
documented wishrnd bound, applied to the family); a supplied
D/DInv is trusted as documented and not checked against
Sigma/Tau; wishpdf/iwishpdf return 0 for asymmetric or
non-positive-definite W (support of the density).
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

    # Gholam: پارامتر کوواریانس هر چهار تابع: مربعی، متقارن،
    # متناهی و معین مثبت؛ خروجی خود ماتریس و کولسکی بالایی
    # آن است (Sigma = D'*D مثل مستند MATLAB).
    def spd_param(name, label, v):
        C = numeric(v)
        if C is None or C.shape[0] != C.shape[1] \
                or C.shape[0] == 0 \
                or not np.all(np.isfinite(C)):
            raise EvalError(
                f"{name}: {label} ماتریس مربعی متناهی است")
        if not np.allclose(C, C.T, atol=1e-10):
            raise EvalError(f"{name}: {label} متقارن است")
        C = (C + C.T) / 2.0
        try:
            lower = np.linalg.cholesky(C)
        except np.linalg.LinAlgError:
            raise EvalError(
                f"{name}: {label} معین مثبت نیست")
        return C, lower.T

    def nu_scalar(name, v, d):
        a = numeric(v)
        if a is None or a.size != 1 \
                or not np.isfinite(a.ravel()[0]):
            raise EvalError(
                f"{name}: nu اسکالر متناهی است")
        nu = float(a.ravel()[0])
        # Gholam: کران مستند wishrnd برای nu غیرصحیح بزرگ‌تر
        # از d-1 است و این‌جا برای هر چهار تابع همان کران
        # اعمال می‌شود؛ nu صحیح کوچک‌تر از d توزیع تکین
        # می‌سازد و MATLAB هم ردش می‌کند.
        if nu <= d - 1:
            raise EvalError(
                f"{name}: nu باید بزرگ‌تر از d-1 باشد "
                f"(d={d})")
        return nu

    def factor_arg(name, label, v, d):
        F = numeric(v)
        if F is None or F.shape != (d, d) \
                or not np.all(np.isfinite(F)):
            raise EvalError(
                f"{name}: {label} ماتریس {d} در {d} "
                f"متناهی است")
        return F

    def bartlett_wishart(it, D, nu):
        # Gholam: تجزیهٔ Bartlett: قطر sqrt کای‌دو با
        # nu-i+1 درجه و زیرقطر نرمال استاندارد، هر دو از
        # جریان rng مفسر تا rng(seed) تکرارپذیر باشد؛
        # W = D'*A*A'*D میانگین nu*Sigma دارد.
        d = D.shape[0]
        rng = getattr(it, "_rng", None)
        if rng is None:
            rng = np.random.default_rng()
        A = np.tril(rng.standard_normal((d, d)), -1)
        diag_df = nu - np.arange(d, dtype=float)
        A[np.diag_indices(d)] = np.sqrt(
            rng.chisquare(diag_df))
        X = D.T @ A
        W = X @ X.T
        return (W + W.T) / 2.0

    def h_wishrnd(it, a, requested):
        if not 2 <= len(a) <= 3:
            raise EvalError(
                "wishrnd دو یا سه ورودی می‌خواهد: "
                "W = wishrnd(Sigma, nu, D)")
        Sigma, D = spd_param("wishrnd", "Sigma", a[0])
        d = Sigma.shape[0]
        nu = nu_scalar("wishrnd", a[1], d)
        if len(a) == 3:
            # Gholam: D داده‌شده طبق مستند جای محاسبه از
            # Sigma را می‌گیرد و با Sigma چک نمی‌شود.
            D = factor_arg("wishrnd", "D", a[2], d)
        W = bartlett_wishart(it, D, nu)
        outs = [W]
        if requested and requested >= 2:
            outs.append(D)
        return multi_out(it, outs)

    def h_iwishrnd(it, a, requested):
        if not 2 <= len(a) <= 3:
            raise EvalError(
                "iwishrnd دو یا سه ورودی می‌خواهد: "
                "W = iwishrnd(Tau, nu, DInv)")
        Tau, U = spd_param("iwishrnd", "Tau", a[0])
        d = Tau.shape[0]
        nu = nu_scalar("iwishrnd", a[1], d)
        if len(a) == 3:
            DInv = factor_arg("iwishrnd", "DInv", a[2], d)
        else:
            # Gholam: DInv = inv(U') با Tau = U'*U؛ آن‌گاه
            # DInv'*DInv = inv(Tau) و DInv پایین‌مثلثی است،
            # دقیقاً تعریف مستند.
            DInv = np.linalg.inv(U.T)
        # Gholam: وارون W ویشارت با کوواریانس inv(Tau) است
        # و مستند DInv'*DInv = inv(Tau) می‌گوید، پس در
        # Bartlett عامل D همان DInv است (فرم D'*A*A'*D
        # برای هر D با D'*D = کوواریانس درست است).
        inner = bartlett_wishart(it, DInv, nu)
        W = np.linalg.inv(inner)
        W = (W + W.T) / 2.0
        outs = [W]
        if requested and requested >= 2:
            outs.append(DInv)
        return multi_out(it, outs)

    def log_multigamma(a, d):
        # Gholam: گامای چندمتغیره در فضای لگاریتمی:
        # Gamma_d(a) = pi^(d(d-1)/4) prod Gamma(a+(1-i)/2).
        return (d * (d - 1) / 4.0 * math.log(math.pi)
                + sum(math.lgamma(a + (1 - i) / 2.0)
                      for i in range(1, d + 1)))

    def pdf_common(name, label, a):
        if len(a) != 3:
            raise EvalError(
                f"{name} سه ورودی می‌خواهد: "
                f"y = {name}(W, {label}, nu)")
        W = numeric(a[0])
        C, U = spd_param(name, label, a[1])
        d = C.shape[0]
        nu = nu_scalar(name, a[2], d)
        if W is None or W.shape != (d, d):
            raise EvalError(
                f"{name}: W ماتریس {d} در {d} است")
        return W, C, U, d, nu

    def w_logdet(W):
        # Gholam: W بیرون مخروط معین مثبت چگالی صفر دارد؛
        # نامتقارن یا نامعین یا نامتناهی None برمی‌گرداند.
        if not np.all(np.isfinite(W)) \
                or not np.allclose(W, W.T, atol=1e-10):
            return None
        try:
            chol = np.linalg.cholesky((W + W.T) / 2.0)
        except np.linalg.LinAlgError:
            return None
        return 2.0 * float(np.sum(np.log(np.diag(chol))))

    def h_wishpdf(it, a, requested):
        W, Sigma, U, d, nu = pdf_common(
            "wishpdf", "Sigma", a)
        logdet_w = w_logdet(W)
        if logdet_w is None:
            return multi_out(it, [np.array([[0.0]])])
        # Gholam: چگالی ویشارت در فضای لگاریتمی؛ رد
        # tr(Sigma^-1 W) با حل کولسکی Sigma گرفته می‌شود.
        sol = np.linalg.solve(U.T, W)
        trace = float(np.trace(np.linalg.solve(U, sol)))
        logdet_s = 2.0 * float(np.sum(np.log(np.diag(U))))
        logy = ((nu - d - 1) / 2.0 * logdet_w
                - 0.5 * trace
                - nu * d / 2.0 * math.log(2.0)
                - nu / 2.0 * logdet_s
                - log_multigamma(nu / 2.0, d))
        return multi_out(it, [np.array([[math.exp(logy)]])])

    def h_iwishpdf(it, a, requested):
        W, Tau, U, d, nu = pdf_common(
            "iwishpdf", "Tau", a)
        logdet_w = w_logdet(W)
        if logdet_w is None:
            return multi_out(it, [np.array([[0.0]])])
        # Gholam: چگالی ویشارت وارون؛ tr(Tau*W^-1) با حل
        # کولسکی W گرفته می‌شود تا وارون صریح ساخته نشود.
        chol_w = np.linalg.cholesky((W + W.T) / 2.0)
        sol = np.linalg.solve(chol_w, Tau)
        trace = float(np.trace(
            np.linalg.solve(chol_w.T, sol)))
        logdet_t = 2.0 * float(np.sum(np.log(np.diag(U))))
        logy = (nu / 2.0 * logdet_t
                - (nu + d + 1) / 2.0 * logdet_w
                - 0.5 * trace
                - nu * d / 2.0 * math.log(2.0)
                - log_multigamma(nu / 2.0, d))
        return multi_out(it, [np.array([[math.exp(logy)]])])

    HANDLERS = {"wishrnd": h_wishrnd,
                "iwishrnd": h_iwishrnd,
                "wishpdf": h_wishpdf,
                "iwishpdf": h_iwishpdf}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1491_installed", False):
        _mr._statistics1491_installed = True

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

    cat = CATEGORY.get("wishrnd",
                       CATEGORY.get("mvncdf", "Statistics"))
    out = {}
    out["wishrnd"] = (
        lambda it, a: h_wishrnd(it, list(a), 1),
        "W = wishrnd(Sigma, nu)  یا  [W, D] = wishrnd(Sigma, nu)  "
        "یا  W = wishrnd(Sigma, nu, D)\n"
        "ماتریس تصادفی ویشارت با پارامتر کوواریانس Sigma "
        "(مربعی، متقارن، معین مثبت) و nu درجهٔ آزادی؛ میانگین "
        "خروجی nu*Sigma است و nu غیرصحیح باید بزرگ‌تر از d-1 "
        "باشد. D عامل کولسکی بالایی Sigma است (Sigma = D'*D)؛ "
        "اگر داده شود به‌جای محاسبه از Sigma به کار می‌رود. "
        "قرعه از جریان rng می‌آید و rng(seed) تکرارش می‌کند.\n"
        "مثال: rng(1); W = wishrnd([2 0.5; 0.5 1], 5)",
        (-1, 2), cat)
    out["iwishrnd"] = (
        lambda it, a: h_iwishrnd(it, list(a), 1),
        "W = iwishrnd(Tau, nu)  یا  [W, DInv] = iwishrnd(Tau, nu)  "
        "یا  W = iwishrnd(Tau, nu, DInv)\n"
        "ماتریس تصادفی ویشارت وارون با پارامتر Tau (مربعی، "
        "متقارن، معین مثبت) و nu درجهٔ آزادی؛ وارون W ویشارت "
        "با کوواریانس inv(Tau) است و میانگین W برابر "
        "Tau/(nu-d-1) است. DInv پایین‌مثلثی است و "
        "DInv'*DInv = inv(Tau)؛ اگر داده شود به‌جای محاسبه از "
        "Tau به کار می‌رود. قرعه از جریان rng می‌آید.\n"
        "مثال: rng(1); W = iwishrnd([2 0.5; 0.5 1], 8)",
        (-1, 2), cat)
    out["wishpdf"] = (
        lambda it, a: h_wishpdf(it, list(a), 1),
        "y = wishpdf(W, Sigma, nu)\n"
        "چگالی توزیع ویشارت با پارامتر کوواریانس Sigma و nu "
        "درجهٔ آزادی در ماتریس d در d ‏W؛ بیرون مخروط معین "
        "مثبت صفر است. Sigma متقارن و معین مثبت است و nu "
        "بزرگ‌تر از d-1.\n"
        "مثال: y = wishpdf([2 0; 0 2], [1 0; 0 1], 3)",
        (3, 1), cat)
    out["iwishpdf"] = (
        lambda it, a: h_iwishpdf(it, list(a), 1),
        "y = iwishpdf(W, Tau, nu)\n"
        "چگالی توزیع ویشارت وارون با پارامتر Tau و nu درجهٔ "
        "آزادی در ماتریس d در d ‏W؛ بیرون مخروط معین مثبت "
        "صفر است. Tau متقارن و معین مثبت است و nu بزرگ‌تر "
        "از d-1.\n"
        "مثال: y = iwishpdf([2 0; 0 2], [1 0; 0 1], 5)",
        (3, 1), cat)
    return out
