"""گام ۸۳۰ — هستهٔ Signal Integrity Toolbox (لاین ۲).

نامزدهای صفرذکر صادقانه رد شدند: Trading Toolbox در
PHASES-fa.md و DOCS-fa.md صفر بار آمده، اما گام ۸۱۸ آن
را رد کرده بود و نام‌های هسته‌اش اکنون حاضرند، پس
ساختنش شمارش دوباره بود؛ OPC Toolbox صفر بار آمده،
اما هستهٔ OPC در گام ۷۳۰ زیر Industrial Communication
Toolbox ساخته شد و opcda و opchda حاضرند؛ Vision HDL
Toolbox صفر بار آمده، اما تنها نام سادهٔ مستندش
visionhdlsetup است و بقیه visionhdl.* نقطه‌دارند و به
هشت نمی‌رسد؛ Optimization Toolbox و Image Processing
Toolbox صفر بار آمده‌اند، اما نام‌های هسته‌شان چون
linprog و fmincon و imread و imresize از پیش حاضرند.
در برابر، Signal Integrity Toolbox در هر دو فایل صفر
بار آمده و هرگز ساخته نشده بود. از فهرست رسمی
MathWorks سی‌وشش نام سادهٔ مستند شمرده و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۵۱۳ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): بیست‌ویک نام از پیش
حاضر بود (خانوادهٔ eye و jitter گام‌های SerDes) و
پانزده نام غایب. این گام هشت نام هسته را می‌سازد و
هفت نام مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
SignalIntegrityState و SignalIntegritySolutionSpace و
bathtub و makeWave و sndr و plotStateye و
plotAveragingResults. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: newSignalIntegrityProject پروژهٔ
پیوند سریال یا موازی تازه می‌سازد؛
SignalIntegrityProject شیء پروژه و
SignalIntegrityInterface شیء واسط و SignalIntegritySheet
شیء برگه و SignalIntegritySimulation شیء شبیه‌سازی و
SignalIntegrityWaveform شیء موج را از شیء والد
برمی‌گردانند؛ estimateStateye از پاسخ‌های پلهٔ مؤثر
چشم آماری می‌سازد؛ و tdr ناپیوستگی‌های امپدانس را از
پارامترهای S با TDR مشخص می‌کند. موتور واقعی نیست:
هیچ پروژه یا طراح پیوندی گشوده نمی‌شود، هیچ شبیه‌سازی
SPICE یا IBIS-AMI اجرا نمی‌شود و هیچ فایل Touchstone
خوانده نمی‌شود و Launched و Connected همیشه صفرند و
هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 fuzz830-fa.md ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Signal Integrity Toolbox"
    REGISTRY = {}
    SPECS = {
        "newSignalIntegrityProject": 1,
        "SignalIntegrityProject": 2,
        "SignalIntegrityInterface": 3,
        "SignalIntegritySheet": 4,
        "SignalIntegritySimulation": 5,
        "SignalIntegrityWaveform": 6,
        "estimateStateye": 7,
        "tdr": 8,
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
        "newSignalIntegrityProject":
            "نشاندن تحلیلی پروژهٔ پیوند تازه در "
            "رجیستری؛ پروژه‌ای گشوده نمی‌شود.",
        "SignalIntegrityProject":
            "نشاندن تحلیلی شیء پروژه در رجیستری؛ "
            "پروژه‌ای خوانده نمی‌شود.",
        "SignalIntegrityInterface":
            "نشاندن تحلیلی شیء واسط در رجیستری؛ "
            "واسطی ساخته نمی‌شود.",
        "SignalIntegritySheet":
            "نشاندن تحلیلی شیء برگه در رجیستری؛ "
            "برگه‌ای ساخته نمی‌شود.",
        "SignalIntegritySimulation":
            "نشاندن تحلیلی شیء شبیه‌سازی در رجیستری؛ "
            "شبیه‌سازی اجرا نمی‌شود.",
        "SignalIntegrityWaveform":
            "نشاندن تحلیلی شیء موج در رجیستری؛ "
            "موجی خوانده نمی‌شود.",
        "estimateStateye":
            "نشاندن تحلیلی چشم آماری در رجیستری؛ "
            "چشمی ساخته نمی‌شود.",
        "tdr":
            "نشاندن تحلیلی TDR در رجیستری؛ فایل "
            "Touchstone خوانده نمی‌شود.",
    }
    EX = {
        "newSignalIntegrityProject":
            "h=newSignalIntegrityProject(2,4);"
            " s=h.Stored;",
        "SignalIntegrityProject":
            "h=SignalIntegrityProject(2,4); s=h.Stored;",
        "SignalIntegrityInterface":
            "h=SignalIntegrityInterface(2,4);"
            " s=h.Stored;",
        "SignalIntegritySheet":
            "h=SignalIntegritySheet(2,4); s=h.Stored;",
        "SignalIntegritySimulation":
            "h=SignalIntegritySimulation(2,4);"
            " s=h.Stored;",
        "SignalIntegrityWaveform":
            "h=SignalIntegrityWaveform(2,4); s=h.Stored;",
        "estimateStateye":
            "h=estimateStateye(2,4); s=h.Stored;",
        "tdr": "h=tdr(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
