# -*- coding: utf-8 -*-
"""گام ۹۰۲ — سازگاری System Composer (لاین ۱):
نقص‌های D1 تا D8 گام ۸۹۹ (fuzz899-fa.md). ثبت با glob
خودکار ext_compat* پس از ext_fuzz899؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۹۹ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و Dim1
و Dim2 و TotalParams و چک‌سام و Stored و NumModels و
NumType و صفرهای Launched و Connected و Simulated)
بی‌تغییر ماند و فقط رفتار واقعیِ قابل‌سنجش و
میدان‌های صادقانه افزوده شد؛ شمار آرگومان هر هشت
override نیز عین گام ۸۹۹ ماند (دو بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از ماندهٔ
بیست‌ودونامی گام ۸۹۹: linkToModel و addComponent و getComponent و addPort و getPort و getConnectorTo و setName و getShown؛
غیبت هر بیست‌ودو نام مانده پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۸۰۴ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و چهارده نام setShown و getSmartConnectPolicy و setSmartConnectPolicy و IsAdapterComponent و setMaskImage و destroy و getParameter و getParameterPromotedFrom و getEvaluatedParameterValue و getParameterNames و getParameterValue و setParameterValue و setUnit و resetParameterToDefault
از ماندهٔ گام ۸۹۹ صادقانه غایب ماندند و ساخته
نشدند. قرارداد کلی هر نام از مستندات رسمی System
Composer در fuzz899-fa.md ثبت است؛ معنای دقیق هر نام
تازه از نام مستندش خوانده می‌شود و بیش از آن ادعایی
نیست.
overrideها ۸ تاست: هر ۸ نام گام ۸۹۹.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ مدل معماری ساخته نمی‌شود، هیچ مؤلفه یا
درگاهی وصل یا خوانده نمی‌شود و هیچ پارامتری افزوده
یا بازنشانی نمی‌شود و HasArchitectureAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۹۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل معماری مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: createArchitectureModel میدان
HasArchitectureModel صفرِ صادقانه و شمار واقعیِ ورودی
NumArchitectureModels و نشاندن سازگاری را دارد؛ مدل
معماری از مؤلفه ساخته نمی‌شود و Launched صفر ماند و
سنجاق ماند. D3 نیمه‌بسته: createArchitectureSubsystem
و inlineComponent میدان HasArchitectureSubsystem و
HasInlinedComponent صفرِ صادقانه و شمار واقعیِ ورودی
NumArchitectureSubsystems و NumInlinedComponents و
نشاندن سازگاری را دارند؛ زیرسامانه‌ای ساخته یا ارجاعی
برداشته نمی‌شود و Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: smartConnect و getUnconnectedPorts
میدان HasSmartConnection و HasUnconnectedPorts
صفرِ صادقانه و شمار واقعیِ ورودی NumSmartConnections
و NumUnconnectedPortQueries و نشاندن سازگاری را
دارند؛ مؤلفه یا درگاهی وصل یا خوانده نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: getQualifiedName میدان HasQualifiedName
صفرِ صادقانه و شمار واقعیِ ورودی NumQualifiedNames و
نشاندن سازگاری را دارد؛ نام عنصر مدل واقعی خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: addParameter و resetToDefault میدان
HasAddedParameter و HasResetParameter صفرِ صادقانه و
شمار واقعیِ ورودی NumAddedParameters و
NumResetParameters و نشاندن سازگاری را دارند؛
پارامتری افزوده یا بازنشانی نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ شیء معماری
مستند را نمی‌گیرند و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ چهارده نام
setShown و getSmartConnectPolicy و setSmartConnectPolicy و IsAdapterComponent و setMaskImage و destroy و getParameter و getParameterPromotedFrom و getEvaluatedParameterValue و getParameterNames و getParameterValue و setParameterValue و setUnit و resetParameterToDefault
صادقانه غایب ماندند و هیچ معماری‌ای شبیه‌سازی
نمی‌شود و Launched و Connected صفر ماندند و سنجاق
ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ پیوندی به مدلی ساخته نمی‌شود و مؤلفه یا
درگاهی افزوده یا خوانده نمی‌شود و رابطی خوانده
نمی‌شود و نامی نهاده نمی‌شود و وضعیت نمایانی خوانده
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind و
Mode و Engine و HasCompatArchitecture و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasArchitectureAccess و
HasArchitectureModel و NumArchitectureModels و HasArchitectureSubsystem و NumArchitectureSubsystems و HasInlinedComponent و NumInlinedComponents و HasSmartConnection و NumSmartConnections و HasUnconnectedPorts و NumUnconnectedPortQueries و HasQualifiedName و NumQualifiedNames و HasAddedParameter و NumAddedParameters و HasResetParameter و NumResetParameters و TargetNameLength و NumModelLinks و HasModelLink و ModelLinksPerformed و NumAddedComponents و HasAddedComponent و ComponentsAdded و NumComponentsRead و HasComponent و ComponentsRead و NumAddedPorts و HasAddedPort و PortsAdded و NumPortsRead و HasPort و PortsRead و NumConnectorsRead و HasConnector و ConnectorsRead و NumNamesSet و HasSetName و NamesSet و NumShownRead و HasShown و ShownRead و TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "System Composer"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no System Composer engine is "
                 "available; no architecture model was "
                 "built, no component or port was "
                 "connected or read, and no parameter "
                 "was added or reset")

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
        "createArchitectureModel": "createArchitectureModel",
        "createArchitectureSubsystem": "createArchitectureSubsystem",
        "inlineComponent": "inlineComponent",
        "smartConnect": "smartConnect",
        "getUnconnectedPorts": "getUnconnectedPorts",
        "getQualifiedName": "getQualifiedName",
        "addParameter": "addParameter",
        "resetToDefault": "resetToDefault",
    }
    MODE = {
        "createArchitectureModel": "Model",
        "createArchitectureSubsystem": "Subsystem",
        "inlineComponent": "Inline",
        "smartConnect": "Connect",
        "getUnconnectedPorts": "Ports",
        "getQualifiedName": "Name",
        "addParameter": "Parameter",
        "resetToDefault": "Parameter",
    }
    ENGINE = {nm: "SystemComposer" for nm in KIND}
    SPECIFIC = {
        "createArchitectureModel": ("HasArchitectureModel",
                   "NumArchitectureModels"),
        "createArchitectureSubsystem": ("HasArchitectureSubsystem",
                   "NumArchitectureSubsystems"),
        "inlineComponent": ("HasInlinedComponent", "NumInlinedComponents"),
        "smartConnect": ("HasSmartConnection", "NumSmartConnections"),
        "getUnconnectedPorts": ("HasUnconnectedPorts", "NumUnconnectedPortQueries"),
        "getQualifiedName": ("HasQualifiedName", "NumQualifiedNames"),
        "addParameter": ("HasAddedParameter", "NumAddedParameters"),
        "resetToDefault": ("HasResetParameter", "NumResetParameters"),
    }

    def _override(name):
        def fn(it, a):
            # Gholam step1509: addParameter(p, 'name', default
            # [, validator]) is the inputParser form; pass it
            # through untouched (ORIG delegates to core).
            if name == "addParameter" and a:
                import mr as _mr
                if isinstance(a[0], _mr.InputParserObject):
                    return ORIG[name](it, a)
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
                "HasCompatArchitecture": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasArchitectureAccess": sc(0),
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
            "Engine": "SystemComposer",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatArchitecture": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasArchitectureAccess": sc(0),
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

    linkToModel = _prop(
        "linkToModel", 9,
        "NumModelLinks", "HasModelLink",
        "ModelLinksPerformed")
    addComponent = _prop(
        "addComponent", 10,
        "NumAddedComponents", "HasAddedComponent",
        "ComponentsAdded")
    getComponent = _prop(
        "getComponent", 11,
        "NumComponentsRead", "HasComponent",
        "ComponentsRead")
    addPort = _prop(
        "addPort", 12,
        "NumAddedPorts", "HasAddedPort",
        "PortsAdded")
    getPort = _prop(
        "getPort", 13,
        "NumPortsRead", "HasPort",
        "PortsRead")
    getConnectorTo = _prop(
        "getConnectorTo", 14,
        "NumConnectorsRead", "HasConnector",
        "ConnectorsRead")
    setName = _prop(
        "setName", 15,
        "NumNamesSet", "HasSetName",
        "NamesSet")
    getShown = _prop(
        "getShown", 16,
        "NumShownRead", "HasShown",
        "ShownRead")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    # Gholam step1509: inputParser form takes 3-4 inputs.
    OVERRIDES["addParameter"] = (-1, 1)
    NEW = {
        "linkToModel": (
            linkToModel,
            "linkToModel\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پیوندی به مدلی ساخته نمی‌شود و Connected صفر است.\n"
            "مثال: h=linkToModel('tgt902a',2);"
            " s=h.NumModelLinks;", (2, 1)),
        "addComponent": (
            addComponent,
            "addComponent\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مؤلفه‌ای افزوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=addComponent('tgt902bb',2);"
            " s=h.NumAddedComponents;", (2, 1)),
        "getComponent": (
            getComponent,
            "getComponent\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مؤلفه‌ای خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getComponent('tgt902ccc',2);"
            " s=h.NumComponentsRead;", (2, 1)),
        "addPort": (
            addPort,
            "addPort\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ درگاهی افزوده نمی‌شود و Connected صفر است.\n"
            "مثال: h=addPort('tgt902dddd',2);"
            " s=h.NumAddedPorts;", (2, 1)),
        "getPort": (
            getPort,
            "getPort\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ درگاهی خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getPort('tgt902eeeee',2);"
            " s=h.NumPortsRead;", (2, 1)),
        "getConnectorTo": (
            getConnectorTo,
            "getConnectorTo\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ رابطی خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getConnectorTo('tgt902ffffff',2);"
            " s=h.NumConnectorsRead;", (2, 1)),
        "setName": (
            setName,
            "setName\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نامی نهاده نمی‌شود و Connected صفر است.\n"
            "مثال: h=setName('tgt902ggggggg',2);"
            " s=h.NumNamesSet;", (2, 1)),
        "getShown": (
            getShown,
            "getShown\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ وضعیت نمایانی خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getShown('tgt902hhhhhhhh',2);"
            " s=h.NumShownRead;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
