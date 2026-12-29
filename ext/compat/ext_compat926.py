# -*- coding: utf-8 -*-
"""گام ۹۲۶ — سازگاری Simscape (لاین ۱):
نقص‌های D1 تا D8 گام ۹۲۳ (fuzz923-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz923؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۲۳ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۲۳ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از مانده‌های گام ۹۲۳:
ssc_build و ssc_mirror و ssc_protect و sl_postprocess
و ssc_clean و ssc_update و subsystem2ssc و ssc_new؛
غیبت هر هشت نام پیش از ساخت در برابر mr.BUILTINS با
جمع کل ۶۹۰۰ راستی‌آزمایی شد و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است. پنج نام
مستند دیگر ماندهٔ گام ۹۲۳ (pm_adddimension و
pm_addunit و pm_getdimensions و pm_getunits و value)
صادقانه غایب ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(صفحهٔ استقرار فایل Simscape و صفحهٔ ابزارهای
مدل‌سازی؛ نشانی‌ها در notes/compat/compat926-fa.md):
ssc_build از مجموعهٔ فایل‌های Simscape کتابخانهٔ
سفارشی می‌سازد؛ ssc_mirror آینهٔ محافظت‌شدهٔ
کتابخانهٔ فایل‌های Simscape می‌سازد؛ ssc_protect از
فایل‌های منبع فایل محافظت‌شده تولید می‌کند؛
sl_postprocess هنگام ساخت کتابخانهٔ بلوک سفارشی
سفارشی‌سازی پس‌پردازشی انجام می‌دهد؛ ssc_clean همهٔ
فایل‌های مشتق فرایند ساخت کتابخانه را پاک می‌کند؛
ssc_update فایل‌های مؤلفهٔ Simscape را برای نحو تازه
به‌روز می‌کند؛ subsystem2ssc زیرسامانهٔ دارای
بلوک‌های Simscape را به فایل یا فایل‌های Simscape
هم‌ارز تبدیل می‌کند؛ ssc_new مدل Simscape تازه‌ای با
بلوک‌های لازم و پرکاربرد می‌سازد. بیش از این ادعایی
نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۲۳.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ مدل یا فایلی ساخته نمی‌شود، هیچ
کتابخانه‌ای ساخته یا آینه یا محافظت یا پاک نمی‌شود،
هیچ کاوشگر نتایجی باز نمی‌شود و هیچ اطلاعات گذر از
صفری چاپ نمی‌شود و HasSimscapeEngineAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۲۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل یا فایل مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: sscnew و sscnewfile میدان
HasCreatedModel و HasCreatedFile صفرِ صادقانه و شمار
واقعیِ ورودی NumCreatedModels و NumCreatedFiles و
نشاندن سازگاری را دارند؛ مدل یا فایل Simscape ساخته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: sscbuild و sscmirror و sscprotect
میدان HasBuiltLibrary و HasCreatedMirror و
HasProtectedFiles صفرِ صادقانه و شمار واقعیِ ورودی
NumBuiltLibraries و NumCreatedMirrors و
NumProtectedFileSets و نشاندن سازگاری را دارند؛
کتابخانه‌ای ساخته یا آینه یا محافظت نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: sscclean میدان
HasCleanedDerivedFiles صفرِ صادقانه و شمار واقعیِ
ورودی NumCleanedDerivedFileSets و نشاندن سازگاری را
دارد؛ فایل مشتقی پاک نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: sscexplore میدان HasOpenedExplorer
صفرِ صادقانه و شمار واقعیِ ورودی NumOpenedExplorers
و نشاندن سازگاری را دارد؛ کاوشگر نتایجی باز نمی‌شود
و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: sscprintzcs میدان
HasPrintedZeroCrossings صفرِ صادقانه و شمار واقعیِ
ورودی NumPrintedZeroCrossingSets و نشاندن سازگاری را
دارد؛ اطلاعات گذر از صفری چاپ نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه دارند و شمارهای واقعیِ ورودی و نشاندن
سازگاری را دارند؛ آرگومان نام مدل و فایل و فضای نام
و گرهٔ ثبت دادهٔ مستند گرفته نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ماندهٔ گام ۹۲۳ ساخته شد
و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ پنج نام مستند
دیگر صادقانه غایب ماندند و هیچ موتور Simscape واقعی
برقرار نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ کتابخانه‌ای ساخته یا آینه یا محافظت یا پاک
نمی‌شود و سفارشی‌سازی پس‌پردازشی انجام نمی‌شود و
فایل مؤلفه‌ای به‌روز نمی‌شود و زیرسامانه‌ای تبدیل
نمی‌شود و مدل تازه‌ای ساخته نمی‌شود)، تفسیر Dim1 در
هر هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatSimscape و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasSimscapeEngineAccess و HasCreatedModel و
NumCreatedModels و HasCreatedFile و NumCreatedFiles و
HasBuiltLibrary و NumBuiltLibraries و
HasCreatedMirror و NumCreatedMirrors و
HasProtectedFiles و NumProtectedFileSets و
HasCleanedDerivedFiles و NumCleanedDerivedFileSets و
HasOpenedExplorer و NumOpenedExplorers و
HasPrintedZeroCrossings و NumPrintedZeroCrossingSets
و TargetNameLength و NumBuiltCustomLibraries و
HasBuiltCustomLibrary و CustomLibrariesBuilt و
NumCreatedProtectedMirrors و
HasCreatedProtectedMirror و ProtectedMirrorsCreated و
NumGeneratedProtectedFiles و
HasGeneratedProtectedFile و ProtectedFilesGenerated و
NumPostprocessedLibraries و HasPostprocessedLibrary و
LibrariesPostprocessed و
NumCleanedLibraryDerivedFiles و
HasCleanedLibraryDerivedFile و
LibraryDerivedFilesCleaned و NumUpdatedComponentFiles
و HasUpdatedComponentFile و ComponentFilesUpdated و
NumConvertedSubsystems و HasConvertedSubsystem و
SubsystemsConverted و NumCreatedNewModels و
HasCreatedNewModel و NewModelsCreated و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Simscape"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Simscape engine "
                 "is available; no model or file was "
                 "created, no library was built, "
                 "mirrored, protected or cleaned, "
                 "no results explorer was opened, "
                 "and no zero-crossing information "
                 "was printed")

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
        "sscnew": "sscnew",
        "sscnewfile": "sscnewfile",
        "sscbuild": "sscbuild",
        "sscmirror": "sscmirror",
        "sscprotect": "sscprotect",
        "sscclean": "sscclean",
        "sscexplore": "sscexplore",
        "sscprintzcs": "sscprintzcs",
    }
    MODE = {
        "sscnew": "NewModel",
        "sscnewfile": "NewFile",
        "sscbuild": "Build",
        "sscmirror": "Mirror",
        "sscprotect": "Protect",
        "sscclean": "Clean",
        "sscexplore": "Explore",
        "sscprintzcs": "PrintZCS",
    }
    ENGINE = {nm: "Simscape" for nm in KIND}
    SPECIFIC = {
        "sscnew": (
            "HasCreatedModel",
            "NumCreatedModels"),
        "sscnewfile": (
            "HasCreatedFile",
            "NumCreatedFiles"),
        "sscbuild": (
            "HasBuiltLibrary",
            "NumBuiltLibraries"),
        "sscmirror": (
            "HasCreatedMirror",
            "NumCreatedMirrors"),
        "sscprotect": (
            "HasProtectedFiles",
            "NumProtectedFileSets"),
        "sscclean": (
            "HasCleanedDerivedFiles",
            "NumCleanedDerivedFileSets"),
        "sscexplore": (
            "HasOpenedExplorer",
            "NumOpenedExplorers"),
        "sscprintzcs": (
            "HasPrintedZeroCrossings",
            "NumPrintedZeroCrossingSets"),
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
                "HasCompatSimscape": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasSimscapeEngineAccess": sc(0),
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
            "Engine": "Simscape",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatSimscape": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasSimscapeEngineAccess": sc(0),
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

    ssc_build = _prop(
        "ssc_build", 9,
        "NumBuiltCustomLibraries",
        "HasBuiltCustomLibrary", "CustomLibrariesBuilt")
    ssc_mirror = _prop(
        "ssc_mirror", 10,
        "NumCreatedProtectedMirrors",
        "HasCreatedProtectedMirror",
        "ProtectedMirrorsCreated")
    ssc_protect = _prop(
        "ssc_protect", 11,
        "NumGeneratedProtectedFiles",
        "HasGeneratedProtectedFile",
        "ProtectedFilesGenerated")
    sl_postprocess = _prop(
        "sl_postprocess", 12,
        "NumPostprocessedLibraries",
        "HasPostprocessedLibrary",
        "LibrariesPostprocessed")
    ssc_clean = _prop(
        "ssc_clean", 13,
        "NumCleanedLibraryDerivedFiles", "HasCleanedLibraryDerivedFile",
        "LibraryDerivedFilesCleaned")
    ssc_update = _prop(
        "ssc_update", 14,
        "NumUpdatedComponentFiles",
        "HasUpdatedComponentFile",
        "ComponentFilesUpdated")
    subsystem2ssc = _prop(
        "subsystem2ssc", 15,
        "NumConvertedSubsystems",
        "HasConvertedSubsystem",
        "SubsystemsConverted")
    ssc_new = _prop(
        "ssc_new", 16,
        "NumCreatedNewModels",
        "HasCreatedNewModel",
        "NewModelsCreated")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "ssc_build": (
            ssc_build,
            "ssc_build\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ کتابخانهٔ سفارشی ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ssc_build('tgt926a',2);"
            " s=h.NumBuiltCustomLibraries;", (2, 1)),
        "ssc_mirror": (
            ssc_mirror,
            "ssc_mirror\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ آینهٔ محافظت‌شده‌ای ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ssc_mirror('tgt926bb',2);"
            " s=h.NumCreatedProtectedMirrors;", (2, 1)),
        "ssc_protect": (
            ssc_protect,
            "ssc_protect\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فایل محافظت‌شده‌ای تولید نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ssc_protect('tgt926ccc',2);"
            " s=h.NumGeneratedProtectedFiles;", (2, 1)),
        "sl_postprocess": (
            sl_postprocess,
            "sl_postprocess\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ سفارشی‌سازی پس‌پردازشی انجام نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=sl_postprocess('tgt926dddd',2);"
            " s=h.NumPostprocessedLibraries;", (2, 1)),
        "ssc_clean": (
            ssc_clean,
            "ssc_clean\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فایل مشتقی پاک نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ssc_clean('tgt926eeeee',2);"
            " s=h.NumCleanedLibraryDerivedFiles;", (2, 1)),
        "ssc_update": (
            ssc_update,
            "ssc_update\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فایل مؤلفه‌ای به‌روز نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ssc_update('tgt926ffffff',2);"
            " s=h.NumUpdatedComponentFiles;", (2, 1)),
        "subsystem2ssc": (
            subsystem2ssc,
            "subsystem2ssc\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ زیرسامانه‌ای به فایل Simscape تبدیل نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=subsystem2ssc('tgt926ggggggg',2);"
            " s=h.NumConvertedSubsystems;", (2, 1)),
        "ssc_new": (
            ssc_new,
            "ssc_new\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مدل Simscape تازه‌ای ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ssc_new('tgt926hhhhhhhh',2);"
            " s=h.NumCreatedNewModels;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
