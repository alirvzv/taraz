# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف نام‌بردهٔ پایان گام ۱۴۸۱ را می‌بندد:
# عمق fitcox. پروب روی درخت ۱۴۸۱ نشان داد fitcox اصلاً
# تعریف نشده است («تابع تعریف‌نشده: fitcox») و help آن هم
# ناشناخته است، در حالی که موتور coxphfit در گام ۱۴۸۱ کامل
# شد. این‌جا مدل CoxModel مستند روی همان موتور سوار می‌شود.
"""Step 1482 (Lane 2, vertical toolbox depth): fitcox depth.

Probe witness before this module (mr.run_source, tree at step
1481): fitcox(X,T) errored as an undefined function and
'help fitcox' as unknown, although the coxphfit engine was
completed in step 1481.  Guard:
tests/statistics/test_vertical1482.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1482 sorts after _stats1481, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched.  The fit itself is delegated to
the step-1481 coxphfit handler through call_named, so the
two entry points can never drift apart numerically.

Documented semantics (MathWorks fitcox and CoxModel
reference pages, read 2027-01-01; no MATLAB code copied):
- coxMdl = fitcox(X,T) with X a numeric predictor matrix
  (continuous by default) and T an event-time vector or an
  n-by-2 [start stop] counting-process matrix.
- Name-value options: 'Baseline' (scalar or row vector;
  default mean(X) for continuous predictors and 0 for
  categorical ones, so hazard is h(t)*exp((X-mean(X))*b)),
  'CategoricalPredictors' ('all', column indices or a
  logical vector; k-1 dummy variables, first level is the
  reference, coefficient names like X1_1), 'Censoring'
  (1 right-censored), 'Frequency' (nonnegative weights),
  'OptimizationOptions' (statset struct), 'PredictorNames'
  (default {'X1','X2',...}), 'Stratification' (numeric
  matrix, one row per observation, shared coefficients and
  a separate baseline hazard per level combination) and
  'Beta0' initial coefficients.  Rows with NaN in X, T,
  'Frequency' or 'Stratification' drop out.
- CoxModel properties returned: Coefficients (table with
  Beta, SE, zStat, pValue), CoefficientCovariance,
  Baseline, Hazard ([time, cumulative baseline hazard],
  stratified models gain a stratum column from the engine),
  LikelihoodRatioTestP, LogLikelihood, NumCoefficients,
  NumObservations, PredictorNames, Residuals (table with
  CoxSnell, Deviance, Martingale, Schoenfeld,
  ScaledSchoenfeld, Score, ScaledScore), ResponseName
  ('T'), StandardError and Stratification (unique level
  combinations, [] when unstratified).
- hazardratio(coxMdl,X) = exp((X-Baseline)*Beta) for
  continuous models, with an optional 'Baseline' override;
  coefci(coxMdl) and coefci(coxMdl,alpha) give the Wald
  interval Beta +/- z*SE.

Honest remainder (MATLAB is not on this machine): table and
formula input forms, categorical table variables, the
Formula / VariableInfo / proportional-hazards p-value
properties, survival / plotSurvival / linhyptest /
discardResiduals, hazardratio on categorical or stratified
models (named error here), the stratified Baseline property
(overall baseline row; the engine's per-stratum baseline
drives Hazard), and exact error texts are stated
assumptions or named gaps, not verified facts.
"""


