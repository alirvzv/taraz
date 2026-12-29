# -*- coding: utf-8 -*-
"""گام ۸۷۸ — سازگاری Simulink Coder (لاین ۱): نقص‌های
D1 تا D8 گام ۸۷۵ (fuzz875-fa.md). ثبت با glob خودکار
ext_compat* پس از ext_fuzz875؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۸۷۵ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و
Dim1 و Dim2 و TotalParams و چک‌سام و Stored و
NumModels و NumType و صفرهای Launched و Connected
و Simulated) بی‌تغییر ماند و فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۸۷۵ ماند (دو
بُعد تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks: هفت نام ماندهٔ گام
۸۷۵ (setModelParameter و setDeploymentType و
getModelVariantVariable و model_initialize و
model_reset و model_step و model_terminate)
به‌همراه روش مستند شیء
coder.codedescriptor.CodeDescriptor در صفحات رسمی
MathWorks (getReferencedModelCodeDescriptor)؛ غیبت
هر هشت نام پیش از ساخت در برابر mr.BUILTINS با جمع
کل ۶۷۰۸ راستی‌آزمایی شد و جمع با لاین‌های موازی در
حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است. نام‌های
مستند دیگر در ماندهٔ برچسب‌خورده ماندند و ساخته
نشدند: getCodeDescriptor و getReferencedModelNames و
addPublishedModelArtifact. منابع رسمی (خوانده‌شده
۲۰۲۶-۱۲-۲۸): فهرست توابع Simulink Coder در
https://ch.mathworks.com/help/rtw/referencelist.html?type=function&category=getting-started&s_tid=CRUX_topnav
و صفحهٔ coder.mapping.api.CodeMapping در
https://in.mathworks.com/help/rtw/ref/coder.mapping.api.codemapping.html
و صفحهٔ getReferencedModelCodeDescriptor در
https://kr.mathworks.com/help/rtw/ref/coder.codedescriptor.codedescriptor.getreferencedmodelcodedescriptor.html
overrideها ۸ تاست: هر ۸ نام گام ۸۷۵.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ مدلی بار یا کامپایل نمی‌شود، هیچ کدی
تولید نمی‌شود، هیچ فایل هدف سیستمی عوض نمی‌شود، هیچ
نگاشت کدی نوشته یا خوانده نمی‌شود، هیچ پورت ریشه‌ای
پیکربندی نمی‌شود، هیچ ساختار پارامتر مدلی خوانده یا
نوشته نمی‌شود، هیچ شیء VariantControl یا
VariantVariable پیکربندی یا خوانده نمی‌شود، هیچ
تابع ورودی تولیدشده‌ای اجرا نمی‌شود و هیچ توصیف‌گر
کدی برگردانده نمی‌شود و هیچ تولید کدی در کار نیست و
HasCodegen صفر است. نشاندن‌ها واقعاً در رجیستری
سازگاری این فرایند ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار تنظیم‌های سازگاری همان جفت
بُعد و TotalNumModels جمع NumModels اصلی و آن شمار)
و نام‌های تازه واقعاً روی ورودی حساب می‌شوند (شمارهای
طول نام مدل و رکورد از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۸۷۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء مدل یا نگاشت کد مستند و Launched صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: switchTarget میدان HasTargetFile
صفرِ صادقانه و شمار واقعیِ ورودی NumTargetFiles و
نشاندن سازگاری را دارد؛ فایل هدف سیستمی عوض نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: setDataDefault میدان HasDataDefault
صفرِ صادقانه و شمار واقعیِ ورودی NumDataDefaults و
نشاندن سازگاری را دارد؛ نگاشت کدی نوشته نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: setInport و setOutport میدان HasInport
و HasOutport صفرِ صادقانه و شمار واقعیِ ورودی
NumInports و NumOutports و نشاندن سازگاری را دارند؛
پورت ریشه‌ای پیکربندی نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: rsimgetrtp میدان HasRtpStructure
صفرِ صادقانه و شمار واقعیِ ورودی NumRtpStructures و
نشاندن سازگاری را دارد؛ ساختار پارامتر مدلی خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: rsimsetrtpparam میدان
HasRtpParameter صفرِ صادقانه و شمار واقعیِ ورودی
NumRtpParameters و نشاندن سازگاری را دارد؛ پارامتر
rtP نوشته نمی‌شود و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ مدل یا شیء
نگاشت کد مستند را نمی‌گیرند و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ سه نام مستند دیگر در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ مدل یا تولید
کد واقعی‌ای شبیه‌سازی نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام مدل و شمار رکورد
می‌گیرند؛ مدلی بار نمی‌شود و کدی تولید یا اجرا
نمی‌شود و توصیف‌گر کدی خوانده نمی‌شود)، تفسیر Dim1
در هر هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasCodegen و HasTargetFile و
NumTargetFiles و HasDataDefault و NumDataDefaults و
HasInport و NumInports و HasOutport و NumOutports و
HasRtpStructure و NumRtpStructures و HasRtpParameter
و NumRtpParameters و HasVariantControl و
NumVariantControls و HasVariantControlSetting و
NumVariantControlSettings و ModelNameLength و
NumModelParameters و HasModelParameter و
ModelParametersWritten و NumDeploymentTypes و
HasDeploymentType و DeploymentTypesWritten و
NumModelVariantVariables و HasModelVariantVariable و
ModelVariantVariablesRead و NumModelInitializations و
HasModelInitialize و ModelInitializationsRun و
NumModelResets و HasModelReset و ModelResetsRun و
NumModelSteps و HasModelStep و ModelStepsRun و
NumModelTerminations و HasModelTerminate و
ModelTerminationsRun و
NumReferencedModelCodeDescriptors و
HasReferencedModelCodeDescriptor و
ReferencedModelCodeDescriptorsRead و TotalParams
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
    cat = "Simulink Coder"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Simulink Coder engine is "
                 "available; no model was loaded or "
                 "compiled, no code was generated, "
                 "no system target file was switched, "
                 "no code mapping was written or "
                 "read, no root-level port was "
                 "configured, no model parameter "
                 "structure was read or written, no "
                 "VariantControl or VariantVariable "
                 "object was configured or read, no "
                 "generated entry-point function was "
                 "run and no code descriptor was "
                 "returned")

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
        "switchTarget": "switchTarget",
        "setDataDefault": "setDataDefault",
        "setInport": "setInport",
        "setOutport": "setOutport",
        "rsimgetrtp": "rsimgetrtp",
        "rsimsetrtpparam": "rsimsetrtpparam",
        "getModelVariantControl": "getModelVariantControl",
        "setModelVariantControl": "setModelVariantControl",
    }
    MODE = {
        "switchTarget": "Switch",
        "setDataDefault": "Set",
        "setInport": "Set",
        "setOutport": "Set",
        "rsimgetrtp": "Get",
        "rsimsetrtpparam": "Set",
        "getModelVariantControl": "Get",
        "setModelVariantControl": "Set",
    }
    ENGINE = {nm: "SIMULINKCODER" for nm in KIND}
    SPECIFIC = {
        "switchTarget": ("HasTargetFile", "NumTargetFiles"),
        "setDataDefault": ("HasDataDefault", "NumDataDefaults"),
        "setInport": ("HasInport", "NumInports"),
        "setOutport": ("HasOutport", "NumOutports"),
        "rsimgetrtp": ("HasRtpStructure", "NumRtpStructures"),
        "rsimsetrtpparam": ("HasRtpParameter", "NumRtpParameters"),
        "getModelVariantControl": ("HasVariantControl",
                                   "NumVariantControls"),
        "setModelVariantControl": ("HasVariantControlSetting",
                                   "NumVariantControlSettings"),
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
                "HasCodegen": sc(0),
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
            "Engine": "SIMULINKCODER",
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
            "HasCodegen": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def _prop(name, code, num_f, has_f, done_f):
        def fn(it, a):
            if len(a) != 2:
                err(name, f"modelName و {num_f} لازم است")
            model = text(name, a[0], "modelName")
            count = posint(name, a[1], num_f, 0)
            return _new(
                name, code, name, len(model), count,
                len(a), len(a), [model], 0,
                {"ModelNameLength": sc(len(model)),
                 num_f: sc(count),
                 has_f: sc(0),
                 done_f: sc(0)})
        return fn

    setModelParameter = _prop(
        "setModelParameter", 9, "NumModelParameters",
        "HasModelParameter", "ModelParametersWritten")
    setDeploymentType = _prop(
        "setDeploymentType", 10, "NumDeploymentTypes",
        "HasDeploymentType", "DeploymentTypesWritten")
    getModelVariantVariable = _prop(
        "getModelVariantVariable", 11, "NumModelVariantVariables",
        "HasModelVariantVariable", "ModelVariantVariablesRead")
    model_initialize = _prop(
        "model_initialize", 12, "NumModelInitializations",
        "HasModelInitialize", "ModelInitializationsRun")
    model_reset = _prop(
        "model_reset", 13, "NumModelResets",
        "HasModelReset", "ModelResetsRun")
    model_step = _prop(
        "model_step", 14, "NumModelSteps",
        "HasModelStep", "ModelStepsRun")
    model_terminate = _prop(
        "model_terminate", 15, "NumModelTerminations",
        "HasModelTerminate", "ModelTerminationsRun")
    getReferencedModelCodeDescriptor = _prop(
        "getReferencedModelCodeDescriptor", 16, "NumReferencedModelCodeDescriptors",
        "HasReferencedModelCodeDescriptor", "ReferencedModelCodeDescriptorsRead")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "setModelParameter": (
            setModelParameter,
            "setModelParameter\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ پارامتر مدلی پیکربندی نمی‌شود و Connected صفر است.\n"
            "مثال: h=setModelParameter('mdl878a',2);"
            " s=h.NumModelParameters;", (2, 1)),
        "setDeploymentType": (
            setDeploymentType,
            "setDeploymentType\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ نوع استقراری نوشته نمی‌شود و Connected صفر است.\n"
            "مثال: h=setDeploymentType('mdl878bb',2);"
            " s=h.NumDeploymentTypes;", (2, 1)),
        "getModelVariantVariable": (
            getModelVariantVariable,
            "getModelVariantVariable\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ شیء VariantVariable خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getModelVariantVariable('mdl878ccc',2);"
            " s=h.NumModelVariantVariables;", (2, 1)),
        "model_initialize": (
            model_initialize,
            "model_initialize\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ تابع مقداردهی تولیدشده اجرا نمی‌شود و Launched صفر است.\n"
            "مثال: h=model_initialize('mdl878dddd',2);"
            " s=h.NumModelInitializations;", (2, 1)),
        "model_reset": (
            model_reset,
            "model_reset\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ تابع بازنشانی تولیدشده اجرا نمی‌شود و Launched صفر است.\n"
            "مثال: h=model_reset('mdl878eeeee',2);"
            " s=h.NumModelResets;", (2, 1)),
        "model_step": (
            model_step,
            "model_step\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ تابع گام تولیدشده اجرا نمی‌شود و Launched صفر است.\n"
            "مثال: h=model_step('mdl878ffffff',2);"
            " s=h.NumModelSteps;", (2, 1)),
        "model_terminate": (
            model_terminate,
            "model_terminate\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ تابع پایان تولیدشده اجرا نمی‌شود و Launched صفر است.\n"
            "مثال: h=model_terminate('mdl878ggggggg',2);"
            " s=h.NumModelTerminations;", (2, 1)),
        "getReferencedModelCodeDescriptor": (
            getReferencedModelCodeDescriptor,
            "getReferencedModelCodeDescriptor\nنشاندن تحلیلی نام مدل در رجیستری سازگاری؛ توصیف‌گر کد مدل مرجع خوانده نمی‌شود و Connected صفر است.\n"
            "مثال: h=getReferencedModelCodeDescriptor('mdl878hhhhhhhh',2);"
            " s=h.NumReferencedModelCodeDescriptors;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
