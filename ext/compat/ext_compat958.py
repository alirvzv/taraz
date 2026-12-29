# -*- coding: utf-8 -*-
"""گام ۹۵۸ — سازگاری ADALM-Pluto Radio (لاین ۱):
نقص‌های D1 تا D8 گام ۹۵۵ (fuzz955-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz955؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۵۵ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۵۵ ماند (دو بُعد
تحلیلی).
خانوادهٔ تابع‌های مستند گام ۹۵۵ مانده‌ای نداشت (ده نام
سادهٔ یکتا: هشت ساخته‌شده و info و capture از پیش
حاضر)، پس ۸ نام تازهٔ مستند رسمی MathWorks از
ویژگی‌های مستند اشیای comm.SDRRxPluto و
comm.SDRTxPluto همان بستهٔ پشتیبانی گرفته شد: RadioID
و CenterFrequency و BasebandSampleRate و Gain و
SamplesPerFrame و OutputDataType و
ShowAdvancedProperties و FrequencyCorrection؛ غیبت هر
هشت نام پیش از ساخت در برابر mr.BUILTINS با جمع کل
۷۰۲۸ راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است. سه نام ویژگی
مستند دیگر همان اشیا (EnableQuadratureTracking و
EnableRFDCTracking و EnableBasebandDCTracking)
صادقانه غایب ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat958-fa.md): RadioID
شناسهٔ رادیوی متصل است؛ CenterFrequency فرکانس مرکزی
رادیو است؛ BasebandSampleRate نرخ نمونه‌برداری
بیس‌باند است؛ Gain بهرهٔ فرستنده است؛
SamplesPerFrame شمار نمونه‌های هر فریم گیرنده است؛
OutputDataType نوع دادهٔ خروجی گیرنده است؛
ShowAdvancedProperties نمایش ویژگی‌های پیشرفته را
می‌گشاید؛ و FrequencyCorrection تغییر ppm نرخ
نمونه‌برداری بیس‌باند و فرکانس مرکزی است. بیش از این
ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۵۵.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ رادیویی جست‌وجو یا پیکربندی نمی‌شود، هیچ
شیء رادیو یا گیرنده یا فرستنده‌ای ساخته نمی‌شود، هیچ
فیلتری طراحی و هیچ شکل‌موجی فرستاده نمی‌شود، هیچ
ویژگی رادیویی بر سخت‌افزار نشانده نمی‌شود و
HasPlutoRadioAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۵۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه گزارش وضعیت رادیوهای SDR متصل مستند و Connected
صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: configurePlutoRadio میدان
HasConfiguredPlutoFirmware صفرِ صادقانه و شمار واقعیِ
ورودی NumConfigurePlutoSets و نشاندن سازگاری را
دارد؛ هیچ سفت‌افزار رادیویی پیکربندی نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: findPlutoRadio میدان
HasReportedPlutoRadios صفرِ صادقانه و شمار واقعیِ
ورودی NumFindPlutoSets و نشاندن سازگاری را دارد؛
هیچ رادیوی متصلی جست‌وجو و گزارش نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: sdrdev میدان HasCreatedRadioObject
صفرِ صادقانه و شمار واقعیِ ورودی NumSdrDevSets و
نشاندن سازگاری را دارد؛ هیچ شیء رادیویی ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: sdrrx میدان HasCreatedReceiverObject
صفرِ صادقانه و شمار واقعیِ ورودی NumSdrRxSets و
نشاندن سازگاری را دارد؛ هیچ شیء سامانهٔ گیرنده‌ای
ساخته نمی‌شود و Launched صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: sdrtx میدان HasCreatedTransmitterObject
صفرِ صادقانه و شمار واقعیِ ورودی NumSdrTxSets و
نشاندن سازگاری را دارد؛ هیچ شیء سامانهٔ فرستنده‌ای
ساخته نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: designCustomFilter میدان
HasDesignedCustomFilter صفرِ صادقانه و شمار واقعیِ
ورودی NumDesignFilterSets و نشاندن سازگاری را دارد؛
هیچ فیلتر سفارشی برای تراشهٔ AD936x طراحی نمی‌شود و
آرگومان‌های پارامتر رادیو و فیلتر مستند گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: transmitRepeat میدان
HasTransmittedWaveform صفرِ صادقانه و شمار واقعیِ
ورودی NumTransmitRepeatSets و نشاندن سازگاری را
دارد و هشت نام ویژگی مستند اشیای Pluto ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ سه نام ویژگی مستند دیگر
صادقانه غایب ماندند و هیچ رادیوی ADALM-PLUTO واقعی
در کار نیست و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ هیچ ویژگی‌ای بر رادیوی واقعی نشانده
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatStreaming و
NumCompatSettings و TotalNumModels و NumNameValuePairs
و HasPlutoRadioAccess و HasReportedSdrStatus و
NumFindSdrSets و HasConfiguredPlutoFirmware و
NumConfigurePlutoSets و HasReportedPlutoRadios و
NumFindPlutoSets و HasCreatedRadioObject و
NumSdrDevSets و HasCreatedReceiverObject و
NumSdrRxSets و HasCreatedTransmitterObject و
NumSdrTxSets و HasDesignedCustomFilter و
NumDesignFilterSets و HasTransmittedWaveform و
NumTransmitRepeatSets و TargetNameLength و
NumRadioIDSets و HasSetRadioID و RadioIDSetsSet و
NumCenterFrequencySets و HasSetCenterFrequency و
CenterFrequencySetsSet و NumBasebandSampleRateSets و
HasSetBasebandSampleRate و BasebandSampleRateSetsSet و
NumGainSets و HasSetGain و GainSetsSet و
NumSamplesPerFrameSets و HasSetSamplesPerFrame و
SamplesPerFrameSetsSet و NumOutputDataTypeSets و
HasSetOutputDataType و OutputDataTypeSetsSet و
NumShowAdvancedSets و HasSetShowAdvancedProperties و
ShowAdvancedSetsSet و NumFrequencyCorrectionSets و
HasSetFrequencyCorrection و FrequencyCorrectionSetsSet و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "ADALM-Pluto Radio"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no ADALM-PLUTO radio is available; "
                 "no radio was searched or configured, "
                 "no radio, receiver or transmitter "
                 "object was created, no filter was "
                 "designed and no waveform was "
                 "transmitted")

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
        "findsdr": "findsdr",
        "configurePlutoRadio": "configurePlutoRadio",
        "findPlutoRadio": "findPlutoRadio",
        "sdrdev": "sdrdev",
        "sdrrx": "sdrrx",
        "sdrtx": "sdrtx",
        "designCustomFilter": "designCustomFilter",
        "transmitRepeat": "transmitRepeat",
    }
    MODE = {
        "findsdr": "FindSdr",
        "configurePlutoRadio": "ConfigurePlutoRadio",
        "findPlutoRadio": "FindPlutoRadio",
        "sdrdev": "SdrDev",
        "sdrrx": "SdrRx",
        "sdrtx": "SdrTx",
        "designCustomFilter": "DesignCustomFilter",
        "transmitRepeat": "TransmitRepeat",
    }
    ENGINE = {nm: "ADALMPlutoRadio" for nm in KIND}
    SPECIFIC = {
        "findsdr": (
            "HasReportedSdrStatus",
            "NumFindSdrSets"),
        "configurePlutoRadio": (
            "HasConfiguredPlutoFirmware",
            "NumConfigurePlutoSets"),
        "findPlutoRadio": (
            "HasReportedPlutoRadios",
            "NumFindPlutoSets"),
        "sdrdev": (
            "HasCreatedRadioObject",
            "NumSdrDevSets"),
        "sdrrx": (
            "HasCreatedReceiverObject",
            "NumSdrRxSets"),
        "sdrtx": (
            "HasCreatedTransmitterObject",
            "NumSdrTxSets"),
        "designCustomFilter": (
            "HasDesignedCustomFilter",
            "NumDesignFilterSets"),
        "transmitRepeat": (
            "HasTransmittedWaveform",
            "NumTransmitRepeatSets"),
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
                "HasPlutoRadioAccess": sc(0),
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
            "Engine": "ADALMPlutoRadio",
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
            "HasPlutoRadioAccess": sc(0),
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

    RadioID = _prop(
        "RadioID", 9,
        "NumRadioIDSets",
        "HasSetRadioID",
        "RadioIDSetsSet")
    CenterFrequency = _prop(
        "CenterFrequency", 10,
        "NumCenterFrequencySets",
        "HasSetCenterFrequency",
        "CenterFrequencySetsSet")
    BasebandSampleRate = _prop(
        "BasebandSampleRate", 11,
        "NumBasebandSampleRateSets",
        "HasSetBasebandSampleRate",
        "BasebandSampleRateSetsSet")
    Gain = _prop(
        "Gain", 12,
        "NumGainSets",
        "HasSetGain",
        "GainSetsSet")
    SamplesPerFrame = _prop(
        "SamplesPerFrame", 13,
        "NumSamplesPerFrameSets",
        "HasSetSamplesPerFrame",
        "SamplesPerFrameSetsSet")
    OutputDataType = _prop(
        "OutputDataType", 14,
        "NumOutputDataTypeSets",
        "HasSetOutputDataType", "OutputDataTypeSetsSet")
    ShowAdvancedProperties = _prop(
        "ShowAdvancedProperties", 15,
        "NumShowAdvancedSets",
        "HasSetShowAdvancedProperties",
        "ShowAdvancedSetsSet")
    FrequencyCorrection = _prop(
        "FrequencyCorrection", 16,
        "NumFrequencyCorrectionSets",
        "HasSetFrequencyCorrection",
        "FrequencyCorrectionSetsSet")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "RadioID": (
            RadioID,
            "RadioID\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شناسهٔ رادیو بر سخت‌افزار نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=RadioID('tgt958a',2);"
            " s=h.NumRadioIDSets;", (2, 1)),
        "CenterFrequency": (
            CenterFrequency,
            "CenterFrequency\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فرکانس مرکزی بر رادیو نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=CenterFrequency('tgt958bb',2);"
            " s=h.NumCenterFrequencySets;", (2, 1)),
        "BasebandSampleRate": (
            BasebandSampleRate,
            "BasebandSampleRate\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نرخ نمونه‌برداری بیس‌باند بر رادیو نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=BasebandSampleRate('tgt958ccc',2);"
            " s=h.NumBasebandSampleRateSets;", (2, 1)),
        "Gain": (
            Gain,
            "Gain\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ بهره بر رادیو نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=Gain('tgt958dddd',2);"
            " s=h.NumGainSets;", (2, 1)),
        "SamplesPerFrame": (
            SamplesPerFrame,
            "SamplesPerFrame\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شمار نمونهٔ فریم بر گیرنده نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=SamplesPerFrame('tgt958eeeee',2);"
            " s=h.NumSamplesPerFrameSets;", (2, 1)),
        "OutputDataType": (
            OutputDataType,
            "OutputDataType\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نوع دادهٔ خروجی بر گیرنده نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=OutputDataType('tgt958ffffff',2);"
            " s=h.NumOutputDataTypeSets;", (2, 1)),
        "ShowAdvancedProperties": (
            ShowAdvancedProperties,
            "ShowAdvancedProperties\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ویژگی پیشرفته‌ای گشوده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ShowAdvancedProperties('tgt958ggggggg',2);"
            " s=h.NumShowAdvancedSets;", (2, 1)),
        "FrequencyCorrection": (
            FrequencyCorrection,
            "FrequencyCorrection\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تصحیح فرکانس بر رادیو نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=FrequencyCorrection('tgt958hhhhhhhh',2);"
            " s=h.NumFrequencyCorrectionSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
