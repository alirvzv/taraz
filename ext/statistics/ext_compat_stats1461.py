# -*- coding: utf-8 -*-
# Gholam: این فایل anova(mdl) را می‌سازد؛ متد مستند مدل خطی که
# اصلاً نبود و اسکریپت واقعی متلب روی آن می‌مرد. جدول component
# و summary هر دو با عدد از بازبرازش زیرمدل‌ها درمی‌آیند، نه از
# فرمول حدسی. کنارش Weights روی مدل fitlm و دادهٔ ورودی روی مدل
# stepwiselm ذخیره می‌شود تا anova روی آن‌ها هم کار کند.
"""Step 1461 (Lane 2, vertical toolbox depth): anova(mdl).

Probe witness before this module: anova did not exist at all
("undefined function: anova; did you mean anova1?") -- the
missing LinearModel method named as open in the step-1441 note.
Guard: tests/statistics/test_vertical1461.py, 63 cases, 15/63
before (only error/regression cases) and 63/63 after.
Builtin count +1 (anova is new);
fitlm/stepwiselm are overrides that only add stored fields.

Why the file name: ext modules load with ext_compat* last, in
basename order inside each group (mr._ext_module_paths).  The
_stats suffix sorts this module after ext_compat_stats1453, so
its fitlm wrapper sits on top of step 1441's (which stores
Variables) and its stepwiselm wrapper on top of the core one;
mr.py untouched, no shared index edited.

Documented semantics added (MathWorks LinearModel anova page,
R2024a; no MATLAB code copied):

- tbl = anova(mdl): component ANOVA table, one row per term
  except the intercept, plus an Error row; columns SumSq, DF,
  MeanSq, F, pValue; row names are the term names and 'Error'.
  F = MeanSq/MSE with MSE = SSE/DFE, pValue from F(DF, DFE);
  the Error row carries NaN F/pValue.
- tbl = anova(mdl,'component',sstype), sstype 'h' (default),
  1, 2 or 3 ('components' also accepted, as in the documented
  example).  Every SumSq is a residual-sum-of-squares reduction
  R(base) - R(base + term) between two refitted submodels:
  type 1 adds the term after the preceding terms only; type 2
  and 'h' add it to all terms that do not contain it (so a main
  effect is tested without the interaction/power terms built on
  it, matching the documented Age vs Age^2 example where the
  Age F is not the squared t); type 3 is drop-one from the full
  model.  For continuous terms 'h' and 2 coincide here; their
  documented difference is the categorical hierarchy, and
  fitlm has no categorical predictors yet.
- tbl = anova(mdl,'summary'): Total / Model / Residual rows,
  Model split into Linear and Nonlinear when both kinds of term
  are present (Nonlinear SumSq = R(linear-only) - R(full),
  Linear SumSq = Model SumSq - Nonlinear SumSq, both F against
  the full-model MSE), and Residual split into Lack of fit /
  Pure error when replicated predictor rows exist (pure error
  is the pooled within-replication sum of squares; the
  lack-of-fit F compares its mean square to pure error).
  Without an intercept, Total/Model are about zero (DF n and
  the coefficient count), matching the model's SST/SSR fields.
- Weighted fitlm models: the wrapper stores the used-row
  Weights on the model and every refit is weighted least
  squares, so SumSq are weighted sums of squares.  A model
  whose stored SSE does not match the (weighted) refit -- a
  robust fit, a hand-built struct, a pre-1461 weighted model --
  raises a named error instead of invented numbers, as do
  fitglm and fitnlm models (their anova forms are separate).
- stepwiselm models gain the stored input data (Variables /
  InputData, PredictorNames, ResponseName, VariableNames,
  NumPredictors, NumVariables) and CoefficientNames / SSE /
  MSE / SST / SSR / Fitted / Residuals.Raw, computed from the
  in-model terms, so anova works on them too.

Oracles in the guard, independent of this path: hand OLS/WLS
submodel refits with numpy lstsq for every sstype, the
documented identities (type 3 SumSq = t^2 * MSE for one-DF
terms, component type 1 sums to SSR, summary partitions sum
to SST/SSE), a balanced two-factor design whose ANOVA sums of
squares are known in closed form, hand pure-error/lack-of-fit
arithmetic, and Monte Carlo F calibration under the null.

Honest remainder: categorical-variable grouping (one row per
categorical variable) is unreachable because fitlm itself
rejects 'CategoricalVars'; robust-fit anova is a named error,
not a number; summary sub-row names are plain ('Linear', not
the dotted display form) -- unverified against MATLAB, which
is not on this machine.  No new dependency beyond numpy/scipy.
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

    def err(msg):
        raise EvalError(f"anova: {msg}")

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

    def scalar_of(v):
        a = numeric(v)
        if a is not None and a.size == 1:
            return float(a.ravel()[0])
        return None

    # ------------------------------------------ fitlm Weights store
    def enrich_fitlm_weights(a, mdl):
        """Store used-row Weights on a fitlm model.

        غلام: بدون وزن‌های ذخیره‌شده، anova مدل وزن‌دار را نمی‌شود
        درست بازبرازش کرد؛ وزن سطرهای استفاده‌شده روی مدل می‌نشیند
        و بقیهٔ فیلدها دست‌نخورده از fitlm قبلی می‌آیند.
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
        if rest:
            t = text_of(rest[0])
            if (t is not None and (t.strip().lower() in SPEC_WORDS
                                   or "~" in t)) or (
                    isinstance(rest[0], np.ndarray)
                    and rest[0].size > 0):
                rest = rest[1:]
        opts = {}
        if len(rest) % 2 == 0:
            for i in range(0, len(rest), 2):
                key = text_of(rest[i])
                if key is not None:
                    opts[key.strip().lower()] = rest[i + 1]
        if "weights" not in opts:
            return mdl
        w_a = numeric(opts["weights"])
        if w_a is None:
            return mdl
        w = w_a.ravel()
        if len(w) != len(y):
            return mdl
        # غلام: همان قاعدهٔ حذف سطر گام ۱۴۴۱ (Exclude + سطر
        # گمشده) تا وزن‌ها با Variables هم‌سطر بمانند.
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
        fields = fields_dict(mdl)
        table = fields.get("Variables")
        if isinstance(table, TableArray) \
                and table.height != int(keep.sum()):
            return mdl
        fields["Weights"] = w[keep].reshape(-1, 1).copy()
        return StructArray(list(fields), [[fields]])

    def fitlm(it, a):
        out = ORIG["fitlm"](it, list(a))
        # غلام: فقط مدل (خروجی اول) غنی می‌شود و شکل خروجی
        # چندخروجی عوض نمی‌شود؛ همان قرارداد گام ۱۴۴۱.
        if isinstance(out, StructArray):
            return enrich_fitlm_weights(a, out)
        outs = getattr(out, "outs", None)
        if outs:
            outs = list(outs)
            outs[0] = enrich_fitlm_weights(a, outs[0])
            return type(out)(outs)
        return out

    # --------------------------------------- stepwiselm storage
    def enrich_stepwiselm(a, mdl):
        """Add stored input data + SSE family to a stepwiselm model.

        غلام: مدل stepwiselm نه دادهٔ ورودی داشت نه SSE و نه
        CoefficientNames؛ بدون آن‌ها anova و dwtest(mdl) رویش
        نمی‌نشینند. فیلدهای تازه از جمله‌های درون مدل حساب
        می‌شوند و فیلدهای قبلی دست‌نخورده می‌مانند.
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
        fields = fields_dict(mdl)
        if "Variables" in fields:
            return mdl
        keep = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
        Xk, yk = X[keep], y[keep]
        p = X.shape[1]
        pred_names = [f"x{i + 1}" for i in range(p)]
        in_model = numeric(fields.get("InModel"))
        beta = numeric(fields.get("Beta"))
        if in_model is None or beta is None:
            return mdl
        in_model = in_model.ravel().astype(bool)
        beta = beta.ravel()
        if len(in_model) != p or len(beta) != p + 1:
            return mdl
        # غلام: Beta گام‌به‌گام با صفر پر شده؛ طرح واقعی فقط
        # عرض از مبدأ و پیش‌بین‌های درون مدل است.
        D = np.column_stack([np.ones(len(yk)), Xk[:, in_model]])
        b = np.concatenate([[beta[0]], beta[1:][in_model]])
        fitted = D @ b
        resid = yk - fitted
        sse = float(resid @ resid)
        sst = float(((yk - yk.mean()) ** 2).sum())
        dfe = scalar_of(fields.get("DFE"))
        if dfe is None:
            dfe = float(len(yk) - D.shape[1])
        coef_names = ["(Intercept)"] + [
            pred_names[j] for j in range(p) if in_model[j]]

        def make_table():
            cols = [Xk[:, j].reshape(-1, 1).copy()
                    for j in range(p)]
            cols.append(yk.reshape(-1, 1).copy())
            return TableArray(pred_names + ["y"], cols)

        resid_fields = {"Raw": resid.reshape(-1, 1).copy()}
        fields.update({
            "Variables": make_table(),
            "InputData": make_table(),
            "PredictorNames": CellArray([list(pred_names)]),
            "ResponseName": "y",
            "VariableNames": CellArray([pred_names + ["y"]]),
            "NumPredictors": np.array([[float(p)]]),
            "NumVariables": np.array([[float(p + 1)]]),
            "CoefficientNames": CellArray(
                [[name] for name in coef_names]),
            "SSE": np.array([[sse]]),
            "MSE": np.array([[sse / dfe if dfe else np.nan]]),
            "SST": np.array([[sst]]),
            "SSR": np.array([[sst - sse]]),
            "Fitted": fitted.reshape(-1, 1).copy(),
            "Residuals": StructArray(
                list(resid_fields), [[resid_fields]]),
            "NumCoefficients": np.array([[float(D.shape[1])]]),
            "NumEstimatedCoefficients": np.array(
                [[float(D.shape[1])]]),
        })
        return StructArray(list(fields), [[fields]])

    def stepwiselm(it, a):
        out = ORIG["stepwiselm"](it, list(a))
        if isinstance(out, StructArray):
            return enrich_stepwiselm(a, out)
        outs = getattr(out, "outs", None)
        if outs:
            outs = list(outs)
            outs[0] = enrich_stepwiselm(a, outs[0])
            return type(out)(outs)
        return out

    # ---------------------------------------------------- anova
    def model_parts(mdl):
        """Design, response, weights and term structure of a model.

        غلام: طرح از Variables و CoefficientNames بازسازی می‌شود
        (همان راه گام ۱۴۴۱) تا جمله‌های تعامل و توان هم ستون
        واقعی خودشان را داشته باشند.
        """
        fields = fields_dict(mdl)
        if not fields:
            err("ورودی مدل خطی fitlm/stepwiselm است: "
                "tbl = anova(mdl)")
        if "Distribution" in fields:
            err("فرم anova(mdl) این‌جا برای مدل خطی fitlm است، "
                "نه مدل fitglm؛ برای مقایسهٔ مدل‌های تعمیم‌یافته "
                "از coefTest یا اختلاف Deviance استفاده کن")
        if "ModelFun" in fields:
            err("فرم anova(mdl) این‌جا برای مدل خطی fitlm است، "
                "نه مدل fitnlm")
        table = fields.get("Variables", fields.get("InputData"))
        if not isinstance(table, TableArray):
            err("این مدل دادهٔ ورودی ذخیره‌شده (Variables) ندارد؛ "
                "مدل را با fitlm یا stepwiselm بساز")
        cols = {}
        for name, col in zip(table.names, table.cols):
            arr = numeric(col)
            if arr is not None:
                cols[name] = arr.ravel()
        resp = text_of(fields.get("ResponseName")) \
            if fields.get("ResponseName") is not None else None
        if resp is None or resp not in cols:
            resp = table.names[-1]
        if resp not in cols:
            err("ستون پاسخ در دادهٔ ذخیره‌شدهٔ مدل نیست")
        y = cols[resp]
        n = len(y)
        names = cellstr(fields.get("CoefficientNames"))
        if not names:
            err("مدل CoefficientNames ندارد؛ طرح از روی آن "
                "ساخته نمی‌شود")
        D = []
        term_factors = []
        for term in names:
            if term == "(Intercept)":
                D.append(np.ones(n))
                term_factors.append(None)
                continue
            col = np.ones(n)
            factors = {}
            for factor in term.split(":"):
                if "^" in factor:
                    base, pw = factor.rsplit("^", 1)
                    try:
                        pw = float(pw)
                    except ValueError:
                        err(f"جملهٔ «{term}» خوانده نمی‌شود")
                else:
                    base, pw = factor, 1.0
                if base not in cols:
                    err(f"پیش‌بین «{base}» در دادهٔ ذخیره‌شدهٔ "
                        "مدل نیست")
                # غلام: عامل‌ها با توانشان نگه داشته می‌شوند تا
                # «دربرگرفتن» سلسله‌مراتبی درست سنجیده شود؛
                # x1 در x1^2 هست ولی x1^2 در x1:x2 نیست.
                factors[base] = factors.get(base, 0.0) + pw
                col = col * cols[base] ** pw
            D.append(col)
            term_factors.append(factors)
        D = np.column_stack(D) if D else np.zeros((n, 0))
        w = None
        if fields.get("Weights") is not None:
            w_a = numeric(fields["Weights"])
            if w_a is not None and w_a.size == n:
                w = w_a.ravel().astype(float)
        pred_cols = [cols[name] for name in table.names
                     if name != resp and name in cols]
        return fields, y, D, names, term_factors, w, pred_cols

    def rss(D, y, w, idx):
        """(Weighted) residual SS of the submodel with columns idx.

        غلام: هر SumSq اختلاف RSS دو زیرمدل بازبرازش‌شده است؛
        ستون خالی یعنی مدل صفر و RSS همان مجموع مربع وزن‌دار y.
        """
        if w is None:
            sw = np.ones(len(y))
        else:
            sw = np.sqrt(w)
        yw = y * sw
        if not idx:
            return float(yw @ yw)
        Dw = D[:, list(idx)] * sw[:, None]
        coef, *_ = np.linalg.lstsq(Dw, yw, rcond=None)
        r = yw - Dw @ coef
        return float(r @ r)

    def f_pvalue(F, df1, df2):
        from scipy import stats as st
        if not np.isfinite(F) or df1 <= 0 or df2 <= 0:
            return float("nan")
        return float(st.f.sf(F, df1, df2))

    def make_table(row_names, rows):
        cols = [np.array([[r[j]] for r in rows], dtype=float)
                for j in range(5)]
        return TableArray(
            ["SumSq", "DF", "MeanSq", "F", "pValue"], cols,
            rownames=list(row_names))

    def anova(it, a):
        a = list(a)
        if not a or len(a) > 3:
            err("tbl = anova(mdl[, 'component'|'summary'[, sstype]])")
        if not isinstance(a[0], StructArray):
            err("ورودی مدل خطی fitlm/stepwiselm است: "
                "tbl = anova(mdl)؛ برای دادهٔ خام anova1 و "
                "anova2 و anovan هست")
        anovatype = "component"
        sstype = "h"
        if len(a) >= 2:
            t = text_of(a[1])
            if t is None:
                err("anovatype رشته است: 'component' یا 'summary'")
            anovatype = t.strip().lower()
            if anovatype == "components":
                anovatype = "component"
            if anovatype not in ("component", "summary"):
                err("anovatype یکی از 'component' (پیش‌فرض) و "
                    "'summary' است")
        if len(a) == 3:
            if anovatype != "component":
                err("sstype فقط با 'component' می‌آید")
            t = text_of(a[2])
            if t is not None:
                sstype = t.strip().lower()
                if sstype not in ("h", "1", "2", "3"):
                    err("sstype یکی از 'h' (پیش‌فرض) و 1 و 2 و 3 است")
            else:
                v = scalar_of(a[2])
                if v is None or v not in (1.0, 2.0, 3.0):
                    err("sstype یکی از 'h' (پیش‌فرض) و 1 و 2 و 3 است")
                sstype = str(int(v))

        fields, y, D, names, term_factors, w, pred_cols = \
            model_parts(a[0])
        n = len(y)
        p_all = D.shape[1]
        has_intercept = bool(names) and names[0] == "(Intercept)"
        term_idx = [j for j in range(p_all)
                    if names[j] != "(Intercept)"]
        base_idx = [0] if has_intercept else []
        dfe = scalar_of(fields.get("DFE"))
        if dfe is None:
            dfe = float(n - p_all)
        dfe = int(round(dfe))
        if dfe <= 0:
            err("درجهٔ آزادی خطا صفر است؛ مشاهدهٔ بیشتری بده")
        sse_full = rss(D, y, w, list(range(p_all)))
        stored_sse = scalar_of(fields.get("SSE"))
        if stored_sse is not None and not np.isclose(
                sse_full, stored_sse, rtol=1e-6,
                atol=1e-9 * max(1.0, abs(stored_sse))):
            # غلام: ناسازگاری SSE یعنی برازش robust یا وزن‌های
            # ذخیره‌نشده؛ عدد حدسی ساخته نمی‌شود، خطا نام‌دار است.
            err("SSE ذخیره‌شدهٔ مدل با بازبرازش (وزن‌دار) نمی‌خواند؛ "
                "anova برای برازش robust یا مدل وزن‌دار قدیمی "
                "عدد نمی‌سازد؛ مدل را با fitlm دوباره بساز")
        mse = sse_full / dfe

        if anovatype == "component":
            row_names = []
            rows = []
            for pos, j in enumerate(term_idx):
                if sstype == "1":
                    # غلام: نوع ۱ ترتیبی است؛ جمله بعد از
                    # جمله‌های پیش از خودش وارد می‌شود.
                    before = base_idx + term_idx[:pos]
                elif sstype == "3":
                    before = base_idx + [k for k in term_idx
                                         if k != j]
                else:
                    # غلام: نوع ۲ و h: جمله به مدلی اضافه می‌شود
                    # که جمله‌های ساخته‌شده روی خودش (تعامل و
                    # توانش) را ندارد؛ برای همین F اثر اصلی با
                    # مربع t یکی نیست وقتی جملهٔ بالاتر هست.
                    mine = term_factors[j] or {}
                    # غلام: جمله‌ای که این جمله را در بر می‌گیرد
                    # (هر عامل با توان دست‌کم برابر) از پایه
                    # کنار می‌رود؛ x1 در برابر x1:x2 و x1^2
                    # همین‌طور می‌افتد، ولی x1^2 در برابر x1:x2
                    # نمی‌افتد.
                    def contains(k):
                        other = term_factors[k] or {}
                        return all(other.get(b, 0.0) >= pw
                                   for b, pw in mine.items()) \
                            and other != mine
                    before = base_idx + [
                        k for k in term_idx
                        if k != j and not contains(k)]
                ss = rss(D, y, w, before) - rss(
                    D, y, w, before + [j])
                ss = max(ss, 0.0)
                F = (ss / 1.0) / mse if mse > 0 else float("nan")
                row_names.append(names[j])
                rows.append([ss, 1.0, ss, F,
                             f_pvalue(F, 1, dfe)])
            row_names.append("Error")
            rows.append([sse_full, float(dfe), mse,
                         float("nan"), float("nan")])
            return make_table(row_names, rows)

        # summary
        if w is None:
            wv = np.ones(n)
        else:
            wv = w
        if has_intercept:
            ybar = float((wv * y).sum() / wv.sum())
            sst = float((wv * (y - ybar) ** 2).sum())
            df_total = n - 1
        else:
            # غلام: بی‌عرض از مبدأ مجموع کل حول صفر است، همان
            # قرارداد SST خود مدل.
            sst = float((wv * y ** 2).sum())
            df_total = n
        ss_model = sst - sse_full
        df_model = len(term_idx) if has_intercept else p_all
        row_names = ["Total", "Model"]
        rows = [
            [sst, float(df_total),
             sst / df_total if df_total else float("nan"),
             float("nan"), float("nan")],
        ]
        F_model = (ss_model / df_model) / mse \
            if df_model and mse > 0 else float("nan")
        rows.append([ss_model, float(df_model),
                     ss_model / df_model if df_model
                     else float("nan"),
                     F_model, f_pvalue(F_model, df_model, dfe)])
        linear_idx = [j for j in term_idx
                      if len(term_factors[j] or {}) == 1
                      and list((term_factors[j] or {}).values())
                      == [1.0]]
        nonlinear_idx = [j for j in term_idx
                         if j not in linear_idx]
        if linear_idx and nonlinear_idx:
            # غلام: بخش غیرخطی افزایش RSS با حذف جمله‌های
            # غیرخطی است و بخش خطی باقی‌ماندهٔ Model؛ F هر دو
            # با MSE مدل کامل سنجیده می‌شود.
            ss_nonlin = rss(D, y, w, base_idx + linear_idx) \
                - sse_full
            ss_nonlin = max(ss_nonlin, 0.0)
            ss_lin = ss_model - ss_nonlin
            for label, ss, df in (
                    ("Linear", ss_lin, len(linear_idx)),
                    ("Nonlinear", ss_nonlin, len(nonlinear_idx))):
                F = (ss / df) / mse if mse > 0 else float("nan")
                row_names.append(label)
                rows.append([ss, float(df), ss / df, F,
                             f_pvalue(F, df, dfe)])
        row_names.append("Residual")
        rows.append([sse_full, float(dfe), mse,
                     float("nan"), float("nan")])
        if pred_cols:
            # غلام: تکرار یعنی سطر پیش‌بین یکسان؛ خطای خالص
            # مجموع مربع درون گروه‌های تکرار است و باقی‌ماندهٔ
            # آن عدم برازش.
            keys = {}
            for i in range(n):
                key = tuple(float(c[i]) for c in pred_cols)
                keys.setdefault(key, []).append(i)
            ss_pure = 0.0
            df_pure = 0
            for idxs in keys.values():
                if len(idxs) < 2:
                    continue
                idxs = np.array(idxs)
                wg = wv[idxs]
                yg = y[idxs]
                mean_g = float((wg * yg).sum() / wg.sum())
                ss_pure += float((wg * (yg - mean_g) ** 2).sum())
                df_pure += len(idxs) - 1
            df_lof = dfe - df_pure
            if df_pure > 0 and df_lof > 0:
                ss_lof = max(sse_full - ss_pure, 0.0)
                ms_lof = ss_lof / df_lof
                ms_pure = ss_pure / df_pure
                F = ms_lof / ms_pure if ms_pure > 0 \
                    else float("nan")
                row_names.append("Lack of fit")
                rows.append([ss_lof, float(df_lof), ms_lof, F,
                             f_pvalue(F, df_lof, df_pure)])
                row_names.append("Pure error")
                rows.append([ss_pure, float(df_pure), ms_pure,
                             float("nan"), float("nan")])
        return make_table(row_names, rows)

    def entry(name, fn, note=None, arity=None):
        help_text = HELP.get(name, name)
        if note:
            help_text = help_text + "\n" + note
        return (fn, help_text,
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "آمار و احتمال"))

    return {
        "anova": (
            anova,
            "tbl = anova(mdl) یا anova(mdl,'summary') یا "
            "anova(mdl,'component',sstype)\n"
            "جدول تحلیل واریانس مدل خطی fitlm/stepwiselm: "
            "component (پیش‌فرض) برای هر جمله به‌جز عرض از مبدأ "
            "SumSq و DF و MeanSq و F و pValue می‌دهد و ردیف Error "
            "دارد؛ sstype یکی از 'h' (پیش‌فرض) و 1 و 2 و 3 است. "
            "summary ردیف‌های Total و Model و Residual دارد، Model "
            "را به Linear و Nonlinear و Residual را در صورت تکرار "
            "به Lack of fit و Pure error می‌شکند.\n"
            # غلام (گام ۱۴۶۴): مثال خودبسنده شد؛ X و y تعریف‌نشده
            # سوئیت هسته (every help example runs) را می‌شکست
            "مثال: mdl = fitlm([1;2;3;4],[2;4;5;8]); "
            "tbl = anova(mdl)",
            (-1, 1), "آمار و احتمال"),
        "fitlm": entry(
            "fitlm", fitlm,
            "مدل وزن‌دار وزن‌های سطرهای استفاده‌شده را در "
            "mdl.Weights نگه می‌دارد تا anova(mdl) بازبرازش "
            "وزن‌دار درست بزند."),
        "stepwiselm": entry(
            "stepwiselm", stepwiselm,
            "مدل دادهٔ ورودی (Variables و نام‌ها) و "
            "CoefficientNames و SSE و MSE و SST و SSR و Fitted و "
            "Residuals.Raw را هم نگه می‌دارد تا anova(mdl) و "
            "dwtest(mdl) رویش کار کنند."),
    }
