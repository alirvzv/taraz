# -*- coding: utf-8 -*-
"""گام ۱۱۹۱ — دیسپچ predict برای مدل‌های fitcnb و fitcsvm و
fitcdiscr و fitcensemble و fitcgp و fitrtree (لاین ۱).

رده‌های D03 و D05 و D06 و D07 و D08 و D09 از فازینگ ۱۱۸۵
(notes/fuzz/fuzz1185-fa.md): مدل‌ها از فازهای ۳۴۶ تا ۳۵۶
برازش می‌شوند و پیش‌بینی تخصصی هر یک (predictNB و predictSVM
و predictDiscr و predictEnsemble و predictGP و predictRTree)
هست، اما صورت مستند MathWorks یعنی predict(mdl, Xnew) در
هسته فقط fitlm/fitglm (Beta) و fitctree (CutPredictor) و
fitcknn (NumNeighbors) را می‌شناخت و هر مدل دیگر را با خطای
«predict: mdl مدل fitlm است» رد می‌کرد؛ حدود ۴۱۱ ناهمخوانی
از ۸۷۰ از همین یک علت بود. بازتولید کمینهٔ پیش از این گام:
m=fitcnb(X,Y); predict(m,[0.2 0.2]) خطا می‌داد.

این ماژول predict را override می‌کند: اگر ساختار مدل فیلد
ModelType با یکی از شش مقدار بالا داشته باشد، فراخوانی به
پیش‌بینی تخصصی همان مدل واگذار می‌شود تا برچسب و امتیاز
دقیقاً همان محاسبهٔ فاز سازنده باشد — بیز سادهٔ گاوسی با
Mu و Variance و Prior، SVM با AlphaSigned و Bias و
SupportVectors، تحلیل ممیز با Mu و Precision و LogDeterminant
و Prior، آنسامبل با NodeProbability درخت‌ها، GP با احتمال
پسینی و درخت رگرسیون با NodeMean برگ‌ها — و در غیر این صورت
پیاده‌سازی هسته بی‌تغییر اجرا می‌شود (fitlm و fitglm و
fitctree و fitcknn و fitrlinear). خروجی دوم برای طبقه‌بندها
امتیاز/پسینی و برای fitrtree تنها yhat است؛ آریتی predict
همان (2, 2) هسته می‌ماند، پس خروجی سوم تخصصی‌ها (logp در
NB و discr، posterior در SVM) از راه predict عرضه نمی‌شود و
با قرارداد مستند MathWorks ناسازگار نمی‌گردد. mr.py دست
نخورد؛ وابستگی تازه‌ای نیست؛ sklearn روی این ماشین نیست و
اوراکل تست نگهبان محاسبهٔ مستقل دستی است.
"""

_ROUTES = {
    "fitcnb": "predictNB",
    "fitcsvm": "predictSVM",
    "fitcdiscr": "predictDiscr",
    "fitcensemble": "predictEnsemble",
    "fitcgp": "predictGP",
    "fitrtree": "predictRTree",
}


def register(H):
    import mr as _mr

    text_of = H["text_of"]
    StructArray = H["StructArray"]

    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    ORIG_CAT = {}
    for _t, _ns in _mr._HELP_CATEGORIES:
        for _n in _ns:
            ORIG_CAT[_n] = _t
    S = {}

    def override(name, fn, note):
        help_text = ORIG_HELP.get(name, name)
        if "مثال:" in help_text:
            head, tail = help_text.split("مثال:", 1)
            help_text = (head.rstrip() + "\nگام ۱۱۹۱: " + note +
                         "\nمثال:" + tail)
        else:
            help_text = help_text + "\nگام ۱۱۹۱: " + note
        S[name] = (fn, help_text,
                   ORIG_ARITY.get(name, (-1, 1)),
                   ORIG_CAT.get(name, "یادگیری ماشین"))

    def b_predict(it, a):
        if len(a) == 2 and isinstance(a[0], StructArray) \
                and a[0].size == 1 \
                and "ModelType" in a[0].fields:
            model_type = text_of(a[0].data[0][0].get("ModelType"))
            target = _ROUTES.get(
                model_type.strip().lower()
                if isinstance(model_type, str) else None)
            if target is not None and target in ORIG:
                return ORIG[target](it, list(a))
        return ORIG["predict"](it, list(a))

    override("predict", b_predict,
             "مدل‌های fitcnb و fitcsvm و fitcdiscr و "
             "fitcensemble و fitcgp و fitrtree نیز با "
             "predict(mdl, Xnew) پیش‌بینی می‌شوند؛ خروجی دوم "
             "طبقه‌بندها امتیاز/پسینی است.")
    return S
