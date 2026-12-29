# -*- coding: utf-8 -*-
"""گام ۸۶۲ — سازگاری MATLAB Support Package for
LEGO MINDSTORMS EV3 Hardware (لاین ۱): نقص‌های D1 تا
D8 گام ۸۵۹ (fuzz859-fa.md). ثبت با glob خودکار
ext_compat* پس از ext_fuzz859؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۵۹ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و
Dim1 و Dim2 و TotalParams و چک‌سام و Stored و
NumModels و NumType و صفرهای Launched و Connected و
Simulated) بی‌تغییر ماند و فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۸۵۹ ماند (دو
بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks، هشت‌تای نخست از
سیزده نام ماندهٔ گام ۸۵۹: writeLCD و clearLCD و
readButton و writeStatusLight و readColor و
readLightIntensity و readRotationAngle و
readRotationRate؛ غیبت هر سیزده نام پیش از ساخت در
برابر mr.BUILTINS با جمع کل ۶۶۴۴ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است. پنج نام مستند دیگر در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند: resetRotationAngle
و readBeaconProximity و readBeaconButton و
readRotation و resetRotation.
منابع رسمی (از کاتالوگ گام ۸۵۹، خوانده‌شده
۲۰۲۶-۱۲-۲۸): صفحهٔ legoev3 در
https://uk.mathworks.com/help/matlab/supportpkg/legoev3.html
و صفحهٔ نمای کلی بسته در
https://www.mathworks.com/help/matlab/legomindstormsev3io.html
و صفحهٔ حسگر رنگ در
https://www.mathworks.com/help/matlab/legomindstormsev3io-color-sensors.html
و صفحهٔ حسگر ژیروسکوپی در
https://www.mathworks.com/help/matlab/legomindstormsev3io-touch-sensors-1.html
overrideها ۸ تاست: هر ۸ نام گام ۸۵۹.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ آجری متصل نمی‌شود، هیچ موتوری نمی‌چرخد،
هیچ حسگری خوانده نمی‌شود، هیچ مقداری از حسگر تماس
خوانده نمی‌شود، هیچ نوشته‌ای روی LCD نوشته یا پاک
نمی‌شود، هیچ دکمه‌ای خوانده نمی‌شود، هیچ چراغ
وضعیتی نوشته نمی‌شود و هیچ رنگ و شدت نور و زاویه و
نرخ چرخشی خوانده نمی‌شود و هیچ سخت‌افزاری در کار
نیست و HasHardware صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (LightValue و شمارهای طول نام
و رکورد از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۵۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال آجر مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: legoev3 میدان HasBrick صفرِ صادقانه و
شمار واقعیِ ورودی NumBricks و نشاندن در رجیستری
سازگاری را دارد؛ آجری متصل نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D3 نیمه‌بسته: motor میدان HasMotor صفرِ صادقانه و
شمار واقعیِ ورودی NumMotors و نشاندن سازگاری را
دارد؛ موتوری نمی‌چرخد و Connected صفر ماند و سنجاق
ماند.
D4 نیمه‌بسته: touchSensor و irSensor و gyroSensor و
colorSensor و sonicSensor میدان‌های HasTouchSensor و
HasIRSensor و HasGyroSensor و HasColorSensor و
HasSonicSensor صفرِ صادقانه و شمار واقعیِ ورودی
NumSensors و نشاندن سازگاری را دارند؛ حسگری خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: readTouch میدان HasTouchValue صفرِ
صادقانه و شمار واقعیِ ورودی NumReads و نشاندن
سازگاری را دارد؛ مقدار حسگر تماس خوانده نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: اشیای حسگر میدان‌های Has*Sensor صفرِ
صادقانه و شمار واقعیِ ورودی NumSensors و نشاندن
سازگاری را دارند؛ مقدار واقعی‌ای برنمی‌گردانند و
Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ اشیای مستند
نوع اتصال یا شیء آجر و درگاه نمی‌گیرند و Launched
صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ پنج نام مستند دیگر
(resetRotationAngle و readBeaconProximity و
readBeaconButton و readRotation و resetRotation) در
ماندهٔ برچسب‌خورده ماندند و ساخته نشدند و هیچ آجر
یا موتور یا حسگر واقعی‌ای شبیه‌سازی نمی‌شود و
Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (writeLCD فقط نام آجر و شمار خط
می‌گیرد و نوشته‌ای روی LCD نوشته نمی‌شود؛ clearLCD
فقط نام آجر و شمار پاک‌کردن می‌گیرد و LCDای پاک
نمی‌شود؛ readButton فقط نام آجر و شمار دکمه می‌گیرد
و دکمه‌ای خوانده نمی‌شود؛ writeStatusLight فقط نام
آجر و مقدار چراغ می‌گیرد و چراغی نوشته نمی‌شود؛
readColor فقط نام آجر و شمار خوانش می‌گیرد و رنگی
خوانده نمی‌شود؛ readLightIntensity فقط نام آجر و
شمار خوانش می‌گیرد و شدت نوری خوانده نمی‌شود؛
readRotationAngle فقط نام آجر و شمار خوانش می‌گیرد و
زاویه‌ای خوانده نمی‌شود؛ readRotationRate فقط نام
آجر و شمار خوانش می‌گیرد و نرخی خوانده نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای
ورودی، و میدان‌های شبیه‌سازی Message و Kind و Mode
و Engine و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasHardware و
HasBrick و NumBricks و HasMotor و NumMotors و
HasTouchSensor و HasIRSensor و HasGyroSensor و
HasColorSensor و HasSonicSensor و NumSensors و
HasTouchValue و NumReads و BrickNameLength و
NumLines و HasLCD و LCDWritten و LCDCleared و
NumClears و NumButtons و HasButton و ButtonsRead و
LightValue و HasStatusLight و StatusLightWritten و
HasColorValue و ColorsRead و HasLightIntensity و
IntensitiesRead و HasRotationAngle و AnglesRead و
HasRotationRate و RatesRead و TotalParams نام‌های
تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = ("MATLAB Support Package for LEGO "
           "MINDSTORMS EV3 Hardware")
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no LEGO MINDSTORMS EV3 engine is "
                 "available; no brick was connected, "
                 "no motor turned, no sensor was "
                 "read, no touch value was read, no "
                 "LCD text was written or cleared, "
                 "no button was read, no status "
                 "light was written and no color, "
                 "light intensity, rotation angle or "
                 "rotation rate was read and no "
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
        "legoev3": "legoev3",
        "motor": "motor",
        "touchSensor": "touchSensor",
        "irSensor": "irSensor",
        "gyroSensor": "gyroSensor",
        "colorSensor": "colorSensor",
        "sonicSensor": "sonicSensor",
        "readTouch": "readTouch",
    }
    MODE = {
        "legoev3": "Connect",
        "motor": "Connect",
        "touchSensor": "Connect",
        "irSensor": "Connect",
        "gyroSensor": "Connect",
        "colorSensor": "Connect",
        "sonicSensor": "Connect",
        "readTouch": "Read",
    }
    ENGINE = {nm: "LEGOEV3" for nm in KIND}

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
                "HasHardware": sc(0)}
            if name == "legoev3":
                extra["HasBrick"] = sc(0)
                extra["NumBricks"] = sc(dim1)
            elif name == "motor":
                extra["HasMotor"] = sc(0)
                extra["NumMotors"] = sc(dim1)
            elif name == "touchSensor":
                extra["HasTouchSensor"] = sc(0)
                extra["NumSensors"] = sc(dim1)
            elif name == "irSensor":
                extra["HasIRSensor"] = sc(0)
                extra["NumSensors"] = sc(dim1)
            elif name == "gyroSensor":
                extra["HasGyroSensor"] = sc(0)
                extra["NumSensors"] = sc(dim1)
            elif name == "colorSensor":
                extra["HasColorSensor"] = sc(0)
                extra["NumSensors"] = sc(dim1)
            elif name == "sonicSensor":
                extra["HasSonicSensor"] = sc(0)
                extra["NumSensors"] = sc(dim1)
            else:
                extra["HasTouchValue"] = sc(0)
                extra["NumReads"] = sc(dim1)
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "LEGOEV3",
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

    def writeLCD(it, a):
        name = "writeLCD"
        if len(a) != 2:
            err(name, "brickName و NumLines لازم است")
        brick = text(name, a[0], "brickName")
        count = posint(name, a[1], "NumLines", 0)
        return _new(
            name, 9, "WriteLCD", len(brick), count,
            len(a), len(a), [brick], 0,
            {"BrickNameLength": sc(len(brick)),
             "NumLines": sc(count),
             "HasLCD": sc(0),
             "LCDWritten": sc(0)})

    def clearLCD(it, a):
        name = "clearLCD"
        if len(a) != 2:
            err(name, "brickName و NumClears لازم است")
        brick = text(name, a[0], "brickName")
        count = posint(name, a[1], "NumClears", 0)
        return _new(
            name, 10, "ClearLCD", len(brick), count,
            len(a), len(a), [brick], 0,
            {"BrickNameLength": sc(len(brick)),
             "NumClears": sc(count),
             "HasLCD": sc(0),
             "LCDCleared": sc(0)})

    def readButton(it, a):
        name = "readButton"
        if len(a) != 2:
            err(name, "brickName و NumButtons لازم است")
        brick = text(name, a[0], "brickName")
        count = posint(name, a[1], "NumButtons", 0)
        return _new(
            name, 11, "ReadButton", len(brick), count,
            len(a), len(a), [brick], 0,
            {"BrickNameLength": sc(len(brick)),
             "NumButtons": sc(count),
             "HasButton": sc(0),
             "ButtonsRead": sc(0)})

    def writeStatusLight(it, a):
        name = "writeStatusLight"
        if len(a) != 2:
            err(name, "brickName و LightValue لازم است")
        brick = text(name, a[0], "brickName")
        value = scalar(name, a[1], "LightValue")
        if value < 0 or value > 1:
            err(name, "LightValue میان صفر و یک "
                      "لازم است")
        return _new(
            name, 12, "WriteStatusLight", len(brick),
            value, 2, len(a), [brick], 0,
            {"BrickNameLength": sc(len(brick)),
             "LightValue": sc(value),
             "HasStatusLight": sc(0),
             "StatusLightWritten": sc(0)})

    def readColor(it, a):
        name = "readColor"
        if len(a) != 2:
            err(name, "brickName و NumReads لازم است")
        brick = text(name, a[0], "brickName")
        count = posint(name, a[1], "NumReads", 0)
        return _new(
            name, 13, "ReadColor", len(brick), count,
            len(a), len(a), [brick], 0,
            {"BrickNameLength": sc(len(brick)),
             "NumReads": sc(count),
             "HasColorValue": sc(0),
             "ColorsRead": sc(0)})

    def readLightIntensity(it, a):
        name = "readLightIntensity"
        if len(a) != 2:
            err(name, "brickName و NumReads لازم است")
        brick = text(name, a[0], "brickName")
        count = posint(name, a[1], "NumReads", 0)
        return _new(
            name, 14, "ReadLightIntensity", len(brick),
            count, len(a), len(a), [brick], 0,
            {"BrickNameLength": sc(len(brick)),
             "NumReads": sc(count),
             "HasLightIntensity": sc(0),
             "IntensitiesRead": sc(0)})

    def readRotationAngle(it, a):
        name = "readRotationAngle"
        if len(a) != 2:
            err(name, "brickName و NumReads لازم است")
        brick = text(name, a[0], "brickName")
        count = posint(name, a[1], "NumReads", 0)
        return _new(
            name, 15, "ReadRotationAngle", len(brick),
            count, len(a), len(a), [brick], 0,
            {"BrickNameLength": sc(len(brick)),
             "NumReads": sc(count),
             "HasRotationAngle": sc(0),
             "AnglesRead": sc(0)})

    def readRotationRate(it, a):
        name = "readRotationRate"
        if len(a) != 2:
            err(name, "brickName و NumReads لازم است")
        brick = text(name, a[0], "brickName")
        count = posint(name, a[1], "NumReads", 0)
        return _new(
            name, 16, "ReadRotationRate", len(brick),
            count, len(a), len(a), [brick], 0,
            {"BrickNameLength": sc(len(brick)),
             "NumReads": sc(count),
             "HasRotationRate": sc(0),
             "RatesRead": sc(0)})

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "writeLCD": (
            writeLCD,
            "writeLCD\nنشاندن تحلیلی نام آجر در "
            "رجیستری سازگاری؛ نوشته‌ای روی LCD نوشته "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=writeLCD('brick862a',3);"
            " s=h.BrickNameLength;", (2, 1)),
        "clearLCD": (
            clearLCD,
            "clearLCD\nنشاندن تحلیلی نام آجر در "
            "رجیستری سازگاری؛ LCDای پاک "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=clearLCD('brick862b',1);"
            " s=h.NumClears;", (2, 1)),
        "readButton": (
            readButton,
            "readButton\nنشاندن تحلیلی نام آجر در "
            "رجیستری سازگاری؛ دکمه‌ای خوانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=readButton('brick862c',2);"
            " s=h.NumButtons;", (2, 1)),
        "writeStatusLight": (
            writeStatusLight,
            "writeStatusLight\nنشاندن تحلیلی نام آجر و "
            "مقدار چراغ در رجیستری سازگاری؛ چراغی "
            "نوشته نمی‌شود و Connected صفر است.\n"
            "مثال: h=writeStatusLight('brick862d',1);"
            " s=h.LightValue;", (2, 1)),
        "readColor": (
            readColor,
            "readColor\nنشاندن تحلیلی نام آجر در "
            "رجیستری سازگاری؛ رنگی خوانده "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=readColor('brick862e',2);"
            " s=h.NumReads;", (2, 1)),
        "readLightIntensity": (
            readLightIntensity,
            "readLightIntensity\nنشاندن تحلیلی نام آجر "
            "در رجیستری سازگاری؛ شدت نوری خوانده "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=readLightIntensity('brick862f',2);"
            " s=h.NumReads;", (2, 1)),
        "readRotationAngle": (
            readRotationAngle,
            "readRotationAngle\nنشاندن تحلیلی نام آجر در "
            "رجیستری سازگاری؛ زاویه‌ای خوانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=readRotationAngle('brick862g',2);"
            " s=h.NumReads;", (2, 1)),
        "readRotationRate": (
            readRotationRate,
            "readRotationRate\nنشاندن تحلیلی نام آجر در "
            "رجیستری سازگاری؛ نرخی خوانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=readRotationRate('brick862h',1);"
            " s=h.NumReads;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
