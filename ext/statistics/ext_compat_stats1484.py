# -*- coding: utf-8 -*-
# Gholam: این فایل سه شکاف نام‌بردهٔ پایان گام ۱۴۸۳ را
# می‌بندد: linhyptest و plotSurvival و discardResiduals روی
# CoxModel. پروب روی درخت ۱۴۸۳ نشان داد هر سه تعریف‌نشده‌اند
# و helpشان هم ناشناخته است، در حالی که fitcox و survival در
# گام‌های ۱۴۸۲ و ۱۴۸۳ کامل شدند.
"""Step 1484 (Lane 2, vertical toolbox depth): linhyptest,
plotSurvival and discardResiduals on CoxModel, plus the
LinearModel forms of linhyptest / discardResiduals.

Probe witness before this module (mr.run_source, tree at step
1483): linhyptest(coxMdl), plotSurvival(coxMdl),
discardResiduals(coxMdl) and the LinearModel forms
linhyptest(fitlm(...),L) / discardResiduals(fitlm(...)) all
errored as undefined functions and their help was unknown,
although fitcox (step 1482) and survival (step 1483) were
complete.  Guard: tests/statistics/test_vertical1484.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1484 sorts after _stats1483, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched.  plotSurvival delegates to the
step-1483 survival handler, so the plotted curve and the
calculated curve can never drift apart.

Documented semantics (MathWorks CoxModel.linhyptest,
CoxModel.plotSurvival and LinearModel.linhyptest reference
pages, read 2027-01-01; no MATLAB code copied):
- testTable = linhyptest(coxMdl) is a table with variables
  Predictor and pValue and one row per coefficient: the
  first row ('Empty Model') tests all coefficients = 0, the
  next tests all but the first = 0, and so on up to all but
  the last.  The Wald statistic beta_S' Cov_S^-1 beta_S on
  the tested subset S is chi-square with |S| degrees of
  freedom; the last row therefore equals the last
  coefficient's own pValue, as in the documented
  readmissiontimes example (0.095973 for Weight).
- [p,F,r] = linhyptest(lm,L) / linhyptest(lm,L,c) for a
  LinearModel tests L*Beta = c (c defaults to zero):
  F = ((L*Beta-c)' (L Cov L')^-1 (L*Beta-c)) / r with
  r = rank(L), p from the F distribution with r and
  lm.DFE degrees of freedom.  For a single coefficient row
  F is the squared tStat.
- plotSurvival(coxMdl), plotSurvival(coxMdl,X),
  plotSurvival(coxMdl,X,Stratification) and the 'Time'
  name-value plot the survival function exactly as survival
  calculates it (one line per row of X, stratification
  required for stratified models with X).  Taraz output
  convention (the qqplot/boxplot/probplot precedent in this
  tree, stated in the help text): no Stair graphics handles
  exist, so the plotted data is returned as [s,Tout], the
  same pair survival returns.
- mdl2 = discardResiduals(mdl) returns a copy of the model
  without residual information: Residuals is emptied (a
  zero-row table with the same variables for CoxModel, the
  same struct fields emptied for LinearModel) and every
  other property, and the original model, is unchanged.

Honest remainder (MATLAB is not on this machine): the axes
form plotSurvival(coxMdl,ax,...) (no axes object exists to
plot into), table / categorical-typed X, whether MATLAB's
discardResiduals also clears Fitted on LinearModel, the
singular-covariance fallback (pseudo-inverse with rank
degrees of freedom here), and exact error texts are stated
assumptions or named gaps, not verified facts.
"""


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

    def field_of(s, name):
        return s.data[0][0][name]

    def is_cox(v):
        return isinstance(v, StructArray) and v.size == 1 \
            and "Coefficients" in v.fields \
            and "LogLikelihood" in v.fields \
            and "Hazard" in v.fields

    def is_linear(v):
        return isinstance(v, StructArray) and v.size == 1 \
            and "Coefficients" in v.fields \
            and "CoefficientCovariance" in v.fields \
            and "DFE" in v.fields and "Hazard" not in v.fields

    def wald(beta, cov):
        # Gholam: آمارهٔ والد beta' Cov^-1 beta؛ کوواریانس
        # تکین با شبه‌وارون و درجهٔ آزادی رتبه حساب می‌شود.
        try:
            sol = np.linalg.solve(cov, beta)
            return float(beta @ sol), len(beta)
        except np.linalg.LinAlgError:
            return float(beta @ np.linalg.pinv(cov) @ beta), \
                int(np.linalg.matrix_rank(cov))

    # ------------------------------------------------ linhyptest
    def h_linhyptest(it, a, requested):
        if len(a) < 1:
            err("linhyptest", "مدل می‌خواهد: "
                "testTable = linhyptest(coxMdl)")
        if is_cox(a[0]):
            if len(a) > 1:
                err("linhyptest", "فرم Cox فقط مدل می‌گیرد: "
                    "testTable = linhyptest(coxMdl)")
            mdl = a[0]
            coef = field_of(mdl, "Coefficients")
            beta = np.asarray(coef.cols[0], dtype=float).ravel()
            cov = np.asarray(
                field_of(mdl, "CoefficientCovariance"),
                dtype=float)
            if cov.shape != (len(beta), len(beta)):
                err("linhyptest", "CoefficientCovariance مدل "
                    "با ضرایب هم‌اندازه نیست")
            names = list(coef.rownames) if coef.rownames \
                else [f"X{i + 1}" for i in range(len(beta))]
            from scipy import special as _sp
            labels, pvals = [], []
            for k in range(len(beta)):
                labels.append("Empty Model" if k == 0
                              else ", ".join(names[:k]))
                stat, df = wald(beta[k:], cov[k:, k:])
                pvals.append(float(_sp.gammaincc(
                    df / 2.0, max(stat, 0.0) / 2.0)) if df
                    else 1.0)
            tbl = TableArray(
                ["Predictor", "pValue"],
                [CellArray([[v] for v in labels]),
                 col(pvals)])
            return multi_out(it, [tbl])
        if is_linear(a[0]):
            mdl = a[0]
            if len(a) < 2 or len(a) > 3:
                err("linhyptest", "فرم مدل خطی L می‌خواهد: "
                    "[p,F,r] = linhyptest(lm, L, c)")
            beta = np.asarray(
                field_of(mdl, "Coefficients").cols[0],
                dtype=float).ravel()
            cov = np.asarray(
                field_of(mdl, "CoefficientCovariance"),
                dtype=float)
            L = numeric(a[1])
            if L is None or L.shape[1] != len(beta) \
                    or L.shape[0] == 0:
                err("linhyptest", "L ماتریس با ستون هم‌شمار "
                    "ضرایب مدل است")
            c = np.zeros(L.shape[0])
            if len(a) == 3:
                ca = numeric(a[2])
                if ca is None or ca.size != L.shape[0]:
                    err("linhyptest", "c بردار هم‌طول سطرهای "
                        "L است")
                c = ca.ravel(order="F")
            r = int(np.linalg.matrix_rank(L))
            if r == 0:
                err("linhyptest", "L رتبهٔ صفر دارد")
            d = L @ beta - c
            stat, _df = wald(d, L @ cov @ L.T)
            F = max(stat, 0.0) / r
            dfe = float(np.asarray(field_of(mdl, "DFE"),
                                   dtype=float).ravel()[0])
            from scipy import special as _sp
            # Gholam: دم F از بتای ناکامل منظم؛ برای یک
            # ضریب، F مربع tStat همان ضریب است.
            p = float(_sp.betainc(dfe / 2.0, r / 2.0,
                                  dfe / (dfe + r * F))) \
                if dfe > 0 else float("nan")
            return multi_out(it, [np.array([[p]]),
                                  np.array([[F]]),
                                  np.array([[float(r)]])])
        err("linhyptest", "مدل fitcox یا fitlm می‌خواهد")

    # ---------------------------------------------- plotSurvival
    def h_plot_survival(it, a, requested):
        if len(a) < 1 or not is_cox(a[0]):
            err("plotSurvival", "مدل fitcox می‌خواهد: "
                "plotSurvival(coxMdl)")
        # Gholam: فقط گزینهٔ مستند Time؛ بقیه خطای نام‌بردار
        # است تا امتداد survival بی‌صدا وارد پلات نشود.
        rest = list(a[1:])
        positional = []
        while rest and text_of(rest[0]) is None:
            positional.append(rest.pop(0))
        name_value("plotSurvival", rest, ["Time"])
        it._nout_stack.append(2)
        try:
            out = it.call_named("survival", list(a), 2)
        finally:
            it._nout_stack.pop()
        return multi_out(it, list(out))

    # ------------------------------------------- discardResiduals
    def emptied(v):
        if isinstance(v, TableArray):
            cols = []
            for c in v.cols:
                if isinstance(c, CellArray):
                    cols.append(CellArray([]))
                elif isinstance(c, np.ndarray):
                    cols.append(np.zeros((0, c.shape[1])
                                         if c.ndim == 2
                                         else (0,)))
                else:
                    cols.append(np.zeros((0, 0)))
            return TableArray(list(v.names), cols)
        if isinstance(v, StructArray) and v.size == 1:
            fields = {k: emptied(x)
                      for k, x in v.data[0][0].items()}
            return StructArray(list(fields), [[fields]])
        return np.zeros((0, 0))

    def h_discard_residuals(it, a, requested):
        if len(a) != 1 or not isinstance(a[0], StructArray) \
                or a[0].size != 1 \
                or "Residuals" not in a[0].fields:
            err("discardResiduals", "مدل با Residuals "
                "می‌خواهد: mdl2 = discardResiduals(mdl)")
        # Gholam: کپی سطحی فیلدها؛ مدل اصلی دست نخورده
        # می‌ماند و فقط Residuals کپی خالی می‌شود.
        fields = dict(a[0].data[0][0])
        fields["Residuals"] = emptied(fields["Residuals"])
        return multi_out(it, [StructArray(list(fields),
                                          [[fields]])])

    HANDLERS = {"linhyptest": h_linhyptest,
                "plotSurvival": h_plot_survival,
                "discardResiduals": h_discard_residuals}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1484_installed", False):
        _mr._statistics1484_installed = True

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
    out["linhyptest"] = (
        lambda it, a: h_linhyptest(it, list(a), 1),
        "testTable = linhyptest(coxMdl)\n"
        "[p, F, r] = linhyptest(lm, L, c)\n"
        "آزمون فرض خطی روی ضرایب: برای مدل Cox جدول "
        "Predictor و pValue با یک سطر برای هر ضریب "
        "(سطر نخست 'Empty Model' همهٔ ضرایب صفر را "
        "می‌آزماید و هر سطر بعدی یک ضریب کمتر) با آمارهٔ "
        "والد کای‌دو؛ برای مدل خطی fitlm فرض L*Beta = c "
        "با آمارهٔ F و رتبهٔ r = rank(L) و درجهٔ آزادی "
        "lm.DFE. ‏c پیش‌فرض صفر است.\n"
        "مثال: coxMdl = fitcox([0; 1; 0; 1], [1; 2; 3; 4]); "
        "testTable = linhyptest(coxMdl)",
        (-1, 3), CATEGORY.get("linhyptest", "Statistics"))
    out["plotSurvival"] = (
        lambda it, a: h_plot_survival(it, list(a), 1),
        "[s, Tout] = plotSurvival(coxMdl, X)\n"
        "منحنی بقای مدل Cox: بی‌ورودی بقای مبنا، با X یک "
        "خط برای هر سطر پیش‌بین، مدل طبقه‌بندی‌شده "
        "Stratification هم می‌خواهد و گزینهٔ 'Time' "
        "زمان‌های ارزیابی را می‌دهد؛ دقیقاً همان منحنی "
        "survival. در تراز دستهٔ گرافیکی نیست و دادهٔ "
        "رسم‌شده [s, Tout] برمی‌گردد.\n"
        "مثال: coxMdl = fitcox([0; 1; 0; 1], [1; 2; 3; 4]); "
        "[s, T] = plotSurvival(coxMdl, [0; 1])",
        (-1, 2), CATEGORY.get("plotSurvival", "Statistics"))
    out["discardResiduals"] = (
        lambda it, a: h_discard_residuals(it, list(a), 1),
        "mdl2 = discardResiduals(mdl)\n"
        "کپی مدل بدون اطلاعات باقیمانده: Residuals خالی "
        "می‌شود (جدول صفرسطری با همان متغیرها برای Cox، "
        "همان فیلدهای خالی برای مدل خطی) و بقیهٔ ویژگی‌ها "
        "و مدل اصلی دست نخورده می‌مانند.\n"
        "مثال: coxMdl = fitcox([0; 1; 0; 1], [1; 2; 3; 4]); "
        "mdl2 = discardResiduals(coxMdl)",
        (-1, 1), CATEGORY.get("discardResiduals",
                              "Statistics"))
    return out
