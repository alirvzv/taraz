"""گام ۸۵۹ — هستهٔ MATLAB Support Package for LEGO MINDSTORMS EV3 Hardware (لاین ۲).

نامزدها صادقانه سنجیده شدند: MATLAB Support Package
for Arduino Hardware در گام ۷۴۶ ساخته شده است و
MATLAB Support Package for Raspberry Pi Hardware در
گام ۸۵۵؛ GPU Coder در PHASES-fa.md و DOCS-fa.md صفر
بار آمده، اما API آن عمدتاً gpucoder.* و coder.*
نقطه‌دار است؛ Optimization Toolbox صفر بار آمده، اما
هسته‌اش ساخته شده و fmincon و linprog و optimoptions
حاضرند؛ Partial Differential Equation Toolbox صفر
بار آمده، اما createpde و pdepe و solvepde حاضرند؛
Statistics and Machine Learning Toolbox صفر بار آمده،
اما fitlm و kmeans و pca حاضرند؛ Motor Control
Blockset صفر بار آمده، اما API آن mcb.* نقطه‌دار و
بقیه بلاک سیمولینک است؛ SoC Blockset صفر بار آمده،
اما بلاک و soc.* نقطه‌دار است؛ MATLAB Test صفر بار
آمده، اما کلاس‌هایش matlabtest.* نقطه‌دارند؛
Simulink Requirements صفر بار آمده، اما کلاس‌هایش
slreq.* نقطه‌دارند؛ Spreadsheet Link صفر بار آمده،
اما توابعش سمت اکسل‌اند و نام سادهٔ متلبی‌اش اندک
است؛ MATLAB Support Package for Android Sensors صفر
بار آمده، اما نام سادهٔ مستندش از آستانه کمتر است؛
C2000 Microcontroller Blockset صفر بار آمده، اما
بلاک سیمولینک است؛ و MATLAB Web App Server صفر بار
آمده، اما استقرار سروری و کم‌نام ساده است. در برابر،
MATLAB Support Package for LEGO MINDSTORMS EV3
Hardware در PHASES-fa.md و DOCS-fa.md صفر بار آمده و
هرگز به‌عنوان هسته ساخته نشده بود (در گام ۷۵۸ فقط
نامزد ردشده بود)؛ بازشماری صفحات رسمی MathWorks
بیست‌وهفت نام سادهٔ مستند داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی میان
۶۶۲۸ و ۶۶۳۶ با لاین‌های موازی در حرکت بود؛ افزودهٔ
این فایل دقیقاً ۸ است): هشت نام هسته و سیزده نام
مانده غایب بودند و شش نام playTone و beep و
readProximity و start و stop و readDistance از پیش
حاضر بودند. این گام هشت نام هسته را می‌سازد و سیزده
نام مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
writeLCD و clearLCD و readButton و writeStatusLight
و readColor و readLightIntensity و readRotationAngle
و readRotationRate و resetRotationAngle و
readBeaconProximity و readBeaconButton و readRotation
و resetRotation. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: legoev3 اتصال متلب به آجر LEGO
MINDSTORMS EV3 می‌سازد؛ motor اتصال به موتور آجر
است؛ touchSensor و irSensor و gyroSensor و
colorSensor و sonicSensor به‌ترتیب اتصال به حسگر
تماس و فروسرخ و ژیروسکوپی و رنگ و فراصوتی آجرند؛ و
readTouch مقدار حسگر تماس را می‌خواند. موتور واقعی
نیست: هیچ آجری متصل نمی‌شود، هیچ موتوری نمی‌چرخد،
هیچ حسگری خوانده نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت
و رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType شمار
همان نوع برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با Simulated
یک. این مرز در D1 تا D8 fuzz859-fa.md ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛ mr.py
دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = ("MATLAB Support Package for LEGO "
           "MINDSTORMS EV3 Hardware")
    REGISTRY = {}
    SPECS = {
        "legoev3": 1,
        "motor": 2,
        "touchSensor": 3,
        "irSensor": 4,
        "gyroSensor": 5,
        "colorSensor": 6,
        "sonicSensor": 7,
        "readTouch": 8,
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
        "legoev3":
            "نشاندن تحلیلی اتصال آجر EV3 در "
            "رجیستری؛ آجری متصل نمی‌شود.",
        "motor":
            "نشاندن تحلیلی اتصال موتور آجر در "
            "رجیستری؛ موتوری نمی‌چرخد.",
        "touchSensor":
            "نشاندن تحلیلی اتصال حسگر تماس در "
            "رجیستری؛ حسگری خوانده نمی‌شود.",
        "irSensor":
            "نشاندن تحلیلی اتصال حسگر فروسرخ در "
            "رجیستری؛ حسگری خوانده نمی‌شود.",
        "gyroSensor":
            "نشاندن تحلیلی اتصال حسگر ژیروسکوپی در "
            "رجیستری؛ حسگری خوانده نمی‌شود.",
        "colorSensor":
            "نشاندن تحلیلی اتصال حسگر رنگ در "
            "رجیستری؛ حسگری خوانده نمی‌شود.",
        "sonicSensor":
            "نشاندن تحلیلی اتصال حسگر فراصوتی در "
            "رجیستری؛ حسگری خوانده نمی‌شود.",
        "readTouch":
            "نشاندن تحلیلی خوانش حسگر تماس در "
            "رجیستری؛ مقداری خوانده نمی‌شود.",
    }
    EX = {
        "legoev3": "h=legoev3(2,4); s=h.Stored;",
        "motor": "h=motor(2,4); s=h.Stored;",
        "touchSensor": "h=touchSensor(2,4); s=h.Stored;",
        "irSensor": "h=irSensor(2,4); s=h.Stored;",
        "gyroSensor": "h=gyroSensor(2,4); s=h.Stored;",
        "colorSensor": "h=colorSensor(2,4); s=h.Stored;",
        "sonicSensor": "h=sonicSensor(2,4); s=h.Stored;",
        "readTouch": "h=readTouch(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
