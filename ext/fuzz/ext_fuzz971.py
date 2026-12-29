"""نامزدهای این گام صادقانه سنجیده و رد شدند: همهٔ
جعبه‌ابزارهای نامزدِ فهرست آغازین پیش‌تر هسته شده
بودند — MATLAB Coder تنها سه نام سادهٔ غایب داشت
(بازشماری گام‌های ۹۴۳ و ۹۶۳؛ codegen و
analyzeNetworkForCodegen حاضرند) و Simulink Coder
گام ۸۷۵ و Embedded Coder گام ۸۰۲ و HDL Coder گام
۶۷۸ و Fixed-Point Designer گام‌های ۴۹۴ و ۶۷۴ و
SimBiology گام ۷۳۸ و Bioinformatics گام‌های ۴۵۴ و
۵۸۲ و Aerospace گام‌های ۴۲۲ و ۵۹۸ و Mapping
گام‌های ۴۲۶ و ۴۷۸ و ۵۹۰ و Navigation گام ۵۳۸ و
Robotics System گام‌های ۴۳۴ و ۵۴۲ و UAV گام ۵۵۴ و
Automated Driving گام ۵۶۲ و Lidar گام‌های ۴۶۶ و
۵۷۴ و Radar گام ۷۰۲ و Phased Array گام‌های ۴۷۰ و
۴۹۸ و ۸۸۷ و Antenna گام‌های ۵۱۴ و ۷۱۸ و RF
گام‌های ۴۳۰ و ۵۱۸ و Mixed-Signal Blockset گام ۸۳۸
و SerDes ماندهٔ گام ۷۲۲ هسته شده بودند (grep در
notes/fuzz/ و PHASES-fa.md). نامزدهای تازهٔ این
گام نیز سنجیده و رد شدند: Deep Learning Toolbox
Converter for ONNX Model Format با پنج نام تابعی
سادهٔ مستند (importNetworkFromONNX و
importONNXFunction و exportONNXNetwork و دو نام
کهنهٔ importONNXNetwork و importONNXLayers) و یک
شیء ONNXParameters، هر شش غایب اما زیر آستانه بود؛
هم‌نشینی Gazebo در Robotics System Toolbox هفت نام
تابعی سادهٔ مستند داشت (gzinit و gzjoint و gzlink و
gzmodel و gzworld و gazebogenmsg و
packageGazeboPlugin) هر هفت غایب، اما نام هشتم
robotgazebolib نام کتابخانهٔ بلوک است نه مرجع تابع،
پس زیر آستانه ماند؛ و Image Acquisition Toolbox
Support Package for GigE Vision Hardware با هفت نام
سادهٔ مستند تنها سه نام غایب داشت (gigecamlist و
gigecam و executeCommand؛ commands و snapshot و
preview و closepreview حاضرند). خانواده‌های
هسته‌شده در notes/fuzz/ و notes/compat/ نیز بررسی
شدند تا تکرار نشود. پس خانوادهٔ تازه‌ای از
مستندات رسمی MathWorks برگزیده شد: Radar Toolbox
Support Package for Texas Instruments mmWave Radar
Sensors که هرگز به‌عنوان هسته ساخته نشده بود و در
notes/fuzz/ و notes/compat/ و PHASES-fa.md هیچ
نشانی از mmWave یا dca1000 نیست؛ بازشماری دو صفحهٔ
رسمی دستهٔ آن چهارده نام سادهٔ مستند یکتا داد:
Connectivity to TI mmWave Radar Sensor Evaluation
Modules شش نام و Connectivity to TI mmWave Radar
and DCA1000EVM to Capture Raw ADC Data ده نام، با
دو نام مشترک (mmWaveRadarSetup و release در هر دو
دسته آمده‌اند و flush و release و info و step و
read از پیش حاضرند)؛ در مجموع چهارده نام یکتا، و
پیش از ساخت در برابر mr.BUILTINS راستی‌آزمایی شد
(جمع کل هنگام بررسی ۷۰۸۴ بود و با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است): نه
نام غایب و پنج نام از پیش حاضر بود، پس از آستانهٔ
هشت گذشت. این گام هشت نام غایب را می‌سازد و یک
نام سادهٔ مستند غایب دیگر (hasData) صادقانه مانده
و ساخته‌نشده می‌ماند؛ پنج نام حاضر ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده
شد: mmWaveRadar به حسگرهای رادار mmWave شرکت
Texas Instruments وصل می‌شود و آشکارسازی اشیا و
سنجش‌های دیگر را می‌خواند؛ mmWaveRadarSetup
صفحه‌های راه‌اندازی سخت‌افزار برای پیکربندی
حسگرهای رادار mmWave شرکت TI را باز می‌کند؛
sendCommand فرمان سریال خام به رادار mmWave شرکت
TI می‌فرستد؛ dca1000 به حسگر رادار mmWave شرکت TI
و DCA1000EVM وصل می‌شود تا دادهٔ خام ADC بگیرد؛
startRecording دادهٔ خام ADC رادار mmWave شرکت TI
را با DCA1000EVM می‌خواند و در فایل‌های رایانهٔ
میزبان ثبت می‌کند؛ stopRecording ثبت دادهٔ خام
ADC رادار mmWave شرکت TI با DCA1000EVM را متوقف
می‌کند؛ isRecording وضعیت ثبت دادهٔ خام ADC
(دادهٔ IQ) را وارسی می‌کند؛ dca1000FileReader شیء
خوانندهٔ فایل برای خواندن دادهٔ IQ به‌صورت مکعب‌های
دادهٔ رادار از فایل‌های دودویی است.
موتور واقعی نیست: هیچ حسگر راداری وصل نمی‌شود،
هیچ فرمانی فرستاده نمی‌شود، هیچ دادهٔ ADC گرفته یا
ثبت نمی‌شود و هیچ فایلی خوانده نمی‌شود و Launched
و Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛
هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای است: هر
نام با دو بُعد تحلیلی در رجیستری این فرایند ذخیره
می‌شود (Stored یک و NumModels شمار رکوردهای همان
جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1
تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "TI mmWave Radar"
    REGISTRY = {}
    SPECS = {
        "mmWaveRadar": 1,
        "mmWaveRadarSetup": 2,
        "sendCommand": 3,
        "dca1000": 4,
        "startRecording": 5,
        "stopRecording": 6,
        "isRecording": 7,
        "dca1000FileReader": 8,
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
        "mmWaveRadar":
            "نشاندن تحلیلی اتصال حسگر رادار mmWave در رجیستری؛ حسگری وصل نمی‌شود.",
        "mmWaveRadarSetup":
            "نشاندن تحلیلی راه‌اندازی سخت‌افزار رادار mmWave در رجیستری؛ صفحه‌ای باز نمی‌شود.",
        "sendCommand":
            "نشاندن تحلیلی فرمان سریال خام رادار mmWave در رجیستری؛ فرمانی فرستاده نمی‌شود.",
        "dca1000":
            "نشاندن تحلیلی اتصال DCA1000EVM در رجیستری؛ دادهٔ ADC گرفته نمی‌شود.",
        "startRecording":
            "نشاندن تحلیلی آغاز ثبت دادهٔ خام ADC در رجیستری؛ ثبتی آغاز نمی‌شود.",
        "stopRecording":
            "نشاندن تحلیلی توقف ثبت دادهٔ خام ADC در رجیستری؛ ثبتی متوقف نمی‌شود.",
        "isRecording":
            "نشاندن تحلیلی وارسی وضعیت ثبت دادهٔ IQ در رجیستری؛ وضعیتی وارسی نمی‌شود.",
        "dca1000FileReader":
            "نشاندن تحلیلی خوانندهٔ فایل IQ در رجیستری؛ فایلی خوانده نمی‌شود.",
    }
    EX = {
        "mmWaveRadar": "h=mmWaveRadar(2,4); s=h.Stored;",
        "mmWaveRadarSetup": "h=mmWaveRadarSetup(2,4); s=h.Stored;",
        "sendCommand": "h=sendCommand(2,4); s=h.Stored;",
        "dca1000": "h=dca1000(2,4); s=h.Stored;",
        "startRecording": "h=startRecording(2,4); s=h.Stored;",
        "stopRecording": "h=stopRecording(2,4); s=h.Stored;",
        "isRecording": "h=isRecording(2,4); s=h.Stored;",
        "dca1000FileReader": "h=dca1000FileReader(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
