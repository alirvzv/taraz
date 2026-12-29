# -*- coding: utf-8 -*-
"""گام ۸۷۰ — سازگاری MATLAB Support Package for
Android Sensors (لاین ۱): نقص‌های D1 تا D8 گام ۸۶۷
(fuzz867-fa.md). ثبت با glob خودکار ext_compat* پس از
ext_fuzz867؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد (فقط کتابخانهٔ استاندارد پایتون و numpy موجود).
سبد فازینگ گام ۸۶۷ عیناً حفظ می‌شود: هر مقدار آن سبد
(کد نوع و شمار آرگومان و Dim1 و Dim2 و TotalParams و
چک‌سام و Stored و NumModels و NumType و صفرهای
Launched و Connected و Simulated) بی‌تغییر ماند و فقط
رفتار واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛
شمار آرگومان هر هشت override نیز عین گام ۸۶۷ ماند (دو
بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks: دو نام ماندهٔ گام
۸۶۷ (readMobileSensorData و readAudio) به‌همراه شش
ویژگی مستند شیء mobiledev در صفحات رسمی MathWorks
(AccelerationSensorEnabled و
AngularVelocitySensorEnabled و MagneticSensorEnabled
و OrientationSensorEnabled و PositionSensorEnabled و
Logging)؛ غیبت هر هشت نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۶۷۶ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است. ویژگی‌های مستند دیگر شیء mobiledev در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند: InitialTimestamp و
AvailableCameras و Acceleration و AngularVelocity و
MagneticField و Orientation و Latitude و Longitude.
منابع رسمی (خوانده‌شده ۲۰۲۶-۱۲-۲۸): صفحهٔ گردآوری
دادهٔ حسگر در
https://in.mathworks.com/help/matlabmobile/sensor-data-collection.html
و آموزش جریان دادهٔ حسگر در
https://au.mathworks.com/help/matlabmobile/ug/sensor-data-streaming-tutorial.html
و صفحهٔ readMobileSensorData در
https://www.mathworks.com/help/matlab/ref/readmobilesensordata.html
overrideها ۸ تاست: هر ۸ نام گام ۸۶۷.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ دستگاه اندرویدی متصل نمی‌شود، هیچ حسگری
خوانده نمی‌شود، هیچ لاگی برگردانده یا دور ریخته
نمی‌شود، هیچ دادهٔ حسگر یا صوتی وارد نمی‌شود، هیچ
حسگری فعال نمی‌شود، هیچ لاگ‌گیری‌ای آغاز نمی‌شود و
هیچ سخت‌افزاری در کار نیست و HasHardware صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (مقدار فعال‌سازی و شمارهای طول
نام و رکورد از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۶۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء دستگاه مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: mobiledev و mobiledevlist میدان
HasDevice و HasDeviceList صفرِ صادقانه و شمار واقعیِ
ورودی NumDevices و NumDeviceLists و نشاندن سازگاری
را دارند؛ دستگاهی متصل یا فهرست نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: accellog و angvellog میدان HasAccelLog
و HasAngVelLog صفرِ صادقانه و شمار واقعیِ ورودی
NumAccelLogs و NumAngVelLogs و نشاندن سازگاری را
دارند؛ دادهٔ لاگ‌شده‌ای برنمی‌گردد و Connected صفر
ماند و سنجاق ماند.
D4 نیمه‌بسته: magfieldlog و orientlog میدان
HasMagFieldLog و HasOrientLog صفرِ صادقانه و شمار
واقعیِ ورودی NumMagFieldLogs و NumOrientLogs و
نشاندن سازگاری را دارند؛ دادهٔ لاگ‌شده‌ای برنمی‌گردد
و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: poslog میدان HasPosLog صفرِ صادقانه و
شمار واقعیِ ورودی NumPosLogs و نشاندن سازگاری را
دارد؛ موقعیتی خوانده نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D6 نیمه‌بسته: discardlogs میدان HasDiscard صفرِ
صادقانه و شمار واقعیِ ورودی NumDiscards و نشاندن
سازگاری را دارد؛ لاگی دور ریخته نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ شیء mobiledev
مستند را نمی‌گیرند و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ هشت ویژگی مستند دیگر در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ دستگاه یا
حسگر واقعی‌ای شبیه‌سازی نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (readMobileSensorData و readAudio فقط
نام دستگاه و شمار فایل می‌گیرند و داده‌ای خوانده
نمی‌شود؛ پنج ویژگی SensorEnabled و Logging فقط نام
دستگاه و مقدار صفر یا یک می‌گیرند و حسگری فعال و
لاگ‌گیری‌ای آغاز نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasHardware و HasDevice و
NumDevices و HasDeviceList و NumDeviceLists و
HasAccelLog و NumAccelLogs و HasAngVelLog و
NumAngVelLogs و HasMagFieldLog و NumMagFieldLogs و
HasOrientLog و NumOrientLogs و HasPosLog و NumPosLogs
و HasDiscard و NumDiscards و DeviceNameLength و
NumFiles و HasSensorData و SensorDataRead و
NumAudioFiles و HasAudioData و AudioDataRead و
EnabledValue و HasSensor و SensorsEnabled و
LoggingValue و HasLogging و LoggingStarted و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "MATLAB Support Package for Android Sensors"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Android Sensors engine is "
                 "available; no Android device was "
                 "connected or listed, no sensor was "
                 "read or enabled, no logged data was "
                 "returned, no log was discarded, no "
                 "sensor or audio data was imported, "
                 "no logging was started and no "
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
        "mobiledev": "mobiledev",
        "mobiledevlist": "mobiledevlist",
        "accellog": "accellog",
        "angvellog": "angvellog",
        "magfieldlog": "magfieldlog",
        "orientlog": "orientlog",
        "poslog": "poslog",
        "discardlogs": "discardlogs",
    }
    MODE = {
        "mobiledev": "Connect",
        "mobiledevlist": "List",
        "accellog": "Log",
        "angvellog": "Log",
        "magfieldlog": "Log",
        "orientlog": "Log",
        "poslog": "Log",
        "discardlogs": "Discard",
    }
    ENGINE = {nm: "ANDROID" for nm in KIND}
    SPECIFIC = {
        "mobiledev": ("HasDevice", "NumDevices"),
        "mobiledevlist": ("HasDeviceList",
                          "NumDeviceLists"),
        "accellog": ("HasAccelLog", "NumAccelLogs"),
        "angvellog": ("HasAngVelLog", "NumAngVelLogs"),
        "magfieldlog": ("HasMagFieldLog",
                        "NumMagFieldLogs"),
        "orientlog": ("HasOrientLog", "NumOrientLogs"),
        "poslog": ("HasPosLog", "NumPosLogs"),
        "discardlogs": ("HasDiscard", "NumDiscards"),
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
                "HasCompatModel": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasHardware": sc(0),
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
            "Engine": "ANDROID",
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
            "HasHardware": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def _read(name, code, num_f, has_f, done_f):
        def fn(it, a):
            if len(a) != 2:
                err(name, f"deviceName و {num_f} لازم است")
            device = text(name, a[0], "deviceName")
            count = posint(name, a[1], num_f, 0)
            return _new(
                name, code, name, len(device), count,
                len(a), len(a), [device], 0,
                {"DeviceNameLength": sc(len(device)),
                 num_f: sc(count),
                 has_f: sc(0),
                 done_f: sc(0)})
        return fn

    readMobileSensorData = _read(
        "readMobileSensorData", 9, "NumFiles",
        "HasSensorData", "SensorDataRead")
    readAudio = _read(
        "readAudio", 10, "NumAudioFiles",
        "HasAudioData", "AudioDataRead")

    def _enabled(name, code, value_f, has_f, done_f):
        def fn(it, a):
            if len(a) != 2:
                err(name, f"deviceName و {value_f} لازم است")
            device = text(name, a[0], "deviceName")
            value = posint(name, a[1], value_f, 0)
            if value > 1:
                err(name, f"{value_f} صفر یا یک لازم است")
            return _new(
                name, code, name, len(device), value,
                len(a), len(a), [device], 0,
                {"DeviceNameLength": sc(len(device)),
                 value_f: sc(value),
                 has_f: sc(0),
                 done_f: sc(0)})
        return fn

    AccelerationSensorEnabled = _enabled(
        "AccelerationSensorEnabled", 11, "EnabledValue",
        "HasSensor", "SensorsEnabled")
    AngularVelocitySensorEnabled = _enabled(
        "AngularVelocitySensorEnabled", 12,
        "EnabledValue", "HasSensor", "SensorsEnabled")
    MagneticSensorEnabled = _enabled(
        "MagneticSensorEnabled", 13, "EnabledValue",
        "HasSensor", "SensorsEnabled")
    OrientationSensorEnabled = _enabled(
        "OrientationSensorEnabled", 14, "EnabledValue",
        "HasSensor", "SensorsEnabled")
    PositionSensorEnabled = _enabled(
        "PositionSensorEnabled", 15, "EnabledValue",
        "HasSensor", "SensorsEnabled")
    Logging = _enabled(
        "Logging", 16, "LoggingValue",
        "HasLogging", "LoggingStarted")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "readMobileSensorData": (
            readMobileSensorData,
            "readMobileSensorData\nنشاندن تحلیلی نام "
            "دستگاه در رجیستری سازگاری؛ دادهٔ حسگری "
            "وارد نمی‌شود و Connected صفر است.\n"
            "مثال: h=readMobileSensorData('dev870a',2);"
            " s=h.NumFiles;", (2, 1)),
        "readAudio": (
            readAudio,
            "readAudio\nنشاندن تحلیلی نام دستگاه در "
            "رجیستری سازگاری؛ دادهٔ صوتی خوانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=readAudio('dev870b',2);"
            " s=h.NumAudioFiles;", (2, 1)),
        "AccelerationSensorEnabled": (
            AccelerationSensorEnabled,
            "AccelerationSensorEnabled\nنشاندن تحلیلی "
            "نام دستگاه و مقدار فعال‌سازی در رجیستری "
            "سازگاری؛ حسگری فعال نمی‌شود و Connected "
            "صفر است.\n"
            "مثال: h=AccelerationSensorEnabled"
            "('dev870c',1); s=h.EnabledValue;", (2, 1)),
        "AngularVelocitySensorEnabled": (
            AngularVelocitySensorEnabled,
            "AngularVelocitySensorEnabled\nنشاندن "
            "تحلیلی نام دستگاه و مقدار فعال‌سازی در "
            "رجیستری سازگاری؛ حسگری فعال نمی‌شود و "
            "Connected صفر است.\n"
            "مثال: h=AngularVelocitySensorEnabled"
            "('dev870d',1); s=h.EnabledValue;", (2, 1)),
        "MagneticSensorEnabled": (
            MagneticSensorEnabled,
            "MagneticSensorEnabled\nنشاندن تحلیلی نام "
            "دستگاه و مقدار فعال‌سازی در رجیستری "
            "سازگاری؛ حسگری فعال نمی‌شود و Connected "
            "صفر است.\n"
            "مثال: h=MagneticSensorEnabled('dev870e',1);"
            " s=h.EnabledValue;", (2, 1)),
        "OrientationSensorEnabled": (
            OrientationSensorEnabled,
            "OrientationSensorEnabled\nنشاندن تحلیلی "
            "نام دستگاه و مقدار فعال‌سازی در رجیستری "
            "سازگاری؛ حسگری فعال نمی‌شود و Launched "
            "صفر است.\n"
            "مثال: h=OrientationSensorEnabled"
            "('dev870f',0); s=h.EnabledValue;", (2, 1)),
        "PositionSensorEnabled": (
            PositionSensorEnabled,
            "PositionSensorEnabled\nنشاندن تحلیلی نام "
            "دستگاه و مقدار فعال‌سازی در رجیستری "
            "سازگاری؛ حسگری فعال نمی‌شود و Connected "
            "صفر است.\n"
            "مثال: h=PositionSensorEnabled('dev870g',1);"
            " s=h.EnabledValue;", (2, 1)),
        "Logging": (
            Logging,
            "Logging\nنشاندن تحلیلی نام دستگاه و مقدار "
            "لاگ‌گیری در رجیستری سازگاری؛ لاگ‌گیری‌ای "
            "آغاز نمی‌شود و Connected صفر است.\n"
            "مثال: h=Logging('dev870h',1);"
            " s=h.LoggingValue;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
