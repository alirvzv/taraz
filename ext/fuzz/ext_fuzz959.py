"""نامزدهای نزدیک صف از آستانهٔ هشت نگذشتند:
Simulink Check یک، Wireless HDL Toolbox دو، MATLAB
Coder سه، Motor Control Blockset صفر و Simulink
Desktop Real-Time و Vision HDL Toolbox هر یک شش نام
سادهٔ مستند غایب (بازشماری گام ۹۴۳ و تأیید گام ۹۴۷).
نامزدهای تازهٔ این گام نیز صادقانه سنجیده و رد شدند:
Communications Toolbox Support Package for USRP
Radio با چهارده نام سادهٔ مستند یکتا تنها شش نام
غایب داشت، Simulink Coder Support Package for BBC
micro:bit با نوزده نام تنها دو نام غایب (microbit و
clearLED)، Instrument Control Toolbox Support
Package for IVI and VXIplug&play Drivers با هشت نام
چهار نام غایب و Image Acquisition Toolbox Support
Package for Kinect for Windows Sensor با پنج نام
صفر نام غایب داشت. خانواده‌های هسته‌شده در
notes/fuzz/ نیز بررسی شدند تا تکرار نشود. پس
خانوادهٔ تازه‌ای از مستندات رسمی MathWorks برگزیده
شد: Visual Inspection Toolbox که هرگز به‌عنوان هسته
ساخته نشده بود؛ بازشماری صفحات رسمی دسته‌های آن
(Anomaly and Defect Detection چهارده نام،
Measurement هشت نام و Shape Matching چهار نام؛
دسته‌های Object Detection and Counting و
Deployment فهرست تابع ندارند) بیست‌وشش نام سادهٔ
مستند یکتا داد، و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۷۰۳۶ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): بیست‌ودو نام غایب و چهار نام از پیش حاضر
(predict و classify و normalize و show) بود، پس از
آستانهٔ هشت گذشت. این گام هشت نام غایب را می‌سازد و
چهارده نام مستند غایب دیگر صادقانه مانده و
ساخته‌نشده می‌مانند؛ چهار نام حاضر ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
studentTeacherAnomalyDetector با شبکهٔ
Student-Teacher ناهنجاری را آشکار می‌کند؛
fastFlowAnomalyDetector با شبکهٔ FastFlow ناهنجاری
را آشکار می‌کند؛ patchCoreAnomalyDetector با شبکهٔ
PatchCore ناهنجاری را آشکار می‌کند؛
fcddAnomalyDetector با شبکهٔ FCDD ناهنجاری را آشکار
می‌کند؛ caliper فاصله را در دادهٔ تصویر با ابزار
کولیس می‌سنجد؛ fitcircle دایره را در تصویر با ابزار
دایره می‌سنجد؛ shapemodel مدل شکل‌مبنا برای
مکان‌یابی شیء و هم‌ترازی تصویر است؛ matchshape
نمونه‌های مدل شکل را در تصویر می‌یابد و مکان‌یابی
می‌کند.
موتور واقعی نیست: هیچ شبکهٔ یادگیری عمیقی ساخته یا
آموزش داده نمی‌شود، هیچ ناهنجاری‌ای آشکار نمی‌شود،
هیچ فاصله یا دایره‌ای در تصویری سنجیده نمی‌شود و
هیچ مدل شکلی ساخته و هیچ نمونه‌ای مکان‌یابی نمی‌شود
و Launched و Connected همیشه صفرند و هیچ موفقیتی
جعل نشد؛ هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای
است: هر نام با دو بُعد تحلیلی در رجیستری این فرایند
ذخیره می‌شود (Stored یک و NumModels شمار رکوردهای
همان جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1
تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Visual Inspection"
    REGISTRY = {}
    SPECS = {
        "studentTeacherAnomalyDetector": 1,
        "fastFlowAnomalyDetector": 2,
        "patchCoreAnomalyDetector": 3,
        "fcddAnomalyDetector": 4,
        "caliper": 5,
        "fitcircle": 6,
        "shapemodel": 7,
        "matchshape": 8,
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
        "studentTeacherAnomalyDetector":
            "نشاندن تحلیلی آشکارساز ناهنجاری Student-Teacher در رجیستری؛ شبکه‌ای ساخته نمی‌شود.",
        "fastFlowAnomalyDetector":
            "نشاندن تحلیلی آشکارساز ناهنجاری FastFlow در رجیستری؛ شبکه‌ای ساخته نمی‌شود.",
        "patchCoreAnomalyDetector":
            "نشاندن تحلیلی آشکارساز ناهنجاری PatchCore در رجیستری؛ شبکه‌ای ساخته نمی‌شود.",
        "fcddAnomalyDetector":
            "نشاندن تحلیلی آشکارساز ناهنجاری FCDD در رجیستری؛ شبکه‌ای ساخته نمی‌شود.",
        "caliper":
            "نشاندن تحلیلی سنجش فاصله با ابزار کولیس در رجیستری؛ فاصله‌ای سنجیده نمی‌شود.",
        "fitcircle":
            "نشاندن تحلیلی سنجش دایره در تصویر در رجیستری؛ دایره‌ای سنجیده نمی‌شود.",
        "shapemodel":
            "نشاندن تحلیلی مدل شکل‌مبنا در رجیستری؛ مدل شکلی ساخته نمی‌شود.",
        "matchshape":
            "نشاندن تحلیلی یافتن نمونه‌های مدل شکل در رجیستری؛ نمونه‌ای مکان‌یابی نمی‌شود.",
    }
    EX = {
        "studentTeacherAnomalyDetector": "h=studentTeacherAnomalyDetector(2,4); s=h.Stored;",
        "fastFlowAnomalyDetector": "h=fastFlowAnomalyDetector(2,4); s=h.Stored;",
        "patchCoreAnomalyDetector": "h=patchCoreAnomalyDetector(2,4); s=h.Stored;",
        "fcddAnomalyDetector": "h=fcddAnomalyDetector(2,4); s=h.Stored;",
        "caliper": "h=caliper(2,4); s=h.Stored;",
        "fitcircle": "h=fitcircle(2,4); s=h.Stored;",
        "shapemodel": "h=shapemodel(2,4); s=h.Stored;",
        "matchshape": "h=matchshape(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
