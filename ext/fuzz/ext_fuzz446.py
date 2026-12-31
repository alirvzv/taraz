"""گام ۴۴۶ — هستهٔ Curve Fitting Toolbox که در خانه نبود (Lane 2).

شاهد (فازر دیفرانسیلی با سه بذر 446446 و 2718 و 42):
۶۰۶ کیس و ۱۷٬۹۱۰ عنصر در برابر قرارداد مستند MathWorks
(معادله‌های مدل‌های کتابخانه‌ای poly1 تا poly9 و exp1 و
exp2 و power1 و power2 و log و log10 و log2 و gauss1 تا
gauss8 و sin1 تا sin8 و fourier1 تا fourier8 و ratij و
weibull و logistic و logistic4 و gompertz و درون‌یاب‌ها و
cubicspline و smoothingspline و سطح polyij و lowess و
loess؛ میدان‌های gof یعنی sse و rsquare و dfe و
adjrsquare و rmse؛ بازه‌های confint و predint با t؛
differentiate با دو خروجی و integrate(f,x,x0)؛
prepareCurveData و prepareSurfaceData و excludedata با
box و domain و range و indices؛ پیش‌فرض‌های fitoptions)
و مرجع‌های مستقل scipy و numpy (lstsq و lsq_linear و
least_squares و CubicSpline و PchipInterpolator و
درون‌یاب‌های ND و فرمول بستهٔ بازهٔ t و حساب چندجمله‌ای).
پیش از این گام هر ۲۲ نام زیر غایب بودند و هر ۱۷٬۹۱۰
عنصر ناهمخوان بود؛ جزئیات و عدد پسین در fuzz446-fa.md.

نام‌ها: fit و fittype و fitoptions و prepareCurveData و
prepareSurfaceData و excludedata و coeffvalues و
coeffnames و formula و confint و predint و differentiate
و integrate و argnames و category و numcoeffs و islinear
و setoptions و probnames و probvalues و indepnames و
dependnames. شیءهای cfit و sfit و fittype و fitoptions
ساختار (struct) هستند و میدان‌هایشان در fuzz446-fa.md
پین شده است؛ از این رو فراخوانی مستقیم شیء و feval روی
آن، که نام موجود feval را می‌خواهد و این ماژول حق
override ندارد، نقص کاتالوگ‌شده است.

قراردادهای پین‌شده (MATLAB زنده وارسی نشده است):
Normalize مرکز میانگین و مقیاس انحراف معیار نمونه‌ای است
و ضرایب در مختصات نرمال‌شده گزارش می‌شوند؛ gof از
باقی‌مانده‌های بی‌وزن است؛ confint و predint با ژاکوبین
بی‌وزن و mse از sse/dfe و بازهٔ هم‌زمان functional با
sqrt(p*F) و observation هم‌زمان با Bonferroni؛
smoothingspline با نگاشت s=((1-p)/p)*n*var(y) روی
UnivariateSpline (p=1 درون‌یاب دقیق) و پیش‌فرض p برابر
0.999؛ lowess و loess رگرسیون موضعی خطی و درجه‌دو با
هستهٔ tricube و Span پیش‌فرض 0.25؛ درون‌یاب بیرون بازه
برون‌یابی می‌کند (خطی خطی، nearest ثابت، مکعبی و pchip
چندجمله‌ای) و x تکراری با میانگین وزن‌دار یکی می‌شود؛
naturalinterp و biharmonicinterp و thinplateinterp و
ConstraintPoints و fittype با دستگیرهٔ تابع خطای نام‌دارند
و در کاتالوگ نقص آمده‌اند.
"""

import ast
import math
import re

