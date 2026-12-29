# -*- coding: utf-8 -*-
"""گام ۸۷۴ — سازگاری MATLAB Support Package for
BeagleBone Black Hardware (لاین ۱): نقص‌های D1 تا D8
گام ۸۷۱ (fuzz871-fa.md). ثبت با glob خودکار
ext_compat* پس از ext_fuzz871؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۷۱ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و
Dim1 و Dim2 و TotalParams و چک‌سام و Stored و
NumModels و NumType و صفرهای Launched و Connected
و Simulated) بی‌تغییر ماند و فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۸۷۱ ماند (دو
بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks: نام ماندهٔ گام ۸۷۱
(writeRead) به‌همراه هفت ویژگی مستند شیء beaglebone
در صفحات رسمی MathWorks (BoardName و DeviceAddress
و AvailableDigitalPins و AvailableAnalogPins و
AvailablePWMPins و AvailableI2CBuses و
AvailableSPIChannels)؛ غیبت هر هشت نام پیش از ساخت
در برابر mr.BUILTINS با جمع کل ۶۶۹۲ راستی‌آزمایی شد
و جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است. ویژگی‌های مستند دیگر شیء
beaglebone در ماندهٔ برچسب‌خورده ماندند و ساخته
نشدند: AvailableLEDs و AvailableSerialPorts و
AvailableWebcams. منابع رسمی (خوانده‌شده
۲۰۲۶-۱۲-۲۸): مثال روشن و خاموش‌کردن LED در
https://www.mathworks.com/help/matlab/supportpkg/turn-the-beaglebone-black-led-on-and-off.html
و صفحهٔ configureDigitalPin در
https://in.mathworks.com/help/matlab/supportpkg/beagleboneio.configuredigitalpin.html
و صفحهٔ بسته در
https://www.mathworks.com/help/matlab/beagleboneio.html
overrideها ۸ تاست: هر ۸ نام گام ۸۷۱.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ برد BeagleBone Blackی متصل نمی‌شود،
هیچ نمودار پینی نمایش داده نمی‌شود، هیچ پین GPIO
پیکربندی نمی‌شود، هیچ رابط سریال یا I2C یا SPI
فعال نمی‌شود، هیچ پین PWM فعال نمی‌شود، هیچ
فرکانسی نوشته نمی‌شود، هیچ بایتی با writeRead
فرستاده یا خوانده نمی‌شود، هیچ ویژگی بردی از
سخت‌افزار خوانده نمی‌شود و هیچ سخت‌افزاری در کار
نیست و HasHardware صفر است. نشاندن‌ها واقعاً در
رجیستری سازگاری این فرایند ذخیره می‌شوند (Stored
یک و NumCompatSettings شمار تنظیم‌های سازگاری همان
جفت بُعد و TotalNumModels جمع NumModels اصلی و آن
شمار) و نام‌های تازه واقعاً روی ورودی حساب می‌شوند
(شمارهای طول نام برد و رکورد از خود داده)، با
Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۷۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: beaglebone و showAllPins میدان
HasBoard و HasPinDiagram صفرِ صادقانه و شمار واقعیِ
ورودی NumBoards و NumPinDiagrams و نشاندن سازگاری
را دارند؛ بردی متصل نمی‌شود و نموداری نمایش داده
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: configureDigitalPin میدان
HasDigitalPin صفرِ صادقانه و شمار واقعیِ ورودی
NumDigitalPins و نشاندن سازگاری را دارد؛ پین GPIO
پیکربندی نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: enableSerialPort و enableI2C میدان
HasSerialPort و HasI2CInterface صفرِ صادقانه و شمار
واقعیِ ورودی NumSerialPorts و NumI2CInterfaces و
نشاندن سازگاری را دارند؛ رابطی فعال نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: enableSPI میدان HasSPIInterface
صفرِ صادقانه و شمار واقعیِ ورودی NumSPIInterfaces
و نشاندن سازگاری را دارد؛ رابط SPI فعال نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: enablePWM و writePWMFrequency میدان
HasPWMPin و HasPWMFrequency صفرِ صادقانه و شمار
واقعیِ ورودی NumPWMPins و NumPWMFrequencies و
نشاندن سازگاری را دارند؛ پینی فعال و فرکانسی نوشته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ شیء
beaglebone مستند را نمی‌گیرند و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ سه ویژگی مستند دیگر در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ برد یا پین
واقعی‌ای شبیه‌سازی نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام برد و شمار رکورد
می‌گیرند؛ بایتی فرستاده یا خوانده نمی‌شود و ویژگی
بردی از سخت‌افزار خوانده نمی‌شود)، تفسیر Dim1 در هر
هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasHardware و HasBoard و
NumBoards و HasPinDiagram و NumPinDiagrams و
HasDigitalPin و NumDigitalPins و HasSerialPort و
NumSerialPorts و HasI2CInterface و NumI2CInterfaces
و HasSPIInterface و NumSPIInterfaces و HasPWMPin و
NumPWMPins و HasPWMFrequency و NumPWMFrequencies و
BoardNameLength و NumBytes و HasWriteRead و
BytesTransferred و NumBoardNames و HasBoardName و
BoardNamesRead و NumDeviceAddresses و
HasDeviceAddress و DeviceAddressesRead و
NumAvailableDigitalPins و HasAvailableDigitalPins و
AvailableDigitalPinsRead و NumAvailableAnalogPins و
HasAvailableAnalogPins و AvailableAnalogPinsRead و
NumAvailablePWMPins و HasAvailablePWMPins و
AvailablePWMPinsRead و NumAvailableI2CBuses و
HasAvailableI2CBuses و AvailableI2CBusesRead و
NumAvailableSPIChannels و HasAvailableSPIChannels و
AvailableSPIChannelsRead و TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = ("MATLAB Support Package for BeagleBone "
           "Black Hardware")
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no BeagleBone Black Hardware engine "
                 "is available; no BeagleBone Black "
                 "board was connected, no pin diagram "
                 "was shown, no GPIO pin was "
                 "configured, no serial, I2C or SPI "
                 "interface was enabled, no PWM pin "
                 "was enabled, no frequency was "
                 "written, no byte was written or "
                 "read and no board property was read "
                 "from hardware")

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
        "beaglebone": "beaglebone",
        "showAllPins": "showAllPins",
        "configureDigitalPin": "configureDigitalPin",
        "enableSerialPort": "enableSerialPort",
        "enableI2C": "enableI2C",
        "enableSPI": "enableSPI",
        "enablePWM": "enablePWM",
        "writePWMFrequency": "writePWMFrequency",
    }
    MODE = {
        "beaglebone": "Connect",
        "showAllPins": "Show",
        "configureDigitalPin": "Configure",
        "enableSerialPort": "Enable",
        "enableI2C": "Enable",
        "enableSPI": "Enable",
        "enablePWM": "Enable",
        "writePWMFrequency": "Write",
    }
    ENGINE = {nm: "BEAGLEBONE" for nm in KIND}
    SPECIFIC = {
        "beaglebone": ("HasBoard", "NumBoards"),
        "showAllPins": ("HasPinDiagram",
                        "NumPinDiagrams"),
        "configureDigitalPin": ("HasDigitalPin",
                                "NumDigitalPins"),
        "enableSerialPort": ("HasSerialPort",
                             "NumSerialPorts"),
        "enableI2C": ("HasI2CInterface",
                      "NumI2CInterfaces"),
        "enableSPI": ("HasSPIInterface",
                      "NumSPIInterfaces"),
        "enablePWM": ("HasPWMPin", "NumPWMPins"),
        "writePWMFrequency": ("HasPWMFrequency",
                              "NumPWMFrequencies"),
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
            "Engine": "BEAGLEBONE",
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

    def _prop(name, code, num_f, has_f, done_f):
        def fn(it, a):
            if len(a) != 2:
                err(name, f"boardName و {num_f} لازم است")
            board = text(name, a[0], "boardName")
            count = posint(name, a[1], num_f, 0)
            return _new(
                name, code, name, len(board), count,
                len(a), len(a), [board], 0,
                {"BoardNameLength": sc(len(board)),
                 num_f: sc(count),
                 has_f: sc(0),
                 done_f: sc(0)})
        return fn

    writeRead = _prop(
        "writeRead", 9, "NumBytes",
        "HasWriteRead", "BytesTransferred")
    BoardName = _prop(
        "BoardName", 10, "NumBoardNames",
        "HasBoardName", "BoardNamesRead")
    DeviceAddress = _prop(
        "DeviceAddress", 11, "NumDeviceAddresses",
        "HasDeviceAddress", "DeviceAddressesRead")
    AvailableDigitalPins = _prop(
        "AvailableDigitalPins", 12,
        "NumAvailableDigitalPins",
        "HasAvailableDigitalPins",
        "AvailableDigitalPinsRead")
    AvailableAnalogPins = _prop(
        "AvailableAnalogPins", 13,
        "NumAvailableAnalogPins",
        "HasAvailableAnalogPins",
        "AvailableAnalogPinsRead")
    AvailablePWMPins = _prop(
        "AvailablePWMPins", 14,
        "NumAvailablePWMPins",
        "HasAvailablePWMPins",
        "AvailablePWMPinsRead")
    AvailableI2CBuses = _prop(
        "AvailableI2CBuses", 15,
        "NumAvailableI2CBuses",
        "HasAvailableI2CBuses",
        "AvailableI2CBusesRead")
    AvailableSPIChannels = _prop(
        "AvailableSPIChannels", 16,
        "NumAvailableSPIChannels",
        "HasAvailableSPIChannels",
        "AvailableSPIChannelsRead")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "writeRead": (
            writeRead,
            "writeRead\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ بایتی فرستاده یا خوانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=writeRead('bbb874a',2);"
            " s=h.NumBytes;", (2, 1)),
        "BoardName": (
            BoardName,
            "BoardName\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ ویژگی بردی از سخت‌افزار "
            "خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=BoardName('bbb874bb',2);"
            " s=h.NumBoardNames;", (2, 1)),
        "DeviceAddress": (
            DeviceAddress,
            "DeviceAddress\nنشاندن تحلیلی نام برد در "
            "رجیستری سازگاری؛ نشانی دستگاهی از "
            "سخت‌افزار خوانده نمی‌شود و Connected صفر "
            "است.\n"
            "مثال: h=DeviceAddress('bbb874ccc',2);"
            " s=h.NumDeviceAddresses;", (2, 1)),
        "AvailableDigitalPins": (
            AvailableDigitalPins,
            "AvailableDigitalPins\nنشاندن تحلیلی نام "
            "برد در رجیستری سازگاری؛ فهرست پینی از "
            "سخت‌افزار خوانده نمی‌شود و Connected صفر "
            "است.\n"
            "مثال: h=AvailableDigitalPins"
            "('bbb874dddd',2);"
            " s=h.NumAvailableDigitalPins;", (2, 1)),
        "AvailableAnalogPins": (
            AvailableAnalogPins,
            "AvailableAnalogPins\nنشاندن تحلیلی نام "
            "برد در رجیستری سازگاری؛ فهرست پینی از "
            "سخت‌افزار خوانده نمی‌شود و Connected صفر "
            "است.\n"
            "مثال: h=AvailableAnalogPins"
            "('bbb874eeeee',2);"
            " s=h.NumAvailableAnalogPins;", (2, 1)),
        "AvailablePWMPins": (
            AvailablePWMPins,
            "AvailablePWMPins\nنشاندن تحلیلی نام برد "
            "در رجیستری سازگاری؛ فهرست پینی از "
            "سخت‌افزار خوانده نمی‌شود و Launched صفر "
            "است.\n"
            "مثال: h=AvailablePWMPins"
            "('bbb874ffffff',2);"
            " s=h.NumAvailablePWMPins;", (2, 1)),
        "AvailableI2CBuses": (
            AvailableI2CBuses,
            "AvailableI2CBuses\nنشاندن تحلیلی نام برد "
            "در رجیستری سازگاری؛ فهرست گذرگاهی از "
            "سخت‌افزار خوانده نمی‌شود و Connected صفر "
            "است.\n"
            "مثال: h=AvailableI2CBuses"
            "('bbb874ggggggg',2);"
            " s=h.NumAvailableI2CBuses;", (2, 1)),
        "AvailableSPIChannels": (
            AvailableSPIChannels,
            "AvailableSPIChannels\nنشاندن تحلیلی نام "
            "برد در رجیستری سازگاری؛ فهرست کانالی از "
            "سخت‌افزار خوانده نمی‌شود و Connected صفر "
            "است.\n"
            "مثال: h=AvailableSPIChannels"
            "('bbb874hhhhhhhh',2);"
            " s=h.NumAvailableSPIChannels;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
