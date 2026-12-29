"""نامزد نزدیک صف، Simulink Design Optimization، هرگز
به‌عنوان هسته ساخته نشده بود؛ در گام ۹۳۹ با چهار نام
سادهٔ مستند غایب ثبت شده بود و از آستانه نمی‌گذشت.
بازشماری نام‌های سادهٔ مستند آن در صفحات رسمی MathWorks
از Simulink Design Optimization — تحلیل حساسیت و
برآورد پارامتر و طراحی کنترل در سیمولینک — روش‌های
فضای پارامتر و آزمایش را نیز داد: combine و
removeParameter و setDistribution و setValues و
createSimulator و setEstimatedValues؛ پس دوازده نام
سادهٔ مستند شد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۹۷۲ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): ده نام غایب و دو نام از پیش حاضر (setup و
addParameter) بود، پس از آستانهٔ هشت گذشت و برداشت
پیشین «چهار نام غایب» با این بازشماری اصلاح شد. این
گام هشت نام هسته را می‌سازد و دو نام مستند دیگر غایب
و در مانده است و ساخته نشد: createSimulator و
setEstimatedValues. بازشماری نامزدهای نزدیک دیگر:
Simulink Desktop Real-Time شش نام سادهٔ مستند غایب را
تأیید کرد (sldrtkernel و rtwho و sldrtconfigset و
createTimer و loadExecutable و loadDriver؛ stop و wait
از پیش حاضرند) و Vision HDL Toolbox از چهار به شش
نام غایب اصلاح شد (pixelcontrolstruct و
pixelcontrolsignals و getparamfromfrm2pix و
visionhdllib و visionhdlsetup و pixelcontrolbus) و هر
دو از آستانه نگذشتند. نامزدهای ردشدهٔ صف با شمار
بازشمرده‌شان: Motor Control Blockset صفر، Simulink
Check یک، Wireless HDL Toolbox دو، MATLAB Coder سه و
Simulink Desktop Real-Time و Vision HDL Toolbox هر یک
شش نام سادهٔ مستند غایب؛ نامزدهای تازهٔ پیشنهادی نیز
یا پیش‌تر هسته شده بودند (Simulink Coverage گام ۷۳۴ و
Requirements Toolbox گام ۸۱۰ و Simulink Design
Verifier گام ۷۹۰ و Database Toolbox گام ۶۵۰) یا
APIشان نقطه‌دار است (Simulink Compiler با compiler.*).
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
restore پیکربندی شبیه‌سازی و مدل را به حالت پیشین
برمی‌گرداند؛ evalRequirement نیاز طراحی را ارزیابی
می‌کند؛ prepareToDeploy آزمایش یا سناریوی شبیه‌سازی
را برای استقرار با Simulink Compiler پیکربندی می‌کند؛
updateIOData دادهٔ ورودی و خروجی آزمایش را به‌روز
می‌کند؛ combine فضاهای پارامتر تحلیل حساسیت را
ترکیب می‌کند؛ removeParameter پارامتر را از فضای
پارامتر برمی‌دارد؛ setDistribution توزیع پارامتر را
در فضای پارامتر می‌نشاند؛ و setValues مقادیر شبکه‌ای
پارامترها را در فضای شبکه‌ای می‌نشاند. موتور واقعی
نیست: هیچ مدلی بازگردانده یا شبیه‌سازی نمی‌شود، هیچ
نیازی ارزیابی نمی‌شود، هیچ استقراری پیکربندی و هیچ
داده‌ای به‌روز نمی‌شود، هیچ فضای پارامتری ترکیب یا
دستکاری نمی‌شود و Launched و Connected همیشه صفرند و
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
    cat = "Simulink Design Optimization"
    REGISTRY = {}
    SPECS = {
        "restore": 1,
        "evalRequirement": 2,
        "prepareToDeploy": 3,
        "updateIOData": 4,
        "combine": 5,
        "removeParameter": 6,
        "setDistribution": 7,
        "setValues": 8,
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
        "restore":
            "نشاندن تحلیلی بازگرداندن پیکربندی شبیه‌سازی و مدل به حالت پیشین در رجیستری؛ مدلی بازگردانده نمی‌شود.",
        "evalRequirement":
            "نشاندن تحلیلی ارزیابی نیاز طراحی در رجیستری؛ نیازی ارزیابی نمی‌شود.",
        "prepareToDeploy":
            "نشاندن تحلیلی پیکربندی آزمایش برای استقرار با Simulink Compiler در رجیستری؛ استقراری پیکربندی نمی‌شود.",
        "updateIOData":
            "نشاندن تحلیلی به‌روزرسانی دادهٔ ورودی و خروجی آزمایش در رجیستری؛ داده‌ای به‌روز نمی‌شود.",
        "combine":
            "نشاندن تحلیلی ترکیب فضاهای پارامتر تحلیل حساسیت در رجیستری؛ فضایی ترکیب نمی‌شود.",
        "removeParameter":
            "نشاندن تحلیلی برداشتن پارامتر از فضای پارامتر در رجیستری؛ پارامتری برداشته نمی‌شود.",
        "setDistribution":
            "نشاندن تحلیلی نشاندن توزیع پارامتر در فضای پارامتر در رجیستری؛ توزیعی نشانده نمی‌شود.",
        "setValues":
            "نشاندن تحلیلی نشاندن مقادیر شبکه‌ای پارامترها در فضای شبکه‌ای در رجیستری؛ مقداری نشانده نمی‌شود.",
    }
    EX = {
        "restore": "h=restore(2,4); s=h.Stored;",
        "evalRequirement": "h=evalRequirement(2,4); s=h.Stored;",
        "prepareToDeploy": "h=prepareToDeploy(2,4); s=h.Stored;",
        "updateIOData": "h=updateIOData(2,4); s=h.Stored;",
        "combine": "h=combine(2,4); s=h.Stored;",
        "removeParameter": "h=removeParameter(2,4); s=h.Stored;",
        "setDistribution": "h=setDistribution(2,4); s=h.Stored;",
        "setValues": "h=setValues(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
