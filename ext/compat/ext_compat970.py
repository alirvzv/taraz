# -*- coding: utf-8 -*-
"""گام ۹۷۰ — سازگاری OpenCV Interface (لاین ۱):
نقص‌های D1 تا D8 گام ۹۶۷ (fuzz967-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz967؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۶۷ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۶۷ ماند (دو بُعد
تحلیلی).
پنج نام مستند غایب ماندهٔ گام ۹۶۷
(ocvKeyPointsToStruct و ocvMxArrayToCvRect و
ocvCvRectToMxArray و ocvCvBox2DToMxArray و
ocvMxArrayFromPoints2f) همه گرفته شد و برای رسیدن به
هشت نام تازه، سه نام مستند دیگر همان خانواده از
صفحه‌های رسمی MathWorks «Use Prebuilt MATLAB
Interface to OpenCV» و «Install and Use Computer
Vision Toolbox Interface for OpenCV in MATLAB» افزوده
شد: clibArray و underlyingValue و mexOpenCV؛ غیبت هر
هشت نام پیش از ساخت در برابر mr.BUILTINS با جمع کل
۷۰۷۶ راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است. یک نام مستند دیگر
همان خانواده (visionSupportPackages) و هفت مدخل
قالبی _{DataType} صادقانه غایب ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat970-fa.md):
createMat شیء رابط متلب برای کلاس Mat در OpenCV
می‌سازد؛ createUMat شیء رابط متلب برای کلاس UMat در
OpenCV می‌سازد؛ getBasePtr شیء رابط متلب برای کلاس
پایهٔ OpenCV می‌سازد؛ getImage تصویرهای ذخیره‌شده در
شیء رابط متلب کلاس OpenCV را می‌خواند؛
keyPointsToStruct شیء KeyPoints در OpenCV را به
ساختار متلب تبدیل می‌کند؛ rectToBbox از خروجی‌های شیء
رابط متلب کلاس Rect در OpenCV جعبه‌های مرزی حساب
می‌کند؛ ocvCheckFeaturePointsStruct وارسی می‌کند که
ساختار متلب نمایندهٔ نقاط ویژگی است؛
ocvStructToKeyPoints ساختار نقاط ویژگی متلب را به
بردار KeyPoint در OpenCV تبدیل می‌کند.
ocvKeyPointsToStruct KeyPointهای OpenCV را به ساختار
متلب تبدیل می‌کند؛ ocvMxArrayToCvRect mxArray را به
Rect در OpenCV تبدیل می‌کند؛ ocvCvRectToMxArray
Rect در OpenCV را به mxArray تبدیل می‌کند؛
ocvCvBox2DToMxArray Box2D در OpenCV را به mxArray
تبدیل می‌کند؛ ocvMxArrayFromPoints2f از نقاط دوبعدی
شناور mxArray می‌سازد؛ clibArray شیئی نمایندهٔ
آرایه‌های بومی OpenCV یا انواع std::vector
برمی‌گرداند؛ underlyingValue مقادیر عددی زیرین اشیای
شمارشی OpenCV را برمی‌گرداند؛ mexOpenCV از کد C++
مربوط به OpenCV فایل MEX می‌سازد. بیش از این ادعایی
نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۶۷.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ کتابخانهٔ OpenCV فراخوانده نمی‌شود، هیچ
شیء Mat یا UMat یا کلاس پایه ساخته نمی‌شود، هیچ
تصویری خوانده نمی‌شود، هیچ تبدیلی انجام نمی‌شود، هیچ
ساختار نقاط ویژگی وارسی نمی‌شود و هیچ فایل MEXای
ساخته نمی‌شود و HasOpenCVAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۶۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء رابط Mat مستند و Connected صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: createUMat میدان HasCreatedUMatObject
صفرِ صادقانه و شمار واقعیِ ورودی NumUMatObjectSets و
نشاندن سازگاری را دارد؛ هیچ شیء رابط UMat ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: getBasePtr میدان
HasCreatedBasePtrObject صفرِ صادقانه و شمار واقعیِ
ورودی NumBasePtrSets و نشاندن سازگاری را دارد؛ هیچ
شیء رابط کلاس پایه‌ای ساخته نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D4 نیمه‌بسته: getImage میدان HasReadOpenCVImage
صفرِ صادقانه و شمار واقعیِ ورودی NumImageReadSets و
نشاندن سازگاری را دارد؛ هیچ تصویری از شیء رابط
OpenCV خوانده نمی‌شود و Connected صفر ماند و سنجاق
ماند.
D5 نیمه‌بسته: keyPointsToStruct میدان
HasConvertedKeyPointsToStruct صفرِ صادقانه و شمار
واقعیِ ورودی NumKeyPointsToStructSets و نشاندن
سازگاری را دارد؛ هیچ KeyPoints به ساختار تبدیل
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: rectToBbox میدان HasComputedRectBbox
صفرِ صادقانه و شمار واقعیِ ورودی NumRectBboxSets و
نشاندن سازگاری را دارد؛ هیچ جعبهٔ مرزی از Rect حساب
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: ocvCheckFeaturePointsStruct میدان
HasCheckedFeaturePointsStruct صفرِ صادقانه و شمار
واقعیِ ورودی NumFeaturePointsCheckSets و نشاندن
سازگاری را دارد؛ هیچ ساختار نقاط ویژگی وارسی نمی‌شود
و آرگومان‌های مستند شیء و ساختار گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: ocvStructToKeyPoints میدان
HasConvertedStructToKeyPoints صفرِ صادقانه و شمار
واقعیِ ورودی NumStructToKeyPointsSets و نشاندن
سازگاری را دارد و هشت نام مستند تازهٔ خانواده ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ یک نام مستند دیگر
(visionSupportPackages) و هفت مدخل قالبی
_{DataType} صادقانه غایب ماندند و هیچ کتابخانهٔ
OpenCV واقعی در کار نیست و Launched صفر ماند و سنجاق
ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ هیچ تبدیلی انجام، هیچ شیئی ساخته و هیچ
فایل MEXای ساخته نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasOpenCVAccess
و HasCreatedMatObject و NumMatObjectSets و
HasCreatedUMatObject و NumUMatObjectSets و
HasCreatedBasePtrObject و NumBasePtrSets و
HasReadOpenCVImage و NumImageReadSets و
HasConvertedKeyPointsToStruct و
NumKeyPointsToStructSets و HasComputedRectBbox و
NumRectBboxSets و HasCheckedFeaturePointsStruct و
NumFeaturePointsCheckSets و
HasConvertedStructToKeyPoints و
NumStructToKeyPointsSets و TargetNameLength و
NumOcvKeyPointsToStructSets و
HasConvertedOcvKeyPointsToStruct و
OcvKeyPointsToStructSetsSet و NumMxArrayToCvRectSets
و HasConvertedMxArrayToCvRect و
MxArrayToCvRectSetsSet و NumCvRectToMxArraySets و
HasConvertedCvRectToMxArray و CvRectToMxArraySetsSet
و NumCvBox2DToMxArraySets و
HasConvertedCvBox2DToMxArray و
CvBox2DToMxArraySetsSet و NumMxArrayFromPoints2fSets
و HasCreatedMxArrayFromPoints2f و
MxArrayFromPoints2fSetsSet و NumClibArraySets و
HasCreatedClibArray و ClibArraySetsSet و
NumUnderlyingValueSets و HasReturnedUnderlyingValue و
UnderlyingValueSetsSet و NumMexOpenCVSets و
HasBuiltMexOpenCVFile و MexOpenCVSetsSet و TotalParams
نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "OpenCV Interface"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no OpenCV engine is available; no "
                 "OpenCV library was called, no Mat, "
                 "UMat or base-class object was "
                 "created, no image was read, no "
                 "conversion was performed, no feature "
                 "points struct was checked and no MEX "
                 "file was built")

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
        "createMat": "createMat",
        "createUMat": "createUMat",
        "getBasePtr": "getBasePtr",
        "getImage": "getImage",
        "keyPointsToStruct": "keyPointsToStruct",
        "rectToBbox": "rectToBbox",
        "ocvCheckFeaturePointsStruct":
            "ocvCheckFeaturePointsStruct",
        "ocvStructToKeyPoints": "ocvStructToKeyPoints",
    }
    MODE = {
        "createMat": "Mat",
        "createUMat": "UMat",
        "getBasePtr": "BasePtr",
        "getImage": "Image",
        "keyPointsToStruct": "KeyPointsToStruct",
        "rectToBbox": "RectToBbox",
        "ocvCheckFeaturePointsStruct":
            "CheckFeaturePointsStruct",
        "ocvStructToKeyPoints": "StructToKeyPoints",
    }
    ENGINE = {nm: "OpenCVInterface" for nm in KIND}
    SPECIFIC = {
        "createMat": (
            "HasCreatedMatObject",
            "NumMatObjectSets"),
        "createUMat": (
            "HasCreatedUMatObject",
            "NumUMatObjectSets"),
        "getBasePtr": (
            "HasCreatedBasePtrObject",
            "NumBasePtrSets"),
        "getImage": (
            "HasReadOpenCVImage",
            "NumImageReadSets"),
        "keyPointsToStruct": (
            "HasConvertedKeyPointsToStruct",
            "NumKeyPointsToStructSets"),
        "rectToBbox": (
            "HasComputedRectBbox",
            "NumRectBboxSets"),
        "ocvCheckFeaturePointsStruct": (
            "HasCheckedFeaturePointsStruct",
            "NumFeaturePointsCheckSets"),
        "ocvStructToKeyPoints": (
            "HasConvertedStructToKeyPoints",
            "NumStructToKeyPointsSets"),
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
                "HasOpenCVAccess": sc(0),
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
            "Engine": "OpenCVInterface",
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
            "HasOpenCVAccess": sc(0),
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

    ocvKeyPointsToStruct = _prop(
        "ocvKeyPointsToStruct", 9,
        "NumOcvKeyPointsToStructSets",
        "HasConvertedOcvKeyPointsToStruct",
        "OcvKeyPointsToStructSetsSet")
    ocvMxArrayToCvRect = _prop(
        "ocvMxArrayToCvRect", 10,
        "NumMxArrayToCvRectSets",
        "HasConvertedMxArrayToCvRect",
        "MxArrayToCvRectSetsSet")
    ocvCvRectToMxArray = _prop(
        "ocvCvRectToMxArray", 11,
        "NumCvRectToMxArraySets",
        "HasConvertedCvRectToMxArray",
        "CvRectToMxArraySetsSet")
    ocvCvBox2DToMxArray = _prop(
        "ocvCvBox2DToMxArray", 12,
        "NumCvBox2DToMxArraySets",
        "HasConvertedCvBox2DToMxArray",
        "CvBox2DToMxArraySetsSet")
    ocvMxArrayFromPoints2f = _prop(
        "ocvMxArrayFromPoints2f", 13,
        "NumMxArrayFromPoints2fSets",
        "HasCreatedMxArrayFromPoints2f",
        "MxArrayFromPoints2fSetsSet")
    clibArray = _prop(
        "clibArray", 14,
        "NumClibArraySets",
        "HasCreatedClibArray",
        "ClibArraySetsSet")
    underlyingValue = _prop(
        "underlyingValue", 15,
        "NumUnderlyingValueSets",
        "HasReturnedUnderlyingValue",
        "UnderlyingValueSetsSet")
    mexOpenCV = _prop(
        "mexOpenCV", 16,
        "NumMexOpenCVSets",
        "HasBuiltMexOpenCVFile",
        "MexOpenCVSetsSet")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "ocvKeyPointsToStruct": (
            ocvKeyPointsToStruct,
            "ocvKeyPointsToStruct\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ KeyPointای به ساختار تبدیل نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ocvKeyPointsToStruct('tgt970a',2);"
            " s=h.NumOcvKeyPointsToStructSets;", (2, 1)),
        "ocvMxArrayToCvRect": (
            ocvMxArrayToCvRect,
            "ocvMxArrayToCvRect\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ mxArrayای به Rect تبدیل نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ocvMxArrayToCvRect('tgt970bb',2);"
            " s=h.NumMxArrayToCvRectSets;", (2, 1)),
        "ocvCvRectToMxArray": (
            ocvCvRectToMxArray,
            "ocvCvRectToMxArray\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ Rectای به mxArray تبدیل نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ocvCvRectToMxArray('tgt970ccc',2);"
            " s=h.NumCvRectToMxArraySets;", (2, 1)),
        "ocvCvBox2DToMxArray": (
            ocvCvBox2DToMxArray,
            "ocvCvBox2DToMxArray\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ Box2Dای به mxArray تبدیل نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ocvCvBox2DToMxArray('tgt970dddd',2);"
            " s=h.NumCvBox2DToMxArraySets;", (2, 1)),
        "ocvMxArrayFromPoints2f": (
            ocvMxArrayFromPoints2f,
            "ocvMxArrayFromPoints2f\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ mxArrayای از نقاط ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ocvMxArrayFromPoints2f('tgt970eeeee',2);"
            " s=h.NumMxArrayFromPoints2fSets;", (2, 1)),
        "clibArray": (
            clibArray,
            "clibArray\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شیء آرایهٔ بومی‌ای ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=clibArray('tgt970ffffff',2);"
            " s=h.NumClibArraySets;", (2, 1)),
        "underlyingValue": (
            underlyingValue,
            "underlyingValue\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مقدار عددی زیرینی برگردانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=underlyingValue('tgt970ggggggg',2);"
            " s=h.NumUnderlyingValueSets;", (2, 1)),
        "mexOpenCV": (
            mexOpenCV,
            "mexOpenCV\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فایل MEXای ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=mexOpenCV('tgt970hhhhhhhh',2);"
            " s=h.NumMexOpenCVSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
