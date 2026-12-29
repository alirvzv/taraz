# -*- coding: utf-8 -*-
"""گام ۹۱۸ — سازگاری Spreadsheet Link (لاین ۱):
نقص‌های D1 تا D8 گام ۹۱۵ (fuzz915-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz915؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۱۵ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۱۵ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks: پنج نام ماندهٔ
گام ۹۱۵ (MLAppendMatrix و MLOpen و MLClose و
MLDeleteMatrix و MLShowMatlabErrors) به‌علاوهٔ سه نام
مستند رسمی دیگر Spreadsheet Link از فهرست
Customization (MLAutoStart و MLStartDir و
MLUseFullDesktop)؛ غیبت هر هشت نام پیش از ساخت در
برابر mr.BUILTINS با جمع کل ۶۸۶۸ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است. نام‌های مستند دیگر MLProgramId و
MLMissingDataAsNaN و MLUseCellArray و matlabinit و
matlabfcn صادقانه غایب ماندند و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(فهرست Customization و صفحهٔ MLAppendMatrix و
MLAutoStart؛ نشانی‌ها در notes/compat/compat918-fa.md):
MLAppendMatrix دادهٔ کاربرگ Excel را به ماتریس MATLAB
می‌افزاید یا آن را می‌سازد؛ MLOpen اتصال به MATLAB را
برقرار یا راستی‌آزمایی می‌کند؛ MLClose اتصال را
می‌بندد؛ MLDeleteMatrix ماتریس MATLAB را حذف می‌کند؛
MLShowMatlabErrors نمایش خطای کامل MATLAB را تنظیم
می‌کند؛ MLAutoStart آغاز خودکار MATLAB را تنظیم
می‌کند؛ MLStartDir پوشهٔ کاری MATLAB پس از آغاز را
مشخص می‌کند؛ MLUseFullDesktop استفاده از دسکتاپ کامل
MATLAB یا پنجرهٔ فرمان را مشخص می‌کند. بیش از این
ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۱۵.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ اتصال Excel واقعی برقرار نمی‌شود، هیچ
داده یا متغیری خوانده یا نوشته نمی‌شود، هیچ رشتهٔ
فرمانی اجرا و هیچ شکلی در کاربرگ نشانده نمی‌شود و
HasExcelAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۱۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه داده یا متغیر مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: MLPutMatrix و MLPutVar میدان
HasWrittenMatrix و HasSentVariable صفرِ صادقانه و
شمار واقعیِ ورودی NumWrittenMatrices و
NumSentVariables و نشاندن سازگاری را دارند؛ ماتریس
یا متغیری در Excel نوشته نمی‌شود و Launched صفر ماند
و سنجاق ماند. D3 نیمه‌بسته:
MLGetMatrix میدان HasReadMatrix صفرِ صادقانه و شمار
واقعیِ ورودی NumReadMatrices و نشاندن سازگاری را
دارد؛ داده‌ای از کاربرگ خوانده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: MLGetVar میدان HasFetchedVariable
صفرِ صادقانه و شمار واقعیِ ورودی NumFetchedVariables
و نشاندن سازگاری را دارد؛ متغیری از Excel آورده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: MLPutRanges میدان HasWrittenRanges
صفرِ صادقانه و شمار واقعیِ ورودی NumWrittenRanges و
نشاندن سازگاری را دارد؛ محدوده‌ای در کاربرگ نوشته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: MLEvalString میدان
HasEvaluatedCommand صفرِ صادقانه و شمار واقعیِ ورودی
NumEvaluatedCommands و نشاندن سازگاری را دارد؛
رشتهٔ فرمانی اجرا نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D7 نیمه‌بسته: MLGetFigure و MatlabRequest میدان
HasPlacedFigure و HasRegisteredRequest صفرِ صادقانه
و شمار واقعیِ ورودی NumPlacedFigures و
NumRegisteredRequests و نشاندن سازگاری را دارند و هر
۸ نام میدان NumNameValuePairs صفرِ صادقانه دارند؛
شکلی در کاربرگ نشانده نمی‌شود و درخواست اجرایی به
Excel نمی‌رسد و آرگومان نام متغیر و محدوده و رشتهٔ
فرمان مستند گرفته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند (پنج ماندهٔ گام ۹۱۵ و
MLAutoStart و MLStartDir و MLUseFullDesktop) ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ پنج نام مستند
MLProgramId و MLMissingDataAsNaN و MLUseCellArray و
matlabinit و matlabfcn صادقانه غایب ماندند و هیچ
اتصال Excel واقعی برقرار نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ داده‌ای افزوده نمی‌شود و اتصالی گشوده یا
بسته نمی‌شود و ماتریسی حذف نمی‌شود و تنظیم نمایش
خطا یا آغاز خودکار یا پوشهٔ آغاز یا دسکتاپ کامل
اعمال نمی‌شود)، تفسیر Dim1 در هر هشت override
به‌صورت شمارهای ورودی، و میدان‌های شبیه‌سازی Message
و Kind و Mode و Engine و HasCompatSpreadsheetLink و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasExcelAccess و HasWrittenMatrix
و NumWrittenMatrices و HasSentVariable و
NumSentVariables و HasReadMatrix و NumReadMatrices و
HasFetchedVariable و NumFetchedVariables و
HasWrittenRanges و NumWrittenRanges و
HasEvaluatedCommand و NumEvaluatedCommands و
HasPlacedFigure و NumPlacedFigures و
HasRegisteredRequest و NumRegisteredRequests و
TargetNameLength و NumAppendedMatrices و
HasAppendedMatrix و MatricesAppended و
NumOpenedConnections و HasOpenedConnection و
ConnectionsOpened و NumClosedConnections و
HasClosedConnection و ConnectionsClosed و
NumDeletedMatrices و HasDeletedMatrix و
MatricesDeleted و NumErrorDisplaySettings و
HasErrorDisplaySetting و ErrorDisplaySettingsApplied
و NumAutoStartSettings و HasAutoStartSetting و
AutoStartSettingsApplied و NumStartDirSettings و
HasStartDirSetting و StartDirSettingsApplied و
NumFullDesktopSettings و HasFullDesktopSetting و
FullDesktopSettingsApplied و TotalParams نام‌های
تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Spreadsheet Link"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Spreadsheet Link engine "
                 "is available; no Excel connection "
                 "was made, no data or variable was "
                 "read or written, no command string "
                 "was evaluated, and no figure was "
                 "placed in a worksheet")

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
        "MLPutMatrix": "MLPutMatrix",
        "MLPutVar": "MLPutVar",
        "MLGetMatrix": "MLGetMatrix",
        "MLGetVar": "MLGetVar",
        "MLPutRanges": "MLPutRanges",
        "MLEvalString": "MLEvalString",
        "MLGetFigure": "MLGetFigure",
        "MatlabRequest": "MatlabRequest",
    }
    MODE = {
        "MLPutMatrix": "Put",
        "MLPutVar": "Put",
        "MLGetMatrix": "Get",
        "MLGetVar": "Get",
        "MLPutRanges": "Put",
        "MLEvalString": "Eval",
        "MLGetFigure": "Figure",
        "MatlabRequest": "Request",
    }
    ENGINE = {nm: "SpreadsheetLink" for nm in KIND}
    SPECIFIC = {
        "MLPutMatrix": (
            "HasWrittenMatrix",
            "NumWrittenMatrices"),
        "MLPutVar": (
            "HasSentVariable",
            "NumSentVariables"),
        "MLGetMatrix": (
            "HasReadMatrix",
            "NumReadMatrices"),
        "MLGetVar": (
            "HasFetchedVariable",
            "NumFetchedVariables"),
        "MLPutRanges": (
            "HasWrittenRanges",
            "NumWrittenRanges"),
        "MLEvalString": (
            "HasEvaluatedCommand",
            "NumEvaluatedCommands"),
        "MLGetFigure": (
            "HasPlacedFigure",
            "NumPlacedFigures"),
        "MatlabRequest": (
            "HasRegisteredRequest",
            "NumRegisteredRequests"),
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
                "HasCompatSpreadsheetLink": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasExcelAccess": sc(0),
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
            "Engine": "SpreadsheetLink",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatSpreadsheetLink": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasExcelAccess": sc(0),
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

    MLAppendMatrix = _prop(
        "MLAppendMatrix", 9,
        "NumAppendedMatrices",
        "HasAppendedMatrix", "MatricesAppended")
    MLOpen = _prop(
        "MLOpen", 10,
        "NumOpenedConnections",
        "HasOpenedConnection",
        "ConnectionsOpened")
    MLClose = _prop(
        "MLClose", 11,
        "NumClosedConnections",
        "HasClosedConnection",
        "ConnectionsClosed")
    MLDeleteMatrix = _prop(
        "MLDeleteMatrix", 12,
        "NumDeletedMatrices",
        "HasDeletedMatrix",
        "MatricesDeleted")
    MLShowMatlabErrors = _prop(
        "MLShowMatlabErrors", 13,
        "NumErrorDisplaySettings", "HasErrorDisplaySetting",
        "ErrorDisplaySettingsApplied")
    MLAutoStart = _prop(
        "MLAutoStart", 14,
        "NumAutoStartSettings", "HasAutoStartSetting",
        "AutoStartSettingsApplied")
    MLStartDir = _prop(
        "MLStartDir", 15,
        "NumStartDirSettings",
        "HasStartDirSetting",
        "StartDirSettingsApplied")
    MLUseFullDesktop = _prop(
        "MLUseFullDesktop", 16,
        "NumFullDesktopSettings", "HasFullDesktopSetting",
        "FullDesktopSettingsApplied")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "MLAppendMatrix": (
            MLAppendMatrix,
            "MLAppendMatrix\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ داده‌ای به ماتریس افزوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=MLAppendMatrix('tgt918a',2);"
            " s=h.NumAppendedMatrices;", (2, 1)),
        "MLOpen": (
            MLOpen,
            "MLOpen\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اتصال Excel گشوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=MLOpen('tgt918bb',2);"
            " s=h.NumOpenedConnections;", (2, 1)),
        "MLClose": (
            MLClose,
            "MLClose\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اتصالی بسته نمی‌شود و Connected صفر است.\n"
            "مثال: h=MLClose('tgt918ccc',2);"
            " s=h.NumClosedConnections;", (2, 1)),
        "MLDeleteMatrix": (
            MLDeleteMatrix,
            "MLDeleteMatrix\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ماتریسی حذف نمی‌شود و Connected صفر است.\n"
            "مثال: h=MLDeleteMatrix('tgt918dddd',2);"
            " s=h.NumDeletedMatrices;", (2, 1)),
        "MLShowMatlabErrors": (
            MLShowMatlabErrors,
            "MLShowMatlabErrors\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تنظیم نمایش خطا اعمال نمی‌شود و Connected صفر است.\n"
            "مثال: h=MLShowMatlabErrors('tgt918eeeee',2);"
            " s=h.NumErrorDisplaySettings;", (2, 1)),
        "MLAutoStart": (
            MLAutoStart,
            "MLAutoStart\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تنظیم آغاز خودکار اعمال نمی‌شود و Connected صفر است.\n"
            "مثال: h=MLAutoStart('tgt918ffffff',2);"
            " s=h.NumAutoStartSettings;", (2, 1)),
        "MLStartDir": (
            MLStartDir,
            "MLStartDir\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پوشهٔ آغاز مشخص نمی‌شود و Connected صفر است.\n"
            "مثال: h=MLStartDir('tgt918ggggggg',2);"
            " s=h.NumStartDirSettings;", (2, 1)),
        "MLUseFullDesktop": (
            MLUseFullDesktop,
            "MLUseFullDesktop\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تنظیم دسکتاپ کامل اعمال نمی‌شود و Connected صفر است.\n"
            "مثال: h=MLUseFullDesktop('tgt918hhhhhhhh',2);"
            " s=h.NumFullDesktopSettings;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
