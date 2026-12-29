# -*- coding: utf-8 -*-
"""گام ۹۴۲ — سازگاری Simulink Test (لاین ۱):
نقص‌های D1 تا D8 گام ۹۳۹ (fuzz939-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz939؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۳۹ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۳۹ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از خانوادهٔ Simulink
Test: addSimulinkTestResults (ماندهٔ گام ۹۳۹) و
createTestForComponent و createTestsFromModel و
copyTests و moveTests و getTestFiles و BaselineCriteria
و EquivalenceCriteria (هفت نام مستند دیگر همان
خانواده؛ هفت نام آخر در مستندات رسمی به صورت
sltest.testmanager.createTestForComponent و
sltest.testmanager.createTestsFromModel و
sltest.testmanager.copyTests و
sltest.testmanager.moveTests و
sltest.testmanager.getTestFiles و
sltest.testmanager.BaselineCriteria و
sltest.testmanager.EquivalenceCriteria آمده‌اند و
این‌جا نام برگ آن‌ها ساخته شد، چنان‌که در گام‌های
پیشین روش مستند شیء ساخته می‌شد)؛ غیبت هر هشت نام پیش
از ساخت در برابر mr.BUILTINS با جمع کل ۶۹۶۴
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است. دو نام مستند دیگر همان
خانواده (SignalCriteria از
sltest.testmanager.SignalCriteria و CustomCriteria از
sltest.testmanager.CustomCriteria) صادقانه غایب ماندند
و ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی‌ها در notes/compat/compat942-fa.md):
addSimulinkTestResults فرستادن نتایج آزمون به مدیر
آزمون سیمولینک را فعال می‌کند؛
sltest.testmanager.createTestForComponent برای مدل یا
اجزای مدل کیس آزمون و هارنس آزمون می‌سازد؛
sltest.testmanager.createTestsFromModel از مدل کیس‌های
آزمون تولید می‌کند؛ sltest.testmanager.copyTests
کیس‌ها یا سوئیت‌های آزمون را به جای دیگر کپی می‌کند؛
sltest.testmanager.moveTests کیس‌ها یا سوئیت‌های آزمون
را به جای تازه می‌برد؛ sltest.testmanager.getTestFiles
فایل‌های آزمون باز در مدیر آزمون را می‌گیرد؛
sltest.testmanager.BaselineCriteria معیار خط مبنا را
می‌افزاید یا تغییر می‌دهد؛ و
sltest.testmanager.EquivalenceCriteria معیار هم‌ارزی را
می‌افزاید یا تغییر می‌دهد. بیش از این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۳۹.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ مدلی بارگذاری یا شبیه‌سازی نمی‌شود، هیچ
شیء ورودی یا پوشهٔ موقتی ساخته نمی‌شود، هیچ داده‌ای
سنجیده نمی‌شود، هیچ پوشش مدلی گردآوری و هیچ نتیجه‌ای
به مدیر آزمون فرستاده نمی‌شود، هیچ کیس یا سوئیت یا
هارنس یا معیاری ساخته یا کپی یا جابه‌جا یا گرفته
نمی‌شود و HasSimulinkTestEngineAccess صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۳۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل یا شیء یا پوشهٔ مستند و Launched صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: loadSystem میدان HasLoadedModel صفرِ
صادقانه و شمار واقعیِ ورودی NumLoadedModelSets و
نشاندن سازگاری را دارد؛ مدلی برای آزمون بارگذاری
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: createSimulationInput و
createTemporaryFolder میدان HasCreatedSimulationInput
و HasCreatedTemporaryFolder صفرِ صادقانه و شمار
واقعیِ ورودی NumCreatedSimulationInputSets و
NumCreatedTemporaryFolderSets و نشاندن سازگاری را
دارند؛ شیء ورودی شبیه‌سازی و پوشهٔ موقت ساخته نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: assumeSignalsMatch میدان
HasAssumedSignalsMatch صفرِ صادقانه و شمار واقعیِ
ورودی NumAssumedSignalMatchSets و نشاندن سازگاری را
دارد؛ هم‌ارزی هیچ دو مجموعه‌داده‌ای فرض نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: assertSignalsMatch میدان
HasAssertedSignalsMatch صفرِ صادقانه و شمار واقعیِ
ورودی NumAssertedSignalMatchSets و نشاندن سازگاری را
دارد؛ هم‌ارزی هیچ دو مجموعه‌داده‌ای ادعا نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: fatalAssertSignalsMatch میدان
HasFatalAssertedSignalsMatch صفرِ صادقانه و شمار
واقعیِ ورودی NumFatalAssertedSignalMatchSets و نشاندن
سازگاری را دارد؛ ادعای مرگباری بر داده‌ای نمی‌نشیند و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: verifySignalsMatch و addModelCoverage
میدان HasVerifiedSignalsMatch و
HasCollectedModelCoverage صفرِ صادقانه و شمار واقعیِ
ورودی NumVerifiedSignalMatchSets و
NumCollectedModelCoverageSets و نشاندن سازگاری را
دارند؛ هم‌ارزی‌ای راستی‌آزمایی و پوشش مدلی گردآوری
نمی‌شود و آرگومان مدل و داده و اجراکنندهٔ مستند گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۳۹ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ دو نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور Simulink
Test واقعی برقرار نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ نتیجه‌ای فرستاده نمی‌شود، کیس و هارنسی
ساخته و تولید و کپی و جابه‌جا نمی‌شود، فایل آزمونی
گرفته نمی‌شود و معیاری افزوده یا تغییر داده نمی‌شود)،
ساختن نام برگ هفت نام نقطه‌دار sltest.testmanager.*
به‌جای نام کامل نقطه‌دار، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatSimulinkTest و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasSimulinkTestEngineAccess و HasLoadedModel و
NumLoadedModelSets و HasCreatedSimulationInput و
NumCreatedSimulationInputSets و
HasCreatedTemporaryFolder و
NumCreatedTemporaryFolderSets و HasAssumedSignalsMatch
و NumAssumedSignalMatchSets و HasAssertedSignalsMatch
و NumAssertedSignalMatchSets و
HasFatalAssertedSignalsMatch و
NumFatalAssertedSignalMatchSets و
HasVerifiedSignalsMatch و NumVerifiedSignalMatchSets و
HasCollectedModelCoverage و
NumCollectedModelCoverageSets و TargetNameLength و
NumPushedResultSets و HasPushedTestResults و
ResultSetsPushed و NumCreatedComponentTestSets و
HasCreatedComponentTests و ComponentTestSetsCreated و
NumGeneratedModelTestSets و HasGeneratedModelTests و
ModelTestSetsGenerated و NumCopiedTestSets و
HasCopiedTests و TestSetsCopied و NumMovedTestSets و
HasMovedTests و TestSetsMoved و NumFetchedTestFileSets
و HasFetchedTestFiles و TestFileSetsFetched و
NumBaselineCriteriaSets و HasModifiedBaselineCriteria
و BaselineCriteriaSetsModified و
NumEquivalenceCriteriaSets و
HasModifiedEquivalenceCriteria و
EquivalenceCriteriaSetsModified و TotalParams نام‌های
تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "Simulink Test"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Simulink Test engine "
                 "is available; no model was "
                 "loaded or simulated, no input "
                 "object or temporary folder was "
                 "created, no data was compared, "
                 "no model coverage was collected "
                 "and no results were pushed to "
                 "the Test Manager")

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
        "loadSystem": "loadSystem",
        "createSimulationInput": "createSimulationInput",
        "createTemporaryFolder": "createTemporaryFolder",
        "assumeSignalsMatch": "assumeSignalsMatch",
        "assertSignalsMatch": "assertSignalsMatch",
        "fatalAssertSignalsMatch": "fatalAssertSignalsMatch",
        "verifySignalsMatch": "verifySignalsMatch",
        "addModelCoverage": "addModelCoverage",
    }
    MODE = {
        "loadSystem": "LoadSystem",
        "createSimulationInput": "CreateSimInput",
        "createTemporaryFolder": "CreateTempFolder",
        "assumeSignalsMatch": "AssumeMatch",
        "assertSignalsMatch": "AssertMatch",
        "fatalAssertSignalsMatch": "FatalAssertMatch",
        "verifySignalsMatch": "VerifyMatch",
        "addModelCoverage": "AddModelCoverage",
    }
    ENGINE = {nm: "SimulinkTest" for nm in KIND}
    SPECIFIC = {
        "loadSystem": (
            "HasLoadedModel",
            "NumLoadedModelSets"),
        "createSimulationInput": (
            "HasCreatedSimulationInput",
            "NumCreatedSimulationInputSets"),
        "createTemporaryFolder": (
            "HasCreatedTemporaryFolder",
            "NumCreatedTemporaryFolderSets"),
        "assumeSignalsMatch": (
            "HasAssumedSignalsMatch",
            "NumAssumedSignalMatchSets"),
        "assertSignalsMatch": (
            "HasAssertedSignalsMatch",
            "NumAssertedSignalMatchSets"),
        "fatalAssertSignalsMatch": (
            "HasFatalAssertedSignalsMatch",
            "NumFatalAssertedSignalMatchSets"),
        "verifySignalsMatch": (
            "HasVerifiedSignalsMatch",
            "NumVerifiedSignalMatchSets"),
        "addModelCoverage": (
            "HasCollectedModelCoverage",
            "NumCollectedModelCoverageSets"),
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
                "HasCompatSimulinkTest": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasSimulinkTestEngineAccess": sc(0),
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
            "Engine": "SimulinkTest",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatSimulinkTest": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasSimulinkTestEngineAccess": sc(0),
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

    addSimulinkTestResults = _prop(
        "addSimulinkTestResults", 9,
        "NumPushedResultSets",
        "HasPushedTestResults",
        "ResultSetsPushed")
    createTestForComponent = _prop(
        "createTestForComponent", 10,
        "NumCreatedComponentTestSets",
        "HasCreatedComponentTests",
        "ComponentTestSetsCreated")
    createTestsFromModel = _prop(
        "createTestsFromModel", 11,
        "NumGeneratedModelTestSets",
        "HasGeneratedModelTests",
        "ModelTestSetsGenerated")
    copyTests = _prop(
        "copyTests", 12,
        "NumCopiedTestSets",
        "HasCopiedTests", "TestSetsCopied")
    moveTests = _prop(
        "moveTests", 13,
        "NumMovedTestSets",
        "HasMovedTests", "TestSetsMoved")
    getTestFiles = _prop(
        "getTestFiles", 14,
        "NumFetchedTestFileSets",
        "HasFetchedTestFiles", "TestFileSetsFetched")
    BaselineCriteria = _prop(
        "BaselineCriteria", 15,
        "NumBaselineCriteriaSets",
        "HasModifiedBaselineCriteria",
        "BaselineCriteriaSetsModified")
    EquivalenceCriteria = _prop(
        "EquivalenceCriteria", 16,
        "NumEquivalenceCriteriaSets",
        "HasModifiedEquivalenceCriteria",
        "EquivalenceCriteriaSetsModified")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "addSimulinkTestResults": (
            addSimulinkTestResults,
            "addSimulinkTestResults\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ نتیجه‌ای به مدیر آزمون فرستاده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=addSimulinkTestResults('tgt942a',2);"
            " s=h.NumPushedResultSets;", (2, 1)),
        "createTestForComponent": (
            createTestForComponent,
            "createTestForComponent\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ کیس آزمون و هارنس ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=createTestForComponent('tgt942bb',2);"
            " s=h.NumCreatedComponentTestSets;", (2, 1)),
        "createTestsFromModel": (
            createTestsFromModel,
            "createTestsFromModel\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ کیس آزمون از مدل تولید نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=createTestsFromModel('tgt942ccc',2);"
            " s=h.NumGeneratedModelTestSets;", (2, 1)),
        "copyTests": (
            copyTests,
            "copyTests\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ کیس یا سوئیت آزمون کپی نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=copyTests('tgt942dddd',2);"
            " s=h.NumCopiedTestSets;", (2, 1)),
        "moveTests": (
            moveTests,
            "moveTests\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ کیس یا سوئیت آزمون جابه‌جا نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=moveTests('tgt942eeeee',2);"
            " s=h.NumMovedTestSets;", (2, 1)),
        "getTestFiles": (
            getTestFiles,
            "getTestFiles\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ فایل آزمون باز گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=getTestFiles('tgt942ffffff',2);"
            " s=h.NumFetchedTestFileSets;", (2, 1)),
        "BaselineCriteria": (
            BaselineCriteria,
            "BaselineCriteria\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ معیار خط مبنا افزوده یا تغییر داده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=BaselineCriteria('tgt942ggggggg',2);"
            " s=h.NumBaselineCriteriaSets;", (2, 1)),
        "EquivalenceCriteria": (
            EquivalenceCriteria,
            "EquivalenceCriteria\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ معیار هم‌ارزی افزوده یا تغییر داده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=EquivalenceCriteria('tgt942hhhhhhhh',2);"
            " s=h.NumEquivalenceCriteriaSets;", (2, 1)),
    }


    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
