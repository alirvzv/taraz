"""نامزدهای داده‌شده به ترتیب سنجیده شدند و هر چهار
صادقانه کنار رفتند: Vehicle Dynamics Blockset در گام
۸۹۵ با نه نام سادهٔ مستند بررسی‌شده و هشت نام غایب
رد شده بود؛ Simulink Real-Time هسته‌اش ساخته شده
است (cat آن در ext_fuzz798 و ext_compat801 هست)؛
Motor Control Blockset در گام ۸۹۱ با شش نام مستند
همه mcb.* نقطه‌دار و صفر نام ساده رد شده بود؛ و
Powertrain Blockset در گام ۷۲۶ چون بیست نام سادهٔ
مستند تازه نمی‌داد و تقریباً سراسر بلوک Simulink
است رد شده بود. نامزد بعدی، System Composer، هرگز
به‌عنوان هسته ساخته نشده بود (cat آن در ext/ نیست؛
تنها اشاره‌اش در PHASES-fa.md یک بار و در گام ۶۷۴
به‌عنوان نامزد نقطه‌دار است و در DOCS-fa.md صفر
بار آمده) و بازشماری نام‌های سادهٔ روشی آن در صفحهٔ
رسمی Author Architecture Models در MathWorks
سی‌وشش نام داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۷۹۶ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): سی نام غایب بودند و شش نام از پیش حاضر
بودند، پس از آستانهٔ شانزده گذشت و برداشت پیشین
«سراسر نقطه‌دار» با این بازشماری اصلاح شد. این گام
هشت نام هسته را می‌سازد و بیست‌ودو نام مستند دیگر
غایب و در مانده است و ساخته نشد: linkToModel و addComponent و getComponent و addPort و getPort و getConnectorTo و setName و getShown و setShown و getSmartConnectPolicy و setSmartConnectPolicy و IsAdapterComponent و setMaskImage و destroy و getParameter و getParameterPromotedFrom و getEvaluatedParameterValue و getParameterNames و getParameterValue و setParameterValue و setUnit و resetParameterToDefault.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
createArchitectureModel از مؤلفه مدل معماری می‌سازد؛
createArchitectureSubsystem از مؤلفه زیرسامانهٔ
معماری می‌سازد؛ inlineComponent معماری یا رفتار
ارجاعی را از مؤلفه برمی‌دارد؛ smartConnect مؤلفه‌های
برگزیده را با نام درگاه یا سیاست سفارشی خودکار وصل
می‌کند؛ getUnconnectedPorts درگاه‌های وصل‌نشده را
می‌گیرد؛ getQualifiedName نام واجدشرایط عنصر مدل را
می‌گیرد؛ addParameter به معماری پارامتر می‌افزاید؛
و resetToDefault مقدار پارامتر را به پیش‌فرض
برمی‌گرداند. موتور واقعی نیست: هیچ مدل معماری
ساخته نمی‌شود، هیچ مؤلفه یا درگاهی وصل نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی
جعل نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است:
هر نام با دو بُعد تحلیلی در رجیستری این فرایند
ذخیره می‌شود (Stored یک و NumModels شمار رکوردهای
همان جفت بُعد و NumType شمار همان نوع برای آن جفت)
و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1
تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "System Composer"
    REGISTRY = {}
    SPECS = {
        "createArchitectureModel": 1,
        "createArchitectureSubsystem": 2,
        "inlineComponent": 3,
        "smartConnect": 4,
        "getUnconnectedPorts": 5,
        "getQualifiedName": 6,
        "addParameter": 7,
        "resetToDefault": 8,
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
            # Gholam step1509: addParameter(p, 'name', default
            # [, validator]) is the inputParser form (core);
            # the two-number registry form below stays.
            if name == "addParameter" and a:
                import mr as _mr
                if isinstance(a[0], _mr.InputParserObject):
                    return _mr._parser_method(
                        it, a[0], "addParameter", a[1:])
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
        "createArchitectureModel":
            "نشاندن تحلیلی ساخت مدل معماری از مؤلفه در رجیستری؛ مدلی ساخته نمی‌شود.",
        "createArchitectureSubsystem":
            "نشاندن تحلیلی ساخت زیرسامانهٔ معماری در رجیستری؛ زیرسامانه‌ای ساخته نمی‌شود.",
        "inlineComponent":
            "نشاندن تحلیلی درون‌خطی‌کردن مؤلفه در رجیستری؛ ارجاعی برداشته نمی‌شود.",
        "smartConnect":
            "نشاندن تحلیلی اتصال هوشمند در رجیستری؛ مؤلفه‌ای وصل نمی‌شود.",
        "getUnconnectedPorts":
            "نشاندن تحلیلی درگاه‌های وصل‌نشده در رجیستری؛ درگاهی خوانده نمی‌شود.",
        "getQualifiedName":
            "نشاندن تحلیلی نام واجدشرایط در رجیستری؛ عنصری خوانده نمی‌شود.",
        "addParameter":
            "addParameter(p, 'name', default[, validator]) پارامتر نام/مقدار به طرح inputParser می‌افزاید؛ صورت دونعددی نشاندن تحلیلی رجیستری است.",
        "resetToDefault":
            "نشاندن تحلیلی بازگردانی به پیش‌فرض در رجیستری؛ مقداری بازنشانی نمی‌شود.",
    }
    EX = {
        "createArchitectureModel": "h=createArchitectureModel(2,4); s=h.Stored;",
        "createArchitectureSubsystem": "h=createArchitectureSubsystem(2,4); s=h.Stored;",
        "inlineComponent": "h=inlineComponent(2,4); s=h.Stored;",
        "smartConnect": "h=smartConnect(2,4); s=h.Stored;",
        "getUnconnectedPorts": "h=getUnconnectedPorts(2,4); s=h.Stored;",
        "getQualifiedName": "h=getQualifiedName(2,4); s=h.Stored;",
        "addParameter": "h=addParameter(2,4); s=h.Stored;",
        "resetToDefault": "h=resetToDefault(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}
    # Gholam step1509: inputParser form takes 3-4 inputs.
    ARITY["addParameter"] = (-1, 1)

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
