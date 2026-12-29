"""گام ۸۶۳ — هستهٔ MATLAB Support Package for Parrot Drones (لاین ۲).

نامزدها صادقانه سنجیده شدند: Audio Toolbox در گام‌های
۴۵۰ و ۵۳۴ ساخته شده است؛ Image Acquisition Toolbox در
گام ۶۹۴؛ Data Acquisition Toolbox در گام ۶۹۰؛
Instrument Control Toolbox در گام ۶۸۶؛ Vehicle Network
Toolbox در گام ۵۵۸؛ و ROS Toolbox در گام ۶۹۸؛ OPC
Toolbox در PHASES-fa.md و DOCS-fa.md صفر بار آمده، اما
opcda و opcserverinfo و addgroup و additem و connect و
disconnect حاضرند و از نام‌های سنجیده فقط opcread و
opcwrite غایب بودند، کمتر از آستانهٔ هشت نام؛ MATLAB
Support Package for USB Webcams صفر بار آمده، اما
webcam و preview حاضرند و از نام‌های سنجیده فقط
webcamlist و snapshot و closePreview غایب بودند؛
MATLAB Support Package for IP Cameras صفر بار آمده،
اما preview حاضر است و از نام‌های سنجیده فقط ipcam و
snapshot و closePreview غایب بودند؛ MATLAB Support
Package for Kinect for Windows Sensor صفر بار آمده،
اما بر بستر Image Acquisition است و videoinput و
imaqhwinfo و getsnapshot حاضرند؛ MATLAB Support
Package for LEGO MINDSTORMS NXT Hardware صفر بار آمده،
اما هستهٔ EV3 در گام ۸۵۹ تازه ساخته شده و motor و
readTouch حاضرند و به نفع نامزد پهن‌تر کنار گذاشته
شد؛ MATLAB Support Package for BeagleBone Blue
Hardware صفر بار آمده، اما API آن عمدتاً نام‌های GPIO
مشترک با بسته‌های ساخته‌شده است و readVoltage و
writeDigitalPin و readDigitalPin حاضرند؛ MATLAB
Support Package for Qualcomm Snapdragon صفر بار آمده،
اما نام سادهٔ مستند کافی برایش وریفای نشد؛ و MATLAB
Support Package for Ryze Tello Drones و for DJI Tello
Drones صفر بار آمده‌اند، اما نام‌های هسته‌شان با
Parrot مشترک است و ساختن هر دو در یک گام نام تکراری
می‌ساخت، پس به پس از این گام موکول شدند. در برابر،
MATLAB Support Package for Parrot Drones در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود؛ بازشماری صفحات رسمی
MathWorks بیست نام سادهٔ مستند داد و پیش از ساخت در
برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۶۴۴ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است): پانزده نام غایب بودند و پنج نام
flip و move و readOrientation و readSpeed و preview از
پیش حاضر بودند. این گام هشت نام هسته را می‌سازد و هفت
نام مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
moveback و movedown و moveleft و moveright و moveup و
snapshot و closePreview. قرارداد هر نام از مستندات
رسمی MathWorks خوانده شد: parrot اتصال به پهپاد Parrot
می‌سازد؛ takeoff برخاستن پهپاد را آغاز می‌کند؛ land
پهپاد را فرود می‌آورد؛ abort پرواز پهپاد را پایان
می‌دهد؛ moveforward پهپاد را به جلو می‌راند؛ turn
پهپاد را به زاویهٔ مشخص می‌چرخاند؛ readHeight ارتفاع
کنونی پهپاد را می‌خواند؛ و camera اتصال به دوربین FPV
پهپاد است. موتور واقعی نیست: هیچ پهپادی متصل نمی‌شود،
هیچ پروازی رخ نمی‌دهد، هیچ دوربینی گشوده نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است: هر نام با
دو بُعد تحلیلی در رجیستری این فرایند ذخیره می‌شود
(Stored یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 fuzz863-fa.md ثبت
است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "MATLAB Support Package for Parrot Drones"
    REGISTRY = {}
    SPECS = {
        "parrot": 1,
        "takeoff": 2,
        "land": 3,
        "abort": 4,
        "moveforward": 5,
        "turn": 6,
        "readHeight": 7,
        "camera": 8,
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
        "parrot":
            "نشاندن تحلیلی اتصال پهپاد Parrot در "
            "رجیستری؛ پهپادی متصل نمی‌شود.",
        "takeoff":
            "نشاندن تحلیلی برخاستن پهپاد در "
            "رجیستری؛ پروازی آغاز نمی‌شود.",
        "land":
            "نشاندن تحلیلی فرود پهپاد در رجیستری؛ "
            "فرودی رخ نمی‌دهد.",
        "abort":
            "نشاندن تحلیلی پایان پرواز در رجیستری؛ "
            "پروازی پایان نمی‌یابد.",
        "moveforward":
            "نشاندن تحلیلی حرکت به جلو در رجیستری؛ "
            "پهپادی حرکت نمی‌کند.",
        "turn":
            "نشاندن تحلیلی چرخش پهپاد در رجیستری؛ "
            "چرخشی رخ نمی‌دهد.",
        "readHeight":
            "نشاندن تحلیلی خوانش ارتفاع در رجیستری؛ "
            "ارتفاعی خوانده نمی‌شود.",
        "camera":
            "نشاندن تحلیلی اتصال دوربین FPV در "
            "رجیستری؛ دوربینی گشوده نمی‌شود.",
    }
    EX = {
        "parrot": "h=parrot(2,4); s=h.Stored;",
        "takeoff": "h=takeoff(2,4); s=h.Stored;",
        "land": "h=land(2,4); s=h.Stored;",
        "abort": "h=abort(2,4); s=h.Stored;",
        "moveforward": "h=moveforward(2,4); s=h.Stored;",
        "turn": "h=turn(2,4); s=h.Stored;",
        "readHeight": "h=readHeight(2,4); s=h.Stored;",
        "camera": "h=camera(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
