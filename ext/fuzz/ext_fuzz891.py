"""نامزدهای تازه به ترتیب سنجیده شدند و شش نامزد
صادقانه رد شدند: Model-Based Calibration Toolbox
چهارده نام سادهٔ مستند بررسی‌شده دارد (fitlookupn و
calibratepmsm و xregstatsmodel و mbcproject و
mbcrunner و نه نام روشی) که هر چهارده غایب‌اند، پس
شمار غایبش چهارده و زیر آستانهٔ شانزده است؛ SoC
Blockset هفت نام سادهٔ مستند دارد (socModelAnalyzer
و socFunctionAnalyzer و socAlgorithmAnalyzerReport و
socExportReferenceDesign و socTaskSchedulability و
socCreateModel و socModelBuilder) و با چهار نام
بستهٔ پشتیبانی AMD یعنی fpga و jtagchain و
xilinxsoc و zynqlib یازده نام بررسی‌شده و هر یازده
غایب است، پس شمار غایبش یازده است؛ Spreadsheet Link
ده نام سادهٔ مستند دارد (mlappendmatrix و mlauto و
mlclose و mldelete و mlgetmatrix و mlgetvar و
mlputmatrix و mlputvar و mlstartdir و mluse) که هر
ده غایب‌اند، پس شمار غایبش ده است؛ Simulink Design
Optimization شانزده نام سادهٔ مستند بررسی‌شده دارد
که دوازده نام حاضر و تنها چهار نام prepareToDeploy
و updateIOData و restore و evalRequirement غایب است
و بقیهٔ API آن sdo.* نقطه‌دار است، پس شمار غایبش
چهار است؛ Simscape Multibody چهار نام سادهٔ مستند
دارد (smnew و sm_lib و smimport و smexportonshape)
که هر چهار غایب‌اند، پس شمار غایبش چهار است؛ و
Motor Control Blockset شش نام مستند بررسی‌شده‌اش
همه mcb.* نقطه‌دارند و نام ساده‌اش صفر است. نامزد
بعدی، MATLAB Coder Support Package for NVIDIA Jetson
and NVIDIA DRIVE Platforms، در PHASES-fa.md و
DOCS-fa.md صفر بار آمده و هرگز به‌عنوان هسته ساخته
نشده بود و به آستانه رسید. بازشماری نام‌های سادهٔ
مستند رسمی MathWorks در صفحهٔ استقرار روی سخت‌افزار
NVIDIA سی‌وپنج نام داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۷۶۴ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ
این فایل دقیقاً ۸ است): بیست نام غایب بودند و
پانزده نام از پیش حاضر بودند. این گام هشت نام هسته
را می‌سازد و دوازده نام مستند دیگر غایب و در مانده
است و ساخته نشد: play و image و getL4TVersion و
getPdkorSdkVersion و getDisplayEnvironment و
setDisplayEnvironment و runExecutable و workspaceDir
و setPILTimeout و modbus و codegen و drive. قرارداد
هر نام از مستندات رسمی MathWorks خوانده شد: jetson
اتصال به سخت‌افزار NVIDIA Jetson می‌سازد؛
audiocapture اتصال میان دستگاه ورودی صوتی و
سخت‌افزار NVIDIA است؛ audioplayer اتصال میان دستگاه
خروجی صوتی و سخت‌افزار NVIDIA است؛ imageDisplay شیء
نمایش NVIDIA است؛ velodynelidar اتصال به حسگر
Velodyne LiDAR است؛ getCameraList فهرست دوربین‌های
موجود روی سخت‌افزار NVIDIA را می‌دهد؛
listAudioDevices فهرست دستگاه‌های صوتی موجود روی
سخت‌افزار NVIDIA را می‌دهد؛ و updatePeripheralInfo
فهرست پیرامونی‌های متصل به سخت‌افزار هدف را پویش و
به‌روز می‌کند. موتور واقعی نیست: هیچ سخت‌افزار
Jetson یا DRIVE یا دوربین یا دستگاه صوتی یا لایداری
وصل نمی‌شود، هیچ اجرایی روی هدف راه نمی‌افتد و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است: هر نام
با دو بُعد تحلیلی در رجیستری این فرایند ذخیره می‌شود
(Stored یک و NumModels شمار رکوردهای همان جفت بُعد
و NumType شمار همان نوع برای آن جفت) و TotalParams
و Checksum از ورودی‌ها با فرم بسته بازمحاسبه
می‌شوند، با Simulated یک. این مرز در D1 تا D8
fuzz891-fa.md ثبت است. سیم‌کشی با glob خودکار
ext_*.py در mr.py است؛ mr.py دست نخورد و وابستگی
تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = ("MATLAB Coder Support Package for NVIDIA "
           "Jetson and NVIDIA DRIVE Platforms")
    REGISTRY = {}
    SPECS = {
        "jetson": 1,
        "audiocapture": 2,
        "audioplayer": 3,
        "imageDisplay": 4,
        "velodynelidar": 5,
        "getCameraList": 6,
        "listAudioDevices": 7,
        "updatePeripheralInfo": 8,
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
        "jetson":
            "نشاندن تحلیلی اتصال Jetson در رجیستری؛ سخت‌افزاری وصل نمی‌شود.",
        "audiocapture":
            "نشاندن تحلیلی اتصال ورودی صوتی در رجیستری؛ دستگاهی وصل نمی‌شود.",
        "audioplayer":
            "نشاندن تحلیلی اتصال خروجی صوتی در رجیستری؛ دستگاهی وصل نمی‌شود.",
        "imageDisplay":
            "نشاندن تحلیلی شیء نمایش NVIDIA در رجیستری؛ نمایشی ساخته نمی‌شود.",
        "velodynelidar":
            "نشاندن تحلیلی اتصال Velodyne LiDAR در رجیستری؛ حسگری وصل نمی‌شود.",
        "getCameraList":
            "نشاندن تحلیلی فهرست دوربین‌ها در رجیستری؛ دوربینی پویش نمی‌شود.",
        "listAudioDevices":
            "نشاندن تحلیلی فهرست دستگاه‌های صوتی در رجیستری؛ دستگاهی پویش نمی‌شود.",
        "updatePeripheralInfo":
            "نشاندن تحلیلی به‌روزرسانی پیرامونی‌ها در رجیستری؛ پیرامونی‌ای پویش نمی‌شود.",
    }
    EX = {
        "jetson": "h=jetson(2,4); s=h.Stored;",
        "audiocapture": "h=audiocapture(2,4); s=h.Stored;",
        "audioplayer": "h=audioplayer(2,4); s=h.Stored;",
        "imageDisplay": "h=imageDisplay(2,4); s=h.Stored;",
        "velodynelidar": "h=velodynelidar(2,4); s=h.Stored;",
        "getCameraList": "h=getCameraList(2,4); s=h.Stored;",
        "listAudioDevices": "h=listAudioDevices(2,4); s=h.Stored;",
        "updatePeripheralInfo": "h=updatePeripheralInfo(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
