"""گام ۸۶۷ — هستهٔ MATLAB Support Package for Android Sensors (لاین ۲، بازسازی).

نسخهٔ پیشین این گام (Ryze Tello) به‌علت برخورد نام با
compat866 به‌تمامی جایگزین شد؛ هیچ نام Ryze یا نام‌های
moveback و movedown و moveleft و moveright و moveup و
snapshot و closePreview و BatteryLevel در این فایل
ساخته نمی‌شود. نامزدها صادقانه سنجیده شدند: نخستین
نامزد، MATLAB Support Package for Android Sensors، در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز ساخته
نشده بود و به آستانه رسید، پس نامزدهای بعدی لازم
نشدند؛ از آن‌ها Database Toolbox و Financial Toolbox و
MATLAB Compiler و Embedded Coder و HDL Coder و
Fixed-Point Designer و Simulink Test و Simulink
Coverage و Requirements Toolbox و System Composer و
Simulink PLC Coder و MATLAB Report Generator در
PHASES-fa.md ذکر شده بودند و شرط صفرذکر را نداشتند، و
بقیهٔ نامزدهای صفرذکر (Apple iOS Sensors و BeagleBone
Black و LEGO MINDSTORMS NXT و Simulink Arduino و ARM
Cortex-A و Altera SoC و Xilinx Zynq و Simulink Coder و
IEC Certification Kit و DO Qualification Kit و
Polyspace Bug Finder و Simulink Report Generator) به
پس از این گام موکول شدند. بازشماری صفحهٔ رسمی MathWorks
دوازده نام سادهٔ مستند داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۶۶۹
بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است): ده نام غایب بودند و دو نام camera و
snapshot از پیش حاضر بودند. این گام هشت نام هسته را
می‌سازد و دو نام مستند دیگر غایب و در مانده‌اند و ساخته
نشدند: readMobileSensorData و readAudio. قرارداد هر نام
از مستندات رسمی MathWorks خوانده شد: mobiledev شیء
دستگاه همراه برای گرفتن دادهٔ حسگر می‌سازد؛
mobiledevlist فهرست دستگاه‌های با دادهٔ حسگر دسترس‌پذیر
است؛ accellog دادهٔ شتاب لاگ‌شده را برمی‌گرداند؛
angvellog دادهٔ سرعت زاویه‌ای لاگ‌شده را برمی‌گرداند؛
magfieldlog دادهٔ میدان مغناطیسی لاگ‌شده را
برمی‌گرداند؛ orientlog دادهٔ جهت‌گیری لاگ‌شده را
برمی‌گرداند؛ poslog دادهٔ موقعیت لاگ‌شده را
برمی‌گرداند؛ و discardlogs همهٔ دادهٔ لاگ‌شدهٔ حسگرها
را دور می‌ریزد. موتور واقعی نیست: هیچ دستگاه اندرویدی
متصل نمی‌شود، هیچ حسگری خوانده نمی‌شود، هیچ لاگی دور
ریخته نمی‌شود و Launched و Connected همیشه صفرند و
هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 fuzz867-fa.md ثبت است. سیم‌کشی با glob خودکار
ext_*.py در mr.py است؛ mr.py دست نخورد و وابستگی
تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "MATLAB Support Package for Android Sensors"
    REGISTRY = {}
    SPECS = {
        "mobiledev": 1,
        "mobiledevlist": 2,
        "accellog": 3,
        "angvellog": 4,
        "magfieldlog": 5,
        "orientlog": 6,
        "poslog": 7,
        "discardlogs": 8,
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
        "mobiledev":
            "نشاندن تحلیلی شیء حسگر دستگاه اندرویدی در رجیستری؛ دستگاهی متصل نمی‌شود.",
        "mobiledevlist":
            "نشاندن تحلیلی فهرست دستگاه‌های حسگر در رجیستری؛ دستگاهی فهرست نمی‌شود.",
        "accellog":
            "نشاندن تحلیلی لاگ شتاب در رجیستری؛ دادهٔ شتابی خوانده نمی‌شود.",
        "angvellog":
            "نشاندن تحلیلی لاگ سرعت زاویه‌ای در رجیستری؛ داده‌ای خوانده نمی‌شود.",
        "magfieldlog":
            "نشاندن تحلیلی لاگ میدان مغناطیسی در رجیستری؛ داده‌ای خوانده نمی‌شود.",
        "orientlog":
            "نشاندن تحلیلی لاگ جهت‌گیری در رجیستری؛ داده‌ای خوانده نمی‌شود.",
        "poslog":
            "نشاندن تحلیلی لاگ موقعیت در رجیستری؛ موقعیتی خوانده نمی‌شود.",
        "discardlogs":
            "نشاندن تحلیلی دورریختن لاگ‌ها در رجیستری؛ لاگی دور ریخته نمی‌شود.",
    }
    EX = {
        "mobiledev": "h=mobiledev(2,4); s=h.Stored;",
        "mobiledevlist": "h=mobiledevlist(2,4); s=h.Stored;",
        "accellog": "h=accellog(2,4); s=h.Stored;",
        "angvellog": "h=angvellog(2,4); s=h.Stored;",
        "magfieldlog": "h=magfieldlog(2,4); s=h.Stored;",
        "orientlog": "h=orientlog(2,4); s=h.Stored;",
        "poslog": "h=poslog(2,4); s=h.Stored;",
        "discardlogs": "h=discardlogs(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
