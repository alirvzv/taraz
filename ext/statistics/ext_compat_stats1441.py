# -*- coding: utf-8 -*-
"""Step 1441 (Lane 2, vertical toolbox depth): fitlm input-data
storage + dwtest(mdl).

Probe witness before this module: fitlm objects carried no
input data at all (mdl.InputData / mdl.Variables: field not in
struct), so the documented LinearModel-object form dwtest(mdl)
raised the named step-1420 error pointing at dwtest(r,x) --
the InputData gap named in steps 1403/1420/1434.  Guard:
tests/statistics/test_vertical1441.py, 48 cases, 9/48 before
(only the error/regression section) and 48/48 after.

Why the file name: ext modules load in basename order and
ext_compat* modules may override.  A plain ext_compat1441.py
sorts BEFORE ext_compat321.py, which owns fitlm and rebuilds
the model struct from scratch for every non-plain form
(Weights / RobustOpts / modelspec / Exclude / PredictorNames),
so an InputData field added underneath it would survive only
plain calls and dwtest(mdl) would still fail for the other
documented forms.  The _stats suffix sorts after the numbered
ext_compat modules (same device as ext_compat_wavelet1387),
so this wrapper sits on top of ext_compat321's fitlm and of
ext_vertical1420's dwtest, captures both as ORIG, and
delegates everything it does not change.  Auto-discovered
from ext/statistics/; no shared index edited; mr.py untouched.

Documented semantics added (MathWorks LinearModel / dwtest
pages; no MATLAB code copied):

- fitlm(X,y,...) now stores the input data on the model:
  Variables, a table created from X and y holding the rows
  actually used in the fit (excluded and missing rows are
  dropped, matching NumObservations), with default variable
  names {'x1',...,'xn','y'} or the PredictorNames / VarNames /
  ResponseName options; PredictorNames, ResponseName,
  VariableNames, NumPredictors and NumVariables alongside.
  InputData is stored as an alias of the same table: that is
  the name steps 1403/1420 gave this gap (it is the documented
  property name on distribution objects; on LinearModel the
  documented name is Variables, so both are present and
  Variables is primary).
- dwtest(mdl), dwtest(mdl,method), dwtest(mdl,method,tail):
  the LinearModel-object form, positional method ('exact'
  default below 400 observations, 'approximate' otherwise --
  the defaulting itself lives in the step-1420 residual form)
  and tail ('both'/'right'/'left'), returning [p,DW].  The
  design matrix is rebuilt from the stored Variables and the
  model's CoefficientNames ('(Intercept)', 'x1', 'x1:x2',
  'x1^2', ...), so intercept-free, interactions, quadratic
  and formula models all test against their real design; the
  statistic and p-value then come from the verified step-1420
  residual form dwtest(r,D).  Name-value 'Method'/'Tail'
  pairs are also accepted after mdl.  A struct without stored
  input data (hand-built or pre-1441 model) and a fitglm model
  raise named errors instead of invented numbers.

Oracles in the guard, independent of this path: hand OLS
residuals and hand-built design matrices through dwtest(r,x),
Monte Carlo simulation of the exact null distribution for two
designs, and hand-computed d.  Sibling model-form tests
checked: coefTest(mdl,H) already works; dwtest is the only
documented *test(mdl) form for LinearModel (anova(mdl) is a
separate missing method, not a test form, and stays open).

Honest remainder: Variables holds used rows only -- whether
MATLAB keeps excluded/missing rows in Variables (with
ObservationInfo marking them) is unverified against MATLAB,
which is not on this machine; ObservationInfo, Formula,
Diagnostics, Weights and ObservationNames properties are not
added here.  For weighted/robust models dwtest uses the raw
residuals against the unweighted design (what MATLAB does
there is unverified).  Rank-deficient designs keep the
step-1420 named error.  fitdist objects still do not store
their InputData (the original step-1403 gap for paramci
Wald/lr and proflik); that is a different object family.
No new dependency beyond numpy/scipy.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    TableArray = H["TableArray"]
    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    SPEC_WORDS = ("linear", "interactions", "purequadratic",
                  "quadratic")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def fields_dict(s):
        if isinstance(s, StructArray) and s.size == 1:
            return dict(s.data[0][0])
        return {}

    def cellstr(v):
        if isinstance(v, CellArray):
            out = [text_of(c) for row in v.data for c in row]
            return out if all(t is not None for t in out) else None
        t = text_of(v)
        return [t] if t is not None else None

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

    # ------------------------------------------------ fitlm storage
    def enrich_fitlm(a, mdl):
        """Add documented input-data properties to a fitlm model.

        غلام: بدون ذخیرهٔ دادهٔ ورودی، dwtest(mdl) ماتریس طرح را
        ندارد؛ این‌جا جدول Variables و نام‌ها روی مدل می‌نشیند و
        بقیهٔ فیلدها دست‌نخورده از fitlm قبلی می‌آیند.
        """
        if len(a) < 2 or not isinstance(mdl, StructArray) \
                or mdl.size != 1:
            return mdl
        X = numeric(a[0])
        yv = numeric(a[1])
        if X is None or yv is None:
            return mdl
        y = yv.ravel()
        if X.shape[0] != len(y) and X.shape[1] == len(y) \
                and min(X.shape) == 1:
            X = X.T
        if X.shape[0] != len(y):
            return mdl
        rest = list(a[2:])
        spec = None
        if rest:
            t = text_of(rest[0])
            if (t is not None and (t.strip().lower() in SPEC_WORDS
                                   or "~" in t)) or (
                    isinstance(rest[0], np.ndarray)
                    and rest[0].size > 0):
                spec, rest = rest[0], rest[1:]
        opts = {}
        if len(rest) % 2 == 0:
            for i in range(0, len(rest), 2):
                key = text_of(rest[i])
                if key is not None:
                    opts[key.strip().lower()] = rest[i + 1]
        p = X.shape[1]
        pred_names = [f"x{i + 1}" for i in range(p)]
        resp_name = "y"
        vn = cellstr(opts["varnames"]) if "varnames" in opts \
            else None
        if vn is not None and len(vn) == p + 1:
            pred_names, resp_name = vn[:p], vn[p]
        if "predictornames" in opts:
            pn = cellstr(opts["predictornames"])
            if pn is not None and len(pn) == p:
                pred_names = pn
        if "responsename" in opts:
            rn = text_of(opts["responsename"])
            if rn is not None:
                resp_name = rn
        elif spec is not None and text_of(spec) is not None \
                and "~" in text_of(spec) and vn is None:
            # غلام: سمت چپ فرمول نام پاسخ است؛ اگر کاربر نام
            # صریح نداده، همان روی مدل می‌نشیند.
            lhs = text_of(spec).split("~", 1)[0].strip()
            if lhs:
                resp_name = lhs
        # غلام: همان قاعدهٔ حذف سطر fitlm قبلی (Exclude + سطر
        # گمشده) تا Variables با NumObservations و Fitted هم‌طول
        # بماند و dwtest روی سطرهای استفاده‌شده کار کند.
        keep = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
        if "exclude" in opts:
            ex_a = numeric(opts["exclude"])
            if ex_a is not None:
                ex = ex_a.ravel()
                n = len(y)
                if len(ex) == n and np.all(np.isin(
                        ex[~np.isnan(ex)], [0.0, 1.0])):
                    keep &= ex == 0
                elif ex.size and np.all(np.isfinite(ex)) \
                        and np.all(ex == np.round(ex)) \
                        and ex.min() >= 1 and ex.max() <= n:
                    keep[ex.astype(int) - 1] = False
        Xk, yk = X[keep], y[keep]
        var_names = pred_names + [resp_name]

        def make_table():
            cols = [Xk[:, j].reshape(-1, 1).copy()
                    for j in range(p)]
            cols.append(yk.reshape(-1, 1).copy())
            return TableArray(list(var_names), cols)

        fields = fields_dict(mdl)
        fields.update({
            "Variables": make_table(),
            # غلام: InputData نام همین شکاف در یادداشت‌های
            # ۱۴۰۳/۱۴۲۰ است؛ نام مستند روی LinearModel همان
            # Variables است و این alias برای سازگاری می‌ماند.
            "InputData": make_table(),
            "PredictorNames": CellArray([list(pred_names)]),
            "ResponseName": resp_name,
            "VariableNames": CellArray([list(var_names)]),
            "NumPredictors": np.array([[float(p)]]),
            "NumVariables": np.array([[float(p + 1)]]),
        })
        return StructArray(list(fields), [[fields]])

    def fitlm(it, a):
        out = ORIG["fitlm"](it, list(a))
        # غلام: خروجی تکی struct است و چندخروجی MultiOut؛ فقط
        # مدل (خروجی اول) غنی می‌شود و شکل خروجی عوض نمی‌شود.
        if isinstance(out, StructArray):
            return enrich_fitlm(a, out)
        outs = getattr(out, "outs", None)
        if outs:
            outs = list(outs)
            outs[0] = enrich_fitlm(a, outs[0])
            return type(out)(outs)
        return out

    # ------------------------------------------------ dwtest(mdl)
    def design_from_model(mdl):
        """Rebuild the fitted design matrix from stored data.

        غلام: ستون‌های طرح از CoefficientNames خوانده می‌شوند
        ('(Intercept)' و 'x1:x2' و 'x1^2') تا مدل درجه‌دو و
        فرمولی هم با طرح واقعی خودش تست شود، نه فقط [1 X].
        """
        fields = fields_dict(mdl)
        table = fields.get("Variables", fields.get("InputData"))
        if not isinstance(table, TableArray):
            if "Distribution" in fields:
                err("dwtest", "فرم dwtest(mdl) فقط برای مدل خطی "
                    "fitlm است، نه مدل fitglm؛ برای باقیمانده‌ها "
                    "از dwtest(r,x) استفاده کن")
            err("dwtest", "این مدل دادهٔ ورودی ذخیره‌شده "
                "(Variables/InputData) ندارد؛ مدل را با fitlm "
                "بساز یا از dwtest(r,x) با باقیمانده و ماتریس "
                "طرح استفاده کن")
        cols = {}
        for name, col in zip(table.names, table.cols):
            arr = numeric(col)
            if arr is not None:
                cols[name] = arr.ravel()
        names = cellstr(fields.get("CoefficientNames"))
        if not names:
            err("dwtest", "مدل CoefficientNames ندارد؛ ماتریس "
                "طرح از روی آن ساخته نمی‌شود، از dwtest(r,x) "
                "استفاده کن")
        n = table.height
        D = []
        for term in names:
            if term == "(Intercept)":
                D.append(np.ones(n))
                continue
            col = np.ones(n)
            for factor in term.split(":"):
                if "^" in factor:
                    base, pw = factor.rsplit("^", 1)
                    try:
                        pw = float(pw)
                    except ValueError:
                        err("dwtest", f"جملهٔ «{term}» خوانده "
                            "نمی‌شود؛ از dwtest(r,x) استفاده کن")
                else:
                    base, pw = factor, 1.0
                if base not in cols:
                    err("dwtest", f"پیش‌بین «{base}» در دادهٔ "
                        "ذخیره‌شدهٔ مدل نیست؛ از dwtest(r,x) "
                        "استفاده کن")
                col = col * cols[base] ** pw
            D.append(col)
        resid = fields.get("Residuals")
        r = None
        if isinstance(resid, StructArray) and resid.size == 1:
            raw = resid.data[0][0].get("Raw")
            arr = numeric(raw) if raw is not None else None
            if arr is not None:
                r = arr.ravel()
        if r is None or len(r) != n:
            err("dwtest", "باقیماندهٔ مدل (Residuals.Raw) با "
                "دادهٔ ذخیره‌شده هم‌طول نیست؛ از dwtest(r,x) "
                "استفاده کن")
        return r, np.column_stack(D) if D else np.zeros((n, 0))

    def dwtest(it, a):
        a = list(a)
        if not a or not isinstance(a[0], StructArray):
            # غلام: فرم باقیمانده‌ای گام ۱۴۲۰ دست‌نخورده می‌ماند.
            return ORIG["dwtest"](it, a)
        method = None
        tail = "both"
        rest = a[1:]
        if rest and text_of(rest[0]) is not None and \
                text_of(rest[0]).strip().lower() in ("method",
                                                     "tail"):
            if len(rest) % 2:
                err("dwtest", "گزینه‌ها جفت نام-مقدار باشند: "
                    "'Method' و 'Tail'")
            for i in range(0, len(rest), 2):
                key = text_of(rest[i])
                val = text_of(rest[i + 1])
                if key is None or val is None:
                    err("dwtest", "نام و مقدار گزینه رشته باشند")
                key = key.strip().lower()
                val = val.strip().lower()
                if key == "method":
                    method = val
                elif key == "tail":
                    tail = val
                else:
                    err("dwtest", f"گزینهٔ «{key}» برای dwtest "
                        "نیست؛ گزینه‌ها: 'Method' و 'Tail'")
        else:
            if len(rest) > 2:
                err("dwtest", "[p,DW] = dwtest(mdl[,method,tail])")
            if len(rest) >= 1:
                method = text_of(rest[0])
                if method is None:
                    err("dwtest", "method رشته باشد: 'exact' یا "
                        "'approximate'")
                method = method.strip().lower()
            if len(rest) == 2:
                tail_v = text_of(rest[1])
                if tail_v is None:
                    err("dwtest", "tail رشته باشد: 'both' یا "
                        "'right' یا 'left'")
                tail = tail_v.strip().lower()
        if method is not None and method not in ("exact",
                                                 "approximate"):
            err("dwtest", "Method یکی از 'exact' و "
                "'approximate' باشد")
        if tail not in ("both", "right", "left"):
            err("dwtest", "Tail یکی از 'both' و 'right' و "
                "'left' باشد")
        r, D = design_from_model(a[0])
        args = [r.reshape(-1, 1), D, "Tail", tail]
        if method is not None:
            args += ["Method", method]
        # غلام: آمار و p از هستهٔ وریفای‌شدهٔ گام ۱۴۲۰ می‌آید؛
        # این‌جا فقط طرح مدل بازسازی و به آن سپرده می‌شود.
        return ORIG["dwtest"](it, args)

    def entry(name, fn, note=None):
        help_text = HELP.get(name, name)
        if note:
            help_text = help_text + "\n" + note
        return (fn, help_text, ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "آمار و احتمال"))

    return {
        "fitlm": entry(
            "fitlm", fitlm,
            "مدل دادهٔ ورودی را هم نگه می‌دارد: mdl.Variables "
            "(جدول X و y سطرهای استفاده‌شده، alias آن "
            "mdl.InputData) و PredictorNames و ResponseName و "
            "VariableNames و NumPredictors و NumVariables."),
        "dwtest": entry(
            "dwtest", dwtest,
            "فرم مدل خطی هم هست: [p,DW] = dwtest(mdl[,method,"
            "tail]) با method موقعیتی 'exact' (پیش‌فرض زیر ۴۰۰ "
            "مشاهده) یا 'approximate' و tail یکی از 'both' "
            "(پیش‌فرض) و 'right' و 'left'؛ ماتریس طرح از "
            "Variables و CoefficientNames مدل بازسازی می‌شود."),
    }
