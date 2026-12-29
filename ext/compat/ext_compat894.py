# -*- coding: utf-8 -*-
"""گام ۸۹۴ — سازگاری MATLAB Coder Support Package for
NVIDIA Jetson and NVIDIA DRIVE Platforms (لاین ۱):
نقص‌های D1 تا D8 گام ۸۹۱ (fuzz891-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz891؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۹۱ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۹۱ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از ماندهٔ
دوازده‌نامی گام ۸۹۱: play و image و getL4TVersion و
getPdkorSdkVersion و getDisplayEnvironment و
setDisplayEnvironment و runExecutable و workspaceDir؛
غیبت هر دوازده نام مانده پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۷۷۲ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و چهار نام setPILTimeout و modbus و codegen و
drive از ماندهٔ گام ۸۹۱ صادقانه غایب ماندند و ساخته
نشدند. قرارداد هر نام از مستندات رسمی MathWorks
خوانده شد (صفحهٔ استقرار روی سخت‌افزار NVIDIA در
fuzz891-fa.md ثبت است): play پخش روی سخت‌افزار هدف
است؛ image نمایش تصویر روی سخت‌افزار NVIDIA است؛
getL4TVersion نسخهٔ L4T سخت‌افزار را می‌دهد؛
getPdkorSdkVersion نسخهٔ PDK یا SDK را می‌دهد؛
getDisplayEnvironment محیط نمایش سخت‌افزار را
می‌دهد؛ setDisplayEnvironment محیط نمایش را
می‌نشاند؛ runExecutable فایل اجرایی را روی سخت‌افزار
هدف اجرا می‌کند؛ و workspaceDir پوشهٔ کاری روی
سخت‌افزار هدف را می‌دهد.
overrideها ۸ تاست: هر ۸ نام گام ۸۹۱.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ سخت‌افزار Jetson یا DRIVE یا دوربین یا
دستگاه صوتی یا نمایشگر یا حسگر Velodyne LiDAR وصل
نمی‌شود، هیچ اجرایی روی هدف راه نمی‌افتد، هیچ
پیرامونی‌ای پویش نمی‌شود، هیچ نسخه یا محیط نمایشی
خوانده یا نشانده نمی‌شود، هیچ تصویری نمایش داده
نمی‌شود و هیچ پخشی انجام نمی‌شود و HasHardwareAccess
صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۹۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه اتصال سخت‌افزار یا پیرامونی مستند و Launched صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: jetson میدان HasJetsonConnection
صفرِ صادقانه و شمار واقعیِ ورودی
NumJetsonConnections و نشاندن سازگاری را دارد؛
اتصالی به سخت‌افزار Jetson ساخته نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: audiocapture و audioplayer میدان
HasAudioCaptureConnection و
HasAudioPlayerConnection صفرِ صادقانه و شمار
واقعیِ ورودی NumAudioCaptureConnections و
NumAudioPlayerConnections و نشاندن سازگاری را دارند؛
دستگاه صوتی‌ای وصل نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D4 نیمه‌بسته: imageDisplay میدان HasImageDisplay
صفرِ صادقانه و شمار واقعیِ ورودی NumImageDisplays و
نشاندن سازگاری را دارد؛ شیء نمایش NVIDIA ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: velodynelidar میدان
HasVelodyneLidarConnection صفرِ صادقانه و شمار
واقعیِ ورودی NumVelodyneLidarConnections و نشاندن
سازگاری را دارد؛ حسگر Velodyne LiDAR وصل نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: getCameraList و listAudioDevices و
updatePeripheralInfo میدان HasCameraList و
HasAudioDeviceList و HasPeripheralInfo صفرِ
صادقانه و شمار واقعیِ ورودی NumCameraLists و
NumAudioDeviceLists و NumPeripheralInfoUpdates و
نشاندن سازگاری را دارند؛ پیرامونی واقعی‌ای پویش
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ نشانی
سخت‌افزار و آرگومان پیرامونی مستند را نمی‌گیرند و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ چهار نام
setPILTimeout و modbus و codegen و drive صادقانه
غایب ماندند و هیچ سخت‌افزاری شبیه‌سازی نمی‌شود و
Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ پخشی انجام نمی‌شود و تصویری نمایش داده
نمی‌شود و نسخه‌ای خوانده نمی‌شود و محیط نمایشی
خوانده یا نشانده نمی‌شود و اجرایی روی هدف راه
نمی‌افتد و پوشهٔ کاری‌ای خوانده نمی‌شود)، تفسیر Dim1
در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasHardwareAccess و
HasJetsonConnection و NumJetsonConnections و
HasAudioCaptureConnection و
NumAudioCaptureConnections و
HasAudioPlayerConnection و
NumAudioPlayerConnections و HasImageDisplay و
NumImageDisplays و HasVelodyneLidarConnection و
NumVelodyneLidarConnections و HasCameraList و
NumCameraLists و HasAudioDeviceList و
NumAudioDeviceLists و HasPeripheralInfo و
NumPeripheralInfoUpdates و TargetNameLength و
NumPlaybacks و HasPlayback و PlaybacksPerformed و
NumImages و HasImage و ImagesDisplayed و
NumL4TVersions و HasL4TVersion و L4TVersionsRead و
NumPdkorSdkVersions و HasPdkorSdkVersion و
PdkorSdkVersionsRead و NumDisplayEnvironments و
HasDisplayEnvironment و DisplayEnvironmentsRead و
NumDisplayEnvironmentSettings و
HasDisplayEnvironmentSetting و
DisplayEnvironmentsSet و NumExecutables و
HasExecutable و ExecutablesRun و NumWorkspaceDirs و
HasWorkspaceDir و WorkspaceDirsRead و TotalParams
نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = ("MATLAB Coder Support Package for NVIDIA "
           "Jetson and NVIDIA DRIVE Platforms")
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no NVIDIA Jetson or DRIVE hardware "
                 "is available; no Jetson or DRIVE "
                 "board, camera, audio device, "
                 "display or Velodyne LiDAR sensor "
                 "was connected, no executable was "
                 "run on a target, no peripheral "
                 "was scanned, no version or "
                 "display environment was read or "
                 "set, no image was displayed and "
                 "no playback was performed")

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
        "jetson": "jetson",
        "audiocapture": "audiocapture",
        "audioplayer": "audioplayer",
        "imageDisplay": "imageDisplay",
        "velodynelidar": "velodynelidar",
        "getCameraList": "getCameraList",
        "listAudioDevices": "listAudioDevices",
        "updatePeripheralInfo": "updatePeripheralInfo",
    }
    MODE = {
        "jetson": "Hardware",
        "audiocapture": "Audio",
        "audioplayer": "Audio",
        "imageDisplay": "Display",
        "velodynelidar": "Lidar",
        "getCameraList": "Peripheral",
        "listAudioDevices": "Peripheral",
        "updatePeripheralInfo": "Peripheral",
    }
    ENGINE = {nm: "NVIDIA" for nm in KIND}
    SPECIFIC = {
        "jetson": ("HasJetsonConnection",
                   "NumJetsonConnections"),
        "audiocapture": ("HasAudioCaptureConnection",
                         "NumAudioCaptureConnections"),
        "audioplayer": ("HasAudioPlayerConnection",
                        "NumAudioPlayerConnections"),
        "imageDisplay": ("HasImageDisplay",
                         "NumImageDisplays"),
        "velodynelidar": ("HasVelodyneLidarConnection",
                          "NumVelodyneLidarConnections"),
        "getCameraList": ("HasCameraList",
                          "NumCameraLists"),
        "listAudioDevices": ("HasAudioDeviceList",
                             "NumAudioDeviceLists"),
        "updatePeripheralInfo": (
            "HasPeripheralInfo",
            "NumPeripheralInfoUpdates"),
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
                "HasHardwareAccess": sc(0),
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
            "Engine": "NVIDIA",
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
            "HasHardwareAccess": sc(0),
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

    play = _prop(
        "play", 9, "NumPlaybacks",
        "HasPlayback", "PlaybacksPerformed")
    image = _prop(
        "image", 10, "NumImages",
        "HasImage", "ImagesDisplayed")
    getL4TVersion = _prop(
        "getL4TVersion", 11, "NumL4TVersions",
        "HasL4TVersion", "L4TVersionsRead")
    getPdkorSdkVersion = _prop(
        "getPdkorSdkVersion", 12,
        "NumPdkorSdkVersions",
        "HasPdkorSdkVersion",
        "PdkorSdkVersionsRead")
    getDisplayEnvironment = _prop(
        "getDisplayEnvironment", 13,
        "NumDisplayEnvironments",
        "HasDisplayEnvironment",
        "DisplayEnvironmentsRead")
    setDisplayEnvironment = _prop(
        "setDisplayEnvironment", 14,
        "NumDisplayEnvironmentSettings",
        "HasDisplayEnvironmentSetting",
        "DisplayEnvironmentsSet")
    runExecutable = _prop(
        "runExecutable", 15, "NumExecutables",
        "HasExecutable", "ExecutablesRun")
    workspaceDir = _prop(
        "workspaceDir", 16, "NumWorkspaceDirs",
        "HasWorkspaceDir", "WorkspaceDirsRead")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "play": (
            play,
            "play\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پخشی انجام نمی‌شود و Connected صفر است.\n"
            "مثال: h=play('tgt894a',2);"
            " s=h.NumPlaybacks;", (2, 1)),
        "image": (
            image,
            "image\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تصویری نمایش داده نمی‌شود و Connected صفر است.\n"
            "مثال: h=image('tgt894bb',2);"
            " s=h.NumImages;", (2, 1)),
        "getL4TVersion": (
            getL4TVersion,
            "getL4TVersion\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نسخه‌ای خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getL4TVersion('tgt894ccc',2);"
            " s=h.NumL4TVersions;", (2, 1)),
        "getPdkorSdkVersion": (
            getPdkorSdkVersion,
            "getPdkorSdkVersion\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نسخه‌ای خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getPdkorSdkVersion('tgt894dddd',2);"
            " s=h.NumPdkorSdkVersions;", (2, 1)),
        "getDisplayEnvironment": (
            getDisplayEnvironment,
            "getDisplayEnvironment\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ محیط نمایشی خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getDisplayEnvironment('tgt894eeeee',2);"
            " s=h.NumDisplayEnvironments;", (2, 1)),
        "setDisplayEnvironment": (
            setDisplayEnvironment,
            "setDisplayEnvironment\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ محیط نمایشی نشانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=setDisplayEnvironment('tgt894ffffff',2);"
            " s=h.NumDisplayEnvironmentSettings;", (2, 1)),
        "runExecutable": (
            runExecutable,
            "runExecutable\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اجرایی روی هدف راه نمی‌افتد و Connected صفر است.\n"
            "مثال: h=runExecutable('tgt894ggggggg',2);"
            " s=h.NumExecutables;", (2, 1)),
        "workspaceDir": (
            workspaceDir,
            "workspaceDir\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پوشهٔ کاری‌ای خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=workspaceDir('tgt894hhhhhhhh',2);"
            " s=h.NumWorkspaceDirs;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
