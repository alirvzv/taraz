# -*- coding: utf-8 -*-
"""گام ۸۳۷ — سازگاری Simscape Battery (لاین ۱):
نقص‌های D1 تا D8 گام ۸۳۴ (fuzz834-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz834؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۳۴ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۳۴ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از شانزده نام ماندهٔ
گام ۸۳۴: Cell و ParallelAssembly و Module و
ModuleAssembly و Pack و CellModelBlock و
CylindricalGeometry و PouchGeometry؛ غیبت هر شانزده
نام پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۵۴۵
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است. هشت نام مستند دیگر در
ماندهٔ برچسب‌خورده ماندند و ساخته نشدند:
PrismaticGeometry و BatteryChart و buildBattery و
modifyCell و modifyParallelAssembly و modifyModule و
modifyModuleAssembly و modifyBattery.
منابع رسمی (از کاتالوگ گام ۸۳۴، خوانده‌شده
۲۰۲۶-۱۲-۲۸): صفحهٔ Battery Pack Modeling (اشیای Cell
تا Pack و CellModelBlock و توابع buildBattery و
modify*) در
https://www.mathworks.com/help/releases/R2023b/simscape-battery/create-battery-pack.html
و مثال رسمی ساخت پک در
http://in.mathworks.com/help/simscape-battery/ug/build-battery-pack.html
و مثال سلول استوانه‌ای در
https://uk.mathworks.com/help/simscape-battery/ug/build-battery-pack-from-cylindrical-cells.html
و مثال سلول منشوری در
https://uk.mathworks.com/help/simscape-battery/ug/build-battery-pack-grid-application.html
و صفحهٔ PouchGeometry در
https://www.mathworks.com/help/simscape-battery/ref/simscape.battery.builder.pouchgeometry.html
overrideها ۸ تاست: هر ۸ نام گام ۸۳۴.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ شیء هندسه یا سلول یا مجموعه یا ماژول یا
پکی ساخته نمی‌شود، هیچ مدل Simscape یا کتابخانهٔ
بلوکی تولید نمی‌شود و هیچ شبیه‌سازی الکتروشیمیایی یا
حرارتی اجرا نمی‌گردد.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (EnergyWh و TotalCapacityAh
و ModuleVoltage و TotalVoltage و PackVoltage و
Volume و SurfaceArea و Area و Perimeter از خود
داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۳۴ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء هندسه یا سلول یا مجموعه یا ماژول یا پک مستند
و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: سه تابع battery*Geometry میدان
HasGeometryObject صفرِ صادقانه و نشاندن در رجیستری
سازگاری را دارند؛ شیء CylindricalGeometry یا
PouchGeometry یا PrismaticGeometry ساخته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: batteryCell و batteryParallelAssembly
میدان‌های HasCellObject و
HasParallelAssemblyObject صفرِ صادقانه و شمار واقعیِ
ورودی NumCells و نشاندن سازگاری را دارند؛ به هندسه
یا سلول واقعی وصل نیستند و Connected صفر ماند و
سنجاق ماند.
D4 نیمه‌بسته: batteryModule و batteryModuleAssembly
میدان‌های HasModuleObject و HasModuleAssemblyObject
صفرِ صادقانه و شمارهای واقعیِ ورودی NumSeries و
NumModules و نشاندن سازگاری را دارند؛ ماژول و
مجموعهٔ واقعی ندارند و Connected صفر ماند و سنجاق
ماند.
D5 نیمه‌بسته: batteryPack میدان HasPackObject
صفرِ صادقانه و شمار واقعیِ ورودی
NumModuleAssemblies و نشاندن سازگاری را دارد؛ شیء
Pack از مجموعه‌های ماژول ساخته نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: batteryPack میدان‌های
HasSimscapeLibrary و SimulationRun صفرِ صادقانه و
نشاندن سازگاری را دارد؛ هیچ مدل Simscape یا
کتابخانهٔ بلوکی ساخته نمی‌شود و شبیه‌سازی
الکتروشیمیایی یا حرارتی اجرا نمی‌گردد و Connected
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ سازنده‌های
مستند شیء هندسه و سلول و ماژول و شمار و گزینهٔ
نام-مقدار نمی‌گیرند و Launched صفر ماند و سنجاق
ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ هشت نام مستند دیگر
(PrismaticGeometry و BatteryChart و buildBattery و
modifyCell و modifyParallelAssembly و modifyModule و
modifyModuleAssembly و modifyBattery) در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ شبیه‌سازی
واقعی‌ای انجام نمی‌شود و Launched و Connected صفر
ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (Cell فقط ظرفیت آمپرساعت و ولتاژ نامی
می‌گیرد و EnergyWh حاصل‌ضرب آن‌هاست و شیء سلول
برنمی‌گردد؛ ParallelAssembly فقط شمار سلول و ظرفیت
هر سلول می‌گیرد و TotalCapacityAh حاصل‌ضرب آن‌هاست؛
Module فقط شمار سری و ولتاژ هر مجموعهٔ موازی
می‌گیرد و ModuleVoltage حاصل‌ضرب آن‌هاست؛
ModuleAssembly فقط شمار ماژول و ولتاژ هر ماژول
می‌گیرد و TotalVoltage حاصل‌ضرب آن‌هاست؛ Pack فقط
شمار مجموعهٔ ماژول و ولتاژ هر مجموعه می‌گیرد و
PackVoltage حاصل‌ضرب آن‌هاست؛ CellModelBlock فقط
نام بلوک و شمار اختیاری می‌گیرد و بلوک یا مدلی
ساخته نمی‌شود؛ CylindricalGeometry فقط شعاع و
ارتفاع می‌گیرد و Volume و SurfaceArea فرم بستهٔ
استوانه‌اند و شیء هندسه نیست؛ PouchGeometry فقط
طول و عرض می‌گیرد و Area و Perimeter فرم بستهٔ
مستطیل‌اند و شیء هندسه نیست)، تفسیر Dim1 در
batteryParallelAssembly و batteryModule و
batteryModuleAssembly و batteryPack به‌صورت شمارهای
ورودی، و میدان‌های شبیه‌سازی Message و Kind و Mode
و Engine و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasGeometryObject و HasCellObject و
HasParallelAssemblyObject و NumCells و
HasModuleObject و NumSeries و HasModuleAssemblyObject
و NumModules و HasPackObject و NumModuleAssemblies و
HasSimscapeLibrary و SimulationRun و CapacityAh و
NominalVoltage و EnergyWh و CellCapacityAh و
TotalCapacityAh و AssemblyVoltage و ModuleVoltage و
ModuleVoltageInput و TotalVoltage و
NumModuleAssembliesInput و PackVoltage و
BlockNameLength و NumBlocks و HasBlockObject و
ModelGenerated و Radius و Height و Volume و
SurfaceArea و Length و Width و Area و Perimeter و
TotalParams نام‌های تازه. هیچ معنای ساختگی
تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت
نیمه‌بسته‌اند.
"""


