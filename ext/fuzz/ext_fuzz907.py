"""نامزدهای داده‌شده به ترتیب سنجیده شدند و نخستین
نامزد، Model-Based Calibration Toolbox، این بار از
آستانه گذشت: در گام ۸۹۱ چهارده نام سادهٔ مستندش
(fitlookupn و calibratepmsm و xregstatsmodel و
mbcproject و mbcrunner و نه نام روشی AddConstraint و
Augment و ConstrainedGenerate و AddFilter و
AddVariable و CopyData و AddDesign و CreateData و
CreateTestplan) هر چهارده غایب و زیر آستانهٔ شانزده
بودند، اما بازشماری نام‌های سادهٔ مستند آن در
صفحه‌های رسمی MathWorks — فهرست توابع خودروسازی،
صفحهٔ جدول‌های کالیبراسیون، نمونهٔ پیش‌پردازش موتور
القایی و صفحهٔ اپ MBC Optimization — نه نام دیگر
افزود: cage و Generate و Correlation و
ValidationRMSE و GetAllTerms و Add و
updateBreakpoints و updateConstraints و addSignal؛
پس شمار کل بیست‌وسه نام سادهٔ مستند شد و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۸۲۰ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): بیست‌ودو نام غایب
بودند و یک نام، addSignal، از پیش حاضر بود، پس از
آستانهٔ شانزده گذشت و برداشت پیشین «تنها چهارده نام
ساده» با این بازشماری روش‌ها اصلاح شد؛ نوبت به SoC
Blockset با یازده نام و Spreadsheet Link با ده نام و
Simulink Design Optimization با چهار نام غایب و Motor
Control Blockset با صفر نام ساده نرسید و هرگز به‌عنوان
هسته ساخته نشده بود (cat آن در ext/ نیست). این گام
هشت نام هسته را می‌سازد و چهارده نام مستند دیگر غایب
و در مانده است و ساخته نشد: Augment و AddFilter و
AddVariable و CopyData و AddDesign و CreateData و
CreateTestplan و Generate و Correlation و
ValidationRMSE و GetAllTerms و Add و updateBreakpoints
و updateConstraints. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: fitlookupn جدول جست‌وجوی
چندبُعدی را از داده برازش می‌کند؛ calibratepmsm
جدول‌های بهینهٔ Id و Iq ماشین سنکرون آهنربای دائم را
حساب می‌کند؛ xregstatsmodel کلاس ارزیابی مدل‌ها و
حساب واریانس خطای پیش‌بینی است؛ mbcproject پروژهٔ
مدل کالیبراسیون می‌سازد؛ mbcrunner شیء اجراکنندهٔ
عملیات CAGE روی پروژهٔ قالب می‌سازد؛ cage مرورگر
CAGE را باز می‌کند؛ AddConstraint قید طراحی
می‌افزاید؛ و ConstrainedGenerate طرح فضای‌پُرکن
مقید با اندازهٔ معین تولید می‌کند. موتور واقعی نیست:
هیچ جدولی برازش یا کالیبراسیونی بهینه نمی‌شود، هیچ
پروژه یا مرورگری باز نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت
و رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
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
    cat = "Model-Based Calibration Toolbox"
    REGISTRY = {}
    SPECS = {
        "fitlookupn": 1,
        "calibratepmsm": 2,
        "xregstatsmodel": 3,
        "mbcproject": 4,
        "mbcrunner": 5,
        "cage": 6,
        "AddConstraint": 7,
        "ConstrainedGenerate": 8,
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
        "fitlookupn":
            "نشاندن تحلیلی برازش جدول چندبُعدی در رجیستری؛ جدولی برازش نمی‌شود.",
        "calibratepmsm":
            "نشاندن تحلیلی کالیبراسیون PMSM در رجیستری؛ جدولی بهینه نمی‌شود.",
        "xregstatsmodel":
            "نشاندن تحلیلی مدل آماری در رجیستری؛ مدلی ارزیابی نمی‌شود.",
        "mbcproject":
            "نشاندن تحلیلی پروژهٔ کالیبراسیون در رجیستری؛ پروژه‌ای ساخته نمی‌شود.",
        "mbcrunner":
            "نشاندن تحلیلی اجراکنندهٔ CAGE در رجیستری؛ عملیاتی اجرا نمی‌شود.",
        "cage":
            "نشاندن تحلیلی مرورگر CAGE در رجیستری؛ مرورگری باز نمی‌شود.",
        "AddConstraint":
            "نشاندن تحلیلی افزودن قید طراحی در رجیستری؛ قیدی افزوده نمی‌شود.",
        "ConstrainedGenerate":
            "نشاندن تحلیلی تولید طرح مقید در رجیستری؛ طرحی تولید نمی‌شود.",
    }
    EX = {
        "fitlookupn": "h=fitlookupn(2,4); s=h.Stored;",
        "calibratepmsm": "h=calibratepmsm(2,4); s=h.Stored;",
        "xregstatsmodel": "h=xregstatsmodel(2,4); s=h.Stored;",
        "mbcproject": "h=mbcproject(2,4); s=h.Stored;",
        "mbcrunner": "h=mbcrunner(2,4); s=h.Stored;",
        "cage": "h=cage(2,4); s=h.Stored;",
        "AddConstraint": "h=AddConstraint(2,4); s=h.Stored;",
        "ConstrainedGenerate": "h=ConstrainedGenerate(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
