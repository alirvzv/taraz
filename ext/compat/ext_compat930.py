# -*- coding: utf-8 -*-
"""گام ۹۳۰ — سازگاری Vehicle Dynamics Blockset (لاین ۱):
نقص‌های D1 تا D8 گام ۹۲۷ (fuzz927-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz927؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۲۷ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۲۷ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از مانده‌های گام ۹۲۷
و صفحهٔ رسمی Vehicle Scenarios همان خانواده:
ASim3dActor و ReadSimulation3DMessage و Sim3dRelease
(سه ماندهٔ گام ۹۲۷) و Sim3dSetup و Sim3dStep و
StartSimulation3DMessageReader و
WriteSimulation3DMessage و copyExampleSim3dProject؛
غیبت هر هشت نام پیش از ساخت در برابر mr.BUILTINS با
جمع کل ۶۹۱۶ راستی‌آزمایی شد و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است. پنج نام
مستند دیگر همان خانواده (StartSimulation3DMessageWriter
و StopSimulation3DMessageReader و
StopSimulation3DMessageWriter و tireManager و
summaryTable) صادقانه غایب ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(صفحهٔ Vehicle Scenarios؛ نشانی در
notes/compat/compat930-fa.md): ASim3dActor کلاس
انتزاعی پایه برای اکتورهای C++ یا بلوپرینت تعریف‌شدهٔ
کاربر در Unreal Engine است؛ ReadSimulation3DMessage
با شیء پیام‌خوان پیام را از مدل Simulink دریافت
می‌کند؛ Sim3dRelease روش C++ آزادسازی اکتور در
شبیه‌سازی سه‌بعدی Unreal Engine است؛ Sim3dSetup روش
C++ برپایی اکتور در همان شبیه‌سازی است؛ Sim3dStep
روش C++ گام‌برداشتن اکتور در همان شبیه‌سازی است؛
StartSimulation3DMessageReader شیء پیام‌خوان را در
Unreal Editor می‌سازد؛ WriteSimulation3DMessage با
شیء پیام‌نویس پیام را به مدل Simulink می‌فرستد؛ و
copyExampleSim3dProject فایل‌ها و افزونه‌های بستهٔ
پشتیبانی را به پوشه‌های مشخص کپی می‌کند. بیش از این
ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۲۷.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ سرویس یا داده یا مدل تایری ساخته یا وارد
یا تبدیل یا حذف نمی‌شود، هیچ محاسبهٔ مدلی انجام
نمی‌شود، هیچ برنامهٔ خودروی مجازی یا اکتور یا
پیام‌خوان یا پیام‌نویسی ساخته نمی‌شود، هیچ پیامی
خوانده یا نوشته نمی‌شود و هیچ فایلی کپی نمی‌شود و
HasVehicleDynamicsEngineAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۲۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه سرویس یا داده یا مدل یا برنامهٔ مستند و Launched
صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: kncSuspension میدان
HasCreatedKnCService صفرِ صادقانه و شمار واقعیِ
ورودی NumCreatedKnCServices و نشاندن سازگاری را
دارد؛ سرویس پردازش دادهٔ تعلیق K و C ساخته نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: tireData و coordinateTransform و crop
میدان HasImportedTireData و
HasTransformedCoordinates و HasCroppedTireData صفرِ
صادقانه و شمار واقعیِ ورودی NumImportedTireDataSets
و NumTransformedCoordinateSets و
NumCroppedTireDataSets و نشاندن سازگاری را دارند؛
دادهٔ تایری وارد یا تبدیل مختصات یا حذف نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: tireModel میدان HasCreatedTireModel
صفرِ صادقانه و شمار واقعیِ ورودی
NumCreatedTireModels و نشاندن سازگاری را دارد؛ شیء
ابرکلاس مدل تایر ساخته نمی‌شود و Connected صفر ماند
و سنجاق ماند.
D5 نیمه‌بسته: compute میدان
HasComputedTireResponse صفرِ صادقانه و شمار واقعیِ
ورودی NumComputedTireResponses و نشاندن سازگاری را
دارد؛ محاسبهٔ مدلی روی کانال‌های دادهٔ تایر انجام
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: convert میدان HasConvertedTireModel
صفرِ صادقانه و شمار واقعیِ ورودی
NumConvertedTireModels و نشاندن سازگاری را دارد؛
مدل تایری به نوع دیگری تبدیل نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: virtualVehicleComposer میدان
HasOpenedVirtualVehicleComposer صفرِ صادقانه و شمار
واقعیِ ورودی NumOpenedVirtualVehicleComposers و
میدان NumNameValuePairs صفرِ صادقانه و نشاندن
سازگاری را دارد؛ برنامهٔ خودروی مجازی باز نمی‌شود و
آرگومان شیء و فایل و دادهٔ اندازه‌گیری مستند گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۲۷ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ پنج نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور دینامیک
خودروی واقعی برقرار نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ اکتوری تعریف یا برپا یا گام‌برداشته یا
آزاد نمی‌شود و پیام‌خوانی ساخته نمی‌شود و پیامی
خوانده یا نوشته نمی‌شود و فایلی کپی نمی‌شود)، تفسیر
Dim1 در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine
و HasCompatVehicleDynamics و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasVehicleDynamicsEngineAccess و HasCreatedKnCService
و NumCreatedKnCServices و HasImportedTireData و
NumImportedTireDataSets و HasTransformedCoordinates و
NumTransformedCoordinateSets و HasCroppedTireData و
NumCroppedTireDataSets و HasCreatedTireModel و
NumCreatedTireModels و HasComputedTireResponse و
NumComputedTireResponses و HasConvertedTireModel و
NumConvertedTireModels و
HasOpenedVirtualVehicleComposer و
NumOpenedVirtualVehicleComposers و TargetNameLength و
NumDefinedSim3dActors و HasDefinedSim3dActor و
Sim3dActorsDefined و NumReadSimulation3DMessages و
HasReadSimulation3DMessage و Simulation3DMessagesRead
و NumReleasedSim3dActors و HasReleasedSim3dActor و
Sim3dActorsReleased و NumSetUpSim3dActors و
HasSetUpSim3dActor و Sim3dActorsSetUp و
NumSteppedSim3dActors و HasSteppedSim3dActor و
Sim3dActorsStepped و NumStartedMessageReaders و
HasStartedMessageReader و MessageReadersStarted و
NumWrittenSimulation3DMessages و
HasWrittenSimulation3DMessage و
Simulation3DMessagesWritten و NumCopiedSim3dProjects و
HasCopiedSim3dProject و Sim3dProjectsCopied و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Vehicle Dynamics Blockset"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Vehicle Dynamics engine "
                 "is available; no suspension service, "
                 "tire data or tire model was created, "
                 "imported, transformed, cropped, "
                 "computed or converted, no virtual "
                 "vehicle app, actor, message reader "
                 "or message writer was created, no "
                 "message was read or written, and no "
                 "file was copied")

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
        "kncSuspension": "kncSuspension",
        "tireData": "tireData",
        "coordinateTransform": "coordinateTransform",
        "crop": "crop",
        "tireModel": "tireModel",
        "compute": "compute",
        "convert": "convert",
        "virtualVehicleComposer":
            "virtualVehicleComposer",
    }
    MODE = {
        "kncSuspension": "KnCService",
        "tireData": "TireData",
        "coordinateTransform": "CoordinateTransform",
        "crop": "Crop",
        "tireModel": "TireModel",
        "compute": "Compute",
        "convert": "Convert",
        "virtualVehicleComposer":
            "VirtualVehicleComposer",
    }
    ENGINE = {nm: "VehicleDynamics" for nm in KIND}
    SPECIFIC = {
        "kncSuspension": (
            "HasCreatedKnCService",
            "NumCreatedKnCServices"),
        "tireData": (
            "HasImportedTireData",
            "NumImportedTireDataSets"),
        "coordinateTransform": (
            "HasTransformedCoordinates",
            "NumTransformedCoordinateSets"),
        "crop": (
            "HasCroppedTireData",
            "NumCroppedTireDataSets"),
        "tireModel": (
            "HasCreatedTireModel",
            "NumCreatedTireModels"),
        "compute": (
            "HasComputedTireResponse",
            "NumComputedTireResponses"),
        "convert": (
            "HasConvertedTireModel",
            "NumConvertedTireModels"),
        "virtualVehicleComposer": (
            "HasOpenedVirtualVehicleComposer",
            "NumOpenedVirtualVehicleComposers"),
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
                "HasCompatVehicleDynamics": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasVehicleDynamicsEngineAccess": sc(0),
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
            "Engine": "VehicleDynamics",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatVehicleDynamics": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasVehicleDynamicsEngineAccess": sc(0),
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

    ASim3dActor = _prop(
        "ASim3dActor", 9,
        "NumDefinedSim3dActors",
        "HasDefinedSim3dActor", "Sim3dActorsDefined")
    ReadSimulation3DMessage = _prop(
        "ReadSimulation3DMessage", 10,
        "NumReadSimulation3DMessages",
        "HasReadSimulation3DMessage",
        "Simulation3DMessagesRead")
    Sim3dRelease = _prop(
        "Sim3dRelease", 11,
        "NumReleasedSim3dActors",
        "HasReleasedSim3dActor", "Sim3dActorsReleased")
    Sim3dSetup = _prop(
        "Sim3dSetup", 12,
        "NumSetUpSim3dActors",
        "HasSetUpSim3dActor", "Sim3dActorsSetUp")
    Sim3dStep = _prop(
        "Sim3dStep", 13,
        "NumSteppedSim3dActors", "HasSteppedSim3dActor",
        "Sim3dActorsStepped")
    StartSimulation3DMessageReader = _prop(
        "StartSimulation3DMessageReader", 14,
        "NumStartedMessageReaders",
        "HasStartedMessageReader",
        "MessageReadersStarted")
    WriteSimulation3DMessage = _prop(
        "WriteSimulation3DMessage", 15,
        "NumWrittenSimulation3DMessages",
        "HasWrittenSimulation3DMessage",
        "Simulation3DMessagesWritten")
    copyExampleSim3dProject = _prop(
        "copyExampleSim3dProject", 16,
        "NumCopiedSim3dProjects",
        "HasCopiedSim3dProject", "Sim3dProjectsCopied")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "ASim3dActor": (
            ASim3dActor,
            "ASim3dActor\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ کلاس اکتوری تعریف نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ASim3dActor('tgt930a',2);"
            " s=h.NumDefinedSim3dActors;", (2, 1)),
        "ReadSimulation3DMessage": (
            ReadSimulation3DMessage,
            "ReadSimulation3DMessage\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پیامی از مدل Simulink دریافت نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=ReadSimulation3DMessage('tgt930bb',2);"
            " s=h.NumReadSimulation3DMessages;", (2, 1)),
        "Sim3dRelease": (
            Sim3dRelease,
            "Sim3dRelease\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اکتوری آزاد نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=Sim3dRelease('tgt930ccc',2);"
            " s=h.NumReleasedSim3dActors;", (2, 1)),
        "Sim3dSetup": (
            Sim3dSetup,
            "Sim3dSetup\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اکتوری برپا نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=Sim3dSetup('tgt930dddd',2);"
            " s=h.NumSetUpSim3dActors;", (2, 1)),
        "Sim3dStep": (
            Sim3dStep,
            "Sim3dStep\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اکتوری گام برنمی‌دارد و Launched و Connected صفرند.\n"
            "مثال: h=Sim3dStep('tgt930eeeee',2);"
            " s=h.NumSteppedSim3dActors;", (2, 1)),
        "StartSimulation3DMessageReader": (
            StartSimulation3DMessageReader,
            "StartSimulation3DMessageReader\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پیام‌خوانی ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=StartSimulation3DMessageReader('tgt930ffffff',2);"
            " s=h.NumStartedMessageReaders;", (2, 1)),
        "WriteSimulation3DMessage": (
            WriteSimulation3DMessage,
            "WriteSimulation3DMessage\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پیامی به مدل Simulink فرستاده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=WriteSimulation3DMessage('tgt930ggggggg',2);"
            " s=h.NumWrittenSimulation3DMessages;", (2, 1)),
        "copyExampleSim3dProject": (
            copyExampleSim3dProject,
            "copyExampleSim3dProject\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فایل یا افزونه‌ای کپی نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=copyExampleSim3dProject('tgt930hhhhhhhh',2);"
            " s=h.NumCopiedSim3dProjects;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