def register(H):
    import math

    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Simscape Battery"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Simscape Battery engine is "
                 "available; no geometry, cell or "
                 "pack object was created, no "
                 "Simscape model was generated and "
                 "no simulation was run")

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

    def positive(name, v, what):
        x = scalar(name, v, what)
        if x <= 0:
            err(name, f"{what} اسکالر مثبت لازم است")
        return x

    def csum(s):
        return sum(ord(c) for c in s)

    def store(dim1, dim2, setting):
        entry = REGISTRY.setdefault((dim1, dim2), {})
        entry[setting] = 1
        return len(entry)

    # ---------- overrides (D1-D8) ----------
    KIND = {
        "batteryCylindricalGeometry":
            "CylindricalGeometry",
        "batteryPouchGeometry": "PouchGeometry",
        "batteryPrismaticGeometry":
            "PrismaticGeometry",
        "batteryCell": "Cell",
        "batteryParallelAssembly": "ParallelAssembly",
        "batteryModule": "Module",
        "batteryModuleAssembly": "ModuleAssembly",
        "batteryPack": "Pack",
    }
    MODE = {nm: "Create" for nm in KIND}
    ENGINE = {nm: "SimscapeBattery" for nm in KIND}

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
                "NumNameValuePairs": sc(0)}
            if name in ("batteryCylindricalGeometry",
                        "batteryPouchGeometry",
                        "batteryPrismaticGeometry"):
                extra["HasGeometryObject"] = sc(0)
            elif name == "batteryCell":
                extra["HasCellObject"] = sc(0)
            elif name == "batteryParallelAssembly":
                extra["HasParallelAssemblyObject"] = sc(0)
                extra["NumCells"] = sc(dim1)
            elif name == "batteryModule":
                extra["HasModuleObject"] = sc(0)
                extra["NumSeries"] = sc(dim1)
            elif name == "batteryModuleAssembly":
                extra["HasModuleAssemblyObject"] = sc(0)
                extra["NumModules"] = sc(dim1)
            elif name == "batteryPack":
                extra["HasPackObject"] = sc(0)
                extra["NumModuleAssemblies"] = sc(dim1)
                extra["HasSimscapeLibrary"] = sc(0)
                extra["SimulationRun"] = sc(0)
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "SimscapeBattery",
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
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def Cell(it, a):
        name = "Cell"
        if len(a) != 2:
            err(name, "CapacityAh و NominalVoltage "
                      "لازم است")
        cap = positive(name, a[0], "CapacityAh")
        volt = positive(name, a[1], "NominalVoltage")
        return _new(
            name, 9, "CellObject", cap, volt, 2,
            len(a), [], 0,
            {"CapacityAh": sc(cap),
             "NominalVoltage": sc(volt),
             "EnergyWh": sc(cap * volt),
             "HasCellObject": sc(0)})

    def ParallelAssembly(it, a):
        name = "ParallelAssembly"
        if len(a) != 2:
            err(name, "NumCells و CellCapacityAh "
                      "لازم است")
        num = posint(name, a[0], "NumCells", 1)
        cap = positive(name, a[1], "CellCapacityAh")
        return _new(
            name, 10, "ParallelAssemblyObject", num,
            cap, 2, len(a), [], 0,
            {"NumCells": sc(num),
             "CellCapacityAh": sc(cap),
             "TotalCapacityAh": sc(num * cap),
             "HasParallelAssemblyObject": sc(0)})

    def Module(it, a):
        name = "Module"
        if len(a) != 2:
            err(name, "NumSeries و AssemblyVoltage "
                      "لازم است")
        num = posint(name, a[0], "NumSeries", 1)
        volt = positive(name, a[1], "AssemblyVoltage")
        return _new(
            name, 11, "ModuleObject", num, volt, 2,
            len(a), [], 0,
            {"NumSeries": sc(num),
             "AssemblyVoltage": sc(volt),
             "ModuleVoltage": sc(num * volt),
             "HasModuleObject": sc(0)})

    def ModuleAssembly(it, a):
        name = "ModuleAssembly"
        if len(a) != 2:
            err(name, "NumModules و ModuleVoltage "
                      "لازم است")
        num = posint(name, a[0], "NumModules", 1)
        volt = positive(name, a[1], "ModuleVoltage")
        return _new(
            name, 12, "ModuleAssemblyObject", num,
            volt, 2, len(a), [], 0,
            {"NumModules": sc(num),
             "ModuleVoltageInput": sc(volt),
             "TotalVoltage": sc(num * volt),
             "HasModuleAssemblyObject": sc(0)})

    def Pack(it, a):
        name = "Pack"
        if len(a) != 2:
            err(name, "NumModuleAssemblies و "
                      "AssemblyVoltage لازم است")
        num = posint(name, a[0],
                     "NumModuleAssemblies", 1)
        volt = positive(name, a[1], "AssemblyVoltage")
        return _new(
            name, 13, "PackObject", num, volt, 2,
            len(a), [], 0,
            {"NumModuleAssembliesInput": sc(num),
             "AssemblyVoltage": sc(volt),
             "PackVoltage": sc(num * volt),
             "HasPackObject": sc(0),
             "HasSimscapeLibrary": sc(0),
             "SimulationRun": sc(0)})

    def CellModelBlock(it, a):
        name = "CellModelBlock"
        if not 1 <= len(a) <= 2:
            err(name, "blockName و شمار اختیاری "
                      "لازم است")
        block = text(name, a[0], "blockName")
        count = (posint(name, a[1], "NumBlocks", 0)
                 if len(a) == 2 else 1)
        return _new(
            name, 14, "CellModelBlockObject",
            len(block), count, len(a), len(a), [block],
            0,
            {"BlockNameLength": sc(len(block)),
             "NumBlocks": sc(count),
             "HasBlockObject": sc(0),
             "ModelGenerated": sc(0)})

    def CylindricalGeometry(it, a):
        name = "CylindricalGeometry"
        if len(a) != 2:
            err(name, "Radius و Height لازم است")
        radius = positive(name, a[0], "Radius")
        height = positive(name, a[1], "Height")
        return _new(
            name, 15, "CylindricalGeometryObject",
            radius, height, 2, len(a), [], 0,
            {"Radius": sc(radius),
             "Height": sc(height),
             "Volume": sc(
                 math.pi * radius * radius * height),
             "SurfaceArea": sc(
                 2.0 * math.pi * radius
                 * (radius + height)),
             "HasGeometryObject": sc(0)})

    def PouchGeometry(it, a):
        name = "PouchGeometry"
        if len(a) != 2:
            err(name, "Length و Width لازم است")
        length = positive(name, a[0], "Length")
        width = positive(name, a[1], "Width")
        return _new(
            name, 16, "PouchGeometryObject", length,
            width, 2, len(a), [], 0,
            {"Length": sc(length),
             "Width": sc(width),
             "Area": sc(length * width),
             "Perimeter": sc(2.0 * (length + width)),
             "HasGeometryObject": sc(0)})

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "Cell": (
            Cell,
            "Cell\nحساب تحلیلی انرژی سلول از ظرفیت و "
            "ولتاژ نامی در رجیستری سازگاری؛ شیء سلولی "
            "نیست و Connected صفر است.\n"
            "مثال: h=Cell(2.5,3.7); s=h.EnergyWh;",
            (2, 1)),
        "ParallelAssembly": (
            ParallelAssembly,
            "ParallelAssembly\nحساب تحلیلی ظرفیت کل "
            "مجموعهٔ موازی در رجیستری سازگاری؛ مجموعه‌ای "
            "نیست و Connected صفر است.\n"
            "مثال: h=ParallelAssembly(4,2.5);"
            " s=h.TotalCapacityAh;", (2, 1)),
        "Module": (
            Module,
            "Module\nحساب تحلیلی ولتاژ ماژول سری در "
            "رجیستری سازگاری؛ ماژولی نیست و Connected "
            "صفر است.\n"
            "مثال: h=Module(12,3.7);"
            " s=h.ModuleVoltage;", (2, 1)),
        "ModuleAssembly": (
            ModuleAssembly,
            "ModuleAssembly\nحساب تحلیلی ولتاژ کل "
            "مجموعهٔ ماژول‌ها در رجیستری سازگاری؛ "
            "مجموعه‌ای نیست و Connected صفر است.\n"
            "مثال: h=ModuleAssembly(8,44.4);"
            " s=h.TotalVoltage;", (2, 1)),
        "Pack": (
            Pack,
            "Pack\nحساب تحلیلی ولتاژ پک در رجیستری "
            "سازگاری؛ پکی نیست و Connected صفر است.\n"
            "مثال: h=Pack(6,355.2); s=h.PackVoltage;",
            (2, 1)),
        "CellModelBlock": (
            CellModelBlock,
            "CellModelBlock\nنشاندن تحلیلی نام بلوک مدل "
            "سلول در رجیستری سازگاری؛ بلوک یا مدلی ساخته "
            "نمی‌شود و Launched صفر است.\n"
            "مثال: h=CellModelBlock('cellA',3);"
            " s=h.BlockNameLength;", (-1, 1)),
        "CylindricalGeometry": (
            CylindricalGeometry,
            "CylindricalGeometry\nحساب تحلیلی حجم و سطح "
            "استوانه در رجیستری سازگاری؛ شیء هندسه‌ای "
            "نیست و Launched صفر است.\n"
            "مثال: h=CylindricalGeometry(0.009,0.065);"
            " s=h.Volume;", (2, 1)),
        "PouchGeometry": (
            PouchGeometry,
            "PouchGeometry\nحساب تحلیلی مساحت و محیط "
            "کیسه در رجیستری سازگاری؛ شیء هندسه‌ای نیست "
            "و Launched صفر است.\n"
            "مثال: h=PouchGeometry(0.2,0.1);"
            " s=h.Area;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
