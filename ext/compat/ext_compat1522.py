# -*- coding: utf-8 -*-
"""گام ۱۵۲۲ — multcompare روی stats خروجی anovan.

شکاف شاهددار (اسکات گام ۱۵۲۲): صورت مستند MathWorks
[p,tbl,stats]=anovan(y,group); c=multcompare(stats) خطا می‌داد
(«stats باید means یا colmeans داشته باشد»)، حال آن‌که مستند
anovan همین stats را برای multcompare می‌دهد و مستند
multcompare گزینهٔ 'Dimension' (پیش‌فرض 1، بردار برای ترکیب
چند عامل) را برای میانگین‌های حاشیه‌ای جمعیتی anovan تعریف
می‌کند و 'Estimate' برای anovan نادیده گرفته می‌شود.

روش: ماتریس طرح از stats بازسازی می‌شود — vars کد سطح هر
مشاهده، terms جمله‌ها، coeffs ضرایب با کدگذاری اثر
(+1 سطح خودش، ‎-1 سطح آخر) همان که anovan هسته می‌سازد.
میانگین حاشیه‌ای هر ترکیب سطح‌های Dimension میانگین سطر
طرح روی همهٔ ترکیب‌های سطح بقیهٔ عامل‌های طبقه‌ای است
(طرح متوازن فرضی، تعریف Milliken و Johnson) و عامل پیوسته
در میانگین خودش (صفر در کدگذاری مرکز‌شده) می‌نشیند؛
Dimension شامل عامل پیوسته خطاست. خطای معیار از
MSE * l'(X'X)^-1 l و اختلاف جفتی از همان صورت با l_i-l_j
است، پس نامتوازنی دقیق حساب می‌شود نه با n خام. گونه‌های
CType همان هسته‌اند (tukey-kramer/hsd، bonferroni،
dunn-sidak، lsd، scheffe) و ستون ششم p همان افزونهٔ موجود
تراز است. مدل nested یا random خطای نام‌دار می‌دهد، نه عدد
غلط. stats غیر anovan بی‌تغییر به پیاده‌سازی پیشین
(ext_compat1184 و هسته) واگذار می‌شود؛ گزینهٔ Dimension
برای آن‌ها خطاست.
"""


