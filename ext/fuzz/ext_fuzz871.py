"""گام ۸۷۱ — هستهٔ MATLAB Support Package for BeagleBone Black Hardware (لاین ۲).

نخستین نامزد فهرست ماندهٔ fuzz867، یعنی BeagleBone
Black، در PHASES-fa.md و DOCS-fa.md صفر بار آمده و
هرگز به‌عنوان هسته ساخته نشده بود و به آستانه رسید،
پس نامزدهای بعدی (LEGO MINDSTORMS NXT و Simulink
Support Package for Arduino Hardware و ARM Cortex-A
و Altera SoC و Xilinx Zynq و Simulink Coder و IEC
Certification Kit و DO Qualification Kit و Polyspace
Bug Finder و Simulink Report Generator و Apple iOS
Sensors) لازم نشدند و به پس از این گام موکول ماندند؛
هیچ نامی از Android Sensors گام ۸۶۷ در این فایل
ساخته نمی‌شود. بازشماری رده‌های صفحهٔ رسمی MathWorks
سی‌وسه نام سادهٔ مستند داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۶۷۶ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ
این فایل دقیقاً ۸ است): نه نام غایب بودند و
بیست‌وچهار نام از پیش حاضر بودند. این گام هشت نام
هسته را می‌سازد و یک نام مستند دیگر غایب و در مانده
است و ساخته نشد: writeRead. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: beaglebone اتصال
به سخت‌افزار BeagleBone Black است؛ showAllPins
نمودار همهٔ پین‌ها را نشان می‌دهد؛ configureDigitalPin
پین GPIO را ورودی یا خروجی پیکربندی می‌کند؛
enableSerialPort رابط سریال را فعال می‌کند؛
enableI2C رابط I2C را فعال می‌کند؛ enableSPI رابط
SPI را فعال می‌کند؛ enablePWM پین PWM را فعال
می‌کند؛ و writePWMFrequency فرکانس PWM را روی پین
می‌نویسد. موتور واقعی نیست: هیچ برد BeagleBone
Blackی متصل نمی‌شود، هیچ پینی پیکربندی یا فعال
نمی‌شود، هیچ فرکانسی نوشته نمی‌شود و Launched و
Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ
واقعی حالت و رجیستری درحافظه است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored یک
و NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 fuzz871-fa.md ثبت
است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "MATLAB Support Package for BeagleBone Black Hardware"
    REGISTRY = {}
    SPECS = {
        "beaglebone": 1,
        "showAllPins": 2,
        "configureDigitalPin": 3,
        "enableSerialPort": 4,
        "enableI2C": 5,
        "enableSPI": 6,
        "enablePWM": 7,
        "writePWMFrequency": 8,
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
        "beaglebone":
            "نشاندن تحلیلی اتصال BeagleBone Black در رجیستری؛ بردی متصل نمی‌شود.",
        "showAllPins":
            "نشاندن تحلیلی نمودار همهٔ پین‌ها در رجیستری؛ نموداری نمایش داده نمی‌شود.",
        "configureDigitalPin":
            "نشاندن تحلیلی پیکربندی پین GPIO در رجیستری؛ پینی پیکربندی نمی‌شود.",
        "enableSerialPort":
            "نشاندن تحلیلی فعال‌سازی رابط سریال در رجیستری؛ رابطی فعال نمی‌شود.",
        "enableI2C":
            "نشاندن تحلیلی فعال‌سازی رابط I2C در رجیستری؛ رابطی فعال نمی‌شود.",
        "enableSPI":
            "نشاندن تحلیلی فعال‌سازی رابط SPI در رجیستری؛ رابطی فعال نمی‌شود.",
        "enablePWM":
            "نشاندن تحلیلی فعال‌سازی پین PWM در رجیستری؛ پینی فعال نمی‌شود.",
        "writePWMFrequency":
            "نشاندن تحلیلی نوشتن فرکانس PWM در رجیستری؛ فرکانسی نوشته نمی‌شود.",
    }
    EX = {
        "beaglebone": "h=beaglebone(2,4); s=h.Stored;",
        "showAllPins": "h=showAllPins(2,4); s=h.Stored;",
        "configureDigitalPin": "h=configureDigitalPin(2,4); s=h.Stored;",
        "enableSerialPort": "h=enableSerialPort(2,4); s=h.Stored;",
        "enableI2C": "h=enableI2C(2,4); s=h.Stored;",
        "enableSPI": "h=enableSPI(2,4); s=h.Stored;",
        "enablePWM": "h=enablePWM(2,4); s=h.Stored;",
        "writePWMFrequency": "h=writePWMFrequency(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
