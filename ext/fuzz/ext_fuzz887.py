"""نامزدهای ماندهٔ فهرست fuzz883 به ترتیب سنجیده شدند و
چهار نامزد نخست صادقانه رد شدند: Apple iOS Sensors
دوازده نام سادهٔ مستند رسمی دارد (mobiledev و
mobiledevlist و accellog و angvellog و magfieldlog و
orientlog و poslog و discardlogs و readMobileSensorData
و readAudio و camera و snapshot) که هر دوازده از پیش
حاضرند، پس شمار غایبش صفر است؛ Trading Toolbox از
R2021a در Datafeed Toolbox ادغام شده و بخشی از آن به
File Exchange رفته است و دیگر جعبه‌ابزار مستقل جاری
نیست (از بیست نام بررسی‌شده چهار نام createOrder و
getdata و realtime و cqg حاضر و شانزده نام غایب بود،
اما محصول مستقلی برای ساخت هسته نیست)؛ OPC Toolbox
اکنون زیر Industrial Communication Toolbox است و از
سی‌ونه نام سادهٔ مستند بررسی‌شده سی‌وهفت نام حاضر و
تنها دو نام opcDataAccessExplorer و opctool غایب است،
پس شمار غایبش دو است؛ و Simulink Desktop Real-Time
هشت نام سادهٔ مستند بررسی‌شده دارد که دو نام stop و
wait حاضر و شش نام sldrtkernel و rtwho و
sldrtconfigset و createTimer و loadExecutable و
loadDriver غایب است، پس شمار غایبش شش و زیر آستانهٔ
شانزده است. نامزد بعدی، Phased Array System Toolbox،
در PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود و به آستانه رسید.
بازشماری نام‌های سادهٔ مستند رسمی MathWorks در
رده‌های آنتن و میکروفون، تابع ابهام و حرکت و دستگاه
مختصات سی‌وپنج نام داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۷۴۰ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است): شانزده نام غایب بودند و نوزده نام
از پیش حاضر بودند. این گام هشت نام هسته را می‌سازد و
هشت نام مستند دیگر غایب و در مانده است و ساخته نشد:
stokes و rotpat و polellip و polratio و polloss و
polsignature و local2globalcoord و
global2localcoord. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: ambgfun اندازهٔ تابع ابهام و
ابهام متقاطع نرمال‌شده را می‌دهد؛ pambgfun اندازهٔ
تابع ابهام تناوبی نرمال‌شدهٔ یک دورهٔ سیگنال تناوبی
را می‌دهد؛ azel2uvpat الگوی تابش را از فرم
آزیموت/ارتفاع به فرم u/v می‌برد؛ uv2azelpat الگوی
تابش را از فرم u/v به فرم آزیموت/ارتفاع می‌برد؛
azelcut2pat الگوی پاسخ سه‌بعدی را از برش‌های آزیموت
و ارتفاع می‌سازد؛ circpol2pol نمایش مؤلفهٔ دایره‌ای
میدان را به نمایش خطی می‌برد؛ pol2circpol نمایش
مؤلفهٔ خطی میدان را به نمایش دایره‌ای می‌برد؛ و
dopsteeringvec بردار هدایت زمانی داپلر را می‌دهد.
موتور واقعی نیست: هیچ سیگنال یا الگوی تابش یا میدان
قطبیده‌ای پردازش نمی‌شود، هیچ بردار هدایتی محاسبه
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 fuzz887-fa.md ثبت است. سیم‌کشی با glob خودکار
ext_*.py در mr.py است؛ mr.py دست نخورد و وابستگی
تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Phased Array System Toolbox"
    REGISTRY = {}
    SPECS = {
        "ambgfun": 1,
        "pambgfun": 2,
        "azel2uvpat": 3,
        "uv2azelpat": 4,
        "azelcut2pat": 5,
        "circpol2pol": 6,
        "pol2circpol": 7,
        "dopsteeringvec": 8,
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
        "ambgfun":
            "نشاندن تحلیلی تابع ابهام در رجیستری؛ سیگنالی پردازش نمی‌شود.",
        "pambgfun":
            "نشاندن تحلیلی تابع ابهام تناوبی در رجیستری؛ سیگنالی پردازش نمی‌شود.",
        "azel2uvpat":
            "نشاندن تحلیلی تبدیل الگو به u/v در رجیستری؛ الگویی تبدیل نمی‌شود.",
        "uv2azelpat":
            "نشاندن تحلیلی تبدیل الگو به آزیموت/ارتفاع در رجیستری؛ الگویی تبدیل نمی‌شود.",
        "azelcut2pat":
            "نشاندن تحلیلی ساخت الگو از برش‌ها در رجیستری؛ الگویی ساخته نمی‌شود.",
        "circpol2pol":
            "نشاندن تحلیلی تبدیل قطبش دایره‌ای به خطی در رجیستری؛ میدانی تبدیل نمی‌شود.",
        "pol2circpol":
            "نشاندن تحلیلی تبدیل قطبش خطی به دایره‌ای در رجیستری؛ میدانی تبدیل نمی‌شود.",
        "dopsteeringvec":
            "نشاندن تحلیلی بردار هدایت داپلر در رجیستری؛ برداری محاسبه نمی‌شود.",
    }
    EX = {
        "ambgfun": "h=ambgfun(2,4); s=h.Stored;",
        "pambgfun": "h=pambgfun(2,4); s=h.Stored;",
        "azel2uvpat": "h=azel2uvpat(2,4); s=h.Stored;",
        "uv2azelpat": "h=uv2azelpat(2,4); s=h.Stored;",
        "azelcut2pat": "h=azelcut2pat(2,4); s=h.Stored;",
        "circpol2pol": "h=circpol2pol(2,4); s=h.Stored;",
        "pol2circpol": "h=pol2circpol(2,4); s=h.Stored;",
        "dopsteeringvec": "h=dopsteeringvec(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
