# -*- coding: utf-8 -*-
"""گام ۹۱۴ — سازگاری SoC Blockset (لاین ۱):
نقص‌های D1 تا D8 گام ۹۱۱ (fuzz911-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz911؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۱۱ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۱۱ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks: هفت نام ماندهٔ
گام ۹۱۱ (socWriteSDCardImage و socHardwareUsage و
socTaskTimes و socHardwareBoard و socIPCore و
socModelCreator و soc_blockset_profile) به‌علاوهٔ
socMemoryProfiler، نام مستند رسمی دیگر SoC Blockset
(بازیابی و نمایش دادهٔ کارایی حافظه)؛ غیبت هر هشت
نام پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۸۵۲
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است. نام‌های مستند
دیگر socAXIManager و socFileReader و xilinxsoclib و
socAXIMaster و zynqlib و xilinxsoc صادقانه غایب
ماندند و ساخته نشدند. قرارداد هر نام از مستندات
رسمی MathWorks خوانده شد (فهرست توابع SoC Blockset
و صفحه‌های Processor Software و SoC Model Creator و
socWriteSDCardImage و socHardwareUsage؛ نشانی‌ها در
notes/compat/compat914-fa.md): socWriteSDCardImage
فایل‌های تصویر کارت SD ویژهٔ برد را در محل کارت SD
میزبان می‌نویسد؛ socHardwareUsage آمار استفاده از
هستهٔ پردازنده را از اجرای ضبط‌شدهٔ Simulation Data
Inspector تولید می‌کند؛ socTaskTimes هیستوگرام مدت
وظیفه‌ها را از اجرای ضبط‌شده رسم می‌کند؛
socHardwareBoard اتصال به برد سخت‌افزاری SoC است؛
socIPCore شیئی نمایندهٔ هستهٔ IP در حال اجرا روی
برد FPGA می‌سازد؛ socModelCreator ابزار ساخت مدل
SoC بر پایهٔ طرح مرجع برگزیده است؛
soc_blockset_profile پروفایل سامانه‌های SoC
Blockset است؛ socMemoryProfiler دادهٔ کارایی حافظه
را بازیابی و نمایش می‌دهد. بیش از این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۱۱.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ مدلی تحلیل یا ساخته یا روی بردی اجرا
نمی‌شود، هیچ گزارش یا طرح مرجعی صادر نمی‌شود، هیچ
تصویر کارت SD نوشته نمی‌شود، هیچ آماری تولید یا
هیستوگرامی رسم نمی‌شود، هیچ اتصال بردی یا شیء هستهٔ
IP یا پروفایلی ساخته نمی‌شود و HasSoCAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۱۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل یا گزارش مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: socModelAnalyzer و socFunctionAnalyzer
میدان HasModelOperationEstimate و
HasFunctionOperationEstimate صفرِ صادقانه و شمار
واقعیِ ورودی NumModelOperationEstimates و
NumFunctionOperationEstimates و نشاندن سازگاری را
دارند؛ شمار عملیاتی برآورد نمی‌شود و Launched صفر
ماند و سنجاق ماند. D3 نیمه‌بسته:
socAlgorithmAnalyzerReport میدان
HasOpenedAlgorithmReport صفرِ صادقانه و شمار واقعیِ
ورودی NumOpenedAlgorithmReports و نشاندن سازگاری را
دارد؛ گزارشی باز نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D4 نیمه‌بسته: socExportReferenceDesign میدان
HasExportedReferenceDesign صفرِ صادقانه و شمار
واقعیِ ورودی NumExportedReferenceDesigns و نشاندن
سازگاری را دارد؛ طرح مرجعی صادر نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: socTaskSchedulability میدان
HasTaskSchedulabilityResult صفرِ صادقانه و شمار
واقعیِ ورودی NumTaskSchedulabilityResults و نشاندن
سازگاری را دارد؛ زمان‌بندی‌پذیری‌ای سنجیده نمی‌شود
و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: socCreateModel میدان
HasCreatedSkeletonModel صفرِ صادقانه و شمار واقعیِ
ورودی NumCreatedSkeletonModels و نشاندن سازگاری را
دارد؛ مدل اسکلتی ساخته نمی‌شود و Launched صفر ماند
و سنجاق ماند.
D7 نیمه‌بسته: socModelBuilder و socSDCardImage
میدان HasBuiltBoardModel و HasSDCardImagePath صفرِ
صادقانه و شمار واقعیِ ورودی NumBuiltBoardModels و
NumSDCardImagePaths و نشاندن سازگاری را دارند و هر
۸ نام میدان NumNameValuePairs صفرِ صادقانه دارند؛
چیزی روی برد ساخته یا اجرا نمی‌شود و مسیر تصویر
کارت SD داده نمی‌شود و آرگومان مدل و تابع و برد
مستند گرفته نمی‌شود و Launched صفر ماند و سنجاق
ماند.
D8 نیمه‌بسته: هشت نام مستند (هفت ماندهٔ گام ۹۱۱ و
socMemoryProfiler) ساخته شد و نشاننده‌های تازه
واقعاً در رجیستری سازگاری می‌نشینند و روی داده حساب
می‌شوند؛ شش نام مستند socAXIManager و socFileReader
و xilinxsoclib و socAXIMaster و zynqlib و xilinxsoc
صادقانه غایب ماندند و هیچ مدل SoC شبیه‌سازی نمی‌شود
و Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ تصویر کارت SD نوشته نمی‌شود و آمار
استفاده تولید نمی‌شود و هیستوگرام رسم نمی‌شود و
اتصال برد گشوده نمی‌شود و شیء هستهٔ IP ساخته
نمی‌شود و مدل SoC ساخته نمی‌شود و پروفایل بارگذاری
نمی‌شود و دادهٔ کارایی حافظه بازیابی نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای
ورودی، و میدان‌های شبیه‌سازی Message و Kind و Mode
و Engine و HasCompatSoC و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasSoCAccess و
HasModelOperationEstimate و
NumModelOperationEstimates و
HasFunctionOperationEstimate و
NumFunctionOperationEstimates و
HasOpenedAlgorithmReport و NumOpenedAlgorithmReports
و HasExportedReferenceDesign و
NumExportedReferenceDesigns و
HasTaskSchedulabilityResult و
NumTaskSchedulabilityResults و
HasCreatedSkeletonModel و NumCreatedSkeletonModels و
HasBuiltBoardModel و NumBuiltBoardModels و
HasSDCardImagePath و NumSDCardImagePaths و
TargetNameLength و NumWrittenSDCardImages و
HasWrittenSDCardImage و SDCardImagesWritten و
NumHardwareUsageReports و HasHardwareUsageReport و
HardwareUsageReportsGenerated و
NumTaskTimeHistograms و HasTaskTimeHistogram و
TaskTimeHistogramsPlotted و
NumHardwareBoardConnections و
HasHardwareBoardConnection و
HardwareBoardConnectionsOpened و NumIPCoreObjects و
HasIPCoreObject و IPCoreObjectsCreated و
NumCreatedSoCModels و HasCreatedSoCModel و
SoCModelsCreated و NumSoCBlocksetProfiles و
HasSoCBlocksetProfile و SoCBlocksetProfilesLoaded و
NumMemoryProfiles و HasMemoryProfile و
MemoryProfilesRetrieved و TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "SoC Blockset"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no SoC Blockset engine "
                 "is available; no model was "
                 "analyzed, created, or executed "
                 "on a board, no report or "
                 "reference design was exported, "
                 "and no SD card image was written")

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
        "socModelAnalyzer": "socModelAnalyzer",
        "socFunctionAnalyzer": "socFunctionAnalyzer",
        "socAlgorithmAnalyzerReport":
            "socAlgorithmAnalyzerReport",
        "socExportReferenceDesign":
            "socExportReferenceDesign",
        "socTaskSchedulability":
            "socTaskSchedulability",
        "socCreateModel": "socCreateModel",
        "socModelBuilder": "socModelBuilder",
        "socSDCardImage": "socSDCardImage",
    }
    MODE = {
        "socModelAnalyzer": "Analyze",
        "socFunctionAnalyzer": "Analyze",
        "socAlgorithmAnalyzerReport": "Report",
        "socExportReferenceDesign": "Export",
        "socTaskSchedulability": "Schedule",
        "socCreateModel": "Create",
        "socModelBuilder": "Build",
        "socSDCardImage": "Image",
    }
    ENGINE = {nm: "SoCBlockset" for nm in KIND}
    SPECIFIC = {
        "socModelAnalyzer": (
            "HasModelOperationEstimate",
            "NumModelOperationEstimates"),
        "socFunctionAnalyzer": (
            "HasFunctionOperationEstimate",
            "NumFunctionOperationEstimates"),
        "socAlgorithmAnalyzerReport": (
            "HasOpenedAlgorithmReport",
            "NumOpenedAlgorithmReports"),
        "socExportReferenceDesign": (
            "HasExportedReferenceDesign",
            "NumExportedReferenceDesigns"),
        "socTaskSchedulability": (
            "HasTaskSchedulabilityResult",
            "NumTaskSchedulabilityResults"),
        "socCreateModel": (
            "HasCreatedSkeletonModel",
            "NumCreatedSkeletonModels"),
        "socModelBuilder": (
            "HasBuiltBoardModel",
            "NumBuiltBoardModels"),
        "socSDCardImage": (
            "HasSDCardImagePath",
            "NumSDCardImagePaths"),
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
                "HasCompatSoC": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasSoCAccess": sc(0),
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
            "Engine": "SoCBlockset",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatSoC": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasSoCAccess": sc(0),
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

    socWriteSDCardImage = _prop(
        "socWriteSDCardImage", 9,
        "NumWrittenSDCardImages",
        "HasWrittenSDCardImage", "SDCardImagesWritten")
    socHardwareUsage = _prop(
        "socHardwareUsage", 10,
        "NumHardwareUsageReports",
        "HasHardwareUsageReport",
        "HardwareUsageReportsGenerated")
    socTaskTimes = _prop(
        "socTaskTimes", 11,
        "NumTaskTimeHistograms",
        "HasTaskTimeHistogram",
        "TaskTimeHistogramsPlotted")
    socHardwareBoard = _prop(
        "socHardwareBoard", 12,
        "NumHardwareBoardConnections",
        "HasHardwareBoardConnection",
        "HardwareBoardConnectionsOpened")
    socIPCore = _prop(
        "socIPCore", 13,
        "NumIPCoreObjects", "HasIPCoreObject",
        "IPCoreObjectsCreated")
    socModelCreator = _prop(
        "socModelCreator", 14,
        "NumCreatedSoCModels", "HasCreatedSoCModel",
        "SoCModelsCreated")
    soc_blockset_profile = _prop(
        "soc_blockset_profile", 15,
        "NumSoCBlocksetProfiles",
        "HasSoCBlocksetProfile",
        "SoCBlocksetProfilesLoaded")
    socMemoryProfiler = _prop(
        "socMemoryProfiler", 16,
        "NumMemoryProfiles", "HasMemoryProfile",
        "MemoryProfilesRetrieved")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "socWriteSDCardImage": (
            socWriteSDCardImage,
            "socWriteSDCardImage\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تصویر کارت SD نوشته نمی‌شود و Connected صفر است.\n"
            "مثال: h=socWriteSDCardImage('tgt914a',2);"
            " s=h.NumWrittenSDCardImages;", (2, 1)),
        "socHardwareUsage": (
            socHardwareUsage,
            "socHardwareUsage\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ آمار استفاده از هسته تولید نمی‌شود و Connected صفر است.\n"
            "مثال: h=socHardwareUsage('tgt914bb',2);"
            " s=h.NumHardwareUsageReports;", (2, 1)),
        "socTaskTimes": (
            socTaskTimes,
            "socTaskTimes\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ هیستوگرام مدت وظیفه رسم نمی‌شود و Connected صفر است.\n"
            "مثال: h=socTaskTimes('tgt914ccc',2);"
            " s=h.NumTaskTimeHistograms;", (2, 1)),
        "socHardwareBoard": (
            socHardwareBoard,
            "socHardwareBoard\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اتصال برد سخت‌افزاری گشوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=socHardwareBoard('tgt914dddd',2);"
            " s=h.NumHardwareBoardConnections;", (2, 1)),
        "socIPCore": (
            socIPCore,
            "socIPCore\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شیء هستهٔ IP ساخته نمی‌شود و Connected صفر است.\n"
            "مثال: h=socIPCore('tgt914eeeee',2);"
            " s=h.NumIPCoreObjects;", (2, 1)),
        "socModelCreator": (
            socModelCreator,
            "socModelCreator\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مدل SoC ساخته نمی‌شود و Connected صفر است.\n"
            "مثال: h=socModelCreator('tgt914ffffff',2);"
            " s=h.NumCreatedSoCModels;", (2, 1)),
        "soc_blockset_profile": (
            soc_blockset_profile,
            "soc_blockset_profile\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پروفایل SoC Blockset بارگذاری نمی‌شود و Connected صفر است.\n"
            "مثال: h=soc_blockset_profile('tgt914ggggggg',2);"
            " s=h.NumSoCBlocksetProfiles;", (2, 1)),
        "socMemoryProfiler": (
            socMemoryProfiler,
            "socMemoryProfiler\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ دادهٔ کارایی حافظه بازیابی نمی‌شود و Connected صفر است.\n"
            "مثال: h=socMemoryProfiler('tgt914hhhhhhhh',2);"
            " s=h.NumMemoryProfiles;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
