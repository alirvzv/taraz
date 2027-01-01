# -*- coding: utf-8 -*-
"""گام ۱۵۲۴ — multcompare روی stats خروجی aoctool.

شکاف شاهددار (اسکات گام ۱۵۲۴، notes/compat/step1524-lane1-fa.md):
صورت مستند MathWorks ‏[h,atab,ctab,stats]=aoctool(...);
c=multcompare(stats) خطا می‌داد («stats باید means یا colmeans
داشته باشد»)، حال آن‌که مستند multcompare ‏aoctool را یکی از
منبع‌های stats می‌شمارد و گزینهٔ 'Estimate' برای آن سه مقدار
'slope' و 'intercept' و 'pmm' (میانگین حاشیه‌ای جمعیتی) دارد.
اگر مدل شیب جدا نداشته باشد 'slope' مجاز نیست و اگر عرض از
مبدأ جدا نداشته باشد هیچ مقایسه‌ای ممکن نیست.

روش: فقط وقتی stats.source برابر 'aoctool' است وارد می‌شود و
بقیه بی‌تغییر به پیاده‌سازی پیشین (ext_compat1522 و پایین‌تر)
واگذار می‌شود. برآوردها و کوواریانسشان از فیلدهای stats خوانده
می‌شوند (intercepts/intercov، slopes/slopecov، pmm/pmmcov که
از همین گام aoctool می‌سازد)؛ خطای معیار اختلاف از
cov[i,i]+cov[j,j]-2cov[i,j] است، پس همبستگی برآوردها دقیق
حساب می‌شود. گونه‌های CType و Alpha و Display همان موجودند
(tukey-kramer/hsd، bonferroni، dunn-sidak، lsd، scheffe) و
ستون ششم p همان افزونهٔ موجود تراز است. 'Dimension' فقط مال
anovan است و این‌جا خطای نام‌دار می‌دهد.

فرض برچسب‌خورده: مقدار پیش‌فرض Estimate برای aoctool در صفحهٔ
فعلی multcompare صریح نیامده؛ پیش‌فرض این‌جا 'pmm' گرفته شده
(حدس مستندنما، نه واقعیت وریفای‌شده) و گارد آن را فقط به‌عنوان
همین فرض قفل می‌کند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    scalar = H["scalar"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]

    # Gholam (گام ۱۵۲۴): عکس وضعیت پیش از نصب این override، تا
    # stats غیر aoctool به همان پیاده‌سازی قبلی برگردد.
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    ORIG_CAT = {}
    for _t, _ns in _mr._HELP_CATEGORIES:
        for _n in _ns:
            ORIG_CAT[_n] = _t
    S = {}

    def err(msg):
        raise EvalError(f"multcompare: {msg}")

    CTYPES = ("tukey-kramer", "hsd", "bonferroni",
              "dunn-sidak", "lsd", "scheffe")
    ESTIMATES = ("slope", "intercept", "pmm")

    def parse_opts(a):
        # Gholam (گام ۱۵۲۴): گزینه‌های aoctool؛ Estimate سه‌گانه
        # و پیش‌فرض pmm (فرض برچسب‌خورده در سربرگ فایل).
        rest = list(a[1:])
        if len(rest) % 2:
            err("گزینه‌ها جفت نام-مقدارند: 'Alpha', 0.01")
        alpha, ctype, estimate = 0.05, "tukey-kramer", "pmm"
        seen = set()
        for i in range(0, len(rest), 2):
            key = text_of(rest[i])
            if key is None:
                err("نام گزینه رشته است: 'Alpha', 0.01")
            key = key.strip().lower()
            if key == "criticalvaluetype":
                key = "ctype"
            if key == "dimension":
                err("Dimension فقط برای stats خروجی anovan است")
            if key not in ("alpha", "ctype", "display",
                           "estimate"):
                err(f"گزینهٔ '{rest[i]}' شناخته نیست؛ گزینه‌ها: "
                    "Alpha، CType، Display، Estimate")
            if key in seen:
                err(f"گزینهٔ '{key}' دوبار آمده است")
            seen.add(key)
            value = rest[i + 1]
            if key == "alpha":
                alpha = scalar(value)
                if isinstance(alpha, complex) \
                        or not 0 < alpha < 1:
                    err("Alpha میان 0 و 1 است")
            elif key == "ctype":
                text = text_of(value)
                if text is None \
                        or text.strip().lower() not in CTYPES:
                    err("CType یکی از 'tukey-kramer' و 'hsd' و "
                        "'bonferroni' و 'dunn-sidak' و 'lsd' و "
                        "'scheffe' است")
                ctype = text.strip().lower()
                if ctype == "hsd":
                    ctype = "tukey-kramer"
            elif key == "display":
                text = text_of(value)
                if text is None or text.strip().lower() \
                        not in ("on", "off"):
                    err("Display یکی از 'on' و 'off' است")
            else:  # estimate
                text = text_of(value)
                if text is None \
                        or text.strip().lower() not in ESTIMATES:
                    err("Estimate برای aoctool یکی از 'slope' و "
                        "'intercept' و 'pmm' است")
                estimate = text.strip().lower()
        return alpha, ctype, estimate

    def aoctool_compare(it, stats, alpha, ctype, estimate):
        d = stats.data[0][0]
        # Gholam (گام ۱۵۲۴): مدل‌های ۱ و ۳ عرض از مبدأ جدا
        # ندارند و هیچ مقایسه‌ای ممکن نیست؛ 'slope' فقط مدل ۵
        # (separate lines) است.
        try:
            model = int(np.asarray(d["model"], dtype=float)
                        .ravel()[0])
            df = float(np.asarray(d["df"], dtype=float)
                       .ravel()[0])
        except (TypeError, ValueError, IndexError, KeyError):
            err("stats خروجی aoctool معتبر نیست")
        if model not in (2, 4, 5):
            err("مدل aoctool عرض از مبدأ جدا ندارد "
                "('same mean' یا 'same line')؛ مقایسه‌ای ممکن "
                "نیست")
        if estimate == "slope" and model != 5:
            err("Estimate برابر 'slope' فقط برای مدل "
                "'separate lines' است؛ این مدل شیب جدا ندارد")
        est_field, cov_field = {
            "slope": ("slopes", "slopecov"),
            "intercept": ("intercepts", "intercov"),
            "pmm": ("pmm", "pmmcov"),
        }[estimate]
        try:
            means = np.asarray(d[est_field], dtype=float).ravel()
            cov = np.asarray(d[cov_field], dtype=float)
        except (TypeError, ValueError, KeyError):
            err(f"stats.{est_field} و stats.{cov_field} لازم‌اند؛ "
                "stats را با aoctool تازه بساز")
        k = means.size
        if k < 2 or cov.shape != (k, k) \
                or not np.all(np.isfinite(means)) \
                or not np.all(np.isfinite(cov)):
            err("stats خروجی aoctool معتبر نیست")
        if df < 1:
            err("stats.df معتبر نیست")
        ses = np.sqrt(np.maximum(np.diag(cov), 0.0))
        pairs = [(i, j) for i in range(k)
                 for j in range(i + 1, k)]
        n_pairs = len(pairs)
        from scipy.stats import f as f_dist
        from scipy.stats import studentized_range, t as t_dist
        if ctype == "tukey-kramer":
            crit = float(studentized_range.ppf(
                1 - alpha, k, df)) / np.sqrt(2.0)
        elif ctype == "bonferroni":
            crit = float(t_dist.ppf(
                1 - alpha / (2 * n_pairs), df))
        elif ctype == "dunn-sidak":
            alpha_adj = 1 - (1 - alpha) ** (1.0 / n_pairs)
            crit = float(t_dist.ppf(1 - alpha_adj / 2, df))
        elif ctype == "lsd":
            crit = float(t_dist.ppf(1 - alpha / 2, df))
        else:  # scheffe
            crit = float(np.sqrt(
                (k - 1) * f_dist.ppf(1 - alpha, k - 1, df)))
        out_rows = []
        for i, j in pairs:
            diff = float(means[i] - means[j])
            var_diff = float(cov[i, i] + cov[j, j]
                             - 2 * cov[i, j])
            se = float(np.sqrt(max(var_diff, 0.0)))
            if se == 0:
                p_value = 0.0 if diff != 0 else 1.0
            elif ctype == "tukey-kramer":
                p_value = float(1 - studentized_range.cdf(
                    np.sqrt(2.0) * abs(diff) / se, k, df))
            elif ctype == "scheffe":
                p_value = float(f_dist.sf(
                    (diff / se) ** 2 / (k - 1), k - 1, df))
            else:
                p_raw = float(2 * t_dist.sf(abs(diff) / se, df))
                if ctype == "bonferroni":
                    p_value = min(1.0, n_pairs * p_raw)
                elif ctype == "dunn-sidak":
                    p_value = 1 - (1 - p_raw) ** n_pairs
                else:
                    p_value = p_raw
            half = crit * se
            out_rows.append([i + 1, j + 1, diff - half, diff,
                             diff + half,
                             min(max(p_value, 0.0), 1.0)])
        c_out = np.array(out_rows, dtype=float)
        m_out = np.column_stack([means, ses])
        h_out = ((c_out[:, 2] > 0)
                 | (c_out[:, 4] < 0)).astype(float)
        # Gholam (گام ۱۵۲۴): gnames همان سلولی stats برمی‌گردد؛
        # نبودش شاخص گروه را می‌دهد.
        gnames = d.get("gnames")
        if gnames is None:
            gnames = np.arange(1, k + 1, dtype=float) \
                .reshape(-1, 1)
        return multi_out(it, [c_out, m_out,
                              h_out.reshape(-1, 1), gnames])

    def b_multcompare(it, a):
        if not a:
            err("ساختار stats می‌خواهد: [h,atab,ctab,stats] = "
                "aoctool(x,y,group); c = multcompare(stats)")
        stats = a[0]
        source = None
        if isinstance(stats, StructArray) and stats.size == 1 \
                and "source" in stats.fields:
            source = text_of(stats.data[0][0].get("source"))
            if source is not None:
                source = source.strip().lower()
        if source == "aoctool":
            alpha, ctype, estimate = parse_opts(a)
            return aoctool_compare(it, stats, alpha, ctype,
                                   estimate)
        # Gholam (گام ۱۵۲۴): بقیهٔ منبع‌ها دست‌نخورده به
        # پیاده‌سازی پیشین می‌روند.
        return ORIG["multcompare"](it, list(a))

    help_text = ORIG_HELP.get("multcompare", "multcompare")
    note = ("گام ۱۵۲۴: stats خروجی aoctool با 'Estimate' برابر "
            "'slope' یا 'intercept' یا 'pmm' (پیش‌فرض pmm، فرض "
            "برچسب‌خورده) نیز هست؛ 'slope' فقط مدل separate "
            "lines و مدل بی‌عرض‌از‌مبدأ جدا مقایسه ندارد.")
    if "مثال:" in help_text:
        head, tail = help_text.split("مثال:", 1)
        help_text = head.rstrip() + "\n" + note + "\nمثال:" + tail
    else:
        help_text = help_text + "\n" + note
    S["multcompare"] = (b_multcompare, help_text,
                        ORIG_ARITY.get("multcompare", (-1, 1)),
                        ORIG_CAT.get("multcompare", "آمار و احتمال"))
    return S
