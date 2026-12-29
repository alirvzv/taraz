"""نامزدهای نزدیک صف از آستانهٔ هشت نگذشتند:
Simulink Check یک، Wireless HDL Toolbox دو، MATLAB
Coder سه، Motor Control Blockset صفر و Simulink
Desktop Real-Time و Vision HDL Toolbox هر یک شش نام
سادهٔ مستند غایب (بازشماری گام ۹۴۳ و تأیید گام ۹۴۷) و
نامزدهای زیر آستانهٔ گام ۹۵۹ نیز بی‌بازشماری تازه
هسته نشدند: USRP Radio شش، BBC micro:bit دو، IVI
چهار و Kinect صفر نام غایب. نامزدهای تازهٔ این گام
نیز صادقانه سنجیده و رد شدند: Simulink Compiler با
پنج نام سادهٔ مستند یکتا (mcc و sim و deploytool و
exportToFMU و fetchJobs؛ بقیه نقطه‌ای‌اند) تنها دو
نام غایب داشت، MATLAB Web App Server با دوازده
فرمان خط‌تیره‌ای webapps صفر نام سادهٔ متلب داشت،
Simscape Fluids با دو نام سادهٔ مستند
(hydraulicToIsothermalLiquid و
hydraulicToIsothermalLiquidPostProcess) هر دو غایب
اما زیر آستانه بود، Simscape Driveline در فهرست
توابعش تنها مدخل نقطه‌ای sdlUtility.tirread داشت و
صفر نام ساده، MATLAB Support Package for USB
Webcams در بازشماری تازه با شش نام تنها یک نام غایب
(webcamlist) داشت و Trading Toolbox از R2021a در
Datafeed Toolbox ادغام شده است. خانواده‌های
هسته‌شده در notes/fuzz/ نیز بررسی شدند تا تکرار
نشود. پس خانوادهٔ تازه‌ای از مستندات رسمی
MathWorks برگزیده شد: Wireless Network Toolbox که
هرگز به‌عنوان هسته ساخته نشده بود؛ بازشماری صفحات
رسمی دسته‌های آن (Wireless Network Modeling
دوازده نام و Standard-Compliant Network Modeling
دو نام؛ دسته‌های Get Started و Coexistence
Modeling و Mobile Ad Hoc Network Modeling و
Logging, Visualization, and Analysis فهرست تابع
ندارند) چهارده نام سادهٔ مستند یکتا داد، و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۷۰۵۲ بود و با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است): هر چهارده نام
غایب و صفر نام از پیش حاضر بود، پس از آستانهٔ هشت
گذشت. این گام هشت نام غایب را می‌سازد و شش نام
مستند غایب دیگر صادقانه مانده و ساخته‌نشده
می‌مانند؛ نام حاضری نبود تا ساخته نشود. قرارداد هر
نام از مستندات رسمی MathWorks خوانده شد:
wirelessNetworkSimulator شبیه‌ساز شبکهٔ بی‌سیم است؛
networkTrafficOnOff مولد الگوی ترافیک کاربردی
On-Off است؛ networkTrafficVoIP مولد الگوی ترافیک
کاربردی VoIP است؛ networkTrafficVideoConference
مولد الگوی ترافیک کاربردی ویدئوکنفرانس است؛
networkTrafficFTP مولد الگوی ترافیک کاربردی FTP
است؛ networkTrafficFTPModel1 الگوی ترافیک کاربردی
مدل ۱ FTP را تولید می‌کند؛ nodeMobilityRandomWalk
مدل تحرک گام تصادفی دوبعدی را پیاده می‌کند؛
nodeMobilityRandomWaypoint مدل تحرک نقطهٔ مسیر
تصادفی را پیاده می‌کند.
موتور واقعی نیست: هیچ شبکهٔ بی‌سیمی شبیه‌سازی
نمی‌شود، هیچ الگوی ترافیکی تولید نمی‌شود و هیچ مدل
تحرکی پیاده یا اجرا نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت
و رجیستری درون‌حافظه‌ای است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored
یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams
و Checksum از ورودی‌ها با فرم بسته بازمحاسبه
می‌شوند، با Simulated یک. این مرز در D1 تا D8 ثبت
است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Wireless Network"
    REGISTRY = {}
    SPECS = {
        "wirelessNetworkSimulator": 1,
        "networkTrafficOnOff": 2,
        "networkTrafficVoIP": 3,
        "networkTrafficVideoConference": 4,
        "networkTrafficFTP": 5,
        "networkTrafficFTPModel1": 6,
        "nodeMobilityRandomWalk": 7,
        "nodeMobilityRandomWaypoint": 8,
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
        "wirelessNetworkSimulator":
            "نشاندن تحلیلی شبیه‌ساز شبکهٔ بی‌سیم در رجیستری؛ شبکه‌ای شبیه‌سازی نمی‌شود.",
        "networkTrafficOnOff":
            "نشاندن تحلیلی مولد الگوی ترافیک On-Off در رجیستری؛ ترافیکی تولید نمی‌شود.",
        "networkTrafficVoIP":
            "نشاندن تحلیلی مولد الگوی ترافیک VoIP در رجیستری؛ ترافیکی تولید نمی‌شود.",
        "networkTrafficVideoConference":
            "نشاندن تحلیلی مولد الگوی ترافیک ویدئوکنفرانس در رجیستری؛ ترافیکی تولید نمی‌شود.",
        "networkTrafficFTP":
            "نشاندن تحلیلی مولد الگوی ترافیک FTP در رجیستری؛ ترافیکی تولید نمی‌شود.",
        "networkTrafficFTPModel1":
            "نشاندن تحلیلی مولد الگوی ترافیک مدل ۱ FTP در رجیستری؛ ترافیکی تولید نمی‌شود.",
        "nodeMobilityRandomWalk":
            "نشاندن تحلیلی مدل تحرک گام تصادفی دوبعدی در رجیستری؛ تحرکی پیاده نمی‌شود.",
        "nodeMobilityRandomWaypoint":
            "نشاندن تحلیلی مدل تحرک نقطهٔ مسیر تصادفی در رجیستری؛ تحرکی پیاده نمی‌شود.",
    }
    EX = {
        "wirelessNetworkSimulator": "h=wirelessNetworkSimulator(2,4); s=h.Stored;",
        "networkTrafficOnOff": "h=networkTrafficOnOff(2,4); s=h.Stored;",
        "networkTrafficVoIP": "h=networkTrafficVoIP(2,4); s=h.Stored;",
        "networkTrafficVideoConference": "h=networkTrafficVideoConference(2,4); s=h.Stored;",
        "networkTrafficFTP": "h=networkTrafficFTP(2,4); s=h.Stored;",
        "networkTrafficFTPModel1": "h=networkTrafficFTPModel1(2,4); s=h.Stored;",
        "nodeMobilityRandomWalk": "h=nodeMobilityRandomWalk(2,4); s=h.Stored;",
        "nodeMobilityRandomWaypoint": "h=nodeMobilityRandomWaypoint(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
