# -*- coding: utf-8 -*-
"""گام ۸۶۶ — سازگاری MATLAB Support Package for
Parrot Drones (لاین ۱): نقص‌های D1 تا D8 گام ۸۶۳
(fuzz863-fa.md). ثبت با glob خودکار ext_compat* پس از
ext_fuzz863؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد (فقط کتابخانهٔ استاندارد پایتون و numpy موجود).
سبد فازینگ گام ۸۶۳ عیناً حفظ می‌شود: هر مقدار آن سبد
(کد نوع و شمار آرگومان و Dim1 و Dim2 و TotalParams و
چک‌سام و Stored و NumModels و NumType و صفرهای
Launched و Connected و Simulated) بی‌تغییر ماند و فقط
رفتار واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛
شمار آرگومان هر هشت override نیز عین گام ۸۶۳ ماند (دو
بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks: هفت نام ماندهٔ گام
۸۶۳ (moveback و movedown و moveleft و moveright و
moveup و snapshot و closePreview) به‌همراه نام هشتم
BatteryLevel، ویژگی مستند شیء parrot در صفحهٔ رسمی
parrot (درصد باتری پهپاد)؛ غیبت هر هشت نام پیش از
ساخت در برابر mr.BUILTINS با جمع کل ۶۶۶۰
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است. چهار ویژگی مستند دیگر
شیء parrot در ماندهٔ برچسب‌خورده ماندند و ساخته
نشدند: Name و ID و State و AvailableCameras.
منابع رسمی (از کاتالوگ گام ۸۶۳، خوانده‌شده
۲۰۲۶-۱۲-۲۸): صفحهٔ نمای کلی بسته در
https://se.mathworks.com/help/matlab/parrotio.html?s_tid=CRUX_lftnav
و صفحهٔ ناوبری پهپاد در
https://uk.mathworks.com/help/matlab/parrotio-drone-navigation.html
و صفحهٔ تصویربرداری در
https://se.mathworks.com/help/matlab/parrotio-drone-camera-image-acquisition.html
و صفحهٔ parrot در
https://se.mathworks.com/help/matlab/supportpkg/parrot.html
overrideها ۸ تاست: هر ۸ نام گام ۸۶۳.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ پهپادی متصل نمی‌شود، هیچ پروازی رخ
نمی‌دهد، هیچ برخاستن و فرود و پایانی انجام نمی‌شود،
هیچ پهپادی حرکت یا چرخش نمی‌کند، هیچ ارتفاعی خوانده
نمی‌شود، هیچ دوربین FPVای گشوده نمی‌شود، هیچ تصویری
گرفته نمی‌شود، هیچ پیش‌نمایشی بسته نمی‌شود، هیچ
درصد باتری‌ای خوانده نمی‌شود و هیچ سخت‌افزاری در کار
نیست و HasHardware صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (BatteryPercent و شمارهای طول
نام و رکورد از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۶۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال پهپاد مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: parrot میدان HasDrone صفرِ صادقانه و
شمار واقعیِ ورودی NumDrones و نشاندن در رجیستری
سازگاری را دارد؛ پهپادی متصل نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D3 نیمه‌بسته: takeoff و land و abort میدان HasFlight
صفرِ صادقانه و شمار واقعیِ ورودی NumTakeoffs و
NumLandings و NumAborts و نشاندن سازگاری را دارند؛
پروازی رخ نمی‌دهد و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: moveforward و turn میدان HasMovement
صفرِ صادقانه و شمار واقعیِ ورودی NumMoves و NumTurns
و نشاندن سازگاری را دارند؛ پهپادی حرکت نمی‌کند و
Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: readHeight میدان HasHeightValue صفرِ
صادقانه و شمار واقعیِ ورودی NumReads و نشاندن
سازگاری را دارد؛ ارتفاعی خوانده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: camera میدان HasCamera صفرِ صادقانه و
شمار واقعیِ ورودی NumCameras و نشاندن سازگاری را
دارد؛ دوربین FPV گشوده نمی‌شود و Connected صفر ماند
و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ شیء پهپاد و
مدت یا زاویهٔ اختیاری مستند را نمی‌گیرند و Launched
صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ چهار ویژگی مستند دیگر (Name و ID و
State و AvailableCameras) در ماندهٔ برچسب‌خورده
ماندند و ساخته نشدند و هیچ پهپاد یا پرواز یا دوربین
واقعی‌ای شبیه‌سازی نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (moveback و movedown و moveleft و
moveright و moveup فقط نام پهپاد و شمار حرکت
می‌گیرند و پهپادی حرکت نمی‌کند؛ snapshot فقط نام
پهپاد و شمار تصویر می‌گیرد و تصویری گرفته نمی‌شود؛
closePreview فقط نام پهپاد و شمار بستن می‌گیرد و
پیش‌نمایشی بسته نمی‌شود؛ BatteryLevel فقط نام پهپاد
و درصد باتری می‌گیرد و باتری‌ای خوانده نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای
ورودی، و میدان‌های شبیه‌سازی Message و Kind و Mode
و Engine و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasHardware و
HasDrone و NumDrones و HasFlight و NumTakeoffs و
NumLandings و NumAborts و HasMovement و NumMoves و
NumTurns و HasHeightValue و NumReads و HasCamera و
NumCameras و DroneNameLength و MovesMade و
NumSnapshots و HasImage و ImagesAcquired و NumCloses
و HasPreview و PreviewsClosed و BatteryPercent و
HasBatteryLevel و BatteryLevelsRead و TotalParams
نام‌های تازه. هیچ معنای
ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛
هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "MATLAB Support Package for Parrot Drones"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Parrot drone engine is "
                 "available; no drone was connected, "
                 "no flight happened, no takeoff, "
                 "landing or abort ran, no drone "
                 "moved or turned, no height was "
                 "read, no FPV camera was opened, "
                 "no image was acquired, no preview "
                 "was closed and no battery level "
                 "was read and no hardware ran")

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
        "parrot": "parrot",
        "takeoff": "takeoff",
        "land": "land",
        "abort": "abort",
        "moveforward": "moveforward",
        "turn": "turn",
        "readHeight": "readHeight",
        "camera": "camera",
    }
    MODE = {
        "parrot": "Connect",
        "takeoff": "Flight",
        "land": "Flight",
        "abort": "Flight",
        "moveforward": "Navigate",
        "turn": "Navigate",
        "readHeight": "Read",
        "camera": "Connect",
    }
    ENGINE = {nm: "PARROT" for nm in KIND}
    SPECIFIC = {
        "parrot": ("HasDrone", "NumDrones"),
        "takeoff": ("HasFlight", "NumTakeoffs"),
        "land": ("HasFlight", "NumLandings"),
        "abort": ("HasFlight", "NumAborts"),
        "moveforward": ("HasMovement", "NumMoves"),
        "turn": ("HasMovement", "NumTurns"),
        "readHeight": ("HasHeightValue", "NumReads"),
        "camera": ("HasCamera", "NumCameras"),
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
            "Engine": "PARROT",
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

    def _move(name, code, kind):
        def fn(it, a):
            if len(a) != 2:
                err(name, "droneName و NumMoves لازم است")
            drone = text(name, a[0], "droneName")
            count = posint(name, a[1], "NumMoves", 0)
            return _new(
                name, code, kind, len(drone), count,
                len(a), len(a), [drone], 0,
                {"DroneNameLength": sc(len(drone)),
                 "NumMoves": sc(count),
                 "HasMovement": sc(0),
                 "MovesMade": sc(0)})
        return fn

    moveback = _move("moveback", 9, "MoveBack")
    movedown = _move("movedown", 10, "MoveDown")
    moveleft = _move("moveleft", 11, "MoveLeft")
    moveright = _move("moveright", 12, "MoveRight")
    moveup = _move("moveup", 13, "MoveUp")

    def snapshot(it, a):
        name = "snapshot"
        if len(a) != 2:
            err(name, "droneName و NumSnapshots لازم است")
        drone = text(name, a[0], "droneName")
        count = posint(name, a[1], "NumSnapshots", 0)
        return _new(
            name, 14, "Snapshot", len(drone), count,
            len(a), len(a), [drone], 0,
            {"DroneNameLength": sc(len(drone)),
             "NumSnapshots": sc(count),
             "HasImage": sc(0),
             "ImagesAcquired": sc(0)})

    def closePreview(it, a):
        name = "closePreview"
        if len(a) != 2:
            err(name, "droneName و NumCloses لازم است")
        drone = text(name, a[0], "droneName")
        count = posint(name, a[1], "NumCloses", 0)
        return _new(
            name, 15, "ClosePreview", len(drone), count,
            len(a), len(a), [drone], 0,
            {"DroneNameLength": sc(len(drone)),
             "NumCloses": sc(count),
             "HasPreview": sc(0),
             "PreviewsClosed": sc(0)})

    def BatteryLevel(it, a):
        name = "BatteryLevel"
        if len(a) != 2:
            err(name, "droneName و BatteryPercent "
                      "لازم است")
        drone = text(name, a[0], "droneName")
        value = scalar(name, a[1], "BatteryPercent")
        if value < 0 or value > 100:
            err(name, "BatteryPercent میان صفر و صد "
                      "لازم است")
        return _new(
            name, 16, "BatteryLevel", len(drone),
            value, 2, len(a), [drone], 0,
            {"DroneNameLength": sc(len(drone)),
             "BatteryPercent": sc(value),
             "HasBatteryLevel": sc(0),
             "BatteryLevelsRead": sc(0)})

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "moveback": (
            moveback,
            "moveback\nنشاندن تحلیلی نام پهپاد در "
            "رجیستری سازگاری؛ پهپادی به عقب حرکت "
            "نمی‌کند و Connected صفر است.\n"
            "مثال: h=moveback('drone866a',3);"
            " s=h.DroneNameLength;", (2, 1)),
        "movedown": (
            movedown,
            "movedown\nنشاندن تحلیلی نام پهپاد در "
            "رجیستری سازگاری؛ پهپادی پایین نمی‌رود "
            "و Connected صفر است.\n"
            "مثال: h=movedown('drone866b',1);"
            " s=h.NumMoves;", (2, 1)),
        "moveleft": (
            moveleft,
            "moveleft\nنشاندن تحلیلی نام پهپاد در "
            "رجیستری سازگاری؛ پهپادی به چپ حرکت "
            "نمی‌کند و Connected صفر است.\n"
            "مثال: h=moveleft('drone866c',2);"
            " s=h.NumMoves;", (2, 1)),
        "moveright": (
            moveright,
            "moveright\nنشاندن تحلیلی نام پهپاد در "
            "رجیستری سازگاری؛ پهپادی به راست حرکت "
            "نمی‌کند و Connected صفر است.\n"
            "مثال: h=moveright('drone866d',2);"
            " s=h.NumMoves;", (2, 1)),
        "moveup": (
            moveup,
            "moveup\nنشاندن تحلیلی نام پهپاد در "
            "رجیستری سازگاری؛ پهپادی بالا نمی‌رود "
            "و Launched صفر است.\n"
            "مثال: h=moveup('drone866e',2);"
            " s=h.NumMoves;", (2, 1)),
        "snapshot": (
            snapshot,
            "snapshot\nنشاندن تحلیلی نام پهپاد در "
            "رجیستری سازگاری؛ تصویری از دوربین FPV "
            "گرفته نمی‌شود و Launched صفر است.\n"
            "مثال: h=snapshot('drone866f',2);"
            " s=h.NumSnapshots;", (2, 1)),
        "closePreview": (
            closePreview,
            "closePreview\nنشاندن تحلیلی نام پهپاد در "
            "رجیستری سازگاری؛ پیش‌نمایشی بسته "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=closePreview('drone866g',1);"
            " s=h.NumCloses;", (2, 1)),
        "BatteryLevel": (
            BatteryLevel,
            "BatteryLevel\nنشاندن تحلیلی نام پهپاد و "
            "درصد باتری در رجیستری سازگاری؛ باتری‌ای "
            "خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=BatteryLevel('drone866h',50);"
            " s=h.BatteryPercent;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
