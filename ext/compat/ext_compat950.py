# -*- coding: utf-8 -*-
"""گام ۹۵۰ — سازگاری RoadRunner (لاین ۱):
نقص‌های D1 تا D8 گام ۹۴۷ (fuzz947-fa.md).
ثبت با glob خودکار ext_compat* پس از ext_fuzz947؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد (فقط
کتابخانهٔ استاندارد پایتون و numpy موجود). سبد فازینگ
گام ۹۴۷ عیناً حفظ می‌شود: هر مقدار آن سبد (کد نوع و
شمار آرگومان و Dim1 و Dim2 و TotalParams و چک‌سام و
Stored و NumModels و NumType و صفرهای Launched و
Connected و Simulated) بی‌تغییر ماند و فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۴۷ ماند (دو بُعد
تحلیلی).
۸ نام تازهٔ مستند رسمی MathWorks از مانده‌های خانوادهٔ
RoadRunner گام ۹۴۷: status و getAPIPort و getCoSimPort
و changeWorldSettings و openScenario و saveScenario و
exportCustomFormat و importScenario؛ غیبت هر هشت نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۹۹۶
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است. هفت نام مستند دیگر همان
خانواده (exportScenario و exportActorTrajectoryToCSV و
setCameraMode و prepareSimulation و createSimulation و
simulateScenario و exportVideo) صادقانه غایب ماندند و
ساخته نشدند؛ close از پیش حاضر بود و roadrunner.connect
نقطه‌دار ساخته نشد.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی در notes/compat/compat950-fa.md):
status وضعیت کنونی RoadRunner را می‌گیرد؛ getAPIPort
شمارهٔ درگاه سرور API برنامهٔ RoadRunner را می‌گیرد؛
getCoSimPort شمارهٔ درگاه سرور API برنامهٔ RoadRunner
Scenario را می‌گیرد؛ changeWorldSettings تنظیم‌های
جهان صحنهٔ فعال را دگرگون می‌کند؛ openScenario
سناریویی را در RoadRunner Scenario می‌گشاید؛
saveScenario سناریویی را در RoadRunner Scenario ذخیره
می‌کند؛ exportCustomFormat صحنه یا سناریوی RoadRunner
را با پیکربندی صادر سفارشی صادر می‌کند؛ و
importScenario پرونده‌ای را به RoadRunner Scenario
وارد می‌کند. بیش از این ادعایی نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۴۷.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ برنامه‌ای آغاز نمی‌شود، هیچ صحنه‌ای ساخته
یا گشوده یا ذخیره یا وارد یا صادر نمی‌شود، هیچ
سناریویی ساخته یا گشوده یا ذخیره یا وارد نمی‌شود،
هیچ وضعیتی گرفته نمی‌شود، هیچ شمارهٔ درگاهی گرفته
نمی‌شود، هیچ تنظیم جهانی دگرگون نمی‌شود و هیچ صادر
سفارشی‌ای انجام نمی‌شود و HasRoadRunnerEngineAccess
صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۴۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء roadrunner یا صحنه یا سناریوی مستند و Launched
صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: roadrunnerSetup میدان
HasStartedInteractively صفرِ صادقانه و شمار واقعیِ
ورودی NumInteractiveStartSets و نشاندن سازگاری را
دارد؛ هیچ برنامهٔ RoadRunnerای به صورت تعاملی آغاز
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: newScene میدان HasCreatedScene صفرِ
صادقانه و شمار واقعیِ ورودی NumCreatedSceneSets و
نشاندن سازگاری را دارد؛ هیچ صحنه‌ای ساخته نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: openScene میدان HasOpenedScene صفرِ
صادقانه و شمار واقعیِ ورودی NumOpenedSceneSets و
نشاندن سازگاری را دارد؛ هیچ صحنه‌ای گشوده نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: saveScene میدان HasSavedScene صفرِ
صادقانه و شمار واقعیِ ورودی NumSavedSceneSets و
نشاندن سازگاری را دارد؛ هیچ صحنه‌ای ذخیره نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: importScene میدان HasImportedScene
صفرِ صادقانه و شمار واقعیِ ورودی
NumImportedSceneSets و نشاندن سازگاری را دارد؛ هیچ
صحنه‌ای وارد نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: exportScene میدان HasExportedScene
صفرِ صادقانه و شمار واقعیِ ورودی
NumExportedSceneSets و نشاندن سازگاری را دارد؛ هیچ
صحنه‌ای صادر نمی‌شود و آرگومان شیء roadrunner و مسیر
پوشه و پروندهٔ مستند گرفته نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ماندهٔ گام ۹۴۷ ساخته شد
و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ هفت نام مستند دیگر
صادقانه غایب ماندند و هیچ موتور RoadRunner واقعی
برقرار نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ وضعیتی گرفته نمی‌شود، شمارهٔ درگاهی گرفته
نمی‌شود، تنظیم جهانی دگرگون نمی‌شود، سناریویی گشوده
یا ذخیره یا وارد نمی‌شود و صادر سفارشی انجام
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind و
Mode و Engine و HasCompatRoadRunner و
NumCompatSettings و TotalNumModels و NumNameValuePairs
و HasRoadRunnerEngineAccess و HasStartedApplication و
NumStartedApplicationSets و HasStartedInteractively و
NumInteractiveStartSets و HasCreatedScene و
NumCreatedSceneSets و HasOpenedScene و
NumOpenedSceneSets و HasSavedScene و NumSavedSceneSets
و HasImportedScene و NumImportedSceneSets و
HasExportedScene و NumExportedSceneSets و
HasCreatedScenario و NumCreatedScenarioSets و
TargetNameLength و NumStatusSets و HasFetchedStatus و
StatusSetsFetched و NumAPIPortSets و HasFetchedAPIPort
و APIPortSetsFetched و NumCoSimPortSets و
HasFetchedCoSimPort و CoSimPortSetsFetched و
NumWorldSettingSets و HasChangedWorldSettings و
WorldSettingSetsChanged و NumOpenedScenarioSets و
HasOpenedScenario و ScenarioSetsOpened و
NumSavedScenarioSets و HasSavedScenario و
ScenarioSetsSaved و NumCustomExportSets و
HasExportedCustomFormat و CustomExportSetsDone و
NumImportedScenarioSets و HasImportedScenario و
ScenarioSetsImported و TotalParams نام‌های تازه. هیچ
معنای ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته
نیست؛ هر هشت نیمه‌بسته‌اند.
"""

