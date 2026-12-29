# -*- coding: utf-8 -*-
"""گام ۹۸۶ — سازگاری Hyperspectral Imaging Library
(لاین ۱): نقص‌های D1 تا D8 گام ۹۸۳ (fuzz983-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz983؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۸۳ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۸۳ ماند (دو بُعد
تحلیلی).
هشت نام مستند غایب ماندهٔ گام ۹۸۳ گرفته شد
(assignData و cropData و selectBands و removeBands و
resampleBands و colorize و apply و denoiseNGMeet؛
غیبت هر هشت نام پیش از ساخت در برابر mr.BUILTINS با
جمع کل ۷۱۳۸ راستی‌آزمایی شد و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است). از
پنجاه‌وسه ماندهٔ گام ۹۸۳ چهل‌وپنج نام سادهٔ مستند
غایب دیگر صادقانه مانده و ساخته‌نشده می‌مانند و سه
نام از پیش حاضر gather و merge و run بازسازی نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat986-fa.md):
hypercube دادهٔ فراطیفی می‌خواند؛ imhypercube تصویر
فراطیفی می‌خواند؛ geohypercube تصویر فراطیفی با
اطلاعات جغرافیایی می‌خواند؛ multicube دادهٔ چندطیفی
می‌خواند؛ immulticube تصویر چندطیفی می‌خواند؛
geomulticube تصویر چندطیفی با اطلاعات جغرافیایی
می‌خواند؛ enviwrite دادهٔ فراطیفی را به قالب ENVI
می‌نویسد؛ enviinfo فرادادهٔ فایل سربرگ ENVI را
می‌خواند؛ assignData دادهٔ تازه به مکعب دادهٔ
فراطیفی می‌نشاند؛ cropData ناحیه‌های مورد علاقه را
می‌بُرد؛ selectBands آگاهنده‌ترین باندها را
برمی‌گزیند؛ removeBands باندهای طیفی را از مکعب داده
حذف می‌کند؛ resampleBands باندها را به تفکیک یکنواخت
بازنمونه‌برداری می‌کند؛ colorize تصویر رنگی دادهٔ
فراطیفی را برآورد می‌کند؛ apply تابع را بر هر بلوک
تصویر طیفی اعمال می‌کند؛ denoiseNGMeet تصویر
فراطیفی را با روش non-local meets global
نویززدایی می‌کند. بیش از این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۸۳.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ فایل فراطیفی یا چندطیفی خوانده نمی‌شود،
هیچ مکعب داده‌ای ساخته نمی‌شود، هیچ فایل ENVI نوشته
یا سربرگی خوانده نمی‌شود و هیچ داده‌ای نشانده یا
بریده و هیچ باندی گزیده یا حذف یا بازنمونه‌برداری و
هیچ تصویر رنگی برآورد و هیچ تابعی بر بلوک اعمال و
هیچ نویززدایی انجام نمی‌شود و HasHyperspectralAccess
صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۸۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه دادهٔ فراطیفی خوانده‌شدهٔ مستند و Connected صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: imhypercube میدان
HasReadHyperspectralImage صفرِ صادقانه و شمار واقعیِ
ورودی NumImhypercubeSets و نشاندن سازگاری را دارد؛
هیچ تصویر فراطیفی خوانده نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D3 نیمه‌بسته: geohypercube میدان
HasReadGeospatialHyperspectralImage صفرِ صادقانه و
شمار واقعیِ ورودی NumGeohypercubeSets و نشاندن
سازگاری را دارد؛ هیچ تصویر فراطیفی جغرافیایی خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: multicube میدان
HasReadMultispectralData صفرِ صادقانه و شمار واقعیِ
ورودی NumMulticubeSets و نشاندن سازگاری را دارد؛
هیچ دادهٔ چندطیفی خوانده نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D5 نیمه‌بسته: immulticube میدان
HasReadMultispectralImage صفرِ صادقانه و شمار واقعیِ
ورودی NumImmulticubeSets و نشاندن سازگاری را دارد؛
هیچ تصویر چندطیفی خوانده نمی‌شود و Launched صفر ماند
و سنجاق ماند.
D6 نیمه‌بسته: geomulticube میدان
HasReadGeospatialMultispectralImage صفرِ صادقانه و
شمار واقعیِ ورودی NumGeomulticubeSets و نشاندن
سازگاری را دارد؛ هیچ تصویر چندطیفی جغرافیایی خوانده
نمی‌شود و آرگومان مستند مسیر فایل گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: enviwrite میدان HasWrittenEnviFile
صفرِ صادقانه و شمار واقعیِ ورودی NumEnviwriteSets و
نشاندن سازگاری را دارد؛ هیچ فایل ENVI نوشته نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: enviinfo میدان HasReadEnviHeader
صفرِ صادقانه و شمار واقعیِ ورودی NumEnviinfoSets و
نشاندن سازگاری را دارد و هشت نام مستند تازهٔ خانواده
ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ چهل‌وپنج
نام سادهٔ مستند غایب دیگر صادقانه مانده‌اند و سه نام
از پیش حاضر بازسازی نشدند و هیچ کتابخانهٔ
تصویربرداری فراطیفی واقعی در کار نیست و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ هیچ نشاندن داده و برش و گزینش و حذف و
بازنمونه‌برداری باند و برآورد رنگ و اعمال بلوکی و
نویززدایی انجام نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasHyperspectralAccess و HasReadHyperspectralData و
NumHypercubeSets و HasReadHyperspectralImage و
NumImhypercubeSets و
HasReadGeospatialHyperspectralImage و
NumGeohypercubeSets و HasReadMultispectralData و
NumMulticubeSets و HasReadMultispectralImage و
NumImmulticubeSets و
HasReadGeospatialMultispectralImage و
NumGeomulticubeSets و HasWrittenEnviFile و
NumEnviwriteSets و HasReadEnviHeader و
NumEnviinfoSets و TargetNameLength و
NumAssignDataSets و HasAssignedData و
AssignDataSetsSet و NumCropDataSets و HasCroppedData
و CropDataSetsSet و NumSelectBandsSets و
HasSelectedBands و SelectBandsSetsSet و
NumRemoveBandsSets و HasRemovedBands و
RemoveBandsSetsSet و NumResampleBandsSets و
HasResampledBands و ResampleBandsSetsSet و
NumColorizeSets و HasColorized و ColorizeSetsSet و
NumApplySets و HasAppliedFunction و ApplySetsSet و
NumDenoiseNGMeetSets و HasDenoisedNGMeet و
DenoiseNGMeetSetsSet و TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "HyperspectralImaging"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Hyperspectral Imaging Library "
                 "engine is available; no "
                 "hyperspectral or multispectral "
                 "file was read, no data cube was "
                 "built, no ENVI file was written "
                 "or header read, and no data was "
                 "assigned or cropped, no band "
                 "selected, removed or resampled, "
                 "no color image estimated, no "
                 "function applied to a block and "
                 "no denoising performed")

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
        "hypercube": "hypercube",
        "imhypercube": "imhypercube",
        "geohypercube": "geohypercube",
        "multicube": "multicube",
        "immulticube": "immulticube",
        "geomulticube": "geomulticube",
        "enviwrite": "enviwrite",
        "enviinfo": "enviinfo",
    }
    MODE = {
        "hypercube": "Hypercube",
        "imhypercube": "Imhypercube",
        "geohypercube": "Geohypercube",
        "multicube": "Multicube",
        "immulticube": "Immulticube",
        "geomulticube": "Geomulticube",
        "enviwrite": "Enviwrite",
        "enviinfo": "Enviinfo",
    }
    ENGINE = {nm: "HyperspectralImaging" for nm in KIND}
    SPECIFIC = {
        "hypercube": (
            "HasReadHyperspectralData",
            "NumHypercubeSets"),
        "imhypercube": (
            "HasReadHyperspectralImage",
            "NumImhypercubeSets"),
        "geohypercube": (
            "HasReadGeospatialHyperspectralImage",
            "NumGeohypercubeSets"),
        "multicube": (
            "HasReadMultispectralData",
            "NumMulticubeSets"),
        "immulticube": (
            "HasReadMultispectralImage",
            "NumImmulticubeSets"),
        "geomulticube": (
            "HasReadGeospatialMultispectralImage",
            "NumGeomulticubeSets"),
        "enviwrite": (
            "HasWrittenEnviFile",
            "NumEnviwriteSets"),
        "enviinfo": (
            "HasReadEnviHeader",
            "NumEnviinfoSets"),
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
                "HasHyperspectralAccess": sc(0),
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
            "Engine": "HyperspectralImaging",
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
            "HasHyperspectralAccess": sc(0),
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

    assignData = _prop(
        "assignData", 9,
        "NumAssignDataSets",
        "HasAssignedData",
        "AssignDataSetsSet")
    cropData = _prop(
        "cropData", 10,
        "NumCropDataSets",
        "HasCroppedData",
        "CropDataSetsSet")
    selectBands = _prop(
        "selectBands", 11,
        "NumSelectBandsSets",
        "HasSelectedBands",
        "SelectBandsSetsSet")
    removeBands = _prop(
        "removeBands", 12,
        "NumRemoveBandsSets",
        "HasRemovedBands",
        "RemoveBandsSetsSet")
    resampleBands = _prop(
        "resampleBands", 13,
        "NumResampleBandsSets",
        "HasResampledBands",
        "ResampleBandsSetsSet")
    colorize = _prop(
        "colorize", 14,
        "NumColorizeSets",
        "HasColorized",
        "ColorizeSetsSet")
    apply = _prop(
        "apply", 15,
        "NumApplySets",
        "HasAppliedFunction",
        "ApplySetsSet")
    denoiseNGMeet = _prop(
        "denoiseNGMeet", 16,
        "NumDenoiseNGMeetSets",
        "HasDenoisedNGMeet",
        "DenoiseNGMeetSetsSet")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "assignData": (
            assignData,
            "assignData\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ داده‌ای به مکعب نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=assignData('tgt986a',2);"
            " s=h.NumAssignDataSets;", (2, 1)),
        "cropData": (
            cropData,
            "cropData\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ناحیه‌ای بریده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=cropData('tgt986bb',2);"
            " s=h.NumCropDataSets;", (2, 1)),
        "selectBands": (
            selectBands,
            "selectBands\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ باندی گزیده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=selectBands('tgt986ccc',2);"
            " s=h.NumSelectBandsSets;", (2, 1)),
        "removeBands": (
            removeBands,
            "removeBands\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ باندی حذف نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=removeBands('tgt986dddd',2);"
            " s=h.NumRemoveBandsSets;", (2, 1)),
        "resampleBands": (
            resampleBands,
            "resampleBands\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ باندی بازنمونه‌برداری نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=resampleBands('tgt986eeeee',2);"
            " s=h.NumResampleBandsSets;", (2, 1)),
        "colorize": (
            colorize,
            "colorize\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تصویر رنگی برآورد نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=colorize('tgt986ffffff',2);"
            " s=h.NumColorizeSets;", (2, 1)),
        "apply": (
            apply,
            "apply\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تابعی بر بلوک اعمال نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=apply('tgt986ggggggg',2);"
            " s=h.NumApplySets;", (2, 1)),
        "denoiseNGMeet": (
            denoiseNGMeet,
            "denoiseNGMeet\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نویززدایی انجام نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=denoiseNGMeet('tgt986hhhhhhhh',2);"
            " s=h.NumDenoiseNGMeetSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
