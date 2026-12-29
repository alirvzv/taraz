"""خانوادهٔ تازهٔ بعدی از نامزدهای ثبت‌شده در یادداشت
۹۱۱ برداشته شد: Spreadsheet Link با سیزده نام سادهٔ
مستند غایب شمرده شده بود — MLPutMatrix و MLPutVar و
MLGetMatrix و MLGetVar و MLPutRanges و MLEvalString و
MLGetFigure و MatlabRequest و MLAppendMatrix و MLOpen
و MLClose و MLDeleteMatrix و MLShowMatlabErrors؛ پیش
از ساخت غیبت هر سیزده نام در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۸۵۲ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است) و هر سیزده غایب بودند؛ اشاره‌های متنی پیشین
در یادداشت‌های نامزدی گام‌های قبلی، حضور در BUILTINS
نیست. این گام هشت نام هسته را می‌سازد و پنج نام
مستند دیگر غایب و در مانده است و ساخته نشد:
MLAppendMatrix و MLOpen و MLClose و MLDeleteMatrix و
MLShowMatlabErrors. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: MLPutMatrix دادهٔ ماتریس MATLAB
را در محدوده‌ای از کاربرگ Excel می‌نویسد؛ MLPutVar
متغیر MATLAB را به Excel می‌فرستد؛ MLGetMatrix دادهٔ
محدودهٔ کاربرگ را به‌صورت ماتریس MATLAB می‌خواند؛
MLGetVar متغیر را از Excel به MATLAB می‌آورد؛
MLPutRanges محدوده‌های داده را در کاربرگ می‌نویسد؛
MLEvalString رشتهٔ فرمان MATLAB را از Excel اجرا
می‌کند؛ MLGetFigure شکل MATLAB را در کاربرگ Excel
می‌نشاند؛ و MatlabRequest درخواست اجرای MATLAB را از
سوی Excel ثبت می‌کند. موتور واقعی نیست: هیچ اتصال
Excel واقعی برقرار نمی‌شود، هیچ داده‌ای خوانده یا
نوشته نمی‌شود، هیچ فرمانی اجرا و هیچ شکلی نشانده
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Spreadsheet Link"
    REGISTRY = {}
    SPECS = {
        "MLPutMatrix": 1,
        "MLPutVar": 2,
        "MLGetMatrix": 3,
        "MLGetVar": 4,
        "MLPutRanges": 5,
        "MLEvalString": 6,
        "MLGetFigure": 7,
        "MatlabRequest": 8,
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
        "MLPutMatrix":
            "نشاندن تحلیلی نوشتن ماتریس در رجیستری؛ داده‌ای در Excel نوشته نمی‌شود.",
        "MLPutVar":
            "نشاندن تحلیلی فرستادن متغیر در رجیستری؛ متغیری به Excel فرستاده نمی‌شود.",
        "MLGetMatrix":
            "نشاندن تحلیلی خواندن ماتریس در رجیستری؛ داده‌ای از Excel خوانده نمی‌شود.",
        "MLGetVar":
            "نشاندن تحلیلی آوردن متغیر در رجیستری؛ متغیری از Excel آورده نمی‌شود.",
        "MLPutRanges":
            "نشاندن تحلیلی نوشتن محدوده‌ها در رجیستری؛ محدوده‌ای نوشته نمی‌شود.",
        "MLEvalString":
            "نشاندن تحلیلی اجرای رشتهٔ فرمان در رجیستری؛ فرمانی اجرا نمی‌شود.",
        "MLGetFigure":
            "نشاندن تحلیلی نشاندن شکل در رجیستری؛ شکلی در کاربرگ نشانده نمی‌شود.",
        "MatlabRequest":
            "نشاندن تحلیلی درخواست اجرای MATLAB در رجیستری؛ درخواستی به Excel نمی‌رسد.",
    }
    EX = {
        "MLPutMatrix": "h=MLPutMatrix(2,4); s=h.Stored;",
        "MLPutVar": "h=MLPutVar(2,4); s=h.Stored;",
        "MLGetMatrix": "h=MLGetMatrix(2,4); s=h.Stored;",
        "MLGetVar": "h=MLGetVar(2,4); s=h.Stored;",
        "MLPutRanges": "h=MLPutRanges(2,4); s=h.Stored;",
        "MLEvalString": "h=MLEvalString(2,4); s=h.Stored;",
        "MLGetFigure": "h=MLGetFigure(2,4); s=h.Stored;",
        "MatlabRequest": "h=MatlabRequest(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
