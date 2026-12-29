"""نامزدهای نزدیک صف از آستانهٔ هشت نگذشتند:
Simulink Check یک، Wireless HDL Toolbox دو، MATLAB
Coder سه، Motor Control Blockset صفر و Simulink
Desktop Real-Time و Vision HDL Toolbox هر یک شش نام
سادهٔ مستند غایب (بازشماری گام ۹۴۳ و تأیید گام ۹۴۷).
خانواده‌های هسته‌شده در notes/fuzz/ نیز بررسی شدند تا
تکرار نشود. پس خانوادهٔ تازه‌ای از مستندات رسمی
MathWorks برگزیده شد: Streaming Data Framework for
MATLAB Production Server، پردازش جریان رویداد (از
جمله Kafka) که هرگز به‌عنوان هسته ساخته نشده بود؛
تنها اشارهٔ پیشین در گام ۸۵۱ آن را «استقرار سروری و
کم‌نام ساده» رد کرده بود و بازشماری صفحهٔ رسمی
«Event Stream Processing» خلافش را ثابت کرد: صفحه
بیست‌ونه مدخل دارد که با حذف دو تکرار seek و stop،
بیست‌وهفت نام سادهٔ مستند یکتاست، و پیش از ساخت در
برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۷۰۰۴ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): بیست‌ویک نام غایب و
شش نام از پیش حاضر (preview و detectImportOptions و
flush و stop و execute و start) بود، پس از آستانهٔ
هشت گذشت. این گام هشت نام هسته را می‌سازد و سیزده
نام مستند دیگر غایب و در مانده است و ساخته نشد:
identifyingName و eventStreamImportOptions و
ImportOptions و getvartype و setvartype و
detectExportOptions و ExportOptions و readevents و
createTopic و deleteTopic و loggederror و startServer
و stopServer. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: kafkaStream اتصال به جریان
رویداد در تاپیک Kafka می‌سازد؛ inMemoryStream اتصال
به جریان رویداد میزبانی‌شده در متلب بدون پردازش
شِما می‌سازد؛ testStream همان اتصال را با پردازش
شِما می‌سازد؛ readtimetable جدول زمانی را از جریان
رویداد می‌خواند؛ writetimetable جدول زمانی را در
جریان رویداد می‌نویسد؛ seek موقعیت خواندن در جریان
رویداد را می‌نشاند؛ eventStreamProcessor تابع
تحلیلی جریان را بر جریان رویداد اعمال می‌کند؛ و
package تابع پردازش جریان را در آرشیو قابل استقرار
پیکربندی‌شده با EventStreamProcessor بسته‌بندی
می‌کند. موتور واقعی نیست: هیچ اتصالی به Kafka یا
سروری برقرار نمی‌شود، هیچ رویدادی خوانده یا نوشته
نمی‌شود، هیچ موقعیتی نشانده نمی‌شود، هیچ تابع
تحلیلی اعمال و هیچ آرشیوی بسته‌بندی نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای است:
هر نام با دو بُعد تحلیلی در رجیستری این فرایند ذخیره
می‌شود (Stored یک و NumModels شمار رکوردهای همان
جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py
است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "MATLAB Production Server"
    REGISTRY = {}
    SPECS = {
        "kafkaStream": 1,
        "inMemoryStream": 2,
        "testStream": 3,
        "readtimetable": 4,
        "writetimetable": 5,
        "seek": 6,
        "eventStreamProcessor": 7,
        "package": 8,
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
        "kafkaStream":
            "نشاندن تحلیلی اتصال به جریان رویداد در تاپیک Kafka در رجیستری؛ اتصالی برقرار نمی‌شود.",
        "inMemoryStream":
            "نشاندن تحلیلی اتصال به جریان رویداد میزبانی‌شده در متلب بدون پردازش شِما در رجیستری؛ اتصالی برقرار نمی‌شود.",
        "testStream":
            "نشاندن تحلیلی اتصال به جریان رویداد میزبانی‌شده در متلب با پردازش شِما در رجیستری؛ اتصالی برقرار نمی‌شود.",
        "readtimetable":
            "نشاندن تحلیلی خواندن جدول زمانی از جریان رویداد در رجیستری؛ رویدادی خوانده نمی‌شود.",
        "writetimetable":
            "نشاندن تحلیلی نوشتن جدول زمانی در جریان رویداد در رجیستری؛ رویدادی نوشته نمی‌شود.",
        "seek":
            "نشاندن تحلیلی موقعیت خواندن در جریان رویداد در رجیستری؛ موقعیتی نشانده نمی‌شود.",
        "eventStreamProcessor":
            "نشاندن تحلیلی اعمال تابع تحلیلی جریان بر جریان رویداد در رجیستری؛ تابعی اعمال نمی‌شود.",
        "package":
            "نشاندن تحلیلی بسته‌بندی تابع پردازش جریان در آرشیو قابل استقرار در رجیستری؛ آرشیوی ساخته نمی‌شود.",
    }
    EX = {
        "kafkaStream": "h=kafkaStream(2,4); s=h.Stored;",
        "inMemoryStream": "h=inMemoryStream(2,4); s=h.Stored;",
        "testStream": "h=testStream(2,4); s=h.Stored;",
        "readtimetable": "h=readtimetable(2,4); s=h.Stored;",
        "writetimetable": "h=writetimetable(2,4); s=h.Stored;",
        "seek": "h=seek(2,4); s=h.Stored;",
        "eventStreamProcessor": "h=eventStreamProcessor(2,4); s=h.Stored;",
        "package": "h=package(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
