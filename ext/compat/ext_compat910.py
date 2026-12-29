# -*- coding: utf-8 -*-
"""گام ۹۱۰ — سازگاری Model-Based Calibration Toolbox
(لاین ۱): نقص‌های D1 تا D8 گام ۹۰۷ (fuzz907-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz907؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۰۷ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۰۷ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از ماندهٔ
چهارده‌نامی گام ۹۰۷: Augment و AddFilter و
AddVariable و CopyData و AddDesign و CreateData و
CreateTestplan و ValidationRMSE؛ غیبت هر چهارده نام
مانده پیش از ساخت در برابر mr.BUILTINS با جمع کل
۶۸۳۶ راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است و شش نام Generate
و Correlation و GetAllTerms و Add و updateBreakpoints
و updateConstraints از ماندهٔ گام ۹۰۷ صادقانه غایب
ماندند و ساخته نشدند. قرارداد کلی هر نام از مستندات
رسمی Model-Based Calibration Toolbox در fuzz907-fa.md
ثبت است؛ معنای دقیق هر نام تازه از نام مستندش خوانده
می‌شود و بیش از آن ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۰۷.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ جدولی برازش یا کالیبراسیونی بهینه
نمی‌شود، هیچ مدلی ارزیابی نمی‌شود، هیچ قید یا طرحی
ساخته نمی‌شود و هیچ پروژه یا اجراکننده یا مرورگر
CAGE باز نمی‌شود و HasCalibrationAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۰۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه جدول یا مدل مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: fitlookupn و calibratepmsm میدان
HasFittedLookupTable و HasOptimalPmsmTables صفرِ
صادقانه و شمار واقعیِ ورودی NumFittedLookupTables و
NumOptimalPmsmTables و نشاندن سازگاری را دارند؛
جدولی برازش یا بهینه نمی‌شود و Launched صفر ماند و
سنجاق ماند. D3 نیمه‌بسته: xregstatsmodel میدان
HasEvaluatedModel صفرِ صادقانه و شمار واقعیِ ورودی
NumEvaluatedModels و نشاندن سازگاری را دارد؛ مدلی
ارزیابی نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: AddConstraint و ConstrainedGenerate
میدان HasAddedConstraint و HasConstrainedDesign
صفرِ صادقانه و شمار واقعیِ ورودی NumAddedConstraints
و NumConstrainedDesigns و نشاندن سازگاری را دارند؛
قید یا طرحی ساخته نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: mbcproject و mbcrunner میدان
HasCalibrationProject و HasCageRunner صفرِ صادقانه
و شمار واقعیِ ورودی NumCalibrationProjects و
NumCageRunners و نشاندن سازگاری را دارند؛ پروژه یا
اجراکننده‌ای ساخته نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D6 نیمه‌بسته: cage میدان HasCageBrowser صفرِ
صادقانه و شمار واقعیِ ورودی NumCageBrowsers و
نشاندن سازگاری را دارد؛ مرورگر CAGE باز نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ آرگومان داده
و مدل و فایل مستند را نمی‌گیرند و Launched صفر ماند
و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ شش نام Generate
و Correlation و GetAllTerms و Add و updateBreakpoints
و updateConstraints صادقانه غایب ماندند و هیچ
کالیبراسیونی شبیه‌سازی نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ طرحی افزوده نمی‌شود و فیلتری افزوده
نمی‌شود و متغیری افزوده نمی‌شود و داده‌ای رونوشت
نمی‌شود و طرحی افزوده نمی‌شود و داده‌ای ساخته
نمی‌شود و برنامهٔ آزمونی ساخته نمی‌شود و RMSE
اعتبارسنجی حساب نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatCalibration و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasCalibrationAccess و HasFittedLookupTable و
NumFittedLookupTables و HasOptimalPmsmTables و
NumOptimalPmsmTables و HasEvaluatedModel و
NumEvaluatedModels و HasCalibrationProject و
NumCalibrationProjects و HasCageRunner و
NumCageRunners و HasCageBrowser و NumCageBrowsers و
HasAddedConstraint و NumAddedConstraints و
HasConstrainedDesign و NumConstrainedDesigns و
TargetNameLength و NumAugmentedDesigns و
HasAugmentedDesign و DesignsAugmented و
NumAddedFilters و HasAddedFilter و FiltersAdded و
NumAddedVariables و HasAddedVariable و
VariablesAdded و NumCopiedData و HasCopiedData و
DataCopied و NumAddedDesigns و HasAddedDesign و
DesignsAdded و NumCreatedData و HasCreatedData و
DataCreated و NumCreatedTestplans و
HasCreatedTestplan و TestplansCreated و
NumValidationRmseValues و HasValidationRmse و
ValidationRmseComputed و TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Model-Based Calibration Toolbox"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Model-Based Calibration engine "
                 "is available; no lookup table was "
                 "fitted, no PMSM calibration was "
                 "optimized, no model was evaluated, "
                 "no constraint or design was "
                 "created, and no project, runner, "
                 "or CAGE browser was opened")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[float(x)]])

    def struct(d):
        return StructArray(list(d), [[d]])

    def augment(obj, extra):
        d = obj.data[0][0]
        for k, v in extra.items():
            d[k] = v
            if k not in obj.fields:
                obj.fields.append(k)
        return obj

    def text(name, v, what="متن"):
        t = text_of(v)
        if t is None or not t:
            err(name, f"{what} متن لازم است")
        return t

    def scalar(name, v, what):
        try:
            arr = np.asarray(v, dtype=float)
        except (TypeError, ValueError):
            err(name, f"{what} اسکالر متناهی لازم است")
        if arr.size != 1 or not np.isfinite(arr).all():
            err(name, f"{what} اسکالر متناهی لازم است")
        return float(arr.ravel()[0])

    def posint(name, v, what, lo):
        x = scalar(name, v, what)
        if x != int(x) or x < lo:
            err(name, f"{what} عدد صحیح دست‌کم {lo} "
                      "لازم است")
        return int(x)

    def csum(s):
        return sum(ord(c) for c in s)

    def store(dim1, dim2, setting):
        entry = REGISTRY.setdefault((dim1, dim2), {})
        entry[setting] = 1
        return len(entry)

    # ---------- overrides (D1-D8) ----------
    KIND = {
        "fitlookupn": "fitlookupn",
        "calibratepmsm": "calibratepmsm",
        "xregstatsmodel": "xregstatsmodel",
        "mbcproject": "mbcproject",
        "mbcrunner": "mbcrunner",
        "cage": "cage",
        "AddConstraint": "AddConstraint",
        "ConstrainedGenerate": "ConstrainedGenerate",
    }
    MODE = {
        "fitlookupn": "Fit",
        "calibratepmsm": "Calibrate",
        "xregstatsmodel": "Evaluate",
        "mbcproject": "Project",
        "mbcrunner": "Runner",
        "cage": "Browser",
        "AddConstraint": "Constraint",
        "ConstrainedGenerate": "Generate",
    }
    ENGINE = {nm: "ModelBasedCalibration"
              for nm in KIND}
    SPECIFIC = {
        "fitlookupn": ("HasFittedLookupTable",
                   "NumFittedLookupTables"),
        "calibratepmsm": ("HasOptimalPmsmTables",
                   "NumOptimalPmsmTables"),
        "xregstatsmodel": ("HasEvaluatedModel",
                   "NumEvaluatedModels"),
        "mbcproject": ("HasCalibrationProject",
                   "NumCalibrationProjects"),
        "mbcrunner": ("HasCageRunner",
                   "NumCageRunners"),
        "cage": ("HasCageBrowser",
                   "NumCageBrowsers"),
        "AddConstraint": ("HasAddedConstraint",
                   "NumAddedConstraints"),
        "ConstrainedGenerate": (
            "HasConstrainedDesign",
            "NumConstrainedDesigns"),
    }

    def _override(name):
        def fn(it, a):
            obj = ORIG[name](it, a)
            d = obj.data[0][0]
            dim1 = float(np.asarray(
                d["Dim1"], dtype=float).ravel()[0])
            dim2 = float(np.asarray(
                d["Dim2"], dtype=float).ravel()[0])
            base = float(np.asarray(
                d["NumModels"], dtype=float).ravel()[0])
            n_compat = store(dim1, dim2,
                             "model:" + name)
            has_f, num_f = SPECIFIC[name]
            extra = {
                "Message": NO_ENGINE,
                "Kind": KIND[name],
                "Mode": MODE[name],
                "Engine": ENGINE[name],
                "HasCompatCalibration": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasCalibrationAccess": sc(0),
                has_f: sc(0),
                num_f: sc(dim1)}
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "ModelBasedCalibration",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatCalibration": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasCalibrationAccess": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def _prop(name, code, num_f, has_f, done_f):
        def fn(it, a):
            if len(a) != 2:
                err(name, f"targetName و {num_f} لازم است")
            target = text(name, a[0], "targetName")
            count = posint(name, a[1], num_f, 0)
            return _new(
                name, code, name, len(target), count,
                len(a), len(a), [target], 0,
                {"TargetNameLength": sc(len(target)),
                 num_f: sc(count),
                 has_f: sc(0),
                 done_f: sc(0)})
        return fn

    Augment = _prop(
        "Augment", 9,
        "NumAugmentedDesigns", "HasAugmentedDesign",
        "DesignsAugmented")
    AddFilter = _prop(
        "AddFilter", 10,
        "NumAddedFilters", "HasAddedFilter",
        "FiltersAdded")
    AddVariable = _prop(
        "AddVariable", 11,
        "NumAddedVariables", "HasAddedVariable",
        "VariablesAdded")
    CopyData = _prop(
        "CopyData", 12,
        "NumCopiedData", "HasCopiedData",
        "DataCopied")
    AddDesign = _prop(
        "AddDesign", 13,
        "NumAddedDesigns", "HasAddedDesign",
        "DesignsAdded")
    CreateData = _prop(
        "CreateData", 14,
        "NumCreatedData", "HasCreatedData",
        "DataCreated")
    CreateTestplan = _prop(
        "CreateTestplan", 15,
        "NumCreatedTestplans", "HasCreatedTestplan",
        "TestplansCreated")
    ValidationRMSE = _prop(
        "ValidationRMSE", 16,
        "NumValidationRmseValues",
        "HasValidationRmse",
        "ValidationRmseComputed")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "Augment": (
            Augment,
            "Augment\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ طرحی افزوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=Augment('tgt910a',2);"
            " s=h.NumAugmentedDesigns;", (2, 1)),
        "AddFilter": (
            AddFilter,
            "AddFilter\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فیلتری افزوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=AddFilter('tgt910bb',2);"
            " s=h.NumAddedFilters;", (2, 1)),
        "AddVariable": (
            AddVariable,
            "AddVariable\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ متغیری افزوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=AddVariable('tgt910ccc',2);"
            " s=h.NumAddedVariables;", (2, 1)),
        "CopyData": (
            CopyData,
            "CopyData\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ داده‌ای رونوشت نمی‌شود و Connected صفر است.\n"
            "مثال: h=CopyData('tgt910dddd',2);"
            " s=h.NumCopiedData;", (2, 1)),
        "AddDesign": (
            AddDesign,
            "AddDesign\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ طرحی افزوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=AddDesign('tgt910eeeee',2);"
            " s=h.NumAddedDesigns;", (2, 1)),
        "CreateData": (
            CreateData,
            "CreateData\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ داده‌ای ساخته نمی‌شود و Connected صفر است.\n"
            "مثال: h=CreateData('tgt910ffffff',2);"
            " s=h.NumCreatedData;", (2, 1)),
        "CreateTestplan": (
            CreateTestplan,
            "CreateTestplan\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ برنامهٔ آزمونی ساخته نمی‌شود و Connected صفر است.\n"
            "مثال: h=CreateTestplan('tgt910ggggggg',2);"
            " s=h.NumCreatedTestplans;", (2, 1)),
        "ValidationRMSE": (
            ValidationRMSE,
            "ValidationRMSE\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ RMSE اعتبارسنجی حساب نمی‌شود و Connected صفر است.\n"
            "مثال: h=ValidationRMSE('tgt910hhhhhhhh',2);"
            " s=h.NumValidationRmseValues;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