def register(H):
    import math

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

    def err(fn, msg):
        raise EvalError(f"{fn}: {msg}")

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

    def col(v):
        return np.asarray(v, dtype=float).reshape(-1, 1)

    def cellstr(v):
        if isinstance(v, CellArray):
            flat = [v.data[r][c] for r in range(v.shape[0])
                    for c in range(v.shape[1])]
            out = [text_of(x) for x in flat]
            return out if all(x is not None for x in out) else None
        t = text_of(v)
        return [t] if t is not None else None

    def struct_of(fields):
        return StructArray(list(fields), [[fields]])

    def field_of(s, name):
        return s.data[0][0][name]

    def is_model(v):
        return isinstance(v, StructArray) and v.size == 1 \
            and "Coefficients" in v.fields \
            and "LogLikelihood" in v.fields \
            and "Hazard" in v.fields

    # ------------------------------------------------ fitcox
    def h_fitcox(it, a, requested):
        if len(a) < 2:
            err("fitcox", "ماتریس پیش‌بین و زمان می‌خواهد: "
                "coxMdl = fitcox(X, T)")
        opts = name_value(
            "fitcox", list(a[2:]),
            ["Baseline", "Beta0", "CategoricalPredictors",
             "Censoring", "Frequency", "Init",
             "OptimizationOptions", "PredictorNames",
             "Stratification"])
        X = numeric(a[0])
        T = numeric(a[1])
        if X is None or X.size == 0:
            err("fitcox", "X ماتریس پیش‌بین حقیقی است")
        if T is None or T.size == 0:
            err("fitcox", "T بردار زمان رویداد یا ماتریس "
                "دو ستونهٔ [start stop] است")
        n = X.shape[0]
        if T.shape[0] != n or T.shape[1] not in (1, 2):
            err("fitcox", "شمار سطرهای T با X یکی است و T "
                "یک یا دو ستون دارد")
        p = X.shape[1]
        names = [f"X{i + 1}" for i in range(p)]
        if "PredictorNames" in opts:
            given = cellstr(opts["PredictorNames"])
            if given is None or len(given) != p:
                err("fitcox", "PredictorNames سلول رشته‌ای "
                    "هم‌شمار ستون‌های X است")
            names = given
        # categorical columns -> k-1 dummies, first level ref
        cat = [False] * p
        if "CategoricalPredictors" in opts:
            cv = opts["CategoricalPredictors"]
            ct = text_of(cv)
            if ct is not None:
                if ct.strip().lower() != "all":
                    err("fitcox", "CategoricalPredictors یکی از "
                        "'all'، شاخص ستون یا بردار منطقی است")
                cat = [True] * p
            else:
                ca = numeric(cv)
                if ca is None or ca.size == 0:
                    err("fitcox", "CategoricalPredictors یکی از "
                        "'all'، شاخص ستون یا بردار منطقی است")
                flat = ca.ravel(order="F")
                if len(flat) == p and set(np.unique(flat)) \
                        <= {0.0, 1.0} and not np.all(
                        flat == np.arange(1, p + 1)):
                    cat = [bool(v) for v in flat]
                else:
                    for v in flat:
                        if v != int(v) or not 1 <= v <= p:
                            err("fitcox", "شاخص "
                                "CategoricalPredictors میان 1 "
                                "و شمار ستون‌هاست")
                        cat[int(v) - 1] = True
        keep = np.isfinite(X).all(axis=1) \
            & np.isfinite(T).all(axis=1)
        strat = None
        if "Stratification" in opts:
            strat = numeric(opts["Stratification"])
            if strat is None or strat.shape[0] != n:
                err("fitcox", "Stratification ماتریس عددی "
                    "هم‌سطر با X است")
            keep &= np.isfinite(strat).all(axis=1)
        if "Frequency" in opts:
            fr = numeric(opts["Frequency"])
            if fr is not None and fr.size == n:
                keep &= np.isfinite(fr.ravel(order="F"))
        design_cols, coef_names, baseline_default = [], [], []
        for j in range(p):
            if not cat[j]:
                design_cols.append(X[:, j])
                coef_names.append(names[j])
                vals = X[keep, j]
                baseline_default.append(
                    float(vals.mean()) if len(vals) else 0.0)
            else:
                levels = np.unique(X[keep, j])
                if len(levels) < 2:
                    err("fitcox", f"پیش‌بین دسته‌ای {names[j]} "
                        "دست‌کم دو سطح می‌خواهد")
                for lev in levels[1:]:
                    design_cols.append(
                        (X[:, j] == lev).astype(float))
                    coef_names.append(
                        f"{names[j]}_{lev:g}")
                    baseline_default.append(0.0)
        D = np.column_stack(design_cols)
        baseline = np.array([baseline_default], dtype=float)
        if "Baseline" in opts:
            ba = numeric(opts["Baseline"])
            if ba is None or ba.size not in (1, D.shape[1]):
                err("fitcox", "Baseline اسکالر یا بردار سطری "
                    "هم‌طول ضرایب است")
            baseline = np.broadcast_to(
                ba.ravel(order="F"),
                (D.shape[1],)).reshape(1, -1).copy()
        # delegate the fit to the step-1481 coxphfit engine
        args = [D, T]
        if "Censoring" in opts:
            args += ["Censoring", opts["Censoring"]]
        if "Frequency" in opts:
            args += ["Frequency", opts["Frequency"]]
        init = opts.get("Beta0", opts.get("Init"))
        if init is not None:
            args += ["Init", init]
        if "OptimizationOptions" in opts:
            args += ["Options", opts["OptimizationOptions"]]
        strat_levels = np.zeros((0, 0))
        if strat is not None:
            uniq, labels = np.unique(
                strat[keep], axis=0, return_inverse=True)
            strat_levels = uniq
            lab = np.full(n, np.nan)
            lab[keep] = labels + 1
            args += ["Strata", lab.reshape(-1, 1)]
        else:
            args += ["Baseline", baseline]
        it._nout_stack.append(4)
        try:
            out = it.call_named("coxphfit", args, 4)
        finally:
            it._nout_stack.pop()
        beta, logl, hazard, stats = [np.asarray(x, dtype=float)
                                     if not isinstance(
                                         x, StructArray)
                                     else x for x in out]
        beta = beta.ravel()
        se = np.asarray(field_of(stats, "se"), dtype=float)
        coef = TableArray(
            ["Beta", "SE", "zStat", "pValue"],
            [col(beta), se,
             np.asarray(field_of(stats, "z"), dtype=float),
             np.asarray(field_of(stats, "p"), dtype=float)],
            rownames=coef_names)
        resid = TableArray(
            ["CoxSnell", "Deviance", "Martingale",
             "Schoenfeld", "ScaledSchoenfeld", "Score",
             "ScaledScore"],
            [np.asarray(field_of(stats, k), dtype=float)
             for k in ("csres", "devres", "martres", "schres",
                       "sschres", "scores", "sscores")])
        fields = {
            "Coefficients": coef,
            "CoefficientCovariance": np.asarray(
                field_of(stats, "covb"), dtype=float),
            "Baseline": baseline,
            "Hazard": hazard,
            "LikelihoodRatioTestP": np.asarray(
                field_of(stats, "LikelihoodRatioTestP"),
                dtype=float),
            "LogLikelihood": np.asarray(logl, dtype=float),
            "NumCoefficients": np.array(
                [[float(len(beta))]]),
            "NumObservations": np.array([[float(keep.sum())]]),
            "PredictorNames": CellArray(
                [[v] for v in names]),
            "Residuals": resid,
            "ResponseName": "T",
            "StandardError": se,
            "Stratification": strat_levels,
        }
        return multi_out(it, [struct_of(fields)])

    # ------------------------------------------- hazardratio
    def h_hazardratio(it, a, requested):
        if len(a) < 2 or not is_model(a[0]):
            err("hazardratio", "مدل fitcox و ماتریس پیش‌بین "
                "می‌خواهد: hazard = hazardratio(coxMdl, X)")
        mdl = a[0]
        opts = name_value("hazardratio", list(a[2:]),
                          ["Baseline"])
        beta = np.asarray(
            field_of(mdl, "Coefficients").cols[0],
            dtype=float).ravel()
        names = field_of(mdl, "PredictorNames")
        if len(beta) != names.shape[0]:
            err("hazardratio", "مدل دسته‌ای در این گام "
                "پشتیبانی نمی‌شود")
        if np.asarray(field_of(mdl, "Stratification"),
                      dtype=float).size:
            err("hazardratio", "مدل طبقه‌بندی‌شده در این گام "
                "پشتیبانی نمی‌شود")
        X = numeric(a[1])
        if X is None or X.shape[1] != len(beta):
            err("hazardratio", "X هم‌ستون با پیش‌بین‌های "
                "مدل است")
        baseline = np.asarray(field_of(mdl, "Baseline"),
                              dtype=float).ravel()
        if "Baseline" in opts:
            ba = numeric(opts["Baseline"])
            if ba is None or ba.size not in (1, len(beta)):
                err("hazardratio", "Baseline اسکالر یا بردار "
                    "سطری هم‌طول ضرایب است")
            baseline = np.broadcast_to(
                ba.ravel(order="F"), (len(beta),)).copy()
        return multi_out(it, [col(np.exp((X - baseline)
                                         @ beta))])

    # ------------------------------------------------ coefci
    def h_coefci(it, a, requested):
        if len(a) < 1 or not is_model(a[0]):
            err("coefci", "مدل fitcox می‌خواهد: "
                "ci = coefci(coxMdl)")
        alpha = 0.05
        if len(a) >= 2:
            av = numeric(a[1])
            if av is None or av.size != 1:
                err("coefci", "alpha اسکالر میان 0 و 1 است")
            alpha = float(av.ravel()[0])
            if not 0 < alpha < 1:
                err("coefci", "alpha اسکالر میان 0 و 1 است")
        coef = field_of(a[0], "Coefficients")
        beta = np.asarray(coef.cols[0], dtype=float).ravel()
        se = np.asarray(coef.cols[1], dtype=float).ravel()
        # Gholam: چندک نرمال از کتابخانهٔ استاندارد؛ تقریب
        # دستی خطای 1.8e-4 داشت و نگهبان گرفتش.
        from statistics import NormalDist
        z = NormalDist().inv_cdf(1.0 - alpha / 2.0)
        return multi_out(it, [np.column_stack(
            [beta - z * se, beta + z * se])])

    HANDLERS = {"fitcox": h_fitcox,
                "hazardratio": h_hazardratio,
                "coefci": h_coefci}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1482_installed", False):
        _mr._statistics1482_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if name in HANDLERS and guarded(self, name):
                # coefci also serves other model families in
                # the core; only claim CoxModel structs here
                if name != "coefci" or (args and is_model(args[0])):
                    out = HANDLERS[name](self, list(args),
                                         requested)
                    if out is not None:
                        return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    out = {}
    out["fitcox"] = (
        lambda it, a: h_fitcox(it, list(a), 1),
        "coxMdl = fitcox(X, T, 'Censoring', c)\n"
        "مدل خطرات متناسب Cox: X پیش‌بین‌ها و T زمان رویداد "
        "یا ماتریس دو ستونهٔ [start stop]؛ گزینه‌ها "
        "'Baseline' (پیش‌فرض میانگین X برای پیوسته و صفر "
        "برای دسته‌ای)، 'CategoricalPredictors' ‏('all' یا "
        "شاخص ستون یا بردار منطقی، با متغیر مجازی k-1)، "
        "'Censoring'، 'Frequency'، 'OptimizationOptions'، "
        "'PredictorNames'، 'Stratification' و 'Beta0'. مدل "
        "Coefficients (جدول Beta و SE و zStat و pValue) و "
        "CoefficientCovariance و Baseline و Hazard و "
        "LikelihoodRatioTestP و LogLikelihood و Residuals و "
        "StandardError دارد. سطر NaN حذف می‌شود.\n"
        "مثال: coxMdl = fitcox([0; 1; 0; 1], [1; 2; 3; 4])",
        (-1, 1), CATEGORY.get("fitcox", "Statistics"))
    out["hazardratio"] = (
        lambda it, a: h_hazardratio(it, list(a), 1),
        "hazard = hazardratio(coxMdl, X)\n"
        "خطر نسبی مدل Cox نسبت به Baseline: "
        "exp((X-Baseline)*Beta)؛ گزینهٔ 'Baseline' مبنا را "
        "عوض می‌کند.\n"
        "مثال: coxMdl = fitcox([0; 1; 0; 1], [1; 2; 3; 4]); "
        "hazard = hazardratio(coxMdl, 1)",
        (-1, 1), CATEGORY.get("hazardratio", "Statistics"))
    out["coefci"] = (
        lambda it, a: h_coefci(it, list(a), 1),
        "ci = coefci(coxMdl)\n"
        "بازهٔ اطمینان والد ضرایب مدل Cox؛ ورودی دوم alpha "
        "است (پیش‌فرض 0.05).\n"
        "مثال: coxMdl = fitcox([0; 1; 0; 1], [1; 2; 3; 4]); "
        "ci = coefci(coxMdl, 0.01)",
        (-1, 1), CATEGORY.get("coefci", "Statistics"))
    return out
