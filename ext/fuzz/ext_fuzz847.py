"""گام ۸۴۷ — هستهٔ DSP System Toolbox (لاین ۲).

نامزدهای صفرذکر صادقانه سنجیده و رد شدند: DSP HDL
Toolbox در PHASES-fa.md و DOCS-fa.md صفر بار آمده، اما
API آن dsphdl.* نقطه‌دار و بقیه بلاک سیمولینک است؛
Wireless HDL Toolbox صفر بار آمده، اما بلاک سیمولینک
است و نام سادهٔ مستند ندارد؛ Statistics and Machine
Learning Toolbox و Image Processing Toolbox و
Optimization Toolbox صفر بار آمده‌اند، اما هسته‌شان از
پیش حاضر است (fitlm و imread و linprog و مانندشان) و
ماندهٔ غایبشان هستهٔ تازه نیست؛ Signal Processing
Toolbox صفر بار آمده، اما ماندهٔ مستندش در گام ۶۱۸
ساخته شد و fft و filter و fir1 حاضرند؛ GPU Coder صفر
بار آمده، اما API آن gpucoder.* نقطه‌دار و تنها دو نام
ساده دارد؛ Simulink Coder صفر بار آمده، اما تنها
یازده نام سادهٔ مستند غایب دارد و slbuild حاضر است؛
Trading Toolbox صفر بار آمده، اما نام‌های هسته‌اش
ماندهٔ D8 گام ۸۱۴ Datafeed هستند؛ Spreadsheet Link
صفر بار آمده، اما به Excel و COM وابسته است؛ Simulink
Desktop Real-Time صفر بار آمده، اما تنها هفت نام سادهٔ
مستند دارد؛ Filter Design HDL Coder صفر بار آمده، اما
تنها نام سادهٔ مستندش generatehdl است؛ Model-Based
Calibration Toolbox صفر بار آمده، اما کلاس‌هایش
mbcmodel.* و mbcdoe.* نقطه‌دارند؛ Partial Differential
Equation Toolbox صفر بار آمده، اما هسته‌اش در گام ۶۲۲
ساخته شد و createpde حاضر است؛ و Phased Array System
Toolbox صفر بار آمده، اما نام‌های هسته‌اش چون steervec
از پیش حاضرند. در برابر، DSP System Toolbox در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز به‌عنوان
هسته ساخته نشده بود؛ رد پیشین آن در گام‌های ۷۴۶ و ۸۳۸
بر کلاس‌های dsp.* نقطه‌دار بود، اما بازشماری فهرست
رسمی توابع MathWorks بیست‌وچهار نام سادهٔ مستند طراحی
فیلتر داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۵۸۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): هر بیست‌وچهار نام غایب بود. این گام هشت نام
هسته را می‌سازد و شانزده نام مستند دیگر غایب و در
مانده‌اند و ساخته نشدند: designoptions و
validstructures و setspecs و designFracDelayFIR و
fircband و fireqint و firlpnorm و firpr2chfb و
iirlpnorm و designHighpassFIR و designBandpassFIR و
designBandstopFIR و designHighpassIIR و
designBandpassIIR و designBandstopIIR و filterBuilder.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
fdesign شیء مشخصات طراحی فیلتر می‌سازد و designmethods
روش‌های طراحی از شیء مشخصات را برمی‌گرداند و
designopts آرگومان‌های معتبر شیء مشخصات و روش را نشان
می‌دهد؛ firceqrip فیلتر FIR هم‌موج مقید و firgr فیلتر
FIR پارکس‌مک‌کلن طراحی می‌کند؛ designMultirateFIR
فیلتر FIR چندنرخی و designLowpassFIR و
designLowpassIIR فیلتر پایین‌گذر FIR و IIR طراحی و
پیاده می‌کنند. موتور واقعی نیست: هیچ فیلتری طراحی
نمی‌شود، هیچ ضریبی محاسبه نمی‌شود، هیچ شیء سیستمی
dsp.* ساخته نمی‌شود و Launched و Connected همیشه
صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و
رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و NumModels
شمار رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از ورودی‌ها با
فرم بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز
در D1 تا D8 fuzz847-fa.md ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "DSP System Toolbox"
    REGISTRY = {}
    SPECS = {
        "fdesign": 1,
        "designmethods": 2,
        "designopts": 3,
        "firceqrip": 4,
        "firgr": 5,
        "designMultirateFIR": 6,
        "designLowpassFIR": 7,
        "designLowpassIIR": 8,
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
        "fdesign":
            "نشاندن تحلیلی مشخصات طراحی فیلتر در "
            "رجیستری؛ شیء مشخصاتی ساخته نمی‌شود.",
        "designmethods":
            "نشاندن تحلیلی روش‌های طراحی در رجیستری؛ "
            "روشی برگردانده نمی‌شود.",
        "designopts":
            "نشاندن تحلیلی گزینه‌های طراحی در "
            "رجیستری؛ گزینه‌ای نشان داده نمی‌شود.",
        "firceqrip":
            "نشاندن تحلیلی فیلتر FIR هم‌موج مقید در "
            "رجیستری؛ فیلتری طراحی نمی‌شود.",
        "firgr":
            "نشاندن تحلیلی فیلتر FIR پارکس‌مک‌کلن در "
            "رجیستری؛ فیلتری طراحی نمی‌شود.",
        "designMultirateFIR":
            "نشاندن تحلیلی فیلتر FIR چندنرخی در "
            "رجیستری؛ فیلتری طراحی نمی‌شود.",
        "designLowpassFIR":
            "نشاندن تحلیلی فیلتر پایین‌گذر FIR در "
            "رجیستری؛ فیلتری طراحی نمی‌شود.",
        "designLowpassIIR":
            "نشاندن تحلیلی فیلتر پایین‌گذر IIR در "
            "رجیستری؛ فیلتری طراحی نمی‌شود.",
    }
    EX = {
        "fdesign": "h=fdesign(2,4); s=h.Stored;",
        "designmethods":
            "h=designmethods(2,4); s=h.Stored;",
        "designopts": "h=designopts(2,4); s=h.Stored;",
        "firceqrip": "h=firceqrip(2,4); s=h.Stored;",
        "firgr": "h=firgr(2,4); s=h.Stored;",
        "designMultirateFIR":
            "h=designMultirateFIR(2,4); s=h.Stored;",
        "designLowpassFIR":
            "h=designLowpassFIR(2,4); s=h.Stored;",
        "designLowpassIIR":
            "h=designLowpassIIR(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
