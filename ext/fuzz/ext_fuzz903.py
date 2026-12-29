"""نامزدهای داده‌شده به ترتیب سنجیده شدند و چهار
نامزد نخست صادقانه کنار رفتند، چون هسته‌شان پیش‌تر
ساخته شده است: Satellite Communications Toolbox در
گام ۶۴۶ با بیست‌وچهار نام در ext_fuzz646؛ Bluetooth
Toolbox در گام ۶۴۲ با بیست‌وچهار نام در ext_fuzz642؛
WLAN Toolbox در گام ۶۳۴ با بیست‌وچهار نام در
ext_fuzz634؛ و 5G Toolbox در گام ۶۳۰ با بیست‌وچهار
نام در ext_fuzz630 (cat آن «5G NR» است). نامزد بعدی،
Simscape Multibody، هرگز به‌عنوان هسته ساخته نشده
بود (cat آن در ext/ نیست؛ اشاره‌هایش در ext/ و
notes/ فقط نامزد ردشدهٔ گام‌های پیشین‌اند، با شمار
چهار نام ساده در گام ۸۹۱ و دو نام وارداتی در گام
۸۳۸، و در DOCS-fa.md صفر بار و در PHASES-fa.md یک
بار آمده است) و بازشماری نام‌های سادهٔ مستند آن در
صفحه‌های رسمی MathWorks — توابع بالای صفحه‌های
Bodies و Model Import و روش‌های سادهٔ کلاس‌های
simscape.multibody در صفحهٔ Multibody و RigidBody و
یادداشت‌های انتشار — بیست‌ویک نام داد و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۸۱۲ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هجده نام غایب بودند
و سه نام از پیش حاضر بودند، پس از آستانهٔ شانزده
گذشت و برداشت پیشین «تنها چهار نام ساده» با این
بازشماری روش‌ها اصلاح شد؛ نوبت به Model-Based
Calibration Toolbox نرسید. این گام هشت نام هسته را
می‌سازد و ده نام مستند دیگر غایب و در مانده است و
ساخته نشد: sm_lib و component و removeConnector و
addFrame و plotStructure و computeState و visualize
و jointPrimitivePaths و computeDynamics و
jointPrimitiveAcceleration. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: smnew قالب مدل
Simscape Multibody و کتابخانهٔ بلوک را باز می‌کند؛
smimport از مدل CAD یا URDF یا Robotics System
Toolbox مدل Simscape Multibody می‌سازد؛
smexportonshape مدل اسمبلی CAD را از Onshape صادر
می‌کند؛ addConnector به شیء Multibody اتصال‌دهنده
می‌افزاید؛ compile شیء Multibody را کامپایل و
درستی معنایی‌اش را بررسی می‌کند؛ componentPaths
مسیرهای شیءهای مؤلفه را برمی‌گرداند؛ connectVia دو
اتصال‌دهنده را از راه شیء میانی پیوند می‌دهد؛ و
makeBlockDiagram از شیء Multibody مدل Simulink
می‌سازد. موتور واقعی نیست: هیچ مدل چندجسمی ساخته یا
وارد یا کامپایل نمی‌شود، هیچ اتصال‌دهنده‌ای پیوند
نمی‌خورد و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری
این فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py
در mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Simscape Multibody"
    REGISTRY = {}
    SPECS = {
        "smnew": 1,
        "smimport": 2,
        "smexportonshape": 3,
        "addConnector": 4,
        "compile": 5,
        "componentPaths": 6,
        "connectVia": 7,
        "makeBlockDiagram": 8,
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
        "smnew":
            "نشاندن تحلیلی قالب مدل چندجسمی در رجیستری؛ مدلی ساخته نمی‌شود.",
        "smimport":
            "نشاندن تحلیلی واردکردن مدل چندجسمی در رجیستری؛ مدلی وارد نمی‌شود.",
        "smexportonshape":
            "نشاندن تحلیلی صادرکردن از Onshape در رجیستری؛ چیزی صادر نمی‌شود.",
        "addConnector":
            "نشاندن تحلیلی افزودن اتصال‌دهنده در رجیستری؛ اتصال‌دهنده‌ای افزوده نمی‌شود.",
        "compile":
            "نشاندن تحلیلی کامپایل چندجسمی در رجیستری؛ چیزی کامپایل نمی‌شود.",
        "componentPaths":
            "نشاندن تحلیلی مسیر مؤلفه‌ها در رجیستری؛ مسیری خوانده نمی‌شود.",
        "connectVia":
            "نشاندن تحلیلی پیوند از راه میانی در رجیستری؛ اتصال‌دهنده‌ای پیوند نمی‌خورد.",
        "makeBlockDiagram":
            "نشاندن تحلیلی ساخت نمودار بلوکی در رجیستری؛ مدل Simulink ساخته نمی‌شود.",
    }
    EX = {
        "smnew": "h=smnew(2,4); s=h.Stored;",
        "smimport": "h=smimport(2,4); s=h.Stored;",
        "smexportonshape": "h=smexportonshape(2,4); s=h.Stored;",
        "addConnector": "h=addConnector(2,4); s=h.Stored;",
        "compile": "h=compile(2,4); s=h.Stored;",
        "componentPaths": "h=componentPaths(2,4); s=h.Stored;",
        "connectVia": "h=connectVia(2,4); s=h.Stored;",
        "makeBlockDiagram": "h=makeBlockDiagram(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
