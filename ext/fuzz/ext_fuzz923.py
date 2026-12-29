"""نامزدهای صف گام ۹۱۹ به ترتیب بازشمرده شدند و
کنار رفتند: Simulink Design Optimization با چهار نام
سادهٔ غایب؛ Motor Control Blockset با صفر نام سادهٔ
مستند؛ GPU Coder با هشت نام سادهٔ غایب که از آستانهٔ
هشت نمی‌گذرد و مانده‌ای نمی‌گذارد؛ Simulink Check با
یک نام غایب؛ Simulink Test با هفت نام غایب؛ و Vision
HDL Toolbox با چهار نام غایب. نامزدهای بعدی نیز
بازشمرده شدند: Wireless HDL Toolbox با دو نام سادهٔ
مستند غایب (whdlFramesToSamples و
whdlSamplesToFrames؛ بقیه بلوک) و MATLAB Coder با سه
نام سادهٔ مستند غایب (coder و codegen و
coderTypeEditor؛ بقیه coder.* نقطه‌دار). نامزد بعدی،
Simscape پایه، هرگز به‌عنوان هسته ساخته نشده بود
(Simscape Electrical و Battery و Multibody جدا ساخته
شده‌اند) و بازشماری نام‌های سادهٔ مستند آن در صفحه‌های
رسمی MathWorks — استقرار فایل، ابزارهای مدل‌سازی،
واحدهای فیزیکی و ثبت داده — بیست‌ویک نام داد و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۶۸۹۲ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هر بیست‌ویک نام غایب و
هیچ نام از پیش حاضری نبود، پس از آستانهٔ هشت گذشت.
این گام هشت نام هسته را می‌سازد و سیزده نام مستند دیگر
غایب و در مانده است و ساخته نشد: ssc_build و
ssc_mirror و ssc_protect و sl_postprocess و ssc_clean
و ssc_update و subsystem2ssc و ssc_new و
pm_adddimension و pm_addunit و pm_getdimensions و
pm_getunits و value. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: sscnew مدل Simscape تازه‌ای با
بلوک‌های لازم و پرکاربرد می‌سازد؛ sscnewfile فایل
Simscape تازه‌ای با کلیدواژه‌های لازم و پرکاربرد
می‌سازد؛ sscbuild از مجموعهٔ فایل‌های Simscape
کتابخانهٔ سفارشی می‌سازد؛ sscmirror آینهٔ محافظت‌شدهٔ
کتابخانهٔ فایل‌های Simscape می‌سازد؛ sscprotect از
فایل‌های منبع فایل محافظت‌شده تولید می‌کند؛ sscclean
همهٔ فایل‌های مشتق فرایند ساخت کتابخانه را پاک
می‌کند؛ sscexplore کاوشگر نتایج Simscape را برای
دادهٔ ثبت‌شده باز می‌کند؛ و sscprintzcs اطلاعات
گذر از صفر دادهٔ ثبت‌شده را چاپ می‌کند. موتور واقعی
نیست: هیچ مدلی یا فایلی ساخته نمی‌شود، هیچ کتابخانه‌ای
ساخته یا محافظت یا پاک نمی‌شود، هیچ کاوشگری باز
نمی‌شود و هیچ گذر از صفری چاپ نمی‌شود و Launched و
Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ
واقعی حالت و رجیستری درحافظه است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored یک
و NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با
glob خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Simscape"
    REGISTRY = {}
    SPECS = {
        "sscnew": 1,
        "sscnewfile": 2,
        "sscbuild": 3,
        "sscmirror": 4,
        "sscprotect": 5,
        "sscclean": 6,
        "sscexplore": 7,
        "sscprintzcs": 8,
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
        "sscnew":
            "نشاندن تحلیلی ساخت مدل Simscape در رجیستری؛ مدلی ساخته نمی‌شود.",
        "sscnewfile":
            "نشاندن تحلیلی ساخت فایل Simscape در رجیستری؛ فایلی ساخته نمی‌شود.",
        "sscbuild":
            "نشاندن تحلیلی ساخت کتابخانهٔ سفارشی در رجیستری؛ کتابخانه‌ای ساخته نمی‌شود.",
        "sscmirror":
            "نشاندن تحلیلی ساخت آینهٔ محافظت‌شده در رجیستری؛ آینه‌ای ساخته نمی‌شود.",
        "sscprotect":
            "نشاندن تحلیلی تولید فایل محافظت‌شده در رجیستری؛ فایلی محافظت نمی‌شود.",
        "sscclean":
            "نشاندن تحلیلی پاک‌سازی فایل‌های مشتق در رجیستری؛ فایلی پاک نمی‌شود.",
        "sscexplore":
            "نشاندن تحلیلی بازکردن کاوشگر نتایج در رجیستری؛ کاوشگری باز نمی‌شود.",
        "sscprintzcs":
            "نشاندن تحلیلی چاپ اطلاعات گذر از صفر در رجیستری؛ چیزی چاپ نمی‌شود.",
    }
    EX = {
        "sscnew": "h=sscnew(2,4); s=h.Stored;",
        "sscnewfile": "h=sscnewfile(2,4); s=h.Stored;",
        "sscbuild": "h=sscbuild(2,4); s=h.Stored;",
        "sscmirror": "h=sscmirror(2,4); s=h.Stored;",
        "sscprotect": "h=sscprotect(2,4); s=h.Stored;",
        "sscclean": "h=sscclean(2,4); s=h.Stored;",
        "sscexplore": "h=sscexplore(2,4); s=h.Stored;",
        "sscprintzcs": "h=sscprintzcs(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
