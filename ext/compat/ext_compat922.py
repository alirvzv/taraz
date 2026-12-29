# -*- coding: utf-8 -*-
"""گام ۹۲۲ — سازگاری Deep Learning HDL Toolbox (لاین ۱):
نقص‌های D1 تا D8 گام ۹۱۹ (fuzz919-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz919؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۱۹ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۱۹ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از مانده‌های گام ۹۱۹:
loadInfoFromPlugin و saveBitstreamInfoFile و
getStatusRegisterList و readStatusRegister و
getExpectedPaddedInputData و getUnpaddedOutputData و
buildCalibrationBitstream و
deployCalibrationBitstream؛ غیبت هر هشت نام پیش از ساخت
در برابر mr.BUILTINS با جمع کل ۶۸۸۴ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است. سیزده نام مستند دیگر ماندهٔ گام ۹۱۹
(optimizeConfigurationForNetwork و getModuleProperty و
setModuleProperty و openCustomLayerModel و
registerCustomLayer و verifyCustomLayerModel و
prepareNetwork و calibrate و validate و
getInt8ToSingleConversionExponent و
getSingleToInt8ConversionExponent و resetState و
predictAndUpdateState) صادقانه غایب ماندند و ساخته
نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(فهرست یکپارچه‌سازی سامانهٔ هستهٔ IP و صفحهٔ
getExpectedPaddedInputData و یادداشت‌های انتشار؛
نشانی‌ها در notes/compat/compat922-fa.md):
loadInfoFromPlugin اطلاعات بیت‌استریم را با فایل‌های
افزونهٔ برد و طراحی مرجع بارگذاری و به‌روز می‌کند؛
saveBitstreamInfoFile فایل MAT بیت‌استریم را با
اطلاعات شیء بیت‌استریم به‌روز می‌کند؛
getStatusRegisterList نام و شرح رجیسترهای وضعیت
اشکال‌زدایی را می‌گیرد؛ readStatusRegister رجیسترهای
وضعیت اشکال‌زدایی را می‌خواند؛
getExpectedPaddedInputData دادهٔ ورودی هستهٔ IP
پردازندهٔ یادگیری عمیق را پد می‌کند؛
getUnpaddedOutputData پد دادهٔ خروجی همان هسته را
برمی‌دارد؛ buildCalibrationBitstream بیت‌استریم
کالیبراسیون ویژهٔ برد را می‌سازد؛
deployCalibrationBitstream بیت‌استریم کالیبراسیون را
مستقر و دادهٔ کالیبراسیون برد را می‌گیرد. بیش از این
ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۱۹.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ شبکه‌ای کوانتیزه یا روی FPGA مستقر
نمی‌شود، هیچ اتصال SSH یا بیت‌استریمی در کار نیست،
هیچ فعال‌سازی یا برآوردی از سخت‌افزار خوانده نمی‌شود
و HasFPGAAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۱۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شبکه یا گزینهٔ مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: dlquantizer و dlquantizationOptions
میدان HasQuantizedNetwork و
HasCreatedQuantizationOptions صفرِ صادقانه و شمار
واقعیِ ورودی NumQuantizedNetworks و
NumQuantizationOptionSets و نشاندن سازگاری را دارند؛
شبکه‌ای کوانتیزه نمی‌شود و Launched صفر ماند و سنجاق
ماند.
D3 نیمه‌بسته: deploy میدان HasDeployedNetwork
صفرِ صادقانه و شمار واقعیِ ورودی NumDeployedNetworks
و نشاندن سازگاری را دارد؛ شبکه‌ای روی برد FPGA
مستقر نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: activations میدان
HasRetrievedActivations صفرِ صادقانه و شمار واقعیِ
ورودی NumRetrievedActivations و نشاندن سازگاری را
دارد؛ نتیجهٔ لایهٔ میانی خوانده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: validateConnection میدان
HasValidatedConnection صفرِ صادقانه و شمار واقعیِ
ورودی NumValidatedConnections و نشاندن سازگاری را
دارد؛ اتصال SSH یا بیت‌استریمی راستی‌آزمایی نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: getBuildInfo میدان
HasRetrievedBuildInfo صفرِ صادقانه و شمار واقعیِ
ورودی NumRetrievedBuildInfos و نشاندن سازگاری را
دارد؛ بهره‌برداری منبعی از بیت‌استریم خوانده نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: estimatePerformance و
estimateResources میدان HasEstimatedPerformance و
HasEstimatedResources صفرِ صادقانه و شمار واقعیِ
ورودی NumPerformanceEstimates و NumResourceEstimates
و نشاندن سازگاری را دارند و هر ۸ نام میدان
NumNameValuePairs صفرِ صادقانه دارند؛ تأخیر یا منبعی
برآورد نمی‌شود و آرگومان شیء گردش‌کار و شبکه و
پیکربندی مستند گرفته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ماندهٔ گام ۹۱۹ ساخته شد
و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ سیزده نام مستند
دیگر صادقانه غایب ماندند و هیچ استقرار FPGA واقعی
برقرار نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ اطلاعات افزونه‌ای بارگذاری نمی‌شود و فایل
MATی نوشته نمی‌شود و رجیستری خوانده نمی‌شود و داده‌ای
پد یا بی‌پد نمی‌شود و بیت‌استریم کالیبراسیونی ساخته
یا مستقر نمی‌شود)، تفسیر Dim1 در هر هشت override
به‌صورت شمارهای ورودی، و میدان‌های شبیه‌سازی Message
و Kind و Mode و Engine و HasCompatDeepLearningHDL و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasFPGAAccess و
HasQuantizedNetwork و NumQuantizedNetworks و
HasCreatedQuantizationOptions و
NumQuantizationOptionSets و HasDeployedNetwork و
NumDeployedNetworks و HasRetrievedActivations و
NumRetrievedActivations و HasValidatedConnection و
NumValidatedConnections و HasRetrievedBuildInfo و
NumRetrievedBuildInfos و HasEstimatedPerformance و
NumPerformanceEstimates و HasEstimatedResources و
NumResourceEstimates و TargetNameLength و
NumLoadedPluginInfos و HasLoadedPluginInfo و
PluginInfosLoaded و NumSavedBitstreamInfoFiles و
HasSavedBitstreamInfoFile و BitstreamInfoFilesSaved و
NumStatusRegisterLists و HasStatusRegisterList و
StatusRegisterListsRetrieved و NumReadStatusRegisters
و HasReadStatusRegister و StatusRegistersRead و
NumPaddedInputData و HasPaddedInputData و
InputDataPadded و NumUnpaddedOutputData و
HasUnpaddedOutputData و OutputDataUnpadded و
NumBuiltCalibrationBitstreams و
HasBuiltCalibrationBitstream و
CalibrationBitstreamsBuilt و
NumDeployedCalibrationBitstreams و
HasDeployedCalibrationBitstream و
CalibrationBitstreamsDeployed و TotalParams نام‌های
تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Deep Learning HDL Toolbox"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Deep Learning HDL engine "
                 "is available; no network was "
                 "quantized or deployed to an FPGA, "
                 "no SSH connection or bitstream "
                 "exists, and no activation, build "
                 "info, or estimate was read from "
                 "hardware")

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
        "dlquantizer": "dlquantizer",
        "dlquantizationOptions": "dlquantizationOptions",
        "deploy": "deploy",
        "activations": "activations",
        "validateConnection": "validateConnection",
        "getBuildInfo": "getBuildInfo",
        "estimatePerformance": "estimatePerformance",
        "estimateResources": "estimateResources",
    }
    MODE = {
        "dlquantizer": "Quantize",
        "dlquantizationOptions": "Options",
        "deploy": "Deploy",
        "activations": "Activations",
        "validateConnection": "Validate",
        "getBuildInfo": "BuildInfo",
        "estimatePerformance": "Performance",
        "estimateResources": "Resources",
    }
    ENGINE = {nm: "DeepLearningHDL" for nm in KIND}
    SPECIFIC = {
        "dlquantizer": (
            "HasQuantizedNetwork",
            "NumQuantizedNetworks"),
        "dlquantizationOptions": (
            "HasCreatedQuantizationOptions",
            "NumQuantizationOptionSets"),
        "deploy": (
            "HasDeployedNetwork",
            "NumDeployedNetworks"),
        "activations": (
            "HasRetrievedActivations",
            "NumRetrievedActivations"),
        "validateConnection": (
            "HasValidatedConnection",
            "NumValidatedConnections"),
        "getBuildInfo": (
            "HasRetrievedBuildInfo",
            "NumRetrievedBuildInfos"),
        "estimatePerformance": (
            "HasEstimatedPerformance",
            "NumPerformanceEstimates"),
        "estimateResources": (
            "HasEstimatedResources",
            "NumResourceEstimates"),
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
                "HasCompatDeepLearningHDL": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasFPGAAccess": sc(0),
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
            "Engine": "DeepLearningHDL",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatDeepLearningHDL": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasFPGAAccess": sc(0),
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

    loadInfoFromPlugin = _prop(
        "loadInfoFromPlugin", 9,
        "NumLoadedPluginInfos",
        "HasLoadedPluginInfo", "PluginInfosLoaded")
    saveBitstreamInfoFile = _prop(
        "saveBitstreamInfoFile", 10,
        "NumSavedBitstreamInfoFiles",
        "HasSavedBitstreamInfoFile",
        "BitstreamInfoFilesSaved")
    getStatusRegisterList = _prop(
        "getStatusRegisterList", 11,
        "NumStatusRegisterLists",
        "HasStatusRegisterList",
        "StatusRegisterListsRetrieved")
    readStatusRegister = _prop(
        "readStatusRegister", 12,
        "NumReadStatusRegisters",
        "HasReadStatusRegister",
        "StatusRegistersRead")
    getExpectedPaddedInputData = _prop(
        "getExpectedPaddedInputData", 13,
        "NumPaddedInputData", "HasPaddedInputData",
        "InputDataPadded")
    getUnpaddedOutputData = _prop(
        "getUnpaddedOutputData", 14,
        "NumUnpaddedOutputData",
        "HasUnpaddedOutputData",
        "OutputDataUnpadded")
    buildCalibrationBitstream = _prop(
        "buildCalibrationBitstream", 15,
        "NumBuiltCalibrationBitstreams",
        "HasBuiltCalibrationBitstream",
        "CalibrationBitstreamsBuilt")
    deployCalibrationBitstream = _prop(
        "deployCalibrationBitstream", 16,
        "NumDeployedCalibrationBitstreams",
        "HasDeployedCalibrationBitstream",
        "CalibrationBitstreamsDeployed")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "loadInfoFromPlugin": (
            loadInfoFromPlugin,
            "loadInfoFromPlugin\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اطلاعات افزونه‌ای بارگذاری نمی‌شود و Connected صفر است.\n"
            "مثال: h=loadInfoFromPlugin('tgt922a',2);"
            " s=h.NumLoadedPluginInfos;", (2, 1)),
        "saveBitstreamInfoFile": (
            saveBitstreamInfoFile,
            "saveBitstreamInfoFile\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فایل MAT بیت‌استریم نوشته نمی‌شود و Connected صفر است.\n"
            "مثال: h=saveBitstreamInfoFile('tgt922bb',2);"
            " s=h.NumSavedBitstreamInfoFiles;", (2, 1)),
        "getStatusRegisterList": (
            getStatusRegisterList,
            "getStatusRegisterList\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فهرست رجیستر وضعیت خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getStatusRegisterList('tgt922ccc',2);"
            " s=h.NumStatusRegisterLists;", (2, 1)),
        "readStatusRegister": (
            readStatusRegister,
            "readStatusRegister\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ رجیستر وضعیتی خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=readStatusRegister('tgt922dddd',2);"
            " s=h.NumReadStatusRegisters;", (2, 1)),
        "getExpectedPaddedInputData": (
            getExpectedPaddedInputData,
            "getExpectedPaddedInputData\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ دادهٔ ورودی پد نمی‌شود و Connected صفر است.\n"
            "مثال: h=getExpectedPaddedInputData('tgt922eeeee',2);"
            " s=h.NumPaddedInputData;", (2, 1)),
        "getUnpaddedOutputData": (
            getUnpaddedOutputData,
            "getUnpaddedOutputData\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پد دادهٔ خروجی برداشته نمی‌شود و Connected صفر است.\n"
            "مثال: h=getUnpaddedOutputData('tgt922ffffff',2);"
            " s=h.NumUnpaddedOutputData;", (2, 1)),
        "buildCalibrationBitstream": (
            buildCalibrationBitstream,
            "buildCalibrationBitstream\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ بیت‌استریم کالیبراسیونی ساخته نمی‌شود و Connected صفر است.\n"
            "مثال: h=buildCalibrationBitstream('tgt922ggggggg',2);"
            " s=h.NumBuiltCalibrationBitstreams;", (2, 1)),
        "deployCalibrationBitstream": (
            deployCalibrationBitstream,
            "deployCalibrationBitstream\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ بیت‌استریم کالیبراسیونی مستقر نمی‌شود و Connected صفر است.\n"
            "مثال: h=deployCalibrationBitstream('tgt922hhhhhhhh',2);"
            " s=h.NumDeployedCalibrationBitstreams;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
