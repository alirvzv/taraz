# -*- coding: utf-8 -*-
"""گام ۸۵۸ — سازگاری MATLAB Support Package for
Raspberry Pi Hardware (لاین ۱): نقص‌های D1 تا D8 گام
۸۵۵ (fuzz855-fa.md). ثبت با glob خودکار ext_compat*
پس از ext_fuzz855؛ mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد (فقط کتابخانهٔ استاندارد پایتون و numpy
موجود). سبد فازینگ گام ۸۵۵ عیناً حفظ می‌شود: هر مقدار
آن سبد (کد نوع و شمار آرگومان و Dim1 و Dim2 و
TotalParams و چک‌سام و Stored و NumModels و NumType و
صفرهای Launched و Connected و Simulated) بی‌تغییر ماند
و فقط رفتار واقعیِ قابل‌سنجش و میدان‌های صادقانه
افزوده شد؛ شمار آرگومان هر هشت override نیز عین گام
۸۵۵ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks، هشت‌تای نخست از
پانزده نام ماندهٔ گام ۸۵۵: showPins و writeLED و
showLEDs و system و openShell و getFile و putFile و
deleteFile؛ غیبت هر پانزده نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۶۲۸ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است. هفت نام مستند دیگر در ماندهٔ برچسب‌خورده ماندند و
ساخته نشدند: enableCAN و disableCAN و snapshot و
readJoystick و displayImage و writePixel و
clearLEDMatrix.
منابع رسمی (از کاتالوگ گام ۸۵۵، خوانده‌شده
۲۰۲۶-۱۲-۲۸): صفحهٔ raspi در
https://www.mathworks.com/help/raspberrypi/ref/raspi.html
و یادداشت‌های انتشار بسته در
https://in.mathworks.com/help/releases/r2022b/pdf_doc/supportpkg/raspberrypiio/rn.pdf
و صفحهٔ spidev در
https://ch.mathworks.com/help/matlab/supportpkg/spidev.html
و صفحهٔ نمای کلی بسته در
https://www.mathworks.com/help/releases/R2023a/supportpkg/raspberrypiio/index.html
overrideها ۸ تاست: هر ۸ نام گام ۸۵۵.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ بردی متصل نمی‌شود، هیچ داده‌ای از گذرگاه
I2C و SPI و سریال جابه‌جا نمی‌شود، هیچ تصویری گرفته
نمی‌شود، هیچ حسگری خوانده نمی‌شود، هیچ پینی نمایش
داده نمی‌شود، هیچ LEDای نوشته نمی‌شود، هیچ فرمانی روی
برد اجرا نمی‌شود، هیچ پوسته‌ای باز نمی‌شود و هیچ
فایلی منتقل یا حذف نمی‌شود و هیچ سخت‌افزاری در کار
نیست و HasHardware و HasBus صفرند.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (LEDValue و شمارهای طول نام و
رکورد از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۵۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال برد مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: raspi میدان HasBoard صفرِ صادقانه و
شمار واقعیِ ورودی NumBoards و نشاندن در رجیستری
سازگاری را دارد؛ بردی متصل نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D3 نیمه‌بسته: i2cdev و spidev و serialdev میدان‌های
HasI2CDevice و HasSPIDevice و HasSerialDevice صفرِ
صادقانه و شمار واقعیِ ورودی NumDevices و نشاندن
سازگاری را دارند؛ داده‌ای از گذرگاه جابه‌جا نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: cameraboard و webcam میدان‌های
HasCameraBoard و HasWebcam صفرِ صادقانه و شمار
واقعیِ ورودی NumFrames و نشاندن سازگاری را دارند؛
تصویری گرفته نمی‌شود و Connected صفر ماند و سنجاق
ماند.
D5 نیمه‌بسته: sensehat میدان HasSenseHat صفرِ
صادقانه و شمار واقعیِ ورودی NumSensors و نشاندن
سازگاری را دارد؛ حسگری خوانده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: raspilist میدان HasBoardList صفرِ
صادقانه و شمار واقعیِ ورودی NumBoards و نشاندن
سازگاری را دارد؛ بردی فهرست نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ اشیای مستند
نشانی و نام کاربری و گذرواژه یا شیء raspi و کانال
نمی‌گیرند و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ هفت نام مستند دیگر
(enableCAN و disableCAN و snapshot و readJoystick و
displayImage و writePixel و clearLEDMatrix) در
ماندهٔ برچسب‌خورده ماندند و ساخته نشدند و هیچ برد یا
گذرگاه یا دوربین یا حسگر واقعی‌ای شبیه‌سازی نمی‌شود و
Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (showPins فقط نام برد و شمار پین می‌گیرد
و پینی نمایش داده نمی‌شود؛ writeLED فقط نام برد و
مقدار LED می‌گیرد و LEDای نوشته نمی‌شود؛ showLEDs
فقط نام برد و شمار LED می‌گیرد و LEDای نمایش داده
نمی‌شود؛ system فقط نام برد و شمار فرمان می‌گیرد و
فرمانی اجرا نمی‌شود؛ openShell فقط نام برد و شمار
نشست می‌گیرد و پوسته‌ای باز نمی‌شود؛ getFile فقط نام
برد و شمار فایل می‌گیرد و فایلی دریافت نمی‌شود؛
putFile فقط نام برد و شمار فایل می‌گیرد و فایلی
فرستاده نمی‌شود؛ deleteFile فقط نام برد و شمار فایل
می‌گیرد و فایلی حذف نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasHardware و HasBus و
HasBoard و NumBoards و HasI2CDevice و HasSPIDevice
و HasSerialDevice و NumDevices و HasCameraBoard و
HasWebcam و NumFrames و HasSenseHat و NumSensors و
HasBoardList و BoardNameLength و NumPins و
HasPinMap و PinsShown و LEDValue و HasLED و
LEDWritten و NumLEDs و HasLEDs و LEDsShown و
NumCommands و HasSystemShell و CommandsRun و
NumSessions و HasShell و ShellOpened و NumFiles و
HasFileTransfer و FilesReceived و FilesSent و
HasFileDelete و FilesDeleted و TotalParams نام‌های
تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = ("MATLAB Support Package for "
           "Raspberry Pi Hardware")
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Raspberry Pi engine is "
                 "available; no board was connected, "
                 "no bus data was read or written, "
                 "no image was captured, no sensor "
                 "was read, no pin or LED was shown "
                 "or written, no command or shell "
                 "ran and no file was transferred "
                 "or deleted and no hardware ran")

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
        "raspi": "raspi",
        "i2cdev": "i2cdev",
        "spidev": "spidev",
        "serialdev": "serialdev",
        "cameraboard": "cameraboard",
        "webcam": "webcam",
        "sensehat": "sensehat",
        "raspilist": "raspilist",
    }
    MODE = {
        "raspi": "Connect",
        "i2cdev": "Connect",
        "spidev": "Connect",
        "serialdev": "Connect",
        "cameraboard": "Capture",
        "webcam": "Capture",
        "sensehat": "Sense",
        "raspilist": "Query",
    }
    ENGINE = {nm: "RaspberryPi" for nm in KIND}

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
                "HasHardware": sc(0),
                "HasBus": sc(0)}
            if name == "raspi":
                extra["HasBoard"] = sc(0)
                extra["NumBoards"] = sc(dim1)
            elif name == "i2cdev":
                extra["HasI2CDevice"] = sc(0)
                extra["NumDevices"] = sc(dim1)
            elif name == "spidev":
                extra["HasSPIDevice"] = sc(0)
                extra["NumDevices"] = sc(dim1)
            elif name == "serialdev":
                extra["HasSerialDevice"] = sc(0)
                extra["NumDevices"] = sc(dim1)
            elif name == "cameraboard":
                extra["HasCameraBoard"] = sc(0)
                extra["NumFrames"] = sc(dim1)
            elif name == "webcam":
                extra["HasWebcam"] = sc(0)
                extra["NumFrames"] = sc(dim1)
            elif name == "sensehat":
                extra["HasSenseHat"] = sc(0)
                extra["NumSensors"] = sc(dim1)
            else:
                extra["HasBoardList"] = sc(0)
                extra["NumBoards"] = sc(dim1)
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "RaspberryPi",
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
            "HasBus": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def showPins(it, a):
        name = "showPins"
        if len(a) != 2:
            err(name, "boardName و NumPins لازم است")
        board = text(name, a[0], "boardName")
        count = posint(name, a[1], "NumPins", 0)
        return _new(
            name, 9, "ShowPins", len(board), count,
            len(a), len(a), [board], 0,
            {"BoardNameLength": sc(len(board)),
             "NumPins": sc(count),
             "HasPinMap": sc(0),
             "PinsShown": sc(0)})

    def writeLED(it, a):
        name = "writeLED"
        if len(a) != 2:
            err(name, "boardName و LEDValue لازم است")
        board = text(name, a[0], "boardName")
        value = scalar(name, a[1], "LEDValue")
        if value < 0 or value > 1:
            err(name, "LEDValue میان صفر و یک "
                      "لازم است")
        return _new(
            name, 10, "WriteLED", len(board), value,
            2, len(a), [board], 0,
            {"BoardNameLength": sc(len(board)),
             "LEDValue": sc(value),
             "HasLED": sc(0),
             "LEDWritten": sc(0)})

    def showLEDs(it, a):
        name = "showLEDs"
        if len(a) != 2:
            err(name, "boardName و NumLEDs لازم است")
        board = text(name, a[0], "boardName")
        count = posint(name, a[1], "NumLEDs", 0)
        return _new(
            name, 11, "ShowLEDs", len(board), count,
            len(a), len(a), [board], 0,
            {"BoardNameLength": sc(len(board)),
             "NumLEDs": sc(count),
             "HasLEDs": sc(0),
             "LEDsShown": sc(0)})

    def system(it, a):
        name = "system"
        if len(a) != 2:
            err(name, "boardName و NumCommands لازم است")
        board = text(name, a[0], "boardName")
        count = posint(name, a[1], "NumCommands", 0)
        return _new(
            name, 12, "System", len(board), count,
            len(a), len(a), [board], 0,
            {"BoardNameLength": sc(len(board)),
             "NumCommands": sc(count),
             "HasSystemShell": sc(0),
             "CommandsRun": sc(0)})

    def openShell(it, a):
        name = "openShell"
        if len(a) != 2:
            err(name, "boardName و NumSessions لازم است")
        board = text(name, a[0], "boardName")
        count = posint(name, a[1], "NumSessions", 1)
        return _new(
            name, 13, "OpenShell", len(board), count,
            len(a), len(a), [board], 0,
            {"BoardNameLength": sc(len(board)),
             "NumSessions": sc(count),
             "HasShell": sc(0),
             "ShellOpened": sc(0)})

    def getFile(it, a):
        name = "getFile"
        if len(a) != 2:
            err(name, "boardName و NumFiles لازم است")
        board = text(name, a[0], "boardName")
        count = posint(name, a[1], "NumFiles", 0)
        return _new(
            name, 14, "GetFile", len(board), count,
            len(a), len(a), [board], 0,
            {"BoardNameLength": sc(len(board)),
             "NumFiles": sc(count),
             "HasFileTransfer": sc(0),
             "FilesReceived": sc(0)})

    def putFile(it, a):
        name = "putFile"
        if len(a) != 2:
            err(name, "boardName و NumFiles لازم است")
        board = text(name, a[0], "boardName")
        count = posint(name, a[1], "NumFiles", 0)
        return _new(
            name, 15, "PutFile", len(board), count,
            len(a), len(a), [board], 0,
            {"BoardNameLength": sc(len(board)),
             "NumFiles": sc(count),
             "HasFileTransfer": sc(0),
             "FilesSent": sc(0)})

    def deleteFile(it, a):
        name = "deleteFile"
        if len(a) != 2:
            err(name, "boardName و NumFiles لازم است")
        board = text(name, a[0], "boardName")
        count = posint(name, a[1], "NumFiles", 0)
        return _new(
            name, 16, "DeleteFile", len(board), count,
            len(a), len(a), [board], 0,
            {"BoardNameLength": sc(len(board)),
             "NumFiles": sc(count),
             "HasFileDelete": sc(0),
             "FilesDeleted": sc(0)})

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "showPins": (
            showPins,
            "showPins\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ پینی نمایش داده "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=showPins('board858a',3);"
            " s=h.BoardNameLength;", (2, 1)),
        "writeLED": (
            writeLED,
            "writeLED\nنشاندن تحلیلی نام برد و مقدار "
            "LED در رجیستری سازگاری؛ LEDای نوشته "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=writeLED('board858b',1);"
            " s=h.LEDValue;", (2, 1)),
        "showLEDs": (
            showLEDs,
            "showLEDs\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ LEDای نمایش داده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=showLEDs('board858c',2);"
            " s=h.NumLEDs;", (2, 1)),
        "system": (
            system,
            "system\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ فرمانی اجرا "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=system('board858d',2);"
            " s=h.NumCommands;", (2, 1)),
        "openShell": (
            openShell,
            "openShell\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ پوسته‌ای باز "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=openShell('board858e',1);"
            " s=h.NumSessions;", (2, 1)),
        "getFile": (
            getFile,
            "getFile\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ فایلی دریافت "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=getFile('board858f',2);"
            " s=h.NumFiles;", (2, 1)),
        "putFile": (
            putFile,
            "putFile\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ فایلی فرستاده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=putFile('board858g',2);"
            " s=h.NumFiles;", (2, 1)),
        "deleteFile": (
            deleteFile,
            "deleteFile\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ فایلی حذف "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=deleteFile('board858h',1);"
            " s=h.NumFiles;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
