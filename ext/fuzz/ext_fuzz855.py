"""گام ۸۵۵ — هستهٔ MATLAB Support Package for Raspberry Pi Hardware (لاین ۲).

نامزدهای صفرذکر صادقانه سنجیده و رد شدند: GPU Coder
در PHASES-fa.md و DOCS-fa.md صفر بار آمده، اما API آن
عمدتاً gpucoder.* و coder.* نقطه‌دار است؛ Optimization
Toolbox صفر بار آمده، اما هسته‌اش ساخته شده و fmincon و
linprog و optimoptions حاضرند؛ Partial Differential
Equation Toolbox صفر بار آمده، اما createpde و pdepe و
solvepde حاضرند؛ Statistics and Machine Learning
Toolbox صفر بار آمده، اما fitlm و kmeans و pca حاضرند؛
Motor Control Blockset صفر بار آمده، اما API آن mcb.*
نقطه‌دار و بقیه بلاک سیمولینک است؛ SoC Blockset صفر بار
آمده، اما بلاک و soc.* نقطه‌دار است؛ DDS Blockset صفر
بار آمده، اما در گام ۶۷۸ نقطه‌دار ثبت شد؛ MATLAB Test
صفر بار آمده، اما کلاس‌هایش matlabtest.* نقطه‌دارند؛
Simulink Requirements صفر بار آمده، اما کلاس‌هایش
slreq.* نقطه‌دارند؛ Spreadsheet Link صفر بار آمده، اما
توابعش سمت اکسل‌اند و نام سادهٔ متلبی‌اش اندک است؛
MATLAB Support Package for Android Sensors صفر بار
آمده، اما نام سادهٔ مستندش از آستانه کمتر است؛ C2000
Microcontroller Blockset صفر بار آمده، اما بلاک
سیمولینک است؛ و MATLAB Web App Server صفر بار آمده،
اما استقرار سروری و کم‌نام ساده است. در برابر، MATLAB
Support Package for Raspberry Pi Hardware در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز به‌عنوان
هسته ساخته نشده بود؛ بازشماری صفحات رسمی MathWorks
سی‌وچهار نام سادهٔ مستند داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۶۱۲
بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است): هشت نام هسته و پانزده نام مانده غایب
بودند و یازده نام canChannel و scanI2CBus و readFrame
و readHumidity و readPressure و readTemperature و
configurePin و readDigitalPin و writeDigitalPin و
readAcceleration و readMagneticField از پیش حاضر بودند.
این گام هشت نام هسته را می‌سازد و پانزده نام مستند دیگر
غایب و در مانده‌اند و ساخته نشدند: showPins و writeLED
و showLEDs و system و openShell و getFile و putFile و
deleteFile و enableCAN و disableCAN و snapshot و
readJoystick و displayImage و writePixel و
clearLEDMatrix. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: raspi اتصال متلب به برد Raspberry
Pi می‌سازد؛ i2cdev و spidev و serialdev به‌ترتیب اتصال
به دستگاه I2C و SPI و سریال روی بردند؛ cameraboard
اتصال به برد دوربین و webcam اتصال به وب‌کم برد است؛
sensehat اتصال به برد افزونهٔ Sense HAT است؛ و
raspilist بردهای Raspberry Pi در دسترس اتصال MATLAB
Online را فهرست می‌کند. موتور واقعی نیست: هیچ بردی
متصل نمی‌شود، هیچ داده‌ای از گذرگاه خوانده یا نوشته
نمی‌شود، هیچ تصویری گرفته نمی‌شود و Launched و
Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ
واقعی حالت و رجیستری درحافظه است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored یک
و NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 fuzz855-fa.md ثبت
است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "MATLAB Support Package for Raspberry Pi Hardware"
    REGISTRY = {}
    SPECS = {
        "raspi": 1,
        "i2cdev": 2,
        "spidev": 3,
        "serialdev": 4,
        "cameraboard": 5,
        "webcam": 6,
        "sensehat": 7,
        "raspilist": 8,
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
        "raspi":
            "نشاندن تحلیلی اتصال برد Raspberry Pi در "
            "رجیستری؛ بردی متصل نمی‌شود.",
        "i2cdev":
            "نشاندن تحلیلی اتصال دستگاه I2C در "
            "رجیستری؛ گذرگاهی خوانده نمی‌شود.",
        "spidev":
            "نشاندن تحلیلی اتصال دستگاه SPI در "
            "رجیستری؛ گذرگاهی خوانده نمی‌شود.",
        "serialdev":
            "نشاندن تحلیلی اتصال دستگاه سریال در "
            "رجیستری؛ داده‌ای جابه‌جا نمی‌شود.",
        "cameraboard":
            "نشاندن تحلیلی اتصال برد دوربین در "
            "رجیستری؛ تصویری گرفته نمی‌شود.",
        "webcam":
            "نشاندن تحلیلی اتصال وب‌کم برد در "
            "رجیستری؛ تصویری گرفته نمی‌شود.",
        "sensehat":
            "نشاندن تحلیلی اتصال Sense HAT در "
            "رجیستری؛ حسگری خوانده نمی‌شود.",
        "raspilist":
            "نشاندن تحلیلی فهرست بردها در رجیستری؛ "
            "بردی فهرست نمی‌شود.",
    }
    EX = {
        "raspi": "h=raspi(2,4); s=h.Stored;",
        "i2cdev": "h=i2cdev(2,4); s=h.Stored;",
        "spidev": "h=spidev(2,4); s=h.Stored;",
        "serialdev": "h=serialdev(2,4); s=h.Stored;",
        "cameraboard": "h=cameraboard(2,4); s=h.Stored;",
        "webcam": "h=webcam(2,4); s=h.Stored;",
        "sensehat": "h=sensehat(2,4); s=h.Stored;",
        "raspilist": "h=raspilist(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
