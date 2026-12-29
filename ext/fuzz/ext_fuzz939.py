"""نامزد نزدیک صف، Simulink Test، هرگز به‌عنوان هسته ساخته
نشده بود؛ در گام ۹۳۵ با هفت نام سادهٔ مستند غایب ثبت شده
بود و از آستانه نمی‌گذشت. بازشماری نام‌های سادهٔ مستند آن
در صفحات رسمی MathWorks از Simulink Test — اسکریپت‌های
آزمون و آزمون‌های سیمولینک مبتنی بر متلب — دو نام دیگر
داد: addModelCoverage و addSimulinkTestResults؛ پس ده نام
سادهٔ مستند شد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۹۴۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): نه نام غایب و یک نام از پیش حاضر (simulate) بود،
پس از آستانهٔ هشت گذشت و برداشت پیشین «هفت نام غایب» با
این بازشماری اصلاح شد. این گام هشت نام هسته را می‌سازد و
یک نام مستند دیگر غایب و در مانده است و ساخته نشد:
addSimulinkTestResults. بازشماری نامزد نزدیک دیگر،
Simulink Desktop Real-Time، شش نام سادهٔ مستند غایب را
تأیید کرد (sldrtkernel و rtwho و sldrtconfigset و
createTimer و loadExecutable و loadDriver؛ stop و wait
از پیش حاضرند) و از آستانه نگذشت. نامزدهای ردشدهٔ صف با
شمار ثبت‌شده‌شان: Simulink Design Optimization چهار،
Motor Control Blockset صفر، Simulink Check یک، Vision
HDL Toolbox چهار، Wireless HDL Toolbox دو، MATLAB Coder
سه و Simulink Desktop Real-Time شش نام سادهٔ مستند غایب؛
خانوادهٔ GPU Coder به‌سبب کار هم‌زمان لاین ۱ برگزیده نشد.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
loadSystem مدل را برای آزمون سیمولینک مبتنی بر متلب
بارگذاری می‌کند؛ createSimulationInput شیء ورودی
شبیه‌سازی می‌سازد؛ createTemporaryFolder پوشهٔ موقت
می‌سازد؛ assumeSignalsMatch و assertSignalsMatch و
fatalAssertSignalsMatch و verifySignalsMatch هم‌ارزی دو
مجموعه‌داده را به‌ترتیب فرض و ادعا و ادعای مرگبار و
راستی‌آزمایی می‌کنند؛ و addModelCoverage گردآوری پوشش
مدل را برای آزمون‌های سیمولینک فعال می‌کند. موتور واقعی
نیست: هیچ مدلی بارگذاری یا شبیه‌سازی نمی‌شود، هیچ شیء
ورودی یا پوشه‌ای ساخته نمی‌شود، هیچ داده‌ای سنجیده
نمی‌شود، هیچ پوششی گردآوری و هیچ نتیجه‌ای به مدیر آزمون
فرستاده نمی‌شود و Launched و Connected همیشه صفرند و
هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا D8
ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Simulink Test"
    REGISTRY = {}
    SPECS = {
        "loadSystem": 1,
        "createSimulationInput": 2,
        "createTemporaryFolder": 3,
        "assumeSignalsMatch": 4,
        "assertSignalsMatch": 5,
        "fatalAssertSignalsMatch": 6,
        "verifySignalsMatch": 7,
        "addModelCoverage": 8,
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
        "loadSystem":
            "نشاندن تحلیلی بارگذاری مدل برای آزمون سیمولینک در رجیستری؛ مدلی بارگذاری نمی‌شود.",
        "createSimulationInput":
            "نشاندن تحلیلی ساخت شیء ورودی شبیه‌سازی در رجیستری؛ شیئی ساخته نمی‌شود.",
        "createTemporaryFolder":
            "نشاندن تحلیلی ساخت پوشهٔ موقت در رجیستری؛ پوشه‌ای ساخته نمی‌شود.",
        "assumeSignalsMatch":
            "نشاندن تحلیلی فرض هم‌ارزی دو مجموعه‌داده در رجیستری؛ داده‌ای سنجیده نمی‌شود.",
        "assertSignalsMatch":
            "نشاندن تحلیلی ادعای هم‌ارزی دو مجموعه‌داده در رجیستری؛ داده‌ای سنجیده نمی‌شود.",
        "fatalAssertSignalsMatch":
            "نشاندن تحلیلی ادعای مرگبار هم‌ارزی دو مجموعه‌داده در رجیستری؛ داده‌ای سنجیده نمی‌شود.",
        "verifySignalsMatch":
            "نشاندن تحلیلی راستی‌آزمایی هم‌ارزی دو مجموعه‌داده در رجیستری؛ داده‌ای سنجیده نمی‌شود.",
        "addModelCoverage":
            "نشاندن تحلیلی فعال‌سازی گردآوری پوشش مدل برای آزمون‌های سیمولینک در رجیستری؛ پوششی گردآوری نمی‌شود.",
    }
    EX = {
        "loadSystem": "h=loadSystem(2,4); s=h.Stored;",
        "createSimulationInput": "h=createSimulationInput(2,4); s=h.Stored;",
        "createTemporaryFolder": "h=createTemporaryFolder(2,4); s=h.Stored;",
        "assumeSignalsMatch": "h=assumeSignalsMatch(2,4); s=h.Stored;",
        "assertSignalsMatch": "h=assertSignalsMatch(2,4); s=h.Stored;",
        "fatalAssertSignalsMatch": "h=fatalAssertSignalsMatch(2,4); s=h.Stored;",
        "verifySignalsMatch": "h=verifySignalsMatch(2,4); s=h.Stored;",
        "addModelCoverage": "h=addModelCoverage(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
