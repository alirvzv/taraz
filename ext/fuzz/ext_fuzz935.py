"""نامزد نزدیک صف، GPU Coder، هرگز به‌عنوان هسته ساخته
نشده بود؛ در گام‌های پیشین با هشت نام سادهٔ مستند و هر
هشت غایب رد شده بود چون از آستانه نمی‌گذشت و مانده‌ای
نمی‌گذاشت (codegen و gpucoder و cudaMemoryManager و
half و selectdata و stencilfun و
analyzeNetworkForCodegen و cnncodegen). بازشماری
نام‌های سادهٔ مستند آن در صفحات رسمی MathWorks از GPU
Coder — ساخت کرنل، یادگیری عمیق، کارایی و حافظه —
سه نام دیگر داد: gpuPerformanceAnalyzer و gpuprofile
و freeUnusedMemory؛ پس یازده نام سادهٔ مستند شد و پیش
از ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۶۹۴۰ بود و با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است): هر یازده نام
غایب و هیچ نام از پیش حاضر نبود، پس از آستانهٔ هشت
گذشت و برداشت پیشین «هشت بی‌مانده» با این بازشماری
اصلاح شد. این گام هشت نام هسته را می‌سازد و سه نام
مستند دیگر غایب و در مانده است و ساخته نشد:
gpuPerformanceAnalyzer و gpuprofile و
freeUnusedMemory. نامزدهای ردشدهٔ صف با شمارشان
ثبت‌اند: Simulink Design Optimization چهار، Motor
Control Blockset صفر، Simulink Check یک، Simulink
Test هفت، Vision HDL Toolbox چهار، Wireless HDL
Toolbox دو، MATLAB Coder سه و Simulink Desktop
Real-Time شش نام سادهٔ مستند غایب؛ و چهارده نامزد
بعدی صف گام ۹۳۱ هسته‌شان پیش‌تر ساخته شده است.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
codegen از کد متلب کد C یا C++ می‌سازد؛ gpucoder
برنامهٔ GPU Coder را باز می‌کند؛ cudaMemoryManager
مصرف حافظهٔ مدیر حافظهٔ مشترک GPU برای توابع MEX را
می‌پرسد؛ half شیء عددی نیم‌دقت می‌سازد؛ selectdata
برش‌های آرایه را برمی‌گزیند و کد CUDA می‌سازد؛
stencilfun برای توابع استنسیل کد CUDA می‌سازد؛
analyzeNetworkForCodegen شبکهٔ یادگیری عمیق را برای
تولید کد تحلیل می‌کند؛ و cnncodegen برای شبکهٔ
یادگیری عمیق روی GPU آرم مالی کد می‌سازد. موتور
واقعی نیست: هیچ کد C یا C++ یا CUDA ساخته نمی‌شود،
هیچ برنامه‌ای باز نمی‌شود، هیچ حافظهٔ GPU پرسیده یا
آزاد نمی‌شود، هیچ شیء نیم‌دقت یا کرنل یا شبکه‌ای
ساخته و تحلیل نمی‌شود و Launched و Connected همیشه
صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و
رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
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
    cat = "GPU Coder"
    REGISTRY = {}
    SPECS = {
        "codegen": 1,
        "gpucoder": 2,
        "cudaMemoryManager": 3,
        "half": 4,
        "selectdata": 5,
        "stencilfun": 6,
        "analyzeNetworkForCodegen": 7,
        "cnncodegen": 8,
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
        "codegen":
            "نشاندن تحلیلی ساخت کد C یا C++ از کد متلب در رجیستری؛ کدی ساخته نمی‌شود.",
        "gpucoder":
            "نشاندن تحلیلی بازکردن برنامهٔ GPU Coder در رجیستری؛ برنامه‌ای باز نمی‌شود.",
        "cudaMemoryManager":
            "نشاندن تحلیلی پرسش مصرف حافظهٔ مدیر حافظهٔ مشترک GPU در رجیستری؛ حافظه‌ای پرسیده نمی‌شود.",
        "half":
            "نشاندن تحلیلی ساخت شیء عددی نیم‌دقت در رجیستری؛ شیئی ساخته نمی‌شود.",
        "selectdata":
            "نشاندن تحلیلی گزینش برش‌های آرایه و ساخت کد CUDA در رجیستری؛ کدی ساخته نمی‌شود.",
        "stencilfun":
            "نشاندن تحلیلی ساخت کد CUDA برای توابع استنسیل در رجیستری؛ کدی ساخته نمی‌شود.",
        "analyzeNetworkForCodegen":
            "نشاندن تحلیلی تحلیل شبکهٔ یادگیری عمیق برای تولید کد در رجیستری؛ شبکه‌ای تحلیل نمی‌شود.",
        "cnncodegen":
            "نشاندن تحلیلی ساخت کد شبکهٔ یادگیری عمیق برای GPU آرم مالی در رجیستری؛ کدی ساخته نمی‌شود.",
    }
    EX = {
        "codegen": "h=codegen(2,4); s=h.Stored;",
        "gpucoder": "h=gpucoder(2,4); s=h.Stored;",
        "cudaMemoryManager": "h=cudaMemoryManager(2,4); s=h.Stored;",
        "half": "h=half(2,4); s=h.Stored;",
        "selectdata": "h=selectdata(2,4); s=h.Stored;",
        "stencilfun": "h=stencilfun(2,4); s=h.Stored;",
        "analyzeNetworkForCodegen": "h=analyzeNetworkForCodegen(2,4); s=h.Stored;",
        "cnncodegen": "h=cnncodegen(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
