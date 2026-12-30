# -*- coding: utf-8 -*-
"""گام ۱۱۷۷ — روش‌های شیء توزیع pdf و cdf و icdf و random (لاین ۱).

ردهٔ نقص D02 از فازینگ ۱۱۷۱ (notes/fuzz/fuzz1171-fa.md)،
سنگین‌ترین رده با ۳۷۰ ناهمخوانی از ۲٬۵۰۸: شیء توزیع ساخته‌شده
با makedist (Normal و tLocationScale، گام ۵۹۷) و شیء برگشتی
fitdist (هشت نام هسته) در هر چهار روش مستند شیء —
pdf(pd,x) و cdf(pd,x) و cdf(pd,x,'upper') و icdf(pd,p) و
random(pd,m,n) — خطای «نام توزیع رشته است» می‌دادند؛ شیء
ساخته می‌شد اما به کار نمی‌آمد. بازتولید کمینهٔ پیش از این گام:
pd=makedist('Normal','mu',0.5,'sigma',1.4); pdf(pd,0) خطا بود.

قرارداد (مستند MathWorks برای روش‌های ProbabilityDistribution؛
متلب زنده روی این ماشین نیست و نام روش‌ها مستند-فرضی‌اند،
همان‌گونه که یادداشت ۱۱۷۱ ثبت کرده است؛ مقدارها شاهد SciPy
دارند): هر چهار نام، اگر آرگومان نخست شیء توزیع باشد —
ساختار تک‌عضوی با DistributionName رشته‌ای و ParameterValues
عددی — به صورت عمومی موجود (ext_fuzz342) با همان نام و همان
ترتیب پارامتر واگذار می‌شوند: pdf(pd,x) برابر
pdf(name,x,params...) است و random(pd,...) برابر
random(name,params...,...) با همان تجزیهٔ اندازه و همان جریان
rng مفسر. ترتیب ParameterValues هر دو سازنده با ترتیب صورت
عمومی یکی است و در تست سنجیده شد: Normal ‏(mu,sigma) و
tLocationScale ‏(mu,sigma,nu) و Weibull ‏(a مقیاس، b شکل) و
Gamma ‏(a شکل، b مقیاس) و بقیهٔ هشت نام fitdist.

آرگومان نخست غیرشیء (نام رشته‌ای صورت عمومی، یا ساختار دیگر
از جمله شیء gmdistribution ردهٔ D11 که DistributionName
ندارد) بی‌تغییر به پیاده‌سازی پیشین می‌رود. آرگومان اضافهٔ
نامستند خطای روشن است، نه نادیده‌گرفته‌شده. شیء بریده
(truncated) از سطح عمومی ساخته نمی‌شود — truncate ردهٔ D03
است و این گام آن را نمی‌بندد — پس IsTruncated در این‌جا
خوانده نمی‌شود. mr.py دست نخورد؛ وابستگی تازه‌ای نیست.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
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
            help_text = (head.rstrip() + "\nگام ۱۱۷۷: " + note +
                         "\nمثال:" + tail)
        else:
            help_text = help_text + "\nگام ۱۱۷۷: " + note
        S[name] = (fn, help_text,
                   ORIG_ARITY.get(name, (-1, 1)),
                   ORIG_CAT.get(name, CAT))

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def pdobj_of(v):
        """(distribution name, [parameter scalars]) or None.

        A probability-distribution object in Taraz is the scalar
        struct makedist (ext_compat597) and fitdist (core) both
        return: DistributionName text plus numeric
        ParameterValues in documented parameter order. Anything
        else -- including the gmdistribution struct, which has
        no DistributionName -- is not claimed here."""
        if not isinstance(v, StructArray) or v.size != 1 \
                or "DistributionName" not in v.fields \
                or "ParameterValues" not in v.fields:
            return None
        d = v.data[0][0]
        dist = d["DistributionName"]
        dist = dist if isinstance(dist, str) else text_of(dist)
        if dist is None or not str(dist).strip():
            return None
        try:
            vals = np.asarray(d["ParameterValues"],
                              dtype=float).ravel()
        except (TypeError, ValueError):
            return None
        if vals.size == 0 or np.iscomplexobj(
                np.asarray(d["ParameterValues"])):
            return None
        return str(dist).strip(), [float(t) for t in vals]

    def make_eval(name):
        def f(it, a):
            if a:
                pd = pdobj_of(a[0])
                if pd is not None:
                    dist, params = pd
                    rest = list(a[1:])
                    if name == "cdf":
                        if len(rest) == 2:
                            t = rest[1] if isinstance(
                                rest[1], str) else text_of(rest[1])
                            if t is None or t.strip().lower() \
                                    != "upper":
                                err(name, "گزینهٔ شیء فقط "
                                          "'upper' است: "
                                          "cdf(pd,x,'upper')")
                            return ORIG[name](
                                it, [dist, rest[0]] + params
                                + ["upper"])
                        if len(rest) != 1:
                            err(name, "cdf(pd,x) یا "
                                      "cdf(pd,x,'upper')")
                    elif len(rest) != 1:
                        err(name, f"{name}(pd,"
                                  f"{'p' if name == 'icdf' else 'x'})"
                                  " یک آرگومان پس از شیء می‌خواهد")
                    return ORIG[name](
                        it, [dist, rest[0]] + params)
            return ORIG[name](it, list(a))
        return f

    def b_random(it, a):
        if a:
            pd = pdobj_of(a[0])
            if pd is not None:
                dist, params = pd
                # 1x1 arrays, not bare floats: the generic form
                # reads the parameter shape as the default size,
                # and random(pd) is a 1x1 scalar, not 0-d
                return ORIG["random"](
                    it, [dist]
                    + [np.array([[p]]) for p in params]
                    + list(a[1:]))
        return ORIG["random"](it, list(a))

    override("pdf", make_eval("pdf"),
             "pdf(pd,x) روی شیء makedist و fitdist نیز هست.")
    override("cdf", make_eval("cdf"),
             "cdf(pd,x) و cdf(pd,x,'upper') روی شیء توزیع نیز هست.")
    override("icdf", make_eval("icdf"),
             "icdf(pd,p) روی شیء makedist و fitdist نیز هست.")
    override("random", b_random,
             "random(pd) و random(pd,m,n) روی شیء توزیع نیز هست.")
    return S
