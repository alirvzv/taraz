# -*- coding: utf-8 -*-
"""گام ۸۸۶ — سازگاری Predictive Maintenance Toolbox
(لاین ۱): نقص‌های D1 تا D8 گام ۸۸۳ (fuzz883-fa.md). ثبت
با glob خودکار ext_compat* پس از ext_fuzz883؛ mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ
استاندارد پایتون و numpy موجود). سبد فازینگ گام ۸۸۳
عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و شمار
آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و Stored
و NumModels و NumType و صفرهای Launched و Connected
و Simulated) بی‌تغییر ماند و فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۸۸۳ ماند (دو
بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از ماندهٔ چهارده‌نامی
گام ۸۸۳: findSimilar و diagnosticFeatures و
meanDifferenceModel و rpmtrack و rainflow و pkurtosis
و pentropy و modalfrf؛ غیبت هر هشت نام پیش از ساخت
در برابر mr.BUILTINS با جمع کل ۶۷۴۰ راستی‌آزمایی شد
(در mr.py و PHASES-fa.md و DOCS-fa.md نیز غایب‌اند و
در ext/ فقط در فهرست ماندهٔ docstring گام ۸۸۳ آمده‌اند)
و جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است. شش نام مستند دیگر در ماندهٔ برچسب‌خورده
ماندند و ساخته نشدند: reliabilitySurvivalModel و
monotonicity و prognosability و trendability و
saveRULModelForCoder و loadRULModelForCoder.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(فهرست توابع Predictive Maintenance Toolbox و صفحهٔ
مدل‌های پیش‌بینی عمر مفید باقی‌مانده در
https://se.mathworks.com/help/releases/R2022b/predmaint/predict-remaining-useful-life.html
و شاخص‌های وضعیت در خط فرمان در
https://www.mathworks.com/help/releases/R2023b/predmaint/identify-condition-indicators-at-the-command-line-1.html?s_tid=CRUX_lftnav):
findSimilar اعضای مشابه ensemble را می‌یابد؛
diagnosticFeatures ویژگی‌های تشخیصی استخراج می‌کند؛
meanDifferenceModel مدل اختلاف میانگین برای برآورد
عمر مفید باقی‌مانده است؛ rpmtrack سرعت چرخش را از
سیگنال ارتعاش ردیابی می‌کند؛ rainflow شمارش چرخهٔ
بار خستگی است؛ pkurtosis کرتوزیس طیفی است؛ pentropy
آنتروپی طیفی است؛ و modalfrf تابع پاسخ فرکانسی مودال
را برآورد می‌کند.
overrideها ۸ تاست: هر ۸ نام گام ۸۸۳.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ دادهٔ ensembleای خوانده نمی‌شود، هیچ
مدل شباهت یا تخریب یا بقایی برازش نمی‌شود، هیچ عمر
مفیدی برآورد نمی‌شود، هیچ عضو مشابهی یافته نمی‌شود،
هیچ ویژگی تشخیصی استخراج نمی‌شود، هیچ سرعت چرخشی
ردیابی نمی‌شود، هیچ چرخهٔ rainflow شمرده نمی‌شود،
هیچ کرتوزیس یا آنتروپی طیفی و هیچ پاسخ فرکانسی
مودالی محاسبه نمی‌شود و هیچ برآورد عمر مفیدی در کار
نیست و HasRULEstimation صفر است. نشاندن‌ها واقعاً در
رجیستری سازگاری این فرایند ذخیره می‌شوند (Stored یک
و NumCompatSettings شمار تنظیم‌های سازگاری همان جفت
بُعد و TotalNumModels جمع NumModels اصلی و آن شمار)
و نام‌های تازه واقعاً روی ورودی حساب می‌شوند (شمارهای
طول نام مدل و رکورد از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۸۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء datastore یا مدل عمر مفید مستند و Launched
صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: simulationEnsembleDatastore میدان
HasEnsembleData صفرِ صادقانه و شمار واقعیِ ورودی
NumEnsembleMembers و نشاندن سازگاری را دارد؛ دادهٔ
ensembleای خوانده نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D3 نیمه‌بسته: hashSimilarityModel و
pairwiseSimilarityModel میدان
HasHashSimilarityModel و HasPairwiseSimilarityModel
صفرِ صادقانه و شمار واقعیِ ورودی
NumHashSimilarityModels و
NumPairwiseSimilarityModels و نشاندن سازگاری را
دارند؛ مدل شباهتی برازش نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D4 نیمه‌بسته: residualSimilarityModel و
exponentialDegradationModel میدان
HasResidualSimilarityModel و
HasExponentialDegradationModel صفرِ صادقانه و شمار
واقعیِ ورودی NumResidualSimilarityModels و
NumExponentialDegradationModels و نشاندن سازگاری را
دارند؛ مدلی برازش نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: linearDegradationModel میدان
HasLinearDegradationModel صفرِ صادقانه و شمار
واقعیِ ورودی NumLinearDegradationModels و نشاندن
سازگاری را دارد؛ مدل تخریبی برازش نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: covariateSurvivalModel و predictRUL
میدان HasCovariateSurvivalModel و HasRULPrediction
صفرِ صادقانه و شمار واقعیِ ورودی
NumCovariateSurvivalModels و NumRULPredictions و
نشاندن سازگاری را دارند؛ عمر مفیدی برآورد نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ دادهٔ
ensemble یا شیء مدل مستند را نمی‌گیرند و Launched
صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ شش نام مستند دیگر
(reliabilitySurvivalModel و monotonicity و
prognosability و trendability و saveRULModelForCoder
و loadRULModelForCoder) در ماندهٔ برچسب‌خورده ماندند
و ساخته نشدند و هیچ برآورد عمر مفید واقعی‌ای
شبیه‌سازی نمی‌شود و Launched و Connected صفر ماندند
و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام مدل و شمار رکورد
می‌گیرند؛ داده‌ای خوانده نمی‌شود و عضوی یافته نمی‌شود
و ویژگی‌ای استخراج نمی‌شود و مدلی برازش نمی‌شود و
سرعتی ردیابی نمی‌شود و چرخه‌ای شمرده نمی‌شود و
کرتوزیس و آنتروپی و پاسخ فرکانسی محاسبه نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای ورودی،
و میدان‌های شبیه‌سازی Message و Kind و Mode و Engine
و HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasRULEstimation و
HasEnsembleData و NumEnsembleMembers و
HasHashSimilarityModel و NumHashSimilarityModels و
HasPairwiseSimilarityModel و
NumPairwiseSimilarityModels و
HasResidualSimilarityModel و
NumResidualSimilarityModels و
HasExponentialDegradationModel و
NumExponentialDegradationModels و
HasLinearDegradationModel و
NumLinearDegradationModels و
HasCovariateSurvivalModel و
NumCovariateSurvivalModels و HasRULPrediction و
NumRULPredictions و ModelNameLength و
NumSimilarMembers و HasSimilarMember و
SimilarMembersFound و NumDiagnosticFeatures و
HasDiagnosticFeature و DiagnosticFeaturesExtracted و
NumMeanDifferenceModels و HasMeanDifferenceModel و
MeanDifferenceModelsFitted و NumRpmTracks و
HasRpmTrack و RpmTracksComputed و NumRainflowCycles
و HasRainflowCycle و RainflowCyclesCounted و
NumPkurtosisValues و HasPkurtosisValue و
PkurtosisValuesComputed و NumPentropyValues و
HasPentropyValue و PentropyValuesComputed و
NumModalFrfs و HasModalFrf و ModalFrfsComputed و
TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Predictive Maintenance Toolbox"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Predictive Maintenance engine "
                 "is available; no ensemble data was "
                 "read, no similarity, degradation or "
                 "survival model was fitted, no "
                 "remaining useful life was estimated, "
                 "no similar member was found, no "
                 "diagnostic feature was extracted, "
                 "no rotational speed was tracked, no "
                 "rainflow cycle was counted and no "
                 "spectral kurtosis, spectral entropy "
                 "or modal frequency response was "
                 "computed")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[float(x)]])

    def struct(d):
        return StructArray(list(d), [[d]])

    def augment(obj, extra):
        d = obj.data[0][0]
        for k, v in extra.items():
            d[k] = v
            if k not in obj.fields:
                obj.fields.append(k)
        return obj

    def text(name, v, what="متن"):
        t = text_of(v)
        if t is None or not t:
            err(name, f"{what} متن لازم است")
        return t

    def scalar(name, v, what):
        try:
            arr = np.asarray(v, dtype=float)
        except (TypeError, ValueError):
            err(name, f"{what} اسکالر متناهی لازم است")
        if arr.size != 1 or not np.isfinite(arr).all():
            err(name, f"{what} اسکالر متناهی لازم است")
        return float(arr.ravel()[0])

    def posint(name, v, what, lo):
        x = scalar(name, v, what)
        if x != int(x) or x < lo:
            err(name, f"{what} عدد صحیح دست‌کم {lo} "
                      "لازم است")
        return int(x)

    def csum(s):
        return sum(ord(c) for c in s)

    def store(dim1, dim2, setting):
        entry = REGISTRY.setdefault((dim1, dim2), {})
        entry[setting] = 1
        return len(entry)

    # ---------- overrides (D1-D8) ----------
    KIND = {
        "simulationEnsembleDatastore":
            "simulationEnsembleDatastore",
        "hashSimilarityModel": "hashSimilarityModel",
        "pairwiseSimilarityModel":
            "pairwiseSimilarityModel",
        "residualSimilarityModel":
            "residualSimilarityModel",
        "exponentialDegradationModel":
            "exponentialDegradationModel",
        "linearDegradationModel":
            "linearDegradationModel",
        "covariateSurvivalModel":
            "covariateSurvivalModel",
        "predictRUL": "predictRUL",
    }
    MODE = {
        "simulationEnsembleDatastore": "Datastore",
        "hashSimilarityModel": "Similarity",
        "pairwiseSimilarityModel": "Similarity",
        "residualSimilarityModel": "Similarity",
        "exponentialDegradationModel": "Degradation",
        "linearDegradationModel": "Degradation",
        "covariateSurvivalModel": "Survival",
        "predictRUL": "Predict",
    }
    ENGINE = {nm: "PREDICTIVEMAINTENANCE" for nm in KIND}
    SPECIFIC = {
        "simulationEnsembleDatastore": (
            "HasEnsembleData", "NumEnsembleMembers"),
        "hashSimilarityModel": (
            "HasHashSimilarityModel",
            "NumHashSimilarityModels"),
        "pairwiseSimilarityModel": (
            "HasPairwiseSimilarityModel",
            "NumPairwiseSimilarityModels"),
        "residualSimilarityModel": (
            "HasResidualSimilarityModel",
            "NumResidualSimilarityModels"),
        "exponentialDegradationModel": (
            "HasExponentialDegradationModel",
            "NumExponentialDegradationModels"),
        "linearDegradationModel": (
            "HasLinearDegradationModel",
            "NumLinearDegradationModels"),
        "covariateSurvivalModel": (
            "HasCovariateSurvivalModel",
            "NumCovariateSurvivalModels"),
        "predictRUL": ("HasRULPrediction",
                       "NumRULPredictions"),
    }

    def _override(name):
        def fn(it, a):
            obj = ORIG[name](it, a)
            d = obj.data[0][0]
            dim1 = float(np.asarray(
                d["Dim1"], dtype=float).ravel()[0])
            dim2 = float(np.asarray(
                d["Dim2"], dtype=float).ravel()[0])
            base = float(np.asarray(
                d["NumModels"], dtype=float).ravel()[0])
            n_compat = store(dim1, dim2,
                             "model:" + name)
            has_f, num_f = SPECIFIC[name]
            extra = {
                "Message": NO_ENGINE,
                "Kind": KIND[name],
                "Mode": MODE[name],
                "Engine": ENGINE[name],
                "HasCompatModel": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasRULEstimation": sc(0),
                has_f: sc(0),
                num_f: sc(dim1)}
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "PREDICTIVEMAINTENANCE",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatModel": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasRULEstimation": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def _prop(name, code, num_f, has_f, done_f):
        def fn(it, a):
            if len(a) != 2:
                err(name, f"modelName و {num_f} لازم است")
            model = text(name, a[0], "modelName")
            count = posint(name, a[1], num_f, 0)
            return _new(
                name, code, name, len(model), count,
                len(a), len(a), [model], 0,
                {"ModelNameLength": sc(len(model)),
                 num_f: sc(count),
                 has_f: sc(0),
                 done_f: sc(0)})
        return fn

    findSimilar = _prop(
        "findSimilar", 9, "NumSimilarMembers",
        "HasSimilarMember", "SimilarMembersFound")
    diagnosticFeatures = _prop(
        "diagnosticFeatures", 10,
        "NumDiagnosticFeatures",
        "HasDiagnosticFeature",
        "DiagnosticFeaturesExtracted")
    meanDifferenceModel = _prop(
        "meanDifferenceModel", 11,
        "NumMeanDifferenceModels",
        "HasMeanDifferenceModel",
        "MeanDifferenceModelsFitted")
    rpmtrack = _prop(
        "rpmtrack", 12, "NumRpmTracks",
        "HasRpmTrack", "RpmTracksComputed")
    rainflow = _prop(
        "rainflow", 13, "NumRainflowCycles",
        "HasRainflowCycle", "RainflowCyclesCounted")
    pkurtosis = _prop(
        "pkurtosis", 14, "NumPkurtosisValues",
        "HasPkurtosisValue", "PkurtosisValuesComputed")
    pentropy = _prop(
        "pentropy", 15, "NumPentropyValues",
        "HasPentropyValue", "PentropyValuesComputed")
    modalfrf = _prop(
        "modalfrf", 16, "NumModalFrfs",
        "HasModalFrf", "ModalFrfsComputed")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "findSimilar": (
            findSimilar,
            "findSimilar\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ عضو مشابهی یافته نمی‌شود و Connected صفر است.\n"
            "مثال: h=findSimilar('mdl886a',2);"
            " s=h.NumSimilarMembers;", (2, 1)),
        "diagnosticFeatures": (
            diagnosticFeatures,
            "diagnosticFeatures\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ ویژگی تشخیصی استخراج نمی‌شود و Connected صفر است.\n"
            "مثال: h=diagnosticFeatures('mdl886bb',2);"
            " s=h.NumDiagnosticFeatures;", (2, 1)),
        "meanDifferenceModel": (
            meanDifferenceModel,
            "meanDifferenceModel\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ مدل اختلاف میانگینی برازش نمی‌شود و Connected صفر است.\n"
            "مثال: h=meanDifferenceModel('mdl886ccc',2);"
            " s=h.NumMeanDifferenceModels;", (2, 1)),
        "rpmtrack": (
            rpmtrack,
            "rpmtrack\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ سرعت چرخشی ردیابی نمی‌شود و Connected صفر است.\n"
            "مثال: h=rpmtrack('mdl886dddd',2);"
            " s=h.NumRpmTracks;", (2, 1)),
        "rainflow": (
            rainflow,
            "rainflow\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ چرخهٔ خستگی شمرده نمی‌شود و Connected صفر است.\n"
            "مثال: h=rainflow('mdl886eeeee',2);"
            " s=h.NumRainflowCycles;", (2, 1)),
        "pkurtosis": (
            pkurtosis,
            "pkurtosis\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ کرتوزیس طیفی محاسبه نمی‌شود و Connected صفر است.\n"
            "مثال: h=pkurtosis('mdl886ffffff',2);"
            " s=h.NumPkurtosisValues;", (2, 1)),
        "pentropy": (
            pentropy,
            "pentropy\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ آنتروپی طیفی محاسبه نمی‌شود و Connected صفر است.\n"
            "مثال: h=pentropy('mdl886ggggggg',2);"
            " s=h.NumPentropyValues;", (2, 1)),
        "modalfrf": (
            modalfrf,
            "modalfrf\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ پاسخ فرکانسی مودال محاسبه نمی‌شود و Connected صفر است.\n"
            "مثال: h=modalfrf('mdl886hhhhhhhh',2);"
            " s=h.NumModalFrfs;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
