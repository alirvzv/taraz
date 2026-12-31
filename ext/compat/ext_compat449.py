"""گام ۴۴۹ (Lane 1) — بستن نقص‌های D1 تا D6 خانوادهٔ Curve
Fitting در fuzz446-fa.md.

حکم هر نقص:
D1 بسته شد: شیء برازش فراخوانی‌پذیر است و feval آن را
می‌گیرد؛ صورت‌های مستند cfun(x) و sfun(x,y) و sfun([x,y]) و
feval(cfun,x) و feval(sfun,[x,y]) و feval(sfun,x,y) و برای
fittype صورت ffun(coef1,...,x) و feval(ffun,coef1,...,x)
(و سطح با x و y) هست. فراخوانی مستقیم با قلاب کمینهٔ
_STRUCT_CALL_HOOK در mr.py است (دو خط منطق در eval_call،
به الگوی _SYS_BINOP_HOOK گام ۳۳۳)؛ ساختارهای عادی و
S(end) و S(:) دست‌نخورده‌اند.
D2 بسته شد: naturalinterp و biharmonicinterp و
thinplateinterp سطحی هست؛ natural همسایهٔ طبیعی سیبسون با
برون‌یابی خطی صفحهٔ مثلث مرزی (پیش‌فرض scatteredInterpolant
که سند درون‌یاب سطحی به آن ارجاع می‌دهد) و biharmonic و
thin-plate هر دو اسپلاین صفحهٔ نازک‌اند: در دوبعد هستهٔ
r^2(log r - 1) بیهارمونیک با شرط‌های جانبی مجموع وزن و
گشتاور صفر با r^2 log r صفحهٔ نازک یکی است و اختلاف ثابت
در جملهٔ ثابت جذب می‌شود؛ هستهٔ خانه griddata با روش v4
(همان فرم بیهارمونیک MATLAB) به کار می‌رود و برون‌یابی
خود اسپلاین است. صورت منحنی هر سه خطای نام‌دار است.
D3 بسته شد: ConstraintPoints ماتریس n-by-2 منحنی و
n-by-3 سطح، حداکثر به شمار ضرایب، برازش را از نقطه‌ها
می‌گذراند؛ برای غیرخطی Algorithm برابر Interior-Point
پذیرفته و خودکار برگزیده می‌شود (سند: نرم‌افزار خودش
بدل می‌کند) و TolCon کران نقض قید است و قید ناشدنی
خطای نام‌دار است. برازش ناپارامتریک (درون‌یاب و اسپلاین
هموار و lowess) آن را نمی‌پذیرد (سند). حل خطی با KKT و
غیرخطی و کران‌دار با SLSQP روی مدل ارزیابی‌شده از روی
فرمول یا دستگیره است؛ آغاز از برازش بی‌قید گام ۴۴۶ است.
D4 بسته شد: fittype(@(a,b,x) a*x+b) و صورت‌های
coefficients و problem و independent و dependent و
options؛ ترتیب ورودی دستگیره ضرایب، سپس problem، سپس
مستقل‌هاست و مستقل پیش‌فرض آخرین ورودی است. متغیرهای
گرفته‌شدهٔ فضای کاری در ارزیابی می‌مانند (دستگیره در
میدان handle شیء نگه داشته می‌شود) و fit با دستگیرهٔ
بی‌نام مستقیم نیز هست. دستگیرهٔ نام‌دار (@sin) رد است:
صورت مستند anonymousFunction است.
D5 بسته شد: o=fitoptions بی‌پرانتز گزینهٔ پایه می‌دهد؛
نام به فهرست نام‌های برهنهٔ mr.py افزوده شد.
D6 بسته شد: سازنده‌های cfit و sfit با
cfit(fittype,coeff1,...,coeffn) و مقادیر problem پس از
ضرایب، numargs برابر شمار argnames (ضرایب و problem و
مستقل‌ها؛ مثال مستند fittype('a*x^2+b*exp(n*x)') چهار
است) و دیسپچ quad2d(sfit,a,b,c,d) با کران تابعی و
plot(fit,...) برای منحنی (fit و residuals و predfunc و
predobs و deriv1 و deriv2 و integral و خط‌های داده و
outliers) و سطح. سه نام تازه: cfit و sfit و numargs.

قراردادهای پین‌شده و مانده‌های صادقانه: شیءها همچنان
ساختار گام ۴۴۶‌اند و میدان handle فقط برای مدل دستگیره‌ای
افزوده می‌شود. سازندهٔ cfit/sfit برای مدل ناپارامتریک
(درون‌یاب و اسپلاین و lowess) خطای نام‌دار است چون داده
ندارد و سندش در این گام قطعی نشد. آمار gof سازندهٔ دستی
NaN است. plot سطحی در خانه surf و plot3 نیست و برش‌های
شبکهٔ سطح با plot متنی خانه کشیده می‌شود، نه سطح MATLAB.
مقادیر problem برداری در مدل دستگیره‌ای پشتیبانی نمی‌شود
(اسکالر است). ExtrapolationMethod درون‌یاب و نام روش‌های
تازهٔ fitoptions (LinearInterpolant و مانند آن) بیرون از
کاتالوگ D1 تا D6 بود و ساخته نشد. هیچ ادعای بی‌سندی
ساخته نشد؛ هر شش نقص سند MathWorks داشت.
"""
import ast
import math
import re

import numpy as _np

