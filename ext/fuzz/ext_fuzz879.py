"""گام ۸۷۹ — هستهٔ Simulink Report Generator (لاین ۲).

نامزدهای فهرست ماندهٔ fuzz875 به ترتیب سنجیده شدند:
IEC Certification Kit و DO Qualification Kit و
Polyspace Bug Finder هر یک با نام دقیق در PHASES-fa.md
و DOCS-fa.md صفر بار آمده بودند، اما هیچ‌یک به آستانهٔ
هشت نام سادهٔ مستند غایب نرسید و صادقانه رد شد: IEC
Certification Kit کیت اسناد و احراز صلاحیت ابزار است
(قالب و گواهی و مجموعهٔ اعتبارسنجی) و مرجع تابع سادهٔ
رسمی ندارد، پس شمار نام سادهٔ مستندش صفر است؛ DO
Qualification Kit نیز مجموعهٔ اسناد و کیس تست و رویه
است و تابع سادهٔ مستند عمومی ندارد (توابع داخلی
hRptEval آن بی‌سندند)، پس شمارش صفر است؛ و Polyspace
Bug Finder چهار نام سادهٔ مستند در مرجع رسمی دارد
(polyspaceBugFinder و polyspaceArtifact و
polyspaceBugFinderServer و polyspace_report) که سه
نام نخست در هستهٔ Polyspace گام‌های ۷۸۶ و ۷۸۹ ساخته
شده‌اند و تنها polyspace_report غایب است، پس شمار
غایبش یک است. نامزد بعدی، Simulink Report Generator،
در هر دو سند صفر بار آمده و هرگز به‌عنوان هسته ساخته
نشده بود (MATLAB Report Generator گام ۷۸۲ محصولی
دیگر است) و به آستانه رسید، پس نامزد بعدی، Apple iOS
Sensors، لازم نشد و به پس از این گام موکول ماند. هیچ
نامی از Simulink Coder گام ۸۷۵ (switchTarget و
setDataDefault و setInport و setOutport و rsimgetrtp
و rsimsetrtpparam و getModelVariantControl و
setModelVariantControl و ماندهٔ آن) در این فایل ساخته
نمی‌شود. بازشماری رده‌های وب‌نما و گزارش وب‌نمای
جاسازی‌شدهٔ صفحهٔ رسمی MathWorks سیزده نام سادهٔ
مستند داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۷۰۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): دوازده نام غایب بودند و یک نام از پیش حاضر بود
(append). این گام هشت نام هسته را می‌سازد و چهار نام
مستند دیگر غایب و در مانده است و ساخته نشد:
getExportSimulinkSubSystems و
getExportStateflowDiagrams و createElementLink و
createElementTwoWayLink. قرارداد هر نام از مستندات
رسمی MathWorks خوانده شد: slwebview مدل‌های Simulink
را به وب‌نما صادر می‌کند؛ fillslwebview وب‌نما را
می‌سازد و در سند HTML می‌نشاند؛ fill حفره‌های گزارش
را پر می‌کند؛ getExportDiagrams نام مسیرها و دسته‌های
نمودارهای آمادهٔ صدور را می‌دهد؛ getExportModels
مسیرها و دسته‌های مدل‌های آمادهٔ صدور را می‌دهد؛
createDiagramLink پیوند گزارش وب‌نمای جاسازی‌شده را
می‌سازد؛ createDiagramTwoWayLink پیوند و لنگر دوسویه
در همان گزارش می‌سازد؛ و getReportObject شیء گزارش
گزارش وب‌نمای جاسازی‌شده را برمی‌گرداند. موتور واقعی
نیست: هیچ مدلی بار نمی‌شود، هیچ گزارش یا وب‌نمایی
تولید یا صادر نمی‌شود و Launched و Connected همیشه
صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و
رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType شمار
همان نوع برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با Simulated
یک. این مرز در D1 تا D8 fuzz879-fa.md ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛ mr.py
دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Simulink Report Generator"
    REGISTRY = {}
    SPECS = {
        "slwebview": 1,
        "fillslwebview": 2,
        "fill": 3,
        "getExportDiagrams": 4,
        "getExportModels": 5,
        "createDiagramLink": 6,
        "createDiagramTwoWayLink": 7,
        "getReportObject": 8,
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
        "slwebview":
            "نشاندن تحلیلی صدور وب‌نمای مدل در رجیستری؛ وب‌نمایی صادر نمی‌شود.",
        "fillslwebview":
            "نشاندن تحلیلی نشاندن وب‌نما در سند در رجیستری؛ سندی ساخته نمی‌شود.",
        "fill":
            "نشاندن تحلیلی پرکردن حفره‌های گزارش در رجیستری؛ گزارشی پر نمی‌شود.",
        "getExportDiagrams":
            "نشاندن تحلیلی نمودارهای آمادهٔ صدور در رجیستری؛ نموداری خوانده نمی‌شود.",
        "getExportModels":
            "نشاندن تحلیلی مدل‌های آمادهٔ صدور در رجیستری؛ مدلی خوانده نمی‌شود.",
        "createDiagramLink":
            "نشاندن تحلیلی پیوند نمودار در رجیستری؛ پیوندی ساخته نمی‌شود.",
        "createDiagramTwoWayLink":
            "نشاندن تحلیلی پیوند دوسویهٔ نمودار در رجیستری؛ پیوندی ساخته نمی‌شود.",
        "getReportObject":
            "نشاندن تحلیلی شیء گزارش در رجیستری؛ شیء گزارشی برگردانده نمی‌شود.",
    }
    EX = {
        "slwebview": "h=slwebview(2,4); s=h.Stored;",
        "fillslwebview": "h=fillslwebview(2,4); s=h.Stored;",
        "fill": "h=fill(2,4); s=h.Stored;",
        "getExportDiagrams": "h=getExportDiagrams(2,4); s=h.Stored;",
        "getExportModels": "h=getExportModels(2,4); s=h.Stored;",
        "createDiagramLink": "h=createDiagramLink(2,4); s=h.Stored;",
        "createDiagramTwoWayLink": "h=createDiagramTwoWayLink(2,4); s=h.Stored;",
        "getReportObject": "h=getReportObject(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
