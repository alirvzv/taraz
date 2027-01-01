# -*- coding: utf-8 -*-
# Gholam: aoctool مستند MATLAB (تحلیل کوواریانس یک‌طرفه) تعریف‌نشده
# بود؛ این فایل فرم برگشتی غیرتعاملی مستندش را می‌بندد:
# [h,atab,ctab,stats]=aoctool(x,y,group,...) با هر پنج مدل مستند و
# قید جمع‌صفر انحراف‌های گروهی. fitglme در همین گام رد شد: مدل
# آمیختهٔ تعمیم‌یافته (انتگرال‌گیری لاپلاس/PQL، تجزیهٔ فرمول،
# کوواریانس اثر تصادفی و شیء مدل) هستهٔ صادقانهٔ یک‌گامی ندارد و
# نسخهٔ فقط‌گاوسی‌اش fitlme با نام اشتباه می‌شد. معناشناسی از مستند
# MathWorks است و هیچ کد MATLAB کپی نشده.
"""Step 1523 (Lane 2, vertical toolbox depth): documented MATLAB
``aoctool`` (one-way analysis of covariance), headless return form.

Probe witness before this module (mr.run_source, tree at step
1522): ``[h,a,c,s]=aoctool([1;2;3;4],[2;4;5;8],[1;1;2;2])``
errored "undefined function: aoctool"; ``fitglme`` likewise
undefined and rejected this step (see the Persian header note).

Documented semantics (MathWorks aoctool reference page; no MATLAB
code copied):
- ``[h,atab,ctab,stats] = aoctool(x,y,group[,alpha[,xname,yname,
  gname[,displayopt[,model]]]])``; ``group`` may be a numeric
  vector, cell array of strings, character array or categorical.
  Rows with missing (NaN) values are removed.  ``alpha`` (default
  0.05) sets the prediction-interval confidence level in the GUI;
  headless it is validated and otherwise unused.  ``displayopt``
  is ``'on'`` (default) or ``'off'``.
- ``model`` is one of ``'same mean'`` (y = a), ``'separate means'``
  (y = a + a_i), ``'same line'`` (y = a + b x), ``'parallel lines'``
  (y = a + a_i + b x) or ``'separate lines'`` (default;
  y = a + a_i + (b + b_i) x), with sum-to-zero constraints
  sum(a_i) = sum(b_i) = 0, so the ctab group rows are deviations
  from the common intercept/slope (the documented carsmall example:
  group intercept = Intercept + its deviation row).
- ``atab`` is the ANOVA cell table (Source, d.f., Sum Sq, Mean Sq,
  F, Prob>F) testing whether intercepts/slopes are all the same;
  ``ctab`` is the coefficient cell table (Term, Estimate,
  Std. Err., t, Prob>|t|); ``stats`` is the structure for a
  follow-up ``multcompare`` (fields source='aoctool', gnames, n,
  s, df, model as 1..5 in the documented model order above, plus
  per-group intercepts/slopes of the fitted model and, since step
  1524, slopecov/intercov/pmm/pmmcov: covariance matrices of the
  per-group slopes and intercepts and the population marginal
  means (each group's fitted line at the overall mean of x) with
  their covariance, all from cov = mse*inv(X'X), for multcompare).
- ``h`` is a vector of handles to the fitted line objects.  Taraz
  has no interactive figure, so (the cusum/qqplot precedent) the
  fit is computed headless and ``h`` holds one numeric line handle
  per group from the existing ``plot`` handle convention, for both
  displayopt values; the interactive GUI itself is not reproduced.

Hand oracle (guard test): groups x=[0,1,2] each, y1=[1,2,4],
y2=[3,4,4].  Separate lines: group lines 5/6+3x/2 and 19/6+x/2, so
Intercept=2, deviations -7/6/+7/6, Slope=1, slope deviations
+1/2/-1/2, SSE=1/3 on df=2, s=sqrt(1/6).  atab sequential sums of
squares: group 8/3, x 4, interaction 1, Error 1/3, Total 8, with
F = 16, 24, 6 against MSE=1/6.

Honest remainder (MATLAB is not on this machine): the atab row
order and sequential (nested-model) sum-of-squares decomposition,
the ctab column headings beyond Term/Estimate, the exact stats
field set, empty-name defaults ('x'/'y'/'group') and h under
displayopt 'off' are stated assumptions from the documented shape,
not verified facts.  Since step 1524 ``multcompare`` consumes
this stats structure (ext_compat1524); its default Estimate
'pmm' is a labelled assumption there, as the current multcompare
page does not state the aoctool default explicitly.  Table input
is a named error.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    CharArray = H["CharArray"]
    StringArray = H["StringArray"]
    CategoricalArray = H["CategoricalArray"]
    stats_mod = H["lazy_import"]("scipy.stats")

    MODELS = ["same mean", "separate means", "same line",
              "parallel lines", "separate lines"]
    # Gholam: هر مدل کدام بلوک‌ها را دارد: انحراف عرض از مبدأ
    # گروهی، شیب مشترک، انحراف شیب گروهی
    BLOCKS = {1: (False, False, False), 2: (True, False, False),
              3: (False, True, False), 4: (True, True, False),
              5: (True, True, True)}

    def err(msg):
        raise EvalError(f"aoctool: {msg}")

    def numeric(v):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StructArray, CharArray, StringArray,
                    CategoricalArray)):
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def vector(v, name):
        a = numeric(v)
        if a is None or a.size == 0 or 1 not in a.shape:
            err(f"{name} بردار عددی ناتهی باشد")
        return a.ravel(order="F")

    def group_labels(v, n):
        # Gholam: برچسب گروه از عدد، سلولی رشته‌ای، ماتریس نویسه‌ای
        # یا categorical؛ خروجی (برچسب‌ها، شاخص هر ردیف یا -1 برای
        # گمشده) با ترتیب نخستین ظهور مرتب‌شدهٔ مستند گروه‌ها
        raw = None
        if isinstance(v, CellArray):
            flat = [v.data[r][c] for r in range(v.shape[0])
                    for c in range(v.shape[1])]
            raw = [text_of(t) for t in flat]
            if any(t is None for t in raw):
                err("group سلولی باید همه رشته باشد")
        elif isinstance(v, CharArray):
            raw = [row.rstrip() for row in v.rows] \
                if hasattr(v, "rows") else None
            if raw is None:
                err("group نویسه‌ای پشتیبانی نمی‌شود")
        elif isinstance(v, StringArray):
            raw = [str(t) for t in np.asarray(v.data).ravel()] \
                if hasattr(v, "data") else None
            if raw is None:
                err("group رشته‌ای پشتیبانی نمی‌شود")
        elif isinstance(v, CategoricalArray):
            cats = list(getattr(v, "categories", []) or [])
            codes = np.asarray(getattr(v, "codes", []),
                                 dtype=float).ravel()
            if not cats or codes.size != n:
                err("group categorical خوانا نیست")
            raw = [None if not np.isfinite(c) or c < 1
                   else str(cats[int(c) - 1]) for c in codes]
            labels = [str(c) for c in cats]
            idx = np.array([-1 if r is None else labels.index(r)
                            for r in raw])
            return labels, idx
        else:
            a = numeric(v)
            if a is None or 1 not in a.shape:
                err("group بردار عددی یا سلولی رشته‌ای یا "
                    "categorical باشد")
            vals = a.ravel(order="F")
            if vals.size != n:
                err("group هم‌طول x و y باشد")
            if np.any(np.isinf(vals)):
                err("group مقدار نامتناهی دارد")
            uniq = sorted({float(t) for t in vals
                           if np.isfinite(t)})
            labels = [format(t, ".15g") for t in uniq]
            pos = {t: i for i, t in enumerate(uniq)}
            idx = np.array([-1 if not np.isfinite(t)
                            else pos[float(t)] for t in vals])
            return labels, idx
        if len(raw) != n:
            err("group هم‌طول x و y باشد")
        labels = sorted(set(raw))
        pos = {t: i for i, t in enumerate(labels)}
        return labels, np.array([pos[t] for t in raw])

    def design(x, gidx, k, model):
        # Gholam: کدگذاری اثر جمع‌صفر: ستون انحراف گروه i برای
        # i<k با +1 در گروه خودش و -1 در گروه آخر؛ انحراف گروه
        # آخر منفی مجموع بقیه است
        has_gi, has_slope, has_gs = BLOCKS[model]
        cols = [np.ones_like(x)]
        if has_gi:
            for i in range(k - 1):
                cols.append((gidx == i).astype(float)
                            - (gidx == k - 1).astype(float))
        if has_slope:
            cols.append(x.copy())
        if has_gs:
            for i in range(k - 1):
                cols.append(x * ((gidx == i).astype(float)
                                 - (gidx == k - 1).astype(float)))
        return np.column_stack(cols)

    def fit(x, y, gidx, k, model):
        X = design(x, gidx, k, model)
        beta, _, rank, _ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ beta
        return X, beta, rank, float(resid @ resid)

    def aoctool(it, a):
        args = list(a)
        if not 3 <= len(args) <= 9:
            err("[h,atab,ctab,stats] = aoctool(x,y,group[,alpha"
                "[,xname,yname,gname[,displayopt[,model]]]])")
        x = vector(args[0], "x")
        y = vector(args[1], "y")
        if x.size != y.size:
            err("x و y هم‌طول باشند")
        labels, gidx = group_labels(args[2], x.size)
        # Gholam: ردیف گمشده (NaN در x یا y یا group) حذف مستند
        keep = np.isfinite(x) & np.isfinite(y) & (gidx >= 0)
        if np.any(np.isinf(x)) or np.any(np.isinf(y)):
            err("x و y مقدار نامتناهی نداشته باشند")
        x, y, gidx = x[keep], y[keep], gidx[keep]
        present = sorted(set(gidx.tolist()))
        if len(present) < len(labels):
            remap = {old: new for new, old in enumerate(present)}
            labels = [labels[old] for old in present]
            gidx = np.array([remap[t] for t in gidx])
        k = len(labels)
        n = x.size
        if k < 2:
            err("group دست‌کم دو گروه می‌خواهد")
        if n <= k:
            err("مشاهده برای برازش کافی نیست")

        alpha = 0.05
        if len(args) > 3:
            av = numeric(args[3])
            if av is not None and av.size == 0:
                pass
            elif av is None or av.size != 1:
                err("alpha اسکالر در بازهٔ (0,1) باشد")
            else:
                alpha = float(av.ravel()[0])
                if not 0.0 < alpha < 1.0:
                    err("alpha اسکالر در بازهٔ (0,1) باشد")
        names = ["x", "y", "group"]
        if len(args) > 4:
            if len(args) < 7:
                err("xname و yname و gname با هم داده شوند")
            for i in range(3):
                t = text_of(args[4 + i])
                if t is None:
                    av = numeric(args[4 + i])
                    if av is None or av.size != 0:
                        err("xname و yname و gname رشته باشند")
                elif t.strip():
                    names[i] = t.strip()
        if len(args) > 7:
            t = text_of(args[7])
            if t is None or t.strip().lower() not in ("on", "off"):
                err("displayopt یا 'on' است یا 'off'")
        model = 5
        if len(args) > 8:
            t = text_of(args[8])
            if t is None or t.strip().lower() not in MODELS:
                err("model یکی از 'same mean' و 'separate means' و "
                    "'same line' و 'parallel lines' و "
                    "'separate lines' است")
            model = MODELS.index(t.strip().lower()) + 1

        X, beta, rank, sse = fit(x, y, gidx, k, model)
        p = X.shape[1]
        if rank < p:
            err("مدل با این داده تعیین‌پذیر نیست (رتبهٔ ناقص؛ "
                "مثلاً گروهی با x ثابت در مدل separate lines)")
        df = n - p
        if df <= 0:
            err("درجهٔ آزادی خطا صفر است؛ مشاهدهٔ بیشتری لازم است")
        mse = sse / df
        s = math.sqrt(mse)
        cov = mse * np.linalg.inv(X.T @ X)

        has_gi, has_slope, has_gs = BLOCKS[model]
        # Gholam: سطرهای ctab و بردار تبدیل هرکدام از پارامترهای
        # پایه؛ انحراف گروه آخر منفی مجموع انحراف‌های پایه است
        rows = []

        def unit(j):
            e = np.zeros(p)
            e[j] = 1.0
            return e

        rows.append(("Intercept", unit(0)))
        j = 1
        if has_gi:
            for i in range(k):
                if i < k - 1:
                    rows.append((f" {labels[i]}", unit(j + i)))
                else:
                    e = np.zeros(p)
                    e[j:j + k - 1] = -1.0
                    rows.append((f" {labels[i]}", e))
            j += k - 1
        if has_slope:
            rows.append(("Slope", unit(j)))
            j += 1
        if has_gs:
            for i in range(k):
                if i < k - 1:
                    rows.append((f" {labels[i]}", unit(j + i)))
                else:
                    e = np.zeros(p)
                    e[j:j + k - 1] = -1.0
                    rows.append((f" {labels[i]}", e))
            j += k - 1

        ctab = [["Term", "Estimate", "Std. Err.", "t", "Prob>|t|"]]
        for term, e in rows:
            est = float(e @ beta)
            se = math.sqrt(max(float(e @ cov @ e), 0.0))
            tstat = est / se if se > 0 else float("nan")
            pval = float(2.0 * stats_mod.t.sf(abs(tstat), df)) \
                if se > 0 else float("nan")
            ctab.append([term, np.array([[est]]), np.array([[se]]),
                         np.array([[tstat]]), np.array([[pval]])])

        # Gholam: atab تجزیهٔ ترتیبی مدل‌های تودرتوست:
        # same mean -> separate means -> parallel -> separate
        # lines؛ هر سطر کاهش SSE همان گام و F در برابر MSE مدل
        # کامل separate lines است
        sse_mean = fit(x, y, gidx, k, 1)[3]
        sse_sepmeans = fit(x, y, gidx, k, 2)[3]
        sse_parallel = fit(x, y, gidx, k, 4)[3]
        sse_full = fit(x, y, gidx, k, 5)[3]
        df_full = n - 2 * k
        mse_full = sse_full / df_full if df_full > 0 else float("nan")
        terms = [
            (names[2], k - 1, sse_mean - sse_sepmeans),
            (names[0], 1, sse_sepmeans - sse_parallel),
            (f"{names[2]}*{names[0]}", k - 1,
             sse_parallel - sse_full),
        ]
        atab = [["Source", "d.f.", "Sum Sq", "Mean Sq", "F",
                 "Prob>F"]]
        for src, dfi, ss in terms:
            ms = ss / dfi
            fstat = ms / mse_full if df_full > 0 else float("nan")
            pval = float(stats_mod.f.sf(fstat, dfi, df_full)) \
                if df_full > 0 else float("nan")
            atab.append([src, np.array([[float(dfi)]]),
                         np.array([[float(ss)]]),
                         np.array([[float(ms)]]),
                         np.array([[float(fstat)]]),
                         np.array([[float(pval)]])])
        atab.append(["Error", np.array([[float(df_full)]]),
                     np.array([[float(sse_full)]]),
                     np.array([[float(mse_full)]]),
                     np.array([[float("nan")]]),
                     np.array([[float("nan")]])])
        atab.append(["Total", np.array([[float(n - 1)]]),
                     np.array([[float(sse_mean)]]),
                     np.array([[float(sse_mean / (n - 1))]]),
                     np.array([[float("nan")]]),
                     np.array([[float("nan")]])])

        # Gholam: خط هر گروه از مدل برازش‌شده؛ h هندل خط هر گروه
        # با همان قرارداد عددی plot است (رابط تعاملی بازتولید
        # نمی‌شود)
        dev_i = np.zeros(k)
        dev_s = np.zeros(k)
        j = 1
        if has_gi:
            dev_i[:k - 1] = beta[j:j + k - 1]
            dev_i[k - 1] = -dev_i[:k - 1].sum()
            j += k - 1
        slope = float(beta[j]) if has_slope else 0.0
        if has_slope:
            j += 1
        if has_gs:
            dev_s[:k - 1] = beta[j:j + k - 1]
            dev_s[k - 1] = -dev_s[:k - 1].sum()
        intercepts = beta[0] + dev_i
        slopes = slope + dev_s
        handles = []
        for i in range(k):
            xs = x[gidx == i]
            lo, hi = float(xs.min()), float(xs.max())
            if lo == hi:
                lo, hi = lo - 0.5, hi + 0.5
            line_y = intercepts[i] + slopes[i] * np.array([lo, hi])
            hv = it.call_named(
                "plot", [np.array([[lo, hi]]),
                         line_y.reshape(1, -1)], 1)
            handles.append(float(np.asarray(hv, dtype=float)
                                 .ravel()[0]))
        h = np.array(handles, dtype=float).reshape(-1, 1)

        # Gholam (گام ۱۵۲۴): بردار تبدیل خطی عرض از مبدأ و شیب و
        # pmm هر گروه در فضای beta، تا کوواریانس‌های stats برای
        # multcompare از همان cov برازش ساخته شوند؛ pmm خط هر
        # گروه در میانگین کلی x است و انحراف گروه آخر منفی
        # مجموع انحراف‌های پایه.
        def dev_vec(pos, i):
            e = np.zeros(p)
            if i < k - 1:
                e[pos + i] = 1.0
            else:
                e[pos:pos + k - 1] = -1.0
            return e

        gi_pos = 1
        slope_pos = 1 + (k - 1 if has_gi else 0)
        gs_pos = slope_pos + (1 if has_slope else 0)
        xbar = float(x.mean())
        l_inter, l_slope, l_pmm = [], [], []
        for i in range(k):
            e_inter = unit(0)
            if has_gi:
                e_inter = e_inter + dev_vec(gi_pos, i)
            e_slope = np.zeros(p)
            if has_slope:
                e_slope = e_slope + unit(slope_pos)
            if has_gs:
                e_slope = e_slope + dev_vec(gs_pos, i)
            l_inter.append(e_inter)
            l_slope.append(e_slope)
            l_pmm.append(e_inter + xbar * e_slope)
        l_inter = np.array(l_inter)
        l_slope = np.array(l_slope)
        l_pmm = np.array(l_pmm)
        intercov = l_inter @ cov @ l_inter.T
        slopecov = l_slope @ cov @ l_slope.T
        pmmcov = l_pmm @ cov @ l_pmm.T
        pmm = intercepts + xbar * slopes

        counts = np.array([float((gidx == i).sum())
                           for i in range(k)]).reshape(-1, 1)
        fields = {
            "source": "aoctool",
            "gnames": CellArray([[t] for t in labels]),
            "n": counts,
            "s": np.array([[s]]),
            "df": np.array([[float(df)]]),
            "model": np.array([[float(model)]]),
            "intercepts": intercepts.reshape(-1, 1).astype(float),
            "slopes": slopes.reshape(-1, 1).astype(float),
            # Gholam (گام ۱۵۲۴): چهار فیلد کوواریانس/pmm برای
            # multcompare روی همین stats.
            "slopecov": slopecov.astype(float),
            "intercov": intercov.astype(float),
            "pmm": pmm.reshape(-1, 1).astype(float),
            "pmmcov": pmmcov.astype(float),
        }
        stats = StructArray(list(fields), [[fields]])
        return multi_out(it, [h, CellArray(atab), CellArray(ctab),
                              stats])

    return {"aoctool": (
        aoctool,
        "[h, atab, ctab, stats] = aoctool(x, y, group [, alpha "
        "[, xname, yname, gname [, displayopt [, model]]]])\n"
        "تحلیل کوواریانس یک‌طرفه: y بر حسب x برای هر گروه group. "
        "model یکی از 'same mean' و 'separate means' و 'same line' "
        "و 'parallel lines' و 'separate lines' (پیش‌فرض) است و "
        "انحراف‌های گروهی قید جمع‌صفر دارند، پس سطر گروه در ctab "
        "انحراف از عرض از مبدأ یا شیب مشترک است. atab جدول ANOVA "
        "آزمون برابری عرض از مبدأها و شیب‌ها و ctab جدول برآورد "
        "ضرایب با خطای معیار و t و p است؛ stats ساختار مقایسهٔ "
        "بعدی با source و gnames و n و s و df و model و "
        "intercepts و slopes و slopecov و intercov و pmm و "
        "pmmcov است و h "
        "بردار هندل خط برازش هر گروه. ردیف‌های NaN حذف می‌شوند و "
        "رابط تعاملی MATLAB بازتولید نمی‌شود؛ برازش سرراست حساب "
        "می‌شود.\n"
        "مثال: [h,a,c,s] = aoctool([0;1;2;0;1;2],[1;2;4;3;4;4],"
        "[1;1;1;2;2;2],0.05,'','','','off','parallel lines')",
        (-1, 4), "آمار و احتمال")}