# Step 1001 (lazy registry): this module preloads for its
# _STRUCT_CALL_HOOK, so its SciPy imports must not tax every
# startup; the proxies load SciPy on first attribute use.
import mr as _mr_top
_integrate = _mr_top._lazy_import("scipy.integrate")
_interp = _mr_top._lazy_import("scipy.interpolate")
_opt = _mr_top._lazy_import("scipy.optimize")
_stats = _mr_top._lazy_import("scipy.stats")


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    cat = "درون‌یابی و برازش"

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for nm in names:
            CATEGORY[nm] = title
    FunctionHandle = _mr.FunctionHandle

    SURF_INTERP = ("naturalinterp", "biharmonicinterp",
                   "thinplateinterp")
    NONPARAM = SURF_INTERP + (
        "linearinterp", "nearestinterp", "cubicinterp",
        "pchipinterp", "cubicspline", "smoothingspline",
        "lowess", "loess")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ---------- generic helpers ----------

    def is_struct(v):
        return isinstance(v, StructArray) and v.shape == (1, 1)

    def struct_of(d):
        return StructArray(list(d.keys()), [[dict(d)]])

    def cell_col(items):
        items = list(items)
        if not items:
            return CellArray([], ncols=1)
        return CellArray([[x] for x in items])

    def cell_texts(v):
        if isinstance(v, str):
            return [v]
        if isinstance(v, StringArray):
            return list(v.flat_column_major())
        if isinstance(v, CellArray):
            out = []
            for x in v.flat_column_major():
                t = text_of(x)
                if t is None:
                    return None
                out.append(t)
            return out
        return None

    def num(name, v, what, allow_empty=False):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StringArray, StructArray,
                    FunctionHandle)):
            err(name, f"{what} عددی است")
        try:
            a = np.asarray(as_array(v))
        except Exception:
            err(name, f"{what} عددی است")
        if a.dtype == object or a.ndim > 2:
            err(name, f"{what} ماتریس عددی است")
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(name, f"{what} حقیقی است")
            a = a.real
        a = np.asarray(a, dtype=float)
        if a.size == 0 and not allow_empty:
            err(name, f"{what} تهی نیست")
        return a

    def scalar_num(name, v, what):
        a = num(name, v, what)
        if a.size != 1:
            err(name, f"{what} اسکالر است")
        return float(a.ravel()[0])

    def vec(name, v, what, allow_empty=False):
        a = num(name, v, what, allow_empty=allow_empty)
        if a.size == 0:
            return np.empty(0)
        if min(a.shape) != 1:
            err(name, f"{what} بردار است")
        return a.ravel().astype(float)

    def empty():
        return np.empty((0, 0))

    def row(v):
        v = np.asarray(v, dtype=float).ravel()
        return v.reshape(1, -1) if v.size else empty()

    def colv(v):
        return np.asarray(v, dtype=float).ravel().reshape(-1, 1)

    def scal(x):
        return np.array([[float(x)]])

    def fields(v):
        return v.data[0][0]

    def is_fitlike(v):
        return is_struct(v) and {
            "type", "category", "formula", "coeffnames",
            "independent", "dependent", "problem"} <= set(
                v.fields)

    def is_fitted(v):
        return is_fitlike(v) and "coefficients" in v.fields

    def is_special(v):
        if not is_fitlike(v):
            return False
        d = fields(v)
        return "handle" in d or text_of(d["type"]) in SURF_INTERP

    def indep_names(d):
        return cell_texts(d["independent"]) or ["x"]

    def is_surface(d):
        return len(indep_names(d)) >= 2

    def is_options_struct(v):
        return is_struct(v) and "Method" in v.fields \
            and "Normalize" in v.fields

    # ---------- formula evaluation ----------

    FUNCS = {
        "exp": np.exp, "log": np.log, "log10": np.log10,
        "log2": np.log2, "sqrt": np.sqrt, "sin": np.sin,
        "cos": np.cos, "tan": np.tan, "asin": np.arcsin,
        "acos": np.arccos, "atan": np.arctan,
        "atan2": np.arctan2, "sinh": np.sinh, "cosh": np.cosh,
        "tanh": np.tanh, "abs": np.abs, "sign": np.sign,
        "floor": np.floor, "ceil": np.ceil, "round": np.round,
    }
    from scipy.special import erf as _erf
    FUNCS["erf"] = _erf

    def eval_formula(name, formula, env, n):
        src = formula.replace(".^", "**").replace("^", "**") \
            .replace(".*", "*").replace("./", "/") \
            .replace(".\\", "\\")
        try:
            tree = ast.parse(src, mode="eval")
        except SyntaxError:
            err(name, f"فرمول خوانده نشد: {formula!r}")

        def ev(node):
            if isinstance(node, ast.Expression):
                return ev(node.body)
            if isinstance(node, ast.Constant):
                if not isinstance(node.value, (int, float)):
                    raise ValueError("constant")
                return float(node.value)
            if isinstance(node, ast.Name):
                if node.id in env:
                    return env[node.id]
                if node.id == "pi":
                    return math.pi
                raise ValueError(node.id)
            if isinstance(node, ast.UnaryOp):
                v = ev(node.operand)
                return -v if isinstance(node.op, ast.USub) else v
            if isinstance(node, ast.BinOp):
                a, b = ev(node.left), ev(node.right)
                if isinstance(node.op, ast.Add):
                    return a + b
                if isinstance(node.op, ast.Sub):
                    return a - b
                if isinstance(node.op, ast.Mult):
                    return a * b
                if isinstance(node.op, ast.Div):
                    return a / b
                if isinstance(node.op, ast.Pow):
                    return a ** b
                raise ValueError("op")
            if isinstance(node, ast.Call) and isinstance(
                    node.func, ast.Name) \
                    and node.func.id in FUNCS:
                return FUNCS[node.func.id](
                    *[ev(a) for a in node.args])
            raise ValueError("node")

        try:
            with np.errstate(all="ignore"):
                out = ev(tree)
        except EvalError:
            raise
        except Exception:
            err(name, f"فرمول ارزیابی نشد: {formula!r}")
        return np.broadcast_to(
            np.asarray(out, dtype=float), (n,)).copy()

    def model_eval(name, it, d, coef, prob, Xn):
        """Parametric model at normalized predictors Xn (n,d)."""
        coef = np.asarray(coef, dtype=float).ravel()
        prob = np.asarray(prob, dtype=float).ravel()
        if "handle" in d:
            args = [scal(c) for c in coef] \
                + [scal(p) for p in prob] \
                + [colv(Xn[:, k]) for k in range(Xn.shape[1])]
            out = it.call_handle(d["handle"], args, 1)
            a = np.asarray(as_array(out), dtype=float)
            return np.broadcast_to(
                a.ravel(), (Xn.shape[0],)).copy()
        env = {}
        for k, cname in enumerate(
                cell_texts(d["coeffnames"]) or []):
            env[cname] = coef[k]
        for k, pname in enumerate(cell_texts(d["problem"]) or []):
            env[pname] = prob[k] if k < len(prob) else 1.0
        for k, vname in enumerate(indep_names(d)):
            env[vname] = Xn[:, k]
        return eval_formula(name, text_of(d["formula"]) or "",
                            env, Xn.shape[0])

    # ---------- nonparametric evaluation ----------

    def aggregate_surface(pts, z, w):
        uniq, inv = np.unique(pts, axis=0, return_inverse=True)
        if len(uniq) == len(pts):
            return pts, z
        vals = np.zeros(len(uniq))
        for i in range(len(uniq)):
            m = inv == i
            vals[i] = np.average(z[m], weights=w[m]) \
                if w[m].sum() > 0 else np.mean(z[m])
        return uniq, vals

    def robust_weights(r, kind):
        if kind == "LAR":
            return 1.0 / np.maximum(np.abs(r), 1e-8)
        s = np.median(np.abs(r - np.median(r))) / 0.6745
        if s == 0 or not np.isfinite(s):
            return np.ones_like(r)
        u = r / (4.685 * s)
        return (1 - u ** 2) ** 2 * (np.abs(u) < 1)

    def eval_nonparam(name, d, Xn):
        t = text_of(d["type"])
        center = np.asarray(d["center"], dtype=float).ravel()
        scale = np.asarray(d["scale"], dtype=float).ravel()
        if not is_surface(d):
            xq = Xn[:, 0]
            breaks = np.asarray(d["breaks"], dtype=float).ravel()
            values = np.asarray(d["values"], dtype=float).ravel()
            if t == "linearinterp":
                out = np.interp(xq, breaks, values)
                if len(breaks) > 1:
                    sl = (values[1] - values[0]) \
                        / (breaks[1] - breaks[0])
                    sr = (values[-1] - values[-2]) \
                        / (breaks[-1] - breaks[-2])
                    out = np.where(
                        xq < breaks[0],
                        values[0] + sl * (xq - breaks[0]), out)
                    out = np.where(
                        xq > breaks[-1],
                        values[-1] + sr * (xq - breaks[-1]), out)
                return out
            if t == "nearestinterp":
                idx = np.abs(xq[:, None]
                             - breaks[None, :]).argmin(axis=1)
                return values[idx]
            if t == "pchipinterp":
                return np.asarray(_interp.PchipInterpolator(
                    breaks, values, extrapolate=True)(xq),
                    dtype=float)
            if t in ("cubicinterp", "cubicspline"):
                return np.asarray(_interp.CubicSpline(
                    breaks, values, bc_type="not-a-knot",
                    extrapolate=True)(xq), dtype=float)
            if t == "smoothingspline":
                y = np.asarray(d["ydata"], dtype=float).ravel()
                w = np.asarray(d["weights"], dtype=float).ravel()
                xn = (np.asarray(d["xdata"], dtype=float).ravel()
                      - center[0]) / scale[0]
                order = np.argsort(xn, kind="stable")
                _, inv = np.unique(xn[order],
                                   return_inverse=True)
                w_agg = np.array([math.sqrt(max(
                    w[order][inv == i].sum(), 1e-30))
                    for i in range(len(breaks))])
                p = 0.999
                if isinstance(d.get("smoothingparam"),
                              np.ndarray) \
                        and d["smoothingparam"].size:
                    p = float(d["smoothingparam"].ravel()[0])
                # documented objective (same p as csaps):
                # p*sum(w*(y-f)^2) + (1-p)*int(f''^2), natural
                # cubic spline; p=1 interpolates, p=0 is the
                # least-squares straight line.  Solved in value
                # space with the natural-spline roughness matrix
                # (step 1318 vertical; the old UnivariateSpline
                # s-heuristic ignored SmoothingParam below ~0.9).
                if p >= 1 or len(breaks) < 3:
                    vals = values
                else:
                    nb = len(breaks)
                    R = np.zeros((nb, nb))
                    basis = []
                    for i in range(nb):
                        e = np.zeros(nb); e[i] = 1.0
                        basis.append(_interp.CubicSpline(
                            breaks, e, bc_type="natural"))
                    gx, gw = np.polynomial.legendre.leggauss(4)
                    for lo_b, hi_b in zip(breaks[:-1], breaks[1:]):
                        t = 0.5 * (lo_b + hi_b) \
                            + 0.5 * (hi_b - lo_b) * gx
                        D = np.array([s_(t, 2) for s_ in basis])
                        R += (D * (0.5 * (hi_b - lo_b) * gw)) @ D.T
                    W = np.diag(w_agg ** 2)
                    A = p * W + (1 - p) * R
                    rhs = p * W @ values
                    if p <= 0:
                        # R nullspace is the straight lines
                        A = R + 1e-12 * np.eye(nb)
                        rhs = np.zeros(nb)
                        vals0, *_ = np.linalg.lstsq(
                            np.column_stack(
                                [np.ones(nb), breaks]) * w_agg[:, None],
                            values * w_agg, rcond=None)
                        vals = vals0[0] + vals0[1] * breaks
                    else:
                        vals = np.linalg.solve(A, rhs)
                sp = _interp.CubicSpline(
                    breaks, vals, bc_type="natural",
                    extrapolate=True)
                return np.asarray(sp(xq), dtype=float)
            err(name, f"مدل '{t}' ارزیابی‌پذیر نیست")
        xdata = np.asarray(d["xdata"], dtype=float)
        pts = (xdata - center) / scale
        z = np.asarray(d["ydata"], dtype=float).ravel()
        w = np.asarray(d["weights"], dtype=float).ravel()
        if t in ("lowess", "loess"):
            deg = 1 if t == "lowess" else 2
            span = 0.25
            if isinstance(d.get("span"), np.ndarray) \
                    and d["span"].size:
                span = float(d["span"].ravel()[0])
            robust = "Off"
            if "options" in d and is_options_struct(d["options"]):
                od = fields(d["options"])
                if "Robust" in od:
                    robust = text_of(od["Robust"]) or "Off"
            terms = [(a, tot - a) for tot in range(deg + 1)
                     for a in range(tot, -1, -1)]
            out = np.empty(Xn.shape[0])
            for qi in range(Xn.shape[0]):
                q = Xn[qi]
                dist = np.sqrt(np.sum((pts - q) ** 2, axis=1))
                k = min(max(int(math.ceil(span * len(z))),
                            len(terms) + 2), len(z))
                hband = np.sort(dist)[k - 1]
                if hband <= 0:
                    out[qi] = z[np.argmin(dist)]
                    continue
                u = np.clip(dist / hband, 0, 1)
                wloc = (1 - u ** 3) ** 3
                A = np.column_stack([
                    (pts[:, 0] - q[0]) ** a
                    * (pts[:, 1] - q[1]) ** b
                    for a, b in terms])
                rw = np.ones_like(z)
                coef = None
                for _ in range(30 if robust != "Off" else 1):
                    sw = np.sqrt(wloc * rw * w)
                    coef, *_ = np.linalg.lstsq(
                        A * sw[:, None], z * sw, rcond=None)
                    if robust == "Off":
                        break
                    rw = robust_weights(z - A @ coef, robust)
                out[qi] = coef[0]
            return out
        pts_a, z_a = aggregate_surface(pts, z, w)
        if t == "naturalinterp":
            return np.asarray(_mr._eval_scattered(
                name, pts_a, z_a, Xn, "natural", "linear"),
                dtype=float)
        if t in ("biharmonicinterp", "thinplateinterp"):
            return np.asarray(_mr._eval_scattered(
                name, pts_a, z_a, Xn, "v4", "linear"),
                dtype=float)
        if t == "linearinterp":
            out = _interp.LinearNDInterpolator(pts_a, z_a)(Xn)
            nan_m = ~np.isfinite(out)
            if np.any(nan_m):
                out[nan_m] = _interp.NearestNDInterpolator(
                    pts_a, z_a)(Xn[nan_m])
            return np.asarray(out, dtype=float)
        if t == "nearestinterp":
            return np.asarray(_interp.NearestNDInterpolator(
                pts_a, z_a)(Xn), dtype=float)
        if t == "cubicinterp":
            out = _interp.CloughTocher2DInterpolator(
                pts_a, z_a)(Xn)
            nan_m = ~np.isfinite(out)
            if np.any(nan_m):
                out[nan_m] = _interp.NearestNDInterpolator(
                    pts_a, z_a)(Xn[nan_m])
            return np.asarray(out, dtype=float)
        err(name, f"مدل '{t}' ارزیابی‌پذیر نیست")

    def eval_fit(name, it, obj, X):
        """X original predictors (n,d) -> yhat (n,)."""
        d = fields(obj)
        center = np.asarray(d["center"], dtype=float).ravel()
        scale = np.asarray(d["scale"], dtype=float).ravel()
        Xn = (X - center) / scale
        if text_of(d["type"]) in NONPARAM:
            return eval_nonparam(name, d, Xn)
        coef = np.asarray(d["coefficients"], dtype=float).ravel()
        prob = np.asarray(d["probvalues"], dtype=float).ravel() \
            if isinstance(d.get("probvalues"), np.ndarray) \
            else np.empty(0)
        return model_eval(name, it, d, coef, prob, Xn)

    def parse_query(name, d, args):
        """Predictor args -> (X, shape)."""
        if not is_surface(d):
            if len(args) != 1:
                err(name, "یک ورودی نقطهٔ پرسش می‌خواهد")
            a = num(name, args[0], "x")
            return a.ravel().reshape(-1, 1), a.shape
        if len(args) == 2:
            a = num(name, args[0], "x")
            b = num(name, args[1], "y")
            if a.shape != b.shape:
                err(name, "x و y هم‌اندازه‌اند")
            return np.column_stack([a.ravel(), b.ravel()]), a.shape
        if len(args) == 1:
            a = num(name, args[0], "[x y]")
            if a.ndim == 2 and a.shape[1] == 2:
                return a.astype(float), (a.shape[0], 1)
            err(name, "برای سطح x و y یا ماتریس [x y] می‌خواهد")
        err(name, "برای سطح x و y یا ماتریس [x y] می‌خواهد")

    def evaluate_object(name, it, obj, args):
        d = fields(obj)
        if is_fitted(obj):
            X, shape = parse_query(name, d, list(args))
            return eval_fit(name, it, obj, X).reshape(shape)
        # fittype: coef..., problem..., query
        ncoef = len(cell_texts(d["coeffnames"]) or [])
        nprob = len(cell_texts(d["problem"]) or [])
        if len(args) < ncoef + nprob + 1:
            err(name, f"fittype {ncoef} ضریب و {nprob} پارامتر "
                "problem و نقطهٔ پرسش می‌خواهد")
        coef = [scalar_num(name, args[k], "ضریب")
                for k in range(ncoef)]
        prob = [scalar_num(name, args[ncoef + k], "problem")
                for k in range(nprob)]
        X, shape = parse_query(
            name, d, list(args[ncoef + nprob:]))
        nd = len(indep_names(d))
        tmp = dict(d)
        tmp.update(coefficients=row(coef),
                   probvalues=row(prob),
                   center=row(np.zeros(nd)),
                   scale=row(np.ones(nd)))
        return eval_fit(name, it, struct_of(tmp), X).reshape(shape)

    # ---------- fittype with function handle (D4) ----------

    def parse_fittype_options(name, rest):
        if len(rest) % 2:
            err(name, "گزینه‌ها جفت نام-مقدارند")
        opts = {}
        options = None
        for i in range(0, len(rest), 2):
            key = text_of(rest[i])
            if key is None:
                err(name, "نام گزینه رشته است")
            k = key.strip().lower()
            v = rest[i + 1]
            if k in ("coefficients", "coeff", "independent",
                     "indep", "dependent", "depend", "problem"):
                texts = cell_texts(v)
                if texts is None:
                    err(name, f"'{key}' سلول رشته‌ای یا رشته است")
                canon = {"coeff": "coefficients",
                         "indep": "independent",
                         "depend": "dependent"}.get(k, k)
                opts[canon] = texts
            elif k == "options":
                if not is_options_struct(v):
                    err(name, "'options' شیء fitoptions است")
                options = v
            else:
                err(name, f"گزینهٔ '{key}' شناخته نیست؛ "
                    "coefficients و independent و dependent و "
                    "problem و options")
        return opts, options

    def default_options_struct(islinear):
        method = "LinearLeastSquares" if islinear \
            else "NonlinearLeastSquares"
        return ORIG["fitoptions"](
            None, ["Method", method])

    def overlay_options(name, base_struct, given_struct,
                        islinear):
        """given fitoptions over defaults, method checked."""
        want = "LinearLeastSquares" if islinear \
            else "NonlinearLeastSquares"
        gd = fields(given_struct)
        method = text_of(gd.get("Method", ""))
        if method not in (want, "None"):
            err(name, f"Method گزینه‌ها '{method}' با مدل "
                f"'{want}' نمی‌خواند")
        out = dict(fields(base_struct))
        for k, v in gd.items():
            if k == "Method":
                continue
            if isinstance(v, np.ndarray) and v.size == 0 \
                    and k in out and isinstance(
                        out[k], np.ndarray) and out[k].size:
                continue
            if k in out or k == "Problem":
                out[k] = v
        return struct_of(out)

    def fittype_handle(it, handle, rest):
        name = "fittype"
        if handle.name is not None or handle.params is None:
            err(name, "fittype دستگیرهٔ بی‌نام می‌خواهد: "
                "fittype(@(a,b,x) a*x+b)")
        params = list(handle.params)
        if "varargin" in params:
            err(name, "دستگیرهٔ fittype varargin نمی‌گیرد")
        opts, options = parse_fittype_options(name, rest)
        problem = opts.get("problem", [])
        indep = opts.get("independent")
        coeffs = opts.get("coefficients")
        if indep is None:
            if coeffs is not None:
                rest_params = params[len(coeffs)
                                     + len(problem):]
                if not rest_params:
                    err(name, "متغیر مستقل در دستگیره نیست")
                indep = rest_params
            else:
                indep = params[-1:]
        if coeffs is None:
            nlead = len(params) - len(problem) - len(indep)
            if nlead < 1:
                err(name, "دستگیره دست‌کم یک ضریب و یک متغیر "
                    "مستقل می‌خواهد")
            coeffs = params[:nlead]
        if params != coeffs + problem + indep:
            err(name, "ترتیب ورودی دستگیره ضرایب، سپس problem، "
                "سپس متغیرهای مستقل است: "
                + ", ".join(params))
        if len(set(params)) != len(params):
            err(name, "نام ورودی‌های دستگیره یکتا نیست")
        depend = opts.get("dependent") or (
            ["z"] if len(indep) == 2 else ["y"])
        if len(depend) != 1:
            err(name, "dependent یک نام است")
        formula = _mr.expr_to_str(handle.body)
        # linearity probe, as in step 446 custom expressions
        d = {"type": "custom", "category": "custom",
             "formula": formula,
             "coeffnames": cell_col(coeffs),
             "independent": cell_col(indep),
             "dependent": cell_col(depend),
             "problem": cell_col(problem),
             "handle": handle}
        islinear = False
        try:
            rng_pts = np.array([[0.3, 0.7], [1.0, 1.3],
                                [1.7, 0.4], [2.3, 1.9]])
            X = rng_pts[:, :len(indep)]
            prob = np.ones(len(problem))
            f0 = model_eval(name, it, d, np.zeros(len(coeffs)),
                            prob, X)
            cols = []
            for k in range(len(coeffs)):
                e = np.zeros(len(coeffs))
                e[k] = 1.0
                cols.append(model_eval(name, it, d, e, prob, X)
                            - f0)
            test_c = np.linspace(0.7, 1.9, len(coeffs))
            got = model_eval(name, it, d, test_c, prob, X)
            want = f0 + sum(test_c[k] * cols[k]
                            for k in range(len(coeffs)))
            islinear = bool(np.all(np.isfinite(got))
                            and np.allclose(got, want,
                                            rtol=1e-8,
                                            atol=1e-10))
        except Exception:
            islinear = False
        base_opts = default_options_struct(islinear)
        if options is not None:
            base_opts = overlay_options(name, base_opts, options,
                                        islinear)
        d.update(islinear=np.array([[islinear]]),
                 numcoeffs=scal(len(coeffs)),
                 options=base_opts)
        # field order mirrors step 446, handle last
        ordered = {k: d[k] for k in (
            "type", "category", "formula", "coeffnames",
            "independent", "dependent", "problem", "islinear",
            "numcoeffs", "options")}
        ordered["handle"] = handle
        return struct_of(ordered)

    def b_fittype(it, args):
        if args and isinstance(args[0], FunctionHandle):
            return fittype_handle(it, args[0], list(args[1:]))
        if args and text_of(args[0]) is not None \
                and text_of(args[0]).strip().lower() \
                in SURF_INTERP:
            if len(args) > 1:
                # options may still be given; let the original
                # validate, then patch the variable names
                out = ORIG["fittype"](it, list(args))
            else:
                out = ORIG["fittype"](it, list(args))
            d = dict(fields(out))
            d["independent"] = cell_col(["x", "y"])
            d["dependent"] = cell_col(["z"])
            return struct_of(d)
        return ORIG["fittype"](it, list(args))

    # ---------- fitoptions (D3/D4/D5 support) ----------

    def split_interior_point(args):
        """Remove an 'Algorithm','Interior-Point' pair."""
        out = []
        found = False
        i = 0
        while i < len(args):
            if i + 1 < len(args) \
                    and (text_of(args[i]) or "").strip().lower() \
                    == "algorithm" \
                    and (text_of(args[i + 1]) or "").strip() \
                    .lower() in ("interior-point",
                                 "interiorpoint"):
                found = True
                i += 2
                continue
            out.append(args[i])
            i += 1
        return out, found

    def patch_algorithm(opts_struct, algorithm):
        d = dict(fields(opts_struct))
        if "Algorithm" not in d:
            err("fitoptions", "Algorithm فقط برای روش "
                "NonlinearLeastSquares است")
        d["Algorithm"] = algorithm
        return struct_of(d)

    def b_fitoptions(it, args):
        args = list(args)
        if args and is_special(args[0]) \
                and "options" in fields(args[0]):
            base = fields(args[0])["options"]
            rest, ip = split_interior_point(args[1:])
            out = ORIG["fitoptions"](it, [base] + rest) \
                if rest else base
            return patch_algorithm(out, "Interior-Point") \
                if ip else out
        rest, ip = split_interior_point(args)
        out = ORIG["fitoptions"](it, rest)
        return patch_algorithm(out, "Interior-Point") \
            if ip else out

    def b_setoptions(it, args):
        if args and is_special(args[0]):
            d = dict(fields(args[0]))
            base = d.get("options")
            if base is None or not is_options_struct(base):
                base = default_options_struct(
                    bool(np.asarray(d["islinear"]).ravel()[0]))
            rest = list(args[1:])
            if len(rest) == 1 and is_options_struct(rest[0]):
                given = rest[0]
                gd = fields(given)
                if text_of(gd.get("Algorithm", "")) \
                        == "Interior-Point":
                    stripped = dict(gd)
                    stripped["Algorithm"] = "Trust-Region"
                    out = ORIG["fitoptions"](
                        it, [base, struct_of(stripped)])
                    out = patch_algorithm(out, "Interior-Point")
                else:
                    out = ORIG["fitoptions"](it, [base, given])
            else:
                rest2, ip = split_interior_point(rest)
                out = ORIG["fitoptions"](it, [base] + rest2)
                if ip:
                    out = patch_algorithm(out, "Interior-Point")
            d["options"] = out
            return StructArray(list(args[0].fields), [[d]])
        # Interior-Point through setoptions on a plain fittype
        if len(args) >= 3:
            rest, ip = split_interior_point(list(args[1:]))
            if ip:
                if rest:
                    out = ORIG["setoptions"](
                        it, [args[0]] + rest)
                else:
                    out = args[0]
                d = dict(fields(out))
                if "options" in d:
                    d["options"] = patch_algorithm(
                        d["options"], "Interior-Point")
                    return StructArray(list(out.fields), [[d]])
                return out
        return ORIG["setoptions"](it, list(args))

    # ---------- options collection for intercepted fits ----------

    def collect_options(it, type_arg, rest, default_struct):
        """Merge fittype options, an options struct and
        name-values through the original fitoptions validator.
        Returns (options dict, options struct)."""
        current = default_struct
        if is_struct(type_arg) \
                and "options" in fields(type_arg) \
                and is_options_struct(fields(type_arg)["options"]):
            given = fields(type_arg)["options"]
            gd = fields(given)
            ip = text_of(gd.get("Algorithm", "")) \
                == "Interior-Point"
            if ip:
                stripped = dict(gd)
                stripped["Algorithm"] = "Trust-Region"
                given = struct_of(stripped)
            current = ORIG["fitoptions"](it, [current, given])
            if ip:
                current = patch_algorithm(current,
                                          "Interior-Point")
        rest = list(rest)
        if rest and is_options_struct(rest[0]):
            given = rest[0]
            rest = rest[1:]
            gd = fields(given)
            ip = text_of(gd.get("Algorithm", "")) \
                == "Interior-Point"
            if ip:
                stripped = dict(gd)
                stripped["Algorithm"] = "Trust-Region"
                given = struct_of(stripped)
            current = ORIG["fitoptions"](it, [current, given])
            if ip:
                current = patch_algorithm(current,
                                          "Interior-Point")
        if rest:
            pairs, ip = split_interior_point(rest)
            if pairs:
                current = ORIG["fitoptions"](
                    it, [current] + pairs)
            if ip:
                current = patch_algorithm(current,
                                          "Interior-Point")
        return dict(fields(current)), current

    def constraint_points_of(opts):
        cp = opts.get("ConstraintPoints")
        if isinstance(cp, np.ndarray) and cp.size:
            return cp
        return None

    def problem_values(name, opts, nprob):
        if nprob == 0:
            return np.empty(0)
        if "Problem" not in opts:
            err(name, "مدل پارامتر problem دارد؛ 'problem' را بده")
        raw = opts["Problem"]
        if isinstance(raw, CellArray):
            vals = [scalar_num(name, v, "problem")
                    for v in raw.flat_column_major()]
        else:
            vals = list(vec(name, raw, "problem"))
        if len(vals) != nprob:
            err(name, "problem به شمار پارامترهای problem است")
        return np.array(vals, dtype=float)

    def prepare_data(name, X, y, opts):
        """Weights / Exclude / finite rows / Normalize, as in
        step 446.  Returns X, y, w, center, scale, normalize."""
        n0 = len(y)
        w = np.ones(n0)
        if isinstance(opts.get("Weights"), np.ndarray) \
                and opts["Weights"].size:
            w = vec(name, opts["Weights"], "Weights")
            if len(w) != n0:
                err(name, "Weights هم‌طول y است")
            if np.any(w < 0) or np.any(~np.isfinite(w)):
                err(name, "Weights نامنفی و متناهی است")
        keep = np.ones(n0, bool)
        excl = opts.get("Exclude")
        if isinstance(excl, np.ndarray) and excl.size:
            if excl.dtype == bool:
                if excl.size != n0:
                    err(name, "Exclude منطقی هم‌طول y است")
                keep &= ~excl.ravel()
            else:
                idx = vec(name, excl, "Exclude")
                if len(idx) == n0 and np.all(
                        np.isin(idx, [0.0, 1.0])):
                    keep &= idx == 0
                else:
                    if np.any(idx != np.round(idx)) \
                            or np.any(idx < 1) \
                            or np.any(idx > n0):
                        err(name, "Exclude شاخص صحیح میان 1 و "
                            "شمار داده یا ماسک منطقی است")
                    keep[idx.astype(int) - 1] = False
        keep &= np.isfinite(y) & np.all(np.isfinite(X), axis=1)
        X, y, w = X[keep], y[keep], w[keep]
        if len(y) == 0:
            err(name, "دادهٔ معتبر برای برازش نیست")
        normalize = opts.get("Normalize", "off")
        if normalize == "on":
            center = np.mean(X, axis=0)
            scale = np.std(X, axis=0, ddof=1) if len(y) > 1 \
                else np.ones(X.shape[1])
            scale = np.where(scale > 0, scale, 1.0)
        else:
            center = np.zeros(X.shape[1])
            scale = np.ones(X.shape[1])
        return X, y, w, center, scale, normalize

    def gof_fields(y, yhat, p):
        r = y - yhat
        sse = float(r @ r)
        sst = float(np.sum((y - np.mean(y)) ** 2))
        n = len(y)
        dfe = n - p
        r2 = 1 - sse / sst if sst > 0 else float("nan")
        adj = 1 - (1 - r2) * (n - 1) / dfe \
            if dfe > 0 and np.isfinite(r2) else float("nan")
        rmse = math.sqrt(sse / dfe) if dfe > 0 else float("nan")
        return {"sse": scal(sse), "rsquare": scal(r2),
                "dfe": scal(dfe), "adjrsquare": scal(adj),
                "rmse": scal(rmse)}, r

    def numeric_jacobian(name, it, d, coef, prob, Xn):
        p = len(coef)
        J = np.empty((Xn.shape[0], p))
        for k in range(p):
            h = 1e-6 * max(1.0, abs(coef[k]))
            cp = coef.copy()
            cm = coef.copy()
            cp[k] += h
            cm[k] -= h
            J[:, k] = (model_eval(name, it, d, cp, prob, Xn)
                       - model_eval(name, it, d, cm, prob, Xn)) \
                / (2 * h)
        return J

    def bounds_of(name, opts, p, default_lo=None):
        lo = np.full(p, -np.inf) if default_lo is None \
            else np.array(default_lo, dtype=float)
        hi = np.full(p, np.inf)
        if isinstance(opts.get("Lower"), np.ndarray) \
                and opts["Lower"].size:
            lo = vec(name, opts["Lower"], "Lower")
            if len(lo) != p:
                err(name, "Lower به شمار ضرایب است")
        if isinstance(opts.get("Upper"), np.ndarray) \
                and opts["Upper"].size:
            hi = vec(name, opts["Upper"], "Upper")
            if len(hi) != p:
                err(name, "Upper به شمار ضرایب است")
        if np.any(lo > hi):
            err(name, "Lower از Upper بزرگ‌تر نیست")
        return lo, hi

    # ---------- constrained / handle fitting core ----------

    def solve_coefficients(name, it, d, Xn, y, w, opts, prob,
                           coef0, constraint=None):
        """Least squares for the parametric model in d, with
        optional equality constraint points (Xn_c, y_c) in
        normalized coordinates.  Returns (coef, iterations,
        func_count)."""
        p = len(coef0)
        islinear = bool(np.asarray(d["islinear"]).ravel()[0]) \
            if "islinear" in d else False
        lo, hi = bounds_of(name, opts, p)
        robust = opts.get("Robust", "Off")
        tolcon = 1e-6
        if isinstance(opts.get("TolCon"), np.ndarray) \
                and opts["TolCon"].size:
            tolcon = float(opts["TolCon"].ravel()[0])
        rw = np.ones_like(y)
        coef = np.array(coef0, dtype=float)
        iterations = func_count = 1
        for _outer in range(30 if robust != "Off" else 1):
            sw = np.sqrt(w * rw)
            if islinear:
                offset = model_eval(name, it, d, np.zeros(p),
                                    prob, Xn)
                cols = []
                for k in range(p):
                    e = np.zeros(p)
                    e[k] = 1.0
                    cols.append(model_eval(name, it, d, e, prob,
                                           Xn) - offset)
                A = np.column_stack(cols)
                target = y - offset
                if constraint is None:
                    if not np.any(np.isfinite(lo)) \
                            and not np.any(np.isfinite(hi)):
                        coef, *_ = np.linalg.lstsq(
                            A * sw[:, None], target * sw,
                            rcond=None)
                    else:
                        coef = _opt.lsq_linear(
                            A * sw[:, None], target * sw,
                            bounds=(lo, hi)).x
                else:
                    Xc, yc = constraint
                    off_c = model_eval(name, it, d, np.zeros(p),
                                       prob, Xc)
                    cols_c = []
                    for k in range(p):
                        e = np.zeros(p)
                        e[k] = 1.0
                        cols_c.append(model_eval(
                            name, it, d, e, prob, Xc) - off_c)
                    Ac = np.column_stack(cols_c)
                    rhs_c = yc - off_c
                    if not np.any(np.isfinite(lo)) \
                            and not np.any(np.isfinite(hi)):
                        # KKT system for equality-constrained LSQ
                        Aw = A * sw[:, None]
                        kkt = np.block([
                            [Aw.T @ Aw, Ac.T],
                            [Ac, np.zeros((len(yc), len(yc)))]])
                        rhs = np.r_[Aw.T @ (target * sw), rhs_c]
                        try:
                            sol = np.linalg.solve(kkt, rhs)
                        except np.linalg.LinAlgError:
                            sol, *_ = np.linalg.lstsq(
                                kkt, rhs, rcond=None)
                        coef = sol[:p]
                    else:
                        coef = _slsqp(name, it, d, Xn, y, sw, prob,
                                      coef, lo, hi, constraint)
            else:
                if constraint is None:
                    starts = [coef]
                    if isinstance(opts.get("StartPoint"),
                                  np.ndarray) \
                            and opts["StartPoint"].size:
                        sp = vec(name, opts["StartPoint"],
                                 "StartPoint")
                        if len(sp) != p:
                            err(name, "StartPoint به شمار "
                                "ضرایب است")
                        starts = [sp]
                    else:
                        # deterministic multi-start incl. sign flips:
                        # all-positive starts strand exp-decay custom
                        # models (a*exp(b*x)+c, b<0) in a huge-coef
                        # linear-approx valley (step 1318 vertical)
                        alt = np.where(np.arange(p) % 2, -1.0, 1.0)
                        starts = [coef, np.ones(p),
                                  np.full(p, 0.5), np.full(p, 2.0),
                                  alt, -alt, np.full(p, -0.5),
                                  np.full(p, 0.1)]
                    best = None
                    for s0 in starts:
                        s0 = np.clip(
                            s0,
                            np.where(np.isfinite(lo), lo + 1e-12,
                                     -np.inf),
                            np.where(np.isfinite(hi), hi - 1e-12,
                                     np.inf))
                        s0 = np.where(np.isfinite(s0), s0, 0.0)

                        def resid(c, sw=sw):
                            r = (model_eval(name, it, d, c, prob,
                                            Xn) - y) * sw
                            return np.where(np.isfinite(r), r,
                                            1e100)
                        try:
                            res = _opt.least_squares(
                                resid, s0, bounds=(lo, hi),
                                xtol=1e-14, ftol=1e-14,
                                gtol=1e-14, x_scale="jac")
                        except Exception:
                            continue
                        cost = float(np.sum(res.fun ** 2))
                        if best is None or cost < best[0]:
                            best = (cost, res)
                    if best is None:
                        err(name, "برازش غیرخطی همگرا نشد")
                    coef = best[1].x
                    iterations = int(getattr(best[1], "njev", 0)
                                     or 1)
                    func_count = int(best[1].nfev)
                else:
                    coef = _slsqp(name, it, d, Xn, y, sw, prob,
                                  coef, lo, hi, constraint)
            if robust == "Off":
                break
            new_rw = robust_weights(
                y - model_eval(name, it, d, coef, prob, Xn),
                robust)
            if np.max(np.abs(new_rw - rw)) < 1e-10:
                rw = new_rw
                break
            rw = new_rw
        if constraint is not None:
            Xc, yc = constraint
            viol = np.max(np.abs(
                model_eval(name, it, d, coef, prob, Xc) - yc)) \
                if len(yc) else 0.0
            if viol > max(tolcon, 1e-9):
                err(name, "نقطه‌های قید با TolCon برآورده نشد؛ "
                    f"نقض قید {viol:.3g} است")
        return coef, iterations, func_count

    def _slsqp(name, it, d, Xn, y, sw, prob, coef0, lo, hi,
               constraint):
        Xc, yc = constraint
        p = len(coef0)

        def objective(c):
            r = (model_eval(name, it, d, c, prob, Xn) - y) * sw
            r = np.where(np.isfinite(r), r, 1e50)
            return float(r @ r)

        def gradient(c):
            J = numeric_jacobian(name, it, d, c, prob, Xn)
            r = (model_eval(name, it, d, c, prob, Xn) - y) * sw
            return 2 * (J * sw[:, None]).T @ r

        def con_fun(c):
            return model_eval(name, it, d, c, prob, Xc) - yc

        def con_jac(c):
            return numeric_jacobian(name, it, d, c, prob, Xc)

        bounds = [(None if not np.isfinite(lo[k]) else lo[k],
                   None if not np.isfinite(hi[k]) else hi[k])
                  for k in range(p)]
        start = np.clip(
            coef0,
            np.where(np.isfinite(lo), lo, -np.inf),
            np.where(np.isfinite(hi), hi, np.inf))
        start = np.where(np.isfinite(start), start, 0.0)
        res = _opt.minimize(
            objective, start, jac=gradient, bounds=bounds,
            constraints=[{"type": "eq", "fun": con_fun,
                          "jac": con_jac}],
            method="SLSQP",
            options={"maxiter": 1000, "ftol": 1e-15})
        return np.asarray(res.x, dtype=float)

    def validate_constraint(name, cp, nd, p, model_type):
        if model_type in NONPARAM:
            err(name, "ConstraintPoints برای برازش ناپارامتریک "
                "(درون‌یاب و اسپلاین هموار و lowess) نیست")
        a = num(name, cp, "ConstraintPoints")
        if a.ndim != 2 or a.shape[1] != nd + 1:
            err(name, f"ConstraintPoints ماتریس n-by-{nd + 1} "
                "است؛ هر سطر یک نقطهٔ قید")
        if a.shape[0] > p:
            err(name, "شمار نقطه‌های قید از شمار ضرایب "
                f"({p}) بیشتر نیست")
        if not np.all(np.isfinite(a)):
            err(name, "ConstraintPoints متناهی است")
        return a[:, :nd], a[:, nd]

    def build_fit_struct(it, d, coef, prob, X, y, w, center,
                         scale, normalize, opts_struct, name):
        Xn = (X - center) / scale
        yhat = model_eval(name, it, d, coef, prob, Xn)
        if np.any(~np.isfinite(yhat)):
            err(name, "مدل در داده مقدار متناهی نمی‌دهد")
        p = len(coef)
        gof, residuals = gof_fields(y, yhat, p)
        J = numeric_jacobian(name, it, d, coef, prob, Xn)
        fit_d = {
            "type": d["type"], "category": d["category"],
            "formula": d["formula"],
            "coeffnames": d["coeffnames"],
            "coefficients": row(coef),
            "independent": d["independent"],
            "dependent": d["dependent"],
            "problem": d["problem"],
            "probvalues": row(prob),
            "islinear": d["islinear"],
            "numcoeffs": scal(p),
            "normalize": normalize,
            "center": row(center), "scale": row(scale),
            "xdata": X, "ydata": colv(y), "weights": colv(w),
            "residuals": colv(residuals), "jacobian": J,
            "sse": gof["sse"], "rsquare": gof["rsquare"],
            "dfe": gof["dfe"],
            "adjrsquare": gof["adjrsquare"],
            "rmse": gof["rmse"],
            "breaks": empty(), "values": empty(),
            "smoothingparam": empty(), "span": empty(),
            "options": opts_struct,
        }
        if "handle" in d:
            fit_d["handle"] = d["handle"]
        return fit_d, gof, residuals, J

    def output_struct(y, p, residuals, J, algorithm,
                      iterations=1, func_count=1, exitflag=1):
        return struct_of({
            "numobs": scal(len(y)), "numparam": scal(p),
            "residuals": colv(residuals), "Jacobian": J,
            "exitflag": scal(exitflag),
            "algorithm": algorithm,
            "iterations": scal(iterations),
            "funcCount": scal(func_count), "message": ""})

    def fit_handle_model(it, X, y, ft, rest):
        name = "fit"
        d = fields(ft)
        islinear = bool(np.asarray(d["islinear"]).ravel()[0])
        opts, opts_struct = collect_options(
            it, ft, rest, default_options_struct(islinear))
        nd = len(indep_names(d))
        if X.shape[1] != nd:
            err(name, f"مدل {nd} متغیر مستقل دارد و x باید "
                f"{nd} ستون داشته باشد")
        prob = problem_values(
            name, opts, len(cell_texts(d["problem"]) or []))
        Xk, yk, w, center, scale, normalize = prepare_data(
            name, X, y, opts)
        Xn = (Xk - center) / scale
        p = len(cell_texts(d["coeffnames"]) or [])
        constraint = None
        cp = constraint_points_of(opts)
        if cp is not None:
            Xc, yc = validate_constraint(
                name, cp, nd, p, text_of(d["type"]))
            constraint = ((Xc - center) / scale, yc)
            if not islinear and "Algorithm" in opts:
                opts["Algorithm"] = "Interior-Point"
                opts_struct = patch_algorithm(
                    opts_struct, "Interior-Point")
        coef0 = np.ones(p)
        if isinstance(opts.get("StartPoint"), np.ndarray) \
                and opts["StartPoint"].size:
            coef0 = vec(name, opts["StartPoint"], "StartPoint")
            if len(coef0) != p:
                err(name, "StartPoint به شمار ضرایب است")
        coef, iterations, func_count = solve_coefficients(
            name, it, d, Xn, yk, w, opts, prob, coef0,
            constraint)
        fit_d, gof, residuals, J = build_fit_struct(
            it, d, coef, prob, Xk, yk, w, center, scale,
            normalize, opts_struct, name)
        algorithm = "QR factorization and solve" if islinear \
            else opts.get("Algorithm", "Trust-Region")
        return multi_out(it, [
            struct_of(fit_d), struct_of(gof),
            output_struct(yk, p, residuals, J, algorithm,
                          iterations, func_count)])

    def fit_constrained_template(it, args, X, y, type_arg, rest):
        """ConstraintPoints on a library / custom-expression
        model: start from the step-446 unconstrained fit, then
        re-solve with the equality constraints."""
        name = "fit"
        # default options struct for merging
        if is_struct(type_arg):
            base = fields(type_arg).get("options")
            if base is None or not is_options_struct(base):
                base = ORIG["fitoptions"](it, [type_arg])
        else:
            base = ORIG["fitoptions"](it, [type_arg])
        opts, opts_struct = collect_options(
            it, type_arg, rest, base)
        cp = constraint_points_of(opts)
        # unconstrained template through the original fit, with
        # ConstraintPoints and Interior-Point stripped
        stripped_rest = []
        rest_list = list(rest)
        if rest_list and is_options_struct(rest_list[0]):
            gd = dict(fields(rest_list[0]))
            gd.pop("ConstraintPoints", None)
            if text_of(gd.get("Algorithm", "")) \
                    == "Interior-Point":
                gd["Algorithm"] = "Trust-Region"
            stripped_rest.append(struct_of(gd))
            rest_list = rest_list[1:]
        i = 0
        while i < len(rest_list):
            key = (text_of(rest_list[i]) or "").strip().lower()
            if key in ("constraintpoints",) \
                    and i + 1 < len(rest_list):
                i += 2
                continue
            if key == "algorithm" and i + 1 < len(rest_list) \
                    and (text_of(rest_list[i + 1]) or "") \
                    .strip().lower() in ("interior-point",
                                         "interiorpoint"):
                stripped_rest += [rest_list[i], "Trust-Region"]
                i += 2
                continue
            stripped_rest.append(rest_list[i])
            i += 1
        # rebuild the original argument list with stripped rest
        type_index = len(args) - len(rest)
        template_args = list(args[:type_index]) + stripped_rest
        # a fittype carrying ConstraintPoints in its options
        if is_struct(type_arg) \
                and "options" in fields(type_arg) \
                and is_options_struct(fields(type_arg)["options"]):
            gd = dict(fields(fields(type_arg)["options"]))
            if isinstance(gd.get("ConstraintPoints"),
                          np.ndarray) \
                    and gd["ConstraintPoints"].size:
                gd.pop("ConstraintPoints", None)
                if text_of(gd.get("Algorithm", "")) \
                        == "Interior-Point":
                    gd["Algorithm"] = "Trust-Region"
                td = dict(fields(type_arg))
                td["options"] = struct_of(gd)
                template_args[type_index - 1] = struct_of(td)
        template = ORIG["fit"](it, template_args)
        # multi_out with one requested output returns the fit
        # alone; ask through a fresh call shape instead
        if not isinstance(template, tuple):
            template = (template, None, None)
        fit_obj = template[0]
        d = dict(fields(fit_obj))
        model_type = text_of(d["type"])
        nd = len(indep_names(d))
        p = len(cell_texts(d["coeffnames"]) or [])
        Xc, yc = validate_constraint(name, cp, nd, p, model_type)
        center = np.asarray(d["center"], dtype=float).ravel()
        scale = np.asarray(d["scale"], dtype=float).ravel()
        Xk = np.asarray(d["xdata"], dtype=float)
        yk = np.asarray(d["ydata"], dtype=float).ravel()
        w = np.asarray(d["weights"], dtype=float).ravel()
        Xn = (Xk - center) / scale
        prob = np.asarray(d["probvalues"], dtype=float).ravel()
        coef0 = np.asarray(d["coefficients"],
                           dtype=float).ravel()
        islinear = bool(np.asarray(d["islinear"]).ravel()[0])
        if not islinear and "Algorithm" in opts:
            opts["Algorithm"] = "Interior-Point"
            opts_struct = patch_algorithm(opts_struct,
                                          "Interior-Point")
        coef, iterations, func_count = solve_coefficients(
            name, it, d, Xn, yk, w, opts, prob, coef0,
            ((Xc - center) / scale, yc))
        fit_d, gof, residuals, J = build_fit_struct(
            it, d, coef, prob, Xk, yk, w, center, scale,
            d["normalize"], opts_struct, name)
        algorithm = "QR factorization and solve" if islinear \
            else "Interior-Point"
        return multi_out(it, [
            struct_of(fit_d), struct_of(gof),
            output_struct(yk, p, residuals, J, algorithm,
                          iterations, func_count)])

    def fit_surface_interp(it, X, y, model, rest):
        name = "fit"
        if X.shape[1] != 2:
            err(name, f"مدل '{model}' سطحی است و "
                "fit([x y],z,...) می‌خواهد")
        base = ORIG["fitoptions"](it, ["linearinterp"])
        opts, opts_struct = collect_options(
            it, model, rest, base)
        if constraint_points_of(opts) is not None:
            err(name, "ConstraintPoints برای برازش ناپارامتریک "
                "(درون‌یاب) نیست")
        Xk, yk, w, center, scale, normalize = prepare_data(
            name, X, y, opts)
        pts = (Xk - center) / scale
        uniq = np.unique(pts, axis=0)
        if len(uniq) < 3:
            err(name, f"مدل '{model}' دست‌کم سه نقطهٔ متمایز "
                "می‌خواهد")
        # collinearity check through the Delaunay hull area
        from scipy.spatial import ConvexHull, QhullError
        try:
            hull = ConvexHull(uniq)
        except QhullError:
            err(name, f"مدل '{model}' نقطه‌های هم‌خط نمی‌گیرد")
        if hull.volume <= 0:
            err(name, f"مدل '{model}' نقطه‌های هم‌خط نمی‌گیرد")
        d = {
            "type": model, "category": "interpolant",
            "formula": "", "coeffnames": cell_col([]),
            "coefficients": empty(),
            "independent": cell_col(["x", "y"]),
            "dependent": cell_col(["z"]),
            "problem": cell_col([]), "probvalues": empty(),
            "islinear": np.array([[False]]),
            "numcoeffs": scal(0), "normalize": normalize,
            "center": row(center), "scale": row(scale),
            "xdata": Xk, "ydata": colv(yk), "weights": colv(w),
            "residuals": colv(np.zeros(len(yk))),
            "jacobian": empty(),
            "breaks": empty(), "values": empty(),
            "smoothingparam": empty(), "span": empty(),
            "options": opts_struct,
        }
        yhat = eval_nonparam(name, d, pts)
        gof, residuals = gof_fields(yk, yhat, 0)
        d["residuals"] = colv(residuals)
        d.update(sse=gof["sse"], rsquare=gof["rsquare"],
                 dfe=gof["dfe"],
                 adjrsquare=gof["adjrsquare"],
                 rmse=gof["rmse"])
        # field order mirrors step 446
        ordered = {k: d[k] for k in (
            "type", "category", "formula", "coeffnames",
            "coefficients", "independent", "dependent",
            "problem", "probvalues", "islinear", "numcoeffs",
            "normalize", "center", "scale", "xdata", "ydata",
            "weights", "residuals", "jacobian", "sse",
            "rsquare", "dfe", "adjrsquare", "rmse", "breaks",
            "values", "smoothingparam", "span", "options")}
        return multi_out(it, [
            struct_of(ordered), struct_of(gof),
            output_struct(yk, 0, residuals, empty(),
                          "Interpolant")])

    # ---------- fit dispatch ----------

    def parse_fit_call(args):
        """(X, y, type_arg, rest) or None to delegate."""
        if len(args) < 3:
            return None
        # surface xyz form: fit(x,y,z,fitType,...)
        if len(args) >= 4 and not is_struct(args[2]) \
                and not isinstance(args[2], FunctionHandle):
            t = text_of(args[3])
            is_surf_type = (
                t is not None and t.strip().lower()
                in SURF_INTERP) or isinstance(
                    args[3], FunctionHandle) or (
                    is_fitlike(args[3])
                    and is_surface(fields(args[3])))
            if is_surf_type:
                try:
                    xa = vec("fit", args[0], "x")
                    ya = vec("fit", args[1], "y")
                    z = vec("fit", args[2], "z")
                except EvalError:
                    return None
                if not (len(xa) == len(ya) == len(z)):
                    return None
                return (np.column_stack([xa, ya]), z,
                        args[3], list(args[4:]))
        try:
            y = vec("fit", args[1], "y")
            xa = num("fit", args[0], "x")
        except EvalError:
            return None
        if xa.ndim == 2 and xa.shape[0] == len(y) \
                and xa.shape[1] >= 1 and not (
                    xa.shape[1] == 1 and len(y) == 1
                    and False):
            X = xa.astype(float)
            if X.shape[1] == 1:
                pass
            elif X.shape[0] == 1 and len(y) != 1:
                return None
        elif min(xa.shape) == 1 and xa.size == len(y):
            X = xa.ravel().reshape(-1, 1).astype(float)
        else:
            return None
        # a row-vector x with column y is the curve form in
        # step 446 only when sizes match as vectors
        if X.shape[1] > 2 and not is_fitlike(args[2]):
            # could be a row x; step 446 decides
            if xa.size == len(y):
                X = xa.ravel().reshape(-1, 1).astype(float)
        return X, y, args[2], list(args[3:])

    def options_have_constraint(type_arg, rest):
        if is_struct(type_arg) \
                and "options" in fields(type_arg) \
                and is_options_struct(fields(type_arg)["options"]):
            cp = fields(fields(type_arg)["options"]).get(
                "ConstraintPoints")
            if isinstance(cp, np.ndarray) and cp.size:
                return True
        rest = list(rest)
        if rest and is_options_struct(rest[0]):
            cp = fields(rest[0]).get("ConstraintPoints")
            if isinstance(cp, np.ndarray) and cp.size:
                return True
            rest = rest[1:]
        for i in range(0, len(rest) - 1, 2):
            if (text_of(rest[i]) or "").strip().lower() \
                    == "constraintpoints":
                v = rest[i + 1]
                if isinstance(v, np.ndarray) and v.size:
                    return True
        return False

    def options_have_interior_point(type_arg, rest):
        def alg_of(v):
            if is_options_struct(v):
                return text_of(fields(v).get("Algorithm", ""))
            return None
        if is_struct(type_arg) \
                and "options" in fields(type_arg):
            if alg_of(fields(type_arg)["options"]) \
                    == "Interior-Point":
                return True
        rest = list(rest)
        if rest and alg_of(rest[0]) == "Interior-Point":
            return True
        for i in range(0, len(rest) - 1, 2):
            if (text_of(rest[i]) or "").strip().lower() \
                    == "algorithm" \
                    and (text_of(rest[i + 1]) or "").strip() \
                    .lower() in ("interior-point",
                                 "interiorpoint"):
                return True
        return False

    def b_fit(it, args):
        args = list(args)
        parsed = parse_fit_call(args)
        if parsed is None:
            return ORIG["fit"](it, args)
        X, y, type_arg, rest = parsed
        # anonymous function directly as fitType (documented)
        if isinstance(type_arg, FunctionHandle):
            ft = fittype_handle(it, type_arg, [])
            return fit_handle_model(it, X, y, ft, rest)
        model_type = None
        if text_of(type_arg) is not None:
            model_type = text_of(type_arg).strip().lower()
        elif is_fitlike(type_arg):
            model_type = text_of(fields(type_arg)["type"])
        if model_type in SURF_INTERP:
            if X.shape[1] != 2:
                err("fit", f"مدل '{model_type}' سطحی است و "
                    "fit([x y],z,...) می‌خواهد")
            return fit_surface_interp(it, X, y, model_type, rest)
        if is_fitlike(type_arg) and "handle" in fields(type_arg):
            return fit_handle_model(it, X, y, type_arg, rest)
        if options_have_constraint(type_arg, rest):
            if model_type in NONPARAM:
                err("fit", "ConstraintPoints برای برازش "
                    "ناپارامتریک (درون‌یاب و اسپلاین هموار و "
                    "lowess) نیست")
            return fit_constrained_template(
                it, args, X, y, type_arg, rest)
        if options_have_interior_point(type_arg, rest):
            # Interior-Point without constraint points: solve
            # with the original engine, report the algorithm
            stripped = []
            rest_list = list(rest)
            if rest_list and is_options_struct(rest_list[0]):
                gd = dict(fields(rest_list[0]))
                if text_of(gd.get("Algorithm", "")) \
                        == "Interior-Point":
                    gd["Algorithm"] = "Trust-Region"
                stripped.append(struct_of(gd))
                rest_list = rest_list[1:]
            i = 0
            while i < len(rest_list):
                if (text_of(rest_list[i]) or "").strip().lower() \
                        == "algorithm" \
                        and i + 1 < len(rest_list) \
                        and (text_of(rest_list[i + 1]) or "") \
                        .strip().lower() in ("interior-point",
                                             "interiorpoint"):
                    stripped += [rest_list[i], "Trust-Region"]
                    i += 2
                    continue
                stripped.append(rest_list[i])
                i += 1
            type_index = len(args) - len(rest)
            out = ORIG["fit"](
                it, list(args[:type_index]) + stripped)
            single = not isinstance(out, tuple)
            parts = [out] if single else list(out)
            d = dict(fields(parts[0]))
            if "options" in d and is_options_struct(d["options"]):
                d["options"] = patch_algorithm(
                    d["options"], "Interior-Point")
                parts[0] = StructArray(
                    list(parts[0].fields), [[d]])
            if len(parts) >= 3 and is_struct(parts[2]):
                od = dict(fields(parts[2]))
                od["algorithm"] = "Interior-Point"
                parts[2] = StructArray(
                    list(parts[2].fields), [[od]])
            return parts[0] if single else multi_out(it, parts)
        return ORIG["fit"](it, args)

    # ---------- feval / accessors (D1) ----------

    def b_feval(it, args):
        if args and is_fitlike(args[0]):
            return evaluate_object("feval", it, args[0],
                                   list(args[1:]))
        return ORIG["feval"](it, list(args))

    def make_accessor(field):
        def fn(it, args):
            if len(args) == 1 and is_fitlike(args[0]):
                d = fields(args[0])
                if field == "coeffnames":
                    return cell_col(
                        cell_texts(d["coeffnames"]) or [])
                if field == "probnames":
                    return cell_col(
                        cell_texts(d["problem"]) or [])
                if field == "indepnames":
                    return cell_col(indep_names(d))
                if field == "dependnames":
                    return cell_col(
                        cell_texts(d["dependent"]) or [])
                if field == "argnames":
                    return cell_col(
                        (cell_texts(d["coeffnames"]) or [])
                        + (cell_texts(d["problem"]) or [])
                        + indep_names(d))
                if field == "formula":
                    return d["formula"]
                if field == "category":
                    return d["category"]
                if field == "numcoeffs":
                    return scal(len(
                        cell_texts(d["coeffnames"]) or []))
                if field == "islinear":
                    return np.asarray(d["islinear"])
            return ORIG[field](it, list(args))
        return fn

    def b_numargs(it, args):
        if len(args) != 1 or not is_fitlike(args[0]):
            err("numargs", "numargs(cfit یا sfit یا fittype) "
                "می‌خواهد")
        d = fields(args[0])
        return scal(len(cell_texts(d["coeffnames"]) or [])
                    + len(cell_texts(d["problem"]) or [])
                    + len(indep_names(d)))

    # ---------- constructors (D6) ----------

    def make_constructor(surface_want, ctor_name):
        def fn(it, args):
            if not args or not is_fitlike(args[0]):
                err(ctor_name, f"{ctor_name}(fittype,coeff1,...) "
                    "می‌خواهد")
            ft = args[0]
            d = fields(ft)
            model_type = text_of(d["type"])
            if model_type in NONPARAM:
                err(ctor_name, f"مدل ناپارامتریک '{model_type}' "
                    "با سازندهٔ دستی ساخته نمی‌شود؛ داده "
                    "می‌خواهد و fit به کار می‌رود")
            if is_surface(d) != surface_want:
                err(ctor_name, "مدل سطحی sfit و مدل منحنی "
                    "cfit می‌خواهد")
            ncoef = len(cell_texts(d["coeffnames"]) or [])
            nprob = len(cell_texts(d["problem"]) or [])
            values = list(args[1:])
            # trailing name-value statistics, as in the
            # internal constructor call of fit itself
            stats = {}
            while len(values) >= 2 \
                    and text_of(values[-2]) is not None \
                    and text_of(values[-2]).strip().lower() in (
                        "sse", "dfe", "rsquare", "adjrsquare",
                        "rmse"):
                stats[text_of(values[-2]).strip().lower()] = \
                    scalar_num(ctor_name, values[-1], "آمار")
                values = values[:-2]
            if len(values) != ncoef + nprob:
                err(ctor_name, f"{ncoef} مقدار ضریب و {nprob} "
                    f"مقدار problem می‌خواهد، {len(values)} "
                    "داده شد")
            coef = [scalar_num(ctor_name, v, "ضریب")
                    for v in values[:ncoef]]
            prob = [scalar_num(ctor_name, v, "problem")
                    for v in values[ncoef:]]
            nd = len(indep_names(d))
            nan = float("nan")
            fit_d = {
                "type": d["type"], "category": d["category"],
                "formula": d["formula"],
                "coeffnames": d["coeffnames"],
                "coefficients": row(coef),
                "independent": d["independent"],
                "dependent": d["dependent"],
                "problem": d["problem"],
                "probvalues": row(prob),
                "islinear": d["islinear"],
                "numcoeffs": scal(ncoef),
                "normalize": "off",
                "center": row(np.zeros(nd)),
                "scale": row(np.ones(nd)),
                "xdata": empty(), "ydata": empty(),
                "weights": empty(), "residuals": empty(),
                "jacobian": empty(),
                "sse": scal(stats.get("sse", nan)),
                "rsquare": scal(stats.get("rsquare", nan)),
                "dfe": scal(stats.get("dfe", nan)),
                "adjrsquare": scal(stats.get("adjrsquare",
                                             nan)),
                "rmse": scal(stats.get("rmse", nan)),
                "breaks": empty(), "values": empty(),
                "smoothingparam": empty(), "span": empty(),
                "options": d["options"] if "options" in d
                else default_options_struct(
                    bool(np.asarray(d["islinear"]).ravel()[0])),
            }
            if "handle" in d:
                fit_d["handle"] = d["handle"]
            return struct_of(fit_d)
        return fn

    # ---------- post-processing for special objects ----------

    def cov_unit(name, d):
        J = np.asarray(d["jacobian"], dtype=float)
        if J.size == 0:
            err(name, "برای مدل ناپارامتریک بازهٔ اطمینان نیست")
        dfe = float(np.asarray(d["dfe"]).ravel()[0])
        sse = float(np.asarray(d["sse"]).ravel()[0])
        mse = sse / dfe if dfe > 0 else float("nan")
        return np.linalg.pinv(J.T @ J), mse, dfe

    def b_confint(it, args):
        if not (args and is_special(args[0])):
            return ORIG["confint"](it, list(args))
        name = "confint"
        if not 1 <= len(args) <= 2 or not is_fitted(args[0]):
            err(name, "confint(fitobject,level) می‌خواهد")
        d = fields(args[0])
        if text_of(d["type"]) in NONPARAM:
            err(name, "برای مدل ناپارامتریک confint نیست")
        level = scalar_num(name, args[1], "level") \
            if len(args) == 2 else 0.95
        if not 0 < level < 1:
            err(name, "level میان 0 و 1 است")
        coef = np.asarray(d["coefficients"], dtype=float).ravel()
        cov, mse, dfe = cov_unit(name, d)
        if dfe <= 0 or not np.isfinite(mse):
            return np.full((len(coef), 2), np.nan)
        tcrit = _stats.t.ppf((1 + level) / 2, dfe)
        se = np.sqrt(np.maximum(np.diag(cov), 0) * mse)
        return np.column_stack([coef - tcrit * se,
                                coef + tcrit * se])

    def b_predint(it, args):
        if not (args and is_special(args[0])):
            return ORIG["predint"](it, list(args))
        name = "predint"
        if len(args) < 2 or not is_fitted(args[0]):
            err(name, "predint(fitobject,x,level,interval,"
                "simopt) می‌خواهد")
        d = fields(args[0])
        if text_of(d["type"]) in NONPARAM:
            err(name, "برای مدل ناپارامتریک predint نیست")
        # query: surface takes x,y or [x y]; decide by the
        # first rest token that is a level/interval/simopt
        rest_start = 2
        if is_surface(d) and len(args) > 2 \
                and text_of(args[2]) is None:
            a2 = num(name, args[2], "y")
            a1 = num(name, args[1], "x")
            if a1.shape == a2.shape and not (
                    a1.ndim == 2 and a1.shape[1] == 2
                    and a2.size == 1):
                rest_start = 3
        X, shape = parse_query(name, d, list(args[1:rest_start]))
        rest = list(args[rest_start:])
        level, interval, simopt = 0.95, "observation", "off"
        pos = []
        i = 0
        while i < len(rest):
            t = text_of(rest[i])
            if t is not None and t.strip().lower() in (
                    "level", "interval", "simopt"):
                if i + 1 >= len(rest):
                    err(name, "گزینه مقدار می‌خواهد")
                key = t.strip().lower()
                if key == "level":
                    level = scalar_num(name, rest[i + 1], "level")
                elif key == "interval":
                    interval = (text_of(rest[i + 1])
                                or "").strip().lower()
                else:
                    simopt = (text_of(rest[i + 1])
                              or "").strip().lower()
                i += 2
            else:
                pos.append(rest[i])
                i += 1
        if len(pos) >= 1:
            level = scalar_num(name, pos[0], "level")
        if len(pos) >= 2:
            interval = (text_of(pos[1]) or "").strip().lower()
        if len(pos) >= 3:
            simopt = (text_of(pos[2]) or "").strip().lower()
        if not 0 < level < 1:
            err(name, "level میان 0 و 1 است")
        if interval not in ("observation", "functional"):
            err(name, "interval برابر 'observation' یا "
                "'functional' است")
        if simopt not in ("on", "off"):
            err(name, "simopt برابر 'on' یا 'off' است")
        coef = np.asarray(d["coefficients"], dtype=float).ravel()
        prob = np.asarray(d["probvalues"], dtype=float).ravel()
        center = np.asarray(d["center"], dtype=float).ravel()
        scale = np.asarray(d["scale"], dtype=float).ravel()
        Xn = (X - center) / scale
        yhat = model_eval(name, it, d, coef, prob, Xn)
        G = numeric_jacobian(name, it, d, coef, prob, Xn)
        cov, mse, dfe = cov_unit(name, d)
        if dfe <= 0 or not np.isfinite(mse):
            return np.full((X.shape[0], 2), np.nan)
        var = mse * np.einsum("ij,jk,ik->i", G, cov, G)
        if interval == "observation":
            var = var + mse
        p = len(coef)
        if simopt == "on" and interval == "functional":
            crit = math.sqrt(p * _stats.f.ppf(level, p, dfe))
        elif simopt == "on":
            crit = _stats.t.ppf(
                1 - (1 - level) / (2 * max(X.shape[0], 1)), dfe)
        else:
            crit = _stats.t.ppf((1 + level) / 2, dfe)
        half = crit * np.sqrt(np.maximum(var, 0))
        return np.column_stack([yhat - half, yhat + half])

    def b_differentiate(it, args):
        if not (args and is_special(args[0])):
            return ORIG["differentiate"](it, list(args))
        name = "differentiate"
        if len(args) < 2 or not is_fitted(args[0]):
            err(name, "differentiate(fitobject,x) می‌خواهد")
        d = fields(args[0])
        X, shape = parse_query(name, d, list(args[1:]))
        if is_surface(d):
            outs = []
            for dim in range(2):
                h = 1e-6 * (1 + np.abs(X[:, dim]))
                Xp, Xm = X.copy(), X.copy()
                Xp[:, dim] += h
                Xm[:, dim] -= h
                outs.append(((eval_fit(name, it, args[0], Xp)
                              - eval_fit(name, it, args[0], Xm))
                             / (2 * h)).reshape(shape))
            return multi_out(it, outs)
        x = X[:, 0]

        def f_at(xx):
            return eval_fit(name, it, args[0],
                            xx.reshape(-1, 1))
        h = 1e-6 * (1 + np.abs(x))
        d1 = (f_at(x + h) - f_at(x - h)) / (2 * h)
        d2s = []
        for hh in (1e-3, 5e-4, 2.5e-4):
            h2 = hh * (1 + np.abs(x))
            d2s.append((f_at(x + h2) - 2 * f_at(x)
                        + f_at(x - h2)) / h2 ** 2)
        d2 = (64 * d2s[2] - 20 * d2s[1] + d2s[0]) / 45.0
        return multi_out(it, [d1.reshape(shape),
                              d2.reshape(shape)])

    def b_integrate(it, args):
        if not (args and is_special(args[0])):
            return ORIG["integrate"](it, list(args))
        name = "integrate"
        if len(args) != 3 or not is_fitted(args[0]):
            err(name, "integrate(fitobject,x,x0) می‌خواهد")
        d = fields(args[0])
        if is_surface(d):
            err(name, "integrate برای cfit است؛ برای sfit "
                "quad2d لازم است")
        a = num(name, args[1], "x")
        x = a.ravel()
        x0 = scalar_num(name, args[2], "x0")
        out = np.empty_like(x)
        for i, xv in enumerate(x):
            val, _ = _integrate.quad(
                lambda t: float(eval_fit(
                    name, it, args[0], np.array([[t]]))[0]),
                x0, xv, epsabs=1e-11, epsrel=1e-11, limit=200)
            out[i] = val
        return out.reshape(a.shape)

    # ---------- quad2d / plot dispatch (D6) ----------

    def b_quad2d(it, args):
        if not (args and is_fitted(args[0])
                and is_surface(fields(args[0]))):
            return ORIG["quad2d"](it, list(args))
        name = "quad2d"
        if len(args) < 5:
            err(name, "quad2d(sfit,a,b,c,d) می‌خواهد")
        obj = args[0]
        a = scalar_num(name, args[1], "a")
        b = scalar_num(name, args[2], "b")
        abstol, reltol = 1e-10, 1e-10
        rest = list(args[5:])
        if len(rest) % 2:
            err(name, "گزینه‌ها جفت نام-مقدارند")
        for i in range(0, len(rest), 2):
            key = (text_of(rest[i]) or "").strip().lower()
            if key == "abstol":
                abstol = scalar_num(name, rest[i + 1], "AbsTol")
            elif key == "reltol":
                reltol = scalar_num(name, rest[i + 1], "RelTol")
            elif key in ("maxfunevals", "failureplot",
                         "method"):
                continue
            else:
                err(name, f"گزینهٔ '{text_of(rest[i])}' "
                    "شناخته نیست")

        def bound(v, x):
            if isinstance(v, FunctionHandle):
                out = it.call_handle(v, [scal(x)], 1)
                return float(np.asarray(
                    as_array(out), dtype=float).ravel()[0])
            return scalar_num(name, v, "کران y")

        def compute(atol, rtol):
            def inner(x):
                lo = bound(args[3], x)
                hi = bound(args[4], x)
                val, _ = _integrate.quad(
                    lambda y: float(eval_fit(
                        name, it, obj,
                        np.array([[x, y]]))[0]),
                    lo, hi, epsabs=atol, epsrel=rtol,
                    limit=200)
                return val
            val, _ = _integrate.quad(
                inner, a, b, epsabs=atol, epsrel=rtol,
                limit=200)
            return val

        q = compute(abstol, reltol)
        try:
            q_loose = compute(abstol * 100, reltol * 100)
            errbnd = abs(q - q_loose)
        except Exception:
            errbnd = abs(q) * 1e-5
        return multi_out(it, [scal(q), scal(errbnd)])

    PTYPES = ("fit", "predfunc", "predobs", "residuals",
              "stresiduals", "deriv1", "deriv2", "integral")

    def b_plot(it, args):
        if not (args and is_fitted(args[0])):
            return ORIG["plot"](it, list(args))
        name = "plot"
        obj = args[0]
        d = fields(obj)
        ptype = "fit"
        level = 0.95
        specs = []
        data = []
        rest = list(args[1:])
        i = 0
        while i < len(rest):
            t = text_of(rest[i])
            if t is not None:
                s = t.strip().lower()
                if s in PTYPES:
                    ptype = s
                    if i + 1 < len(rest) \
                            and text_of(rest[i + 1]) is None \
                            and not isinstance(
                                rest[i + 1],
                                (StructArray, CellArray,
                                 FunctionHandle)):
                        try:
                            cand = num(name, rest[i + 1],
                                       "level")
                        except EvalError:
                            cand = None
                        if cand is not None and cand.size == 1 \
                                and 0 < cand.ravel()[0] < 1:
                            level = float(cand.ravel()[0])
                            i += 1
                elif s in ("style", "parent"):
                    if i + 1 >= len(rest):
                        err(name, f"'{t}' مقدار می‌خواهد")
                    i += 1  # house text plot has one style
                else:
                    specs.append(t)
            else:
                data.append(rest[i])
            i += 1
        if is_surface(d):
            if data:
                if len(data) == 2:
                    pts = num(name, data[0], "[x y]")
                    if pts.ndim != 2 or pts.shape[1] != 2:
                        err(name, "plot(sfit,[x y],z) می‌خواهد")
                    xr = (pts[:, 0].min(), pts[:, 0].max())
                    yr = (pts[:, 1].min(), pts[:, 1].max())
                else:
                    err(name, "plot(sfit,[x y],z) می‌خواهد")
            else:
                xdata = np.asarray(d["xdata"], dtype=float)
                if xdata.size:
                    xr = (xdata[:, 0].min(), xdata[:, 0].max())
                    yr = (xdata[:, 1].min(), xdata[:, 1].max())
                else:
                    xr = yr = (-1.0, 1.0)
            xg = np.linspace(xr[0], xr[1], 21)
            yg = np.linspace(yr[0], yr[1], 21)
            gx, gy = np.meshgrid(xg, yg)
            z = eval_fit(name, it, obj, np.column_stack(
                [gx.ravel(), gy.ravel()])).reshape(gx.shape)
            # no surf/plot3 in the house: draw surface slices
            ORIG["plot"](it, [colv(xg), z.T])
            return None
        # curve
        xdata = np.asarray(d["xdata"], dtype=float)
        if len(data) >= 2:
            x = vec(name, data[0], "x")
            y = vec(name, data[1], "y")
            if len(x) != len(y):
                err(name, "x و y هم‌طول‌اند")
        elif len(data) == 0:
            if xdata.size:
                x = xdata.ravel()
                y = np.asarray(d["ydata"], dtype=float).ravel()
            else:
                x = np.linspace(-1, 1, 50)
                y = eval_fit(name, it, obj,
                             x.reshape(-1, 1))
        else:
            err(name, "plot(cfit,x,y) می‌خواهد")
        outliers = None
        if len(data) >= 3:
            raw = data[2]
            a = raw if isinstance(raw, np.ndarray) \
                else np.asarray(as_array(raw))
            if a.dtype == bool:
                outliers = a.ravel()
            else:
                idx = vec(name, raw, "outliers")
                outliers = np.zeros(len(x), bool)
                outliers[idx.astype(int) - 1] = True
        xg = np.linspace(x.min(), x.max(), 100) \
            if x.max() > x.min() else x
        yg = eval_fit(name, it, obj, xg.reshape(-1, 1))
        fit_spec = specs[0] if specs else None
        data_spec = specs[1] if len(specs) > 1 else None
        series = []
        if ptype == "fit":
            series += [colv(xg), colv(yg)]
            if fit_spec:
                series.append(fit_spec)
            series += [colv(x), colv(y)]
            if data_spec:
                series.append(data_spec)
        elif ptype in ("residuals", "stresiduals"):
            r = y - eval_fit(name, it, obj, x.reshape(-1, 1))
            if ptype == "stresiduals":
                s = float(np.std(r)) or 1.0
                r = r / s
            series += [colv(x), colv(r)]
            if fit_spec:
                series.append(fit_spec)
        elif ptype in ("deriv1", "deriv2"):
            h = 1e-6 * (1 + np.abs(xg))
            fp = eval_fit(name, it, obj, (xg + h).reshape(-1, 1))
            fm = eval_fit(name, it, obj, (xg - h).reshape(-1, 1))
            if ptype == "deriv1":
                dv = (fp - fm) / (2 * h)
            else:
                dv = (fp - 2 * yg + fm) / h ** 2
            series += [colv(xg), colv(dv)]
            if fit_spec:
                series.append(fit_spec)
        elif ptype == "integral":
            x0 = float(x.min())
            vals = np.array([
                _integrate.quad(
                    lambda t: float(eval_fit(
                        name, it, obj, np.array([[t]]))[0]),
                    x0, xv, epsabs=1e-10, epsrel=1e-10)[0]
                for xv in xg])
            series += [colv(xg), colv(vals)]
            if fit_spec:
                series.append(fit_spec)
        elif ptype in ("predfunc", "predobs"):
            interval = "functional" if ptype == "predfunc" \
                else "observation"
            bounds = b_predint(it, [obj, colv(xg), scal(level),
                                    interval, "off"]) \
                if is_special(obj) else ORIG["predint"](
                    it, [obj, colv(xg), scal(level), interval,
                         "off"])
            series += [colv(xg), colv(yg)]
            if fit_spec:
                series.append(fit_spec)
            series += [colv(x), colv(y)]
            if data_spec:
                series.append(data_spec)
            series += [colv(xg), colv(bounds[:, 0]),
                       colv(xg), colv(bounds[:, 1])]
        if outliers is not None and np.any(outliers):
            series += [colv(x[outliers]), colv(y[outliers])]
            if len(specs) > 2:
                series.append(specs[2])
        ORIG["plot"](it, series)
        return None

    # ---------- registration ----------

    # capture the predecessor hook and delegate misses to it:
    # in lazy mode this module can load above the side-preloaded
    # compat529 hook, and a blind None here would orphan it
    # (dlarray indexing broke exactly that way)
    PREV_STRUCT_CALL = getattr(_mr, "_STRUCT_CALL_HOOK", None)

    def struct_call_hook(it, obj):
        if is_fitlike(obj):
            return lambda args: evaluate_object(
                "feval", it, obj, list(args))
        if PREV_STRUCT_CALL is not None:
            return PREV_STRUCT_CALL(it, obj)
        return None

    _mr._STRUCT_CALL_HOOK = struct_call_hook

    S = {}

    def override(nm, fn, note):
        S[nm] = (fn, HELP.get(nm, nm) + note,
                 ARITY.get(nm, (-1, 1)),
                 CATEGORY.get(nm, cat))

    def add(nm, fn, help_text, arity):
        S[nm] = (fn, help_text, arity, cat)

    override("fit", b_fit,
             "\nnaturalinterp و biharmonicinterp و "
             "thinplateinterp سطحی، ConstraintPoints "
             "(n-by-2 منحنی و n-by-3 سطح، حداکثر به شمار "
             "ضرایب) با Algorithm برابر Interior-Point برای "
             "غیرخطی، و fitType دستگیرهٔ بی‌نام نیز هست.")
    override("fittype", b_fittype,
             "\nfittype(@(a,b,x) a*x+b) با ترتیب ضرایب و "
             "problem و مستقل‌ها نیز هست.")
    override("fitoptions", b_fitoptions,
             "\nبی‌پرانتز گزینهٔ پایه می‌دهد و Algorithm "
             "برابر Interior-Point پذیرفته است.")
    override("setoptions", b_setoptions,
             "\nConstraintPoints و Interior-Point روی "
             "fittype دستگیره‌ای نیز می‌نشیند.")
    override("feval", b_feval,
             "\nfeval(cfit,x) و feval(sfit,x,y) و "
             "feval(sfit,[x y]) و feval(fittype,coef,...,x) "
             "نیز هست و شیء برازش مستقیم فراخوانی می‌شود: "
             "f(x) و sf(x,y).")
    for nm in ("coeffnames", "argnames", "probnames",
               "indepnames", "dependnames", "formula",
               "category", "numcoeffs", "islinear"):
        override(nm, make_accessor(nm),
                 "\nمدل دستگیره‌ای و درون‌یاب سطحی تازه را "
                 "نیز می‌خواند.")
    override("confint", b_confint,
             "\nمدل دستگیره‌ای را نیز می‌گیرد.")
    override("predint", b_predint,
             "\nمدل دستگیره‌ای را نیز می‌گیرد.")
    override("differentiate", b_differentiate,
             "\nدرون‌یاب سطحی natural و biharmonic و "
             "thin-plate و مدل دستگیره‌ای را نیز می‌گیرد.")
    override("integrate", b_integrate,
             "\nمدل دستگیره‌ای را نیز می‌گیرد.")
    override("quad2d", b_quad2d,
             "\nquad2d(sfit,a,b,c,d) سطح برازش‌یافته را "
             "انتگرال می‌گیرد و c و d دستگیرهٔ تابع نیز "
             "می‌شود.")
    override("plot", b_plot,
             "\nplot(cfit,x,y) و plot(sfit,[x y],z) و "
             "ptypeهای residuals و predfunc و predobs و "
             "deriv1 و deriv2 و integral نیز هست.")
    add("cfit", make_constructor(False, "cfit"),
        "curvefit = cfit(fittype,coeff1,...,coeffn)\n"
        "سازندهٔ شیء cfit از fittype و مقادیر ضرایب (و سپس "
        "مقادیر problem) بی‌برازش؛ شیء فراخوانی‌پذیر است: "
        "c(x).\n"
        "مثال: c = cfit(fittype('a*x^2+b*exp(n*x)'),1,10.3,-100)",
        (-1, 1))
    add("sfit", make_constructor(True, "sfit"),
        "surfacefit = sfit(fittype,coeff1,...,coeffn)\n"
        "سازندهٔ شیء sfit از fittype سطحی و مقادیر ضرایب "
        "(و سپس مقادیر problem) بی‌برازش؛ شیء فراخوانی‌پذیر "
        "است: sf(x,y).\n"
        "مثال: sf = sfit(fittype('poly11'),1,2,3)",
        (-1, 1))
    add("numargs", b_numargs,
        "n = numargs(object)\n"
        "شمار ورودی‌های cfit یا sfit یا fittype: ضرایب و "
        "پارامترهای problem و متغیرهای مستقل، برابر شمار "
        "argnames.\n"
        "مثال: n = numargs(fittype('a*x^2+b*exp(n*x)'))",
        (-1, 1))
    return S
