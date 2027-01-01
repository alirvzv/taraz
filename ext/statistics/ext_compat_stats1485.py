# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف نام‌بردهٔ پایان گام ۱۴۸۴ را می‌بندد:
# hazardratio روی مدل دسته‌ای و طبقه‌بندی‌شده. پروب روی درخت
# ۱۴۸۴ نشان داد هر دو فرم با خطای «در این گام پشتیبانی
# نمی‌شود» می‌ایستند، با این‌که کدگذاری دسته‌ای در گام ۱۴۸۳
# و مبنای هر طبقه همان‌جا ثبت شده بود.
"""Step 1485 (Lane 2, vertical toolbox depth): hazardratio
on categorical and stratified CoxModel.

Probe witness before this module (mr.run_source, tree at step
1484): hazardratio on a fitcox model with
'CategoricalPredictors',2 errored "مدل دسته‌ای در این گام
پشتیبانی نمی‌شود" and on a 'Stratification' model errored
"مدل طبقه‌بندی‌شده در این گام پشتیبانی نمی‌شود", although
the categorical encoding and per-stratum baseline were
attached to the model in step 1483.  Guard:
tests/statistics/test_vertical1485.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1485 sorts after _stats1484, so this
module's hazardratio is the outermost one.  mr.py untouched,
registry count unchanged (hazardratio already existed).

Documented semantics (MathWorks CoxModel.hazardratio
reference page, read 2027-01-01; no MATLAB code copied):
- hazard = hazardratio(coxMdl,X) is the hazard relative to
  the baseline, exp((x-Baseline)*Beta) in the encoded
  predictor space: categorical predictors enter as the k-1
  dummies of the fit (first level reference, baseline 0 for
  dummies), continuous predictors against their baseline
  (default mean(X)).
- hazard = hazardratio(coxMdl,X,Stratification) for a model
  trained with stratification: the stratification argument
  is required, has the same number of rows as X, and the
  baseline is the mean within that stratum (documented
  CoxModel Baseline default), so the same X in different
  strata can give different ratios only through the
  stratum baseline.
- 'Baseline',baseline overrides: scalar applies to all
  predictors, a row vector has one entry per predictor.
  Here a coefficient-length vector is read in encoded
  space (the stored Baseline property's space, step 1482)
  and a predictor-length vector differing from the
  coefficient count is encoded as a predictor row, so a
  categorical baseline level can be named directly.

Honest remainder (MATLAB is not on this machine): table and
categorical-typed X and Stratification, string/cell strata,
and exact error texts are named gaps, not verified facts.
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

    def err(msg):
        raise EvalError(f"hazardratio: {msg}")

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

    # Gholam: همان کدگذاری dummy گام ۱۴۸۳؛ سطر تازه دقیقاً
    # با سطح‌های زمان برازش خوانده می‌شود و سطح ناشناخته
    # خطای نام‌بردار است، نه صفر خاموش.
    def encode(mdl, X):
        names = field_of(mdl, "PredictorNames")
        p = names.shape[0]
        if X.shape[1] != p:
            err("X هم‌ستون با پیش‌بین‌های مدل است")
        if "CategoricalLevels" not in mdl.fields:
            beta_len = len(np.asarray(
                field_of(mdl, "Coefficients").cols[0],
                dtype=float).ravel())
            if beta_len != p:
                err("مدل دسته‌ایِ بی‌کدگذاری ثبت‌شده؛ "
                    "با fitcox دوباره برازش شود")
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
                bad = ~np.isin(X[:, j], levels)
                if np.any(bad):
                    err("سطح دسته‌ای ناشناخته "
                        f"در ستون {j + 1}")
                for lev in levels[1:]:
                    cols.append((X[:, j] == lev).astype(float))
        return np.column_stack(cols) if cols else \
            np.zeros((X.shape[0], 0))

    def h_hazardratio(it, a, requested):
        if len(a) < 2 or not is_model(a[0]):
            err("مدل fitcox و ماتریس پیش‌بین می‌خواهد: "
                "hazard = hazardratio(coxMdl, X)")
        mdl = a[0]
        rest = list(a[2:])
        strat_arg = None
        # Gholam: آرگومان سوم عددی یعنی طبقه‌بندی مستند؛
        # جفت نام‌مقدار 'Baseline' بعد از آن می‌آید.
        if rest and text_of(rest[0]) is None:
            strat_arg = rest[0]
            rest = rest[1:]
        opts = name_value("hazardratio", rest, ["Baseline"])
        beta = np.asarray(
            field_of(mdl, "Coefficients").cols[0],
            dtype=float).ravel()
        X = numeric(a[1])
        if X is None or X.size == 0:
            err("X ماتریس پیش‌بین حقیقی است")
        D = encode(mdl, X)
        if D.shape[1] != len(beta):
            err("X هم‌ستون با پیش‌بین‌های مدل است")
        levels = np.asarray(field_of(mdl, "Stratification"),
                            dtype=float)
        stratified = levels.size > 0
        baseline = np.asarray(field_of(mdl, "Baseline"),
                              dtype=float).ravel()
        # Gholam: مبنای هر سطر؛ طبقه‌بندی‌شده یعنی میانگین
        # همان طبقه (ثبت گام ۱۴۸۳)، وگرنه Baseline مدل.
        rows_base = np.tile(baseline, (X.shape[0], 1))
        if stratified:
            if strat_arg is None:
                err("مدل طبقه‌بندی‌شده آرگومان Stratification "
                    "می‌خواهد: hazardratio(coxMdl, X, S)")
            S = numeric(strat_arg)
            if S is None or S.shape[0] != X.shape[0] \
                    or S.shape[1] != levels.shape[1]:
                err("Stratification هم‌سطر با X و هم‌ستون "
                    "با طبقه‌های مدل است")
            strat_base = np.asarray(
                field_of(mdl, "StratumBaseline"),
                dtype=float) if "StratumBaseline" in \
                mdl.fields else np.zeros((0, 0))
            for i in range(X.shape[0]):
                hit = np.where(np.all(
                    levels == S[i], axis=1))[0]
                if len(hit) == 0:
                    err("سطح طبقه‌بندی ناشناخته "
                        f"در سطر {i + 1}")
                if strat_base.shape == (levels.shape[0],
                                        len(beta)):
                    rows_base[i] = strat_base[hit[0]]
        elif strat_arg is not None:
            err("مدل طبقه‌بندی نشده است؛ آرگومان "
                "Stratification نمی‌گیرد")
        if "Baseline" in opts:
            ba = numeric(opts["Baseline"])
            p = field_of(mdl, "PredictorNames").shape[0]
            if ba is None or ba.size not in (1, len(beta), p):
                err("Baseline اسکالر یا بردار سطری "
                    "هم‌طول پیش‌بین‌ها یا ضرایب است")
            flat = ba.ravel(order="F")
            if ba.size == 1:
                rows_base = np.full_like(rows_base, flat[0])
            elif ba.size == len(beta):
                rows_base = np.tile(flat, (X.shape[0], 1))
            else:
                # Gholam: بردار هم‌طول پیش‌بین‌ها سطر
                # پیش‌بین است و مثل X کدگذاری می‌شود.
                rows_base = np.tile(
                    encode(mdl, flat.reshape(1, -1))[0],
                    (X.shape[0], 1))
        return multi_out(it, [col(np.exp(
            np.sum((D - rows_base) * beta, axis=1)))])

    HANDLERS = {"hazardratio": h_hazardratio}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1485_installed", False):
        _mr._statistics1485_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if name in HANDLERS and guarded(self, name) \
                    and args and is_model(args[0]):
                out = HANDLERS[name](self, list(args),
                                     requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    out = {}
    out["hazardratio"] = (
        lambda it, a: h_hazardratio(it, list(a), 1),
        "hazard = hazardratio(coxMdl, X)\n"
        "خطر نسبی مدل Cox نسبت به Baseline: "
        "exp((X-Baseline)*Beta) در فضای کدگذاری‌شده؛ "
        "پیش‌بین دسته‌ای با dummyهای k-1 برازش خوانده "
        "می‌شود (سطح نخست مرجع) و مدل طبقه‌بندی‌شده "
        "آرگومان سوم می‌خواهد: hazardratio(coxMdl,X,S) "
        "با مبنای میانگین همان طبقه. گزینهٔ 'Baseline' "
        "مبنا را عوض می‌کند (اسکالر یا بردار هم‌طول "
        "پیش‌بین‌ها یا ضرایب).\n"
        "مثال: coxMdl = fitcox([0; 1; 0; 1], [1; 2; 3; 4]); "
        "hazard = hazardratio(coxMdl, 1)",
        (-1, 1), CATEGORY.get("hazardratio", "Statistics"))
    return out
