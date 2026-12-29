# -*- coding: utf-8 -*-
"""گام ۹۴۶ — سازگاری Simulink Design Optimization (لاین ۱):
نقص‌های D1 تا D8 گام ۹۴۳ (fuzz943-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz943؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۴۳ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۴۳ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از خانوادهٔ Simulink
Design Optimization: createSimulator و
setEstimatedValues (دو ماندهٔ گام ۹۴۳) و
getParameterFromModel و getStateFromModel و
getValueFromModel و setValueInModel و
getModelDependencies و OptimizeOptions (شش نام مستند
دیگر همان خانواده؛ شش نام آخر در مستندات رسمی به صورت
sdo.getParameterFromModel و sdo.getStateFromModel و
sdo.getValueFromModel و sdo.setValueInModel و
sdo.getModelDependencies و sdo.OptimizeOptions آمده‌اند
و این‌جا نام برگ آن‌ها ساخته شد، چنان‌که در گام‌های
پیشین روش مستند شیء ساخته می‌شد)؛ غیبت هر هشت نام پیش
از ساخت در برابر mr.BUILTINS با جمع کل ۶۹۸۰
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است. دو نام مستند دیگر همان
خانواده (Experiment از sdo.Experiment و SimulationTest
از sdo.SimulationTest) صادقانه غایب ماندند و ساخته
نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی‌ها در notes/compat/compat946-fa.md):
createSimulator از آزمایش، پیکربندی شبیه‌سازی
(sdo.SimulationTest) می‌سازد؛ setEstimatedValues
آزمایش را با مقادیر برآوردشدهٔ پارامتر به‌روز می‌کند؛
sdo.getParameterFromModel متغیر طراحی بهینه‌سازی را از
مدل می‌گیرد؛ sdo.getStateFromModel حالت آغازین برآورد
را از مدل سیمولینک می‌گیرد؛ sdo.getValueFromModel مقدار
متغیر طراحی را از مدل می‌گیرد؛ sdo.setValueInModel
مقدار متغیر طراحی را در مدل می‌نشاند؛
sdo.getModelDependencies فهرست وابستگی‌های فایل و مسیر
مدل را می‌دهد؛ و sdo.OptimizeOptions مجموعهٔ گزینه‌های
بهینه‌سازی برای sdo.optimize است. بیش از این ادعایی
نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۴۳.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ مدلی بازگردانده یا شبیه‌سازی نمی‌شود، هیچ
نیاز طراحی‌ای ارزیابی نمی‌شود، هیچ استقراری پیکربندی
و هیچ دادهٔ آزمایشی به‌روز نمی‌شود، هیچ فضای پارامتری
ترکیب یا دستکاری نمی‌شود، هیچ پیکربندی شبیه‌سازی ساخته
و هیچ مقدار برآوردشده‌ای نشانده نمی‌شود، هیچ متغیر یا
حالت یا مقدار یا وابستگی‌ای از مدل گرفته و هیچ مقداری
در مدل نشانده و هیچ مجموعهٔ گزینه‌ای ساخته نمی‌شود و
HasSimulinkDesignOptimizationEngineAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۴۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل یا شیء یا فضای پارامتر مستند و Launched صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: restore میدان HasRestoredModel صفرِ
صادقانه و شمار واقعیِ ورودی NumRestoredModelSets و
نشاندن سازگاری را دارد؛ هیچ پیکربندی یا مدلی به حالت
پیشین برنمی‌گردد و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: evalRequirement میدان
HasEvaluatedRequirement صفرِ صادقانه و شمار واقعیِ
ورودی NumEvaluatedRequirementSets و نشاندن سازگاری را
دارد؛ هیچ نیاز طراحی‌ای ارزیابی نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: prepareToDeploy و updateIOData میدان
HasPreparedDeployment و HasUpdatedIOData صفرِ صادقانه
و شمار واقعیِ ورودی NumPreparedDeploymentSets و
NumUpdatedIODataSets و نشاندن سازگاری را دارند؛ هیچ
استقراری پیکربندی و هیچ دادهٔ آزمایشی به‌روز نمی‌شود
و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: combine میدان
HasCombinedParameterSpaces صفرِ صادقانه و شمار واقعیِ
ورودی NumCombinedParameterSpaceSets و نشاندن سازگاری
را دارد؛ هیچ فضای پارامتری ترکیب نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: removeParameter میدان
HasRemovedParameter صفرِ صادقانه و شمار واقعیِ ورودی
NumRemovedParameterSets و نشاندن سازگاری را دارد؛ هیچ
پارامتری از فضای پارامتر برداشته نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: setDistribution و setValues میدان
HasSetDistribution و HasSetValues صفرِ صادقانه و شمار
واقعیِ ورودی NumSetDistributionSets و
NumSetValueSets و نشاندن سازگاری را دارند؛ هیچ توزیع
یا مقدار شبکه‌ای نشانده نمی‌شود و آرگومان شیء فضای
پارامتر و پارامتر و مقدار مستند گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۴۳ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ دو نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور Simulink
Design Optimization واقعی برقرار نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ پیکربندی شبیه‌سازی ساخته نمی‌شود، مقدار
برآوردشده نشانده نمی‌شود، متغیر و حالت و مقدار و
وابستگی از مدل گرفته نمی‌شود، مقداری در مدل نشانده
نمی‌شود و مجموعهٔ گزینه ساخته نمی‌شود)، ساختن نام برگ
شش نام نقطه‌دار sdo.* به‌جای نام کامل نقطه‌دار، تفسیر
Dim1 در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatSimulinkDesignOptimization و
NumCompatSettings و TotalNumModels و NumNameValuePairs
و HasSimulinkDesignOptimizationEngineAccess و
HasRestoredModel و NumRestoredModelSets و
HasEvaluatedRequirement و NumEvaluatedRequirementSets و
HasPreparedDeployment و NumPreparedDeploymentSets و
HasUpdatedIOData و NumUpdatedIODataSets و
HasCombinedParameterSpaces و
NumCombinedParameterSpaceSets و HasRemovedParameter و
NumRemovedParameterSets و HasSetDistribution و
NumSetDistributionSets و HasSetValues و
NumSetValueSets و TargetNameLength و
NumCreatedSimulatorSets و HasCreatedSimulator و
SimulatorSetsCreated و NumSetEstimatedValueSets و
HasSetEstimatedValues و EstimatedValueSetsSet و
NumFetchedParameterSets و HasFetchedParameters و
ParameterSetsFetched و NumFetchedStateSets و
HasFetchedStates و StateSetsFetched و
NumFetchedValueSets و HasFetchedValues و
ValueSetsFetched و NumSetValueInModelSets و
HasSetValueInModel و ValueInModelSetsSet و
NumFetchedDependencySets و HasFetchedDependencies و
DependencySetsFetched و NumOptimizeOptionSets و
HasCreatedOptimizeOptions و OptimizeOptionSetsCreated و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Simulink Design Optimization"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Simulink Design Optimization "
                 "engine is available; no model was "
                 "restored or simulated, no design "
                 "requirement was evaluated, no "
                 "deployment was configured, no "
                 "experiment data was updated and no "
                 "parameter space was combined or "
                 "edited")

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
        "restore": "restore",
        "evalRequirement": "evalRequirement",
        "prepareToDeploy": "prepareToDeploy",
        "updateIOData": "updateIOData",
        "combine": "combine",
        "removeParameter": "removeParameter",
        "setDistribution": "setDistribution",
        "setValues": "setValues",
    }
    MODE = {
        "restore": "Restore",
        "evalRequirement": "EvalRequirement",
        "prepareToDeploy": "PrepareToDeploy",
        "updateIOData": "UpdateIOData",
        "combine": "Combine",
        "removeParameter": "RemoveParameter",
        "setDistribution": "SetDistribution",
        "setValues": "SetValues",
    }
    ENGINE = {nm: "SimulinkDesignOptimization"
              for nm in KIND}
    SPECIFIC = {
        "restore": (
            "HasRestoredModel",
            "NumRestoredModelSets"),
        "evalRequirement": (
            "HasEvaluatedRequirement",
            "NumEvaluatedRequirementSets"),
        "prepareToDeploy": (
            "HasPreparedDeployment",
            "NumPreparedDeploymentSets"),
        "updateIOData": (
            "HasUpdatedIOData",
            "NumUpdatedIODataSets"),
        "combine": (
            "HasCombinedParameterSpaces",
            "NumCombinedParameterSpaceSets"),
        "removeParameter": (
            "HasRemovedParameter",
            "NumRemovedParameterSets"),
        "setDistribution": (
            "HasSetDistribution",
            "NumSetDistributionSets"),
        "setValues": (
            "HasSetValues",
            "NumSetValueSets"),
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
                "HasCompatSimulinkDesignOptimization":
                    sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasSimulinkDesignOptimizationEngineAccess":
                    sc(0),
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
            "Engine": "SimulinkDesignOptimization",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatSimulinkDesignOptimization":
                sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasSimulinkDesignOptimizationEngineAccess":
                sc(0),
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

    createSimulator = _prop(
        "createSimulator", 9,
        "NumCreatedSimulatorSets",
        "HasCreatedSimulator",
        "SimulatorSetsCreated")
    setEstimatedValues = _prop(
        "setEstimatedValues", 10,
        "NumSetEstimatedValueSets",
        "HasSetEstimatedValues",
        "EstimatedValueSetsSet")
    getParameterFromModel = _prop(
        "getParameterFromModel", 11,
        "NumFetchedParameterSets",
        "HasFetchedParameters",
        "ParameterSetsFetched")
    getStateFromModel = _prop(
        "getStateFromModel", 12,
        "NumFetchedStateSets",
        "HasFetchedStates", "StateSetsFetched")
    getValueFromModel = _prop(
        "getValueFromModel", 13,
        "NumFetchedValueSets",
        "HasFetchedValues", "ValueSetsFetched")
    setValueInModel = _prop(
        "setValueInModel", 14,
        "NumSetValueInModelSets",
        "HasSetValueInModel", "ValueInModelSetsSet")
    getModelDependencies = _prop(
        "getModelDependencies", 15,
        "NumFetchedDependencySets",
        "HasFetchedDependencies",
        "DependencySetsFetched")
    OptimizeOptions = _prop(
        "OptimizeOptions", 16,
        "NumOptimizeOptionSets",
        "HasCreatedOptimizeOptions",
        "OptimizeOptionSetsCreated")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "createSimulator": (
            createSimulator,
            "createSimulator\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ پیکربندی شبیه‌سازی ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=createSimulator('tgt946a',2);"
            " s=h.NumCreatedSimulatorSets;", (2, 1)),
        "setEstimatedValues": (
            setEstimatedValues,
            "setEstimatedValues\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مقدار برآوردشده‌ای در آزمایش نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=setEstimatedValues('tgt946bb',2);"
            " s=h.NumSetEstimatedValueSets;", (2, 1)),
        "getParameterFromModel": (
            getParameterFromModel,
            "getParameterFromModel\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ متغیر طراحی از مدل گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=getParameterFromModel('tgt946ccc',2);"
            " s=h.NumFetchedParameterSets;", (2, 1)),
        "getStateFromModel": (
            getStateFromModel,
            "getStateFromModel\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ حالت آغازین از مدل گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=getStateFromModel('tgt946dddd',2);"
            " s=h.NumFetchedStateSets;", (2, 1)),
        "getValueFromModel": (
            getValueFromModel,
            "getValueFromModel\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مقدار متغیر طراحی از مدل گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=getValueFromModel('tgt946eeeee',2);"
            " s=h.NumFetchedValueSets;", (2, 1)),
        "setValueInModel": (
            setValueInModel,
            "setValueInModel\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مقداری در مدل نشانده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=setValueInModel('tgt946ffffff',2);"
            " s=h.NumSetValueInModelSets;", (2, 1)),
        "getModelDependencies": (
            getModelDependencies,
            "getModelDependencies\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ وابستگی مدل گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=getModelDependencies('tgt946ggggggg',2);"
            " s=h.NumFetchedDependencySets;", (2, 1)),
        "OptimizeOptions": (
            OptimizeOptions,
            "OptimizeOptions\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مجموعهٔ گزینهٔ بهینه‌سازی ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=OptimizeOptions('tgt946hhhhhhhh',2);"
            " s=h.NumOptimizeOptionSets;", (2, 1)),
    }


    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
