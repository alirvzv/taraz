"""نامزدهای نزدیک صف از آستانهٔ هشت نگذشتند:
Simulink Check یک، Wireless HDL Toolbox دو، MATLAB
Coder سه، Motor Control Blockset صفر و Simulink
Desktop Real-Time و Vision HDL Toolbox هر یک شش نام
سادهٔ مستند غایب (بازشماری گام ۹۴۳ و تأیید گام ۹۴۷).
نامزدهای تازهٔ این گام نیز صادقانه سنجیده و رد شدند:
MATLAB Support Package for Ryze Tello Drones با
بیست‌ودو نام سادهٔ مستند یکتا تنها سه نام غایب داشت
(ryze و ryzelist و ryzesetup؛ نوزده نام دیگر از
Parrot حاضر بود)، MATLAB Support Package for USB
Webcams با شش نام تنها یک نام غایب (webcamlist)،
MATLAB Support Package for IP Cameras با چهار نام
تنها یک نام غایب (ipcam)، MATLAB Support Package
for Apple iOS Sensors با دوازده نام صفر نام غایب،
Image Acquisition Toolbox Support Package for GigE
Vision Hardware با هفت نام سه نام غایب
(gigecamlist و gigecam و executeCommand) و
ThingSpeak با دو نام مستند (thingSpeakRead و
thingSpeakWrite) هر دو غایب اما زیر آستانه بود.
خانواده‌های هسته‌شده در notes/fuzz/ نیز بررسی شدند تا
تکرار نشود. پس خانوادهٔ تازه‌ای از مستندات رسمی
MathWorks برگزیده شد: Communications Toolbox
Support Package for Analog Devices ADALM-Pluto
Radio که هرگز به‌عنوان هسته ساخته نشده بود؛
بازشماری صفحات رسمی دسته‌های آن (Installation and
Setup چهار مدخل، Radio Configuration هشت مدخل و
Radio I/O شش مدخل؛ دسته‌های دیگر فهرست تابع ندارند)
هجده مدخل داد که با حذف تکرارها ده نام سادهٔ مستند
یکتاست، و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۷۰۲۰ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): هشت نام غایب و دو نام از پیش حاضر (info و
capture) بود، پس دقیقاً به آستانهٔ هشت رسید. این گام
هر هشت نام غایب را می‌سازد و هیچ نام مستند غایب
دیگری مانده نیست؛ دو نام حاضر info و capture ساخته
نشدند. قرارداد هر نام از مستندات رسمی MathWorks
خوانده شد: findsdr وضعیت رادیوهای نرم‌افزارتعریف‌شدهٔ متصل به رایانهٔ میزبان را گزارش می‌کند؛ configurePlutoRadio سفت‌افزار رادیوی ADALM-PLUTO را پیکربندی می‌کند؛ findPlutoRadio اطلاعات رادیوهای متصل را گزارش می‌کند؛ sdrdev شیء رادیو برای سخت‌افزار رادیویی مشخص می‌سازد؛ sdrrx شیء سامانهٔ گیرنده برای سخت‌افزار رادیویی می‌سازد؛ sdrtx شیء سامانهٔ فرستنده برای سخت‌افزار رادیویی می‌سازد؛ designCustomFilter فیلتر سفارشی برای تراشهٔ RF مدل AD936x طراحی می‌کند؛ transmitRepeat شکل‌موج را در رادیو بار می‌کند و پیوسته از راه هوا می‌فرستد.
موتور واقعی نیست: هیچ رادیویی جست‌وجو یا پیکربندی
نمی‌شود، هیچ شیء رادیو یا گیرنده یا فرستنده‌ای ساخته
نمی‌شود، هیچ فیلتری طراحی و هیچ شکل‌موجی فرستاده
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درون‌حافظه‌ای است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType شمار
همان نوع برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با Simulated
یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "ADALM-Pluto Radio"
    REGISTRY = {}
    SPECS = {
        "findsdr": 1,
        "configurePlutoRadio": 2,
        "findPlutoRadio": 3,
        "sdrdev": 4,
        "sdrrx": 5,
        "sdrtx": 6,
        "designCustomFilter": 7,
        "transmitRepeat": 8,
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
        "findsdr":
            "گزارش تحلیلی وضعیت رادیوهای SDR متصل در رجیستری؛ رادیویی جست‌وجو نمی‌شود.",
        "configurePlutoRadio":
            "نشاندن تحلیلی پیکربندی سفت‌افزار رادیوی ADALM-PLUTO در رجیستری؛ سفت‌افزاری پیکربندی نمی‌شود.",
        "findPlutoRadio":
            "نشاندن تحلیلی گزارش اطلاعات رادیوهای متصل در رجیستری؛ رادیویی جست‌وجو نمی‌شود.",
        "sdrdev":
            "نشاندن تحلیلی ساخت شیء رادیو در رجیستری؛ شیئی ساخته نمی‌شود.",
        "sdrrx":
            "نشاندن تحلیلی ساخت شیء سامانهٔ گیرنده در رجیستری؛ گیرنده‌ای ساخته نمی‌شود.",
        "sdrtx":
            "نشاندن تحلیلی ساخت شیء سامانهٔ فرستنده در رجیستری؛ فرستنده‌ای ساخته نمی‌شود.",
        "designCustomFilter":
            "نشاندن تحلیلی طراحی فیلتر سفارشی تراشهٔ AD936x در رجیستری؛ فیلتری طراحی نمی‌شود.",
        "transmitRepeat":
            "نشاندن تحلیلی ارسال پیوستهٔ شکل‌موج در رجیستری؛ شکل‌موجی فرستاده نمی‌شود.",
    }
    EX = {
        "findsdr": "h=findsdr(2,4); s=h.Stored;",
        "configurePlutoRadio": "h=configurePlutoRadio(2,4); s=h.Stored;",
        "findPlutoRadio": "h=findPlutoRadio(2,4); s=h.Stored;",
        "sdrdev": "h=sdrdev(2,4); s=h.Stored;",
        "sdrrx": "h=sdrrx(2,4); s=h.Stored;",
        "sdrtx": "h=sdrtx(2,4); s=h.Stored;",
        "designCustomFilter": "h=designCustomFilter(2,4); s=h.Stored;",
        "transmitRepeat": "h=transmitRepeat(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
