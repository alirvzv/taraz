# -*- coding: utf-8 -*-
"""گام ۸۹۸ — سازگاری AUTOSAR Blockset (لاین ۱):
نقص‌های D1 تا D8 گام ۸۹۵ (fuzz895-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz895؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۹۵ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۹۵ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از ماندهٔ
سی‌ویک‌نامی گام ۸۹۵: updateArchitecturalData و
getDataDefaults و getDataTransfer و getFunctionCaller
و mapFunctionCaller و overflowed و
addPackageableElement و getClassName؛ غیبت هر
سی‌ویک نام مانده پیش از ساخت در برابر mr.BUILTINS با
جمع کل ۶۷۸۸ راستی‌آزمایی شد و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است و
بیست‌وسه نام getClassNamespace و
getInternalDataPackaging و getParameter و mapDataStore
و mapDataTransfer و mapFunction و mapInport و
mapOutport و mapParameter و setInternalDataPackaging
و addBSWService و addComponent و addComposition و
addPort و createModel و getXmlOptions و validate و
destroy و exportDictionary و linkDictionary و
linkToModel و setPlatform و setXmlOptions از ماندهٔ
گام ۸۹۵ صادقانه غایب ماندند و ساخته نشدند. قرارداد
کلی هر نام از فهرست توابع رسمی AUTOSAR Blockset در
fuzz895-fa.md ثبت است؛ معنای دقیق هر نام تازه از نام
مستندش خوانده می‌شود و بیش از آن ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۸۹۵.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ فایل ARXML خوانده نمی‌شود، هیچ مدل
سیمولینکی مؤلفه یا ترکیب ساخته یا به‌روز نمی‌شود،
هیچ دیالوگ فرهنگ AUTOSAR باز یا بسته نمی‌شود و
HasArxmlAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۹۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل سیمولینکی مستند از ARXML و Launched صفر ماند
و سنجاق ماند.
D2 نیمه‌بسته: createComponentAsModel میدان
HasComponentModel صفرِ صادقانه و شمار واقعیِ ورودی
NumComponentModels و نشاندن سازگاری را دارد؛ نمایش
سیمولینکی مؤلفه ساخته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D3 نیمه‌بسته: createCompositionAsModel میدان
HasCompositionModel صفرِ صادقانه و شمار واقعیِ ورودی
NumCompositionModels و نشاندن سازگاری را دارد؛ نمایش
سیمولینکی ترکیب ساخته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D4 نیمه‌بسته: getComponentNames و importFromARXML
میدان HasComponentNames و HasArxmlImport صفرِ صادقانه
و شمار واقعیِ ورودی NumComponentNames و
NumArxmlImports و نشاندن سازگاری را دارند؛ فایل
ARXML خوانده نمی‌شود و Connected صفر ماند و سنجاق
ماند.
D5 نیمه‌بسته: updateAUTOSARProperties و updateModel
میدان HasUpdatedProperties و HasUpdatedModel صفرِ
صادقانه و شمار واقعیِ ورودی NumPropertyUpdates و
NumModelUpdates و نشاندن سازگاری را دارند؛ مدلی
به‌روز نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: autosar_ui_launch و autosar_ui_close
میدان HasDictionaryDialog و HasDictionaryDialogClose
صفرِ صادقانه و شمار واقعیِ ورودی NumDialogLaunches و
NumDialogCloses و نشاندن سازگاری را دارند؛ دیالوگ
فرهنگ AUTOSAR باز یا بسته نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ فایل ARXML و
نام مدل مستند را نمی‌گیرند و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ بیست‌وسه نام
getClassNamespace و getInternalDataPackaging و
getParameter و mapDataStore و mapDataTransfer و
mapFunction و mapInport و mapOutport و mapParameter و
setInternalDataPackaging و addBSWService و
addComponent و addComposition و addPort و createModel
و getXmlOptions و validate و destroy و
exportDictionary و linkDictionary و linkToModel و
setPlatform و setXmlOptions صادقانه غایب ماندند و هیچ
ARXML یا مدلی شبیه‌سازی نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ دادهٔ معماری به‌روز نمی‌شود و پیش‌فرض یا
انتقال داده یا فراخوان تابع یا نام کلاسی خوانده
نمی‌شود و نگاشتی انجام نمی‌شود و سرریزی بررسی
نمی‌شود و عنصر بسته‌بندی‌پذیری افزوده نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای
ورودی، و میدان‌های شبیه‌سازی Message و Kind و Mode
و Engine و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasArxmlAccess و
HasComponentModel و NumComponentModels و
HasCompositionModel و NumCompositionModels و
HasComponentNames و NumComponentNames و
HasArxmlImport و NumArxmlImports و
HasUpdatedProperties و NumPropertyUpdates و
HasUpdatedModel و NumModelUpdates و
HasDictionaryDialog و NumDialogLaunches و
HasDictionaryDialogClose و NumDialogCloses و
TargetNameLength و NumArchitecturalDataUpdates و
HasArchitecturalDataUpdate و
ArchitecturalDataUpdatesPerformed و NumDataDefaults و
HasDataDefaults و DataDefaultsRead و NumDataTransfers
و HasDataTransfer و DataTransfersRead و
NumFunctionCallers و HasFunctionCaller و
FunctionCallersRead و NumFunctionCallerMappings و
HasFunctionCallerMapping و
FunctionCallerMappingsPerformed و NumOverflowChecks و
HasOverflowCheck و OverflowChecksPerformed و
NumPackageableElements و HasPackageableElement و
PackageableElementsAdded و NumClassNames و
HasClassName و ClassNamesRead و TotalParams
نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "AUTOSAR Blockset"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no AUTOSAR Blockset engine is "
                 "available; no ARXML file was read, "
                 "no Simulink component or composition "
                 "model was created or updated, and no "
                 "AUTOSAR dictionary dialog was opened "
                 "or closed")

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
        "createComponentAsModel": "createComponentAsModel",
        "createCompositionAsModel": "createCompositionAsModel",
        "getComponentNames": "getComponentNames",
        "importFromARXML": "importFromARXML",
        "updateAUTOSARProperties": "updateAUTOSARProperties",
        "updateModel": "updateModel",
        "autosar_ui_launch": "autosar_ui_launch",
        "autosar_ui_close": "autosar_ui_close",
    }
    MODE = {
        "createComponentAsModel": "Component",
        "createCompositionAsModel": "Composition",
        "getComponentNames": "Arxml",
        "importFromARXML": "Arxml",
        "updateAUTOSARProperties": "Update",
        "updateModel": "Update",
        "autosar_ui_launch": "Dialog",
        "autosar_ui_close": "Dialog",
    }
    ENGINE = {nm: "AUTOSAR" for nm in KIND}
    SPECIFIC = {
        "createComponentAsModel": ("HasComponentModel",
                                   "NumComponentModels"),
        "createCompositionAsModel": (
            "HasCompositionModel",
            "NumCompositionModels"),
        "getComponentNames": ("HasComponentNames",
                              "NumComponentNames"),
        "importFromARXML": ("HasArxmlImport",
                            "NumArxmlImports"),
        "updateAUTOSARProperties": (
            "HasUpdatedProperties",
            "NumPropertyUpdates"),
        "updateModel": ("HasUpdatedModel",
                        "NumModelUpdates"),
        "autosar_ui_launch": ("HasDictionaryDialog",
                              "NumDialogLaunches"),
        "autosar_ui_close": ("HasDictionaryDialogClose",
                             "NumDialogCloses"),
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
                "HasCompatModel": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasArxmlAccess": sc(0),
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
            "Engine": "AUTOSAR",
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
            "HasArxmlAccess": sc(0),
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

    updateArchitecturalData = _prop(
        "updateArchitecturalData", 9,
        "NumArchitecturalDataUpdates",
        "HasArchitecturalDataUpdate",
        "ArchitecturalDataUpdatesPerformed")
    getDataDefaults = _prop(
        "getDataDefaults", 10, "NumDataDefaults",
        "HasDataDefaults", "DataDefaultsRead")
    getDataTransfer = _prop(
        "getDataTransfer", 11, "NumDataTransfers",
        "HasDataTransfer", "DataTransfersRead")
    getFunctionCaller = _prop(
        "getFunctionCaller", 12, "NumFunctionCallers",
        "HasFunctionCaller", "FunctionCallersRead")
    mapFunctionCaller = _prop(
        "mapFunctionCaller", 13,
        "NumFunctionCallerMappings",
        "HasFunctionCallerMapping",
        "FunctionCallerMappingsPerformed")
    overflowed = _prop(
        "overflowed", 14, "NumOverflowChecks",
        "HasOverflowCheck", "OverflowChecksPerformed")
    addPackageableElement = _prop(
        "addPackageableElement", 15,
        "NumPackageableElements",
        "HasPackageableElement",
        "PackageableElementsAdded")
    getClassName = _prop(
        "getClassName", 16, "NumClassNames",
        "HasClassName", "ClassNamesRead")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "updateArchitecturalData": (
            updateArchitecturalData,
            "updateArchitecturalData\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ دادهٔ معماری به‌روز نمی‌شود و Connected صفر است.\n"
            "مثال: h=updateArchitecturalData('tgt898a',2);"
            " s=h.NumArchitecturalDataUpdates;", (2, 1)),
        "getDataDefaults": (
            getDataDefaults,
            "getDataDefaults\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پیش‌فرض داده‌ای خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getDataDefaults('tgt898bb',2);"
            " s=h.NumDataDefaults;", (2, 1)),
        "getDataTransfer": (
            getDataTransfer,
            "getDataTransfer\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ انتقال داده‌ای خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getDataTransfer('tgt898ccc',2);"
            " s=h.NumDataTransfers;", (2, 1)),
        "getFunctionCaller": (
            getFunctionCaller,
            "getFunctionCaller\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فراخوان تابعی خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getFunctionCaller('tgt898dddd',2);"
            " s=h.NumFunctionCallers;", (2, 1)),
        "mapFunctionCaller": (
            mapFunctionCaller,
            "mapFunctionCaller\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نگاشتی انجام نمی‌شود و Connected صفر است.\n"
            "مثال: h=mapFunctionCaller('tgt898eeeee',2);"
            " s=h.NumFunctionCallerMappings;", (2, 1)),
        "overflowed": (
            overflowed,
            "overflowed\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ سرریزی بررسی نمی‌شود و Connected صفر است.\n"
            "مثال: h=overflowed('tgt898ffffff',2);"
            " s=h.NumOverflowChecks;", (2, 1)),
        "addPackageableElement": (
            addPackageableElement,
            "addPackageableElement\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ عنصر بسته‌بندی‌پذیری افزوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=addPackageableElement('tgt898ggggggg',2);"
            " s=h.NumPackageableElements;", (2, 1)),
        "getClassName": (
            getClassName,
            "getClassName\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نام کلاسی خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getClassName('tgt898hhhhhhhh',2);"
            " s=h.NumClassNames;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
