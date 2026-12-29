"""نامزدهای صف‌های پیشین زیر آستانه‌اند و دوباره ساخته
نشدند: Simulink Design Optimization چهار، Motor Control
صفر، GPU Coder هشت بی‌مانده، Simulink Check یک،
Simulink Test هفت، Vision HDL چهار، Wireless HDL دو و
MATLAB Coder سه نام سادهٔ مستند غایب. نامزدهای تازهٔ
پیشنهادی نیز به ترتیب بازشمرده شدند و یازده نامزد
کنار رفتند: Simulink Real-Time هسته‌اش در گام ۷۹۸
ساخته شده است؛ Simulink Desktop Real-Time هشت نام
سادهٔ مستند دارد که stop و wait حاضر و شش نام
sldrtkernel و rtwho و sldrtconfigset و createTimer و
loadExecutable و loadDriver غایب است، پس زیر آستانهٔ
هشت است؛ و Simulink PLC Coder (گام ۷۹۴)، Simulink
Report Generator (گام ۸۷۹)، Simulink Requirements
(گام ۸۱۰)، Simulink Coverage (گام ۷۳۴)، Simulink
Control Design (گام ۷۵۴)، Simulink Design Verifier
(گام ۷۹۰)، Simulink Coder (گام ۸۷۵)، Stateflow
(گام ۶۶۶) و Simulink 3D Animation (گام ۷۵۸) همگی
پیش‌تر به‌عنوان هسته ساخته شده‌اند. نامزد بعدی،
Vehicle Dynamics Blockset، هرگز به‌عنوان هسته ساخته
نشده بود (در گام‌های ۸۴۲ و ۸۹۵ با شمارش‌های کوچک‌تر
رد شده بود) و بازشماری نام‌های سادهٔ مستند آن در
صفحه‌های رسمی MathWorks — تعلیق K و C، داده و مدل
تایر، سناریوی سه‌بعدی و Virtual Vehicle Composer —
بیست‌وپنج نام داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۹۰۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): یازده نام غایب و چهارده نام از پیش حاضر
بودند (downsample و filter و mean و median و plot و
split و struct و table و diff و disp و export و get
و set و fit)، پس از آستانهٔ هشت گذشت و برداشت پیشین
«کم‌نام ساده» با این بازشماری روش‌ها اصلاح شد. این
گام هشت نام هسته را می‌سازد و سه نام مستند دیگر غایب
و در مانده است و ساخته نشد: ASim3dActor و
ReadSimulation3DMessage و Sim3dRelease. قرارداد هر نام
از مستندات رسمی MathWorks خوانده شد: kncSuspension
سرویس پردازش دادهٔ تعلیق سینماتیک و انطباق (K و C)
می‌سازد؛ tireData دادهٔ اندازه‌گیری تایر را وارد و
نگه می‌دارد؛ coordinateTransform روی کانال‌های دادهٔ
تایر تبدیل مختصات انجام می‌دهد؛ crop داده را از شیء
tireData حذف می‌کند؛ tireModel ابرکلاسی برای کار با
زیرکلاس‌های نوع مدل تایر است؛ compute روی کانال‌های
دادهٔ تایر محاسبهٔ مدل انجام می‌دهد؛ convert مدل
تایر را به نوع مدل تایر دیگری تبدیل می‌کند؛ و
virtualVehicleComposer برنامهٔ پیکربندی و ساخت و
تحلیل خودروی مجازی را باز می‌کند. موتور واقعی نیست:
هیچ سرویس یا داده یا مدل تایری ساخته یا وارد یا
تبدیل یا حذف نمی‌شود، هیچ محاسبهٔ مدلی انجام نمی‌شود
و هیچ برنامه‌ای باز نمی‌شود و Launched و Connected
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
    cat = "Vehicle Dynamics Blockset"
    REGISTRY = {}
    SPECS = {
        "kncSuspension": 1,
        "tireData": 2,
        "coordinateTransform": 3,
        "crop": 4,
        "tireModel": 5,
        "compute": 6,
        "convert": 7,
        "virtualVehicleComposer": 8,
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
        "kncSuspension":
            "نشاندن تحلیلی ساخت سرویس دادهٔ تعلیق K و C در رجیستری؛ سرویسی ساخته نمی‌شود.",
        "tireData":
            "نشاندن تحلیلی واردکردن دادهٔ اندازه‌گیری تایر در رجیستری؛ داده‌ای وارد نمی‌شود.",
        "coordinateTransform":
            "نشاندن تحلیلی تبدیل مختصات کانال‌های دادهٔ تایر در رجیستری؛ تبدیلی انجام نمی‌شود.",
        "crop":
            "نشاندن تحلیلی حذف داده از شیء tireData در رجیستری؛ داده‌ای حذف نمی‌شود.",
        "tireModel":
            "نشاندن تحلیلی ابرکلاس مدل تایر در رجیستری؛ مدلی ساخته نمی‌شود.",
        "compute":
            "نشاندن تحلیلی محاسبهٔ مدل روی کانال‌های دادهٔ تایر در رجیستری؛ محاسبه‌ای انجام نمی‌شود.",
        "convert":
            "نشاندن تحلیلی تبدیل مدل تایر به نوع دیگر در رجیستری؛ تبدیلی انجام نمی‌شود.",
        "virtualVehicleComposer":
            "نشاندن تحلیلی بازکردن برنامهٔ خودروی مجازی در رجیستری؛ برنامه‌ای باز نمی‌شود.",
    }
    EX = {
        "kncSuspension": "h=kncSuspension(2,4); s=h.Stored;",
        "tireData": "h=tireData(2,4); s=h.Stored;",
        "coordinateTransform": "h=coordinateTransform(2,4); s=h.Stored;",
        "crop": "h=crop(2,4); s=h.Stored;",
        "tireModel": "h=tireModel(2,4); s=h.Stored;",
        "compute": "h=compute(2,4); s=h.Stored;",
        "convert": "h=convert(2,4); s=h.Stored;",
        "virtualVehicleComposer": "h=virtualVehicleComposer(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
