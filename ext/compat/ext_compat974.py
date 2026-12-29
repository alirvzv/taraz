# -*- coding: utf-8 -*-
"""گام ۹۷۴ — سازگاری TI mmWave Radar (لاین ۱):
نقص‌های D1 تا D8 گام ۹۷۱ (fuzz971-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz971؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۷۱ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۷۱ ماند (دو بُعد
تحلیلی).
یک نام مستند غایب ماندهٔ گام ۹۷۱ (hasData) گرفته شد و
برای رسیدن به هشت نام تازه، هفت نام مستند دیگر همان
خانواده از صفحه‌های رسمی MathWorks افزوده شد:
updateProcessingChain از دو صفحهٔ دستهٔ رسمی
«Connectivity to TI mmWave Radar Sensor EVMs» و
«Connectivity to TI mmWave Radar and DCA1000EVM to
Capture Raw ADC Data» و شش نام ویژگی مستند اشیای
mmWaveRadar و dca1000 و dca1000FileReader همان بستهٔ
پشتیبانی (ConfigPort و DataPort و ConfigFile و
RecordLocation و NumDataCubes و CurrentPosition؛
الگوی نام ویژگی گام ۹۵۸)؛ غیبت هر هشت نام پیش از
ساخت در برابر mr.BUILTINS با جمع کل ۷۰۹۲ راستی‌آزمایی
شد و جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است. هشت نام ویژگی مستند دیگر همان
اشیاء (RecordFilePrefix و RecordDuration و
MaxFileSize و ProcessingChain و UpdateRate و
RangeResolution و NumSubframes و FramePeriodicity)
صادقانه غایب ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat974-fa.md):
mmWaveRadar به حسگرهای رادار mmWave شرکت Texas
Instruments وصل می‌شود و آشکارسازی اشیا و سنجش‌های
دیگر را می‌خواند؛ mmWaveRadarSetup صفحه‌های
راه‌اندازی سخت‌افزار برای پیکربندی حسگرهای رادار
mmWave شرکت TI را باز می‌کند؛ sendCommand فرمان
سریال خام به رادار mmWave شرکت TI می‌فرستد؛ dca1000
به حسگر رادار mmWave شرکت TI و DCA1000EVM وصل
می‌شود تا دادهٔ خام ADC بگیرد؛ startRecording دادهٔ
خام ADC رادار mmWave شرکت TI را با DCA1000EVM
می‌خواند و در فایل‌های رایانهٔ میزبان ثبت می‌کند؛
stopRecording ثبت دادهٔ خام ADC رادار mmWave شرکت
TI با DCA1000EVM را متوقف می‌کند؛ isRecording وضعیت
ثبت دادهٔ خام ADC (دادهٔ IQ) را وارسی می‌کند؛
dca1000FileReader شیء خوانندهٔ فایل برای خواندن
دادهٔ IQ به‌صورت مکعب‌های دادهٔ رادار از فایل‌های
دودویی است؛ hasData وارسی می‌کند که مکعب دادهٔ
راداری برای خواندن با شیء dca1000FileReader در
دسترس است؛ updateProcessingChain صفحه‌های راه‌اندازی
سخت‌افزار را برای به‌روزرسانی زنجیرهٔ پردازش سیگنال
حسگر رادار TI AWR2944EVM باز می‌کند؛ ConfigPort نام
درگاه سریالی است که پیکربندی و باینری را به حسگر
می‌رساند؛ DataPort نام درگاه سریالی است که دادهٔ
رادار از آن دریافت می‌شود؛ ConfigFile نام و مسیر
فایل پیکربندی (.cfg) است که پیکربندی و تنظیم‌های
دستگاه را نگه می‌دارد؛ RecordLocation پوشهٔ روی
رایانهٔ میزبان است که دادهٔ IQ ثبت‌شده در آن ذخیره
می‌شود و برای dca1000FileReader مکان ثبت‌هاست؛
NumDataCubes شمار کل مکعب‌های دادهٔ رادار در همهٔ
فایل‌های مکان ثبت است؛ CurrentPosition نمایه‌ای است
که خواندن مکعب دادهٔ رادار از آن آغاز می‌شود. بیش از
این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۷۱.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ حسگر راداری وصل نمی‌شود، هیچ صفحهٔ
راه‌اندازی سخت‌افزاری باز نمی‌شود، هیچ فرمان سریال
خامی فرستاده نمی‌شود، هیچ دادهٔ ADC گرفته یا ثبت
نمی‌شود، هیچ ثبتی آغاز یا متوقف نمی‌شود، هیچ وضعیت
ثبت یا دسترسی داده‌ای وارسی نمی‌شود، هیچ فایل IQ
خوانده نمی‌شود، هیچ زنجیرهٔ پردازشی به‌روز نمی‌شود
و هیچ ویژگی‌ای بر سخت‌افزار واقعی نشانده نمی‌شود و
HasMmWaveRadarAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۷۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال حسگر رادار mmWave مستند و Connected
صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: mmWaveRadarSetup میدان
HasLaunchedHardwareSetup صفرِ صادقانه و شمار واقعیِ
ورودی NumMmWaveRadarSetupSets و نشاندن سازگاری را
دارد؛ هیچ صفحهٔ راه‌اندازی سخت‌افزاری باز نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: sendCommand میدان
HasSentRawSerialCommand صفرِ صادقانه و شمار واقعیِ
ورودی NumSendCommandSets و نشاندن سازگاری را دارد؛
هیچ فرمان سریال خامی فرستاده نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D4 نیمه‌بسته: dca1000 میدان HasConnectedDca1000
صفرِ صادقانه و شمار واقعیِ ورودی NumDca1000Sets و
نشاندن سازگاری را دارد؛ هیچ اتصالی به DCA1000EVM و
هیچ گرفتن دادهٔ خام ADC در کار نیست و Connected صفر
ماند و سنجاق ماند.
D5 نیمه‌بسته: startRecording میدان
HasStartedRecording صفرِ صادقانه و شمار واقعیِ ورودی
NumStartRecordingSets و نشاندن سازگاری را دارد؛ هیچ
ثبتی از دادهٔ خام ADC آغاز نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D6 نیمه‌بسته: stopRecording میدان
HasStoppedRecording صفرِ صادقانه و شمار واقعیِ ورودی
NumStopRecordingSets و نشاندن سازگاری را دارد؛ هیچ
ثبتی متوقف نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: isRecording میدان
HasCheckedRecordingStatus صفرِ صادقانه و شمار واقعیِ
ورودی NumIsRecordingSets و نشاندن سازگاری را دارد؛
هیچ وضعیت ثبتی وارسی نمی‌شود و آرگومان مستند شیء
dca1000 گرفته نمی‌شود و Launched صفر ماند و سنجاق
ماند.
D8 نیمه‌بسته: dca1000FileReader میدان
HasReadIqDataCube صفرِ صادقانه و شمار واقعیِ ورودی
NumDca1000FileReaderSets و نشاندن سازگاری را دارد و
هشت نام مستند تازهٔ خانواده ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ هشت نام ویژگی مستند دیگر صادقانه غایب
ماندند و هیچ حسگر رادار واقعی در کار نیست و Launched
و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ هیچ وارسی داده، به‌روزرسانی زنجیرهٔ پردازش
یا نشاندن ویژگی‌ای انجام نمی‌شود)، تفسیر Dim1 در هر
هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasMmWaveRadarAccess و HasConnectedMmWaveSensor و
NumMmWaveRadarSets و HasLaunchedHardwareSetup و
NumMmWaveRadarSetupSets و HasSentRawSerialCommand و
NumSendCommandSets و HasConnectedDca1000 و
NumDca1000Sets و HasStartedRecording و
NumStartRecordingSets و HasStoppedRecording و
NumStopRecordingSets و HasCheckedRecordingStatus و
NumIsRecordingSets و HasReadIqDataCube و
NumDca1000FileReaderSets و TargetNameLength و
NumHasDataSets و HasCheckedDataAvailability و
HasDataSetsSet و NumUpdateProcessingChainSets و
HasUpdatedProcessingChain و
UpdateProcessingChainSetsSet و NumConfigPortSets و
HasSetConfigPort و ConfigPortSetsSet و
NumDataPortSets و HasSetDataPort و DataPortSetsSet و
NumConfigFileSets و HasSetConfigFile و
ConfigFileSetsSet و NumRecordLocationSets و
HasSetRecordLocation و RecordLocationSetsSet و
NumNumDataCubesSets و HasReadNumDataCubes و
NumDataCubesSetsSet و NumCurrentPositionSets و
HasReadCurrentPosition و CurrentPositionSetsSet و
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
    cat = "TI mmWave Radar"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no TI mmWave radar engine is "
                 "available; no radar sensor was "
                 "connected, no Hardware Setup screen "
                 "was launched, no raw serial command "
                 "was sent, no ADC data was captured "
                 "or recorded, no recording was "
                 "started or stopped, no recording "
                 "status or data availability was "
                 "checked, no IQ file was read, no "
                 "processing chain was updated and no "
                 "property was set on real hardware")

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
        "mmWaveRadar": "mmWaveRadar",
        "mmWaveRadarSetup": "mmWaveRadarSetup",
        "sendCommand": "sendCommand",
        "dca1000": "dca1000",
        "startRecording": "startRecording",
        "stopRecording": "stopRecording",
        "isRecording": "isRecording",
        "dca1000FileReader": "dca1000FileReader",
    }
    MODE = {
        "mmWaveRadar": "MmWaveRadar",
        "mmWaveRadarSetup": "MmWaveRadarSetup",
        "sendCommand": "SendCommand",
        "dca1000": "Dca1000",
        "startRecording": "StartRecording",
        "stopRecording": "StopRecording",
        "isRecording": "IsRecording",
        "dca1000FileReader": "Dca1000FileReader",
    }
    ENGINE = {nm: "TIMmWaveRadar" for nm in KIND}
    SPECIFIC = {
        "mmWaveRadar": (
            "HasConnectedMmWaveSensor",
            "NumMmWaveRadarSets"),
        "mmWaveRadarSetup": (
            "HasLaunchedHardwareSetup",
            "NumMmWaveRadarSetupSets"),
        "sendCommand": (
            "HasSentRawSerialCommand",
            "NumSendCommandSets"),
        "dca1000": (
            "HasConnectedDca1000",
            "NumDca1000Sets"),
        "startRecording": (
            "HasStartedRecording",
            "NumStartRecordingSets"),
        "stopRecording": (
            "HasStoppedRecording",
            "NumStopRecordingSets"),
        "isRecording": (
            "HasCheckedRecordingStatus",
            "NumIsRecordingSets"),
        "dca1000FileReader": (
            "HasReadIqDataCube",
            "NumDca1000FileReaderSets"),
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
                "HasMmWaveRadarAccess": sc(0),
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
            "Engine": "TIMmWaveRadar",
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
            "HasMmWaveRadarAccess": sc(0),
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

    hasData = _prop(
        "hasData", 9,
        "NumHasDataSets",
        "HasCheckedDataAvailability",
        "HasDataSetsSet")
    updateProcessingChain = _prop(
        "updateProcessingChain", 10,
        "NumUpdateProcessingChainSets",
        "HasUpdatedProcessingChain",
        "UpdateProcessingChainSetsSet")
    ConfigPort = _prop(
        "ConfigPort", 11,
        "NumConfigPortSets",
        "HasSetConfigPort",
        "ConfigPortSetsSet")
    DataPort = _prop(
        "DataPort", 12,
        "NumDataPortSets",
        "HasSetDataPort",
        "DataPortSetsSet")
    ConfigFile = _prop(
        "ConfigFile", 13,
        "NumConfigFileSets",
        "HasSetConfigFile",
        "ConfigFileSetsSet")
    RecordLocation = _prop(
        "RecordLocation", 14,
        "NumRecordLocationSets",
        "HasSetRecordLocation",
        "RecordLocationSetsSet")
    NumDataCubes = _prop(
        "NumDataCubes", 15,
        "NumNumDataCubesSets",
        "HasReadNumDataCubes",
        "NumDataCubesSetsSet")
    CurrentPosition = _prop(
        "CurrentPosition", 16,
        "NumCurrentPositionSets",
        "HasReadCurrentPosition",
        "CurrentPositionSetsSet")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "hasData": (
            hasData,
            "hasData\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ دسترسی مکعب داده‌ای وارسی نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=hasData('tgt974a',2);"
            " s=h.NumHasDataSets;", (2, 1)),
        "updateProcessingChain": (
            updateProcessingChain,
            "updateProcessingChain\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ زنجیرهٔ پردازشی به‌روز نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=updateProcessingChain('tgt974bb',2);"
            " s=h.NumUpdateProcessingChainSets;", (2, 1)),
        "ConfigPort": (
            ConfigPort,
            "ConfigPort\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ درگاه پیکربندی‌ای بر سخت‌افزار نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ConfigPort('tgt974ccc',2);"
            " s=h.NumConfigPortSets;", (2, 1)),
        "DataPort": (
            DataPort,
            "DataPort\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ درگاه داده‌ای بر سخت‌افزار نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=DataPort('tgt974dddd',2);"
            " s=h.NumDataPortSets;", (2, 1)),
        "ConfigFile": (
            ConfigFile,
            "ConfigFile\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فایل پیکربندی‌ای خوانده یا نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ConfigFile('tgt974eeeee',2);"
            " s=h.NumConfigFileSets;", (2, 1)),
        "RecordLocation": (
            RecordLocation,
            "RecordLocation\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مکان ثبتی بر سخت‌افزار نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=RecordLocation('tgt974ffffff',2);"
            " s=h.NumRecordLocationSets;", (2, 1)),
        "NumDataCubes": (
            NumDataCubes,
            "NumDataCubes\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شمار مکعب‌های داده خوانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=NumDataCubes('tgt974ggggggg',2);"
            " s=h.NumNumDataCubesSets;", (2, 1)),
        "CurrentPosition": (
            CurrentPosition,
            "CurrentPosition\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ موقعیت کنونی خواندن خوانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=CurrentPosition('tgt974hhhhhhhh',2);"
            " s=h.NumCurrentPositionSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
