# -*- coding: utf-8 -*-
"""گام ۱۱۸۴ — multcompare روی stats کراسکال و فریدمن، گونهٔ
'hsd' و گزینهٔ 'Display' (لاین ۱).

ردهٔ نقص D15 از فازینگ ۱۱۷۸ (notes/fuzz/fuzz1178-fa.md)،
سنگین‌ترین رده با ۴۲ ناهمخوانی از ۱۳۶: ‏multcompare گونهٔ
'CType','hsd' را رد می‌کرد (۶ مورد)، گزینهٔ 'Display','off'
را رد می‌کرد (۶ مورد) و stats خروجی kruskalwallis ‏(۱۵ مورد)
و friedman ‏(۱۵ مورد) را نمی‌پذیرفت، حال آن‌که مستند
MathWorks هر سه را صورت رسمی می‌داند: 'hsd' نام دیگر
Tukey-Kramer است، 'Display' نمودار را روشن و خاموش می‌کند و
stats هر دو آزمون ناپارامتری ورودی مستند multcompare است و
برآورد مقایسه‌شده میانگین رتبه‌هاست (Estimate برای هر دو
نادیده گرفته می‌شود). بازتولید کمینهٔ پیش از این گام:
[p,tbl,st]=kruskalwallis([1 5 9;2 6 10;3 7 11]);
c=multcompare(st) خطا می‌داد.

قرارداد و فرمول‌ها (متلب زنده روی این ماشین نیست؛ نام‌ها و
فیلدها از مستند MathWorks و مقدارها با اوراکل بستهٔ SciPy در
تست نگهبان سنجیده می‌شوند): برای کراسکال، خطای معیار اختلاف
میانگین رتبهٔ دو گروه همان صورت Dunn است،
sqrt(V*(1/ni+1/nj)) با V=N(N+1)/12 - sumt/(12(N-1)) و
sumt=sum(t^3-t) روی گروه‌های گره؛ از این رو stats کراسکال
دو فیلد مستند source و sumt را نیز می‌گیرد (df پیشین برای
سازگاری می‌ماند). برای فریدمن، خطای معیار اختلاف میانگین
رتبه sqrt(2)*sigma/n است با sigma فیلد موجود stats، و
stats فیلد source می‌گیرد. درجهٔ آزادی هر دو بی‌نهایت است:
مقدار بحرانی و p گونهٔ tukey-kramer/hsd از توزیع دامنهٔ
استودنت‌شده با df=Inf، گونه‌های bonferroni و dunn-sidak و
lsd از نرمال استاندارد با همان تعدیل صورت آنوا، و scheffe
از خی‌دو با k-1 درجه (حد F با df دوم بی‌نهایت). خروجی m
میانگین رتبه‌ها و خطای معیار هر یک است؛ h و gnames همان
قرارداد موجود هسته را دارند. صورت آنوا (means و colmeans)
پس از نرمال‌سازی 'hsd' و حذف 'Display' بی‌تغییر به پیاده‌سازی
هسته واگذار می‌شود؛ 'CriticalValueType' نام تازهٔ مستند
'CType' است و هر دو با هم خطاست. 'dunnett' در این گام نیست
و خطای روشن می‌دهد. mr.py دست نخورد؛ وابستگی تازه‌ای نیست.
"""


