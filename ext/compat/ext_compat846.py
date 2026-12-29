# -*- coding: utf-8 -*-
"""گام ۸۴۶ — سازگاری Simulink Fault Analyzer (لاین ۱):
نقص‌های D1 تا D8 گام ۸۴۲ (fuzz842-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz842؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۴۲ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۴۲ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks، هشت‌تای نخست از
چهارده نام ماندهٔ گام ۸۴۲: ChangeInformation و
CellReference و DocumentFlag و FailureModelParameters
و addBehavior و deleteBehavior و getAssociatedModel و
getBehavior؛ غیبت هر چهارده نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۵۸۰ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است. شش نام مستند دیگر در ماندهٔ برچسب‌خورده ماندند و
ساخته نشدند: getFaultInfoFile و getFaultModel و
getSymbols و getTriggeredFaults و openBehavior و
activate.
منابع رسمی (از کاتالوگ گام ۸۴۲، خوانده‌شده
۲۰۲۶-۱۲-۲۸): نمایهٔ توابع Simulink Fault Analyzer
(مدل‌سازی خطا و شبیه‌سازی خطا و تحلیل ایمنی) در
https://in.mathworks.com/help/fault-analyzer/referencelist.html?type=function&category=get-started-with-fault-analyzer&s_tid=CRUX_topnav
و فهرست توابع افزودنی (کلاس‌های Fault و Conditional و
Symbol و CutSet و ChangeInformation و CellReference و
DocumentFlag و Spreadsheet و SpreadsheetCell و
SpreadsheetRow و FailureModel و FailureModelParameters
و توابع شیء) در
https://www.mathworks.com/add-ons/FA/
و صفحهٔ Fault (ساخت یا تغییر خطا در مدل و توابع شیء
addBehavior و deleteBehavior و getAssociatedModel و
getBehavior و getFaultInfoFile و getFaultModel و
openBehavior و activate) در
https://nl.mathworks.com/help/simscape/ref/simulink.fault.fault.html
overrideها ۸ تاست: هر ۸ نام گام ۸۴۲.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ خطایی به مدلی افزوده نمی‌شود، هیچ تزریق
خطا یا شبیه‌سازی‌ای انجام نمی‌شود، هیچ درخت خطا یا
صفحهٔ تحلیل ایمنی واقعی ساخته نمی‌شود و هیچ رفتاری
افزوده یا حذف یا بازگردانده نمی‌شود.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (CellProduct و
ExpectedFailures و شمارهای طول نام و رکورد از خود
داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۴۲ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء خطا یا شرط یا صفحهٔ مستند و Launched صفر ماند
و سنجاق ماند.
D2 نیمه‌بسته: Fault میدان HasFaultInModel صفرِ
صادقانه و شمار واقعیِ ورودی NumElements و نشاندن در
رجیستری سازگاری را دارد؛ خطایی به عنصر مدلی افزوده
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: Conditional و Symbol میدان‌های
HasConditional و HasSymbol صفرِ صادقانه و شمار
واقعیِ ورودی NumConditions و NumSymbols و نشاندن
سازگاری را دارند؛ شرط ماشه یا نمادی تعریف نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: CutSet و FailureModel میدان‌های
HasCutSet و HasFailureModel صفرِ صادقانه و شمار
واقعیِ ورودی NumCutSets و NumFailureModes و نشاندن
سازگاری را دارند؛ درخت خطایی تحلیل نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: سه نام Spreadsheet* میدان
HasSafetySpreadsheet صفرِ صادقانه و شمار واقعیِ
ورودی NumSheets و NumCells و NumRows و نشاندن
سازگاری را دارند؛ صفحهٔ تحلیل ایمنی FMEA یا FHA
ساخته نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: هر ۸ نام میدان HasFaultInjection صفرِ
صادقانه و نشاندن سازگاری را دارند؛ هیچ تزریق خطا یا
شبیه‌سازی خطایی روی مدلی اجرا نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ کلاس‌های
مستند مسیر عنصر مدل و نام و ویژگی نمی‌گیرند و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ شش نام مستند دیگر
(getFaultInfoFile و getFaultModel و getSymbols و
getTriggeredFaults و openBehavior و activate) در
ماندهٔ برچسب‌خورده ماندند و ساخته نشدند و هیچ
شبیه‌سازی واقعی‌ای انجام نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (ChangeInformation فقط نام تغییر و شمار
تغییر می‌گیرد و رکورد تغییری ساخته نمی‌شود و مدلی
تغییر نمی‌کند؛ CellReference فقط ردیف و ستون می‌گیرد
و CellProduct حاصل‌ضرب آن‌هاست و سلولی ارجاع
نمی‌شود؛ DocumentFlag فقط نام پرچم و شمار پرچم
می‌گیرد و سندی پرچم نمی‌خورد؛ FailureModelParameters
فقط شمار پارامتر و نرخ خرابی می‌گیرد و
ExpectedFailures حاصل‌ضرب آن‌هاست و مدل خرابی‌ای
ساخته نمی‌شود؛ addBehavior فقط نام خطا و شمار رفتار
می‌گیرد و رفتاری افزوده نمی‌شود؛ deleteBehavior فقط
نام خطا و شمار رفتار می‌گیرد و رفتاری حذف نمی‌شود؛
getAssociatedModel فقط نام خطا و شمار مدل می‌گیرد و
مدلی بازگردانده نمی‌شود؛ getBehavior فقط نام خطا و
شمار رفتار می‌گیرد و رفتاری بازگردانده نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای ورودی،
و میدان‌های شبیه‌سازی Message و Kind و Mode و Engine
و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasFaultInjection و HasFaultInModel و NumElements و
HasConditional و NumConditions و HasSymbol و
NumSymbols و HasCutSet و NumCutSets و HasFailureModel
و NumFailureModes و HasSafetySpreadsheet و NumSheets
و NumCells و NumRows و ChangeNameLength و NumChanges
و HasChangeRecord و ModelChanged و Row و Column و
CellProduct و HasCell و FlagNameLength و NumFlags و
HasDocument و FlagSet و NumParameters و FailureRate و
ExpectedFailures و FaultNameLength و NumBehaviors و
BehaviorAdded و HasBehavior و BehaviorDeleted و
NumModels نام‌های تازه و HasAssociatedModel و
ModelReturned و BehaviorReturned و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Simulink Fault Analyzer"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Simulink Fault Analyzer engine is "
                 "available; no fault was added to a "
                 "model, no fault injection or "
                 "simulation ran and no fault tree or "
                 "safety spreadsheet was built")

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
        "Fault": "Fault",
        "Conditional": "Conditional",
        "Symbol": "Symbol",
        "CutSet": "CutSet",
        "Spreadsheet": "Spreadsheet",
        "SpreadsheetCell": "SpreadsheetCell",
        "SpreadsheetRow": "SpreadsheetRow",
        "FailureModel": "FailureModel",
    }
    MODE = {
        "Fault": "Create",
        "Conditional": "Create",
        "Symbol": "Define",
        "CutSet": "Analyze",
        "Spreadsheet": "Create",
        "SpreadsheetCell": "Create",
        "SpreadsheetRow": "Create",
        "FailureModel": "Create",
    }
    ENGINE = {nm: "FaultAnalyzer" for nm in KIND}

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
            extra = {
                "Message": NO_ENGINE,
                "Kind": KIND[name],
                "Mode": MODE[name],
                "Engine": ENGINE[name],
                "HasCompatModel": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasFaultInjection": sc(0)}
            if name == "Fault":
                extra["HasFaultInModel"] = sc(0)
                extra["NumElements"] = sc(dim1)
            elif name == "Conditional":
                extra["HasConditional"] = sc(0)
                extra["NumConditions"] = sc(dim1)
            elif name == "Symbol":
                extra["HasSymbol"] = sc(0)
                extra["NumSymbols"] = sc(dim1)
            elif name == "CutSet":
                extra["HasCutSet"] = sc(0)
                extra["NumCutSets"] = sc(dim1)
            elif name == "Spreadsheet":
                extra["HasSafetySpreadsheet"] = sc(0)
                extra["NumSheets"] = sc(dim1)
            elif name == "SpreadsheetCell":
                extra["HasSafetySpreadsheet"] = sc(0)
                extra["NumCells"] = sc(dim1)
            elif name == "SpreadsheetRow":
                extra["HasSafetySpreadsheet"] = sc(0)
                extra["NumRows"] = sc(dim1)
            else:
                extra["HasFailureModel"] = sc(0)
                extra["NumFailureModes"] = sc(dim1)
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "FaultAnalyzer",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatModel": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasFaultInjection": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def ChangeInformation(it, a):
        name = "ChangeInformation"
        if len(a) != 2:
            err(name, "changeName و NumChanges لازم است")
        chg = text(name, a[0], "changeName")
        count = posint(name, a[1], "NumChanges", 0)
        return _new(
            name, 9, "ChangeInfo", len(chg), count,
            len(a), len(a), [chg], 0,
            {"ChangeNameLength": sc(len(chg)),
             "NumChanges": sc(count),
             "HasChangeRecord": sc(0),
             "ModelChanged": sc(0)})

    def CellReference(it, a):
        name = "CellReference"
        if len(a) != 2:
            err(name, "Row و Column لازم است")
        row = posint(name, a[0], "Row", 1)
        col = posint(name, a[1], "Column", 1)
        return _new(
            name, 10, "CellReference", row, col, 2,
            len(a), [], 0,
            {"Row": sc(row), "Column": sc(col),
             "CellProduct": sc(row * col),
             "HasCell": sc(0)})

    def DocumentFlag(it, a):
        name = "DocumentFlag"
        if len(a) != 2:
            err(name, "flagName و NumFlags لازم است")
        flag = text(name, a[0], "flagName")
        count = posint(name, a[1], "NumFlags", 0)
        return _new(
            name, 11, "DocumentFlag", len(flag), count,
            len(a), len(a), [flag], 0,
            {"FlagNameLength": sc(len(flag)),
             "NumFlags": sc(count),
             "HasDocument": sc(0),
             "FlagSet": sc(0)})

    def FailureModelParameters(it, a):
        name = "FailureModelParameters"
        if len(a) != 2:
            err(name, "NumParameters و FailureRate "
                      "لازم است")
        count = posint(name, a[0], "NumParameters", 0)
        rate = scalar(name, a[1], "FailureRate")
        if rate <= 0 or rate > 1:
            err(name, "FailureRate میان صفر و یک "
                      "لازم است")
        return _new(
            name, 12, "FailureParams", count, rate, 2,
            len(a), [], 0,
            {"NumParameters": sc(count),
             "FailureRate": sc(rate),
             "ExpectedFailures": sc(count * rate),
             "HasFailureModel": sc(0)})

    def addBehavior(it, a):
        name = "addBehavior"
        if len(a) != 2:
            err(name, "faultName و NumBehaviors "
                      "لازم است")
        fault = text(name, a[0], "faultName")
        count = posint(name, a[1], "NumBehaviors", 0)
        return _new(
            name, 13, "AddBehavior", len(fault), count,
            len(a), len(a), [fault], 0,
            {"FaultNameLength": sc(len(fault)),
             "NumBehaviors": sc(count),
             "BehaviorAdded": sc(0),
             "HasBehavior": sc(0)})

    def deleteBehavior(it, a):
        name = "deleteBehavior"
        if len(a) != 2:
            err(name, "faultName و NumBehaviors "
                      "لازم است")
        fault = text(name, a[0], "faultName")
        count = posint(name, a[1], "NumBehaviors", 0)
        return _new(
            name, 14, "DeleteBehavior", len(fault),
            count, len(a), len(a), [fault], 0,
            {"FaultNameLength": sc(len(fault)),
             "NumBehaviors": sc(count),
             "BehaviorDeleted": sc(0),
             "HasBehavior": sc(0)})

    def getAssociatedModel(it, a):
        name = "getAssociatedModel"
        if len(a) != 2:
            err(name, "faultName و NumModels لازم است")
        fault = text(name, a[0], "faultName")
        count = posint(name, a[1], "NumModels", 0)
        return _new(
            name, 15, "AssociatedModel", len(fault),
            count, len(a), len(a), [fault], 0,
            {"FaultNameLength": sc(len(fault)),
             "NumModels": sc(count),
             "HasAssociatedModel": sc(0),
             "ModelReturned": sc(0)})

    def getBehavior(it, a):
        name = "getBehavior"
        if len(a) != 2:
            err(name, "faultName و NumBehaviors "
                      "لازم است")
        fault = text(name, a[0], "faultName")
        count = posint(name, a[1], "NumBehaviors", 0)
        return _new(
            name, 16, "GetBehavior", len(fault), count,
            len(a), len(a), [fault], 0,
            {"FaultNameLength": sc(len(fault)),
             "NumBehaviors": sc(count),
             "HasBehavior": sc(0),
             "BehaviorReturned": sc(0)})

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "ChangeInformation": (
            ChangeInformation,
            "ChangeInformation\nنشاندن تحلیلی نام تغییر "
            "در رجیستری سازگاری؛ رکوردی ساخته و مدلی "
            "تغییر نمی‌کند و Launched صفر است.\n"
            "مثال: h=ChangeInformation('chgA',3);"
            " s=h.ChangeNameLength;", (2, 1)),
        "CellReference": (
            CellReference,
            "CellReference\nحساب تحلیلی حاصل‌ضرب ردیف و "
            "ستون در رجیستری سازگاری؛ سلولی ارجاع "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=CellReference(3,4);"
            " s=h.CellProduct;", (2, 1)),
        "DocumentFlag": (
            DocumentFlag,
            "DocumentFlag\nنشاندن تحلیلی نام پرچم سند "
            "در رجیستری سازگاری؛ سندی پرچم نمی‌خورد و "
            "Connected صفر است.\n"
            "مثال: h=DocumentFlag('flagA',2);"
            " s=h.NumFlags;", (2, 1)),
        "FailureModelParameters": (
            FailureModelParameters,
            "FailureModelParameters\nحساب تحلیلی خرابی "
            "مورد انتظار از شمار پارامتر و نرخ خرابی در "
            "رجیستری سازگاری؛ مدل خرابی‌ای ساخته "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=FailureModelParameters(200,0.05);"
            " s=h.ExpectedFailures;", (2, 1)),
        "addBehavior": (
            addBehavior,
            "addBehavior\nنشاندن تحلیلی نام خطا در "
            "رجیستری سازگاری؛ رفتاری افزوده نمی‌شود و "
            "Launched صفر است.\n"
            "مثال: h=addBehavior('faultA',2);"
            " s=h.NumBehaviors;", (2, 1)),
        "deleteBehavior": (
            deleteBehavior,
            "deleteBehavior\nنشاندن تحلیلی نام خطا در "
            "رجیستری سازگاری؛ رفتاری حذف نمی‌شود و "
            "Launched صفر است.\n"
            "مثال: h=deleteBehavior('faultA',2);"
            " s=h.NumBehaviors;", (2, 1)),
        "getAssociatedModel": (
            getAssociatedModel,
            "getAssociatedModel\nنشاندن تحلیلی نام خطا "
            "در رجیستری سازگاری؛ مدلی بازگردانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=getAssociatedModel('faultA',1);"
            " s=h.NumModels;", (2, 1)),
        "getBehavior": (
            getBehavior,
            "getBehavior\nنشاندن تحلیلی نام خطا در "
            "رجیستری سازگاری؛ رفتاری بازگردانده "
            "نمی‌شود و Connected صفر است.\n"
            "مثال: h=getBehavior('faultA',2);"
            " s=h.NumBehaviors;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
