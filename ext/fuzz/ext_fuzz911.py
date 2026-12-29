"""نامزدهای داده‌شده به ترتیب بازشمرده شدند و نخستین
نامزد، SoC Blockset، از آستانهٔ هشت گذشت: بازشماری
نام‌های سادهٔ مستند آن در صفحه‌های رسمی MathWorks —
صفحهٔ System on Chip، صفحهٔ Processor Software،
فهرست توابع SoC Blockset و یادداشت‌های انتشار —
پانزده نام ساده داد: socModelAnalyzer و
socFunctionAnalyzer و socAlgorithmAnalyzerReport و
socExportReferenceDesign و socTaskSchedulability و
socCreateModel و socModelBuilder و socSDCardImage و
socWriteSDCardImage و socHardwareUsage و socTaskTimes
و socHardwareBoard و socIPCore و socModelCreator و
soc_blockset_profile؛ پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۸۴۴ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ
این فایل دقیقاً ۸ است) و هر پانزده غایب بودند؛
اشاره‌های متنی پیشین به برخی نام‌ها در یادداشت‌های
نامزدی گام‌های قبلی، حضور در BUILTINS نیست. نوبت به
Spreadsheet Link با سیزده نام سادهٔ مستند غایب
(MLPutMatrix و MLPutVar و MLGetMatrix و MLGetVar و
MLPutRanges و MLEvalString و MLGetFigure و
MatlabRequest و MLAppendMatrix و MLOpen و MLClose و
MLDeleteMatrix و MLShowMatlabErrors) و Simulink
Design Optimization با پنج نام سادهٔ مستند که چهار
نامش غایب بود (setup حاضر و restore و evalRequirement
و prepareToDeploy و updateIOData غایب؛ بقیه نام‌های
نقطه‌دار sdo.*) و Motor Control Blockset با صفر نام
سادهٔ مستند (فقط بلوک) نرسید. این گام هشت نام هسته
را می‌سازد و هفت نام مستند دیگر غایب و در مانده است
و ساخته نشد: socWriteSDCardImage و socHardwareUsage
و socTaskTimes و socHardwareBoard و socIPCore و
socModelCreator و soc_blockset_profile. قرارداد هر
نام از مستندات رسمی MathWorks خوانده شد:
socModelAnalyzer شمار عملیات مدل Simulink را برآورد
می‌کند؛ socFunctionAnalyzer شمار عملیات تابع MATLAB
را برآورد می‌کند؛ socAlgorithmAnalyzerReport گزارش
تحلیل الگوریتم را باز می‌کند؛ socExportReferenceDesign
طرح مرجع سفارشی را برای HDL Workflow Advisor صادر
می‌کند؛ socTaskSchedulability زمان‌بندی‌پذیری مجموعهٔ
وظیفه‌ها را برای تخصیص هسته تعیین می‌کند؛
socCreateModel مدل اسکلتی SoC Blockset برای مجموعهٔ
وظیفه می‌سازد؛ socModelBuilder مدل SoC را روی
بردهای SoC و FPGA می‌سازد و بارگذاری و اجرا می‌کند؛
و socSDCardImage مسیر تصویر کارت SD را می‌دهد.
موتور واقعی نیست: هیچ مدلی تحلیل یا ساخته یا روی
بردی اجرا نمی‌شود، هیچ گزارش یا طرحی صادر نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است: هر نام
با دو بُعد تحلیلی در رجیستری این فرایند ذخیره می‌شود
(Stored یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند،
با Simulated یک. این مرز در D1 تا D8 ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛ mr.py
دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "SoC Blockset"
    REGISTRY = {}
    SPECS = {
        "socModelAnalyzer": 1,
        "socFunctionAnalyzer": 2,
        "socAlgorithmAnalyzerReport": 3,
        "socExportReferenceDesign": 4,
        "socTaskSchedulability": 5,
        "socCreateModel": 6,
        "socModelBuilder": 7,
        "socSDCardImage": 8,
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
        "socModelAnalyzer":
            "نشاندن تحلیلی تحلیل‌گر مدل SoC در رجیستری؛ مدلی تحلیل نمی‌شود.",
        "socFunctionAnalyzer":
            "نشاندن تحلیلی تحلیل‌گر تابع SoC در رجیستری؛ تابعی تحلیل نمی‌شود.",
        "socAlgorithmAnalyzerReport":
            "نشاندن تحلیلی گزارش تحلیل الگوریتم در رجیستری؛ گزارشی باز نمی‌شود.",
        "socExportReferenceDesign":
            "نشاندن تحلیلی صدور طرح مرجع در رجیستری؛ طرحی صادر نمی‌شود.",
        "socTaskSchedulability":
            "نشاندن تحلیلی زمان‌بندی‌پذیری وظیفه در رجیستری؛ زمان‌بندی‌ای سنجیده نمی‌شود.",
        "socCreateModel":
            "نشاندن تحلیلی ساخت مدل SoC در رجیستری؛ مدلی ساخته نمی‌شود.",
        "socModelBuilder":
            "نشاندن تحلیلی سازندهٔ مدل SoC در رجیستری؛ چیزی روی برد ساخته یا اجرا نمی‌شود.",
        "socSDCardImage":
            "نشاندن تحلیلی تصویر کارت SD در رجیستری؛ مسیری داده نمی‌شود.",
    }
    EX = {
        "socModelAnalyzer": "h=socModelAnalyzer(2,4); s=h.Stored;",
        "socFunctionAnalyzer": "h=socFunctionAnalyzer(2,4); s=h.Stored;",
        "socAlgorithmAnalyzerReport": "h=socAlgorithmAnalyzerReport(2,4); s=h.Stored;",
        "socExportReferenceDesign": "h=socExportReferenceDesign(2,4); s=h.Stored;",
        "socTaskSchedulability": "h=socTaskSchedulability(2,4); s=h.Stored;",
        "socCreateModel": "h=socCreateModel(2,4); s=h.Stored;",
        "socModelBuilder": "h=socModelBuilder(2,4); s=h.Stored;",
        "socSDCardImage": "h=socSDCardImage(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