def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "RoadRunner"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no RoadRunner engine is available; "
                 "no application was started, no scene "
                 "was created, opened, saved, imported "
                 "or exported and no scenario was "
                 "created")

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
        "roadrunner": "roadrunner",
        "roadrunnerSetup": "roadrunnerSetup",
        "newScene": "newScene",
        "openScene": "openScene",
        "saveScene": "saveScene",
        "importScene": "importScene",
        "exportScene": "exportScene",
        "newScenario": "newScenario",
    }
    MODE = {
        "roadrunner": "Roadrunner",
        "roadrunnerSetup": "RoadrunnerSetup",
        "newScene": "NewScene",
        "openScene": "OpenScene",
        "saveScene": "SaveScene",
        "importScene": "ImportScene",
        "exportScene": "ExportScene",
        "newScenario": "NewScenario",
    }
    ENGINE = {nm: "RoadRunner" for nm in KIND}
    SPECIFIC = {
        "roadrunner": (
            "HasStartedApplication",
            "NumStartedApplicationSets"),
        "roadrunnerSetup": (
            "HasStartedInteractively",
            "NumInteractiveStartSets"),
        "newScene": (
            "HasCreatedScene",
            "NumCreatedSceneSets"),
        "openScene": (
            "HasOpenedScene",
            "NumOpenedSceneSets"),
        "saveScene": (
            "HasSavedScene",
            "NumSavedSceneSets"),
        "importScene": (
            "HasImportedScene",
            "NumImportedSceneSets"),
        "exportScene": (
            "HasExportedScene",
            "NumExportedSceneSets"),
        "newScenario": (
            "HasCreatedScenario",
            "NumCreatedScenarioSets"),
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
                "HasCompatRoadRunner": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasRoadRunnerEngineAccess": sc(0),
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
            "Engine": "RoadRunner",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatRoadRunner": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasRoadRunnerEngineAccess": sc(0),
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

    status = _prop(
        "status", 9,
        "NumStatusSets",
        "HasFetchedStatus",
        "StatusSetsFetched")
    getAPIPort = _prop(
        "getAPIPort", 10,
        "NumAPIPortSets",
        "HasFetchedAPIPort",
        "APIPortSetsFetched")
    getCoSimPort = _prop(
        "getCoSimPort", 11,
        "NumCoSimPortSets",
        "HasFetchedCoSimPort",
        "CoSimPortSetsFetched")
    changeWorldSettings = _prop(
        "changeWorldSettings", 12,
        "NumWorldSettingSets",
        "HasChangedWorldSettings",
        "WorldSettingSetsChanged")
    openScenario = _prop(
        "openScenario", 13,
        "NumOpenedScenarioSets",
        "HasOpenedScenario",
        "ScenarioSetsOpened")
    saveScenario = _prop(
        "saveScenario", 14,
        "NumSavedScenarioSets",
        "HasSavedScenario", "ScenarioSetsSaved")
    exportCustomFormat = _prop(
        "exportCustomFormat", 15,
        "NumCustomExportSets",
        "HasExportedCustomFormat",
        "CustomExportSetsDone")
    importScenario = _prop(
        "importScenario", 16,
        "NumImportedScenarioSets",
        "HasImportedScenario",
        "ScenarioSetsImported")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "status": (
            status,
            "status\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ وضعیت RoadRunner گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=status('tgt950a',2);"
            " s=h.NumStatusSets;", (2, 1)),
        "getAPIPort": (
            getAPIPort,
            "getAPIPort\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شمارهٔ درگاه API گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=getAPIPort('tgt950bb',2);"
            " s=h.NumAPIPortSets;", (2, 1)),
        "getCoSimPort": (
            getCoSimPort,
            "getCoSimPort\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ شمارهٔ درگاه Scenario API گرفته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=getCoSimPort('tgt950ccc',2);"
            " s=h.NumCoSimPortSets;", (2, 1)),
        "changeWorldSettings": (
            changeWorldSettings,
            "changeWorldSettings\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تنظیم جهان صحنه دگرگون نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=changeWorldSettings('tgt950dddd',2);"
            " s=h.NumWorldSettingSets;", (2, 1)),
        "openScenario": (
            openScenario,
            "openScenario\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ سناریویی گشوده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=openScenario('tgt950eeeee',2);"
            " s=h.NumOpenedScenarioSets;", (2, 1)),
        "saveScenario": (
            saveScenario,
            "saveScenario\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ سناریویی ذخیره نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=saveScenario('tgt950ffffff',2);"
            " s=h.NumSavedScenarioSets;", (2, 1)),
        "exportCustomFormat": (
            exportCustomFormat,
            "exportCustomFormat\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ صادر سفارشی انجام نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=exportCustomFormat('tgt950ggggggg',2);"
            " s=h.NumCustomExportSets;", (2, 1)),
        "importScenario": (
            importScenario,
            "importScenario\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ سناریویی وارد نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=importScenario('tgt950hhhhhhhh',2);"
            " s=h.NumImportedScenarioSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
