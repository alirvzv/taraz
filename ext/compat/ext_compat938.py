# -*- coding: utf-8 -*-
"""گام ۹۳۸ — سازگاری GPU Coder (لاین ۱):
نقص‌های D1 تا D8 گام ۹۳۵ (fuzz935-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz935؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۳۵ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۳۵ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از خانوادهٔ GPU
Coder: gpuPerformanceAnalyzer و gpuprofile و
freeUnusedMemory (سه ماندهٔ گام ۹۳۵) و gpucoderSetup
و checkGpuInstall و gpuConfig و DeepLearningConfig و
loadDeepLearningNetwork (پنج نام مستند دیگر همان
خانواده؛ سه نام آخر و checkGpuInstall در مستندات رسمی
به صورت coder.checkGpuInstall و coder.gpuConfig و
coder.DeepLearningConfig و
coder.loadDeepLearningNetwork آمده‌اند و این‌جا نام
برگ آن‌ها ساخته شد، چنان‌که در گام‌های پیشین روش
مستند شیء ساخته می‌شد)؛ غیبت هر هشت نام پیش از ساخت
در برابر mr.BUILTINS با جمع کل ۶۹۵۶ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است. دو نام مستند دیگر همان خانواده
(gpuEnvConfig از coder.gpuEnvConfig و CuDNNConfig از
coder.CuDNNConfig) صادقانه غایب ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی‌ها در notes/compat/compat938-fa.md):
gpuPerformanceAnalyzer کد GPU ساخته‌شده را برای تابع
ورودی می‌سازد و کارایی‌اش را با پروفایل اجرا تحلیل
می‌کند؛ gpuprofile پروفایلر GPU را برای توابع MEX
ساخته‌شده روشن و خاموش و گزارشش را باز می‌کند؛
freeUnusedMemory حافظهٔ رزروشدهٔ مدیر حافظهٔ مشترک
GPU را آزاد می‌کند؛ gpucoderSetup برنامهٔ بررسی و
تنظیم محیط ساخت کد GPU را باز می‌کند؛
coder.checkGpuInstall محیط ساخت کد GPU را راستی‌آزمایی
می‌کند؛ coder.gpuConfig پیکربندی ساخت کد GPU
می‌سازد؛ coder.DeepLearningConfig پیکربندی ساخت کد
یادگیری عمیق می‌سازد؛ و coder.loadDeepLearningNetwork
مدل شبکهٔ یادگیری عمیق را بار می‌کند. بیش از این
ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۳۵.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ کد C یا C++ یا CUDA ساخته نمی‌شود، هیچ
برنامه‌ای باز نمی‌شود، هیچ حافظهٔ GPU پرسیده یا
پروفایل یا آزاد نمی‌شود، هیچ شیء نیم‌دقت یا کرنل یا
شبکه یا پیکربندی‌ای ساخته یا بار یا تحلیل نمی‌شود و
HasGpuCoderEngineAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۳۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه کد یا برنامه یا شیء مستند و Launched صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: codegen میدان HasGeneratedCode صفرِ
صادقانه و شمار واقعیِ ورودی NumGeneratedCodeSets و
نشاندن سازگاری را دارد؛ کد C یا C++ از کد متلب ساخته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: gpucoder و cudaMemoryManager میدان
HasOpenedGpuCoderApp و HasQueriedGpuMemory صفرِ
صادقانه و شمار واقعیِ ورودی NumOpenedGpuCoderAppSets
و NumQueriedGpuMemorySets و نشاندن سازگاری را دارند؛
برنامه‌ای باز و مصرف حافظهٔ GPU پرسیده نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: half میدان HasBuiltHalfObjects صفرِ
صادقانه و شمار واقعیِ ورودی NumBuiltHalfObjectSets و
نشاندن سازگاری را دارد؛ شیء عددی نیم‌دقت ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: selectdata میدان
HasSelectedDataSlices صفرِ صادقانه و شمار واقعیِ
ورودی NumSelectedDataSliceSets و نشاندن سازگاری را
دارد؛ برش آرایه‌ای گزیده و کد CUDA ساخته نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: stencilfun میدان
HasGeneratedStencilCode صفرِ صادقانه و شمار واقعیِ
ورودی NumGeneratedStencilCodeSets و نشاندن سازگاری را
دارد؛ کد CUDA برای توابع استنسیل ساخته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: analyzeNetworkForCodegen و cnncodegen
میدان HasAnalyzedNetworks و HasGeneratedCnnCode صفرِ
صادقانه و شمار واقعیِ ورودی NumAnalyzedNetworkSets و
NumGeneratedCnnCodeSets و نشاندن سازگاری را دارند؛
شبکهٔ یادگیری عمیقی تحلیل و برای آن کد ساخته نمی‌شود
و آرگومان کد و شبکه و آرایهٔ مستند گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۳۵ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ دو نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور GPU Coder
یا CUDA واقعی برقرار نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ کارایی تحلیل و پروفایل گرفته نمی‌شود،
حافظه‌ای آزاد نمی‌شود، برنامهٔ تنظیم باز نمی‌شود،
محیطی بررسی نمی‌شود و پیکربندی یا شبکه‌ای ساخته یا
بار نمی‌شود)، ساختن نام برگ چهار نام نقطه‌دار
coder.* به‌جای نام کامل نقطه‌دار، تفسیر Dim1 در هر
هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatGpuCoder و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasGpuCoderEngineAccess و HasGeneratedCode و
NumGeneratedCodeSets و HasOpenedGpuCoderApp و
NumOpenedGpuCoderAppSets و HasQueriedGpuMemory و
NumQueriedGpuMemorySets و HasBuiltHalfObjects و
NumBuiltHalfObjectSets و HasSelectedDataSlices و
NumSelectedDataSliceSets و HasGeneratedStencilCode و
NumGeneratedStencilCodeSets و HasAnalyzedNetworks و
NumAnalyzedNetworkSets و HasGeneratedCnnCode و
NumGeneratedCnnCodeSets و TargetNameLength و
NumAnalyzedPerformanceSets و HasAnalyzedPerformance و
PerformanceSetsAnalyzed و NumProfiledGpuSets و
HasProfiledGpu و GpuSetsProfiled و NumFreedMemorySets
و HasFreedUnusedMemory و MemorySetsFreed و
NumSetupAppSets و HasOpenedSetupApp و
SetupAppSetsOpened و NumCheckedInstallSets و
HasCheckedGpuInstall و InstallSetsChecked و
NumCreatedGpuConfigs و HasCreatedGpuConfig و
GpuConfigsCreated و NumCreatedDeepLearningConfigs و
HasCreatedDeepLearningConfig و
DeepLearningConfigsCreated و NumLoadedNetworks و
HasLoadedDeepLearningNetwork و NetworksLoaded و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "GPU Coder"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no GPU Coder or CUDA engine "
                 "is available; no C, C++ or CUDA "
                 "code was generated, no app was "
                 "opened, no GPU memory was queried, "
                 "profiled or freed, and no "
                 "half-precision object, kernel, "
                 "network or configuration was "
                 "built, loaded or analyzed")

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
        "codegen": "codegen",
        "gpucoder": "gpucoder",
        "cudaMemoryManager": "cudaMemoryManager",
        "half": "half",
        "selectdata": "selectdata",
        "stencilfun": "stencilfun",
        "analyzeNetworkForCodegen": "analyzeNetworkForCodegen",
        "cnncodegen": "cnncodegen",
    }
    MODE = {
        "codegen": "Codegen",
        "gpucoder": "GpuCoderApp",
        "cudaMemoryManager": "CudaMemoryManager",
        "half": "Half",
        "selectdata": "SelectData",
        "stencilfun": "StencilFun",
        "analyzeNetworkForCodegen": "AnalyzeNetwork",
        "cnncodegen": "CnnCodegen",
    }
    ENGINE = {nm: "GPUCoder" for nm in KIND}
    SPECIFIC = {
        "codegen": (
            "HasGeneratedCode",
            "NumGeneratedCodeSets"),
        "gpucoder": (
            "HasOpenedGpuCoderApp",
            "NumOpenedGpuCoderAppSets"),
        "cudaMemoryManager": (
            "HasQueriedGpuMemory",
            "NumQueriedGpuMemorySets"),
        "half": (
            "HasBuiltHalfObjects",
            "NumBuiltHalfObjectSets"),
        "selectdata": (
            "HasSelectedDataSlices",
            "NumSelectedDataSliceSets"),
        "stencilfun": (
            "HasGeneratedStencilCode",
            "NumGeneratedStencilCodeSets"),
        "analyzeNetworkForCodegen": (
            "HasAnalyzedNetworks",
            "NumAnalyzedNetworkSets"),
        "cnncodegen": (
            "HasGeneratedCnnCode",
            "NumGeneratedCnnCodeSets"),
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
                "HasCompatGpuCoder": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasGpuCoderEngineAccess": sc(0),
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
            "Engine": "GPUCoder",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatGpuCoder": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasGpuCoderEngineAccess": sc(0),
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

    gpuPerformanceAnalyzer = _prop(
        "gpuPerformanceAnalyzer", 9,
        "NumAnalyzedPerformanceSets",
        "HasAnalyzedPerformance",
        "PerformanceSetsAnalyzed")
    gpuprofile = _prop(
        "gpuprofile", 10,
        "NumProfiledGpuSets",
        "HasProfiledGpu", "GpuSetsProfiled")
    freeUnusedMemory = _prop(
        "freeUnusedMemory", 11,
        "NumFreedMemorySets",
        "HasFreedUnusedMemory",
        "MemorySetsFreed")
    gpucoderSetup = _prop(
        "gpucoderSetup", 12,
        "NumSetupAppSets",
        "HasOpenedSetupApp", "SetupAppSetsOpened")
    checkGpuInstall = _prop(
        "checkGpuInstall", 13,
        "NumCheckedInstallSets",
        "HasCheckedGpuInstall",
        "InstallSetsChecked")
    gpuConfig = _prop(
        "gpuConfig", 14,
        "NumCreatedGpuConfigs",
        "HasCreatedGpuConfig", "GpuConfigsCreated")
    DeepLearningConfig = _prop(
        "DeepLearningConfig", 15,
        "NumCreatedDeepLearningConfigs",
        "HasCreatedDeepLearningConfig",
        "DeepLearningConfigsCreated")
    loadDeepLearningNetwork = _prop(
        "loadDeepLearningNetwork", 16,
        "NumLoadedNetworks",
        "HasLoadedDeepLearningNetwork",
        "NetworksLoaded")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "gpuPerformanceAnalyzer": (
            gpuPerformanceAnalyzer,
            "gpuPerformanceAnalyzer\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ کارایی کد ساخته‌شده تحلیل نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=gpuPerformanceAnalyzer('tgt938a',2);"
            " s=h.NumAnalyzedPerformanceSets;", (2, 1)),
        "gpuprofile": (
            gpuprofile,
            "gpuprofile\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پروفایل GPU گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=gpuprofile('tgt938bb',2);"
            " s=h.NumProfiledGpuSets;", (2, 1)),
        "freeUnusedMemory": (
            freeUnusedMemory,
            "freeUnusedMemory\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ حافظهٔ GPU آزاد نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=freeUnusedMemory('tgt938ccc',2);"
            " s=h.NumFreedMemorySets;", (2, 1)),
        "gpucoderSetup": (
            gpucoderSetup,
            "gpucoderSetup\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ برنامهٔ بررسی محیط GPU باز نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=gpucoderSetup('tgt938dddd',2);"
            " s=h.NumSetupAppSets;", (2, 1)),
        "checkGpuInstall": (
            checkGpuInstall,
            "checkGpuInstall\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ محیط ساخت کد GPU بررسی نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=checkGpuInstall('tgt938eeeee',2);"
            " s=h.NumCheckedInstallSets;", (2, 1)),
        "gpuConfig": (
            gpuConfig,
            "gpuConfig\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پیکربندی ساخت کد GPU ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=gpuConfig('tgt938ffffff',2);"
            " s=h.NumCreatedGpuConfigs;", (2, 1)),
        "DeepLearningConfig": (
            DeepLearningConfig,
            "DeepLearningConfig\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پیکربندی یادگیری عمیق ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=DeepLearningConfig('tgt938ggggggg',2);"
            " s=h.NumCreatedDeepLearningConfigs;", (2, 1)),
        "loadDeepLearningNetwork": (
            loadDeepLearningNetwork,
            "loadDeepLearningNetwork\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شبکهٔ یادگیری عمیق بار نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=loadDeepLearningNetwork('tgt938hhhhhhhh',2);"
            " s=h.NumLoadedNetworks;", (2, 1)),
    }


    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
