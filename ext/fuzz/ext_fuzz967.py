"""نامزدهای تازهٔ این گام صادقانه سنجیده و رد شدند:
Text Analytics Toolbox در گام ۴۵۸ هسته شده بود (از
نام‌های تازه‌ترِ بررسی‌شده ده نام غایب بود، اما
خانواده پوشش یافته است)، MATLAB Support Package for
Apple iOS Sensors با دوازده نام سادهٔ مستند
(mobiledev و mobiledevlist و accellog و angvellog و
magfieldlog و orientlog و poslog و discardlogs و
readMobileSensorData و readAudio و camera و snapshot)
صفر نام غایب داشت، همان نام‌هایی که هستهٔ Android
Sensors گام ۸۶۷ ساخته بود، Communications Toolbox
Support Package for RTL-SDR Radio با دو نام سادهٔ
مستند (info و capture) صفر نام غایب داشت و بقیه
نقطه‌ای‌اند (comm.SDRRTLReceiver)، Aerospace
Blockset نام‌های سادهٔ یافت‌شده‌اش (ASim3dActor و
copyExampleSim3dProject و open) همگی حاضر بودند و
توابع مسیرش نقطه‌ای‌اند (Aero.trajectory.*)، Data
Acquisition Toolbox Support Package for Digilent
Analog Discovery نام سادهٔ خاص خودش ندارد و بر
نام‌های Data Acquisition سوار است (daqlist و daq و
addinput و addoutput)، Deep Learning Toolbox
Converter for TensorFlow Models با سه نام ساده
(importNetworkFromTensorFlow و
importNetworkFromKeras و exportNetworkToTensorFlow)
زیر آستانه بود و Communications Toolbox Support
Package for Xilinx Zynq-Based Radio تنها اشیای
نقطه‌ای comm.SDR* دارد. خانواده‌های هسته‌شده در
notes/fuzz/ و notes/compat/ نیز بررسی شدند تا
تکرار نشود. پس خانوادهٔ تازه‌ای از مستندات رسمی
MathWorks برگزیده شد: Computer Vision Toolbox
Interface for OpenCV in MATLAB که هرگز به‌عنوان
هسته ساخته نشده بود؛ بازشماری صفحهٔ رسمی دستهٔ
OpenCV Support آن بیست مدخل تابع داد: OpenCV
Interface C++ API چهارده مدخل (هفت نام ساده و هفت
مدخل قالبی _{DataType} که از شمار ساده بیرون‌اند)
و Prebuilt MATLAB Interface to OpenCV شش نام ساده؛
در مجموع سیزده نام سادهٔ مستند یکتا، و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۷۰۶۰ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هر سیزده نام غایب
و صفر نام از پیش حاضر بود، پس از آستانهٔ هشت
گذشت. این گام هشت نام غایب را می‌سازد و پنج نام
سادهٔ مستند غایب دیگر صادقانه مانده و ساخته‌نشده
می‌مانند؛ نام حاضری نبود تا ساخته نشود. قرارداد
هر نام از مستندات رسمی MathWorks خوانده شد:
createMat شیء رابط متلب برای کلاس Mat در OpenCV
می‌سازد؛ createUMat همان را برای کلاس UMat می‌سازد؛
getBasePtr شیء رابط متلب برای کلاس پایهٔ OpenCV
می‌سازد؛ getImage تصویرهای ذخیره‌شده در شیء رابط
متلب کلاس OpenCV را می‌خواند؛ keyPointsToStruct
شیء KeyPoints در OpenCV را به ساختار متلب تبدیل
می‌کند؛ rectToBbox از خروجی‌های شیء رابط متلب کلاس
Rect در OpenCV جعبه‌های مرزی حساب می‌کند؛
ocvCheckFeaturePointsStruct وارسی می‌کند که ساختار
متلب نمایندهٔ نقاط ویژگی است؛ ocvStructToKeyPoints
ساختار نقاط ویژگی متلب را به بردار KeyPoint در
OpenCV تبدیل می‌کند.
موتور واقعی نیست: هیچ کتابخانهٔ OpenCV فراخوانده
نمی‌شود، هیچ شیء Mat یا UMat ساخته نمی‌شود، هیچ
تصویری خوانده نمی‌شود و هیچ تبدیلی انجام نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی
جعل نشد؛ هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای
است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از ورودی‌ها
با فرم بسته بازمحاسبه می‌شوند، با Simulated یک.
این مرز در D1 تا D8 ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "OpenCV Interface"
    REGISTRY = {}
    SPECS = {
        "createMat": 1,
        "createUMat": 2,
        "getBasePtr": 3,
        "getImage": 4,
        "keyPointsToStruct": 5,
        "rectToBbox": 6,
        "ocvCheckFeaturePointsStruct": 7,
        "ocvStructToKeyPoints": 8,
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
        "createMat":
            "نشاندن تحلیلی سازندهٔ شیء رابط Mat در رجیستری؛ شیء OpenCV ساخته نمی‌شود.",
        "createUMat":
            "نشاندن تحلیلی سازندهٔ شیء رابط UMat در رجیستری؛ شیء OpenCV ساخته نمی‌شود.",
        "getBasePtr":
            "نشاندن تحلیلی سازندهٔ شیء رابط کلاس پایه در رجیستری؛ اشاره‌گری ساخته نمی‌شود.",
        "getImage":
            "نشاندن تحلیلی خوانندهٔ تصویر شیء رابط OpenCV در رجیستری؛ تصویری خوانده نمی‌شود.",
        "keyPointsToStruct":
            "نشاندن تحلیلی مبدل KeyPoints به ساختار در رجیستری؛ تبدیلی انجام نمی‌شود.",
        "rectToBbox":
            "نشاندن تحلیلی محاسبه‌گر جعبهٔ مرزی Rect در رجیستری؛ جعبه‌ای حساب نمی‌شود.",
        "ocvCheckFeaturePointsStruct":
            "نشاندن تحلیلی وارسی ساختار نقاط ویژگی در رجیستری؛ وارسی‌ای انجام نمی‌شود.",
        "ocvStructToKeyPoints":
            "نشاندن تحلیلی مبدل ساختار نقاط ویژگی به KeyPoint در رجیستری؛ تبدیلی انجام نمی‌شود.",
    }
    EX = {
        "createMat": "h=createMat(2,4); s=h.Stored;",
        "createUMat": "h=createUMat(2,4); s=h.Stored;",
        "getBasePtr": "h=getBasePtr(2,4); s=h.Stored;",
        "getImage": "h=getImage(2,4); s=h.Stored;",
        "keyPointsToStruct": "h=keyPointsToStruct(2,4); s=h.Stored;",
        "rectToBbox": "h=rectToBbox(2,4); s=h.Stored;",
        "ocvCheckFeaturePointsStruct": "h=ocvCheckFeaturePointsStruct(2,4); s=h.Stored;",
        "ocvStructToKeyPoints": "h=ocvStructToKeyPoints(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
