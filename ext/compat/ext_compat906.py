# -*- coding: utf-8 -*-
"""گام ۹۰۶ — سازگاری Simscape Multibody (لاین ۱):
نقص‌های D1 تا D8 گام ۹۰۳ (fuzz903-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz903؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۹۰۳ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۹۰۳ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از ماندهٔ ده‌نامی
گام ۹۰۳: sm_lib و component و removeConnector و addFrame و plotStructure و computeState و visualize و jointPrimitivePaths؛
غیبت هر ده نام مانده پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۸۲۰ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و دو نام computeDynamics و jointPrimitiveAcceleration
از ماندهٔ گام ۹۰۳ صادقانه غایب ماندند و ساخته
نشدند. قرارداد کلی هر نام از مستندات رسمی Simscape
Multibody در fuzz903-fa.md ثبت است؛ معنای دقیق هر نام
تازه از نام مستندش خوانده می‌شود و بیش از آن ادعایی
نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۰۳.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ مدل چندجسمی ساخته یا وارد یا کامپایل
نمی‌شود، هیچ اتصال‌دهنده‌ای افزوده یا پیوند نمی‌خورد
و هیچ مدل Simulink ساخته نمی‌شود و
HasMultibodyAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۰۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل چندجسمی مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: smnew و smimport میدان
HasMultibodyTemplate و HasImportedModel صفرِ صادقانه
و شمار واقعیِ ورودی NumMultibodyTemplates و
NumImportedModels و نشاندن سازگاری را دارند؛ قالبی
باز یا مدلی وارد نمی‌شود و Launched صفر ماند و
سنجاق ماند. D3 نیمه‌بسته: smexportonshape میدان
HasOnshapeExport صفرِ صادقانه و شمار واقعیِ ورودی
NumOnshapeExports و نشاندن سازگاری را دارد؛ اسمبلی
CAD از Onshape صادر نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D4 نیمه‌بسته: addConnector و connectVia میدان
HasAddedConnector و HasConnectorLink صفرِ صادقانه و
شمار واقعیِ ورودی NumAddedConnectors و
NumConnectorLinks و نشاندن سازگاری را دارند؛
اتصال‌دهنده‌ای افزوده یا پیوند نمی‌خورد و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: compile و componentPaths میدان
HasCompiledMultibody و HasComponentPaths صفرِ
صادقانه و شمار واقعیِ ورودی NumCompiledModels و
NumComponentPathQueries و نشاندن سازگاری را دارند؛
شیء Multibody کامپایل یا مسیر مؤلفه‌ای خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: makeBlockDiagram میدان HasBlockDiagram
صفرِ صادقانه و شمار واقعیِ ورودی NumBlockDiagrams و
نشاندن سازگاری را دارد؛ مدل Simulink ساخته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ آرگومان مدل
و شیء و فایل مستند را نمی‌گیرند و Launched صفر ماند
و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ دو نام
computeDynamics و jointPrimitiveAcceleration
صادقانه غایب ماندند و هیچ سامانهٔ چندجسمی‌ای
شبیه‌سازی نمی‌شود و Launched و Connected صفر ماندند
و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ کتابخانه‌ای باز نمی‌شود و مؤلفه‌ای خوانده
نمی‌شود و اتصال‌دهنده‌ای برداشته نمی‌شود و چارچوبی
افزوده نمی‌شود و ساختاری رسم نمی‌شود و حالتی حساب
نمی‌شود و نمایشی ساخته نمی‌شود و مسیر مفصلی خوانده
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind و
Mode و Engine و HasCompatMultibody و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasMultibodyAccess و
HasMultibodyTemplate و NumMultibodyTemplates و HasImportedModel و NumImportedModels و HasOnshapeExport و NumOnshapeExports و HasAddedConnector و NumAddedConnectors و HasCompiledMultibody و NumCompiledModels و HasComponentPaths و NumComponentPathQueries و HasConnectorLink و NumConnectorLinks و HasBlockDiagram و NumBlockDiagrams و TargetNameLength و NumLibrariesRead و HasLibrary و LibrariesOpened و NumComponentsRead و HasComponent و ComponentsRead و NumRemovedConnectors و HasRemovedConnector و ConnectorsRemoved و NumAddedFrames و HasAddedFrame و FramesAdded و NumStructurePlots و HasStructurePlot و StructurePlotsMade و NumComputedStates و HasComputedState و StatesComputed و NumVisualizations و HasVisualization و VisualizationsMade و NumJointPrimitivePaths و HasJointPrimitivePath و JointPrimitivePathsRead و TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Simscape Multibody"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Simscape Multibody engine is "
                 "available; no multibody model was "
                 "built, imported, or compiled, no "
                 "connector was added or linked, and "
                 "no Simulink model was built")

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
        "smnew": "smnew",
        "smimport": "smimport",
        "smexportonshape": "smexportonshape",
        "addConnector": "addConnector",
        "compile": "compile",
        "componentPaths": "componentPaths",
        "connectVia": "connectVia",
        "makeBlockDiagram": "makeBlockDiagram",
    }
    MODE = {
        "smnew": "Template",
        "smimport": "Import",
        "smexportonshape": "Export",
        "addConnector": "Connector",
        "compile": "Compile",
        "componentPaths": "Paths",
        "connectVia": "Link",
        "makeBlockDiagram": "Diagram",
    }
    ENGINE = {nm: "SimscapeMultibody" for nm in KIND}
    SPECIFIC = {
        "smnew": ("HasMultibodyTemplate",
                   "NumMultibodyTemplates"),
        "smimport": ("HasImportedModel",
                   "NumImportedModels"),
        "smexportonshape": ("HasOnshapeExport",
                   "NumOnshapeExports"),
        "addConnector": ("HasAddedConnector",
                   "NumAddedConnectors"),
        "compile": ("HasCompiledMultibody",
                   "NumCompiledModels"),
        "componentPaths": ("HasComponentPaths",
                   "NumComponentPathQueries"),
        "connectVia": ("HasConnectorLink",
                   "NumConnectorLinks"),
        "makeBlockDiagram": ("HasBlockDiagram",
                   "NumBlockDiagrams"),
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
                "HasCompatMultibody": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasMultibodyAccess": sc(0),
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
            "Engine": "SimscapeMultibody",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatMultibody": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasMultibodyAccess": sc(0),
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

    sm_lib = _prop(
        "sm_lib", 9,
        "NumLibrariesRead", "HasLibrary",
        "LibrariesOpened")
    component = _prop(
        "component", 10,
        "NumComponentsRead", "HasComponent",
        "ComponentsRead")
    removeConnector = _prop(
        "removeConnector", 11,
        "NumRemovedConnectors", "HasRemovedConnector",
        "ConnectorsRemoved")
    addFrame = _prop(
        "addFrame", 12,
        "NumAddedFrames", "HasAddedFrame",
        "FramesAdded")
    plotStructure = _prop(
        "plotStructure", 13,
        "NumStructurePlots", "HasStructurePlot",
        "StructurePlotsMade")
    computeState = _prop(
        "computeState", 14,
        "NumComputedStates", "HasComputedState",
        "StatesComputed")
    visualize = _prop(
        "visualize", 15,
        "NumVisualizations", "HasVisualization",
        "VisualizationsMade")
    jointPrimitivePaths = _prop(
        "jointPrimitivePaths", 16,
        "NumJointPrimitivePaths",
        "HasJointPrimitivePath",
        "JointPrimitivePathsRead")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "sm_lib": (
            sm_lib,
            "sm_lib\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ کتابخانه‌ای باز نمی‌شود و Connected صفر است.\n"
            "مثال: h=sm_lib('tgt906a',2);"
            " s=h.NumLibrariesRead;", (2, 1)),
        "component": (
            component,
            "component\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مؤلفه‌ای خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=component('tgt906bb',2);"
            " s=h.NumComponentsRead;", (2, 1)),
        "removeConnector": (
            removeConnector,
            "removeConnector\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ اتصال‌دهنده‌ای برداشته نمی‌شود و Connected صفر است.\n"
            "مثال: h=removeConnector('tgt906ccc',2);"
            " s=h.NumRemovedConnectors;", (2, 1)),
        "addFrame": (
            addFrame,
            "addFrame\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ چارچوبی افزوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=addFrame('tgt906dddd',2);"
            " s=h.NumAddedFrames;", (2, 1)),
        "plotStructure": (
            plotStructure,
            "plotStructure\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ ساختاری رسم نمی‌شود و Connected صفر است.\n"
            "مثال: h=plotStructure('tgt906eeeee',2);"
            " s=h.NumStructurePlots;", (2, 1)),
        "computeState": (
            computeState,
            "computeState\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ حالتی حساب نمی‌شود و Connected صفر است.\n"
            "مثال: h=computeState('tgt906ffffff',2);"
            " s=h.NumComputedStates;", (2, 1)),
        "visualize": (
            visualize,
            "visualize\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نمایشی ساخته نمی‌شود و Connected صفر است.\n"
            "مثال: h=visualize('tgt906ggggggg',2);"
            " s=h.NumVisualizations;", (2, 1)),
        "jointPrimitivePaths": (
            jointPrimitivePaths,
            "jointPrimitivePaths\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مسیر مفصلی خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=jointPrimitivePaths('tgt906hhhhhhhh',2);"
            " s=h.NumJointPrimitivePaths;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
