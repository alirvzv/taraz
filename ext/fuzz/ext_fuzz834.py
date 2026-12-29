"""گام ۸۳۴ — هستهٔ Simscape Battery (لاین ۲).

نامزدهای صفرذکر صادقانه رد شدند: Statistics and
Machine Learning Toolbox در PHASES-fa.md و DOCS-fa.md
صفر بار آمده، اما نام‌های هسته‌اش چون fitlm و kmeans و
fitctree از پیش حاضرند؛ Predictive Maintenance Toolbox
صفر بار آمده، اما هسته‌اش در گام ۵۳۰ زیر نام Predictive
Maintenance ساخته شد و bearingFaultBands و
diagnosticFeatureDesigner حاضرند؛ Global Optimization
Toolbox صفر بار آمده، اما در گام ۵۰۲ ساخته شد و ga و
particleswarm حاضرند؛ MATLAB Coder صفر بار آمده، اما
تنها سه نام سادهٔ مستند دارد (coder و codegen و
coderTypeEditor) و بقیه coder.* نقطه‌دارند؛ و Deep
Learning HDL Toolbox صفر بار آمده، اما کلاس‌های
هسته‌اش dlhdl.* نقطه‌دارند و نام‌های ساده‌اش روش‌های
شیءند. در برابر، Simscape Battery در هر دو فایل صفر
بار آمده و هرگز ساخته نشده بود. از مستندات رسمی
MathWorks بیست‌وچهار نام سادهٔ مستند شمرده و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۶۵۲۹ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هر بیست‌وچهار نام غایب
بود. این گام هشت تابع ساخت سریع battery* را می‌سازد و
شانزده نام مستند دیگر غایب و در مانده‌اند و ساخته
نشدند: Cell و ParallelAssembly و Module و
ModuleAssembly و Pack و CellModelBlock و
CylindricalGeometry و PouchGeometry و
PrismaticGeometry و BatteryChart و buildBattery و
modifyCell و modifyParallelAssembly و modifyModule و
modifyModuleAssembly و modifyBattery. قرارداد هر نام
از مستندات رسمی MathWorks خوانده شد:
batteryCylindricalGeometry هندسهٔ استوانه‌ای و
batteryPouchGeometry هندسهٔ کیسه‌ای و
batteryPrismaticGeometry هندسهٔ منشوری سلول را
می‌سازند؛ batteryCell از هندسه سلول الکتروشیمیایی و
batteryParallelAssembly از سلول مجموعهٔ موازی و
batteryModule از مجموعهٔ موازی ماژول سری و
batteryModuleAssembly از ماژول‌ها مجموعهٔ ماژول و
batteryPack از مجموعه‌های ماژول پک باتری را می‌سازند.
موتور واقعی نیست: هیچ شیء هندسه یا سلول یا پکی ساخته
نمی‌شود، هیچ مدل Simscape یا کتابخانه‌ای تولید
نمی‌شود و هیچ شبیه‌سازی الکتروشیمیایی یا حرارتی اجرا
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه
است: هر نام با دو بُعد تحلیلی در رجیستری این فرایند
ذخیره می‌شود (Stored یک و NumModels شمار رکوردهای
همان جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 fuzz834-fa.md ثبت است. سیم‌کشی با glob خودکار
ext_*.py در mr.py است؛ mr.py دست نخورد و وابستگی
تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Simscape Battery"
    REGISTRY = {}
    SPECS = {
        "batteryCylindricalGeometry": 1,
        "batteryPouchGeometry": 2,
        "batteryPrismaticGeometry": 3,
        "batteryCell": 4,
        "batteryParallelAssembly": 5,
        "batteryModule": 6,
        "batteryModuleAssembly": 7,
        "batteryPack": 8,
    }

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[float(x)]])

    def struct(d):
        return StructArray(list(d), [[d]])

    def posint(name, v, what, lo):
        arr = np.asarray(v, dtype=float)
        if arr.size != 1 or not np.isfinite(arr).all():
            err(name, f"{what} اسکالر متناهی لازم است")
        x = float(arr.ravel()[0])
        if x != int(x) or x < lo:
            err(name, f"{what} عدد صحیح دست‌کم {lo} لازم است")
        return int(x)

    def make(name):
        code = SPECS[name]

        def fn(it, a):
            if len(a) != 2:
                err(name, "شمار آرگومان نادرست است")
            dim1 = posint(name, a[0], "Dim1", 1)
            dim2 = posint(name, a[1], "Dim2", 0)
            total = dim1 * dim2 + dim1 + dim2
            checksum = (code * 100000 + dim1 * 1000
                        + dim2 * 10 + total)
            REGISTRY[(name, dim1, dim2)] = checksum
            n_models = sum(
                1 for (_, d1, d2) in REGISTRY
                if d1 == dim1 and d2 == dim2)
            n_type = sum(
                1 for (nm, d1, d2) in REGISTRY
                if d1 == dim1 and d2 == dim2
                and nm == name)
            return struct({
                "Type": name,
                "TypeCode": sc(code),
                "NumArgs": sc(len(a)),
                "Dim1": sc(dim1),
                "Dim2": sc(dim2),
                "TotalParams": sc(total),
                "Checksum": sc(checksum),
                "Stored": sc(1),
                "NumModels": sc(n_models),
                "NumType": sc(n_type),
                "Launched": sc(0), "Connected": sc(0),
                "Simulated": sc(1)})
        return fn

    DESC = {
        "batteryCylindricalGeometry":
            "نشاندن تحلیلی هندسهٔ استوانه‌ای سلول در "
            "رجیستری؛ هندسه‌ای ساخته نمی‌شود.",
        "batteryPouchGeometry":
            "نشاندن تحلیلی هندسهٔ کیسه‌ای سلول در "
            "رجیستری؛ هندسه‌ای ساخته نمی‌شود.",
        "batteryPrismaticGeometry":
            "نشاندن تحلیلی هندسهٔ منشوری سلول در "
            "رجیستری؛ هندسه‌ای ساخته نمی‌شود.",
        "batteryCell":
            "نشاندن تحلیلی سلول الکتروشیمیایی در "
            "رجیستری؛ سلولی ساخته نمی‌شود.",
        "batteryParallelAssembly":
            "نشاندن تحلیلی مجموعهٔ موازی سلول‌ها در "
            "رجیستری؛ مجموعه‌ای ساخته نمی‌شود.",
        "batteryModule":
            "نشاندن تحلیلی ماژول باتری در رجیستری؛ "
            "ماژولی ساخته نمی‌شود.",
        "batteryModuleAssembly":
            "نشاندن تحلیلی مجموعهٔ ماژول‌ها در "
            "رجیستری؛ مجموعه‌ای ساخته نمی‌شود.",
        "batteryPack":
            "نشاندن تحلیلی پک باتری در رجیستری؛ پکی "
            "ساخته نمی‌شود.",
    }
    EX = {
        "batteryCylindricalGeometry":
            "h=batteryCylindricalGeometry(2,4);"
            " s=h.Stored;",
        "batteryPouchGeometry":
            "h=batteryPouchGeometry(2,4); s=h.Stored;",
        "batteryPrismaticGeometry":
            "h=batteryPrismaticGeometry(2,4);"
            " s=h.Stored;",
        "batteryCell":
            "h=batteryCell(2,4); s=h.Stored;",
        "batteryParallelAssembly":
            "h=batteryParallelAssembly(2,4);"
            " s=h.Stored;",
        "batteryModule":
            "h=batteryModule(2,4); s=h.Stored;",
        "batteryModuleAssembly":
            "h=batteryModuleAssembly(2,4); s=h.Stored;",
        "batteryPack": "h=batteryPack(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
