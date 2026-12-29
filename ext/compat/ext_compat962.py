# -*- coding: utf-8 -*-
"""گام ۹۶۲ — سازگاری Visual Inspection (لاین ۱):
نقص‌های D1 تا D8 گام ۹۵۹ (fuzz959-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz959؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۵۹ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۵۹ ماند (دو بُعد
تحلیلی).
از چهارده نام مستند غایب ماندهٔ گام ۹۵۹، ۸ نام تازهٔ
مستند رسمی MathWorks گرفته شد: anomalyMap و
percentileNormalizer و anomalyMapOverlay و
viewAnomalyDetectionResults و anomalyThreshold و
evaluateAnomalyDetection و anomalyDetectionMetrics و
uicaliper؛ غیبت هر هشت نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۷۰۴۴ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است. شش نام مستند ماندهٔ دیگر همان خانواده
(fitangle و uitsquare و uifitangle و uifitcircle و
snap و showmatches) صادقانه غایب ماندند و ساخته
نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat962-fa.md): anomalyMap
نقشهٔ امتیاز ناهنجاری پیکسل‌به‌پیکسل را برای تصویر
آزمون پیش‌بینی می‌کند؛ percentileNormalizer
نرمال‌ساز صدکی نقشهٔ ناهنجاری را از آمار صدکی
تصویرهای نرمال می‌سازد؛ anomalyMapOverlay نقشهٔ
امتیاز ناهنجاری را چون نقشهٔ گرمایی بر تصویر
می‌نشاند؛ viewAnomalyDetectionResults شکل تعاملی
نتیجه‌های طبقه‌بندی و نقشه‌های امتیاز سراسر مجموعه
داده را نمایش می‌دهد؛ anomalyThreshold آستانهٔ بهینهٔ
ناهنجاری را از امتیازها و برچسب‌ها حساب می‌کند؛
evaluateAnomalyDetection کیفیت نتیجه‌های آشکارسازی
ناهنجاری را با سنجه‌هایی چون ماتریس درهم‌ریختگی و
دقت میانگین می‌سنجد؛ anomalyDetectionMetrics
سنجه‌های ارزیابی را نگه می‌دارد؛ و uicaliper ابزار
کولیس را بر شیء تصویر می‌نشاند تا فاصله‌ها تعاملی
سنجیده شوند. بیش از این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۵۹.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ شبکهٔ یادگیری عمیقی ساخته یا آموزش داده
نمی‌شود، هیچ ناهنجاری‌ای آشکار نمی‌شود، هیچ فاصله یا
دایره‌ای در تصویری سنجیده نمی‌شود، هیچ مدل شکلی ساخته
و هیچ نمونه‌ای مکان‌یابی نمی‌شود، هیچ نقشه یا آستانه
یا سنجه‌ای حساب و هیچ شکل یا ابزار تعاملی‌ای گشوده
نمی‌شود و HasVisualInspectionAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۵۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه آشکارساز ناهنجاری Student-Teacher مستند و
Connected صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: fastFlowAnomalyDetector میدان
HasCreatedFastFlowDetector صفرِ صادقانه و شمار واقعیِ
ورودی NumFastFlowSets و نشاندن سازگاری را دارد؛ هیچ
شبکهٔ FastFlow ساخته یا آموزش داده نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: patchCoreAnomalyDetector میدان
HasCreatedPatchCoreDetector صفرِ صادقانه و شمار
واقعیِ ورودی NumPatchCoreSets و نشاندن سازگاری را
دارد؛ هیچ شبکهٔ PatchCore ساخته یا آموزش داده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: fcddAnomalyDetector میدان
HasCreatedFcddDetector صفرِ صادقانه و شمار واقعیِ
ورودی NumFcddSets و نشاندن سازگاری را دارد؛ هیچ
شبکهٔ FCDD ساخته یا آموزش داده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: caliper میدان
HasMeasuredCaliperDistance صفرِ صادقانه و شمار
واقعیِ ورودی NumCaliperSets و نشاندن سازگاری را
دارد؛ هیچ فاصله‌ای در دادهٔ تصویر سنجیده نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: fitcircle میدان HasMeasuredFitCircle
صفرِ صادقانه و شمار واقعیِ ورودی NumFitCircleSets و
نشاندن سازگاری را دارد؛ هیچ دایره‌ای در تصویری
سنجیده نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: shapemodel میدان HasCreatedShapeModel
صفرِ صادقانه و شمار واقعیِ ورودی NumShapeModelSets و
نشاندن سازگاری را دارد؛ هیچ مدل شکل‌مبنایی برای
مکان‌یابی شیء ساخته نمی‌شود و آرگومان‌های مستند
تصویر و گزینه گرفته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: matchshape میدان
HasMatchedShapeInstances صفرِ صادقانه و شمار واقعیِ
ورودی NumMatchShapeSets و نشاندن سازگاری را دارد و
هشت نام مستند ماندهٔ خانواده ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ شش نام مستند ماندهٔ دیگر صادقانه غایب
ماندند و هیچ موتور بازرسی بصری واقعی در کار نیست و
Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ هیچ نقشه یا آستانه یا سنجه‌ای حساب و هیچ
ابزار تعاملی‌ای گشوده نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasVisualInspectionAccess و
HasCreatedStudentTeacherDetector و NumStudentTeacherSets و
HasCreatedFastFlowDetector و NumFastFlowSets و
HasCreatedPatchCoreDetector و NumPatchCoreSets و
HasCreatedFcddDetector و NumFcddSets و
HasMeasuredCaliperDistance و NumCaliperSets و
HasMeasuredFitCircle و NumFitCircleSets و
HasCreatedShapeModel و NumShapeModelSets و
HasMatchedShapeInstances و NumMatchShapeSets و
TargetNameLength و NumAnomalyMapSets و
HasPredictedAnomalyMap و AnomalyMapSetsSet و
NumPercentileNormalizerSets و
HasCreatedPercentileNormalizer و
PercentileNormalizerSetsSet و NumAnomalyMapOverlaySets و
HasCreatedAnomalyMapOverlay و AnomalyMapOverlaySetsSet و
NumViewAnomalyResultsSets و
HasViewedAnomalyDetectionResults و
ViewAnomalyResultsSetsSet و NumAnomalyThresholdSets و
HasComputedAnomalyThreshold و AnomalyThresholdSetsSet و
NumEvaluateAnomalySets و HasEvaluatedAnomalyDetection و
EvaluateAnomalySetsSet و NumAnomalyMetricsSets و
HasCreatedAnomalyDetectionMetrics و
AnomalyMetricsSetsSet و NumUiCaliperSets و
HasCreatedUiCaliper و UiCaliperSetsSet و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Visual Inspection"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no visual inspection engine is "
                 "available; no deep learning network "
                 "was created or trained, no anomaly "
                 "was detected, no distance or circle "
                 "was measured in any image, no shape "
                 "model was built and no instance was "
                 "localized")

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
        "studentTeacherAnomalyDetector":
            "studentTeacherAnomalyDetector",
        "fastFlowAnomalyDetector":
            "fastFlowAnomalyDetector",
        "patchCoreAnomalyDetector":
            "patchCoreAnomalyDetector",
        "fcddAnomalyDetector": "fcddAnomalyDetector",
        "caliper": "caliper",
        "fitcircle": "fitcircle",
        "shapemodel": "shapemodel",
        "matchshape": "matchshape",
    }
    MODE = {
        "studentTeacherAnomalyDetector": "StudentTeacher",
        "fastFlowAnomalyDetector": "FastFlow",
        "patchCoreAnomalyDetector": "PatchCore",
        "fcddAnomalyDetector": "Fcdd",
        "caliper": "Caliper",
        "fitcircle": "Fitcircle",
        "shapemodel": "Shapemodel",
        "matchshape": "Matchshape",
    }
    ENGINE = {nm: "VisualInspection" for nm in KIND}
    SPECIFIC = {
        "studentTeacherAnomalyDetector": (
            "HasCreatedStudentTeacherDetector",
            "NumStudentTeacherSets"),
        "fastFlowAnomalyDetector": (
            "HasCreatedFastFlowDetector",
            "NumFastFlowSets"),
        "patchCoreAnomalyDetector": (
            "HasCreatedPatchCoreDetector",
            "NumPatchCoreSets"),
        "fcddAnomalyDetector": (
            "HasCreatedFcddDetector",
            "NumFcddSets"),
        "caliper": (
            "HasMeasuredCaliperDistance",
            "NumCaliperSets"),
        "fitcircle": (
            "HasMeasuredFitCircle",
            "NumFitCircleSets"),
        "shapemodel": (
            "HasCreatedShapeModel",
            "NumShapeModelSets"),
        "matchshape": (
            "HasMatchedShapeInstances",
            "NumMatchShapeSets"),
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
                "HasCompatStreaming": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasVisualInspectionAccess": sc(0),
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
            "Engine": "VisualInspection",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatStreaming": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasVisualInspectionAccess": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def _prop(name, code, num_f, has_f, done_f):
        def fn(it, a):
            if len(a) != 2:
                err(name, f"targetName و {num_f} لازم است")
            target = text(name, a[0], "targetName")
            count = posint(name, a[1], num_f, 0)
            return _new(
                name, code, name, len(target), count,
                len(a), len(a), [target], 0,
                {"TargetNameLength": sc(len(target)),
                 num_f: sc(count),
                 has_f: sc(0),
                 done_f: sc(0)})
        return fn

    anomalyMap = _prop(
        "anomalyMap", 9,
        "NumAnomalyMapSets",
        "HasPredictedAnomalyMap",
        "AnomalyMapSetsSet")
    percentileNormalizer = _prop(
        "percentileNormalizer", 10,
        "NumPercentileNormalizerSets",
        "HasCreatedPercentileNormalizer",
        "PercentileNormalizerSetsSet")
    anomalyMapOverlay = _prop(
        "anomalyMapOverlay", 11,
        "NumAnomalyMapOverlaySets",
        "HasCreatedAnomalyMapOverlay",
        "AnomalyMapOverlaySetsSet")
    viewAnomalyDetectionResults = _prop(
        "viewAnomalyDetectionResults", 12,
        "NumViewAnomalyResultsSets",
        "HasViewedAnomalyDetectionResults",
        "ViewAnomalyResultsSetsSet")
    anomalyThreshold = _prop(
        "anomalyThreshold", 13,
        "NumAnomalyThresholdSets",
        "HasComputedAnomalyThreshold",
        "AnomalyThresholdSetsSet")
    evaluateAnomalyDetection = _prop(
        "evaluateAnomalyDetection", 14,
        "NumEvaluateAnomalySets",
        "HasEvaluatedAnomalyDetection",
        "EvaluateAnomalySetsSet")
    anomalyDetectionMetrics = _prop(
        "anomalyDetectionMetrics", 15,
        "NumAnomalyMetricsSets",
        "HasCreatedAnomalyDetectionMetrics",
        "AnomalyMetricsSetsSet")
    uicaliper = _prop(
        "uicaliper", 16,
        "NumUiCaliperSets",
        "HasCreatedUiCaliper",
        "UiCaliperSetsSet")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "anomalyMap": (
            anomalyMap,
            "anomalyMap\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نقشهٔ امتیاز ناهنجاری پیش‌بینی نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=anomalyMap('tgt962a',2);"
            " s=h.NumAnomalyMapSets;", (2, 1)),
        "percentileNormalizer": (
            percentileNormalizer,
            "percentileNormalizer\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نرمال‌ساز صدکی ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=percentileNormalizer('tgt962bb',2);"
            " s=h.NumPercentileNormalizerSets;", (2, 1)),
        "anomalyMapOverlay": (
            anomalyMapOverlay,
            "anomalyMapOverlay\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نقشهٔ گرمایی بر تصویری نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=anomalyMapOverlay('tgt962ccc',2);"
            " s=h.NumAnomalyMapOverlaySets;", (2, 1)),
        "viewAnomalyDetectionResults": (
            viewAnomalyDetectionResults,
            "viewAnomalyDetectionResults\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شکل تعاملی نتیجه‌ها گشوده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=viewAnomalyDetectionResults('tgt962dddd',2);"
            " s=h.NumViewAnomalyResultsSets;", (2, 1)),
        "anomalyThreshold": (
            anomalyThreshold,
            "anomalyThreshold\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ آستانهٔ بهینهٔ ناهنجاری حساب نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=anomalyThreshold('tgt962eeeee',2);"
            " s=h.NumAnomalyThresholdSets;", (2, 1)),
        "evaluateAnomalyDetection": (
            evaluateAnomalyDetection,
            "evaluateAnomalyDetection\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ کیفیت آشکارسازی سنجیده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=evaluateAnomalyDetection('tgt962ffffff',2);"
            " s=h.NumEvaluateAnomalySets;", (2, 1)),
        "anomalyDetectionMetrics": (
            anomalyDetectionMetrics,
            "anomalyDetectionMetrics\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شیء سنجه‌های ارزیابی ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=anomalyDetectionMetrics('tgt962ggggggg',2);"
            " s=h.NumAnomalyMetricsSets;", (2, 1)),
        "uicaliper": (
            uicaliper,
            "uicaliper\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ابزار کولیس تعاملی بر تصویری نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=uicaliper('tgt962hhhhhhhh',2);"
            " s=h.NumUiCaliperSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