def register(H):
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
    CAT = "آمار و احتمال"
    S = {}

    def override(name, fn, note):
        help_text = ORIG_HELP.get(name, name)
        if "مثال:" in help_text:
            head, tail = help_text.split("مثال:", 1)
            help_text = (head.rstrip() + "\nگام ۱۱۸۴: " + note +
                         "\nمثال:" + tail)
        else:
            help_text = help_text + "\nگام ۱۱۸۴: " + note
        S[name] = (fn, help_text,
                   ORIG_ARITY.get(name, (-1, 1)),
                   ORIG_CAT.get(name, CAT))

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    CTYPES = ("tukey-kramer", "hsd", "bonferroni", "dunn-sidak",
              "lsd", "scheffe")

    def parse_opts(a):
        """(alpha, ctype, display, estimate, core_args) with the
        documented option surface validated; core_args is the
        name-value tail the core anova path understands (Display
        dropped, hsd and CriticalValueType normalised)."""
        name = "multcompare"
        rest = list(a[1:])
        if len(rest) % 2:
            err(name, "گزینه‌ها جفت نام-مقدارند: 'Alpha', 0.01")
        alpha, ctype, display, estimate = 0.05, "tukey-kramer", \
            "on", None
        seen = set()
        core = []
        for i in range(0, len(rest), 2):
            key = text_of(rest[i])
            if key is None:
                err(name, "نام گزینه رشته است: 'Alpha', 0.01")
            key = key.strip().lower()
            if key == "criticalvaluetype":
                key = "ctype"
            if key not in ("alpha", "ctype", "display",
                           "estimate"):
                err(name, f"گزینهٔ '{rest[i]}' شناخته نیست؛ "
                          "گزینه‌ها: Alpha، CType، Display، "
                          "Estimate")
            if key in seen:
                err(name, f"گزینهٔ '{key}' دوبار آمده است")
            seen.add(key)
            value = rest[i + 1]
            if key == "alpha":
                alpha = scalar(value)
                if isinstance(alpha, complex) \
                        or not 0 < alpha < 1:
                    err(name, "Alpha میان 0 و 1 است")
                core += ["Alpha", value]
            elif key == "ctype":
                text = text_of(value)
                if text is None \
                        or text.strip().lower() not in CTYPES:
                    err(name, "CType یکی از 'tukey-kramer' و "
                              "'hsd' و 'bonferroni' و "
                              "'dunn-sidak' و 'lsd' و 'scheffe' "
                              "است")
                ctype = text.strip().lower()
                if ctype == "hsd":
                    ctype = "tukey-kramer"
                core += ["CType", ctype]
            elif key == "display":
                text = text_of(value)
                if text is None or text.strip().lower() \
                        not in ("on", "off"):
                    err(name, "Display یکی از 'on' و 'off' است")
                display = text.strip().lower()
            else:  # estimate
                text = text_of(value)
                if text is None:
                    err(name, "Estimate رشته است: 'column'")
                estimate = text.strip().lower()
                core += ["Estimate", value]
        return alpha, ctype, display, estimate, core

    def rank_compare(it, stats, alpha, ctype):
        """Pairwise mean-rank comparisons from a kruskalwallis or
        friedman stats struct, df = Inf throughout."""
        name = "multcompare"
        d = stats.data[0][0]
        try:
            means = np.asarray(d["meanranks"],
                               dtype=float).ravel()
        except (TypeError, ValueError):
            err(name, "stats.meanranks عددی نیست")
        k = len(means)
        if k < 2 or not np.all(np.isfinite(means)):
            err(name, "دست‌کم دو گروه با میانگین رتبهٔ متناهی "
                      "لازم است")
        source = text_of(d.get("source")) \
            if "source" in stats.fields else None
        if source is not None:
            source = source.strip().lower()
        if source not in (None, "kruskalwallis", "friedman"):
            err(name, f"stats با source ناشناختهٔ '{source}'")
        friedman = source == "friedman" or (
            source is None and "sigma" in stats.fields)
        if friedman:
            try:
                n_blocks = float(np.asarray(
                    d["n"], dtype=float).ravel()[0])
                sigma = float(np.asarray(
                    d["sigma"], dtype=float).ravel()[0]) \
                    if "sigma" in stats.fields else float(
                        np.sqrt(n_blocks * k * (k + 1) / 12))
            except (TypeError, ValueError, IndexError, KeyError):
                err(name, "stats.n و stats.sigma معتبر نیستند")
            if n_blocks < 1 or not np.isfinite(sigma) \
                    or sigma <= 0:
                err(name, "stats.n و stats.sigma معتبر نیستند")
            # SE of one mean rank; the difference of two carries
            # sqrt(2) * sigma / n = sqrt(k(k+1)/(6n)).
            ses = np.full(k, sigma / n_blocks)
            gnames = np.arange(1, k + 1,
                               dtype=float).reshape(-1, 1)
        else:
            try:
                ns = np.asarray(d["n"], dtype=float).ravel()
                sumt = float(np.asarray(
                    d["sumt"], dtype=float).ravel()[0]) \
                    if "sumt" in stats.fields else 0.0
            except (TypeError, ValueError, IndexError, KeyError):
                err(name, "stats.n و stats.sumt معتبر نیستند")
            if len(ns) != k or np.any(ns < 1) \
                    or not np.all(np.isfinite(ns)) \
                    or not np.isfinite(sumt) or sumt < 0:
                err(name, "stats.n و stats.sumt معتبر نیستند")
            n_total = float(ns.sum())
            if n_total < 2:
                err(name, "stats.n معتبر نیست")
            # Dunn's variance factor, tie-corrected exactly as
            # the Kruskal-Wallis H correction carries it.
            var_factor = n_total * (n_total + 1) / 12.0 \
                - sumt / (12.0 * (n_total - 1))
            if var_factor <= 0:
                err(name, "stats.sumt با اندازهٔ نمونه نمی‌خواند")
            ses = np.sqrt(var_factor / ns)
            gnames = d.get("gnames", np.arange(
                1, k + 1, dtype=float).reshape(-1, 1))
        pairs = [(i, j) for i in range(k)
                 for j in range(i + 1, k)]
        n_pairs = len(pairs)
        from scipy.stats import chi2, norm, studentized_range
        if ctype == "tukey-kramer":
            crit = float(studentized_range.ppf(
                1 - alpha, k, np.inf)) / np.sqrt(2.0)
        elif ctype == "bonferroni":
            crit = float(norm.ppf(1 - alpha / (2 * n_pairs)))
        elif ctype == "dunn-sidak":
            alpha_adj = 1 - (1 - alpha) ** (1.0 / n_pairs)
            crit = float(norm.ppf(1 - alpha_adj / 2))
        elif ctype == "lsd":
            crit = float(norm.ppf(1 - alpha / 2))
        else:  # scheffe, df2 = Inf limit of (k-1) F
            crit = float(np.sqrt(chi2.ppf(1 - alpha, k - 1)))
        rows = []
        for i, j in pairs:
            diff = float(means[i] - means[j])
            se = float(np.sqrt(ses[i] ** 2 + ses[j] ** 2))
            if se == 0:
                p_value = 0.0 if diff != 0 else 1.0
            elif ctype == "tukey-kramer":
                p_value = float(1 - studentized_range.cdf(
                    np.sqrt(2.0) * abs(diff) / se, k, np.inf))
            elif ctype == "scheffe":
                p_value = float(chi2.sf((diff / se) ** 2, k - 1))
            else:
                p_raw = float(2 * norm.sf(abs(diff) / se))
                if ctype == "bonferroni":
                    p_value = min(1.0, n_pairs * p_raw)
                elif ctype == "dunn-sidak":
                    p_value = 1 - (1 - p_raw) ** n_pairs
                else:
                    p_value = p_raw
            half = crit * se
            rows.append([i + 1, j + 1, diff - half, diff,
                         diff + half,
                         min(max(p_value, 0.0), 1.0)])
        c_out = np.array(rows, dtype=float)
        m_out = np.column_stack([means, ses])
        h_out = ((c_out[:, 2] > 0)
                 | (c_out[:, 4] < 0)).astype(float)
        return multi_out(it, [c_out, m_out,
                              h_out.reshape(-1, 1), gnames])

    def b_multcompare(it, a):
        if not a:
            err("multcompare",
                "ساختار stats می‌خواهد: [p, tbl, stats] = "
                "anova1(y); c = multcompare(stats)")
        alpha, ctype, _display, _estimate, core = parse_opts(a)
        stats = a[0]
        if isinstance(stats, StructArray) and stats.size == 1 \
                and "meanranks" in stats.fields:
            # Estimate is documented as ignored for both rank
            # sources; Display has no graph to toggle here.
            return rank_compare(it, stats, alpha, ctype)
        return ORIG["multcompare"](it, [a[0]] + core)

    def call3(name, it, a):
        """ORIG builtin forced to three outputs, so the stats
        struct (third) can gain its documented fields."""
        it._nout_stack.append(3)
        try:
            outs = ORIG[name](it, list(a))
        finally:
            it._nout_stack.pop()
        return list(outs)

    def with_fields(stats, order, extra):
        d = dict(stats.data[0][0])
        d.update(extra)
        fields = [f for f in order if f in d] + \
            [f for f in stats.fields if f not in order]
        return StructArray(fields, [[d]])

    def b_kruskalwallis(it, a):
        outs = call3("kruskalwallis", it, a)
        args = list(a)
        if len(args) >= 2 and isinstance(args[-1], str):
            args.pop()
        x = np.asarray(args[0], dtype=float)
        if len(args) == 2:
            g = np.asarray(args[1], dtype=float).ravel(order="F")
            vals = x.ravel(order="F")
            pooled = vals[~np.isnan(vals) & ~np.isnan(g)]
        else:
            pooled = x[~np.isnan(x)]
        _uniq, counts = np.unique(pooled, return_counts=True)
        sumt = float(np.sum(counts ** 3 - counts))
        outs[2] = with_fields(
            outs[2],
            ["gnames", "n", "source", "meanranks", "sumt", "df"],
            {"source": "kruskalwallis",
             "sumt": np.array([[sumt]])})
        return multi_out(it, outs)

    def b_friedman(it, a):
        outs = call3("friedman", it, a)
        outs[2] = with_fields(
            outs[2], ["source", "meanranks", "n", "sigma"],
            {"source": "friedman"})
        return multi_out(it, outs)

    override("multcompare", b_multcompare,
             "stats کراسکال و فریدمن (میانگین رتبه‌ها)، گونهٔ "
             "'hsd' و گزینهٔ 'Display' نیز هست.")
    override("kruskalwallis", b_kruskalwallis,
             "stats فیلدهای مستند source و sumt را نیز دارد.")
    override("friedman", b_friedman,
             "stats فیلد مستند source را نیز دارد.")
    return S
