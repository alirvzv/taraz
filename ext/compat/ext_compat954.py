# -*- coding: utf-8 -*-
"""گام ۹۵۴ — سازگاری Streaming Data Framework for
MATLAB Production Server (لاین ۱): نقص‌های D1 تا D8
گام ۹۵۱ (fuzz951-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz951؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۵۱ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۵۱ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از مانده‌های خانوادهٔ
Streaming Data Framework گام ۹۵۱: identifyingName و
eventStreamImportOptions و ImportOptions و getvartype
و setvartype و detectExportOptions و ExportOptions و
readevents؛ غیبت هر هشت نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۷۰۱۲ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است. پنج نام مستند دیگر همان خانواده (createTopic و
deleteTopic و loggederror و startServer و stopServer)
صادقانه غایب ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat954-fa.md):
identifyingName نام جریان رویداد است؛
eventStreamImportOptions گزینه‌های وارد کردن رویدادها
از جریان به متلب را می‌سازد؛ ImportOptions گزینه‌های
وارد کردن جریان رویداد است؛ getvartype نوع داده‌های
صادر کردن متغیرها به جریان را می‌دهد؛ setvartype نوع
داده‌های وارد و صادر کردن متغیرها به جریان را
می‌نشاند؛ detectExportOptions گزینه‌های صادر کردن را
بر پایهٔ محتوای جریان رویداد می‌سازد؛ ExportOptions
گزینه‌های صادر کردن جریان رویداد است؛ و readevents
رویدادهای خام را از جریان Kafka بی‌پردازش شِما
می‌خواند. بیش از این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۵۱.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ اتصالی به Kafka یا سروری برقرار نمی‌شود،
هیچ رویدادی خوانده یا نوشته نمی‌شود، هیچ جدول زمانی
خوانده یا نوشته نمی‌شود، هیچ موقعیت خواندنی نشانده
نمی‌شود، هیچ تابع تحلیلی اعمال نمی‌شود، هیچ آرشیوی
بسته‌بندی نمی‌شود، هیچ نام جریانی گرفته نمی‌شود، هیچ
گزینهٔ وارد یا صادر کردنی ساخته نمی‌شود، هیچ نوع
داده‌ای گرفته یا نشانده نمی‌شود و هیچ رویداد خامی
خوانده نمی‌شود و HasMPSEngineAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۵۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال جریان رویداد یا جدول زمانی مستند و
Connected صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: inMemoryStream میدان
HasConnectedInMemoryStream صفرِ صادقانه و شمار واقعیِ
ورودی NumInMemoryStreamSets و نشاندن سازگاری را
دارد؛ هیچ اتصالی به جریان رویداد میزبانی‌شده در متلب
بدون پردازش شِما ساخته نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D3 نیمه‌بسته: testStream میدان HasConnectedTestStream
صفرِ صادقانه و شمار واقعیِ ورودی NumTestStreamSets و
نشاندن سازگاری را دارد؛ هیچ اتصالی با پردازش شِما
ساخته نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: readtimetable میدان HasReadTimetable
صفرِ صادقانه و شمار واقعیِ ورودی NumReadTimetableSets
و نشاندن سازگاری را دارد؛ هیچ جدول زمانی از جریان
رویداد خوانده نمی‌شود و Connected صفر ماند و سنجاق
ماند.
D5 نیمه‌بسته: writetimetable میدان
HasWrittenTimetable صفرِ صادقانه و شمار واقعیِ ورودی
NumWriteTimetableSets و نشاندن سازگاری را دارد؛ هیچ
جدول زمانی در جریان رویداد نوشته نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: seek میدان HasSeekedStream صفرِ صادقانه
و شمار واقعیِ ورودی NumSeekSets و نشاندن سازگاری را
دارد؛ هیچ موقعیت خواندنی در جریان رویداد نشانده
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: eventStreamProcessor میدان
HasAppliedStreamFunction صفرِ صادقانه و شمار واقعیِ
ورودی NumProcessorSets و نشاندن سازگاری را دارد؛ هیچ
تابع تحلیلی بر جریان رویداد اعمال نمی‌شود و آرگومان
شیء جریان و میزبان و تاپیک و تابع مستند گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: package میدان HasPackagedArchive صفرِ
صادقانه و شمار واقعیِ ورودی NumPackageSets و نشاندن
سازگاری را دارد و هشت نام مستند ماندهٔ گام ۹۵۱ ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ پنج نام مستند دیگر
صادقانه غایب ماندند و هیچ موتور MATLAB Production
Server یا Kafka واقعی برقرار نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ نام جریانی گرفته نمی‌شود، گزینهٔ وارد یا
صادر کردنی ساخته نمی‌شود، نوع داده‌ای گرفته یا
نشانده نمی‌شود و رویداد خامی خوانده نمی‌شود)، تفسیر
Dim1 در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasMPSEngineAccess و HasConnectedKafkaStream و
NumKafkaStreamSets و HasConnectedInMemoryStream و
NumInMemoryStreamSets و HasConnectedTestStream و
NumTestStreamSets و HasReadTimetable و
NumReadTimetableSets و HasWrittenTimetable و
NumWriteTimetableSets و HasSeekedStream و NumSeekSets
و HasAppliedStreamFunction و NumProcessorSets و
HasPackagedArchive و NumPackageSets و TargetNameLength
و NumIdentifyingNameSets و HasFetchedIdentifyingName و
IdentifyingNameSetsFetched و NumImportOptionSets و
HasCreatedImportOptions و ImportOptionSetsCreated و
NumImportOptionsSets و HasCreatedImportOptionsObject و
ImportOptionsSetsCreated و NumGetVarTypeSets و
HasFetchedVarType و VarTypeSetsFetched و
NumSetVarTypeSets و HasSetVarType و VarTypeSetsSet و
NumDetectExportSets و HasDetectedExportOptions و
ExportOptionSetsDetected و NumExportOptionsSets و
HasCreatedExportOptionsObject و
ExportOptionsSetsCreated و NumReadEventSets و
HasReadRawEvents و RawEventSetsRead و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "MATLAB Production Server"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no MATLAB Production Server or Kafka "
                 "engine is available; no stream was "
                 "connected, no event was read or "
                 "written, no read position was set, "
                 "no analytic function was applied and "
                 "no archive was packaged")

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
        "kafkaStream": "kafkaStream",
        "inMemoryStream": "inMemoryStream",
        "testStream": "testStream",
        "readtimetable": "readtimetable",
        "writetimetable": "writetimetable",
        "seek": "seek",
        "eventStreamProcessor": "eventStreamProcessor",
        "package": "package",
    }
    MODE = {
        "kafkaStream": "KafkaStream",
        "inMemoryStream": "InMemoryStream",
        "testStream": "TestStream",
        "readtimetable": "ReadTimetable",
        "writetimetable": "WriteTimetable",
        "seek": "Seek",
        "eventStreamProcessor": "EventStreamProcessor",
        "package": "Package",
    }
    ENGINE = {nm: "MATLABProductionServer" for nm in KIND}
    SPECIFIC = {
        "kafkaStream": (
            "HasConnectedKafkaStream",
            "NumKafkaStreamSets"),
        "inMemoryStream": (
            "HasConnectedInMemoryStream",
            "NumInMemoryStreamSets"),
        "testStream": (
            "HasConnectedTestStream",
            "NumTestStreamSets"),
        "readtimetable": (
            "HasReadTimetable",
            "NumReadTimetableSets"),
        "writetimetable": (
            "HasWrittenTimetable",
            "NumWriteTimetableSets"),
        "seek": (
            "HasSeekedStream",
            "NumSeekSets"),
        "eventStreamProcessor": (
            "HasAppliedStreamFunction",
            "NumProcessorSets"),
        "package": (
            "HasPackagedArchive",
            "NumPackageSets"),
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
                "HasMPSEngineAccess": sc(0),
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
            "Engine": "MATLABProductionServer",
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
            "HasMPSEngineAccess": sc(0),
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

    identifyingName = _prop(
        "identifyingName", 9,
        "NumIdentifyingNameSets",
        "HasFetchedIdentifyingName",
        "IdentifyingNameSetsFetched")
    eventStreamImportOptions = _prop(
        "eventStreamImportOptions", 10,
        "NumImportOptionSets",
        "HasCreatedImportOptions",
        "ImportOptionSetsCreated")
    ImportOptions = _prop(
        "ImportOptions", 11,
        "NumImportOptionsSets",
        "HasCreatedImportOptionsObject",
        "ImportOptionsSetsCreated")
    getvartype = _prop(
        "getvartype", 12,
        "NumGetVarTypeSets",
        "HasFetchedVarType",
        "VarTypeSetsFetched")
    setvartype = _prop(
        "setvartype", 13,
        "NumSetVarTypeSets",
        "HasSetVarType",
        "VarTypeSetsSet")
    detectExportOptions = _prop(
        "detectExportOptions", 14,
        "NumDetectExportSets",
        "HasDetectedExportOptions", "ExportOptionSetsDetected")
    ExportOptions = _prop(
        "ExportOptions", 15,
        "NumExportOptionsSets",
        "HasCreatedExportOptionsObject",
        "ExportOptionsSetsCreated")
    readevents = _prop(
        "readevents", 16,
        "NumReadEventSets",
        "HasReadRawEvents",
        "RawEventSetsRead")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "identifyingName": (
            identifyingName,
            "identifyingName\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نام جریان رویداد گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=identifyingName('tgt954a',2);"
            " s=h.NumIdentifyingNameSets;", (2, 1)),
        "eventStreamImportOptions": (
            eventStreamImportOptions,
            "eventStreamImportOptions\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ گزینهٔ وارد کردن رویداد ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=eventStreamImportOptions('tgt954bb',2);"
            " s=h.NumImportOptionSets;", (2, 1)),
        "ImportOptions": (
            ImportOptions,
            "ImportOptions\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شیء گزینه‌های وارد کردن ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ImportOptions('tgt954ccc',2);"
            " s=h.NumImportOptionsSets;", (2, 1)),
        "getvartype": (
            getvartype,
            "getvartype\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نوع دادهٔ متغیرها گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=getvartype('tgt954dddd',2);"
            " s=h.NumGetVarTypeSets;", (2, 1)),
        "setvartype": (
            setvartype,
            "setvartype\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نوع دادهٔ متغیرها نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=setvartype('tgt954eeeee',2);"
            " s=h.NumSetVarTypeSets;", (2, 1)),
        "detectExportOptions": (
            detectExportOptions,
            "detectExportOptions\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ گزینهٔ صادر کردن از محتوای جریان ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=detectExportOptions('tgt954ffffff',2);"
            " s=h.NumDetectExportSets;", (2, 1)),
        "ExportOptions": (
            ExportOptions,
            "ExportOptions\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شیء گزینه‌های صادر کردن ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ExportOptions('tgt954ggggggg',2);"
            " s=h.NumExportOptionsSets;", (2, 1)),
        "readevents": (
            readevents,
            "readevents\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ رویداد خام از جریان Kafka خوانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=readevents('tgt954hhhhhhhh',2);"
            " s=h.NumReadEventSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
