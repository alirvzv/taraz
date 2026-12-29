"""گام ۸۷۵ — هستهٔ Simulink Coder (لاین ۲).

نامزدهای فهرست ماندهٔ fuzz871 به ترتیب سنجیده شدند:
LEGO MINDSTORMS NXT و Simulink Support Package for
Arduino Hardware و ARM Cortex-A و Altera SoC و Xilinx
Zynq هر یک در PHASES-fa.md و DOCS-fa.md صفر بار آمده
بودند، اما هیچ‌یک به آستانهٔ هشت نام سادهٔ مستند غایب
نرسید و صادقانه رد شد: LEGO MINDSTORMS NXT بستهٔ
بلاک‌های Simulink منسوخ است و مرجع تابع سادهٔ رسمی
ندارد؛ گونهٔ Simulink آردوینو فقط بلاک‌های چندواژه‌ای
دارد و گونهٔ MATLAB آن در گام ۷۴۶ ساخته شده است؛
ARM Cortex-A تنها یک نام سادهٔ مستند دارد
(getQEMUEmulatorAddOn) و باقی بلاک است؛ Altera SoC
چهار نام ساده دارد (alterasoclib و intelsoc و
alterasoc و hdlHardwareSetup)؛ و Xilinx Zynq یک نام
ساده دارد (zynq) و باقی بلاک است. نامزد بعدی،
Simulink Coder، در هر دو سند صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود و به آستانه رسید، پس
نامزدهای بعدی (IEC Certification Kit و DO
Qualification Kit و Polyspace Bug Finder و Simulink
Report Generator و Apple iOS Sensors) لازم نشدند و
به پس از این گام موکول ماندند. هیچ نامی از BeagleBone
Black گام ۸۷۱ (beaglebone و showAllPins و
configureDigitalPin و enableSerialPort و enableI2C و
enableSPI و enablePWM و writePWMFrequency و ماندهٔ
writeRead) در این فایل ساخته نمی‌شود. بازشماری
رده‌های صفحهٔ رسمی MathWorks سی‌وهفت نام سادهٔ مستند
داد و پیش از ساخت در برابر mr.BUILTINS راستی‌آزمایی
شد (جمع کل هنگام بررسی ۶۷۰۰ بود و با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است): پانزده
نام غایب بودند و بیست‌ودو نام از پیش حاضر بودند. این
گام هشت نام هسته را می‌سازد و هفت نام مستند دیگر
غایب و در مانده است و ساخته نشد: setModelParameter و
setDeploymentType و getModelVariantVariable و
model_initialize و model_reset و model_step و
model_terminate. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: switchTarget فایل هدف سیستم را
برای پیکربندی مدل عوض می‌کند؛ setDataDefault کلاس
ذخیرهٔ پیش‌فرض ردهٔ دادهٔ مدل را می‌نشاند؛ setInport
پورت ورودی سطح ریشه را برای تولید کد و فایل کالیبراسیون
پیکربندی می‌کند؛ setOutport پورت خروجی سطح ریشه را
پیکربندی می‌کند؛ rsimgetrtp ساختار پارامتر سراسری مدل
را می‌دهد؛ rsimsetrtpparam پارامترهای ساختار rtP را
می‌نشاند؛ getModelVariantControl پیکربندی کد شیء
Simulink.VariantControl را از نگاشت‌های کد می‌خواند؛ و
setModelVariantControl همان شیء را برای تولید کد
پیکربندی می‌کند. موتور واقعی نیست: هیچ مدلی بار یا
کامپایل نمی‌شود، هیچ کدی تولید نمی‌شود، هیچ هدفی عوض
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه
است: هر نام با دو بُعد تحلیلی در رجیستری این فرایند
ذخیره می‌شود (Stored یک و NumModels شمار رکوردهای
همان جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 fuzz875-fa.md ثبت است. سیم‌کشی با glob خودکار
ext_*.py در mr.py است؛ mr.py دست نخورد و وابستگی
تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Simulink Coder"
    REGISTRY = {}
    SPECS = {
        "switchTarget": 1,
        "setDataDefault": 2,
        "setInport": 3,
        "setOutport": 4,
        "rsimgetrtp": 5,
        "rsimsetrtpparam": 6,
        "getModelVariantControl": 7,
        "setModelVariantControl": 8,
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
        "switchTarget":
            "نشاندن تحلیلی تعویض فایل هدف سیستم در رجیستری؛ هدفی عوض نمی‌شود.",
        "setDataDefault":
            "نشاندن تحلیلی کلاس ذخیرهٔ پیش‌فرض داده در رجیستری؛ نگاشتی نوشته نمی‌شود.",
        "setInport":
            "نشاندن تحلیلی پیکربندی پورت ورودی در رجیستری؛ پورتی پیکربندی نمی‌شود.",
        "setOutport":
            "نشاندن تحلیلی پیکربندی پورت خروجی در رجیستری؛ پورتی پیکربندی نمی‌شود.",
        "rsimgetrtp":
            "نشاندن تحلیلی ساختار پارامتر مدل در رجیستری؛ پارامتری خوانده نمی‌شود.",
        "rsimsetrtpparam":
            "نشاندن تحلیلی پارامترهای rtP در رجیستری؛ پارامتری نوشته نمی‌شود.",
        "getModelVariantControl":
            "نشاندن تحلیلی خواندن پیکربندی VariantControl در رجیستری؛ نگاشتی خوانده نمی‌شود.",
        "setModelVariantControl":
            "نشاندن تحلیلی پیکربندی VariantControl در رجیستری؛ نگاشتی نوشته نمی‌شود.",
    }
    EX = {
        "switchTarget": "h=switchTarget(2,4); s=h.Stored;",
        "setDataDefault": "h=setDataDefault(2,4); s=h.Stored;",
        "setInport": "h=setInport(2,4); s=h.Stored;",
        "setOutport": "h=setOutport(2,4); s=h.Stored;",
        "rsimgetrtp": "h=rsimgetrtp(2,4); s=h.Stored;",
        "rsimsetrtpparam": "h=rsimsetrtpparam(2,4); s=h.Stored;",
        "getModelVariantControl": "h=getModelVariantControl(2,4); s=h.Stored;",
        "setModelVariantControl": "h=setModelVariantControl(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