import numpy as _np
from scipy import integrate as _integrate
from scipy import interpolate as _interp
from scipy import optimize as _opt
from scipy import stats as _stats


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

    def num(name, v, what, allow_complex=False, allow_empty=False):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StringArray, StructArray)):
            err(name, f"{what} عددی است، نه رشته یا سلول یا ساختار")
        try:
            a = np.asarray(as_array(v))
        except Exception:
            err(name, f"{what} عددی است")
        if a.dtype == object or a.ndim > 2:
            err(name, f"{what} ماتریس عددی است")
        if np.iscomplexobj(a) and not allow_complex:
            if np.any(a.imag != 0):
                err(name, f"{what} حقیقی است")
            a = a.real
        a = np.asarray(a, dtype=complex if allow_complex else float)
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

    def on_off(name, v, what):
        t = text_of(v)
        if t is not None:
            s = t.strip().lower()
            if s in ("on", "true"):
                return "on"
            if s in ("off", "false"):
                return "off"
            err(name, f"{what} برابر 'on' یا 'off' است")
        a = num(name, v, what)
        if a.size == 1 and a.ravel()[0] in (0.0, 1.0):
            return "on" if a.ravel()[0] else "off"
        err(name, f"{what} برابر 'on' یا 'off' است")

    def empty():
        return np.empty((0, 0))

    def row(v):
        v = np.asarray(v, dtype=float).ravel()
        return v.reshape(1, -1) if v.size else empty()

    def colv(v):
        return np.asarray(v, dtype=float).ravel().reshape(-1, 1)

    def scal(x):
        return np.array([[float(x)]])

    # ---------- model specifications ----------

    def poly_terms(i, j):
        terms = []
        for tot in range(max(i, j) + 1):
            for xd in range(min(i, tot), -1, -1):
                yd = tot - xd
                if yd <= j:
                    terms.append((xd, yd))
        return terms

    def term_str(cname, xd, yd):
        parts = []
        if xd:
            parts.append("x" if xd == 1 else f"x^{xd}")
        if yd:
            parts.append("y" if yd == 1 else f"y^{yd}")
        return cname + ("*" + "*".join(parts) if parts else "")

    INTERP_CURVE = ("linearinterp", "nearestinterp",
                    "cubicinterp", "pchipinterp")
    INTERP_SURF = ("linearinterp", "nearestinterp",
                   "cubicinterp")
    INTERP_UNSUPPORTED = ("naturalinterp", "biharmonicinterp",
                          "thinplateinterp")

    def library_spec(name):
        """Spec dict or None if name is not a library model."""
        s = name.strip().lower()
        spec = {"type": s, "surface": False, "kind": "nonlinear",
                "problem": [], "expression": ""}
        m = re.fullmatch(r"poly([1-9])", s)
        if m:
            d = int(m.group(1))
            spec.update(category="polynomial", kind="linear",
                        degree=d,
                        coeffnames=[f"p{k + 1}" for k in range(d + 1)],
                        formula="+".join(
                            term_str(f"p{k + 1}", d - k, 0)
                            for k in range(d + 1)))
            return spec
        m = re.fullmatch(r"poly([1-5])([1-5])", s)
        if m:
            i, j = int(m.group(1)), int(m.group(2))
            terms = poly_terms(i, j)
            cn = [f"p{a}{b}" for a, b in terms]
            spec.update(category="polynomial", kind="linear",
                        surface=True, terms=terms, coeffnames=cn,
                        formula="+".join(
                            term_str(c, a, b)
                            for c, (a, b) in zip(cn, terms)))
            return spec
        simple = {
            "exp1": ("exponential", ["a", "b"], "a*exp(b*x)"),
            "exp2": ("exponential", ["a", "b", "c", "d"],
                     "a*exp(b*x)+c*exp(d*x)"),
            "power1": ("power", ["a", "b"], "a*x^b"),
            "power2": ("power", ["a", "b", "c"], "a*x^b+c"),
            "log": ("logarithmic", ["a", "b"], "a*log(x)+b"),
            "log10": ("logarithmic", ["a", "b"], "a*log10(x)+b"),
            "log2": ("logarithmic", ["a", "b"], "a*log2(x)+b"),
            "weibull": ("distribution", ["a", "b"],
                        "a*b*x^(b-1)*exp(-a*x^b)"),
            "logistic": ("sigmoidal", ["a", "b", "c"],
                         "a/(1+exp(-b*(x-c)))"),
            "logistic4": ("sigmoidal", ["a", "b", "c", "d"],
                          "d+(a-d)/(1+(x/c)^b)"),
            "gompertz": ("sigmoidal", ["a", "b", "c", "d"],
                         "d+(a-d)*exp(-exp(-b*(x-c)))"),
        }
        if s in simple:
            category, cn, formula = simple[s]
            spec.update(category=category, coeffnames=cn,
                        formula=formula,
                        kind="linear" if s.startswith("log")
                        and s != "logistic"
                        and not s.startswith("logistic")
                        else "nonlinear")
            if s in ("log", "log10", "log2"):
                spec["kind"] = "linear"
            return spec
        m = re.fullmatch(r"gauss([1-8])", s)
        if m:
            k = int(m.group(1))
            spec.update(
                category="gaussian",
                coeffnames=[f"{p}{i + 1}" for i in range(k)
                            for p in "abc"],
                formula="+".join(
                    f"a{i + 1}*exp(-((x-b{i + 1})/c{i + 1})^2)"
                    for i in range(k)))
            return spec
        m = re.fullmatch(r"sin([1-8])", s)
        if m:
            k = int(m.group(1))
            spec.update(
                category="sin",
                coeffnames=[f"{p}{i + 1}" for i in range(k)
                            for p in "abc"],
                formula="+".join(
                    f"a{i + 1}*sin(b{i + 1}*x+c{i + 1})"
                    for i in range(k)))
            return spec
        m = re.fullmatch(r"fourier([1-8])", s)
        if m:
            k = int(m.group(1))
            cn = ["a0"]
            parts = ["a0"]
            for i in range(1, k + 1):
                cn += [f"a{i}", f"b{i}"]
                pre = "" if i == 1 else f"{i}*"
                parts.append(f"a{i}*cos({pre}x*w)")
                parts.append(f"b{i}*sin({pre}x*w)")
            cn.append("w")
            spec.update(category="fourier", coeffnames=cn,
                        formula="+".join(parts))
            return spec
        m = re.fullmatch(r"rat([0-5])([0-5])", s)
        if m:
            i, j = int(m.group(1)), int(m.group(2))
            cn = [f"p{k + 1}" for k in range(i + 1)] + \
                [f"q{k + 1}" for k in range(j)]
            num_s = "+".join(term_str(f"p{k + 1}", i - k, 0)
                             for k in range(i + 1))
            if j == 0:
                formula = num_s
            else:
                den_terms = [term_str("", j, 0)[1:]] + [
                    term_str(f"q{k + 1}", j - 1 - k, 0)
                    for k in range(j)]
                formula = f"({num_s})/({'+'.join(den_terms)})"
            spec.update(category="rational", coeffnames=cn,
                        formula=formula, rat=(i, j))
            return spec
        if s in INTERP_CURVE or s in INTERP_UNSUPPORTED:
            spec.update(category="interpolant", kind="interp",
                        coeffnames=[], formula="")
            return spec
        if s in ("cubicspline", "smoothingspline"):
            spec.update(category="spline", kind="spline",
                        coeffnames=[], formula="")
            return spec
        if s in ("lowess", "loess"):
            spec.update(category="lowess", kind="lowess",
                        surface=True, coeffnames=[], formula="")
            return spec
        return None

    # ---------- custom expression ----------

    FUNCS = {
        "exp": np.exp, "log": np.log, "log10": np.log10,
        "log2": np.log2, "sqrt": np.sqrt, "sin": np.sin,
        "cos": np.cos, "tan": np.tan, "asin": np.arcsin,
        "acos": np.arccos, "atan": np.arctan,
        "atan2": np.arctan2, "sinh": np.sinh, "cosh": np.cosh,
        "tanh": np.tanh, "abs": np.abs, "sign": np.sign,
        "erf": None, "floor": np.floor, "ceil": np.ceil,
        "round": np.round,
    }
    from scipy.special import erf as _erf
    FUNCS["erf"] = _erf

    def parse_expr(name, expr):
        src = expr.replace(".^", "**").replace("^", "**") \
            .replace(".*", "*").replace("./", "/")
        try:
            tree = ast.parse(src, mode="eval")
        except SyntaxError:
            err(name, f"عبارت خوانده نشد: {expr!r}")
        idents = []
        for node in sorted(
                (n for n in ast.walk(tree)
                 if isinstance(n, ast.Name)),
                key=lambda n: (n.lineno, n.col_offset)):
            if node.id not in idents:
                idents.append(node.id)
            elif isinstance(node, ast.Call):
                if not isinstance(node.func, ast.Name) \
                        or node.func.id not in FUNCS:
                    err(name, "فقط تابع‌های شناخته‌شده در عبارت "
                        "سفارشی پذیرفته است: "
                        + "، ".join(sorted(FUNCS)))
            elif isinstance(node, (ast.BinOp, ast.UnaryOp)):
                if not isinstance(node.op, (
                        ast.Add, ast.Sub, ast.Mult, ast.Div,
                        ast.Pow, ast.USub, ast.UAdd)):
                    err(name, "عملگر عبارت سفارشی پشتیبانی نمی‌شود")
            elif not isinstance(node, (
                    ast.Expression, ast.Load, ast.Constant,
                    ast.Name, ast.Call, ast.Add, ast.Sub,
                    ast.Mult, ast.Div, ast.Pow, ast.USub,
                    ast.UAdd)):
                err(name, "عبارت سفارشی پشتیبانی نمی‌شود")
        return tree, idents

    def eval_expr(tree, env):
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
                return a ** b
            if isinstance(node, ast.Call):
                return FUNCS[node.func.id](
                    *[ev(a) for a in node.args])
            raise ValueError("node")
        with np.errstate(all="ignore"):
            return ev(tree)

    def custom_eval(spec, coef, X, prob):
        env = {}
        for k, cname in enumerate(spec["coeffnames"]):
            env[cname] = coef[k]
        for k, pname in enumerate(spec["problem"]):
            env[pname] = prob[k] if k < len(prob) else 1.0
        indep = spec["independent"]
        for k, vname in enumerate(indep):
            env[vname] = X[:, k]
        out = eval_expr(spec["_tree"], env)
        return np.broadcast_to(
            np.asarray(out, dtype=float), (X.shape[0],)).copy()

    # ---------- model evaluation / design ----------

    def model_eval(spec, coef, X, prob=()):
        """X: (n, d) predictors (already normalized if so)."""
        coef = np.asarray(coef, dtype=float).ravel()
        x = X[:, 0]
        t = spec["type"]
        with np.errstate(all="ignore"):
            if t == "custom":
                return custom_eval(spec, coef, X, prob)
            if spec["category"] == "polynomial" and spec["surface"]:
                out = np.zeros(X.shape[0])
                for c, (a, b) in zip(coef, spec["terms"]):
                    out = out + c * x ** a * X[:, 1] ** b
                return out
            if spec["category"] == "polynomial":
                return np.polyval(coef, x)
            if t == "exp1":
                return coef[0] * np.exp(coef[1] * x)
            if t == "exp2":
                return coef[0] * np.exp(coef[1] * x) \
                    + coef[2] * np.exp(coef[3] * x)
            if t == "power1":
                return coef[0] * x ** coef[1]
            if t == "power2":
                return coef[0] * x ** coef[1] + coef[2]
            if t == "log":
                return coef[0] * np.log(x) + coef[1]
            if t == "log10":
                return coef[0] * np.log10(x) + coef[1]
            if t == "log2":
                return coef[0] * np.log2(x) + coef[1]
            if t == "weibull":
                a, b = coef
                return a * b * x ** (b - 1) * np.exp(-a * x ** b)
            if t == "logistic":
                return coef[0] / (1 + np.exp(
                    -coef[1] * (x - coef[2])))
            if t == "logistic4":
                a, b, c, d = coef
                return d + (a - d) / (1 + (x / c) ** b)
            if t == "gompertz":
                a, b, c, d = coef
                return d + (a - d) * np.exp(
                    -np.exp(-b * (x - c)))
            if spec["category"] == "gaussian":
                out = np.zeros_like(x)
                for i in range(len(coef) // 3):
                    a, b, c = coef[3 * i:3 * i + 3]
                    out = out + a * np.exp(-((x - b) / c) ** 2)
                return out
            if spec["category"] == "sin":
                out = np.zeros_like(x)
                for i in range(len(coef) // 3):
                    a, b, c = coef[3 * i:3 * i + 3]
                    out = out + a * np.sin(b * x + c)
                return out
            if spec["category"] == "fourier":
                w = coef[-1]
                out = np.full_like(x, coef[0])
                k = (len(coef) - 2) // 2
                for i in range(1, k + 1):
                    out = out + coef[2 * i - 1] * np.cos(i * w * x) \
                        + coef[2 * i] * np.sin(i * w * x)
                return out
            if spec["category"] == "rational":
                i, j = spec["rat"]
                numv = np.polyval(coef[:i + 1], x)
                den = np.polyval(np.r_[1.0, coef[i + 1:]], x) \
                    if j else 1.0
                return numv / den
        err("fit", f"مدل '{t}' ارزیابی‌پذیر نیست")

    def design(spec, X, prob=()):
        """(A, offset) for linear-in-coefficient models."""
        p = len(spec["coeffnames"])
        if spec["type"] == "custom":
            offset = custom_eval(spec, np.zeros(p), X, prob)
            cols = []
            for k in range(p):
                e = np.zeros(p)
                e[k] = 1.0
                cols.append(custom_eval(spec, e, X, prob) - offset)
            return np.column_stack(cols), offset
        x = X[:, 0]
        if spec["category"] == "polynomial" and spec["surface"]:
            A = np.column_stack([x ** a * X[:, 1] ** b
                                 for a, b in spec["terms"]])
        elif spec["category"] == "polynomial":
            A = np.vander(x, spec["degree"] + 1)
        elif spec["type"] == "log":
            A = np.column_stack([np.log(x), np.ones_like(x)])
        elif spec["type"] == "log10":
            A = np.column_stack([np.log10(x), np.ones_like(x)])
        elif spec["type"] == "log2":
            A = np.column_stack([np.log2(x), np.ones_like(x)])
        else:
            err("fit", "مدل خطی نیست")
        return A, np.zeros(X.shape[0])

    def default_lower(spec):
        p = len(spec["coeffnames"])
        lo = np.full(p, -np.inf)
        if spec["category"] == "gaussian":
            lo[2::3] = 0.0
        elif spec["type"] == "weibull":
            lo[:] = 0.0
        elif spec["type"] == "logistic4":
            lo[2] = 0.0
        return lo

    # ---------- fitoptions ----------

    OPT_FIELDS = {
        "base": ["Normalize", "Exclude", "Weights", "Method"],
        "linear": ["Lower", "Upper", "ConstraintPoints",
                   "TolCon", "Robust", "Normalize", "Exclude",
                   "Weights", "Method"],
        "nonlinear": ["StartPoint", "Algorithm",
                      "DiffMinChange", "DiffMaxChange",
                      "Display", "MaxFunEvals", "MaxIter",
                      "TolFun", "TolX", "Lower", "Upper",
                      "ConstraintPoints", "TolCon", "Robust",
                      "Normalize", "Exclude", "Weights",
                      "Method"],
        "interp": ["Normalize", "Exclude", "Weights",
                   "Method"],
        "spline": ["SmoothingParam", "Normalize", "Exclude",
                   "Weights", "Method"],
        "lowess": ["Span", "Robust", "Normalize", "Exclude",
                   "Weights", "Method"],
    }
    METHOD_OF_KIND = {
        "base": "None", "linear": "LinearLeastSquares",
        "nonlinear": "NonlinearLeastSquares",
        "interp": "Interpolant", "spline": "SmoothingSpline",
        "lowess": "Lowess",
    }
    KIND_OF_METHOD = {v.lower(): k
                      for k, v in METHOD_OF_KIND.items()}
    ALL_OPT_NAMES = sorted({f for v in OPT_FIELDS.values()
                            for f in v} | {"Problem"})

    def default_options(kind, spec=None):
        o = {}
        for f in OPT_FIELDS[kind]:
            o[f] = empty()
        o["Normalize"] = "off"
        o["Method"] = METHOD_OF_KIND[kind]
        if "Robust" in o:
            o["Robust"] = "Off"
        if "TolCon" in o:
            o["TolCon"] = scal(1e-6)
        if kind == "nonlinear":
            o.update(Algorithm="Trust-Region",
                     DiffMinChange=scal(1e-8),
                     DiffMaxChange=scal(0.1), Display="Notify",
                     MaxFunEvals=scal(600), MaxIter=scal(400),
                     TolFun=scal(1e-6), TolX=scal(1e-6))
            if spec is not None:
                lo = default_lower(spec)
                if np.any(np.isfinite(lo)):
                    o["Lower"] = row(lo)
        return o

    def options_kind_of_spec(spec):
        if spec["kind"] in ("linear", "nonlinear", "interp",
                            "spline", "lowess"):
            return spec["kind"]
        return "nonlinear"

    def validate_option(name, key, v):
        k = key.lower()
        if k == "normalize":
            return on_off(name, v, "Normalize")
        if k == "robust":
            t = text_of(v)
            if t is None:
                err(name, "Robust رشته است: 'Off' یا 'LAR' یا "
                    "'Bisquare'")
            s = t.strip().lower()
            if s in ("off",):
                return "Off"
            if s in ("lar",):
                return "LAR"
            if s in ("bisquare", "on"):
                return "Bisquare"
            err(name, "Robust یکی از 'Off' و 'LAR' و "
                "'Bisquare' است")
        if k == "algorithm":
            t = text_of(v)
            s = (t or "").strip().lower()
            if s in ("trust-region", "trustregion"):
                return "Trust-Region"
            if s in ("levenberg-marquardt",
                     "levenbergmarquardt"):
                return "Levenberg-Marquardt"
            err(name, "Algorithm برابر 'Trust-Region' یا "
                "'Levenberg-Marquardt' است")
        if k == "display":
            t = text_of(v)
            s = (t or "").strip().lower()
            for cand in ("Off", "Notify", "Final", "Iter"):
                if s == cand.lower():
                    return cand
            err(name, "Display یکی از 'Off' و 'Notify' و "
                "'Final' و 'Iter' است")
        if k == "method":
            t = text_of(v)
            s = (t or "").strip().lower()
            if s not in KIND_OF_METHOD:
                err(name, "Method شناخته نیست: "
                    + "، ".join(METHOD_OF_KIND.values()))
            return METHOD_OF_KIND[KIND_OF_METHOD[s]]
        if k in ("lower", "upper", "startpoint"):
            if isinstance(v, np.ndarray) and v.size == 0:
                return empty()
            return row(vec(name, v, key, allow_empty=True))
        if k in ("weights", "exclude", "constraintpoints"):
            return v
        if k in ("tolfun", "tolx", "tolcon", "diffminchange",
                 "diffmaxchange"):
            x = scalar_num(name, v, key)
            if x <= 0:
                err(name, f"{key} مثبت است")
            return scal(x)
        if k in ("maxiter", "maxfunevals"):
            x = scalar_num(name, v, key)
            if x < 1 or x != int(x):
                err(name, f"{key} صحیح مثبت است")
            return scal(x)
        if k == "smoothingparam":
            if isinstance(v, np.ndarray) and v.size == 0:
                return empty()
            x = scalar_num(name, v, key)
            if not 0 <= x <= 1:
                err(name, "SmoothingParam میان 0 و 1 است")
            return scal(x)
        if k == "span":
            if isinstance(v, np.ndarray) and v.size == 0:
                return empty()
            x = scalar_num(name, v, key)
            if not 0 < x <= 1:
                err(name, "Span در (0,1] است")
            return scal(x)
        if k == "problem":
            return v
        err(name, f"گزینهٔ '{key}' شناخته نیست")

    def parse_name_values(name, args, allowed):
        if len(args) % 2:
            err(name, "گزینه‌ها جفت نام-مقدارند")
        out = {}
        for i in range(0, len(args), 2):
            key = text_of(args[i])
            if key is None:
                err(name, "نام گزینه رشته است")
            canon = next((a for a in allowed
                          if a.lower() == key.strip().lower()),
                         None)
            if canon is None:
                err(name, f"گزینهٔ '{key}' شناخته نیست؛ "
                    "گزینه‌ها: " + "، ".join(allowed))
            if canon in out:
                err(name, f"گزینهٔ '{canon}' دوبار آمده است")
            out[canon] = validate_option(name, canon,
                                         args[i + 1])
        return out

    def apply_options(name, base, updates):
        """base: options dict; updates validated dict. Returns
        new dict restricted to base fields (Method may switch
        kind only when base is base-kind)."""
        kind = KIND_OF_METHOD[base["Method"].lower()]
        out = dict(base)
        for key, v in updates.items():
            if key == "Problem":
                out["Problem"] = v
                continue
            if key == "Method":
                new_kind = KIND_OF_METHOD[v.lower()]
                if kind == "base":
                    fresh = default_options(new_kind)
                    for f in ("Normalize", "Exclude", "Weights"):
                        fresh[f] = out[f]
                    out = fresh
                    kind = new_kind
                elif new_kind != kind:
                    err(name, f"Method '{v}' با روش "
                        f"'{base['Method']}' نمی‌خواند")
                continue
            if key not in OPT_FIELDS[kind]:
                err(name, f"گزینهٔ '{key}' برای روش "
                    f"'{out['Method']}' نیست")
            out[key] = v
        return out

    def options_dict_from_struct(name, v):
        if not is_struct(v) or "Method" not in v.fields:
            err(name, "شیء fitoptions می‌خواهد")
        d = v.data[0][0]
        method = text_of(d["Method"])
        if method is None or method.lower() not in KIND_OF_METHOD:
            err(name, "Method شیء fitoptions شناخته نیست")
        kind = KIND_OF_METHOD[method.lower()]
        out = default_options(kind)
        for f in OPT_FIELDS[kind]:
            if f in d:
                out[f] = d[f]
        if "Problem" in d:
            out["Problem"] = d["Problem"]
        return out

    def is_options_struct(v):
        return is_struct(v) and "Method" in v.fields \
            and "Normalize" in v.fields

    def b_fitoptions(it, args):
        name = "fitoptions"
        if not args:
            return struct_of(default_options("base"))
        first = args[0]
        rest = list(args[1:])
        if is_options_struct(first):
            base = options_dict_from_struct(name, first)
            if rest and is_options_struct(rest[0]) \
                    and len(rest) == 1:
                other = options_dict_from_struct(name, rest[0])
                if other["Method"] == base["Method"]:
                    for f, v in other.items():
                        if f == "Method":
                            continue
                        if isinstance(v, np.ndarray) \
                                and v.size == 0:
                            continue
                        base[f] = v
                else:
                    for f in ("Normalize", "Exclude", "Weights"):
                        base[f] = other[f]
                return struct_of(base)
            updates = parse_name_values(name, rest,
                                        ALL_OPT_NAMES)
            return struct_of(apply_options(name, base, updates))
        t = text_of(first)
        if t is not None and library_spec(t) is not None:
            spec = library_spec(t)
            base = default_options(options_kind_of_spec(spec),
                                   spec)
            updates = parse_name_values(name, rest,
                                        ALL_OPT_NAMES)
            return struct_of(apply_options(name, base, updates))
        if is_struct(first) and "type" in first.fields:
            spec = spec_from_struct(name, first)
            if "options" in first.fields and \
                    is_options_struct(first.data[0][0]["options"]):
                base = options_dict_from_struct(
                    name, first.data[0][0]["options"])
            else:
                base = default_options(
                    options_kind_of_spec(spec), spec)
            updates = parse_name_values(name, rest,
                                        ALL_OPT_NAMES)
            return struct_of(apply_options(name, base, updates))
        # name-value form
        updates = parse_name_values(name, list(args),
                                    ALL_OPT_NAMES)
        base = default_options("base")
        return struct_of(apply_options(name, base, updates))

    # ---------- fittype ----------

    def spec_indep_depend(spec):
        if spec["surface"]:
            return ["x", "y"], ["z"]
        return ["x"], ["y"]

    def fittype_struct(spec, options=None):
        indep, depend = spec_indep_depend(spec)
        if spec["type"] == "custom":
            indep, depend = spec["independent"], spec["dependent"]
        if options is None:
            options = default_options(
                options_kind_of_spec(spec), spec)
        return struct_of({
            "type": spec["type"],
            "category": spec["category"],
            "formula": spec["formula"],
            "coeffnames": cell_col(spec["coeffnames"]),
            "independent": cell_col(indep),
            "dependent": cell_col(depend),
            "problem": cell_col(spec["problem"]),
            "islinear": np.array([[spec["kind"] == "linear"]]),
            "numcoeffs": scal(len(spec["coeffnames"])),
            "options": struct_of(options),
        })

    def custom_spec(name, expr, opts):
        tree, idents = parse_expr(name, expr)
        indep = opts.get("independent")
        depend = opts.get("dependent")
        problem = opts.get("problem", [])
        coeffs = opts.get("coefficients")
        known_funcs = set(FUNCS) | {"pi"}
        vars_ = [i for i in idents if i not in known_funcs]
        if indep is None:
            if "x" in vars_ and "y" in vars_:
                indep = ["x", "y"]
            elif "x" in vars_:
                indep = ["x"]
            elif len(vars_) == 1 and coeffs is None:
                err(name, "متغیر مستقل در عبارت نیست؛ "
                    "'independent' را بده")
            else:
                indep = ["x"]
        if depend is None:
            depend = ["z"] if len(indep) == 2 else ["y"]
        if coeffs is None:
            coeffs = [v for v in vars_
                      if v not in indep and v not in problem]
        unknown = [v for v in vars_
                   if v not in indep and v not in problem
                   and v not in coeffs]
        if unknown:
            err(name, "شناسهٔ ناشناخته در عبارت: "
                + "، ".join(unknown)
                + "؛ coefficients یا problem را مشخص کن")
        if not coeffs:
            err(name, "عبارت سفارشی ضریب ندارد")
        spec = {"type": "custom", "category": "custom",
                "kind": "nonlinear", "surface": len(indep) == 2,
                "coeffnames": coeffs, "formula": expr,
                "problem": problem, "expression": expr,
                "independent": indep, "dependent": depend,
                "_tree": tree}
        # linearity probe + evaluability
        rng_pts = np.array([[0.3, 0.7], [1.0, 1.3],
                            [1.7, 0.4], [2.3, 1.9]])
        X = rng_pts[:, :len(indep)]
        prob = np.ones(len(problem))
        try:
            f0 = custom_eval(spec, np.zeros(len(coeffs)), X, prob)
            cols = []
            for k in range(len(coeffs)):
                e = np.zeros(len(coeffs))
                e[k] = 1.0
                cols.append(custom_eval(spec, e, X, prob) - f0)
            test_c = np.linspace(0.7, 1.9, len(coeffs))
            got = custom_eval(spec, test_c, X, prob)
            want = f0 + sum(test_c[k] * cols[k]
                            for k in range(len(coeffs)))
        except Exception:
            err(name, f"عبارت ارزیابی نشد: {expr!r}")
        if np.all(np.isfinite(got)) and np.allclose(
                got, want, rtol=1e-8, atol=1e-10):
            spec["kind"] = "linear"
        return spec

    def b_fittype(it, args):
        name = "fittype"
        if not args:
            err(name, "fittype('poly2') یا fittype('a*x+b') "
                "می‌خواهد")
        first = args[0]
        t = text_of(first)
        if t is None:
            err(name, "fittype رشتهٔ مدل کتابخانه‌ای یا عبارت "
                "سفارشی می‌خواهد؛ دستگیرهٔ تابع پشتیبانی "
                "نمی‌شود")
        rest = list(args[1:])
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
                     "indep", "dependent", "depend",
                     "problem"):
                texts = cell_texts(v)
                if texts is None:
                    err(name, f"'{key}' سلول رشته‌ای یا رشته "
                        "است")
                canon = {"coeff": "coefficients",
                         "indep": "independent",
                         "depend": "dependent"}.get(k, k)
                opts[canon] = texts
            elif k == "options":
                if not is_options_struct(v):
                    err(name, "'options' شیء fitoptions است")
                options = options_dict_from_struct(name, v)
            else:
                err(name, f"گزینهٔ '{key}' شناخته نیست؛ "
                    "coefficients و independent و dependent و "
                    "problem و options")
        spec = library_spec(t)
        if spec is not None:
            if opts:
                err(name, "مدل کتابخانه‌ای گزینهٔ coefficients "
                    "و independent و problem نمی‌گیرد")
            if options is not None:
                kind = options_kind_of_spec(spec)
                if KIND_OF_METHOD[options["Method"].lower()] \
                        not in (kind, "base"):
                    err(name, "Method گزینه‌ها با مدل "
                        "نمی‌خواند")
                if KIND_OF_METHOD[options["Method"].lower()] \
                        == "base":
                    base = default_options(kind, spec)
                    for f in ("Normalize", "Exclude",
                              "Weights"):
                        base[f] = options[f]
                    options = base
            return fittype_struct(spec, options)
        # custom expression; a bare unknown word is an error
        if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", t.strip()) \
                and not opts:
            err(name, f"مدل '{t}' شناخته نیست")
        spec = custom_spec(name, t, opts)
        if options is not None:
            kind = options_kind_of_spec(spec)
            if KIND_OF_METHOD[options["Method"].lower()] \
                    not in (kind, "base"):
                err(name, "Method گزینه‌ها با مدل نمی‌خواند")
            if KIND_OF_METHOD[options["Method"].lower()] \
                    == "base":
                base = default_options(kind, spec)
                for f in ("Normalize", "Exclude", "Weights"):
                    base[f] = options[f]
                options = base
        return fittype_struct(spec, options)

    def spec_from_struct(name, v):
        """Rebuild spec from a fittype / fit struct."""
        if not is_struct(v) or "type" not in v.fields \
                or "coeffnames" not in v.fields:
            err(name, "شیء fittype یا cfit یا sfit می‌خواهد")
        d = v.data[0][0]
        t = text_of(d["type"])
        if t is None:
            err(name, "type شیء رشته است")
        if t != "custom":
            spec = library_spec(t)
            if spec is None:
                err(name, f"مدل '{t}' شناخته نیست")
            indep = cell_texts(d.get("independent",
                                     cell_col(["x"]))) or ["x"]
            if len(indep) == 2:
                spec = dict(spec, surface=True)
            return spec
        formula = text_of(d.get("formula", ""))
        coeffs = cell_texts(d["coeffnames"]) or []
        indep = cell_texts(d.get("independent",
                                  cell_col(["x"]))) or ["x"]
        depend = cell_texts(d.get("dependent",
                                   cell_col(["y"]))) or ["y"]
        problem = cell_texts(d.get("problem",
                                    cell_col([]))) or []
        return custom_spec(name, formula, {
            "coefficients": coeffs, "independent": indep,
            "dependent": depend, "problem": problem})

    # ---------- prepare / exclude ----------

    def flat_real(name, v, what):
        a = num(name, v, what, allow_complex=True,
                allow_empty=True)
        return np.real(a).ravel(order="F").astype(float), a.shape

    def b_prepare_curve(it, args):
        name = "prepareCurveData"
        if len(args) not in (2, 3):
            err(name, "prepareCurveData(x,y) یا (x,y,w) می‌خواهد")
        y, _ = flat_real(name, args[1], "y")
        if isinstance(args[0], np.ndarray) and args[0].size == 0:
            x = np.arange(1, len(y) + 1, dtype=float)
        else:
            x, _ = flat_real(name, args[0], "x")
        if len(x) != len(y):
            err(name, "شمار اعضای x و y برابر نیست")
        outs = [x, y]
        if len(args) == 3:
            w, _ = flat_real(name, args[2], "w")
            if len(w) == 1 and len(y) != 1:
                w = np.full(len(y), w[0])
            if len(w) != len(y):
                err(name, "شمار اعضای w با y برابر نیست")
            outs.append(w)
        keep = np.ones(len(y), bool)
        for a in outs:
            keep &= np.isfinite(a)
        return multi_out(it, [colv(a[keep]) for a in outs])

    def b_prepare_surface(it, args):
        name = "prepareSurfaceData"
        if len(args) not in (3, 4):
            err(name, "prepareSurfaceData(x,y,z) یا (x,y,z,w) "
                "می‌خواهد")
        za = num(name, args[2], "z", allow_complex=True)
        z = np.real(za).astype(float)
        xa = num(name, args[0], "x", allow_complex=True)
        ya = num(name, args[1], "y", allow_complex=True)
        x = np.real(xa).astype(float)
        y = np.real(ya).astype(float)
        if z.ndim == 2 and min(z.shape) > 1 and \
                x.size == z.shape[1] and y.size == z.shape[0] \
                and x.size != z.size:
            gx, gy = np.meshgrid(x.ravel(), y.ravel())
            cols = [gx.ravel(order="F"), gy.ravel(order="F"),
                    z.ravel(order="F")]
        else:
            cols = [x.ravel(order="F"), y.ravel(order="F"),
                    z.ravel(order="F")]
            if not (len(cols[0]) == len(cols[1])
                    == len(cols[2])):
                err(name, "شمار اعضای x و y و z برابر نیست")
        if len(args) == 4:
            w, _ = flat_real(name, args[3], "w")
            if len(w) == 1 and len(cols[2]) != 1:
                w = np.full(len(cols[2]), w[0])
            if len(w) != len(cols[2]):
                err(name, "شمار اعضای w با z برابر نیست")
            cols.append(w)
        keep = np.ones(len(cols[2]), bool)
        for a in cols:
            keep &= np.isfinite(a)
        return multi_out(it, [colv(a[keep]) for a in cols])

    def b_excludedata(it, args):
        name = "excludedata"
        if len(args) != 4:
            err(name, "excludedata(x,y,method,opt) می‌خواهد")
        xa = num(name, args[0], "x")
        ya = num(name, args[1], "y")
        if xa.shape != ya.shape or min(xa.shape) != 1:
            err(name, "x و y بردار هم‌اندازه‌اند")
        x, y = xa.ravel(), ya.ravel()
        method = text_of(args[2])
        if method is None:
            err(name, "method رشته است: 'box' یا 'domain' یا "
                "'range' یا 'indices'")
        m = method.strip().lower()
        if m == "indices":
            raw = args[3]
            a = raw if isinstance(raw, np.ndarray) \
                else np.asarray(as_array(raw))
            if a.dtype == bool:
                if a.size != len(x):
                    err(name, "ماسک indices هم‌اندازهٔ x است")
                mask = a.ravel().astype(bool)
            else:
                idx = vec(name, raw, "indices")
                if np.any(idx != np.round(idx)) \
                        or np.any(idx < 1) \
                        or np.any(idx > len(x)):
                    err(name, "indices صحیح میان 1 و شمار "
                        "داده است")
                mask = np.zeros(len(x), bool)
                mask[idx.astype(int) - 1] = True
        elif m in ("box", "domain", "range"):
            opt = vec(name, args[3], m)
            if m == "box":
                if len(opt) != 4:
                    err(name, "box چهار عضو [xmin xmax ymin "
                        "ymax] دارد")
                mask = (x < opt[0]) | (x > opt[1]) \
                    | (y < opt[2]) | (y > opt[3])
            elif m == "domain":
                if len(opt) != 2:
                    err(name, "domain دو عضو [xmin xmax] دارد")
                mask = (x < opt[0]) | (x > opt[1])
            else:
                if len(opt) != 2:
                    err(name, "range دو عضو [ymin ymax] دارد")
                mask = (y < opt[0]) | (y > opt[1])
        else:
            err(name, "method یکی از 'box' و 'domain' و "
                "'range' و 'indices' است")
        return mask.reshape(xa.shape)

    # ---------- start points ----------

    def start_candidates(spec, X, y):
        x = X[:, 0]
        t = spec["type"]
        p = len(spec["coeffnames"])
        xr = max(x.max() - x.min(), 1e-12)
        yr = max(y.max() - y.min(), 1e-12)
        ym = float(np.mean(y))
        base = np.ones(p)
        cands = []
        if t == "exp1":
            b = 0.0
            if np.all(y > 0) or np.all(y < 0):
                A = np.column_stack([x, np.ones_like(x)])
                sol, *_ = np.linalg.lstsq(
                    A, np.log(np.abs(y)), rcond=None)
                b = float(sol[0])
                base = np.array([np.sign(ym or 1)
                                 * math.exp(sol[1]), b])
            else:
                base = np.array([ym, 0.0])
            cands = [base, np.array([ym, 1.0 / xr]),
                     np.array([ym, -1.0 / xr])]
        elif t == "exp2":
            cands = [np.array([ym / 2, 1.0 / xr, ym / 2,
                               -1.0 / xr]),
                     np.array([y.max(), 0.5 / xr, y.min(),
                               -2.0 / xr]),
                     np.array([ym, 2.0 / xr, ym, -0.5 / xr])]
        elif t in ("power1", "power2"):
            a0, b0 = ym, 1.0
            if np.all(x > 0) and (np.all(y > 0)
                                  or np.all(y < 0)):
                A = np.column_stack([np.log(x),
                                     np.ones_like(x)])
                sol, *_ = np.linalg.lstsq(
                    A, np.log(np.abs(y)), rcond=None)
                b0, a0 = float(sol[0]), float(
                    np.sign(ym or 1) * math.exp(sol[1]))
            if t == "power1":
                cands = [np.array([a0, b0]),
                         np.array([ym, 1.0])]
            else:
                cands = [np.array([a0, b0, 0.0]),
                         np.array([ym, 1.0, y.min()])]
        elif t == "weibull":
            b0 = 1.5
            xm = max(np.mean(np.abs(x)), 1e-6)
            cands = [np.array([1.0 / xm ** b0, b0]),
                     np.array([1.0, 1.0]),
                     np.array([0.1, 2.0])]
        elif t == "logistic":
            cands = [np.array([y.max() - y.min() + ym,
                               4.0 / xr, np.median(x)]),
                     np.array([y.max(), 1.0 / xr,
                               np.median(x)])]
        elif t == "logistic4":
            cands = [np.array([y.max(), 1.0,
                               max(np.median(x), 1e-6),
                               y.min()]),
                     np.array([y.max(), 2.0,
                               max(np.mean(x), 1e-6), y.min()])]
        elif t == "gompertz":
            cands = [np.array([y.max(), 2.0 / xr,
                               np.median(x), y.min()]),
                     np.array([y.max(), 1.0 / xr,
                               np.median(x), y.min()])]
        elif spec["category"] == "gaussian":
            k = p // 3
            centers = np.quantile(x, (np.arange(k) + 0.5) / k)
            width = xr / (2 * k)
            amp = yr
            for shift in (0.0, 0.25, -0.25):
                c = []
                for i in range(k):
                    c += [amp, centers[i] + shift * xr / k,
                          width]
                cands.append(np.array(c, float))
            # peak-based candidate
            order = np.argsort(y)[::-1]
            picked = []
            for idx in order:
                if all(abs(x[idx] - x[j]) > xr / (2 * k)
                       for j in picked):
                    picked.append(idx)
                if len(picked) == k:
                    break
            if len(picked) == k:
                c = []
                for idx in sorted(picked, key=lambda j: x[j]):
                    c += [y[idx] - y.min(), x[idx], width]
                cands.append(np.array(c, float))
        elif spec["category"] == "sin":
            k = p // 3
            for mult in (1.0, 2.0, 0.5):
                c = []
                for i in range(k):
                    c += [yr / (2 * (i + 1)),
                          mult * (i + 1) * 2 * math.pi / xr,
                          0.0]
                cands.append(np.array(c, float))
        elif spec["category"] == "fourier":
            k = (p - 2) // 2
            for w in (2 * math.pi / xr, math.pi / xr,
                      4 * math.pi / xr):
                # linear solve for a/b at fixed w
                cols = [np.ones_like(x)]
                for i in range(1, k + 1):
                    cols.append(np.cos(i * w * x))
                    cols.append(np.sin(i * w * x))
                A = np.column_stack(cols)
                sol, *_ = np.linalg.lstsq(A, y, rcond=None)
                cands.append(np.r_[sol, w])
        elif spec["category"] == "rational":
            i, j = spec["rat"]
            # linearised: num - y*(den- x^j) = y*x^j
            cols = [x ** (i - k) for k in range(i + 1)]
            cols += [-y * x ** (j - 1 - k) for k in range(j)]
            A = np.column_stack(cols)
            rhs = y * x ** j if j else y
            sol, *_ = np.linalg.lstsq(A, rhs, rcond=None)
            num0 = np.polyfit(x, y, i) if len(x) > i \
                else np.ones(i + 1)
            cands = [sol, np.r_[num0, np.zeros(j)],
                     np.r_[num0, np.full(j, 0.5)],
                     np.r_[num0, np.linspace(0.5, 1.5, j)],
                     np.r_[sol[:i + 1], np.full(j, 1.0)],
                     np.ones(i + 1 + j)]
        else:
            # custom models: sign-flip candidates too, else an
            # exp-decay custom model (a*exp(b*x)+c, b<0) strands
            # in a huge-coefficient linear-approx valley from
            # every all-positive start (step 1318 vertical)
            alt = np.where(np.arange(p) % 2, -1.0, 1.0)
            cands = [base, np.zeros(p) + 0.5,
                     np.full(p, 2.0), alt, -alt,
                     np.full(p, -0.5), np.full(p, 0.1)]
        out = []
        for c in cands:
            c = np.asarray(c, dtype=float).ravel()
            if c.size == p and np.all(np.isfinite(c)):
                out.append(c)
        return out or [np.ones(p)]

    # ---------- fitting core ----------

    def robust_weights(r, kind):
        if kind == "LAR":
            return 1.0 / np.maximum(np.abs(r), 1e-8)
        s = np.median(np.abs(r - np.median(r))) / 0.6745
        if s == 0 or not np.isfinite(s):
            return np.ones_like(r)
        u = r / (4.685 * s)
        return (1 - u ** 2) ** 2 * (np.abs(u) < 1)

    def fit_linear(spec, X, y, w, opts, prob):
        A, offset = design(spec, X, prob)
        target = y - offset
        lo = vec("fit", opts["Lower"], "Lower",
                 allow_empty=True) \
            if isinstance(opts.get("Lower"), np.ndarray) \
            and opts["Lower"].size else None
        hi = vec("fit", opts["Upper"], "Upper",
                 allow_empty=True) \
            if isinstance(opts.get("Upper"), np.ndarray) \
            and opts["Upper"].size else None
        p = A.shape[1]
        if lo is not None and len(lo) != p:
            err("fit", "Lower به شمار ضرایب است")
        if hi is not None and len(hi) != p:
            err("fit", "Upper به شمار ضرایب است")
        if lo is not None and hi is not None \
                and np.any(lo > hi):
            err("fit", "Lower از Upper بزرگ‌تر نیست")
        robust = opts.get("Robust", "Off")
        rw = np.ones_like(y)
        coef = None
        for _ in range(100 if robust != "Off" else 1):
            sw = np.sqrt(w * rw)
            Aw, yw = A * sw[:, None], target * sw
            if lo is None and hi is None:
                new, *_ = np.linalg.lstsq(Aw, yw, rcond=None)
            else:
                new = _opt.lsq_linear(
                    Aw, yw,
                    bounds=(lo if lo is not None
                            else np.full(p, -np.inf),
                            hi if hi is not None
                            else np.full(p, np.inf))).x
            if coef is not None and np.max(
                    np.abs(new - coef)) < 1e-12:
                coef = new
                break
            coef = new
            if robust != "Off":
                rw = robust_weights(y - (A @ coef + offset),
                                    robust)
        return coef, A, 1, 1

    def fit_nonlinear(spec, X, y, w, opts, prob):
        p = len(spec["coeffnames"])
        lo = default_lower(spec)
        hi = np.full(p, np.inf)
        if isinstance(opts.get("Lower"), np.ndarray) \
                and opts["Lower"].size:
            lo = vec("fit", opts["Lower"], "Lower")
            if len(lo) != p:
                err("fit", "Lower به شمار ضرایب است")
        if isinstance(opts.get("Upper"), np.ndarray) \
                and opts["Upper"].size:
            hi = vec("fit", opts["Upper"], "Upper")
            if len(hi) != p:
                err("fit", "Upper به شمار ضرایب است")
        if np.any(lo > hi):
            err("fit", "Lower از Upper بزرگ‌تر نیست")
        algo = opts.get("Algorithm", "Trust-Region")
        if algo == "Levenberg-Marquardt" and (
                np.any(np.isfinite(lo))
                or np.any(np.isfinite(hi))):
            err("fit", "Levenberg-Marquardt کران نمی‌گیرد؛ "
                "Trust-Region را برگزین")
        if isinstance(opts.get("StartPoint"), np.ndarray) \
                and opts["StartPoint"].size:
            start = vec("fit", opts["StartPoint"], "StartPoint")
            if len(start) != p:
                err("fit", "StartPoint به شمار ضرایب است")
            starts = [start]
        else:
            starts = start_candidates(spec, X, y)
        tol_fun = float(np.asarray(opts.get(
            "TolFun", scal(1e-6))).ravel()[0])
        tol_x = float(np.asarray(opts.get(
            "TolX", scal(1e-6))).ravel()[0])
        max_nfev = int(float(np.asarray(opts.get(
            "MaxFunEvals", scal(600))).ravel()[0]))
        robust = opts.get("Robust", "Off")
        rw = np.ones_like(y)
        best = None
        for outer in range(30 if robust != "Off" else 1):
            sw = np.sqrt(w * rw)

            def resid(c):
                r = (model_eval(spec, c, X, prob) - y) * sw
                return np.where(np.isfinite(r), r, 1e100)

            best = None
            for s0 in starts:
                s0 = np.clip(s0, np.where(
                    np.isfinite(lo), lo + 1e-12, -np.inf),
                    np.where(np.isfinite(hi), hi - 1e-12,
                             np.inf))
                s0 = np.where(np.isfinite(s0), s0, 0.0)
                try:
                    if algo == "Levenberg-Marquardt":
                        res = _opt.least_squares(
                            resid, s0, method="lm",
                            xtol=min(tol_x, 1e-14),
                            ftol=min(tol_fun, 1e-14),
                            gtol=1e-14, max_nfev=max_nfev,
                            x_scale='jac')
                    else:
                        res = _opt.least_squares(
                            resid, s0, bounds=(lo, hi),
                            xtol=min(tol_x, 1e-14),
                            ftol=min(tol_fun, 1e-14),
                            gtol=1e-14, max_nfev=max_nfev,
                            x_scale='jac')
                except Exception:
                    continue
                cost = float(np.sum(res.fun ** 2))
                if best is None or cost < best[0]:
                    best = (cost, res)
            if best is None:
                err("fit", "برازش غیرخطی همگرا نشد")
            if not np.any(np.isfinite(lo)) \
                    and not np.any(np.isfinite(hi)) \
                    and len(y) >= p:
                try:
                    polished = _opt.least_squares(
                        resid, best[1].x, method="lm",
                        xtol=1e-15, ftol=1e-15, gtol=1e-15,
                        max_nfev=max_nfev)
                    pcost = float(np.sum(polished.fun ** 2))
                    if pcost <= best[0]:
                        best = (pcost, polished)
                except Exception:
                    pass
            coef = best[1].x
            if robust == "Off":
                break
            new_rw = robust_weights(
                y - model_eval(spec, coef, X, prob), robust)
            if np.max(np.abs(new_rw - rw)) < 1e-10:
                rw = new_rw
                break
            rw = new_rw
            starts = [coef]
        res = best[1]
        return coef, int(getattr(res, "njev", 0) or 0), \
            int(res.nfev), (1 if res.status > 0 else 0)

    def canonical_terms(spec, coef):
        coef = np.asarray(coef, dtype=float).copy()
        if spec["type"] == "exp2" and coef[1] < coef[3]:
            coef = coef[[2, 3, 0, 1]]
        elif spec["category"] in ("gaussian", "sin"):
            k = len(coef) // 3
            order = np.argsort([coef[3 * i + 1]
                                for i in range(k)])
            coef = np.concatenate(
                [coef[3 * i:3 * i + 3] for i in order])
        return coef

    def jacobian(spec, coef, X, prob):
        p = len(coef)
        if spec["kind"] == "linear":
            A, _ = design(spec, X, prob)
            return A
        J = np.empty((X.shape[0], p))
        for k in range(p):
            h = 1e-6 * max(1.0, abs(coef[k]))
            cp = coef.copy()
            cm = coef.copy()
            cp[k] += h
            cm[k] -= h
            J[:, k] = (model_eval(spec, cp, X, prob)
                       - model_eval(spec, cm, X, prob)) / (2 * h)
        return J

    # ---------- nonparametric evaluation ----------

    def aggregate_curve(x, y, w):
        order = np.argsort(x, kind="stable")
        xs, ys, ws = x[order], y[order], w[order]
        ux, inv = np.unique(xs, return_inverse=True)
        vals = np.zeros(len(ux))
        for i in range(len(ux)):
            m = inv == i
            vals[i] = np.average(ys[m], weights=ws[m]) \
                if ws[m].sum() > 0 else np.mean(ys[m])
        return ux, vals

    def spline_obj(kind, breaks, values, w_agg=None,
                   smoothing=None, n_obs=None, y_var=None):
        if kind == "pchipinterp":
            return _interp.PchipInterpolator(
                breaks, values, extrapolate=True)
        if kind in ("cubicinterp", "cubicspline"):
            return _interp.CubicSpline(
                breaks, values, bc_type="not-a-knot",
                extrapolate=True)
        if kind == "smoothingspline":
            p = 0.999 if smoothing is None else smoothing
            if p >= 1:
                s = 0.0
            elif p <= 0:
                s = 1e30
            else:
                n = n_obs or len(breaks)
                var = y_var if y_var is not None \
                    else np.var(values)
                s = ((1 - p) / p) * n * max(var, 1e-30)
            return _interp.UnivariateSpline(
                breaks, values, w=w_agg, s=s, k=3, ext=0)
        return None

    def eval_nonparam(spec, data, Xq):
        """data: dict with breaks/values/xdata/ydata/span etc.
        Xq normalized predictors."""
        t = spec["type"]
        if not spec["surface"]:
            xq = Xq[:, 0]
            breaks, values = data["breaks"], data["values"]
            if t == "linearinterp":
                out = np.interp(xq, breaks, values)
                left = xq < breaks[0]
                right = xq > breaks[-1]
                if len(breaks) > 1:
                    sl = (values[1] - values[0]) \
                        / (breaks[1] - breaks[0])
                    sr = (values[-1] - values[-2]) \
                        / (breaks[-1] - breaks[-2])
                    out = np.where(left, values[0]
                                   + sl * (xq - breaks[0]), out)
                    out = np.where(right, values[-1]
                                   + sr * (xq - breaks[-1]), out)
                return out
            if t == "nearestinterp":
                idx = np.abs(xq[:, None]
                             - breaks[None, :]).argmin(axis=1)
                return values[idx]
            sp = spline_obj(t, breaks, values,
                            data.get("w_agg"),
                            data.get("smoothing"),
                            data.get("n_obs"),
                            data.get("y_var"))
            return np.asarray(sp(xq), dtype=float)
        # surface
        pts, z = data["xdata_norm"], data["ydata"]
        if t in ("lowess", "loess"):
            deg = 1 if t == "lowess" else 2
            span = data.get("span") or 0.25
            robust = data.get("robust", "Off")
            out = np.empty(Xq.shape[0])
            terms = [(a, tot - a) for tot in range(deg + 1)
                     for a in range(tot, -1, -1)]
            for qi in range(Xq.shape[0]):
                q = Xq[qi]
                d = np.sqrt(np.sum((pts - q) ** 2, axis=1))
                k = max(int(math.ceil(span * len(z))),
                        len(terms) + 2)
                k = min(k, len(z))
                hband = np.sort(d)[k - 1]
                if hband <= 0:
                    out[qi] = z[np.argmin(d)]
                    continue
                u = np.clip(d / hband, 0, 1)
                wloc = (1 - u ** 3) ** 3
                A = np.column_stack([
                    (pts[:, 0] - q[0]) ** a
                    * (pts[:, 1] - q[1]) ** b
                    for a, b in terms])
                rw = np.ones_like(z)
                coef = None
                for _ in range(30 if robust != "Off" else 1):
                    sw = np.sqrt(wloc * rw
                                 * data.get("weights",
                                            np.ones_like(z)))
                    coef, *_ = np.linalg.lstsq(
                        A * sw[:, None], z * sw, rcond=None)
                    if robust == "Off":
                        break
                    rw = robust_weights(z - A @ coef, robust)
                out[qi] = coef[0]
            return out
        if t == "linearinterp":
            f = _interp.LinearNDInterpolator(pts, z)
            out = f(Xq)
            # nearest fill outside convex hull (pinned)
            nan_m = ~np.isfinite(out)
            if np.any(nan_m):
                nf = _interp.NearestNDInterpolator(pts, z)
                out[nan_m] = nf(Xq[nan_m])
            return out
        if t == "nearestinterp":
            return _interp.NearestNDInterpolator(pts, z)(Xq)
        if t == "cubicinterp":
            f = _interp.CloughTocher2DInterpolator(pts, z)
            out = f(Xq)
            nan_m = ~np.isfinite(out)
            if np.any(nan_m):
                nf = _interp.NearestNDInterpolator(pts, z)
                out[nan_m] = nf(Xq[nan_m])
            return out
        err("fit", f"مدل '{t}' پشتیبانی نمی‌شود")

    # ---------- fit ----------

    def gof_dict(y, yhat, p):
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

    def b_fit(it, args):
        name = "fit"
        if len(args) < 3:
            err(name, "fit(x,y,fitType) می‌خواهد")
        # surface form fit(x,y,z,fitType,...)
        surface_xyz = False
        if len(args) >= 4 and text_of(args[3]) is not None \
                and not is_struct(args[2]):
            maybe = library_spec(text_of(args[3]) or "")
            if maybe is not None and maybe["surface"]:
                surface_xyz = True
        if surface_xyz:
            xa = vec(name, args[0], "x")
            ya = vec(name, args[1], "y")
            z = vec(name, args[2], "z")
            if not (len(xa) == len(ya) == len(z)):
                err(name, "x و y و z هم‌طول‌اند")
            X = np.column_stack([xa, ya])
            y = z
            type_arg = args[3]
            rest = list(args[4:])
        else:
            y = vec(name, args[1], "y")
            xa = num(name, args[0], "x")
            if xa.ndim == 2 and xa.shape[1] == 2 \
                    and xa.shape[0] == len(y) \
                    and xa.shape[0] != 1:
                X = xa.astype(float)
            elif min(xa.shape) == 1 and xa.size == len(y):
                X = xa.ravel().reshape(-1, 1).astype(float)
            else:
                err(name, "x بردار هم‌طول y یا ماتریس [x y] "
                    "هم‌سطر z است")
            type_arg = args[2]
            rest = list(args[3:])
        # model spec + base options
        ft_options = None
        if is_struct(type_arg):
            spec = spec_from_struct(name, type_arg)
            d = type_arg.data[0][0]
            if "options" in d and is_options_struct(d["options"]):
                ft_options = options_dict_from_struct(
                    name, d["options"])
        else:
            t = text_of(type_arg)
            if t is None:
                err(name, "fitType نام مدل کتابخانه‌ای یا شیء "
                    "fittype است")
            spec = library_spec(t)
            if spec is None:
                err(name, f"مدل '{t}' شناخته نیست؛ عبارت "
                    "سفارشی را با fittype بساز")
        if X.shape[1] == 2 and spec["type"] in INTERP_SURF:
            spec = dict(spec, surface=True)
        if spec["type"] in INTERP_UNSUPPORTED:
            err(name, f"مدل '{spec['type']}' پشتیبانی نمی‌شود")
        if spec["surface"] and X.shape[1] != 2:
            err(name, f"مدل '{spec['type']}' سطحی است و "
                "fit([x y],z,...) می‌خواهد")
        if not spec["surface"] and X.shape[1] != 1:
            err(name, f"مدل '{spec['type']}' منحنی است و x "
                "بردار می‌خواهد")
        kind = options_kind_of_spec(spec)
        opts = ft_options if ft_options is not None \
            else default_options(kind, spec)
        if KIND_OF_METHOD[opts["Method"].lower()] == "base":
            fresh = default_options(kind, spec)
            for f in ("Normalize", "Exclude", "Weights"):
                fresh[f] = opts[f]
            opts = fresh
        elif KIND_OF_METHOD[opts["Method"].lower()] != kind:
            err(name, "Method گزینه‌ها با مدل نمی‌خواند")
        # rest: options struct and/or name-values
        if rest and is_options_struct(rest[0]):
            given = options_dict_from_struct(name, rest[0])
            rest = rest[1:]
            if KIND_OF_METHOD[given["Method"].lower()] == "base":
                for f in ("Normalize", "Exclude", "Weights"):
                    opts[f] = given[f]
            elif given["Method"] == opts["Method"]:
                for f, v in given.items():
                    if f != "Method":
                        opts[f] = v
            else:
                err(name, "Method گزینه‌ها با مدل نمی‌خواند")
        if rest:
            updates = parse_name_values(name, rest,
                                        ALL_OPT_NAMES)
            opts = apply_options(name, opts, updates)
        if isinstance(opts.get("ConstraintPoints"), np.ndarray) \
                and opts["ConstraintPoints"].size:
            err(name, "ConstraintPoints پشتیبانی نمی‌شود")
        if kind == "linear" and isinstance(
                opts.get("StartPoint"), np.ndarray) \
                and opts["StartPoint"].size:
            err(name, "StartPoint فقط برای مدل غیرخطی است")
        # problem values
        prob = np.empty(0)
        if spec["problem"]:
            if "Problem" not in opts:
                err(name, "مدل پارامتر problem دارد؛ "
                    "'problem' را بده")
            prob = vec(name, opts["Problem"], "problem")
            if len(prob) != len(spec["problem"]):
                err(name, "problem به شمار پارامترهای problem "
                    "است")
        # weights / exclude / finite rows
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
        # normalize
        normalize = opts.get("Normalize", "off")
        if normalize == "on":
            center = np.mean(X, axis=0)
            scale = np.std(X, axis=0, ddof=1) if len(y) > 1 \
                else np.ones(X.shape[1])
            scale = np.where(scale > 0, scale, 1.0)
        else:
            center = np.zeros(X.shape[1])
            scale = np.ones(X.shape[1])
        Xn = (X - center) / scale
        p = len(spec["coeffnames"])
        coef = np.empty(0)
        breaks = values = w_agg = None
        smoothing = None
        span = None
        iterations = func_count = 0
        exitflag = 1
        if kind in ("linear", "nonlinear"):
            if np.any(~np.isfinite(
                    model_eval(spec, np.ones(p), Xn,
                               prob if len(prob) else
                               np.ones(len(spec["problem"])))
                    )) and spec["type"] in (
                    "log", "log10", "log2", "power1",
                    "power2", "weibull", "logistic4"):
                pass  # domain checked through residuals below
            if kind == "linear":
                coef, A, iterations, func_count = fit_linear(
                    spec, Xn, y, w, opts, prob)
                yhat = model_eval(spec, coef, Xn, prob)
                J = A
                algorithm = "QR factorization and solve"
            else:
                coef, iterations, func_count, exitflag = \
                    fit_nonlinear(spec, Xn, y, w, opts, prob)
                coef = canonical_terms(spec, coef)
                yhat = model_eval(spec, coef, Xn, prob)
                J = jacobian(spec, coef, Xn, prob)
                algorithm = opts.get("Algorithm",
                                     "Trust-Region")
            if np.any(~np.isfinite(yhat)):
                err(name, "مدل در داده مقدار متناهی نمی‌دهد؛ "
                    "دامنهٔ x را بنگر")
        else:
            robust = opts.get("Robust", "Off")
            if kind == "interp" and robust not in (None, "Off"):
                err(name, "درون‌یاب Robust نمی‌گیرد")
            data = {"weights": w, "robust": robust or "Off",
                    "ydata": y, "xdata_norm": Xn,
                    "n_obs": len(y), "y_var": float(np.var(y))}
            if not spec["surface"]:
                breaks, values = aggregate_curve(
                    Xn[:, 0], y, w)
                # aggregated weights for smoothing spline
                order = np.argsort(Xn[:, 0], kind="stable")
                _, inv = np.unique(Xn[order, 0],
                                   return_inverse=True)
                w_agg = np.zeros(len(breaks))
                for i in range(len(breaks)):
                    w_agg[i] = math.sqrt(
                        max(w[order][inv == i].sum(), 1e-30))
                if len(breaks) < 2:
                    err(name, "درون‌یابی دست‌کم دو x متمایز "
                        "می‌خواهد")
                if isinstance(opts.get("SmoothingParam"),
                              np.ndarray) \
                        and opts["SmoothingParam"].size:
                    smoothing = float(
                        opts["SmoothingParam"].ravel()[0])
                data.update(breaks=breaks, values=values,
                            w_agg=w_agg, smoothing=smoothing)
            else:
                if isinstance(opts.get("Span"), np.ndarray) \
                        and opts["Span"].size:
                    span = float(opts["Span"].ravel()[0])
                data["span"] = span
            yhat = eval_nonparam(spec, data, Xn)
            J = empty()
            algorithm = METHOD_OF_KIND[kind]
            iterations = func_count = 1
        gof, residuals = gof_dict(y, yhat, p)
        indep, depend = spec_indep_depend(spec)
        if spec["type"] == "custom":
            indep, depend = spec["independent"], \
                spec["dependent"]
        fit_obj = struct_of({
            "type": spec["type"],
            "category": spec["category"],
            "formula": spec["formula"],
            "coeffnames": cell_col(spec["coeffnames"]),
            "coefficients": row(coef),
            "independent": cell_col(indep),
            "dependent": cell_col(depend),
            "problem": cell_col(spec["problem"]),
            "probvalues": row(prob),
            "islinear": np.array([[kind == "linear"]]),
            "numcoeffs": scal(p),
            "normalize": normalize,
            "center": row(center),
            "scale": row(scale),
            "xdata": X,
            "ydata": colv(y),
            "weights": colv(w),
            "residuals": colv(residuals),
            "jacobian": J,
            "sse": gof["sse"], "rsquare": gof["rsquare"],
            "dfe": gof["dfe"],
            "adjrsquare": gof["adjrsquare"],
            "rmse": gof["rmse"],
            "breaks": row(breaks) if breaks is not None
            else empty(),
            "values": row(values) if values is not None
            else empty(),
            "smoothingparam": scal(smoothing)
            if smoothing is not None else empty(),
            "span": scal(span) if span is not None else empty(),
            "options": struct_of(
                {k: v for k, v in opts.items()
                 if k != "Problem"}),
        })
        output = struct_of({
            "numobs": scal(len(y)),
            "numparam": scal(p),
            "residuals": colv(residuals),
            "Jacobian": J,
            "exitflag": scal(exitflag),
            "algorithm": algorithm,
            "iterations": scal(iterations),
            "funcCount": scal(func_count),
            "message": "",
        })
        return multi_out(it, [fit_obj, struct_of(gof), output])

    # ---------- accessors / evaluation ----------

    def fit_data(name, v):
        if not is_struct(v) or "type" not in v.fields:
            err(name, "شیء cfit یا sfit یا fittype می‌خواهد")
        return v.data[0][0]

    def require_fit(name, v):
        d = fit_data(name, v)
        if "coefficients" not in d:
            err(name, "شیء برازش‌یافته cfit یا sfit می‌خواهد، "
                "نه fittype")
        return d

    def b_coeffvalues(it, args):
        if len(args) != 1:
            err("coeffvalues", "coeffvalues(fitobject) می‌خواهد")
        d = require_fit("coeffvalues", args[0])
        return np.asarray(d["coefficients"], dtype=float)

    def make_cell_accessor(field, fit_only=False):
        def fn(it, args):
            nm = field
            if len(args) != 1:
                err(nm, f"{nm}(object) می‌خواهد")
            d = require_fit(nm, args[0]) if fit_only \
                else fit_data(nm, args[0])
            spec = spec_from_struct(nm, args[0])
            if field == "coeffnames":
                return cell_col(spec["coeffnames"])
            if field == "probnames":
                return cell_col(spec["problem"])
            if field == "indepnames":
                indep, _ = spec_indep_depend(spec)
                return cell_col(spec.get("independent", indep)
                                if spec["type"] == "custom"
                                else indep)
            if field == "dependnames":
                _, depend = spec_indep_depend(spec)
                return cell_col(spec.get("dependent", depend)
                                if spec["type"] == "custom"
                                else depend)
            if field == "argnames":
                indep, _ = spec_indep_depend(spec)
                if spec["type"] == "custom":
                    indep = spec["independent"]
                return cell_col(spec["coeffnames"]
                                + spec["problem"] + indep)
            err(nm, "ناشناخته")
        return fn

    def b_formula(it, args):
        if len(args) != 1:
            err("formula", "formula(object) می‌خواهد")
        d = fit_data("formula", args[0])
        spec = spec_from_struct("formula", args[0])
        return spec["formula"]

    def b_category(it, args):
        if len(args) != 1:
            err("category", "category(object) می‌خواهد")
        fit_data("category", args[0])
        return spec_from_struct("category", args[0])["category"]

    def b_numcoeffs(it, args):
        if len(args) != 1:
            err("numcoeffs", "numcoeffs(object) می‌خواهد")
        fit_data("numcoeffs", args[0])
        spec = spec_from_struct("numcoeffs", args[0])
        return scal(len(spec["coeffnames"]))

    def b_islinear(it, args):
        if len(args) != 1:
            err("islinear", "islinear(object) می‌خواهد")
        fit_data("islinear", args[0])
        spec = spec_from_struct("islinear", args[0])
        return np.array([[spec["kind"] == "linear"]])

    def b_probvalues(it, args):
        if len(args) != 1:
            err("probvalues", "probvalues(fitobject) می‌خواهد")
        d = fit_data("probvalues", args[0])
        if "probvalues" not in d:
            return empty()
        return np.asarray(d["probvalues"], dtype=float)

    def b_setoptions(it, args):
        name = "setoptions"
        if len(args) < 2:
            err(name, "setoptions(fittype,options) یا "
                "setoptions(fittype,Name,Value) می‌خواهد")
        obj = args[0]
        d = fit_data(name, obj)
        spec = spec_from_struct(name, obj)
        if "options" in d and is_options_struct(d["options"]):
            base = options_dict_from_struct(name, d["options"])
        else:
            base = default_options(options_kind_of_spec(spec),
                                   spec)
        rest = list(args[1:])
        if len(rest) == 1 and is_options_struct(rest[0]):
            given = options_dict_from_struct(name, rest[0])
            if KIND_OF_METHOD[given["Method"].lower()] == "base":
                for f in ("Normalize", "Exclude", "Weights"):
                    base[f] = given[f]
            elif given["Method"] == base["Method"]:
                for f, v in given.items():
                    if f != "Method":
                        base[f] = v
            else:
                err(name, "Method گزینه‌ها با مدل نمی‌خواند")
        else:
            updates = parse_name_values(name, rest,
                                        ALL_OPT_NAMES)
            base = apply_options(name, base, updates)
        new = dict(d)
        new["options"] = struct_of(
            {k: v for k, v in base.items() if k != "Problem"})
        return StructArray(list(obj.fields), [[new]])

    def eval_fit(name, d, spec, X):
        """X original predictors (n,d); returns yhat."""
        center = np.asarray(d["center"], dtype=float).ravel()
        scale = np.asarray(d["scale"], dtype=float).ravel()
        Xn = (X - center) / scale
        kind = spec["kind"]
        if kind in ("linear", "nonlinear"):
            coef = np.asarray(d["coefficients"],
                              dtype=float).ravel()
            prob = np.asarray(d["probvalues"],
                              dtype=float).ravel()
            return model_eval(spec, coef, Xn, prob)
        y = np.asarray(d["ydata"], dtype=float).ravel()
        w = np.asarray(d["weights"], dtype=float).ravel()
        xdata = np.asarray(d["xdata"], dtype=float)
        data = {"weights": w, "ydata": y,
                "xdata_norm": (xdata - center) / scale,
                "n_obs": len(y), "y_var": float(np.var(y)),
                "robust": "Off"}
        if "options" in d and is_options_struct(d["options"]):
            od = d["options"].data[0][0]
            if "Robust" in od:
                data["robust"] = text_of(od["Robust"]) or "Off"
        if not spec["surface"]:
            breaks = np.asarray(d["breaks"], dtype=float).ravel()
            values = np.asarray(d["values"], dtype=float).ravel()
            # aggregated weights (smoothing spline rebuild)
            xn = data["xdata_norm"][:, 0]
            order = np.argsort(xn, kind="stable")
            _, inv = np.unique(xn[order], return_inverse=True)
            w_agg = np.zeros(len(breaks))
            for i in range(len(breaks)):
                w_agg[i] = math.sqrt(
                    max(w[order][inv == i].sum(), 1e-30))
            smoothing = None
            if isinstance(d.get("smoothingparam"), np.ndarray) \
                    and d["smoothingparam"].size:
                smoothing = float(d["smoothingparam"].ravel()[0])
            data.update(breaks=breaks, values=values,
                        w_agg=w_agg, smoothing=smoothing)
        else:
            span = None
            if isinstance(d.get("span"), np.ndarray) \
                    and d["span"].size:
                span = float(d["span"].ravel()[0])
            data["span"] = span
        return eval_nonparam(spec, data, Xn)

    def parse_query(name, spec, args, start):
        """Predictor args -> (X, shape). Curve: one vector;
        surface: x,y vectors or [x y] matrix."""
        if not spec["surface"]:
            if len(args) <= start:
                err(name, "نقطهٔ پرسش x می‌خواهد")
            a = num(name, args[start], "x")
            return a.ravel().reshape(-1, 1), a.shape, start + 1
        if len(args) > start + 1:
            a = num(name, args[start], "x")
            b = num(name, args[start + 1], "y")
            if a.shape != b.shape:
                # allow [x y] matrix + extra? no
                err(name, "x و y هم‌اندازه‌اند")
            return np.column_stack([a.ravel(), b.ravel()]), \
                a.shape, start + 2
        a = num(name, args[start], "x")
        if a.ndim == 2 and a.shape[1] == 2:
            return a.astype(float), (a.shape[0], 1), start + 1
        err(name, "برای سطح x و y یا ماتریس [x y] می‌خواهد")

    def cov_unit(name, d, spec):
        J = np.asarray(d["jacobian"], dtype=float)
        if J.size == 0:
            err(name, "برای مدل ناپارامتریک بازهٔ اطمینان "
                "نیست")
        dfe = float(np.asarray(d["dfe"]).ravel()[0])
        sse = float(np.asarray(d["sse"]).ravel()[0])
        mse = sse / dfe if dfe > 0 else float("nan")
        return np.linalg.pinv(J.T @ J), mse, dfe

    def b_confint(it, args):
        name = "confint"
        if not 1 <= len(args) <= 2:
            err(name, "confint(fitobject,level) می‌خواهد")
        d = require_fit(name, args[0])
        spec = spec_from_struct(name, args[0])
        level = scalar_num(name, args[1], "level") \
            if len(args) == 2 else 0.95
        if not 0 < level < 1:
            err(name, "level میان 0 و 1 است")
        coef = np.asarray(d["coefficients"], dtype=float).ravel()
        if spec["kind"] not in ("linear", "nonlinear"):
            err(name, "برای مدل ناپارامتریک confint نیست")
        cov, mse, dfe = cov_unit(name, d, spec)
        if dfe <= 0 or not np.isfinite(mse):
            return np.full((len(coef), 2), np.nan)
        tcrit = _stats.t.ppf((1 + level) / 2, dfe)
        se = np.sqrt(np.maximum(np.diag(cov), 0) * mse)
        return np.column_stack([coef - tcrit * se,
                                coef + tcrit * se])

    def b_predint(it, args):
        name = "predint"
        if len(args) < 2:
            err(name, "predint(fitobject,x,level,interval,"
                "simopt) می‌خواهد")
        d = require_fit(name, args[0])
        spec = spec_from_struct(name, args[0])
        if spec["kind"] not in ("linear", "nonlinear"):
            err(name, "برای مدل ناپارامتریک predint نیست")
        X, shape, nxt = parse_query(name, spec, args, 1)
        rest = list(args[nxt:])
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
                    simopt = on_off(name, rest[i + 1], "simopt")
                i += 2
            else:
                pos.append(rest[i])
                i += 1
        if len(pos) > 3:
            err(name, "predint حداکثر level و interval و "
                "simopt می‌گیرد")
        if len(pos) >= 1:
            level = scalar_num(name, pos[0], "level")
        if len(pos) >= 2:
            interval = (text_of(pos[1]) or "").strip().lower()
        if len(pos) >= 3:
            simopt = on_off(name, pos[2], "simopt")
        if not 0 < level < 1:
            err(name, "level میان 0 و 1 است")
        if interval not in ("observation", "functional"):
            err(name, "interval برابر 'observation' یا "
                "'functional' است")
        coef = np.asarray(d["coefficients"], dtype=float).ravel()
        prob = np.asarray(d["probvalues"], dtype=float).ravel()
        center = np.asarray(d["center"], dtype=float).ravel()
        scale = np.asarray(d["scale"], dtype=float).ravel()
        Xn = (X - center) / scale
        yhat = model_eval(spec, coef, Xn, prob)
        # gradient wrt coefficients
        p = len(coef)
        G = np.empty((X.shape[0], p))
        if spec["kind"] == "linear":
            G, _ = design(spec, Xn, prob)
        else:
            for k in range(p):
                h = 1e-6 * max(1.0, abs(coef[k]))
                cp, cm = coef.copy(), coef.copy()
                cp[k] += h
                cm[k] -= h
                G[:, k] = (model_eval(spec, cp, Xn, prob)
                           - model_eval(spec, cm, Xn, prob)) \
                    / (2 * h)
        cov, mse, dfe = cov_unit(name, d, spec)
        if dfe <= 0 or not np.isfinite(mse):
            return np.full((X.shape[0], 2), np.nan)
        var = mse * np.einsum("ij,jk,ik->i", G, cov, G)
        if interval == "observation":
            var = var + mse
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
        name = "differentiate"
        if len(args) < 2:
            err(name, "differentiate(fitobject,x) می‌خواهد")
        d = require_fit(name, args[0])
        spec = spec_from_struct(name, args[0])
        X, shape, nxt = parse_query(name, spec, args, 1)
        if nxt != len(args):
            err(name, "differentiate ورودی اضافی نمی‌گیرد")
        if spec["surface"]:
            outs = []
            for dim in range(2):
                h = 1e-6 * (1 + np.abs(X[:, dim]))
                Xp, Xm = X.copy(), X.copy()
                Xp[:, dim] += h
                Xm[:, dim] -= h
                outs.append(((eval_fit(name, d, spec, Xp)
                              - eval_fit(name, d, spec, Xm))
                             / (2 * h)).reshape(shape))
            return multi_out(it, outs)
        x = X[:, 0]
        # analytic derivative for polynomial / log models
        coef = np.asarray(d["coefficients"], dtype=float).ravel()
        center = float(np.asarray(d["center"]).ravel()[0])
        scale = float(np.asarray(d["scale"]).ravel()[0])
        z = (x - center) / scale
        if spec["category"] == "polynomial" \
                and not spec["surface"]:
            d1 = np.polyval(np.polyder(coef), z) / scale
            d2 = np.polyval(np.polyder(np.polyder(coef)), z) \
                / scale ** 2
            return multi_out(it, [d1.reshape(shape),
                                  d2.reshape(shape)])
        if spec["type"] in ("log", "log10", "log2"):
            base = {"log": 1.0, "log10": math.log(10),
                    "log2": math.log(2)}[spec["type"]]
            d1 = coef[0] / (z * base) / scale
            d2 = -coef[0] / (z ** 2 * base) / scale ** 2
            return multi_out(it, [d1.reshape(shape),
                                  d2.reshape(shape)])
        if spec["kind"] in ("interp", "spline") \
                and spec["type"] not in ("linearinterp",
                                         "nearestinterp"):
            breaks = np.asarray(d["breaks"], dtype=float).ravel()
            values = np.asarray(d["values"], dtype=float).ravel()
            smoothing = None
            if isinstance(d.get("smoothingparam"), np.ndarray) \
                    and d["smoothingparam"].size:
                smoothing = float(d["smoothingparam"].ravel()[0])
            y = np.asarray(d["ydata"], dtype=float).ravel()
            w = np.asarray(d["weights"], dtype=float).ravel()
            xn = (np.asarray(d["xdata"], dtype=float).ravel()
                  - center) / scale
            order = np.argsort(xn, kind="stable")
            _, inv = np.unique(xn[order], return_inverse=True)
            w_agg = np.array([math.sqrt(max(
                w[order][inv == i].sum(), 1e-30))
                for i in range(len(breaks))])
            sp = spline_obj(spec["type"], breaks, values,
                            w_agg, smoothing, len(y),
                            float(np.var(y)))
            d1 = np.asarray(sp.derivative(1)(z)) / scale
            d2 = np.asarray(sp.derivative(2)(z)) / scale ** 2
            return multi_out(it, [d1.reshape(shape),
                                  d2.reshape(shape)])
        if spec["type"] == "linearinterp":
            breaks = np.asarray(d["breaks"], dtype=float).ravel()
            values = np.asarray(d["values"], dtype=float).ravel()
            idx = np.clip(np.searchsorted(breaks, z) - 1,
                          0, len(breaks) - 2)
            d1 = (values[idx + 1] - values[idx]) \
                / (breaks[idx + 1] - breaks[idx]) / scale
            return multi_out(it, [d1.reshape(shape),
                                  np.zeros(shape)])
        if spec["type"] == "nearestinterp":
            return multi_out(it, [np.zeros(shape),
                                  np.zeros(shape)])
        # generic central differences with Richardson for d2
        def f_at(xx):
            return eval_fit(name, d, spec,
                            xx.reshape(-1, 1))
        h = 1e-6 * (1 + np.abs(x))
        d1 = (f_at(x + h) - f_at(x - h)) / (2 * h)
        d2s = []
        for hh in (1e-3, 5e-4, 2.5e-4):
            h2 = hh * (1 + np.abs(x))
            d2s.append((f_at(x + h2) - 2 * f_at(x)
                        + f_at(x - h2)) / h2 ** 2)
        d2 = (16 * d2s[2] - 20 * d2s[1] + 5 * d2s[0]) / 1.0
        # Richardson weights for h, h/2, h/4 (error h^2, h^4):
        d2 = (64 * d2s[2] - 20 * d2s[1] + d2s[0]) / 45.0
        return multi_out(it, [d1.reshape(shape),
                              d2.reshape(shape)])

    def b_integrate(it, args):
        name = "integrate"
        if len(args) != 3:
            err(name, "integrate(fitobject,x,x0) می‌خواهد")
        d = require_fit(name, args[0])
        spec = spec_from_struct(name, args[0])
        if spec["surface"]:
            err(name, "integrate برای cfit است؛ برای sfit "
                "quad2d لازم است")
        a = num(name, args[1], "x")
        x = a.ravel()
        x0 = scalar_num(name, args[2], "x0")
        center = float(np.asarray(d["center"]).ravel()[0])
        scale = float(np.asarray(d["scale"]).ravel()[0])
        coef = np.asarray(d["coefficients"], dtype=float).ravel()
        if spec["category"] == "polynomial":
            anti = np.polyint(coef)
            out = scale * (np.polyval(anti, (x - center) / scale)
                           - np.polyval(anti,
                                        (x0 - center) / scale))
            return out.reshape(a.shape)
        if spec["kind"] in ("interp", "spline"):
            breaks = np.asarray(d["breaks"], dtype=float).ravel()
            values = np.asarray(d["values"], dtype=float).ravel()
            z = (x - center) / scale
            z0 = (x0 - center) / scale
            if spec["type"] == "linearinterp":
                def anti_lin(t):
                    # integral from breaks[0] to t (normalized)
                    tt = np.atleast_1d(t)
                    res = np.empty_like(tt)
                    for i, tv in enumerate(tt):
                        if tv <= breaks[0]:
                            sl = (values[1] - values[0]) / (
                                breaks[1] - breaks[0])
                            res[i] = values[0] * (tv - breaks[0]) \
                                + 0.5 * sl * (tv - breaks[0]) ** 2
                        elif tv >= breaks[-1]:
                            seg = np.sum(0.5 * (values[1:]
                                                + values[:-1])
                                         * np.diff(breaks))
                            sr = (values[-1] - values[-2]) / (
                                breaks[-1] - breaks[-2])
                            dt = tv - breaks[-1]
                            res[i] = seg + values[-1] * dt \
                                + 0.5 * sr * dt ** 2
                        else:
                            k = np.searchsorted(breaks, tv) - 1
                            seg = np.sum(0.5 * (
                                values[1:k + 1] + values[:k])
                                * np.diff(breaks[:k + 1]))
                            sl = (values[k + 1] - values[k]) / (
                                breaks[k + 1] - breaks[k])
                            dt = tv - breaks[k]
                            res[i] = seg + values[k] * dt \
                                + 0.5 * sl * dt ** 2
                    return res
                out = scale * (anti_lin(z) - anti_lin(
                    np.array([z0]))[0])
                return out.reshape(a.shape)
            if spec["type"] == "nearestinterp":
                edges = np.r_[-np.inf,
                              (breaks[1:] + breaks[:-1]) / 2,
                              np.inf]

                def anti_near(t):
                    tt = np.atleast_1d(t)
                    res = np.zeros_like(tt)
                    for i, tv in enumerate(tt):
                        lo = breaks[0]
                        if tv >= lo:
                            for k in range(len(breaks)):
                                seg_lo = max(edges[k], lo)
                                seg_hi = min(edges[k + 1], tv)
                                if seg_hi > seg_lo:
                                    res[i] += values[k] * (
                                        seg_hi - seg_lo)
                        else:
                            res[i] = values[0] * (tv - lo)
                    return res
                out = scale * (anti_near(z) - anti_near(
                    np.array([z0]))[0])
                return out.reshape(a.shape)
            smoothing = None
            if isinstance(d.get("smoothingparam"), np.ndarray) \
                    and d["smoothingparam"].size:
                smoothing = float(d["smoothingparam"].ravel()[0])
            y = np.asarray(d["ydata"], dtype=float).ravel()
            w = np.asarray(d["weights"], dtype=float).ravel()
            xn = (np.asarray(d["xdata"], dtype=float).ravel()
                  - center) / scale
            order = np.argsort(xn, kind="stable")
            _, inv = np.unique(xn[order], return_inverse=True)
            w_agg = np.array([math.sqrt(max(
                w[order][inv == i].sum(), 1e-30))
                for i in range(len(breaks))])
            sp = spline_obj(spec["type"], breaks, values,
                            w_agg, smoothing, len(y),
                            float(np.var(y)))
            anti = sp.antiderivative()
            out = scale * (np.asarray(anti(z))
                           - float(np.asarray(anti(z0))))
            return np.asarray(out).reshape(a.shape)
        out = np.empty_like(x)
        for i, xv in enumerate(x):
            val, _ = _integrate.quad(
                lambda t: float(eval_fit(
                    name, d, spec, np.array([[t]]))[0]),
                x0, xv, epsabs=1e-11, epsrel=1e-11, limit=200)
            out[i] = val
        return out.reshape(a.shape)

    # ---------- registration ----------

    S = {}

    def add(nm, fn, help_text, arity):
        S[nm] = (fn, help_text, arity, cat)

    add("fit", b_fit,
        "[fitobject,gof,output] = fit(x,y,fitType,Name,Value)\n"
        "برازش منحنی یا سطح: fitType نام مدل کتابخانه‌ای "
        "(poly1 تا poly9 و exp1 و exp2 و power1 و power2 و "
        "log و gauss1 تا gauss8 و sin1 تا sin8 و fourier1 تا "
        "fourier8 و ratij و weibull و logistic و gompertz و "
        "linearinterp و cubicinterp و pchipinterp و "
        "cubicspline و smoothingspline و برای سطح polyij و "
        "lowess و loess) یا شیء fittype است و خروجی ساختار "
        "cfit یا sfit و gof با sse و rsquare و dfe و "
        "adjrsquare و rmse و output است. گزینه‌ها: Normalize "
        "و Weights و Exclude و Robust و Lower و Upper و "
        "StartPoint و SmoothingParam و Span و problem.\n"
        "مثال: [f,g] = fit([1;2;3],[1;4;9],'poly2')", (-1, 3))
    add("fittype", b_fittype,
        "ft = fittype('poly2') یا fittype('a*exp(b*x)+c',"
        "'coefficients',{'a','b','c'},'independent','x',"
        "'problem','n','options',fo)\n"
        "نوع برازش کتابخانه‌ای یا عبارت سفارشی؛ خروجی "
        "ساختار با type و category و formula و coeffnames و "
        "independent و dependent و problem و islinear و "
        "options است.\n"
        "مثال: ft = fittype('a*sin(b*x)')", (-1, 1))
    add("fitoptions", b_fitoptions,
        "options = fitoptions('gauss2','Robust','Bisquare')\n"
        "گزینه‌های برازش: بی‌آرگومان پایه (Normalize و "
        "Exclude و Weights و Method برابر None)، با نام مدل "
        "پیش‌فرض همان روش، با شیء گزینه اصلاح یا ترکیب آن.\n"
        "مثال: o = fitoptions('poly3','Normalize','on')",
        (-1, 1))
    add("prepareCurveData", b_prepare_curve,
        "[xOut,yOut,wOut] = prepareCurveData(xIn,yIn,wIn)\n"
        "دادهٔ منحنی را ستونی می‌کند، NaN و Inf را حذف و "
        "بخش موهومی را کنار می‌گذارد؛ x تهی یعنی شاخص "
        "1 تا شمار y.\n"
        "مثال: [x,y] = prepareCurveData([1;2],[3;4])", (-1, 3))
    add("prepareSurfaceData", b_prepare_surface,
        "[xOut,yOut,zOut,wOut] = prepareSurfaceData(x,y,z,w)\n"
        "دادهٔ سطح را ستونی می‌کند (x و y بردار و z ماتریس "
        "meshgrid نیز پذیرفته است) و NaN و Inf را حذف "
        "می‌کند.\n"
        "مثال: [x,y,z] = prepareSurfaceData([1;2],[3;4],[5;6])", (-1, 4))
    add("excludedata", b_excludedata,
        "tf = excludedata(x,y,'box',[xmin xmax ymin ymax])\n"
        "ماسک منطقی داده‌های بیرون جعبه یا 'domain' یا "
        "'range' یا با 'indices' شاخص‌ها و ماسک.\n"
        "مثال: tf = excludedata([-3;0;3],[1;2;3],'domain',[-2 2])", (-1, 1))
    add("coeffvalues", b_coeffvalues,
        "values = coeffvalues(fitobject)\n"
        "مقادیر ضرایب برازش به صورت بردار سطری، به ترتیب "
        "coeffnames.\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); v = coeffvalues(f)", (-1, 1))
    add("coeffnames", make_cell_accessor("coeffnames"),
        "names = coeffnames(object)\n"
        "نام ضرایب cfit یا sfit یا fittype به صورت سلول "
        "ستونی.\nمثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); cn = coeffnames(f)", (-1, 1))
    add("formula", b_formula,
        "expr = formula(object)\n"
        "فرمول مدل برازش یا fittype به صورت رشته.\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); s = formula(f)", (-1, 1))
    add("confint", b_confint,
        "ci = confint(fitobject,level)\n"
        "بازهٔ اطمینان ضرایب با سطح level (پیش‌فرض 0.95)؛ "
        "خروجی ماتریس شمار ضرایب در 2 است.\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); ci = confint(f,0.95)", (-1, 1))
    add("predint", b_predint,
        "bounds = predint(fitobject,x,level,interval,simopt)\n"
        "بازهٔ پیش‌بینی در x؛ interval برابر 'observation' "
        "(پیش‌فرض) یا 'functional' و simopt برابر 'off' یا "
        "'on' است. برای سطح predint(sf,x,y,...).\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); b = predint(f,[1.5;2.5],0.95,'functional','off')",
        (-1, 1))
    add("differentiate", b_differentiate,
        "[d1,d2] = differentiate(fitobject,x)\n"
        "مشتق اول و دوم برازش در x؛ برای سطح "
        "[dzdx,dzdy] = differentiate(sf,x,y).\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); [d1,d2] = differentiate(f,[1;2])", (-1, 2))
    add("integrate", b_integrate,
        "q = integrate(fitobject,x,x0)\n"
        "انتگرال معین برازش منحنی از x0 تا هر عضو x.\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); q = integrate(f,[1;2],0)", (-1, 1))
    add("argnames", make_cell_accessor("argnames"),
        "names = argnames(object)\n"
        "نام همهٔ آرگومان‌ها: ضرایب و پارامترهای problem و "
        "متغیر مستقل، به صورت سلول ستونی.\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); an = argnames(f)", (-1, 1))
    add("category", b_category,
        "cat = category(object)\n"
        "ردهٔ مدل: polynomial یا exponential یا gaussian و "
        "مانند آن.\nمثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); c = category(f)", (-1, 1))
    add("numcoeffs", b_numcoeffs,
        "n = numcoeffs(object)\n"
        "شمار ضرایب مدل؛ برای درون‌یاب صفر است.\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); n = numcoeffs(f)", (-1, 1))
    add("islinear", b_islinear,
        "tf = islinear(object)\n"
        "مدل در ضرایب خطی است یا نه.\n"
        "مثال: tf = islinear(fittype('poly2'))", (-1, 1))
    add("setoptions", b_setoptions,
        "ft = setoptions(fittype,options) یا "
        "setoptions(fittype,Name,Value)\n"
        "گزینه‌های fittype یا شیء برازش را می‌نشاند و شیء "
        "تازه برمی‌گرداند.\n"
        "مثال: ft = setoptions(fittype('poly2'),'Normalize','on')", (-1, 1))
    add("probnames", make_cell_accessor("probnames"),
        "names = probnames(object)\n"
        "نام پارامترهای problem به صورت سلول ستونی.\n"
        "مثال: pn = probnames(fittype('poly2'))", (-1, 1))
    add("probvalues", b_probvalues,
        "values = probvalues(fitobject)\n"
        "مقادیر پارامترهای problem برازش.\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); pv = probvalues(f)", (-1, 1))
    add("indepnames", make_cell_accessor("indepnames"),
        "names = indepnames(object)\n"
        "نام متغیرهای مستقل به صورت سلول ستونی.\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); a = indepnames(f)", (-1, 1))
    add("dependnames", make_cell_accessor("dependnames"),
        "names = dependnames(object)\n"
        "نام متغیر وابسته به صورت سلول ستونی.\n"
        "مثال: f=fit([1;2;3;4],[1;4;9;16],'poly2'); b = dependnames(f)", (-1, 1))
    return S