def register(H):
    import itertools

    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    scalar = H["scalar"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]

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

    def parse_opts(a):
        rest = list(a[1:])
        if len(rest) % 2:
            err("گزینه‌ها جفت نام-مقدارند: 'Alpha', 0.01")
        alpha, ctype, dim = 0.05, "tukey-kramer", None
        seen = set()
        for i in range(0, len(rest), 2):
            key = text_of(rest[i])
            if key is None:
                err("نام گزینه رشته است: 'Alpha', 0.01")
            key = key.strip().lower()
            if key == "criticalvaluetype":
                key = "ctype"
            if key not in ("alpha", "ctype", "display",
                           "estimate", "dimension"):
                err(f"گزینهٔ '{rest[i]}' شناخته نیست؛ گزینه‌ها: "
                    "Alpha، CType، Display، Estimate، Dimension")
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
            elif key == "estimate":
                if text_of(value) is None:
                    err("Estimate رشته است: 'column'")
                # غلام (گام ۱۵۲۲): Estimate برای anovan مستنداً
                # نادیده گرفته می‌شود.
            else:  # dimension
                try:
                    dim = np.asarray(value, dtype=float).ravel()
                except (TypeError, ValueError):
                    err("Dimension بردار شاخص عامل است: 1 یا [1 3]")
                if dim.size == 0 or np.any(dim != np.round(dim)) \
                        or np.any(dim < 1) \
                        or len(set(dim.tolist())) != dim.size:
                    err("Dimension شاخص‌های متمایز عامل است: "
                        "1 یا [1 3]")
                dim = [int(v) for v in dim]
        return alpha, ctype, dim

    def design_row(codes, levels, terms, continuous):
        """One effect-coded design row; codes[j] is the 1-based
        level of factor j, or None for a continuous factor held
        at its mean (0 in centred coding)."""
        row = [1.0]
        for term in terms:
            cols_per_factor = []
            for j in range(len(levels)):
                if not term[j]:
                    continue
                if j in continuous:
                    cols_per_factor.append([0.0])
                else:
                    lv = levels[j]
                    cols_per_factor.append([
                        1.0 if codes[j] == lev
                        else (-1.0 if codes[j] == lv[-1] else 0.0)
                        for lev in lv[:-1]])
            for combo in itertools.product(*cols_per_factor):
                prod = 1.0
                for v in combo:
                    prod *= v
                row.append(prod)
        return np.array(row, dtype=float)

    def anovan_compare(it, stats, alpha, ctype, dim):
        d = stats.data[0][0]
        try:
            coeffs = np.asarray(d["coeffs"], dtype=float).ravel()
            vars_ = np.asarray(d["vars"], dtype=float)
            terms = np.asarray(d["terms"], dtype=float)
            df = float(np.asarray(d["df"], dtype=float).ravel()[0])
            s_err = float(np.asarray(d["s"], dtype=float)
                          .ravel()[0])
            continuous = set(
                int(v) - 1 for v in np.asarray(
                    d.get("continuous", []), dtype=float).ravel())
            nested = np.asarray(d.get("nested", []), dtype=float)
            random_ = np.asarray(d.get("random", []),
                                 dtype=float).ravel()
        except (TypeError, ValueError, IndexError, KeyError):
            err("stats خروجی anovan معتبر نیست")
        if vars_.ndim != 2 or terms.ndim != 2 \
                or vars_.shape[1] != terms.shape[1]:
            err("stats خروجی anovan معتبر نیست")
        k_factors = vars_.shape[1]
        if dim is None:
            dim = [1]
        if any(v > k_factors for v in dim):
            err(f"Dimension میان 1 و {k_factors} است")
        dim_idx = [v - 1 for v in dim]
        if any(j in continuous for j in dim_idx):
            err("Dimension عامل پیوسته نمی‌گیرد")
        if nested.size and np.any(nested):
            err("مدل nested در multcompare پشتیبانی نمی‌شود")
        if random_.size:
            err("عامل random در multcompare پشتیبانی نمی‌شود")
        if df < 1 or not np.isfinite(s_err) or s_err < 0:
            err("stats.df و stats.s معتبر نیستند")
        levels = []
        for j in range(k_factors):
            if j in continuous:
                levels.append(None)
            else:
                lv = sorted(set(int(v) for v in vars_[:, j]))
                if len(lv) < 2:
                    err("هر عامل طبقه‌ای دست‌کم دو سطح می‌خواهد")
                levels.append(lv)
        # غلام (گام ۱۵۲۲): بازسازی طرح مشاهده‌ها برای (X'X)^-1؛
        # شمار ستون باید با coeffs بخواند وگرنه stats دست‌کاری
        # شده و عدد غلط داده نمی‌شود.
        rows = []
        for i in range(vars_.shape[0]):
            codes = [None if j in continuous
                     else int(vars_[i, j])
                     for j in range(k_factors)]
            if any(j in continuous for j in range(k_factors)):
                # Continuous columns carry the raw centred value,
                # which vars does not store; a main-effect-only
                # continuous term is orthogonal to the marginal
                # mean contrast only in balanced designs, so be
                # exact about the limit instead of guessing.
                err("مدل با عامل پیوسته در multcompare "
                    "پشتیبانی نمی‌شود")
            rows.append(design_row(codes, levels, terms,
                                   continuous))
        X = np.array(rows, dtype=float)
        if X.shape[1] != len(coeffs):
            err("stats.coeffs با طرح بازسازی‌شده نمی‌خواند")
        xtx_inv = np.linalg.pinv(X.T @ X)
        mse = s_err ** 2

        others = [j for j in range(k_factors)
                  if j not in dim_idx]
        combos = list(itertools.product(
            *[levels[j] for j in dim_idx]))
        if len(combos) < 2:
            err("دست‌کم دو گروه لازم است")
        ls_rows = []
        for combo in combos:
            acc = None
            count = 0
            for other in itertools.product(
                    *[levels[j] for j in others]) \
                    if others else [()]:
                codes = [None] * k_factors
                for j, lev in zip(dim_idx, combo):
                    codes[j] = lev
                for j, lev in zip(others, other):
                    codes[j] = lev
                row = design_row(codes, levels, terms,
                                 continuous)
                acc = row if acc is None else acc + row
                count += 1
            ls_rows.append(acc / count)
        L = np.array(ls_rows, dtype=float)
        means = L @ coeffs
        cov = mse * (L @ xtx_inv @ L.T)
        ses = np.sqrt(np.maximum(np.diag(cov), 0.0))
        k = len(means)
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
        if len(dim_idx) == 1:
            gnames = np.array([[float(c[0])] for c in combos])
        else:
            gnames = np.array(combos, dtype=float)
        return multi_out(it, [c_out, m_out,
                              h_out.reshape(-1, 1), gnames])

    def b_multcompare(it, a):
        if not a:
            err("ساختار stats می‌خواهد: [p, tbl, stats] = "
                "anovan(y, group); c = multcompare(stats)")
        stats = a[0]
        source = None
        if isinstance(stats, StructArray) and stats.size == 1 \
                and "source" in stats.fields:
            source = text_of(stats.data[0][0].get("source"))
            if source is not None:
                source = source.strip().lower()
        if source == "anovan":
            alpha, ctype, dim = parse_opts(a)
            return anovan_compare(it, stats, alpha, ctype, dim)
        # غلام (گام ۱۵۲۲): Dimension فقط مال anovan است؛ برای
        # بقیه خطای روشن به جای نادیده‌گرفتن خاموش.
        for i in range(1, len(a) - 1, 2):
            key = text_of(a[i])
            if key is not None \
                    and key.strip().lower() == "dimension":
                err("Dimension فقط برای stats خروجی anovan است")
        return ORIG["multcompare"](it, list(a))

    help_text = ORIG_HELP.get("multcompare", "multcompare")
    note = ("گام ۱۵۲۲: stats خروجی anovan با میانگین‌های "
            "حاشیه‌ای و گزینهٔ 'Dimension' نیز هست.")
    if "مثال:" in help_text:
        head, tail = help_text.split("مثال:", 1)
        help_text = head.rstrip() + "\n" + note + "\nمثال:" + tail
    else:
        help_text = help_text + "\n" + note
    S["multcompare"] = (b_multcompare, help_text,
                        ORIG_ARITY.get("multcompare", (-1, 1)),
                        ORIG_CAT.get("multcompare", "آمار و احتمال"))
    return S
