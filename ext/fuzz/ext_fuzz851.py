"""گام ۸۵۱ — هستهٔ Wireless Testbench (لاین ۲).

نامزدهای صفرذکر صادقانه سنجیده و رد شدند: Global
Optimization Toolbox و Predictive Maintenance Toolbox
در PHASES-fa.md و DOCS-fa.md صفر بار آمده‌اند، اما
هسته‌شان در گام‌های ۵۰۲ و ۵۳۰ با نام کوتاه‌تر ساخته
شده و ga و particleswarm و diagnosticFeatureDesigner
حاضرند؛ OPC Toolbox صفر بار آمده، اما در گام ۷۳۰
ساخته شده و opcfind و opcda حاضرند؛ Motor Control
Blockset صفر بار آمده، اما API آن mcb.* نقطه‌دار و
بقیه بلاک سیمولینک است؛ Simscape Multibody و Simscape
Fluids و Simscape Driveline صفر بار آمده‌اند، اما
بلاک سیمولینک‌اند و نام سادهٔ مستندشان اندک است؛ SoC
Blockset صفر بار آمده، اما بلاک و soc.* نقطه‌دار است؛
Vehicle Dynamics Blockset صفر بار آمده، اما در گام
۸۴۲ کم‌نام و نقطه‌دار رد شد؛ Deep Learning HDL
Toolbox و Vision HDL Toolbox و Image Processing HDL
Toolbox صفر بار آمده‌اند، اما نقطه‌دار و بلاک‌اند و
در گام‌های ۸۳۴ و ۸۳۰ رد شدند؛ Polyspace Bug Finder
صفر بار آمده، اما polyspaceBugFinder حاضر است؛ MATLAB
Production Server صفر بار آمده، اما استقرار سروری و
کم‌نام ساده است؛ Simulink Compiler صفر بار آمده، اما
API آن compiler.* نقطه‌دار است؛ Simulink Report
Generator صفر بار آمده، اما کلاس‌هایش slreportgen.*
نقطه‌دارند؛ AUTOSAR Blockset و DDS Blockset صفر بار
آمده‌اند، اما در گام ۶۷۸ نقطه‌دار ثبت شدند؛ و MATLAB
Test صفر بار آمده، اما کلاس‌هایش matlabtest.*
نقطه‌دارند. در برابر، Wireless Testbench در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود؛ بازشماری صفحات رسمی
MathWorks بیست‌وهفت نام سادهٔ مستند داد و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۶۰۴ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هشت نام هسته و هفده
نام مانده غایب بودند و دو نام capture و transmit از
پیش حاضر بودند. این گام هشت نام هسته را می‌سازد و
هفده نام مستند دیگر غایب و در مانده‌اند و ساخته
نشدند: captureOutputs و isCapturing و getRadioTime و
referenceLockedStatus و hasGPSDO و gpsLockedStatus و
setTimeNextPPS و usrp و plotThreshold و
plotDetectionSignals و loLockedStatus و getTimeLastPPS
و getGPSTime و getGPSNMEA و setCommandTime و
getCommandTime و clearCommandTime. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: basebandTransceiver
رادیوی SDR را فرستنده‌گیرندهٔ باندپایه و
basebandTransmitter فرستنده و basebandReceiver گیرندهٔ
باندپایه پیکربندی می‌کند؛ preambleDetector با همبستگی
توالی پیش‌درآمد شناخته‌شده و energyDetector با افزایش
انرژی سیگنال، سیگنال موردنظر را آشکار و ضبط می‌کند؛
radioConfigurations پیکربندی‌های ذخیره‌شدهٔ رادیو را
فهرست می‌کند؛ و stopTransmission ارسال و stopCapture
ضبط در پس‌زمینه را متوقف می‌کند. موتور واقعی نیست:
هیچ رادیویی پیکربندی نمی‌شود، هیچ موج IQ ارسال یا
ضبط نمی‌شود، هیچ آشکارسازی رخ نمی‌دهد و Launched و
Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ
واقعی حالت و رجیستری درحافظه است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored یک
و NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 fuzz851-fa.md ثبت
است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Wireless Testbench"
    REGISTRY = {}
    SPECS = {
        "basebandTransceiver": 1,
        "basebandTransmitter": 2,
        "basebandReceiver": 3,
        "preambleDetector": 4,
        "energyDetector": 5,
        "radioConfigurations": 6,
        "stopTransmission": 7,
        "stopCapture": 8,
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
        "basebandTransceiver":
            "نشاندن تحلیلی فرستنده‌گیرندهٔ باندپایه در "
            "رجیستری؛ رادیویی پیکربندی نمی‌شود.",
        "basebandTransmitter":
            "نشاندن تحلیلی فرستندهٔ باندپایه در "
            "رجیستری؛ موجی ارسال نمی‌شود.",
        "basebandReceiver":
            "نشاندن تحلیلی گیرندهٔ باندپایه در "
            "رجیستری؛ داده‌ای ضبط نمی‌شود.",
        "preambleDetector":
            "نشاندن تحلیلی آشکارساز پیش‌درآمد در "
            "رجیستری؛ آشکارسازی رخ نمی‌دهد.",
        "energyDetector":
            "نشاندن تحلیلی آشکارساز انرژی در "
            "رجیستری؛ آشکارسازی رخ نمی‌دهد.",
        "radioConfigurations":
            "نشاندن تحلیلی پیکربندی‌های رادیو در "
            "رجیستری؛ پیکربندی‌ای فهرست نمی‌شود.",
        "stopTransmission":
            "نشاندن تحلیلی توقف ارسال در رجیستری؛ "
            "ارسالی متوقف نمی‌شود.",
        "stopCapture":
            "نشاندن تحلیلی توقف ضبط در رجیستری؛ "
            "ضبطی متوقف نمی‌شود.",
    }
    EX = {
        "basebandTransceiver":
            "h=basebandTransceiver(2,4); s=h.Stored;",
        "basebandTransmitter":
            "h=basebandTransmitter(2,4); s=h.Stored;",
        "basebandReceiver":
            "h=basebandReceiver(2,4); s=h.Stored;",
        "preambleDetector":
            "h=preambleDetector(2,4); s=h.Stored;",
        "energyDetector":
            "h=energyDetector(2,4); s=h.Stored;",
        "radioConfigurations":
            "h=radioConfigurations(2,4); s=h.Stored;",
        "stopTransmission":
            "h=stopTransmission(2,4); s=h.Stored;",
        "stopCapture":
            "h=stopCapture(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
