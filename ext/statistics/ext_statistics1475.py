# -*- coding: utf-8 -*-
# Gholam: این فایل johnsrnd را می‌بندد، آخرین ردیف بی‌پوشش
# جدول Supported Distributions که یادداشت گام ۱۴۷۴ نام برد.
# johnsrnd گشتاوری نیست، کوانتایلی است: چهار کوانتایل در
# zهای هم‌فاصلهٔ نرمال استاندارد (پیش‌فرض ‎-1.5,-0.5,0.5,1.5‎)
# یا ماتریس ۲×۴ [z;x] می‌گیرد و از سیستم Johnson نمونه
# می‌دهد؛ خروجی دوم تایپ ('SL'/'SU'/'SB'/'SN') و سوم coefs
# ‏[gamma delta xi lambda] است با قرارداد
# z = gamma + delta*log(f((x-xi)/lambda)).
"""Step 1475 (Lane 2, vertical toolbox depth): johnsrnd, the
Johnson-system random generator -- the last uncovered row of
the MathWorks Supported Distributions table named at the end
of step 1474.

Probe witness before this module (mr.run_source, tree at step
1474): johnsrnd([13 18 27.2 36],3,1) and the three-output
form both errored "undefined function: johnsrnd".
Guard: tests/statistics/test_vertical1475.py.

Documented semantics (MathWorks johnsrnd page and the
"Generating Data Using Flexible Families" example, where
quantiles [13 18 27.2 36] give type SB; no MATLAB code
copied):
- r = johnsrnd(quantiles,m,n): quantiles is a 4-vector of
  distribution quantiles at the equally spaced standard
  normal quantiles -1.5,-0.5,0.5,1.5, or a 2-by-4 matrix
  whose first row gives four equally spaced normal quantiles
  and second row the matching distribution quantiles.
- [r,type,coefs] also returns the Johnson type ('SL' lognormal
  family, 'SU' unbounded, 'SB' bounded, 'SN' normal) and
  coefs = [gamma delta xi lambda] for
  z = gamma + delta*log(f(u)), u = (x-xi)/lambda, with
  f = u (SL), u+sqrt(1+u^2) (SU), u/(1-u) (SB), exp(u) (SN).
- Size forms follow the tree's random convention: no size ->
  1x1, one size -> square, [m n] or m,n.

Fitting is exact quantile interpolation, derived here from
the transform definitions: with m,n,p the three successive
quantile gaps, q = m*p/n^2 classifies the family (q<1 SB,
q>1 SU, q=1 SL, and m=n=p SN -- the SL gap ratios are
geometric and the SB/SU examples in the guard test pin the
inequality direction).  SL and SN are solved in closed form;
SB and SU solve the four quantile equations numerically and
the fit is rejected with a named error if the residual is
not tiny, so wrong numbers are never returned silently (the
Pearson precedent of step 1471).

Honest remainder (MATLAB is not on this machine): the exact
tolerance MATLAB uses at the SL/SN boundaries (relative
1e-10 here), the coefs convention where parameters are not
identifiable (SL lambda fixed to +-1, SN coefs [0 1 mu
sigma]; both reproduce the quantiles exactly under the
stated transform), acceptance of a 4-by-1 quantile vector,
and the exact error texts are stated assumptions, not
verified facts.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(f"johnsrnd: {msg}")

    def numeric(v):
        if text_of(v) is not None:
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def shape_args(args):
        if not args:
            return (1, 1)
        vals = []
        for a in args:
            va = numeric(a)
            if va is None or va.size == 0:
                err("اندازهٔ خروجی عددی باشد")
            vals.extend(float(v) for v in va.ravel(order="F"))
        if len(vals) == 1:
            vals = [vals[0], vals[0]]
        if any(v != int(v) or v < 0 for v in vals):
            err("اندازهٔ خروجی صحیح نامنفی باشد")
        return tuple(int(v) for v in vals)

    def parse_quantiles(v):
        a = numeric(v)
        if a is None:
            err("quantiles عددی باشد")
        if a.shape == (2, 4):
            z, x = a[0].copy(), a[1].copy()
        elif a.size == 4 and 1 in a.shape:
            z = np.array([-1.5, -0.5, 0.5, 1.5])
            x = a.ravel().copy()
        else:
            err("quantiles بردار چهارتایی یا ماتریس ۲×۴ باشد")
        if not (np.all(np.isfinite(z))
                and np.all(np.isfinite(x))):
            err("quantiles متناهی باشند")
        dz = np.diff(z)
        if np.any(dz <= 0) or np.max(np.abs(dz - dz[0])) \
                > 1e-10 * max(1.0, abs(dz[0])):
            err("کوانتایل‌های نرمال صعودی و هم‌فاصله باشند")
        if np.any(np.diff(x) <= 0):
            err("کوانتایل‌های توزیع صعودی باشند")
        return z, x

    def model(typ, par, z):
        # Gholam: وارون تبدیل Johnson؛ z نرمال استاندارد به x
        gamma, delta, xi, lam = par
        w = (z - gamma) / delta
        if typ == "SL":
            u = np.exp(w)
        elif typ == "SU":
            u = np.sinh(w)
        elif typ == "SB":
            u = 1.0 / (1.0 + np.exp(-w))
        else:  # SN
            u = w
        return xi + lam * u

    def fit(z, x):
        m, n, p = (float(x[1] - x[0]), float(x[2] - x[1]),
                   float(x[3] - x[2]))
        h = float(z[1] - z[0])
        scale = max(m, n, p)
        # Gholam: m=n=p یعنی نرمال؛ coefs با gamma=0 و delta=1
        if abs(m - n) <= 1e-10 * scale \
                and abs(n - p) <= 1e-10 * scale:
            mu = float(x[1] + n * (0.0 - z[1]) / h)
            return "SN", np.array([0.0, 1.0, mu, n / h])
        q = m * p / (n * n)
        if abs(q - 1.0) <= 1e-10:
            # Gholam: SL شکاف‌ها هندسی‌اند؛ lambda روی ±۱ ثابت
            # می‌شود چون با gamma قابل شناسایی جدا نیست.
            r = math.sqrt(p / m)
            a_amp = m / (r - 1.0)
            xi = float(x[0] - a_amp)
            lam = math.copysign(1.0, a_amp)
            delta = h / math.log(r)
            gamma = float(z[0] - delta * math.log(abs(a_amp)))
            return "SL", np.array([gamma, delta, xi, lam])
        typ = "SB" if q < 1.0 else "SU"
        if typ == "SB":
            par0 = np.array([0.0, 1.0,
                             x[0] - 0.25 * (x[3] - x[0]),
                             1.5 * (x[3] - x[0])])
        else:
            par0 = np.array([0.0, 1.0,
                             0.5 * (x[1] + x[2]), n])
        from scipy.optimize import fsolve
        par, _info, ier, _msg = fsolve(
            lambda par: model(typ, par, z) - x, par0,
            full_output=True)
        resid = np.max(np.abs(model(typ, par, z) - x))
        if ier != 1 or resid > 1e-8 * max(1.0, scale) \
                or par[1] == 0 or not np.all(np.isfinite(par)):
            err("برازش سیستم Johnson همگرا نشد")
        return typ, par

    def johnsrnd(it, a):
        if len(a) < 1:
            err("johnsrnd(quantiles[,sz...])")
        z, x = parse_quantiles(a[0])
        shape = shape_args(list(a[1:]))
        typ, par = fit(z, x)
        if 0 in shape:
            r = np.empty(shape)
        else:
            r = model(typ, par,
                      it._rng.standard_normal(shape))
        coefs = np.asarray(par, dtype=float).reshape(1, 4)
        return multi_out(it, [r, typ, coefs])

    return {
        "johnsrnd": (
            johnsrnd,
            "johnsrnd(quantiles[,sz...]): نمونهٔ سیستم Johnson "
            "از چهار کوانتایل در zهای ‎-1.5,-0.5,0.5,1.5‎ یا "
            "ماتریس ۲×۴ [z;x]؛ [r,type,coefs] هم می‌دهد با "
            "type از SL/SU/SB/SN و coefs ‏[gamma delta xi "
            "lambda].\n"
            "مثال: [r,type,coefs] = johnsrnd([13 18 27.2 36],"
            "100,1);",
            (-1, 3), "Statistics"),
    }
