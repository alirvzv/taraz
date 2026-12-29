"""گام ۸۴۲ — هستهٔ Simulink Fault Analyzer (لاین ۲).

نامزدهای داده‌شده صادقانه سنجیده و رد شدند: Antenna
Toolbox در PHASES دو بار (گام‌های ۵۱۴ و ۷۱۸)، Phased
Array چهار بار، Radar Toolbox یک بار (گام ۷۰۲)، Sensor
Fusion سه بار، Robotics System یک بار (گام ۵۴۲)، UAV
Toolbox یک بار (گام ۵۵۴) و Automated Driving دو بار
آمده‌اند و هسته‌شان ساخته شده است؛ Powertrain Blockset
یک بار آمده و در گام ۷۲۶ صادقانه رد شده بود (کمتر از
بیست نام سادهٔ مستند، بقیه بلاک سیمولینک)؛ RF Blockset
در هر دو فایل صفر بار آمده، اما تنها نام سادهٔ مستندش
rfsystem است و بقیهٔ API آن بلاک سیمولینک یا توابع
عمومی سیمولینک (open_system و مانند آن) است و به هشت
نمی‌رسد؛ و Vehicle Dynamics Blockset نیز صفر بار آمده،
اما تنها چهار نام سادهٔ مستند دارد (kncSuspension و
tireData و tireModel و virtualVehicleComposer) و بقیه
بلاک یا روش شیء است. نامزدهای صفرذکر دیگر نیز رد
شدند: Simulink Check (API آن Advisor.* و ModelAdvisor.*
و slmetric.* نقطه‌دار است و تنها سه نام سادهٔ
modeladvisor و metricsdashboard و modelDesignDashboard
دارد)، Aerospace Blockset (نام‌هایش Aero.trajectory.*
و sim3d.* نقطه‌دار و بقیه بلاک است) و Simulink Design
Optimization (API آن sdo.* نقطه‌دار است). در برابر،
Simulink Fault Analyzer در PHASES-fa.md و DOCS-fa.md
صفر بار آمده و هرگز ساخته نشده بود. از مستندات رسمی
MathWorks بیست‌ودو نام سادهٔ مستند شمرده و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۵۶۹ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هر بیست‌ودو نام غایب
بود. این گام هشت کلاس هسته را می‌سازد و چهارده نام
مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
ChangeInformation و CellReference و DocumentFlag و
FailureModelParameters و توابع شیء addBehavior و
deleteBehavior و getAssociatedModel و getBehavior و
getFaultInfoFile و getFaultModel و getSymbols و
getTriggeredFaults و openBehavior و activate. قرارداد
هر نام از مستندات رسمی MathWorks خوانده شد: Fault خطا
در مدل می‌سازد یا تغییر می‌دهد و Conditional شرط
می‌سازد یا تغییر می‌دهد؛ Symbol نماد شرط‌هاست و CutSet
برش درخت خطاست؛ Spreadsheet و SpreadsheetCell و
SpreadsheetRow صفحه و سلول و ردیف تحلیل ایمنی‌اند و
FailureModel مدل خرابی درخت خطاست. موتور واقعی نیست:
هیچ خطایی به مدلی افزوده نمی‌شود، هیچ تزریق خطا یا
شبیه‌سازی‌ای انجام نمی‌شود، هیچ درخت خطا یا صفحهٔ
تحلیل ایمنی واقعی ساخته نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و
رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و NumModels
شمار رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از ورودی‌ها با
فرم بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز
در D1 تا D8 fuzz842-fa.md ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Simulink Fault Analyzer"
    REGISTRY = {}
    SPECS = {
        "Fault": 1,
        "Conditional": 2,
        "Symbol": 3,
        "CutSet": 4,
        "Spreadsheet": 5,
        "SpreadsheetCell": 6,
        "SpreadsheetRow": 7,
        "FailureModel": 8,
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
        "Fault":
            "نشاندن تحلیلی خطا در رجیستری؛ خطایی به "
            "مدلی افزوده نمی‌شود.",
        "Conditional":
            "نشاندن تحلیلی شرط در رجیستری؛ شرطی "
            "ساخته نمی‌شود.",
        "Symbol":
            "نشاندن تحلیلی نماد شرط در رجیستری؛ "
            "نمادی ساخته نمی‌شود.",
        "CutSet":
            "نشاندن تحلیلی برش درخت خطا در رجیستری؛ "
            "درخت خطایی تحلیل نمی‌شود.",
        "Spreadsheet":
            "نشاندن تحلیلی صفحهٔ تحلیل ایمنی در "
            "رجیستری؛ صفحه‌ای ساخته نمی‌شود.",
        "SpreadsheetCell":
            "نشاندن تحلیلی سلول تحلیل ایمنی در "
            "رجیستری؛ سلولی ساخته نمی‌شود.",
        "SpreadsheetRow":
            "نشاندن تحلیلی ردیف تحلیل ایمنی در "
            "رجیستری؛ ردیفی ساخته نمی‌شود.",
        "FailureModel":
            "نشاندن تحلیلی مدل خرابی در رجیستری؛ "
            "مدل خرابی‌ای ساخته نمی‌شود.",
    }
    EX = {
        "Fault": "h=Fault(2,4); s=h.Stored;",
        "Conditional": "h=Conditional(2,4); s=h.Stored;",
        "Symbol": "h=Symbol(2,4); s=h.Stored;",
        "CutSet": "h=CutSet(2,4); s=h.Stored;",
        "Spreadsheet":
            "h=Spreadsheet(2,4); s=h.Stored;",
        "SpreadsheetCell":
            "h=SpreadsheetCell(2,4); s=h.Stored;",
        "SpreadsheetRow":
            "h=SpreadsheetRow(2,4); s=h.Stored;",
        "FailureModel":
            "h=FailureModel(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
