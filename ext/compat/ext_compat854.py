# -*- coding: utf-8 -*-
"""گام ۸۵۴ — سازگاری Wireless Testbench (لاین ۱):
نقص‌های D1 تا D8 گام ۸۵۱ (fuzz851-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz851؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۵۱ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۵۱ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks، هشت‌تای نخست از
هفده نام ماندهٔ گام ۸۵۱: captureOutputs و
isCapturing و getRadioTime و referenceLockedStatus و
hasGPSDO و gpsLockedStatus و setTimeNextPPS و usrp؛
غیبت هر هفده نام پیش از ساخت در برابر mr.BUILTINS با
جمع کل ۶۶۱۲ راستی‌آزمایی شد و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است. نه نام
مستند دیگر در ماندهٔ برچسب‌خورده ماندند و ساخته
نشدند: plotThreshold و plotDetectionSignals و
loLockedStatus و getTimeLastPPS و getGPSTime و
getGPSNMEA و setCommandTime و getCommandTime و
clearCommandTime.
منابع رسمی (از کاتالوگ گام ۸۵۱، خوانده‌شده
۲۰۲۶-۱۲-۲۸): صفحهٔ basebandTransceiver در
https://fr.mathworks.com/help/wireless-testbench/ref/basebandtransceiver.html
و صفحهٔ preambleDetector در
https://uk.mathworks.com/help/wireless-testbench/ref/preambledetector.html
و صفحهٔ هم‌زمان‌سازی عملیات در
https://www.mathworks.com/help/wireless-testbench/ug/time-synchronize-operations.html
overrideها ۸ تاست: هر ۸ نام گام ۸۵۱.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ رادیویی پیکربندی نمی‌شود، هیچ موج IQ
ارسال یا ضبط نمی‌شود، هیچ آشکارسازی رخ نمی‌دهد و
هیچ شیء wt.radio.* ساخته نمی‌شود و هیچ سخت‌افزاری
در کار نیست و HasRadio و HasIQStream صفرند.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (PPSOffset و شمارهای طول نام
و رکورد از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۵۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء برنامهٔ پیکربندی‌کنندهٔ رادیوی SDR مستند و
Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: basebandTransceiver میدان
HasTransceiver صفرِ صادقانه و شمار واقعیِ ورودی
NumRadios و نشاندن در رجیستری سازگاری را دارد؛
رادیویی فرستنده‌گیرندهٔ باندپایه پیکربندی نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: basebandTransmitter و
basebandReceiver میدان‌های HasTransmitter و
HasReceiver صفرِ صادقانه و شمار واقعیِ ورودی
NumSamples و نشاندن سازگاری را دارند؛ موج IQ ارسال
یا ضبط نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: preambleDetector و energyDetector
میدان‌های HasPreambleDetector و HasEnergyDetector
صفرِ صادقانه و شمار واقعیِ ورودی NumSamples و
نشاندن سازگاری را دارند؛ آشکارسازی و ضبط سیگنالی رخ
نمی‌دهد و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: radioConfigurations میدان
HasRadioConfig صفرِ صادقانه و شمار واقعیِ ورودی
NumConfigurations و نشاندن سازگاری را دارد؛
پیکربندی ذخیره‌شدهٔ رادیویی فهرست نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: stopTransmission و stopCapture
میدان‌های HasTransmission و HasCapture صفرِ
صادقانه و شمار واقعیِ ورودی NumStops و نشاندن
سازگاری را دارند؛ ارسال یا ضبط واقعی‌ای متوقف
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ اشیای مستند
نام پیکربندی رادیو و ویژگی‌های نام‌ـ‌مقدار نمی‌گیرند
و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ نه نام مستند دیگر
(plotThreshold و plotDetectionSignals و
loLockedStatus و getTimeLastPPS و getGPSTime و
getGPSNMEA و setCommandTime و getCommandTime و
clearCommandTime) و کلاس‌های wt.radio.* در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ رادیو یا موج
یا آشکارسازی واقعی‌ای شبیه‌سازی نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (captureOutputs فقط نام رادیو و شمار
خروجی می‌گیرد و خروجی‌ای برگردانده نمی‌شود؛
isCapturing فقط نام رادیو و شمار کانال می‌گیرد و
وضعیت ضبطی برگردانده نمی‌شود؛ getRadioTime فقط نام
رادیو و شمار نمونه می‌گیرد و زمان رادیویی برگردانده
نمی‌شود؛ referenceLockedStatus فقط نام رادیو و شمار
بررسی می‌گیرد و وضعیت قفل مرجعی برگردانده نمی‌شود؛
hasGPSDO فقط نام رادیو و شمار دستگاه می‌گیرد و
حضور GPSDO برگردانده نمی‌شود؛ gpsLockedStatus فقط
نام رادیو و شمار بررسی می‌گیرد و وضعیت قفل GPS
برگردانده نمی‌شود؛ setTimeNextPPS فقط نام رادیو و
آفست PPS می‌گیرد و زمانی ست نمی‌شود؛ usrp فقط نام
رادیو و شمار رادیو می‌گیرد و دستگاهی برگردانده
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatModel و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasRadio و HasIQStream و
HasTransceiver و NumRadios و HasTransmitter و
HasReceiver و NumSamples و HasPreambleDetector و
HasEnergyDetector و HasRadioConfig و
NumConfigurations و HasTransmission و HasCapture و
NumStops و RadioNameLength و NumOutputs و
HasCaptureOutputs و OutputsReturned و NumChannels و
IsCapturing و HasCaptureState و RadioTimeSeconds و
HasRadioTime و NumChecks و ReferenceLocked و
HasReferenceLock و NumDevices و GPSDOAvailable و
HasGPSDOCheck و GPSLocked و HasGPSLock و PPSOffset
و TimeSet و HasPPSTime و HasUSRPDevice و
DevicesReturned و TotalParams نام‌های تازه. هیچ
معنای ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته
نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Wireless Testbench"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Wireless Testbench engine is "
                 "available; no radio was configured, "
                 "no IQ waveform was transmitted or "
                 "captured, no detection happened, no "
                 "wt.radio.* object was built and no "
                 "hardware ran")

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
        "basebandTransceiver": "basebandTransceiver",
        "basebandTransmitter": "basebandTransmitter",
        "basebandReceiver": "basebandReceiver",
        "preambleDetector": "preambleDetector",
        "energyDetector": "energyDetector",
        "radioConfigurations": "radioConfigurations",
        "stopTransmission": "stopTransmission",
        "stopCapture": "stopCapture",
    }
    MODE = {
        "basebandTransceiver": "Configure",
        "basebandTransmitter": "Configure",
        "basebandReceiver": "Configure",
        "preambleDetector": "Detect",
        "energyDetector": "Detect",
        "radioConfigurations": "Query",
        "stopTransmission": "Stop",
        "stopCapture": "Stop",
    }
    ENGINE = {nm: "WirelessTestbench" for nm in KIND}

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
            extra = {
                "Message": NO_ENGINE,
                "Kind": KIND[name],
                "Mode": MODE[name],
                "Engine": ENGINE[name],
                "HasCompatModel": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasRadio": sc(0),
                "HasIQStream": sc(0)}
            if name == "basebandTransceiver":
                extra["HasTransceiver"] = sc(0)
                extra["NumRadios"] = sc(dim1)
            elif name == "basebandTransmitter":
                extra["HasTransmitter"] = sc(0)
                extra["NumSamples"] = sc(dim1)
            elif name == "basebandReceiver":
                extra["HasReceiver"] = sc(0)
                extra["NumSamples"] = sc(dim1)
            elif name == "preambleDetector":
                extra["HasPreambleDetector"] = sc(0)
                extra["NumSamples"] = sc(dim1)
            elif name == "energyDetector":
                extra["HasEnergyDetector"] = sc(0)
                extra["NumSamples"] = sc(dim1)
            elif name == "radioConfigurations":
                extra["HasRadioConfig"] = sc(0)
                extra["NumConfigurations"] = sc(dim1)
            elif name == "stopTransmission":
                extra["HasTransmission"] = sc(0)
                extra["NumStops"] = sc(dim1)
            else:
                extra["HasCapture"] = sc(0)
                extra["NumStops"] = sc(dim1)
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "WirelessTestbench",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatModel": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasRadio": sc(0),
            "HasIQStream": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def captureOutputs(it, a):
        name = "captureOutputs"
        if len(a) != 2:
            err(name, "radioName و NumOutputs لازم است")
        radio = text(name, a[0], "radioName")
        count = posint(name, a[1], "NumOutputs", 0)
        return _new(
            name, 9, "CaptureOutputs", len(radio), count,
            len(a), len(a), [radio], 0,
            {"RadioNameLength": sc(len(radio)),
             "NumOutputs": sc(count),
             "HasCaptureOutputs": sc(0),
             "OutputsReturned": sc(0)})

    def isCapturing(it, a):
        name = "isCapturing"
        if len(a) != 2:
            err(name, "radioName و NumChannels لازم است")
        radio = text(name, a[0], "radioName")
        count = posint(name, a[1], "NumChannels", 1)
        return _new(
            name, 10, "IsCapturing", len(radio), count,
            len(a), len(a), [radio], 0,
            {"RadioNameLength": sc(len(radio)),
             "NumChannels": sc(count),
             "IsCapturing": sc(0),
             "HasCaptureState": sc(0)})

    def getRadioTime(it, a):
        name = "getRadioTime"
        if len(a) != 2:
            err(name, "radioName و NumSamples لازم است")
        radio = text(name, a[0], "radioName")
        count = posint(name, a[1], "NumSamples", 0)
        return _new(
            name, 11, "GetRadioTime", len(radio), count,
            len(a), len(a), [radio], 0,
            {"RadioNameLength": sc(len(radio)),
             "NumSamples": sc(count),
             "RadioTimeSeconds": sc(0),
             "HasRadioTime": sc(0)})

    def referenceLockedStatus(it, a):
        name = "referenceLockedStatus"
        if len(a) != 2:
            err(name, "radioName و NumChecks لازم است")
        radio = text(name, a[0], "radioName")
        count = posint(name, a[1], "NumChecks", 0)
        return _new(
            name, 12, "ReferenceLockedStatus",
            len(radio), count, len(a), len(a), [radio], 0,
            {"RadioNameLength": sc(len(radio)),
             "NumChecks": sc(count),
             "ReferenceLocked": sc(0),
             "HasReferenceLock": sc(0)})

    def hasGPSDO(it, a):
        name = "hasGPSDO"
        if len(a) != 2:
            err(name, "radioName و NumDevices لازم است")
        radio = text(name, a[0], "radioName")
        count = posint(name, a[1], "NumDevices", 0)
        return _new(
            name, 13, "HasGPSDO", len(radio), count,
            len(a), len(a), [radio], 0,
            {"RadioNameLength": sc(len(radio)),
             "NumDevices": sc(count),
             "GPSDOAvailable": sc(0),
             "HasGPSDOCheck": sc(0)})

    def gpsLockedStatus(it, a):
        name = "gpsLockedStatus"
        if len(a) != 2:
            err(name, "radioName و NumChecks لازم است")
        radio = text(name, a[0], "radioName")
        count = posint(name, a[1], "NumChecks", 0)
        return _new(
            name, 14, "GPSLockedStatus", len(radio),
            count, len(a), len(a), [radio], 0,
            {"RadioNameLength": sc(len(radio)),
             "NumChecks": sc(count),
             "GPSLocked": sc(0),
             "HasGPSLock": sc(0)})

    def setTimeNextPPS(it, a):
        name = "setTimeNextPPS"
        if len(a) != 2:
            err(name, "radioName و PPSOffset لازم است")
        radio = text(name, a[0], "radioName")
        offset = scalar(name, a[1], "PPSOffset")
        if offset < 0 or offset >= 1:
            err(name, "PPSOffset میان صفر و یک "
                      "لازم است")
        return _new(
            name, 15, "SetTimeNextPPS", len(radio),
            offset, 2, len(a), [radio], 0,
            {"RadioNameLength": sc(len(radio)),
             "PPSOffset": sc(offset),
             "TimeSet": sc(0),
             "HasPPSTime": sc(0)})

    def usrp(it, a):
        name = "usrp"
        if len(a) != 2:
            err(name, "radioName و NumRadios لازم است")
        radio = text(name, a[0], "radioName")
        count = posint(name, a[1], "NumRadios", 1)
        return _new(
            name, 16, "USRP", len(radio), count,
            len(a), len(a), [radio], 0,
            {"RadioNameLength": sc(len(radio)),
             "NumRadios": sc(count),
             "HasUSRPDevice": sc(0),
             "DevicesReturned": sc(0)})

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "captureOutputs": (
            captureOutputs,
            "captureOutputs\nنشاندن تحلیلی نام رادیو در "
            "رجیستری سازگاری؛ خروجی‌ای برگردانده "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=captureOutputs('radio854a',3);"
            " s=h.RadioNameLength;", (2, 1)),
        "isCapturing": (
            isCapturing,
            "isCapturing\nنشاندن تحلیلی نام رادیو در "
            "رجیستری سازگاری؛ وضعیت ضبطی برگردانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=isCapturing('radio854b',2);"
            " s=h.NumChannels;", (2, 1)),
        "getRadioTime": (
            getRadioTime,
            "getRadioTime\nنشاندن تحلیلی نام رادیو در "
            "رجیستری سازگاری؛ زمان رادیویی برگردانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=getRadioTime('radio854c',2);"
            " s=h.NumSamples;", (2, 1)),
        "referenceLockedStatus": (
            referenceLockedStatus,
            "referenceLockedStatus\nنشاندن تحلیلی نام "
            "رادیو در رجیستری سازگاری؛ وضعیت قفل مرجعی "
            "برگردانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=referenceLockedStatus"
            "('radio854d',2); s=h.NumChecks;", (2, 1)),
        "hasGPSDO": (
            hasGPSDO,
            "hasGPSDO\nنشاندن تحلیلی نام رادیو در "
            "رجیستری سازگاری؛ حضور GPSDO برگردانده "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=hasGPSDO('radio854e',1);"
            " s=h.NumDevices;", (2, 1)),
        "gpsLockedStatus": (
            gpsLockedStatus,
            "gpsLockedStatus\nنشاندن تحلیلی نام رادیو "
            "در رجیستری سازگاری؛ وضعیت قفل GPS "
            "برگردانده نمی‌شود و Launched صفر است.\n"
            "مثال: h=gpsLockedStatus('radio854f',2);"
            " s=h.NumChecks;", (2, 1)),
        "setTimeNextPPS": (
            setTimeNextPPS,
            "setTimeNextPPS\nنشاندن تحلیلی نام رادیو و "
            "آفست PPS در رجیستری سازگاری؛ زمانی ست "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=setTimeNextPPS('radio854g',0.5);"
            " s=h.PPSOffset;", (2, 1)),
        "usrp": (
            usrp,
            "usrp\nنشاندن تحلیلی نام رادیو در رجیستری "
            "سازگاری؛ دستگاهی برگردانده نمی‌شود و "
            "Connected صفر است.\n"
            "مثال: h=usrp('radio854h',1);"
            " s=h.NumRadios;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
