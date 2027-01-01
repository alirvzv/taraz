# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف نام‌بردهٔ پایان گام ۱۴۸۲ را می‌بندد:
# survival روی CoxModel. پروب روی درخت ۱۴۸۲ نشان داد
# survival اصلاً تعریف نشده است («تابع تعریف‌نشده:
# survival») و help آن هم ناشناخته است، در حالی که مدل
# fitcox و Hazard آن در گام ۱۴۸۲ کامل شدند.
"""Step 1483 (Lane 2, vertical toolbox depth): survival on
CoxModel.

Probe witness before this module (mr.run_source, tree at step
1482): survival(coxMdl,X) errored as an undefined function
and 'help survival' as unknown, although fitcox and its
Hazard property were completed in step 1482.  Guard:
tests/statistics/test_vertical1483.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1483 sorts after _stats1482, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched.  The fit itself stays in the
step-1482 module; this module only intercepts fitcox to
attach the categorical encoding (levels per predictor) that
survival needs to encode new predictor rows, and adds
survival itself.

Documented semantics (MathWorks CoxModel.survival reference
page, read 2027-01-01; no MATLAB code copied):
- s = survival(coxMdl) is the baseline survival function
  exp(-Hazard(:,2)) at the Hazard times; [s,Tout] also
  returns those times.  Baseline means predictors at
  coxMdl.Baseline.
- s = survival(coxMdl,X) gives one column per row of X:
  baseline survival raised to the hazard ratio
  exp((x-Baseline)*Beta), with categorical predictors
  encoded as the k-1 dummies of the fit (first level is
  the reference).
- s = survival(coxMdl,X,Stratification) for stratified
  models: one cell per row of X, each evaluated on that
  stratum's baseline hazard block; Tout is likewise a cell
  array.  A stratified model with predictor rows but no
  stratification argument is a named error, as the
  reference requires it.  survival(coxMdl) on a stratified
  model returns one cell per stratum level.
- Name-value 'Time' evaluates at given times (sorted,
  column) by linear interpolation of the baseline survival
  function, then the hazard-ratio power for predictor rows;
  'ExtrapolationMethod' is 'nearest' (default), 'linear'
  (truncated to [0,1]), 'next', 'none' or 'previous' for
  times outside the hazard-time range, per stratum for
  stratified models.

Honest remainder (MATLAB is not on this machine): table and
categorical-typed X, the training-time range behind
extrapolation (the hazard-time range stands in for it here),
plotSurvival / linhyptest / discardResiduals, hazardratio
on categorical or stratified models, and exact error texts
are stated assumptions or named gaps, not verified facts.
The two encoding fields attached to the model struct
(CategoricalPredictors, CategoricalLevels) are Taraz
bookkeeping, not documented CoxModel properties.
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

    def is_model(v):
        return isinstance(v, StructArray) and v.size == 1 \
            and "Coefficients" in v.fields \
            and "LogLikelihood" in v.fields \
            and "Hazard" in v.fields

    # --------------------------------- fitcox encoding attach
    # Gholam: سطح‌های دسته‌ای موقع برازش ثبت می‌شوند تا
    # survival سطر تازه را با همان کدگذاری dummy بخواند.
    def attach_encoding(it, a, requested, orig):
        out = orig(it, "fitcox", list(a), requested)
        mdl = out[0] if isinstance(out, (list, tuple)) else out
        if not is_model(mdl) or len(a) < 2:
            return out
        X = numeric(a[0])
        if X is None or X.size == 0:
            return out
        p = X.shape[1]
        cat = [False] * p
        rest = list(a[2:])
        for i in range(0, len(rest) - 1, 2):
            if text_of(rest[i]) is None:
                continue
            if text_of(rest[i]).strip().lower() != \
                    "categoricalpredictors":
                continue
            cv = rest[i + 1]
            ct = text_of(cv)
            if ct is not None:
                if ct.strip().lower() == "all":
                    cat = [True] * p
            else:
                ca = numeric(cv)
                if ca is not None and ca.size:
                    flat = ca.ravel(order="F")
                    if len(flat) == p and set(
                            np.unique(flat)) <= {0.0, 1.0} \
                            and not np.all(
                                flat == np.arange(1, p + 1)):
                        cat = [bool(v) for v in flat]
                    else:
                        for v in flat:
                            if v == int(v) and 1 <= v <= p:
                                cat[int(v) - 1] = True
        keep = np.isfinite(X).all(axis=1)
        T = numeric(a[1])
        if T is not None and T.shape[0] == X.shape[0]:
            keep &= np.isfinite(T).all(axis=1)
        levels = []
        for j in range(p):
            if cat[j]:
                levels.append(col(np.unique(X[keep, j])))
            else:
                levels.append(np.zeros((0, 0)))
        # Gholam: مبنای هر طبقه میانگین همان طبقه است
        # (مستند)؛ برای survival طبقه‌بندی‌شده ثبت می‌شود.
        strat_base = np.zeros((0, 0))
        for i in range(0, len(rest) - 1, 2):
            if text_of(rest[i]) is None or text_of(
                    rest[i]).strip().lower() != \
                    "stratification":
                continue
            strat = numeric(rest[i + 1])
            if strat is None or strat.shape[0] != X.shape[0]:
                continue
            keep_s = keep & np.isfinite(strat).all(axis=1)
            uniq = np.unique(strat[keep_s], axis=0)
            rows = []
            for lev in uniq:
                in_lev = keep_s & np.all(strat == lev, axis=1)
                row = []
                for j in range(p):
                    if cat[j]:
                        row += [0.0] * max(
                            len(np.unique(X[keep, j])) - 1, 0)
                    else:
                        row.append(float(X[in_lev, j].mean()))
                rows.append(row)
            strat_base = np.array(rows, dtype=float)
        fields = dict(mdl.data[0][0])
        fields["StratumBaseline"] = strat_base
        fields["CategoricalPredictors"] = np.array(
            [[1.0 if c else 0.0 for c in cat]])
        fields["CategoricalLevels"] = CellArray(
            [[lev] for lev in levels])
        return multi_out(it, [StructArray(
            list(fields), [[fields]])])

    # ------------------------------------------------ survival
    def encode(mdl, X):
        names = field_of(mdl, "PredictorNames")
        p = names.shape[0]
        if X.shape[1] != p:
            err("survival", "X هم‌ستون با پیش‌بین‌های مدل است")
        if "CategoricalLevels" not in mdl.fields:
            beta_len = len(np.asarray(
                field_of(mdl, "Coefficients").cols[0],
                dtype=float).ravel())
            if beta_len != p:
                err("survival", "مدل دسته‌ایِ بی‌کدگذاری "
                    "ثبت‌شده؛ با fitcox دوباره برازش شود")
            return X
        cat = np.asarray(
            field_of(mdl, "CategoricalPredictors"),
            dtype=float).ravel()
        levels_cell = field_of(mdl, "CategoricalLevels")
        cols = []
        for j in range(p):
            if not cat[j]:
                cols.append(X[:, j])
            else:
                levels = np.asarray(
                    levels_cell.data[j][0],
                    dtype=float).ravel()
                for lev in levels[1:]:
                    cols.append((X[:, j] == lev).astype(float))
                bad = ~np.isin(X[:, j], levels)
                if np.any(bad):
                    err("survival", "سطح دسته‌ای ناشناخته "
                        f"در ستون {j + 1}")
        return np.column_stack(cols) if cols else \
            np.zeros((X.shape[0], 0))

    def eval_block(times, cumhaz, hr, query, method):
        # Gholam: درون‌یابی خطی روی خود تابع بقای مبنا،
        # بعد توان نسبت خطر؛ بیرون بازه روش مستند اعمال
        # می‌شود.
        base = np.exp(-cumhaz)
        if query is None:
            return col(base ** hr), col(times)
        q = np.sort(np.asarray(query, dtype=float).ravel())
        lo, hi = times[0], times[-1]
        inside = np.interp(q, times, base)
        out = inside.copy()
        below, above = q < lo, q > hi
        if method == "nearest":
            out[below] = base[0]
            out[above] = base[-1]
        elif method == "linear":
            # Gholam: سطر پیش‌رو زمان تکراری دارد؛ شیب از
            # نخستین و واپسین قطعهٔ با زمان متمایز می‌آید.
            slope_lo = slope_hi = 0.0
            for i in range(len(times) - 1):
                if times[i + 1] > times[i]:
                    slope_lo = (base[i + 1] - base[i]) / \
                        (times[i + 1] - times[i])
                    break
            for i in range(len(times) - 2, -1, -1):
                if times[i + 1] > times[i]:
                    slope_hi = (base[i + 1] - base[i]) / \
                        (times[i + 1] - times[i])
                    break
            out[below] = base[0] + slope_lo * (q[below] - lo)
            out[above] = base[-1] + slope_hi * (q[above] - hi)
            out = np.clip(out, 0.0, 1.0)
        elif method == "next":
            out[below] = base[0]
            out[above] = np.nan
        elif method == "previous":
            out[below] = np.nan
            out[above] = base[-1]
        elif method == "none":
            out[below | above] = np.nan
        return col(out ** hr), col(q)

    def h_survival(it, a, requested):
        if len(a) < 1 or not is_model(a[0]):
            err("survival", "مدل fitcox می‌خواهد: "
                "s = survival(coxMdl)")
        mdl = a[0]
        rest = list(a[1:])
        # positional X / Stratification come before name-value
        positional = []
        while rest and text_of(rest[0]) is None:
            positional.append(rest.pop(0))
        if len(positional) > 2:
            err("survival", "حداکثر X و Stratification "
                "موقعیتی می‌گیرد")
        opts = name_value("survival", rest,
                          ["Time", "ExtrapolationMethod"])
        query = None
        if "Time" in opts:
            ta = numeric(opts["Time"])
            if ta is None or ta.size == 0:
                err("survival", "Time بردار حقیقی زمان‌هاست")
            query = ta.ravel(order="F")
        method = "nearest"
        if "ExtrapolationMethod" in opts:
            mt = text_of(opts["ExtrapolationMethod"])
            if mt is None or mt.strip().lower() not in (
                    "nearest", "linear", "next", "none",
                    "previous"):
                err("survival", "ExtrapolationMethod یکی از "
                    "'nearest'، 'linear'، 'next'، 'none' یا "
                    "'previous' است")
            method = mt.strip().lower()
        hazard = np.asarray(field_of(mdl, "Hazard"),
                            dtype=float)
        strat_levels = np.asarray(
            field_of(mdl, "Stratification"), dtype=float)
        stratified = strat_levels.size > 0 \
            and hazard.shape[1] >= 3
        beta = np.asarray(
            field_of(mdl, "Coefficients").cols[0],
            dtype=float).ravel()
        baseline = np.asarray(field_of(mdl, "Baseline"),
                              dtype=float).ravel()

        def block(level_idx):
            rows = hazard[hazard[:, 2] == level_idx + 1] \
                if stratified else hazard
            return rows[:, 0], rows[:, 1]

        if not positional:
            if not stratified:
                times, cumhaz = block(0)
                s, tout = eval_block(times, cumhaz, 1.0,
                                     query, method)
                return multi_out(it, [s, tout])
            cells, tcells = [], []
            for k in range(strat_levels.shape[0]):
                times, cumhaz = block(k)
                s, tout = eval_block(times, cumhaz, 1.0,
                                     query, method)
                cells.append([s])
                tcells.append([tout])
            return multi_out(it, [CellArray(cells),
                                  CellArray(tcells)])

        X = numeric(positional[0])
        if X is None or X.size == 0:
            err("survival", "X ماتریس پیش‌بین حقیقی است")
        design = encode(mdl, X)
        if design.shape[1] != len(beta):
            err("survival", "X با ضرایب مدل هم‌طول نیست")
        hr = np.exp((design - baseline) @ beta)
        if not stratified:
            if len(positional) > 1:
                err("survival", "مدل بی‌طبقه‌بندی "
                    "Stratification نمی‌گیرد")
            times, cumhaz = block(0)
            cols, tout = [], None
            for r in range(X.shape[0]):
                s, tout = eval_block(times, cumhaz, hr[r],
                                     query, method)
                cols.append(s.ravel())
            return multi_out(
                it, [np.column_stack(cols), tout])
        if len(positional) < 2:
            err("survival", "مدل طبقه‌بندی‌شده با X به "
                "Stratification هم نیاز دارد")
        strat = numeric(positional[1])
        if strat is None or strat.shape[0] != X.shape[0]:
            err("survival", "Stratification هم‌سطر با X است")
        cells, tcells = [], []
        for r in range(X.shape[0]):
            match = np.where(np.all(
                strat_levels == strat[r], axis=1))[0]
            if len(match) != 1:
                err("survival", "سطح Stratification "
                    "ناشناخته است")
            times, cumhaz = block(int(match[0]))
            # Gholam: نسبت خطر نسبت به مبنای همان طبقه
            # سنجیده می‌شود، نه مبنای کلی.
            hr_r = hr[r]
            if "StratumBaseline" in mdl.fields:
                sb = np.asarray(
                    field_of(mdl, "StratumBaseline"),
                    dtype=float)
                if sb.shape[0] == strat_levels.shape[0] \
                        and sb.shape[1] == len(beta):
                    hr_r = float(np.exp(
                        (design[r] - sb[int(match[0])])
                        @ beta))
            s, tout = eval_block(times, cumhaz, hr_r,
                                 query, method)
            cells.append([s])
            tcells.append([tout])
        return multi_out(it, [CellArray(cells),
                              CellArray(tcells)])

    HANDLERS = {"survival": h_survival}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1483_installed", False):
        _mr._statistics1483_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if guarded(self, name):
                if name in HANDLERS:
                    out = HANDLERS[name](self, list(args),
                                         requested)
                    if out is not None:
                        return out
                if name == "fitcox":
                    return attach_encoding(
                        self, list(args), requested,
                        orig_call_named)
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    out = {}
    out["survival"] = (
        lambda it, a: h_survival(it, list(a), 1),
        "s = survival(coxMdl)\n"
        "تابع بقای مدل Cox: بی‌ورودی بقای مبنا در زمان‌های "
        "Hazard؛ با X یک ستون برای هر سطر پیش‌بین؛ مدل "
        "طبقه‌بندی‌شده Stratification هم می‌خواهد و سلول "
        "برمی‌گرداند. گزینه‌ها 'Time' (درون‌یابی خطی بقای "
        "مبنا) و 'ExtrapolationMethod' ‏('nearest' پیش‌فرض، "
        "'linear'، 'next'، 'none'، 'previous'). خروجی دوم "
        "Tout زمان‌هاست.\n"
        "مثال: coxMdl = fitcox([0; 1; 0; 1], [1; 2; 3; 4]); "
        "[s, T] = survival(coxMdl, 1)",
        (-1, 2), CATEGORY.get("survival", "Statistics"))
    return out
